# Reflection

# **Need to analyze how many tokens are used per artist search, and whether I can cache any**
- One query, One artist
- One POST to the ap1 /messages
- Total Token Cost: $0.22
- 69,843 tokens
    - Uncached Input tokens: 69,171
    - Output tokens: 672
- None of the inputs were cached
- This seems like an ungodly amount of tokens for a simple query. Is my prompt even that long? 
- Ok so my 2500 character prompt would be about 800 tokens. I am guessing that most of the other token consumption occurs during the web searching, since the agent is inputting results from a web query... and that potentially is a lot of data to parse.
- A ha. So if Claude's estimate that the tokens consumed per web search is 2k--8k, then a 5-search job could hit 40k... but that still does not account for the 70k token hit I incurred... something else is happening.

# **Hitting Web Search Rate Limit after just 4~5 artists**
I'm really frustrated right now with this. I did not expect to be hitting the rate limit so soon. Especially since for each artist the search number is capped at 5.
What happens if I just put a delay of 1 minute between artists?
What will be token usage be then?
