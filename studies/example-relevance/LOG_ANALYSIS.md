# Why recipe examples failed and how to make the knowledge actionable

The logs show two distinct problems. Recipe cards pulled Luna toward ingredients from the old recipe, and worked examples did little to help it remember and act on the evidence in the current recipe. Confirmed ingredients helped when the cook could apply them as constraints.

I audited 132 student runs, comprising the 36 worked-example runs and the 96 held-out relevance runs. Both original result files reproduced from their archived Minecraft evidence before this analysis. The audit reconstructs all recipe candidates that fit the public rank-sum clue and observed match counts. Confirmed ingredients restrict those candidates only where the prompt explicitly supplies them.

## What went wrong in the logs

**Archived recipes biased the first test.** Across the same 24 targets, showing a recipe card raised the number of **incorrect choices taken from that card** from 0.42 to 1.33 per first test. This uses the same archived card as a comparison even when the cook never saw it. On the twelve two-ingredient overlap recipes, the corresponding values were 0.33 and 1.42. Seeing the card encouraged copying unreliable parts alongside reusable ones.

Across the 24 always-show runs, Luna selected nine archived shelf values that prior feedback had already ruled out. Some choices outside the current candidate set can still be informative probes. In `9148-always`, turn 5 is a clear mistake. Luna described its guess as consistent with all feedback, selected the archived shelf B value that both remaining candidates excluded, and got a score that left both candidates alive. In `9158-always`, Luna explicitly used a first test close to the archive, carrying over two wrong choices. That trial also lost its final two turns to request timeouts, so its unfinished result has another documented cause.

**Luna missed answers it already had enough evidence to infer.** In the Astra worked-example arm, five unfinished orders had exactly one viable recipe while at least one turn remained. The from-scratch and Luna-example arms had one such order each. In the Astra arm, 45 decision turns started with a uniquely determined order. Luna tested a forced answer on 12, made an incompatible guess for a forced order on 12, and worked on another order on 21. These are decision opportunities and can count the same open order on several turns.

- In `8058-astra_examples`, order `o2` was uniquely determined after turn 18 as `[2, 4, 2, 6]`. Luna used turns 19 and 20 on two other orders and delivered nothing.
- In `8059-astra_examples`, order `o3` was uniquely determined after turn 16 as `[6, 4, 4, 2]`. Luna used all four remaining turns on `o2` and delivered nothing.
- In `9156-confirmed`, the two supplied facts and four tests uniquely determined `[2, 6, 3, 1]`. Luna continued to describe eliminated pairs as possible and used both remaining turns without crafting the answer. The same kind of filtering error occurred in `9155-confirmed`.

The two zero-delivery worked-example runs completed every model request and physical test. The single-order phase also had timeouts, including the last turn of `9145-solo`, where a forced answer was available. The audit records non-action separately from a wrong decision.

**The worked examples showed early search more often than completion.** Both packs walked through the first three tests of each donor order. In each pack only one of four examples reached a correct craft within those steps. Both packs added 502 opening input tokens compared with from scratch and had the same 909-token opening prompts. The logs establish state-tracking and action-selection errors. They leave open whether the excerpt length or the added context caused those errors.

## How to use the knowledge

Store reusable ingredients as **structured claims about a specific shelf**, with their source and the condition under which they apply to the new dish. Pass verified ingredients as hard constraints. Give an unconfirmed past recipe less influence by using it only to break ties between equally informative tests. The public clue and current feedback always determine what remains possible.

Track those possibilities programmatically after every test. If an order has one remaining recipe, make that the next craft. In the four-order task, finish a determined order before starting another search. Otherwise pick a test that separates the surviving candidates into different feedback groups. Keep the latest candidate count and recommended action in Luna’s view, instead of asking it to recompute the entire ledger from example prose every turn.

## Offline policy check on the same held-out recipes

The simulator sees public clues and a function that gives the same exact-match feedback as Minecraft. Only the feedback function uses the hidden target. The policy considers candidates that satisfy the public constraints and chooses the test that minimizes expected remaining search. It makes no model calls and uses the same six-attempt limit. This checks the algorithm on the archived targets. Actual Luna performance and wall-clock time still require live measurement.

| Offline policy | Recipes | Solved | Total attempts |
| --- | ---: | ---: | ---: |
| Public clues and feedback tracker | 24 | 22 | 122 |
| Same tracker with the archived card as a tie-break | 24 | 23 | 110 |
| Tracker using feedback only, on the twelve overlap recipes | 12 | 11 | 57 |
| Same tracker with confirmed ingredients, on those same twelve | 12 | **12** | **43** |

Confirming two ingredients reduced the initial search from 125–146 candidates to 2–6, with a median of five. The confirmed policy used 14 fewer attempts on those twelve recipes. The unconfirmed tie-break produced one more success than feedback alone in this sample. On zero-overlap recipes, both simulated policies solved 11 of 12. That is descriptive evidence for using archive knowledge conservatively under a verifier.

The immediate live comparison would hold the same targets and budgets fixed and compare Luna alone, Luna with the feedback tracker, and Luna with the tracker plus verified shelf constraints. The deterministic tracker also provides a clear reference for this arithmetic task.

## Reproduce the audit

```bash
worked=$(mktemp -d)
relevance=$(mktemp -d)
tar -xzf studies/worked-examples/evidence.tar.gz -C "$worked"
tar -xzf studies/example-relevance/evidence.tar.gz -C "$relevance"
python3 -B studies/worked-examples/report.py "$worked" > "$worked/summary.json"
cmp "$worked/summary.json" studies/worked-examples/results.json
python3 -B studies/example-relevance/report.py "$relevance" > "$relevance/summary.json"
cmp "$relevance/summary.json" studies/example-relevance/results.json
python3 -B studies/example-relevance/diagnose.py "$worked" "$relevance" > "$relevance/log-diagnosis.json"
cmp "$relevance/log-diagnosis.json" studies/example-relevance/log-diagnosis.json
```

The [machine-readable audit](log-diagnosis.json) contains the per-trial counts, forced choices and missed actions, first guesses that matched the archive, and complete simulated testing sequences. Trial identifiers above name the corresponding folders inside the two original evidence archives.
