#!/bin/bash

# Test the Claude API
curl https://api.anthropic.com/v1/messages \
        --header "x-api-key: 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" \
        --header "anthropic-version: 2023-06-01" \
        --header "content-type: application/json" \
        --data \
    '{
        "model": "claude-sonnet-4-20250514",
        "max_tokens": 1024,
        "messages": [
            {"role": "user", "content": "Hello, world"}
        ]
    }'