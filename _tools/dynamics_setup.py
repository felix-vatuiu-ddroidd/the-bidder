#!/usr/bin/env python3
"""Add the bid columns to the Opportunity table of a Dynamics 365 Sales environment. Standard library only.

    python _tools/dynamics_setup.py fields             what setup/dynamics-fields.md asks for (no sign-in)
    python _tools/dynamics_setup.py envs               the environments your account can open
    python _tools/dynamics_setup.py plan --url URL     what would change; changes nothing
    python _tools/dynamics_setup.py apply --url URL    make the missing changes, publish, then check

The "Columns to add" table in setup/dynamics-fields.md is the source: edit it, then run plan and apply
again, on this environment or another. What exists is left alone: nothing is deleted, renamed or
retyped. Renaming a row there therefore adds a second column.

A person signs in, in a browser window opened by Microsoft's Az.Accounts PowerShell module (once per computer:
Install-Module Az.Accounts -Scope CurrentUser). The access token stays in memory. Exit code 1 means something is missing or failed.
"""
import argparse
import base64
import datetime
import json
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
import xml.etree.ElementTree as ET
from pathlib import Path

import bid

FIELDS = bid.ROOT / "setup" / "dynamics-fields.md"
BACKUPS = bid.ROOT / "setup" / "dynamics-backup"
DISCOVERY = "https://globaldisco.crm.dynamics.com"
PREFIX, OPTION_PREFIX = "ddroidd", 47210
SOLUTION = "BidArchitect"
TAB, NO_BID = "Bid", "No bid"
CRM = "Microsoft.Dynamics.CRM."
OPP = "EntityDefinitions(LogicalName='opportunity')"
# kind: (metadata type, control on a form)
KINDS = {
    "text": ("String", "{4273EDBD-AC1D-40d3-9FB2-095C621B552D}"),
    "url": ("String", "{71716B6C-711E-476c-8AB8-5D11542BFB47}"),
    "memo": ("Memo", "{E0DECE4B-6FC8-4a8f-A065-082708572369}"),
    "decimal": ("Decimal", "{C3EFE0C3-0EC6-42be-8349-CBD9079DFD8E}"),
    "datetime": ("DateTime", "{5B773807-9FB2-42db-97C3-7A91EFF8ADFF}"),
    "choice": ("Picklist", "{3EF39988-22BB-4f0b-BBBE-64B5A3748AEE}"),
    "user": ("Lookup", "{270BD3DB-D9AF-4782-9025-509E298DEC0A}"),
}

SIGN_IN = r"""
$ErrorActionPreference='Stop'; $ProgressPreference='SilentlyContinue'; $WarningPreference='SilentlyContinue'
try {
  Import-Module Az.Accounts
  try { Update-AzConfig -EnableLoginByWam $false -Scope Process | Out-Null } catch {}
  try { Update-AzConfig -LoginExperienceV2 Off -Scope Process | Out-Null } catch {}
  $first=[Console]::In.ReadLine()
  Connect-AzAccount -Scope Process -AuthScope $first | Out-Null
  $url=$first
  while ($url) {
    $t=(Get-AzAccessToken -ResourceUrl $url).Token
    if ($t -is [securestring]) { $t=(New-Object Net.NetworkCredential('',$t)).Password }
    [Console]::Out.WriteLine('TOKEN '+$t); $url=[Console]::In.ReadLine()
  }
} catch { [Console]::Out.WriteLine('ERROR '+($_.Exception.Message -replace '\s+',' ')); exit 1 }
"""


class SignIn:
    """One browser sign-in per run; hands out a token per service address."""
    def __init__(self):
        self.process, self.tokens = None, {}

    def token(self, resource):
        if resource not in self.tokens:
            if not self.process:
                print("Sign in with your Dynamics account in the browser window that opens.", flush=True)
                code = base64.b64encode(SIGN_IN.encode("utf-16-le")).decode()
                self.process = subprocess.Popen(
                    ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-EncodedCommand", code],
                    stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
            self.process.stdin.write(resource + "\n")
            self.process.stdin.flush()
            for line in self.process.stdout:
                word, _, rest = line.strip().partition(" ")
                if word == "TOKEN":
                    self.tokens[resource] = rest
                    break
                if word == "ERROR":
                    sys.exit(f"sign-in failed: {rest}")
            else:
                sys.exit("sign-in failed: the PowerShell helper stopped")
        return self.tokens[resource]


class Api:
    def __init__(self, base, token):
        self.base, self.token = base, token

    def call(self, method, path, body=None, **headers):
        head = {"Authorization": "Bearer " + self.token, "Accept": "application/json", "OData-Version": "4.0",
                "OData-MaxVersion": "4.0", "Content-Type": "application/json; charset=utf-8",
                **{k.replace("_", "."): v for k, v in headers.items()}}
        data = None if body is None else json.dumps(body).encode()
        for attempt in range(5):
            request = urllib.request.Request(self.base + urllib.parse.quote(path, safe="/?$=&(),'@:"), data, head,
                                             method=method)
            try:
                with urllib.request.urlopen(request, timeout=300) as reply:
                    text = reply.read()
                    return json.loads(text) if text else {}
            except urllib.error.HTTPError as error:
                text = error.read().decode("utf-8", "replace")
                if error.code in (429, 503) and attempt < 4:
                    time.sleep(int(error.headers.get("Retry-After") or 5))
                    continue
                try:
                    text = json.loads(text)["error"]["message"]
                except (ValueError, KeyError, TypeError):
                    pass
                raise RuntimeError(f"{error.code} {text[:400]}") from None

    def get(self, path):
        return self.call("GET", path, Consistency="Strong")

    def rows(self, path):
        return self.get(path)["value"]

    def send(self, method, path, body):
        return self.call(method, path, body, MSCRM_SolutionUniqueName=SOLUTION, MSCRM_MergeLabels="true")


def wanted():
    """The columns to add, read from the table in setup/dynamics-fields.md."""
    columns, problems = [], []
    for row in bid.table(FIELDS, "Values or format"):
        name, kind, values = row["Display name"], row["Type"].lower(), row["Values or format"]
        column = {"name": name, "logical": PREFIX + "_" + re.sub(r"[^a-z0-9]", "", name.lower())}
        size = re.search(r"([\d,]+)$", kind)
        if size:
            column["max"] = int(size[1].replace(",", ""))
        word = re.sub(r",? *[\d,]+$", "", kind)
        column["kind"] = {"text": "text", "text, url format": "url", "multiline text": "memo", "decimal": "decimal",
                          "date and time": "datetime", "choice": "choice", "lookup to user": "user"}.get(word)
        if not column["kind"] or (column["kind"] in ("text", "url", "memo") and not size):
            problems.append(f"{name}: type not understood: {row['Type']}")
        if column["kind"] == "choice":
            column["options"] = [v.strip() for v in values.split(",")]
        columns.append(column)
    if not columns:
        problems.append("no columns found")
    for logical in {c["logical"] for c in columns if [d["logical"] for d in columns].count(c["logical"]) > 1}:
        problems.append(f"two rows make the same column: {logical}")
    if problems:
        sys.exit("setup/dynamics-fields.md:\n  " + "\n  ".join(problems))
    return columns


def label(text, language):
    return {"@odata.type": CRM + "Label", "LocalizedLabels": [
        {"@odata.type": CRM + "LocalizedLabel", "Label": text, "LanguageCode": language}]}


def labels(thing):
    return {entry["Label"] for entry in ((thing or {}).get("LocalizedLabels") or [])}


def definition(column, language):
    kind = KINDS[column["kind"]][0]
    body = {"@odata.type": f"{CRM}{kind}AttributeMetadata", "AttributeType": kind,
            "AttributeTypeName": {"Value": kind + "Type"}, "SchemaName": column["logical"],
            "DisplayName": label(column["name"], language),
            "RequiredLevel": {"Value": "None", "CanBeChanged": True,
                              "ManagedPropertyLogicalName": "canmodifyrequirementlevelsettings"}}
    if kind == "String":
        body |= {"FormatName": {"Value": "Url" if column["kind"] == "url" else "Text"}, "MaxLength": column["max"]}
    elif kind == "Memo":
        body |= {"Format": "TextArea", "ImeMode": "Auto", "MaxLength": column["max"]}
    elif kind == "Decimal":
        body |= {"Precision": 1, "MinValue": 0, "MaxValue": 1000000}
    elif kind == "DateTime":
        body |= {"Format": "DateAndTime", "DateTimeBehavior": {"Value": "UserLocal"}}
    elif kind == "Picklist":
        body["OptionSet"] = {"@odata.type": CRM + "OptionSetMetadata", "IsGlobal": False, "OptionSetType": "Picklist",
                             "Options": [{"Value": OPTION_PREFIX * 10000 + i, "Label": label(text, language)}
                                         for i, text in enumerate(column["options"])]}
    if kind != "Lookup":
        return f"{OPP}/Attributes", body
    return "RelationshipDefinitions", {
        "@odata.type": CRM + "OneToManyRelationshipMetadata",
        "SchemaName": f"{PREFIX}_systemuser_opportunity_{column['logical'].split('_')[1]}",
        "ReferencedEntity": "systemuser", "ReferencedAttribute": "systemuserid", "ReferencingEntity": "opportunity",
        "CascadeConfiguration": {"Assign": "NoCascade", "Delete": "RemoveLink", "Merge": "NoCascade",
                                 "Reparent": "NoCascade", "Share": "NoCascade", "Unshare": "NoCascade"},
        "Lookup": body}


def with_tab(xml, columns, language):
    """The form's XML with every column on the Bid tab, or None if nothing is missing."""
    form = ET.fromstring(xml)
    shown = {c.get("datafieldname") for c in form.iter("control")}
    missing = [c for c in columns if c["logical"] not in shown]
    if not missing:
        return None
    guid = lambda: "{" + str(uuid.uuid4()) + "}"
    tabs = form.find("tabs")
    tab = next((t for t in tabs if t.get("name") == f"{PREFIX}_bid"), None)
    if tab is None:
        tab = ET.SubElement(tabs, "tab", name=f"{PREFIX}_bid", id=guid(), IsUserDefined="1", showlabel="true",
                            expanded="true", verticallayout="true")
        ET.SubElement(ET.SubElement(tab, "labels"), "label", description=TAB, languagecode=str(language))
        place = ET.SubElement(ET.SubElement(tab, "columns"), "column", width="100%")
        section = ET.SubElement(ET.SubElement(place, "sections"), "section", name=f"{PREFIX}_bid_fields", id=guid(),
                                IsUserDefined="1", showlabel="false", showbar="false", columns="11")
        ET.SubElement(ET.SubElement(section, "labels"), "label", description=TAB, languagecode=str(language))
        ET.SubElement(section, "rows")
    rows = next(tab.iter("rows"))
    for i in range(0, len(missing), 2):
        row = ET.SubElement(rows, "row")
        for column in missing[i:i + 2]:
            cell = ET.SubElement(row, "cell", id=guid(), showlabel="true")
            ET.SubElement(ET.SubElement(cell, "labels"), "label", description=column["name"],
                          languagecode=str(language))
            ET.SubElement(cell, "control", id=column["logical"], classid=KINDS[column["kind"]][1],
                          datafieldname=column["logical"])
    return ET.tostring(form, encoding="unicode")


def changes(api, columns):
    """(steps still to do, problems a person must settle). Each step is (what, function)."""
    steps, problems = [], []
    org = api.rows("organizations?$select=organizationid,isauditenabled,languagecode")[0]
    language = org["languagecode"]

    def add_solution():
        found = api.rows(f"publishers?$select=publisherid&$filter=customizationprefix eq '{PREFIX}'")
        if not found:
            api.call("POST", "publishers", {"uniquename": PREFIX, "friendlyname": PREFIX, "customizationprefix": PREFIX,
                                            "customizationoptionvalueprefix": OPTION_PREFIX})
            found = api.rows(f"publishers?$select=publisherid&$filter=customizationprefix eq '{PREFIX}'")
        api.call("POST", "solutions", {"uniquename": SOLUTION, "friendlyname": "Bid Architect", "version": "1.0.0.0",
                                       "publisherid@odata.bind": f"/publishers({found[0]['publisherid']})"})
    if not api.rows(f"solutions?$select=solutionid&$filter=uniquename eq '{SOLUTION}'"):
        steps.append(("add the solution 'Bid Architect', which groups these changes", add_solution))

    have = {a["LogicalName"]: a for a in api.rows(f"{OPP}/Attributes?$select=LogicalName,AttributeType")}
    for column in columns:
        kind, there = KINDS[column["kind"]][0], have.get(column["logical"])
        if not there:
            path, body = definition(column, language)
            steps.append((f"add column '{column['name']}' ({column['kind']})",
                          lambda path=path, body=body: api.send("POST", path, body)))
        elif there["AttributeType"] != kind:
            problems.append(f"'{column['name']}' exists as {there['AttributeType']}, not {kind}")
        elif kind == "Picklist":
            options = api.get(f"{OPP}/Attributes(LogicalName='{column['logical']}')/{CRM}PicklistAttributeMetadata"
                              "?$select=LogicalName&$expand=OptionSet($select=Options)")["OptionSet"]["Options"]
            known = set().union(*(labels(o["Label"]) for o in options))
            top = max(o["Value"] for o in options)
            for text in [t for t in column["options"] if t not in known]:
                top += 1
                body = {"EntityLogicalName": "opportunity", "AttributeLogicalName": column["logical"], "Value": top,
                        "Label": label(text, language), "SolutionUniqueName": SOLUTION}
                steps.append((f"add '{text}' to '{column['name']}'",
                              lambda body=body: api.call("POST", "InsertOptionValue", body)))

    status = api.get(f"{OPP}/Attributes(LogicalName='statuscode')/{CRM}StatusAttributeMetadata"
                     "?$select=LogicalName&$expand=OptionSet($select=Options)")["OptionSet"]["Options"]
    value = next((o["Value"] for o in status if o.get("State") == 2 and NO_BID in labels(o["Label"])), None)
    if value is None:
        steps.append((f"add the Lost reason '{NO_BID}'", lambda: api.call("POST", "InsertStatusValue", {
            "EntityLogicalName": "opportunity", "AttributeLogicalName": "statuscode", "StateCode": 2,
            "Label": label(NO_BID, language), "SolutionUniqueName": SOLUTION})))

    if not org["isauditenabled"]:
        steps.append(("turn on auditing for the environment", lambda: api.call(
            "PATCH", f"organizations({org['organizationid']})", {"isauditenabled": True})))

    def audit_table():
        table = api.get(OPP)
        table["IsAuditEnabled"]["Value"] = True
        api.send("PUT", OPP, table)
    if not api.get(f"{OPP}?$select=IsAuditEnabled")["IsAuditEnabled"]["Value"]:
        steps.append(("turn on auditing for opportunities", audit_table))

    forms = api.rows("systemforms?$select=formid,name,formxml&$filter=objecttypecode eq 'opportunity' and type eq 2 "
                     "and formactivationstate eq 1")
    if not forms:
        problems.append("no active main form found for opportunities")
    for form in forms:
        xml = with_tab(form["formxml"], columns, language)
        if xml:
            def change(form=form, xml=xml):
                BACKUPS.mkdir(exist_ok=True)
                stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
                (BACKUPS / f"{stamp}-{form['formid']}.xml").write_text(form["formxml"], encoding="utf-8")
                api.send("PATCH", f"systemforms({form['formid']})", {"formxml": xml})
            steps.append((f"put the columns on a '{TAB}' tab of the form '{form['name']}'", change))
    return steps, problems


def show(steps, problems):
    for what, _ in steps:
        print("  to do    ", what)
    for problem in problems:
        print("  problem  ", problem)
    print(f"{len(steps)} change(s) to make, {len(problems)} problem(s)")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["fields", "envs", "plan", "apply"])
    parser.add_argument("--url", help="the environment's address, e.g. https://yourorg.crm4.dynamics.com")
    args = parser.parse_args()
    columns = wanted()
    if args.command == "fields":
        for column in columns:
            print(f"{column['logical']:36} {column['kind']:9} {column.get('max') or ', '.join(column.get('options', []))}")
        print(f"{len(columns)} columns")
        return 0
    signin = SignIn()
    if args.command == "envs":
        api = Api(DISCOVERY + "/api/discovery/v2.0/", signin.token(DISCOVERY + "/"))
        for env in api.get("Instances")["value"]:
            print(f"{env['Url']}  {env['FriendlyName']}  admin: {env.get('IsUserSysAdmin')}  "
                  f"trial ends: {env.get('TrialExpirationDate') or 'not a trial'}")
        return 0
    if not re.fullmatch(r"https://[\w-]+\.crm\d*\.dynamics\.com/?", args.url or ""):
        parser.error("--url must look like https://yourorg.crm4.dynamics.com (run envs to list yours)")
    url = args.url.rstrip("/")
    return run(Api(url + "/api/data/v9.2/", signin.token(url + "/")), columns, args.command == "apply")


def run(api, columns, apply):
    print("Environment:", api.base.split("/api/")[0])
    steps, problems = changes(api, columns)
    if not apply:
        show(steps, problems)
        return 1 if steps or problems else 0
    if problems:
        show(steps, problems)
        sys.exit("settle the problems first; nothing was changed")
    for what, action in steps:
        print("  doing    ", what, flush=True)
        try:
            action()
        except RuntimeError as error:
            sys.exit(f"  failed    {error}\nEverything above it was made. Fix the cause and run apply again.")
    if steps:
        print("  doing     publish", flush=True)
        api.call("POST", "PublishXml", {"ParameterXml": "<importexportxml><entities><entity>opportunity</entity>"
                                                        "</entities></importexportxml>"})
    print("Checking what is there now:")
    steps, problems = changes(api, columns)
    show(steps, problems)
    return 1 if steps or problems else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except RuntimeError as error:
        sys.exit(f"Dynamics refused the request: {error}")
