# Live recipe tracker and archived recipe retrieval

Can a candidate tracker improve Luna’s performance on real Minecraft crafting, and does a retrieved recipe improve the same tracker?

The study reruns the 24 held-out single-order kitchens from the relevance study in fresh Minecraft worlds. The same shelves, public rank-sum clue, six attempts, 90-second cutoff, physical tools, and 2,500-token per-request cap apply within each match. Every order has four unknown ingredients. A physical test gives the exact number of shelf matches. Minecraft produces the food on a full match, and the server independently reads the delivery chest. A rehearsal uses one separate calibration recipe from the previous study. The trial clock starts after the bot sees its table and delivery chest and has all supplies.

## Conditions

| Arm | Who chooses the test |
| --- | --- |
| Luna alone | Luna reads the clues and observed results and chooses each test. |
| Luna plus tracker | Luna sees the exact remaining candidate count, any shelf values shared by every candidate, and the tracker’s recommended test. |
| Luna plus tracker and retrieval | The same controller can use a retrieved recipe to break ties between equally informative recommendations. |
| Automatic tracker and retrieval | The tracker chooses each test directly, without a model call. |

Every sequence of the four arms is used exactly once across the 24 puzzles. The controller does not use any confirmed-ingredient hints from the earlier experiment. Tracker arms craft a singleton automatically. When multiple candidates remain, the guided arms let Luna’s proposal through if it divides the candidates into different possible feedback groups. A completed model request that suggests a noninformative test is logged and replaced with the tracker recommendation. Requests that time out remain missed actions. The automatic reference uses the recommendation for every test.

## Retrieval and verification

The bank contains eight recipes Astra physically crafted in an earlier donor cohort. The query consists of eight public menu labels. The lookup uses cosine similarity of their binary label vectors, equivalent here to shared labels divided by eight, and picks the top card. The labels come from the synthetic metadata in the relevance study. No validation score cutoff is used. The archived ingredients are mapped into the current kitchen’s shelf ranks and are never copied into the prompt.

The tracker enumerates only the ingredients permitted by the public clue and the exact feedback from actual previous tests. An ingredient becomes confirmed for the current target when every remaining candidate agrees on its shelf value. The reference card does not remove any candidate. The tracker scores every remaining candidate as a probe by the expected number of possibilities it leaves after a wrong answer, with a solved answer ending search. Retrieval only prefers greater archived overlap at equal information score. Lexicographic ordering provides a reproducible final tie-break. An independent Python replay rebuilds each prompt, verification state, recommendation, automatic action and server delivery from the archive.

## Outcomes

Report paired success at six attempts and mean time through finish or cutoff, with all incomplete trials contributing 90 seconds. Report physical tests, API timeouts, token use, automatic assignments and replaced proposals. The primary comparisons are Luna with the tracker versus Luna alone, and the tracker with retrieval versus the same tracker alone. The automatic arm quantifies what the exact puzzle solver can do in the actual Minecraft environment. The comparison reuses the same target family and bank as the previous offline audit, so it is a live validation on known benchmark targets.
