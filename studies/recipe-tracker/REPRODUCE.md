# Reproduce the live recipe tracker comparison

Use the archive and sandbox setup in the [relevance reproduction guide](../example-relevance/REPRODUCE.md). Name the container `minecollab-recipe-tracker` and use `/tmp/tracker-world` and `/tmp/tracker-keys.json` as the container archive and private configuration. Create the paths below before copying. The input bank comes from the original relevance evidence archive.

```bash
set -e -o pipefail
container=minecollab-recipe-tracker
study=studies/recipe-tracker
output=$(mktemp -d)
tar -xOf studies/example-relevance/evidence.tar.gz ./bank.json > "$output/bank.json"
docker exec "$container" mkdir -p /tmp/tracker-run /app/"$study" /app/studies/example-relevance
for file in "$study"/{run_study.py,report.py} studies/recipe-transfer/{bot.mjs,tracker.mjs,run.py,analyze.py,scenario.py} \
  studies/example-relevance/{study.py,diagnose.py}; do
  docker cp "$file" "$container:/app/$file"
done
docker cp "$output/bank.json" "$container:/tmp/tracker-run/bank.json"
docker exec "$container" python -B "/app/$study/run_study.py" /tmp/tracker-probe /tmp/tracker-run/bank.json --phase probe --servers 1 --lanes 4
docker exec "$container" python -B "/app/$study/run_study.py" /tmp/tracker-run/study /tmp/tracker-run/bank.json
docker cp "$container:/tmp/tracker-run/study" "$output/study"
python3 -B "$study/report.py" "$output/study" "$output/bank.json" > "$output/results.json"
docker exec "$container" unlink /tmp/tracker-keys.json
docker stop "$container"
docker rm "$container"
```

## Replay archived results without credentials

```bash
study=studies/recipe-tracker
raw=$(mktemp -d)
tar -xzf "$study/evidence.tar.gz" -C "$raw"
python3 -B "$study/report.py" "$raw/study" "$raw/bank.json" > "$raw/recomputed.json"
cmp "$raw/recomputed.json" "$study/results.json"
# With Matplotlib installed
python3 -B "$study/plot.py" "$raw/recomputed.json" "$raw/live-tracker"
```

The replay independently checks public-only retrieval, each tracker recommendation, whether a passed or overridden model proposal could split the candidates, and every physical Minecraft delivery. Luna’s live decisions may vary across reruns. Decision cadence and attempt budgets stay fixed.
