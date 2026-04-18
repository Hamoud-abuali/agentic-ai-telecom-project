#!/bin/bash

MESSAGE="$*"

if [ -z "$MESSAGE" ]; then
  echo 'Usage: ./zero-send-text.sh "your message here"'
  exit 1
fi

curl -X POST http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d "{
    \"model\": \"llama3.2:1b\",
    \"messages\": [
      {\"role\": \"user\", \"content\": \"$MESSAGE\"}
    ],
    \"stream\": false
  }"
