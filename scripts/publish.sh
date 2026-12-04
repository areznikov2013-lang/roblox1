#!/usr/bin/env bash
set -euo pipefail

place_file=${1:?Pass the built Roblox place file}
place_id=${ROBLOX_PLACE_ID:?Set ROBLOX_PLACE_ID in GitHub Actions variables}
: "${ROBLOX_API_KEY:?Set ROBLOX_API_KEY in GitHub Actions secrets}"
[[ $place_id =~ ^[1-9][0-9]*$ ]] || { echo "Invalid Place ID" >&2; exit 1; }
[[ -s $place_file ]] || { echo "Missing or empty place file" >&2; exit 1; }
case "$place_file" in
  *.rbxl)  mime=application/octet-stream ;;
  *.rbxlx) mime=application/xml ;;
  *) echo "Expected a .rbxl or .rbxlx place file" >&2; exit 1 ;;
esac

api=https://apis.roblox.com/assets/v1
header="x-api-key: $ROBLOX_API_KEY"
request=$(printf '{"assetId":%s,"assetType":"Place","published":true}' "$place_id")
operation=$(curl --silent --show-error --fail-with-body --max-time 120 \
  --request PATCH --header "$header" --form-string "request=$request" \
  --form "fileContent=@$place_file;type=$mime" "$api/assets/$place_id") || {
  echo "Roblox rejected the upload: $operation" >&2
  exit 1
}
path=$(jq -er '.path | select(type == "string" and test("^operations/[A-Za-z0-9_-]+$"))' <<< "$operation")
echo "Waiting for Roblox $path"

for ((attempt=1; attempt<=60; attempt++)); do
  status=$(curl --silent --show-error --fail-with-body --retry 3 --max-time 20 \
    --header "$header" "$api/$path") || {
    echo "Could not read $path: $status" >&2
    exit 1
  }
  if jq -e '.error != null' <<< "$status" >/dev/null; then
    jq -c '.error' <<< "$status" >&2
    exit 1
  fi
  if jq -e '.done == true' <<< "$status" >/dev/null; then
    revision=$(jq -er --arg asset "assets/$place_id" \
      '.response | select(.path == $asset and .isPublished == true) | .revisionId | select(. != null)' <<< "$status")
    echo "Published place $place_id, revision $revision"
    exit 0
  fi
  sleep 5
done
echo "Timed out waiting for $path. Check the place version in Creator Dashboard." >&2
exit 1
