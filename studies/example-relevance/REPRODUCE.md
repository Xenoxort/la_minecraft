# Reproduce the recipe relevance and cutoff experiment

Use the [prepared MineCollab archive and Docker image](../recipe-transfer/REPRODUCE.md). The archive contains `server.jar`, `server.properties`, and `Superflat`. The key file is the private OpenAI API configuration used for GPT-6 Luna.

```bash
set -e -o pipefail
study=studies/example-relevance
container=minecollab-example-relevance
world_path=/absolute/path/to/server_data
key_path=/absolute/path/to/private/keys.json
artifacts=$(mktemp -d)
mkdir "$artifacts/donor"
tar -xzf studies/worked-examples/evidence.tar.gz -C "$artifacts/donor"
python3 -B "$study/study.py" bank "$artifacts/donor" "$artifacts/bank.json"
docker run -d --name "$container" --init --cap-drop=ALL \
  --security-opt=no-new-privileges --memory=6400m --cpus=4 --pids-limit=768 \
  hells-kitchen-pilot:sandbox sleep infinity
docker exec "$container" mkdir -p /tmp/relevance-world /tmp/relevance-run /app/"$study" \
  /app/studies/recipe-transfer /app/studies/common-hidden /app/studies/communication-timing /app/studies/hells-kitchen-schedules
COPYFILE_DISABLE=1 tar -C "$world_path" -cf - server.jar server.properties Superflat |
  docker exec -i "$container" tar --no-same-owner -xf - -C /tmp/relevance-world
docker exec -i "$container" sh -c 'umask 077; cat >/tmp/relevance-keys.json' < "$key_path"
for file in "$study/study.py" studies/recipe-transfer/{run.py,bot.mjs,scenario.py,analyze.py} \
  studies/common-hidden/run.py studies/communication-timing/run.py studies/hells-kitchen-schedules/warm_bundle.py; do
  docker cp "$file" "$container:/app/$file"
done
docker exec "$container" python -B /app/studies/hells-kitchen-schedules/warm_bundle.py /tmp/relevance-world
root=/tmp/relevance-run
docker cp "$artifacts/bank.json" "$container:$root/bank.json"
docker exec "$container" python -B "/app/$study/study.py" run /tmp/relevance-probe "$root/bank.json" --phase probe --servers 1 --lanes 1
docker exec "$container" python -B "/app/$study/study.py" run "$root/cal" "$root/bank.json" --phase cal --servers 1 --lanes 6
docker exec "$container" python -B "/app/$study/study.py" budget "$root/cal" "$root/bank.json" "$root/budget.json"
docker exec "$container" python -B "/app/$study/study.py" run "$root/tune" "$root/bank.json" --phase tune --budget "$root/budget.json"
docker exec "$container" python -B "/app/$study/study.py" select "$root/tune" "$root/bank.json" "$root/policy.json" "$root/budget.json"
docker exec "$container" python -B "/app/$study/study.py" run "$root/test" "$root/bank.json" --phase test --budget "$root/budget.json" --policy "$root/policy.json"
mkdir "$artifacts/results"
docker cp "$container:$root/." "$artifacts/results"
python3 -B "$study/report.py" "$artifacts/results" > "$artifacts/results.json"
docker exec "$container" unlink /tmp/relevance-keys.json
docker stop "$container"
docker rm "$container"
```

A live rerun can select a different cutoff because model responses vary. Inspect an infrastructure error and then rerun the relevant phase in the same sandbox. Existing verified terminal records are reused.

## Replay the archived evidence offline

```bash
study=studies/example-relevance
raw=$(mktemp -d)
tar -xzf "$study/evidence.tar.gz" -C "$raw"
python3 -B "$study/report.py" "$raw" > "$raw/regenerated.json"
cmp "$raw/regenerated.json" "$study/results.json"
# With Matplotlib installed
python3 -B "$study/plot.py" "$raw/regenerated.json" "$raw/retrieval-relevance"
```

The replay reconstructs the scenario, the tuning optimum, the exact prompts, and each observed delivery. The report contains a per-target record of public similarity, ingredient overlap, the observed effect of revealing the card, and the outcome of the live gated arm.
