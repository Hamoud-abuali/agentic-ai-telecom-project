#!/bin/bash

FILE_PATH="$1"
TARGET="$2"

if [ -z "$FILE_PATH" ] || [ -z "$TARGET" ]; then
  echo "Usage: ./zero-send-file.sh <file-path> <target>"
  exit 1
fi

if [ ! -f "$FILE_PATH" ]; then
  echo "Error: file not found: $FILE_PATH"
  exit 1
fi

curl -X POST http://localhost:8000/send-file \
  -F "file=@${FILE_PATH}" \
  -F "sender=zeroclaw" \
  -F "target=${TARGET}"
