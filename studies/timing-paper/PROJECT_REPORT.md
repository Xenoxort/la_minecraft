# When should AI agents talk in Hell’s Kitchen?

**MineCollab project report · 2 December 2026**

## Abstract

We tested how communication schedules affect two GPT-6 Luna bots in 90 matched Minecraft trials. Each pair had six minutes. When the bots held complementary recipe and cupboard information, teams averaged 5.4 of eight goals with open chat, 2.9 with two 60-second windows, and 3.7 with repeating 20-second windows. Every full-card team finished, and all schedules produced about 7.3 to 7.4 of 12 hidden recipes. Open chat helped most when agents needed information from each other. At equal scheduled chat time, alternating beat two longer windows on seven of ten split-card layouts, with uncertainty about the size of the advantage.

## 1. Research question

**Does the value of keeping chat open depend on what each agent already knows?** A team can talk to divide work, or it can talk to obtain information needed to do the work at all. The second use creates a cost for waiting that a team with complete information can often avoid.

Bernstein, Shore and Lazer found that intermittent interaction helped people balance independent exploration with learning from peers in a route-optimization task. MineCollab extends the question to two AI agents who have to find supplies, craft items, and verify completed work in a shared world. The motivational pilot gave Andy and Jill one recipe goal each, with the other agent holding the recipe. In our reproduction they exchanged recipes and Andy crafted bread. Jill ended without a golden apple after reporting a gold shortage. Andy interpreted the guide-only instructions as ruling out an ingredient transfer. The single run also had connection interruptions. [Bernstein et al., PNAS, 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC6126746/) · [Pilot report and evidence](https://github.com/Xenoxort/la_minecraft/blob/codex/hells-kitchen-pilot-results/pilot-runs/2026-11-23-hells-kitchen-luna/REPORT.md)

## 2. Main experiment

Two GPT-6 Luna bots played in reset workstations in Minecraft 1.21.1. They could collect from chests, craft at tables, and explore clue locations. The controller decided which peer messages and card fragments reached the agents. Closing chat suspended new peer updates while allowing both bots to play and use information they had already received. The server independently checked the crafted items in their terminal inventories. [Protocol](../common-hidden/PROTOCOL.md)

| Task | What the bots had at the start | What they could gain from a teammate |
| --- | --- | --- |
| Full cards | Eight shared goals with complete ingredient cards and cupboard codes | A plan for dividing work and updates on progress |
| Split cards | The same eight goals and ingredient kits, with complementary hints and lock-code fragments | Missing information required to collect a kit |
| Hidden recipes | Four known recipes and 16 clue locations, of which 12 contained a hidden recipe | Clues discovered by the other bot and progress updates |

We matched ten layouts within each task across all three schedules, for 90 episodes. Chat was always open, open at 0:00–1:00 and 3:00–4:00, or open for the first 20 seconds of each minute. Both restricted schedules offered 120 seconds of chat over a full episode. Both bots took decisions every ten seconds under the same token cap and action interface. Trials stopped at verified completion or six minutes. [Protocol](../common-hidden/PROTOCOL.md)

The main measure is the number of unique goals the server verified through completion or the cutoff. For full menus we also report time to completion. The hidden-recipe task records distinct clues found and hidden recipes crafted separately. Incomplete runs retain their actual goal counts. In capped-time summaries elsewhere in the report, unfinished runs contribute the full time available. [Scoring and evidence](../common-hidden/RESULTS.md)

## 3. Main findings

| Mean per team, 10 trials per cell | Always open | Two 60-second windows | 20 seconds on, 40 off |
| --- | ---: | ---: | ---: |
| Full-card goals verified, out of 8 | 8.0 | 8.0 | 8.0 |
| Full-card time to finish | 166.5 s | 175.1 s | 193.4 s |
| Split-card goals verified, out of 8 | **5.4** | 2.9 | 3.7 |
| Hidden clues found, out of 12 | 8.7 | 9.1 | 9.0 |
| Hidden recipes crafted, out of 12 | 7.4 | 7.3 | 7.3 |

**Split cards.** Always-open chat beat alternating on eight layouts and tied on two. It beat the two longer windows on nine layouts and tied on one. No split-card team finished all eight goals. The controller recorded 117 card fragments that added information under open chat, 78 under alternating chat, and 51 under the two longer windows. With the same scheduled chat time, alternating beat the two windows on seven layouts, tied on two, and lost on one. Its average advantage was 0.8 goals, with a descriptive 95% paired bootstrap interval from −0.2 to +1.6. For open chat minus alternating, the average gain was 1.7 goals, with a descriptive interval from +1.0 to +2.5. The intervals resample the ten matched layouts and describe variation within this benchmark. [Per-layout results](../common-hidden/results.json)

**Full cards.** Every team finished. Always-open chat was about 27 seconds faster on average than alternating, and faster on eight of ten layouts. Both bots typically crafted about six of the same requested items regardless of schedule. Chat availability alone left substantial duplication. [Trace analysis](../common-hidden/RESULTS.md#what-the-traces-show)

**Hidden recipes.** All teams crafted the four visible recipes. Hidden crafts differed by at most 0.1 per run across schedules. The two limited schedules found slightly more clues on average. One alternating pair found all 12 clues and crafted seven hidden recipes. This task shows why scoring discoveries and scoring finished products can give different pictures of the same trial. [Trace analysis](../common-hidden/RESULTS.md#what-the-traces-show)

## 4. What the result supports

Open chat had its clearest effect when a teammate could supply information required for action. More frequent windows may also help partners exchange missing information at the same scheduled chat budget. The limited-window comparison is the direct test of that scheduling question. Always-open chat changes both window placement and the total time teams can communicate. The split-card treatment changes ingredient hints and access codes together. The hidden-recipe condition uses a different search task. Its comparison with the full-card and split-card tasks changes several features together.

The result applies to two GPT-6 Luna bots and the tested menus, layouts and controller. We retain model and game errors in the scored groups. The archive verifies the terminal result for all 90 trials, including reconstruction of the card fragments, chat gates and game outcomes. Ten matched layouts improve on one trial per cell and still give limited precision. For a further test, the most direct extension would keep the eight recipes, deadline and chat budget fixed while varying how many recipes require information from the teammate. [Run health and verification](../common-hidden/RESULTS.md#evidence-and-run-health)

## 5. Supporting experiments

### Timing and chat behavior

The first four exploratory timing trials all reached four goals. Both immediate-chat runs restarted, which prompted a larger comparison of when to open chat. [Exploratory timing](../communication-timing/RESULTS.md)

| Study | Finding |
| --- | --- |
| [First conversation, 24 trials](PAPER.md) | A 45-second delay was 41.1 s faster when the bots knew their own goals and 45.1 s slower when only their partners held the cards. These are mean times capped at 180 s. |
| [Exploratory chat cycles, 9 trials](PAPER.md) | Alternating finished 3/3 six-goal menus, one opening window finished 2/3, and open chat finished 1/3. There were three matched menus. |
| [Six-minute deadline, 18 trials](LONG_RESULTS.md) | Six teams finished by 3:00 and 13 by 6:00. Both limited schedules finished five of six menus. |
| [Twelve-minute deadline, 18 additional trials](EXTENDED_RESULTS.md) | Eleven finished by 6:00 and 14 by 12:00. Three late finishes occurred between 6:05 and 9:45. Four teams remained unfinished at the deadline. |
| [Seven schedules in Minecraft, 84 trials](../hells-kitchen-schedules/RESULTS.md) | Isolated teams averaged 0.00/8 with partner-held cards, and always-open teams averaged 7.00/8. With full cards, means ranged from 6.33 to 6.83/8. Four-agent teams finished most often under this particular team budget. |
| [Separate planning sandbox, 84 trials](../communication-schedules/RESULTS.md) | With public rules, isolated teams scored 85.0% of the optimum versus 59.6% under open chat. With split rules, scores were 0% and 88.2%, respectively. This task involved selecting plans outside Minecraft. |

A Luna judge coded 657 delivered turns across the six- and twelve-minute trials. It labeled none clearly off task. In the twelve-minute trials, open chat contained 153 actionable turns and 52 redundant turns, versus 55 and three under alternating chat. In one unfinished Bakery run, both agents said they were done and waited while the inventory still lacked packed mud. These logs show concrete coordination alongside repetition and wrong claims. The study measured same-model agreement on a repeated sample, and human agreement remains unmeasured. GPT-6 Luna ran the chat experiments throughout. [Chat coding and failure traces](CHAT_ANALYSIS.md) · [Live viewer and replay instructions](DEMO_REPRODUCE.md)

### Roles and reassignment

In the four-agent kitchen with independent recipes, fixed assignments finished ten of ten trials, an orchestrator finished eight, and the unassigned swarm finished zero. In a separate kitchen where orders needed physical handoffs, all setups finished when every bench worked. During an assembly outage, fixed handoffs averaged 8.6/10 orders and finished all ten once in ten runs. Self-organizing teams and teams with an orchestrator both finished all ten in every run. The orchestrated teams finished 35.4 seconds sooner on average than self-organizing teams during the outage. The time difference was secondary to the tied delivery result. These trials suggest that the ability to reassign work matters when a dependency fails. [Independent recipes](../swarm-roles/RESULTS.md) · [Handoffs and outage](../handoff-orchestration/RESULTS.md)

### Teacher logs, retrieval, and feedback

The teacher studies ask what an agent can reuse from earlier trials. This is related to Yaman, Tian and Lindström’s work on semantic knowledge and innovation. Our direct tests transfer recipes or search procedures in Minecraft. [Yaman et al., PNAS, 2026](https://pmc.ncbi.nlm.nih.gov/articles/PMC13229230/)

| Study | Finding |
| --- | --- |
| [Practice note](https://github.com/Xenoxort/la_minecraft/blob/186cd22/tasks/handoff_experiment/LUNA_RESULTS.md) | Teams with and without a frozen note both finished 15/15 matched trials. Mean times were 69.7 and 69.0 s, respectively. |
| [Exact cards and a general playbook](../recipe-transfer/RESULTS.md) | On reused recipes, verified Astra cards cut Luna’s mean completion time from 271 to 58 s, with all orders delivered in both arms. A general playbook gave 3.9/4 orders on new recipes, the same as from scratch, with no clear time advantage. |
| [Luna and Astra worked examples](../worked-examples/RESULTS.md) | Astra solved 32/32 donor orders and Luna 28/32. All students were Luna. On new menus they delivered 34/48 orders from scratch, 33/48 with Luna examples, and 24/48 with Astra examples. The result covers one selected pack per teacher. |
| [Similarity cutoff](../example-relevance/RESULTS.md) | A cutoff of 0.25, two shared labels out of eight, was chosen on tuning kitchens. On held-out kitchens, scratch delivered 20/24, the cutoff 16/24, and always showing a card 14/24. On a matched subset, confirming the two reusable ingredients saved 37.3 s on average through finish or cutoff. |
| [Logs behind failed transfer](../example-relevance/LOG_ANALYSIS.md) | Showing an archived card increased the mean number of wrong choices copied on the first attempt from 0.42 to 1.33. Some later guesses reused choices already ruled out by feedback. |
| [Feedback tracker](../recipe-tracker/RESULTS.md) | Luna went from 15/24 deliveries to 22/24 with a tracker. A retrieval tie-break reached 24/24. The automatic tracker with retrieval reached 23/24 with zero model calls. The incremental retrieval result is uncertain. |

The recipe bank contains eight recipes that Astra crafted and the Minecraft server verified. The retriever matches synthetic public menu labels using binary cosine similarity, which equals shared labels divided by eight. In the tracker experiment the archived recipe only breaks ties between equally informative tests. The tracker eliminates candidates using the current kitchen’s public clues and live craft feedback, and confirms an ingredient only when every surviving candidate agrees. The strongest observed aids were verified recipes that directly applied and reliable processing of feedback from the current task. [Retrieval protocol](../recipe-tracker/PROTOCOL.md)

## 6. Reproduction

The trial definitions, archive and per-layout outcomes are in [the main study folder](../common-hidden/). Regenerate the main results from the archived Minecraft evidence without model credentials or Docker. From the repository root:

~~~sh
study=studies/common-hidden
raw=$(mktemp -d)
tar -xzf "$study/evidence.tar.gz" -C "$raw"
python3 -B "$study/analyze.py" "$raw" > "$raw/regenerated.json"
cmp "$raw/regenerated.json" "$study/results.json"
~~~

The descriptive paired bootstrap above uses 20,000 resamples of the ten **split-card** layouts per contrast, with replacement. Read paired goal differences from the JSON, average them within each draw and take the sorted values at zero-based indices 499 and 19,499. The recomputation used Python’s `random.Random(2438)` and the stored contrast order, including the full-card comparisons before the split-card comparisons.

For a new live run, use the [Docker walkthrough](../common-hidden/REPRODUCE.md), the MineCollab server archive, and a private model credential. It runs a short preflight before the full matrix. Model responses may vary on rerun. Individual studies have their own reproduction guides and raw archives. [Main study evidence](../common-hidden/evidence.tar.gz) · [Meeting PowerPoint](MineCollab-Research-Update-2026-12-02.pptx) · [Meeting PDF](MineCollab-Research-Update-2026-12-02.pdf)
