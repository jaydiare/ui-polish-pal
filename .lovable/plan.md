# Agent list for Venezuelan MLB players (personal file)

## What you get
A separate file, `venezuelan-player-agents.json`, with one entry per player from your biography file: player ID, name, Baseball-Reference address, and the agent names listed on that page (empty when the page lists none). It is delivered to your Files as a download and is not shown anywhere on the site.

## What I confirmed
- The agent line is on the page and readable: Andrés Galarraga shows "Agents: Bob Gilhooley, Jim Bronner".
- Your biography file has 525 people, identified with Retrosheet IDs (`galaa001`), while Baseball-Reference uses its own (`galaran01`). The public Chadwick register links the two: 502 of the 525 match directly.
- The other 23 have IDs ending in 8xx/9xx and no debut date (for example Jose Alguacil, Rouglas Odor, David Arrieta). They have no direct match and will be listed as "not found" unless a name search finds their page.
- Baseball-Reference blocks plain automated requests (the same kind of wall as Gemrate), so this cannot run as a scheduled GitHub job. My own page reader got through, so I can collect it once from here.

## Site rules that shape the plan
Baseball-Reference's published rules, read today:
- No more than 20 page requests per minute; its robots file asks for 3 seconds between pages.
- Scraped data must not be used to build websites or tools, a competing database, or to train or feed AI models.

So the plan keeps this strictly personal: one slow pass, the file stays out of the site and out of the ML dataset, and no recurring job. Whether your own use fits their terms is your call; publishing it on the site would not.

## Steps
1. Build the ID link table (your ID to Baseball-Reference ID) from the Chadwick register.
2. Read each player page once, about one every 6 seconds (roughly 55 minutes for 502 pages), saving progress so an interruption resumes instead of restarting.
3. Pull the "Agent"/"Agents" line from each page's header and split it into names.
4. Write the JSON plus a short summary: how many players have agents listed, how many have none, how many pages were not found.
5. Spot-check a handful against the live pages (Galarraga plus a few current players) and deliver the file.

## File shape
```text
{
  "_meta": { "source": "baseball-reference.com", "collected": "YYYY-MM-DD", "players": 525, "withAgents": N },
  "players": {
    "galaa001": {
      "name": "Andres Galarraga",
      "bbrefId": "galaran01",
      "url": "https://www.baseball-reference.com/players/g/galaran01.shtml",
      "agents": ["Bob Gilhooley", "Jim Bronner"],
      "status": "ok"
    }
  }
}
```
`status` is `ok`, `no-agent-listed`, or `not-found`.

## Technical details
- Collection script runs from the sandbox through the page reader, with output and progress under `/tmp`, final copy to `/mnt/documents`.
- The ID link table (`data/bbref-id-map.json`, from the openly licensed Chadwick register) can be kept in the project; the agent file itself is not committed.
- No changes to site pages, workflows, or the ML export.

## Optional ideas
- Also keep a copy in the project's `data/` folder (not `public/`), only if the code repository is private.
- A later refresh on request, rather than on a schedule.
