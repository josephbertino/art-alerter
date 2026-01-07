# Anthropic SDK

**Review the SDK Github: https://github.com/anthropics/anthropic-sdk-python**

- Every SDK has a beta namespace that is available for accessing new features that Anthropic releases in beta versions. Use this in conjunction with beta headers to access these features. Refer to each SDK's GitHub repository for specific usage examples.
- The primary API is the Messages API (POST /v1/messages) for conversational interactions.
- But there are other APIs. Maybe I just haven't found the right one!

## **api.md**
- So far it just seems like I still want to either
(a) use a Skill
(b) cache my prompt and upload a file, or make multiple successive calls


## **tools.md**
- It looks like tools can either be python functions that I define, OR pre-built tools within Anthropic.
- Also, passing those tools does not guarantee that they will be called, it's just making them available.
- There's the use of the `@beta_tool` decorator that I need to figure out.

## API Options
- Message Batches API: Process large volumes of Messages requests asynchronously with 50% cost reduction (POST /v1/messages/batches)
- Messages API: Send messages to Claude for conversational interactions (POST /v1/messages)
    - This is what I am currently using, but maybe it's not optimal
- Skills API: Create and manage custom agent skills (POST /v1/skills, GET /v1/skills)
    - So I CAN access the skills! Somehow