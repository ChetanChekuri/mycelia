# Mycelia run report

**Goal:** Is there clinical evidence that IDH1 is a valid drug target for acute myeloid leukemia?

Cycles: 3 · artifacts: 12 · skills induced: 0 · elapsed: 309.3s

**Decision dossier:** [dossier.md](dossier.md) · [dossier.html](dossier.html) · [evidence.json](evidence.json)

**Provider** codex · ChatGPT plan · **Model calls** 46 · **Stop reason** cycle limit reached

**Jobs** 9 completed · 0 failed · 0 cancelled · 10 open questions

**Distinct results supporting admitted or deferred claims** 3 · **Repeats skipped** 0 · **Cycles since new data** 2

## Admitted findings

### Ivosidenib is indicated for IDH1-mutated AML  `find-0008`

The FDA label identifies ivosidenib as an inhibitor of mutant IDH1 and indicates it for adults with relapsed or refractory AML carrying a susceptible IDH1 mutation detected by an FDA-approved test. This supports IDH1 as a drug target in that population and setting.

- score: 0.99
- review: The cited FDA label directly identifies ivosidenib as a mutant IDH1 inhibitor and indicates it for adults with susceptible IDH1-mutated relapsed or refractory AML, providing clinical target-validity evidence in that population.
- tool: `openfda_label`
- source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=65d254c0-67ad-42c4-b972-ad463b755b2d
- quote (verified against tool result): "TIBSOVO is indicated for the treatment of adult patients with relapsed or refractory acute myeloid leukemia (AML) with a susceptible isocitrate dehydrogenase-1 (IDH1) mutation as detected by an FDA-approved test"

### Olutasidenib is indicated for IDH1-mutated AML  `find-0009`

The FDA label describes olutasidenib as an inhibitor of mutated IDH1 and indicates it for adults with relapsed or refractory AML carrying a susceptible IDH1 mutation detected by an FDA-approved test. This also supports IDH1 as a drug target in that population and setting.

- score: 0.99
- review: The FDA label identifies olutasidenib as a mutated IDH1 inhibitor and indicates it for adults with relapsed or refractory AML carrying a susceptible IDH1 mutation, directly supporting IDH1 as a drug target in that population.
- tool: `openfda_label`
- source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=4a0c7c8b-b95f-455d-9600-b7351e4397fe
- quote (verified against tool result): "REZLIDHIA is an isocitrate dehydrogenase-1 (IDH1) inhibitor indicated for the treatment of adult patients with relapsed or refractory acute myeloid leukemia (AML) with a susceptible IDH1 mutation as detected by an FDA-approved test."

### Boxed warning for potentially fatal differentiation syndrome  `find-0020`

The FDA label carries a boxed warning that differentiation syndrome can be fatal during olutasidenib treatment. This qualifies the safety case for IDH1 inhibition in AML; it does not contradict the indicated use.

- score: 0.99
- review: The cited label explicitly warns that potentially fatal differentiation syndrome can occur with olutasidenib, a drug indicated for susceptible IDH1-mutated AML, making this a material safety qualification.
- tool: `openfda_label`
- source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=4a0c7c8b-b95f-455d-9600-b7351e4397fe
- quote (verified against tool result): "Differentiation syndrome, which can be fatal, can occur with REZLIDHIA treatment."

### Fatal differentiation syndrome warning  `find-0026`

The FDA label carries a boxed warning that differentiation syndrome in AML can be fatal, a material safety limitation for ivosidenib use in AML even though it does not refute the reported EFS result.

- score: 0.99
- review: The cited FDA label explicitly warns that differentiation syndrome in AML can be fatal, supporting a material safety limitation for ivosidenib.
- tool: `openfda_label`
- source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=65d254c0-67ad-42c4-b972-ad463b755b2d
- quote (verified against tool result): "can be fatal. Symptoms may include fever, dyspnea, hypoxia"

### Ivosidenib plus azacitidine improved event-free survival  `find-0011`

In the phase 3 trial in previously untreated IDH1-mutated AML, the posted primary EFS result reported a difference of 0.33 (95% CI 0.16 to 0.69; p=0.0011) for ivosidenib plus azacitidine versus placebo plus azacitidine. The result excerpt does not provide numeric response-rate, duration-of-response, or overall-survival outcomes.

- score: 0.98
- review: The cited phase 3 results report a statistically significant event-free-survival benefit for ivosidenib plus azacitidine in previously untreated IDH1-mutated AML.
- tool: `clinicaltrials_results`
- source: https://clinicaltrials.gov/study/NCT03173248
- quote (verified against tool result): "difference 0.33, 95% CI 0.16 to 0.69, p=0.0011"

### Fatal differentiation syndrome warning  `find-0022`

The FDA label carries a boxed warning that differentiation syndrome in AML and MDS can be fatal. This materially qualifies the safety case for ivosidenib, though it does not by itself refute IDH1 as a target.

- score: 0.98
- review: The cited FDA label warns that differentiation syndrome in AML and MDS can be fatal, supporting a material safety qualification for ivosidenib.
- tool: `openfda_label`
- source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=65d254c0-67ad-42c4-b972-ad463b755b2d
- quote (verified against tool result): "Patients treated with TIBSOVO have experienced symptoms of differentiation syndrome, which can be fatal."

### AGILE event-free survival  `find-0018`

In the phase 3 AGILE study, ivosidenib plus azacitidine was reported with an event-free survival difference of 0.33 (95% CI 0.16 to 0.69; p=0.0011) versus placebo plus azacitidine. This supports IDH1 as a drug target in AML. The returned results did not include numerical response rate, duration of response, or overall survival values.

- score: 0.97
- review: The phase 3 AGILE results report a statistically significant event-free survival difference for ivosidenib plus azacitidine in previously untreated IDH1-mutated AML, providing clinical evidence relevant to IDH1 target validity.
- tool: `clinicaltrials_results`
- source: https://clinicaltrials.gov/study/NCT03173248
- quote (verified against tool result): "difference 0.33, 95% CI 0.16 to 0.69, p=0.0011"

## Other review decisions

- **reject** `find-0012` Ivosidenib was associated with durable remissions in relapsed or refractory AML — no tool call produced this — model assertion, not a retrieved fact
- **reject** `find-0013` Reported treatment-related adverse events were infrequent in the relapsed or refractory study — no tool call produced this — model assertion, not a retrieved fact
- **reject** `find-0014` Adverse-event patterns differed in the ivosidenib and azacitidine phase 3 combination — no tool call produced this — model assertion, not a retrieved fact
- **reject** `find-0019` AGILE adverse-event pattern — no tool call produced this — model assertion, not a retrieved fact
- **reject** `find-0028` IDH mutations have a proleukemogenic mechanism in AML — no tool call produced this — model assertion, not a retrieved fact

## Caveats

Every result here is a computational hypothesis. Database lookups are as
reliable as their source; predicted properties are surrogate models with
wide error bars; nothing here has been tested in a wet lab. Findings marked
**(ungrounded)** came from a model assertion with no tool call behind them
and should be treated as unverified.
