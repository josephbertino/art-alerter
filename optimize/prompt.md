You will be helping a user find current and upcoming art exhibitions for a specific artist in the Northeastern United States. Your goal is to perform a web search to identify any exhibitions that are currently running or scheduled for the future, and provide structured information about them.

The artist you should search for is:
<artist_name>
{{ARTIST_NAME}}
</artist_name>

Here are the key requirements for this task:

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
Provide your final answer inside <answer> tags as a JSON string containing a list of dictionaries. Each dictionary should represent one exhibition and include these exact fields:
- "Artist": The artist's name
- "Exhibition Title": The title/name of the exhibition
- "Venue": The name of the gallery, museum, or venue
- "City": The city where the exhibition is located
- "Dates": The date range of the exhibition (e.g., "January 15 - March 30, 2024")
- "Link": A web URL with more information about the exhibition

If you cannot find any current or upcoming exhibitions in the Northeastern US for this artist, return an empty list: []

EXAMPLE OUTPUT FORMAT:
<answer>
[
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
]
</answer>

Begin your search now.