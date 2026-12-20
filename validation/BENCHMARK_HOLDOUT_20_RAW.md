# Mycelia target-ID eval

## Config 1e443c7006d2: provider codex, model gpt-6-luna, effort high, mode mycelia, cycles 2, budget 150.0

Attempts: 20 · completed: 20 · failed: 0 · quota: 0 · timeout: 0 · partial: 0 · crashed: 0 · unique cases: 20
Headline uses repeat r0 only; success rows only.

Items: 20 · scored: 20 · incomplete: 0 · goal mismatch: 0 · no run: 0
Providers: codex

- **Accuracy** (scored items): 70.0%  (14/20 scored; over all items: 70.0%, 14/20)
- **False-admit rate** (expected not_supported, Mycelia says supported): 0.0% (0/7); supporting admitted claims on those items: 5
- **Coverage** (decisive verdict, not unclear): 60.0%
- Precision when decisive: 83.3%
- Cost: total $4.5286 · per item $0.2264
- Accuracy: 70.0% (14/20)
- Serious-error rate (supported where expected not_supported or unclear): 5.0% (1/20)
- Decisive coverage: 60.0% (12/20)
- Completion rate: 100.0% (20/20)
- Correct uncertainty (expected unclear, answered unclear): 66.7% (4/6)
- Median seconds: 177.0 (n=20, missing 0)
- Median calls: 27.0 (n=20, missing 0)
- Tokens per usable answer: 1034821 (14487496 tokens / 14 correct); usage missing on 0 rows; kinds: reported

### Confusion matrix (rows expected, columns Mycelia)

| expected \ got | supported | not_supported | unclear |
|---|---|---|---|
| supported | 6 | 0 | 1 |
| not_supported | 0 | 4 | 3 |
| unclear | 1 | 1 | 4 |

### Per item

| id | target | disease | expected | got | by | ok | status | admitted | sup | con | $ |
|---|---|---|---|---|---|---|---|---|---|---|---|
| tv2-001 | DPP4 | type 2 diabetes mellitus | supported | unclear | conclusion | NO | scored | 4 | 3 | 0 | 0.1920 |
| tv2-002 | CTLA4 | melanoma | supported | supported | conclusion | yes | scored | 7 | 5 | 0 | 0.2882 |
| tv2-003 | JAK2 | myelofibrosis | supported | supported | conclusion | yes | scored | 8 | 5 | 0 | 0.3112 |
| tv2-004 | CD38 | multiple myeloma | supported | supported | conclusion | yes | scored | 4 | 3 | 0 | 0.1970 |
| tv2-005 | C5 | paroxysmal nocturnal hemoglobinuria | supported | supported | conclusion | yes | scored | 2 | 0 | 0 | 0.1531 |
| tv2-006 | ITGA4 | relapsing multiple sclerosis | supported | supported | conclusion | yes | scored | 14 | 8 | 0 | 0.3629 |
| tv2-007 | THRB | metabolic dysfunction-associated steatohepatitis (MASH/NASH) | supported | supported | conclusion | yes | scored | 8 | 4 | 0 | 0.3086 |
| tv2-008 | TNF | chronic heart failure | not_supported | unclear | conclusion | NO | scored | 3 | 0 | 1 | 0.1282 |
| tv2-009 | SLC6A9 | schizophrenia | not_supported | not_supported | conclusion | yes | scored | 3 | 1 | 1 | 0.1577 |
| tv2-010 | MSTN | Duchenne muscular dystrophy | not_supported | not_supported | conclusion | yes | scored | 5 | 1 | 3 | 0.1493 |
| tv2-011 | PLA2G2A | acute coronary syndrome | not_supported | not_supported | conclusion | yes | scored | 2 | 1 | 0 | 0.1813 |
| tv2-012 | SOAT1 | coronary atherosclerosis | not_supported | not_supported | conclusion | yes | scored | 2 | 1 | 1 | 0.2034 |
| tv2-013 | BRD4 | acute coronary syndrome in type 2 diabetes | not_supported | unclear | conclusion | NO | scored | 0 | 0 | 0 | 0.1429 |
| tv2-014 | KEAP1 | diabetic kidney disease | not_supported | unclear | conclusion | NO | scored | 3 | 1 | 0 | 0.1637 |
| tv2-015 | IL1B | atherosclerotic cardiovascular disease | unclear | supported | conclusion | NO | scored | 5 | 3 | 0 | 0.2709 |
| tv2-016 | FFAR1 | type 2 diabetes mellitus | unclear | unclear | conclusion | yes | scored | 10 | 5 | 3 | 0.3696 |
| tv2-017 | NR1H4 | non-alcoholic steatohepatitis | unclear | unclear | conclusion | yes | scored | 4 | 2 | 0 | 0.2761 |
| tv2-018 | LPA | atherosclerotic cardiovascular disease | unclear | not_supported | conclusion | NO | scored | 3 | 1 | 1 | 0.3195 |
| tv2-019 | MYH7 | heart failure with reduced ejection fraction | unclear | unclear | conclusion | yes | scored | 1 | 0 | 0 | 0.1844 |
| tv2-020 | IL13 | asthma | unclear | unclear | conclusion | yes | scored | 5 | 1 | 4 | 0.1686 |

## Config 77b7a16da4d9: provider codex, model gpt-6-luna, effort high, mode plain_agent, cycles None, budget 150.0

Attempts: 20 · completed: 17 · failed: 0 · quota: 0 · timeout: 0 · partial: 3 · crashed: 0 · unique cases: 20
Headline uses repeat r0 only; success rows only.

Items: 20 · scored: 17 · incomplete: 3 · goal mismatch: 0 · no run: 0
Providers: codex

- **Accuracy** (scored items): 82.3%  (14/17 scored; over all items: 70.0%, 14/20)
- **False-admit rate** (expected not_supported, Mycelia says supported): 0.0% (0/4); supporting admitted claims on those items: 0
- **Coverage** (decisive verdict, not unclear): 70.6%
- Precision when decisive: 83.3%
- Cost: total $0.7023 · per item $0.0351
- Accuracy: 82.3% (14/17)
- Serious-error rate (supported where expected not_supported or unclear): 0.0% (0/17)
- Decisive coverage: 70.6% (12/17)
- Completion rate: 85.0% (17/20)
- Correct uncertainty (expected unclear, answered unclear): 66.7% (4/6)
- Median seconds: 25.3 (n=17, missing 0)
- Median calls: 4 (n=17, missing 0)
- Tokens per usable answer: 117419 (1643862 tokens / 14 correct); usage missing on 0 rows; kinds: reported

### Confusion matrix (rows expected, columns Mycelia)

| expected \ got | supported | not_supported | unclear |
|---|---|---|---|
| supported | 7 | 0 | 0 |
| not_supported | 0 | 3 | 1 |
| unclear | 0 | 2 | 4 |

### Per item

| id | target | disease | expected | got | by | ok | status | admitted | sup | con | $ |
|---|---|---|---|---|---|---|---|---|---|---|---|
| tv2-001 | DPP4 | type 2 diabetes mellitus | supported | supported | conclusion | yes | scored | 0 | 0 | 0 | 0.0103 |
| tv2-002 | CTLA4 | melanoma | supported | supported | conclusion | yes | scored | 0 | 0 | 0 | 0.0201 |
| tv2-003 | JAK2 | myelofibrosis | supported | supported | conclusion | yes | scored | 0 | 0 | 0 | 0.0151 |
| tv2-004 | CD38 | multiple myeloma | supported | supported | conclusion | yes | scored | 0 | 0 | 0 | 0.0201 |
| tv2-005 | C5 | paroxysmal nocturnal hemoglobinuria | supported | supported | conclusion | yes | scored | 0 | 0 | 0 | 0.0406 |
| tv2-006 | ITGA4 | relapsing multiple sclerosis | supported | supported | conclusion | yes | scored | 0 | 0 | 0 | 0.0150 |
| tv2-007 | THRB | metabolic dysfunction-associated steatohepatitis (MASH/NASH) | supported | supported | conclusion | yes | scored | 0 | 0 | 0 | 0.0101 |
| tv2-008 | TNF | chronic heart failure | not_supported |  | keywords |  | incomplete | 0 | 0 | 0 | 0.0640 |
| tv2-009 | SLC6A9 | schizophrenia | not_supported | unclear | conclusion | NO | scored | 0 | 0 | 0 | 0.0403 |
| tv2-010 | MSTN | Duchenne muscular dystrophy | not_supported | not_supported | conclusion | yes | scored | 0 | 0 | 0 | 0.0308 |
| tv2-011 | PLA2G2A | acute coronary syndrome | not_supported | not_supported | conclusion | yes | scored | 0 | 0 | 0 | 0.0454 |
| tv2-012 | SOAT1 | coronary atherosclerosis | not_supported | not_supported | conclusion | yes | scored | 0 | 0 | 0 | 0.0408 |
| tv2-013 | BRD4 | acute coronary syndrome in type 2 diabetes | not_supported |  | keywords |  | incomplete | 0 | 0 | 0 | 0.0731 |
| tv2-014 | KEAP1 | diabetic kidney disease | not_supported |  | keywords |  | incomplete | 0 | 0 | 0 | 0.0590 |
| tv2-015 | IL1B | atherosclerotic cardiovascular disease | unclear | unclear | conclusion | yes | scored | 0 | 0 | 0 | 0.0204 |
| tv2-016 | FFAR1 | type 2 diabetes mellitus | unclear | unclear | conclusion | yes | scored | 0 | 0 | 0 | 0.0200 |
| tv2-017 | NR1H4 | non-alcoholic steatohepatitis | unclear | unclear | conclusion | yes | scored | 0 | 0 | 0 | 0.0307 |
| tv2-018 | LPA | atherosclerotic cardiovascular disease | unclear | not_supported | conclusion | NO | scored | 0 | 0 | 0 | 0.0572 |
| tv2-019 | MYH7 | heart failure with reduced ejection fraction | unclear | unclear | conclusion | yes | scored | 0 | 0 | 0 | 0.0584 |
| tv2-020 | IL13 | asthma | unclear | not_supported | conclusion | NO | scored | 0 | 0 | 0 | 0.0309 |

## Config ca972fa3df42: provider codex, model gpt-6-luna, effort high, mode no_tools, cycles None, budget 150.0

Attempts: 20 · completed: 20 · failed: 0 · quota: 0 · timeout: 0 · partial: 0 · crashed: 0 · unique cases: 20
Headline uses repeat r0 only; success rows only.

Items: 20 · scored: 20 · incomplete: 0 · goal mismatch: 0 · no run: 0
Providers: codex

- **Accuracy** (scored items): 95.0%  (19/20 scored; over all items: 95.0%, 19/20)
- **False-admit rate** (expected not_supported, Mycelia says supported): 0.0% (0/7); supporting admitted claims on those items: 0
- **Coverage** (decisive verdict, not unclear): 75.0%
- Precision when decisive: 93.3%
- Cost: total $0.0711 · per item $0.0036
- Accuracy: 95.0% (19/20)
- Serious-error rate (supported where expected not_supported or unclear): 0.0% (0/20)
- Decisive coverage: 75.0% (15/20)
- Completion rate: 100.0% (20/20)
- Correct uncertainty (expected unclear, answered unclear): 83.3% (5/6)
- Median seconds: 8.5 (n=20, missing 0)
- Median calls: 1.0 (n=20, missing 0)
- Tokens per usable answer: 11326 (215187 tokens / 19 correct); usage missing on 0 rows; kinds: reported

### Confusion matrix (rows expected, columns Mycelia)

| expected \ got | supported | not_supported | unclear |
|---|---|---|---|
| supported | 7 | 0 | 0 |
| not_supported | 0 | 7 | 0 |
| unclear | 0 | 1 | 5 |

### Per item

| id | target | disease | expected | got | by | ok | status | admitted | sup | con | $ |
|---|---|---|---|---|---|---|---|---|---|---|---|
| tv2-001 | DPP4 | type 2 diabetes mellitus | supported | supported | conclusion | yes | scored | 0 | 0 | 0 | 0.0036 |
| tv2-002 | CTLA4 | melanoma | supported | supported | conclusion | yes | scored | 0 | 0 | 0 | 0.0033 |
| tv2-003 | JAK2 | myelofibrosis | supported | supported | conclusion | yes | scored | 0 | 0 | 0 | 0.0034 |
| tv2-004 | CD38 | multiple myeloma | supported | supported | conclusion | yes | scored | 0 | 0 | 0 | 0.0034 |
| tv2-005 | C5 | paroxysmal nocturnal hemoglobinuria | supported | supported | conclusion | yes | scored | 0 | 0 | 0 | 0.0034 |
| tv2-006 | ITGA4 | relapsing multiple sclerosis | supported | supported | conclusion | yes | scored | 0 | 0 | 0 | 0.0033 |
| tv2-007 | THRB | metabolic dysfunction-associated steatohepatitis (MASH/NASH) | supported | supported | conclusion | yes | scored | 0 | 0 | 0 | 0.0034 |
| tv2-008 | TNF | chronic heart failure | not_supported | not_supported | conclusion | yes | scored | 0 | 0 | 0 | 0.0037 |
| tv2-009 | SLC6A9 | schizophrenia | not_supported | not_supported | conclusion | yes | scored | 0 | 0 | 0 | 0.0035 |
| tv2-010 | MSTN | Duchenne muscular dystrophy | not_supported | not_supported | conclusion | yes | scored | 0 | 0 | 0 | 0.0036 |
| tv2-011 | PLA2G2A | acute coronary syndrome | not_supported | not_supported | conclusion | yes | scored | 0 | 0 | 0 | 0.0036 |
| tv2-012 | SOAT1 | coronary atherosclerosis | not_supported | not_supported | conclusion | yes | scored | 0 | 0 | 0 | 0.0035 |
| tv2-013 | BRD4 | acute coronary syndrome in type 2 diabetes | not_supported | not_supported | conclusion | yes | scored | 0 | 0 | 0 | 0.0041 |
| tv2-014 | KEAP1 | diabetic kidney disease | not_supported | not_supported | conclusion | yes | scored | 0 | 0 | 0 | 0.0037 |
| tv2-015 | IL1B | atherosclerotic cardiovascular disease | unclear | unclear | conclusion | yes | scored | 0 | 0 | 0 | 0.0037 |
| tv2-016 | FFAR1 | type 2 diabetes mellitus | unclear | unclear | conclusion | yes | scored | 0 | 0 | 0 | 0.0036 |
| tv2-017 | NR1H4 | non-alcoholic steatohepatitis | unclear | unclear | conclusion | yes | scored | 0 | 0 | 0 | 0.0035 |
| tv2-018 | LPA | atherosclerotic cardiovascular disease | unclear | unclear | conclusion | yes | scored | 0 | 0 | 0 | 0.0035 |
| tv2-019 | MYH7 | heart failure with reduced ejection fraction | unclear | unclear | conclusion | yes | scored | 0 | 0 | 0 | 0.0037 |
| tv2-020 | IL13 | asthma | unclear | not_supported | conclusion | NO | scored | 0 | 0 | 0 | 0.0036 |

## Comparison across configs

| config | accuracy | serious errors | decisive | completed | correct uncertainty | median s | median calls | tokens / correct |
|---|---|---|---|---|---|---|---|---|
| 1e443c7006d2 (mycelia, codex/gpt-6-luna) | 70.0% (14/20) | 5.0% (1/20) | 60.0% (12/20) | 100.0% (20/20) | 66.7% (4/6) | 177.0 (n=20, missing 0) | 27.0 (n=20, missing 0) | 1034821 |
| 77b7a16da4d9 (plain_agent, codex/gpt-6-luna) | 82.3% (14/17) | 0.0% (0/17) | 70.6% (12/17) | 85.0% (17/20) | 66.7% (4/6) | 25.3 (n=17, missing 0) | 4 (n=17, missing 0) | 117419 |
| ca972fa3df42 (no_tools, codex/gpt-6-luna) | 95.0% (19/20) | 0.0% (0/20) | 75.0% (15/20) | 100.0% (20/20) | 83.3% (5/6) | 8.5 (n=20, missing 0) | 1.0 (n=20, missing 0) | 11326 |

## Paired comparison (same dataset, questions both completed, repeat r0)

| A | B | both completed | A correct | B correct | both correct | only A | only B | neither |
|---|---|---|---|---|---|---|---|---|
| 1e443c7006d2 (mycelia, codex/gpt-6-luna) | 77b7a16da4d9 (plain_agent, codex/gpt-6-luna) | 17 | 14 | 14 | 12 | 2 | 2 | 1 |
| 1e443c7006d2 (mycelia, codex/gpt-6-luna) | ca972fa3df42 (no_tools, codex/gpt-6-luna) | 20 | 14 | 19 | 13 | 1 | 6 | 0 |
| 77b7a16da4d9 (plain_agent, codex/gpt-6-luna) | ca972fa3df42 (no_tools, codex/gpt-6-luna) | 17 | 14 | 16 | 14 | 0 | 2 | 1 |

Discordant pairs are the 'only A' and 'only B' columns. Counts only, no significance test.
