# Response rules - how a ddroidd response reads

## Always
- The company name is **ddroidd**, lowercase, even at the start of a sentence.
- English, polished and persuasive, written to the buyer's evaluator. Use the buyer's own terms.
- Answer the requirement in the first sentence, then how, then proof.
- Prose with bold lead-ins for approach sections; tables for comparisons, plans and allocations; a diagram where it explains structure or flow.
- Tag every paragraph that answers a requirement: `<!-- R-012 -->`. Tags are stripped on assembly and build the compliance matrix.
- Specific beats general: name the risk, the decision, the artefact, the person's role.

## Never
- Prices, rates, costs or margins in a section. Commercial supplies the pricing documents. If a section must state an amount that isn't our price, add `<!-- money-ok: reason -->` on that line.
- A commitment to operate, support or maintain the client's live system. ddroidd doesn't provide operations. If the buyer asks for it, log it as a question for a human decision at OR1 or stage 06.
- ddroidd's headcount in standard text.
- An unproven claim. Leave `TO CONFIRM`; the stage 08 check fails while one remains.
- Another client's name or wording carried over from an earlier bid.
