#!/bin/bash
# Uploads one file to the signed URL that Linear's prepare_file_upload returned.
# usage: upload.sh <file> '<uploadRequest.url>'
# Prints the HTTP status: 200 means the file is in Linear.
set -euo pipefail
f="$1"; url="$2"
name=$(basename "$f")
size=$(stat -c '%s' "$f")
type=$(file --mime-type -b "$f")
curl -s -o /dev/null -w '%{http_code}\n' -X PUT --data-binary @"$f" \
  -H "content-type: $type" \
  -H "cache-control: public, max-age=31536000" \
  -H "x-goog-content-length-range: $size,$size" \
  -H "Content-Disposition: attachment; filename=\"$name\"" \
  "$url"
