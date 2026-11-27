# Recipe overlap and similarity-gated examples

This study asks whether a verified example helps Luna on a closely related hidden recipe, whether an unrelated example slows discovery, and whether a cosine cutoff improves the decision about when to show a card.

## Cases and retrieval

Every Minecraft trial has one custom order with one ingredient from each of four shelves. There are six choices per shelf. The student sees the sum of the four correct ranks. Each actual crafting attempt reveals how many choices matched. The Minecraft server independently verifies delivery. One order per trial makes the decision to show a card a single treatment.

The bank contains eight recipes Astra independently crafted in the archived worked-example study. The same archive can regenerate the bank and prove every card. Every new target differs from every bank recipe. The nearest card either shares exactly two ingredient choices with the target or shares none. Shelf ordering is randomized by kitchen.

The retrieval vector is a binary encoding of eight public menu labels. Cosine similarity is the number of labels in common divided by eight. The top-scoring archived card is retrieved, with ties resolved by card ID. The scorer reads only public labels and IDs. The labels are synthetic, and the benchmark intentionally makes overlap more common at higher scores while keeping both overlap types in the midrange. Each split has three targets at each of the eight scores. From low to high, the numbers of two-ingredient matches in those groups are 0, 0, 1, 1, 2, 2, 3, and 3. Success remains an observed Minecraft outcome.

## Calibration, tuning, and held-out run

Six independent Luna kitchens determine the shared attempt budget. At eight attempts, keep the budget if two to four of six finish. Use ten if zero or one finish. Use six if five or six finish. Attempts start on a fixed 15-second cadence. Each decision has a 2,500-token input-plus-output ceiling, including any example.

For cutoff tuning, run 24 targets twice with the same Luna configuration, once with the nearest archived recipe and once from scratch. Cards list the earlier ingredients and explain that the current recipe may differ. Compare every observed cutoff from 0.125 through 1.0 and a never-show policy. A cutoff is inclusive. The cutoffs can be evaluated from paired tuning outcomes because each case has one initial exposure decision. Select the cutoff that solves the most tuning recipes. Among tied cutoffs, prefer showing fewer cards, then lower mean time through finish or cutoff.

Freeze that cutoff before running the separate set of 24 held-out targets. Each held-out kitchen runs with three conditions in balanced order:

| Condition | Material |
| --- | --- |
| From scratch | Current clues and the student’s own feedback |
| Always show | The same information and the top archived recipe |
| Similarity gate | The same information, with the top archived recipe supplied only when it reaches the frozen cutoff |

For the twelve held-out recipes with exactly two shared choices, run two additional matched diagnostic conditions. One gives the same card and identifies the two specific ingredients confirmed to carry over. The other gives a wholly unrelated card with zero ingredient overlap and zero matching labels, in the same format as the unconfirmed nearest card. Choosing this deliberately unrelated diagnostic uses known overlap. Retrieval and threshold decisions continue to use public labels alone. These two controls were fixed before evaluating the tuning outcomes.

## Outcomes

The primary outcome is successful delivery within the calibrated budget. Report matched differences for each comparison with descriptive paired bootstrap intervals. For usefulness, record the paired delivery change and the seconds saved through finish or cutoff at every cosine value and overlap level. Report the descriptive rank correlation between cosine and observed usefulness. Show the tuning curve, the live held-out performance, and the cutoff’s exposure rate. A held-out replay from the always-show and from-scratch arms is a separate check of the frozen policy.

Time through cutoff includes unfinished trials at the full limit. Attempt counts, provider failures, median request times and total tokens help explain the results. The estimated cutoff applies to this bank, public-label vector, and target mixture. Synthetic tag relevance lets the study vary overlap cleanly. It does not estimate a production embedding threshold.
