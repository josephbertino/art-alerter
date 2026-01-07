# Notes

## Links
- Prompt Engineering : https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/overview

## TODO

[] Resolve the problem where the model sometimes returns extranneous information in the response, e.g. when it reasons that an exhibition does not meet the criteria
    - Check `art_alerter.log` for examples
    [] improve the filtering of the respose

[] Reduce the sleep from 1 minute to something shorter, without running into rate limit issues again

[] The sonnet-4 model was picking up expired exhibitions. That's kind of disappointing. Try running again with sonnet-4-5

[] What was the total token usage and cost for a single run of 17 artists? Is this normal?