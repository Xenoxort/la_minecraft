# A candidate tracker improved Luna’s live recipe discovery

Luna delivered **22 of 24 recipes with the tracker**, compared with **15 of 24 from scratch**. Using an archived recipe as a tie-break raised the observed result to **24 of 24**. The automatic tracker using the same retrieval rule delivered **23 of 24** without model calls.

## What retrieval is based on

The bank contains eight recipes that Astra physically crafted and the Minecraft server verified during the earlier donor experiment. Each target and archived recipe has eight public menu labels. The system encodes those labels as binary vectors and retrieves the recipe with the highest cosine. With eight distinct labels on both records, the score is the number of matching labels divided by eight. These are the synthetic menu labels from the [relevance study](../example-relevance/RESULTS.md).

The retrieved ingredients become a preference between **equally informative probes**. The current rank-sum clue and the current kitchen’s crafting feedback determine which candidates survive. A shelf value becomes confirmed only when every surviving recipe agrees on it. The tracker runs the same elimination logic in both assisted arms, and the prompts show only that live state and a recommended test. Every retrieval run used its top card as a tie-break.

## Live results

The 24 targets are the relevance study’s held-out kitchens. This study uses fresh Minecraft worlds and the same targets, public clues, six-attempt limit and 90-second clock across all four conditions. A full match produced food at the Minecraft crafting table, and the server independently checked the delivered item in its chest.

| Condition | Deliveries | Mean time through finish or cutoff | Mean physical tests | Total model tokens |
| --- | ---: | ---: | ---: | ---: |
| Luna alone | 15/24 | 76.6 s | 5.25 | 131,906 |
| Luna plus tracker | 22/24 | 64.2 s | 5.04 | 77,415 |
| Luna plus tracker and retrieval | 24/24 | 58.4 s | 4.67 | 75,007 |
| Automatic tracker and retrieval | 23/24 | 55.8 s | 4.58 | 0 |

The tracker raised Luna’s paired delivery rate by **29.2 percentage points**, with a descriptive 95% bootstrap interval of +8.3 to +50.0. The mean time fell by 12.4 seconds, with a paired interval of 4.8 to 20.5 seconds saved. The tracker consumed 41% fewer model tokens. It automatically completed 13 forced moves in the tracker arm and 10 in the tracker-plus-retrieval arm. All successful model requests in the assisted arms proposed informative moves, so the fallback that replaces a noninformative suggestion was unused in these scored runs.

Adding retrieval yielded two extra deliveries and a mean 5.8 seconds saved relative to the tracker alone. The delivery interval of 0 to +20.8 percentage points and timing interval from 1.4 seconds slower to 12.7 seconds faster make the incremental gain uncertain. Across the 24 kitchens the archive changed four initial recommendations. The two extra finishes occurred on `9150` at cosine 0.375 with two shared ingredients, and `9162` at cosine 0.5 with zero shared ingredients. Both kitchens had a different initial recommendation with retrieval. Different first guesses can change the search path even when the archived recipe contributes no correct ingredient. The student’s later proposals also varied between runs.

## What the live verification established

Every one of the automatic tracker’s 110 physical tests matched the corresponding test and exact-match score from the earlier offline simulation, in the same order. Its 23 deliveries were therefore a live confirmation of that algorithm on this benchmark. In `9140`, both assisted Luna runs used a final forced craft to deliver the recipe. The automatic arm followed a different search path and reached the cutoff.

The restarted 96-trial study took 8 minutes and 3 seconds. The first launch hit three automatic attempts before the crafting bench had loaded. The run was restarted with a readiness check that verifies the bot’s position, table, delivery chest, and supplies before starting any clock. The three failing setup logs and the interrupted runner log are archived separately from the scored runs. All scored kitchens reached a server-verified terminal state. Three solo requests timed out. Excluding those three matched kitchens still leaves gains of five deliveries with the tracker and six with tracker plus retrieval across the remaining 21. Median completed model decision times were 5.35 seconds alone and 2.57–2.59 seconds with assistance. The median physical action and scheduling overhead was 0.23–0.27 seconds. The 15-second cadence and the number of tests drove most of the wall time.

This is a controlled test of symbolic recipe search on one bank and one tool interface. The larger improvement comes from tracking live evidence and acting on a uniquely determined recipe. The smaller difference between the two assisted Luna arms estimates retrieval’s contribution under the tie-break rule. Since the automatic tracker also uses retrieval, the comparison with it addresses whether Luna adds value on top of that exact solver.

[Figure](live-tracker.pdf) · [Protocol](PROTOCOL.md) · [Reproduction](REPRODUCE.md) · [Per-trial results](results.json) · [Evidence archive](evidence.tar.gz)
