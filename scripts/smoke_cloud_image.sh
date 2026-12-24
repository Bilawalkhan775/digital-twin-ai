#!/usr/bin/env bash
# Check the cloud image offline under the initial Cloud Run sizing.
set -euo pipefail
image="${1:?Usage: bash scripts/smoke_cloud_image.sh IMAGE}"
container="$(docker run -d --network none --cpus 1 --memory 2g --memory-swap 2g \
  -e PORT=8080 -e HF_HUB_OFFLINE=1 -e CONVERSATION_SECRET=ci-only-not-a-real-secret-1234567890 "$image")"
trap 'docker rm -f "$container" >/dev/null' EXIT

for attempt in $(seq 1 60); do
  running="$(docker inspect --format '{{.State.Running}}' "$container")"
  health="$(docker inspect --format '{{.State.Health.Status}}' "$container")"
  if [ "$running" = true ] && [ "$health" = healthy ]; then
    echo "Cloud image is healthy with network disabled, 1 CPU, and 2 GiB RAM."
    exit 0
  fi
  if [ "$running" != true ] || [ "$health" = unhealthy ]; then
    break
  fi
  sleep 5
done

docker logs --tail 100 "$container"
echo "Cloud image failed offline readiness verification." >&2
exit 1
