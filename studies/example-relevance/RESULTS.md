# Recipe overlap and the similarity cutoff

**Tuning picked 0.25. From scratch had the best held-out delivery rate.** Confirming two reusable ingredients cut the time to solve the same twelve recipes by 37 seconds on average.

## What ran

The study reused eight recipe cards verified during GPT-6.2 Astra’s earlier Minecraft donor runs. New GPT-6 Luna cooks solved hidden four-ingredient recipes. Six independent calibration runs finished within eight attempts, so the prescribed budget for tuning and held-out trials was six attempts over 90 seconds. A real Minecraft crafting table produced the food, and a separate server command checked the delivery chest.

Each target and bank recipe had eight public menu labels. The retrieval score was cosine similarity on binary label vectors. A score of 0.25 means two matching labels. The study assigned labels so higher scores were more likely to indicate exactly two shared ingredients. The score used the labels alone. Ingredients and target solutions were available to the evaluator for verification and the diagnostic controls.

## Selecting the cutoff

The cutoffs below use paired observations on 24 tuning recipes. A policy selects that recipe’s observed always-show arm if its score reaches the cutoff, and its observed from-scratch arm otherwise.

| Minimum cosine | Cards shown | Recipes delivered |
| --- | ---: | ---: |
| 0.125, always show | 24/24 | 16/24 |
| **0.25** | **21/24** | **16/24** |
| 0.375 | 18/24 | 14/24 |
| 0.5 | 15/24 | 14/24 |
| 0.625 | 12/24 | 14/24 |
| 0.75 | 9/24 | 14/24 |
| 0.875 | 6/24 | 15/24 |
| 1.0 | 3/24 | 15/24 |
| Never show | 0/24 | 15/24 |

The prespecified rule prioritized deliveries, then showing fewer cards. It picked 0.25 because that cutoff tied always-show with three fewer exposures. Dropping one tuning recipe at a time picked 0.25 in 20 of 24 sensitivity fits and never-show in four. The chosen value was frozen before starting the held-out kitchens.

## Held-out result

| Policy | Cards shown | Deliveries | Mean time through finish or cutoff |
| --- | ---: | ---: | ---: |
| From scratch | 0/24 | **20/24** | 76.5 s |
| Always show nearest card | 24/24 | 14/24 | 75.0 s |
| Show at cosine ≥ 0.25 | 21/24 | 16/24 | 74.6 s |

The live gate delivered two more recipes than always-show and four fewer than from scratch. The paired delivery difference for gate versus from scratch was −16.7 percentage points, with a descriptive 95% bootstrap interval from −37.5 to +4.2. Replaying the same frozen gate with the two held-out control outcomes yielded 15 of 24 deliveries. That replay and the live gate both trailed from scratch. Unfinished trials contribute 90 seconds to the elapsed-time mean.

Cosine tracked true ingredient overlap by construction, with a Spearman correlation of 0.73 on both splits. The correlation between cosine and *the observed delivery change when showing a card* was −0.22 in tuning and +0.19 in held-out. For time saved it was −0.07 and +0.04, respectively. Each score bin contains three recipes per split. This score predicted relatedness more reliably than it predicted usefulness. The per-recipe scores, overlaps, observed outcomes, and differences are available in the [machine-readable results](results.json).

## What carried over

The following conditions share the same twelve held-out target recipes. For each, the nearest card contained exactly two ingredients that really carried over.

| What Luna received | Deliveries | Mean time through finish or cutoff |
| --- | ---: | ---: |
| From scratch | 9/12 | 80.1 s |
| Nearby card with two unmarked shared ingredients | 7/12 | 76.4 s |
| Unrelated card with zero shared ingredients | 9/12 | 77.6 s |
| Nearby card with the two shared ingredients confirmed | **10/12** | **42.8 s** |

Confirming which ingredients carried over saved **37.3 seconds** per recipe relative to from scratch, with a descriptive 95% bootstrap interval of 21.6 to 51.9 seconds saved. It also saved 33.5 seconds relative to showing the same nearby card with no confirmation. The confirmed condition supplies reliable information about two choices, while the gate supplies an unconfirmed recipe. In kitchen 9142, the cook needed five attempts from scratch and one with confirmation.

Unrelated cards had mixed effects. On the other twelve targets, where the nearest card itself shared zero ingredients, showing it reduced deliveries from **11/12 to 7/12**. In the matched diagnostic above, selecting a wholly unrelated card for the same targets as the nearby-card comparison gave **9/12**, equal to from scratch. The evidence supports a cost in some kitchens and little evidence of consistent harm from every unrelated card.

## Interpretation and verification

The clearest gain came from a reliable identification of the reusable parts. Close-looking cards with unmarked overlap delivered no comparable advantage. The 0.25 cutoff is the tuning winner for this eight-card bank and synthetic vector, while no unconfirmed-card policy beat from scratch on held-out delivery. A production embedding cutoff requires its own labeled cases and fresh validation.

The 48 scored tuning runs and 96 held-out runs took 17 minutes and 3 seconds in Docker, including the two tuning retries. Two initial tuning attempts produced a client/server delivery discrepancy. Both raw attempts were retained, and both were rerun after adding a fresh chest read. The revised physical probe passed and every held-out trial finished with independent server verification. Six tuning and eight held-out decision calls timed out. The confirmations had none. Typical model requests and fresh chest interactions fit within the fixed 15-second decision cadence. The model’s number of guesses was the main limit on finishing time.

[Figure](retrieval-relevance.pdf) · [Protocol](PROTOCOL.md) · [Reproduction](REPRODUCE.md) · [Raw evidence](evidence.tar.gz)

The archive contains the original verified recipe bank, the budget and policy files, and every scored trial with its prompts, test actions, feedback, and server chest read. The two invalid tuning attempts and their original server logs are included for audit.
