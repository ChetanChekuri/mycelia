# Mycelia — Illustrative Financial Model Notes

**Status:** Pre-seed, pre-revenue, private preview (Dec 2026). **Mycelia has no paid customers or revenue today.** This one-page summary accompanies `investor/Mycelia_Financial_Model.xlsx`. Every forward-looking figure is an **illustrative assumption or plan, not a forecast, projection, guidance or commitment**. Scenario outputs are arithmetic results of editable inputs, not predictions or probabilities.

## The plan modeled
- **Hypothetical raise:** $2.5M pre-seed; 18-month runway (Jan 2027 – Jun 2028).
- **Team plan:** founder + 2 engineers + computational biologist / scientific lead (4 people).
- **Use of funds (plan):** 45% product & engineering ($1.125M), 25% scientific validation & advisors ($625k), 15% GTM & design partners ($375k), 15% infrastructure, security & legal ($375k); ≈$138.9k/month all-in.
- **Pricing hypotheses:** Discovery pilot $20k / 6 weeks (one-off); Team workspace $30k / year; Enterprise $150k–$400k / year (Base uses $225k midpoint, Upside $325k, Downside $150k).
- **12-month goals (not forecasts):** 6+ paid design partners; $300k–$500k ARR run-rate by Q4 2027; falsification benchmark v2; security readiness.

## Key assumptions (all editable on `Assumptions`; switch scenario in B9)
- **Base:** 10 new pilots in 2027 and 12 in 2028; 50% pilot-to-Team conversion (same quarter); 20% annual logo churn; 1 new enterprise logo in Q4 2027, then 3 in 2028.
- **Upside:** 14 pilots in 2027 / 20 in 2028; 55% conversion; 12% churn; 2 enterprise logos in 2027 / 4 in 2028 at $325k.
- **Downside:** 5 pilots in 2027 / 6 in 2028; 25% conversion; 30% churn; no enterprise until Q4 2028 at $150k.
- Recurring ARR = Team + Enterprise ARR only; one-off pilots are shown separately. Subscription revenue = average of beginning and ending ARR ÷ 4. Quarterly churn = 1 − (1 − annual churn)^(1/4). Fractional logos are expected values.
- Use-of-funds budget is spread evenly over 18 months. Revenue = cash collected in the same quarter (no collection lag or working capital); no taxes, capex, debt, grants or new financing. Because the full $2.5M budget is deployed, ending cash at Jun 2028 equals cumulative revenue collected, which extends runway if revenue arrives.

## Scenario outputs (computed from default inputs)
| Scenario | 2027 paid pilots | Q4 2027 recurring logos | Q4 2027 ARR | vs $300k–$500k goal | FY2027 revenue | FY2028 revenue | Q4 2028 ARR | 18-mo revenue (Q1'27–Q2'28) | Est. runway from Jan 2027 |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|
| **Base** | 10 | 5.7 | $367,080 | Within range | $282,379 | $900,496 | $1,098,575 | $626,415 | 26.3 months |
| **Upside** | 14 | 9.4 | $862,620 | Above range | $533,918 | $1,990,899 | $2,315,311 | $1,327,794 | >36 months (revenue covers trailing burn) |
| **Downside** | 5 | 1.1 | $33,875 | Below range | $114,858 | $184,852 | $214,447 | $174,051 | 19.4 months |

Base hits the Q4 2027 ARR goal and the 6+ paid design-partner proxy (10 paid pilots) with 5.7 recurring logos; cumulative 2027–28 revenue ≈ $1.18M. Ending cash at Jun 2028: Base $626k (runway ≈ 26 months at trailing 3-month net burn of $75.8k/mo), Upside $1.33M (trailing net burn negative in Q2 2028), Downside $174k (runway ≈ 19 months). **The Downside plan nearly exhausts the raise by month 18.**

## What would have to be true
- **Paid design partners convert:** Base needs 10 paid 2027 pilots at $20k and 50% conversion to Team workspaces (≈$14.2k Q4 2027 Team ARR per 2027 pilot after churn), plus one enterprise deal at $225k. Without enterprise, hitting $300k ARR takes about 10 Team logos (≈20 pilots at 50% conversion before churn). Under Downside assumptions (0 enterprise in 2027, 25% conversion), reaching $300k would require ≈45 pilots in 2027 versus 5 modeled. Enterprise pricing, conversion and delivery must be validated by design partners.
- **One anchor enterprise deal lands in 2027:** Base $367k ARR is ~61% enterprise ($225k) and ~39% Team ($142k). To reach $500k with a single $225k enterprise deal, the model back-solve indicates ≈20 pilots in 2027 at Base conversion/retention (vs 10 modeled); alternatively two enterprise deals or higher ACV/expansion.
- **Runway discipline holds:** the 18-month plan assumes the full $2.5M is deployed on the 45/25/15/15 split with no follow-on. Base/Upside need revenue collection (or cost flexing) to avoid a financing gap after month 18; Downside leaves little buffer. Benchmark v2 and security readiness must be delivered on the scientific (25%) and infrastructure/legal (15%) envelopes to support enterprise sales.

## Caveats
- No paid customers, no announced design partners, no independent human-expert benchmark score, no regulatory qualification or wet-lab validation; pricing is unvalidated hypotheses from `web/thesis.html`.
- Market context is illustrative only: 2,000 discovery teams × $60k blended ACV = $120M annual pool and 5% penetration = $6M ARR are the thesis's explicitly labeled illustration, not a verified market count or forecast. The model's Base Q4 2027 ARR is ≈0.31% of that illustrative pool — arithmetic only, **not a market-share claim**. Vendor top-down forecasts disagree (~3× on 2025 base) and are not used.
- Model simplifications: flat monthly spend; same-quarter pilot-to-Team conversion; churn on beginning logos; no collection lag, working capital, taxes, capex or financing; no individual salaries or hiring offers modeled (envelopes include people costs). The JAK1–Crohn showcase is a curated public-record snapshot, not a live LLM run or clinical evidence.
- **Workbook:** 8 sheets (`README`, `Assumptions`, `Use_of_Funds`, `Pricing_and_Units`, `Revenue_Model`, `Runway`, `Sensitivity`, `Sources_and_Caveats`), 971 live formulas, zero formula errors; recalculated and checked in LibreOffice with scenario-switch and input-change tests. Only blue/yellow input cells, sensitivity axes and two labeled market-context illustration inputs should be edited.
