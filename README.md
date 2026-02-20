Overview
quotes-scraper

A Python web scraper that collects all quotes, tags, and author profile data
from quotes.toscrape.com across all paginated pages.

Features
- Scrapes all 100 quotes across 10 pages
- Visits each author's profile page for full name, date of birth, and place of birth
- Author caching to avoid duplicate requests
- Outputs clean data in both JSON and CSV



 How to Run

 Install dependencies
pip install requests beautifulsoup4

 Run the scraper
python scraper.py

 Output files
- `quotes_data.json` — full data in JSON format
- `quotes_data.csv` — full data in CSV format



 Output Fields

 Field | Source 

 `quote_text` | Quote listing page 
 `author_name` | Quote listing page 
 `tags` | Quote listing page 
 `author_full_name` | Author profile page 
 `author_date_of_birth` | Author profile page 
 `author_place_of_birth` | Author profile page 



 Approach

The scraper works in two stages:

Stage 1 — Quote pages: It starts at the homepage and follows the "Next " pagination link on each page until no more pages exist, collecting quote text, author name, and tags from each quote card

Stage 2 — Author profiles: For each quote, it follows the author's profile link to extract their full name, date of birth, and place of birth. An author cache - dictionary keyed by URL ensures each author's profile is only fetched once, even if they appear in multiple quotes — avoiding redundant HTTP requests

 delays (0.3s per author, 0.5s per page) are applied to avoid overloading the server.



 How Pagination Was Handled

Each page contains a `<li class="next"><a href="...">` element when more pages exist. The scraper checks for this element after processing each page and constructs the next URL by appending the `href` to the base URL. When the "Next" link is absent (last page), the loop ends naturally.



 One Challenge Encountered

Challenge: The same author appears across many quotes e.g Albert Einstein appears 10 times, which would cause the scraper to make 10 identical HTTP requests to the same author profile page — slowing it down unnecessarily.

Solution: An `author_cache` dictionary stores author data keyed by the profile URL. Before fetching an author page, the scraper checks the cache first and reuses existing data if available. This reduced author profile requests from ~100 down to ~35 - unique authors only



One Improvement for More Time

Async/concurrent fetching: The current scraper is fully sequential. Using `asyncio` + `aiohttp` would allow fetching multiple author profile pages concurrently, cutting total run time significantly while the author cache would still prevent duplicate fetches.

 Dependencies

- `requests` — HTTP requests
- `beautifulsoup4` — HTML parsing

 Assumptions

- The site structure remains consistent across all pages (same CSS selectors throughout).
- "Place of birth" on the author page is prefixed with "in " — this prefix is stripped in the output.
- No authentication or JavaScript rendering is needed (the site is server-rendered HTML).