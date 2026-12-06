# Competency questions

What the bulk fuel study asks, and what each mapping answers. Each question is written once here, with why it
matters and each mapping's answer in full; the query that asks it in a mapping's terms is in that mapping's
`queries/`. `tests/test_study_questions.py` checks that every query runs on its mapping.

| | Question | SCRO, as is | SCRO, with fixes |
|---|---|---|---|
| [CQ-003](CQ-003.md) | Which refinery batches contributed to the fuel now in T3? | RB-101, RB-102; misses the Korean RB-201 | see CQ-007 |
| [CQ-004](CQ-004.md) | Is the fuel the same after a regrade? After a downgrade? | Same fuel, classified by both grades; a regrade and a downgrade look identical | not yet asked |
| [CQ-005](CQ-005.md) | Which portion does a sample represent, and how much? | The whole tank's fuel over two months; "how much" has no term | not yet asked |
| [CQ-006](CQ-006.md) | Who owned, had custody of, and was accountable for T1's fuel on a day? | Custody and the officer by date; no owner | not yet asked |
| [CQ-007](CQ-007.md) | Which refineries, in which countries, contributed fuel to a tank? | can't be asked | T3: Texas and, after R-004, South Korea |
| [CQ-008](CQ-008.md) | Where did each refinery's fuel go, and when? | can't be asked | Every portion from each lot, in date order |
| [CQ-009](CQ-009.md) | How much of a portion came from each input of its mixing? | can't be asked | The fuel sold: 57% Texas, 43% Korean |

The questions come from Sam Eskew's [question bank](question-bank.md), which drafted 21 questions for tracing
countable items, bulk fuel, and grain. CQ-003 to CQ-006 were written first, for SCRO, as is; CQ-007 to CQ-009 came
with SCRO, with fixes, which can follow material back through receipts and injections and maps the gallons.
