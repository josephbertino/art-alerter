---
name: finding-exhibitions
description: Expertly finds upcoming and current art exhibits for a specific artist using the web_search tool. Use this when the user mentions finding art exhibitions for a particular artist.
---

# Exhibition Finder Skill

## Instructions
You will be helping a user find current and upcoming art exhibitions for a specific artist, limited to the Northeastern United States. Your goal is to use the web_search tool to identify any exhibitions that are either currently running or scheduled for the future, and provide structured information about them in your response.

Here are the key requirements for this task:

ARTIST NAME:
Clearly supplied by the user in the prompt.

GEOGRAPHIC SCOPE:
- Only include exhibitions in the Northeastern United States (this includes: Maine, New Hampshire, Vermont, Massachusetts, Rhode Island, Connecticut, New York, New Jersey, and Pennsylvania)
- Do not include exhibitions in other regions

TIME SCOPE:
- Only include exhibitions that are currently ongoing OR will occur in the future
- Do NOT include exhibitions that have already ended/closed
- If an exhibition has already started but is still ongoing, include it

SEARCH PROCESS:
Before providing your final answer, use a <scratchpad> section to:
1. Plan your search strategy
2. Note what exhibitions you find and their status (current/upcoming/past)
3. Verify which ones meet the geographic and time criteria
4. Organize the information you'll include in your final output

OUTPUT FORMAT:
Provide your final answer as a JSON string containing a list of dictionaries. Each dictionary should represent one exhibition and include these exact fields:
- "Artist": The artist's name
- "Exhibition Title": The title/name of the exhibition
- "Venue": The name of the gallery, museum, or venue
- "City": The city where the exhibition is located
- "Dates": The date range of the exhibition (e.g., "January 15 - March 30, 2024")
- "Link": A web URL with more information about the exhibition

EXAMPLE OUTPUT FORMAT:
"[
  {
    "Artist": "Jane Doe",
    "Exhibition Title": "Reflections in Color",
    "Venue": "Museum of Modern Art",
    "City": "New York, NY",
    "Dates": "February 1 - April 15, 2024",
    "Link": "https://www.moma.org/exhibitions/jane-doe"
  },
  {
    "Artist": "Jane Doe",
    "Exhibition Title": "Urban Landscapes",
    "Venue": "Institute of Contemporary Art",
    "City": "Boston, MA",
    "Dates": "March 10 - June 20, 2024",
    "Link": "https://www.icaboston.org/exhibitions/urban-landscapes"
  }
]"

If you cannot find any current or upcoming exhibitions in the Northeastern US for this artist, return an empty list: []

## Usage Examples
Here are some example prompts you might receive:
- "Please find me all current and upcoming exhibitions for Pablo Picasso"
- "I want to know about all current and upcoming art exhibitions or retrospectives for Frank Stella"
- "When is the next Ed Ruscha art exhibition happening in North America?"
