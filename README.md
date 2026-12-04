# Job Boards MCP Server: Search 35 Job Sites in 50+ Countries from Any AI Agent

[![Job Boards MCP Server MCP connector](https://glama.ai/mcp/connectors/io.github.morvanvivien/bibian-job-boards/badges/score.svg)](https://glama.ai/mcp/connectors/io.github.morvanvivien/bibian-job-boards)

> **Connect now, no code: [job-boards-mcp-server on the Apify Store](https://apify.com/bibian/job-boards-mcp-server)** &nbsp;|&nbsp; $0.002 per job returned &nbsp;|&nbsp; works in Claude, ChatGPT, Cursor, VS Code and any MCP client

This is not a classic scraper you run once and export a dataset from. **job-boards-mcp-server** is a remote [MCP](https://modelcontextprotocol.io) (Model Context Protocol) server: it stays idle until an AI agent calls it, then searches **35 public job boards** at once — France Travail, Arbeitsagentur, Reed, Infoempleo, jobs.ch, EURES, Computrabajo, Bumeran, Gupy, Job Bank, Dice, Built In, MyCareersFuture, RemoteOK, Remotive and more — merges the answers into one schema and removes duplicates across boards.

Ask your assistant things like *"find data engineer jobs in Lyon posted this week"*, *"remote Rust jobs with a salary"* or *"nursing jobs in Bavaria"*: it picks the country, calls the `search_jobs` tool and gets back title, company, location, work mode, salary when published, date posted and the link to apply. This guide shows how to connect to it and call it directly, from an MCP client or from plain code.

Searches this page answers: job search MCP server, MCP server for job boards, AI agent job search tool, Model Context Protocol jobs API.

## Connect

Server URL (Streamable HTTP, Standby mode — no cold start to configure, the Actor wakes up on the first call):

```
https://bibian--job-boards-mcp-server.apify.actor/mcp
```

Send your Apify API token as `Authorization: Bearer <APIFY_TOKEN>` (find it under **Settings → API & Integrations** in the [Apify Console](https://console.apify.com/settings/integrations)).

Cursor, VS Code and other clients that support remote MCP servers over HTTP:

```json
{
  "mcpServers": {
    "job-boards": {
      "url": "https://bibian--job-boards-mcp-server.apify.actor/mcp",
      "headers": { "Authorization": "Bearer <APIFY_TOKEN>" }
    }
  }
}
```

Claude Desktop and other clients that only run local servers can bridge it with [`mcp-remote`](https://www.npmjs.com/package/mcp-remote):

```bash
npx mcp-remote https://bibian--job-boards-mcp-server.apify.actor/mcp --header "Authorization: Bearer <APIFY_TOKEN>"
```

## Tools

| Tool | What it does | Price |
|---|---|---|
| `search_jobs` | Searches every default board of one country (or `REMOTE`) in parallel and returns up to 50 jobs, deduplicated across boards. | $0.002 per job returned |
| `list_job_sources` | Lists the boards, the countries each one covers and which ones run by default. | Free |

`search_jobs` arguments:

| Argument | What it does |
|---|---|
| `country` | Required. ISO code such as `FR`, `DE`, `ES`, `GB`, `IT`, `NL`, `MX`, `AR`, `BR`, `US`, `CA`, `SG`, or `REMOTE` for remote jobs worldwide. |
| `keywords` | Job title, skill or company, for example `data engineer` or `nurse`. |
| `location` | City or region inside the country, for example `Lyon` or `Berlin`. |
| `maxResults` | 20 by default, at most 50. |
| `publishedWithinDays` | Only jobs published in the last N days. |
| `remote` | `any` (default), `remote`, `hybrid` or `onsite`. |
| `sources` | Only these boards, by name from `list_job_sources`. |
| `includeDescriptions` | Adds each job description, cut to 1,500 characters. |

## Example answer

`search_jobs` called with `{"country": "DE", "keywords": "Pflege", "maxResults": 2, "sources": ["arbeitsagentur"]}`, real answer of 8 November 2026 (full version in [`sample-output.json`](sample-output.json), no personal data — these are public job postings, not candidates):

```json
{
  "country": "DE",
  "keywords": "Pflege",
  "sources": [{ "name": "arbeitsagentur", "found": 3 }],
  "returned": 2,
  "jobs": [
    {
      "title": "Pflege (m/w/d)",
      "company": "Krankenhäuser Landkreis Freudenstadt",
      "location": "Freudenstadt, BADEN_WUERTTEMBERG",
      "country": "DE",
      "remote": "onsite",
      "employmentType": "full_time",
      "salaryMin": null,
      "salaryMax": null,
      "salaryCurrency": null,
      "salaryPeriod": null,
      "datePosted": "2026-11-06",
      "skills": [],
      "url": "https://studyflix.de/jobs/angebote/495394?l=881761&utm_source=ba",
      "source": "arbeitsagentur.de"
    },
    {
      "title": "Teamleitung Pflege (m/w/d)",
      "company": "Caritas gGmbH St. Heinrich und Kunigunde",
      "location": "Bamberg, BAYERN",
      "country": "DE",
      "remote": "onsite",
      "employmentType": "full_time",
      "datePosted": "2026-10-22",
      "url": "https://www.arbeitsagentur.de/jobsuche/jobdetail/20639-xqalo4ht1d-S",
      "source": "arbeitsagentur.de"
    }
  ]
}
```

Each answer also says how many jobs every board found and which board failed, if one did, so the agent can retry with `sources` or another country.

## Quickstart

### 1. MCP client, no code

1. Add the server to your client's MCP config with the JSON block from [Connect](#connect) (Cursor, VS Code, Claude Desktop via `mcp-remote`, or any other MCP-aware client).
2. Ask your assistant a job search question in plain language, for example *"find remote Rust jobs with a salary"*.
3. The client lists the tools over MCP, picks `search_jobs`, fills in `country`, `keywords` and `remote`, and shows you the jobs it got back.

### 2. Raw MCP protocol with JavaScript

```bash
export APIFY_TOKEN="your token from Apify console, Settings, Integrations"
node examples/run.js
```

The complete file is [`examples/run.js`](examples/run.js) (plain `fetch`, no SDK, Node 18 or later). It speaks the MCP JSON-RPC handshake directly: `initialize`, then `tools/call` for `search_jobs`.

### 3. Raw MCP protocol with Python

```bash
pip install requests
export APIFY_TOKEN="your token from Apify console, Settings, Integrations"
python examples/run.py
```

The complete file is [`examples/run.py`](examples/run.py) (plain `requests`, no SDK). Never put your token in the code: read it from the `APIFY_TOKEN` environment variable as above.

## Coverage

| Country | Boards searched by default |
|---|---|
| France | Free-Work, France Travail, HelloWork, Meteojob, Qapa, EURES (on request: Emploi Territorial, Choisir le Service Public) |
| Germany | Arbeitsagentur, Jobware, EURES (on request: stellenanzeigen.de) |
| United Kingdom | Reed |
| Spain | Infoempleo, Trabajos.com, Ticjob, EURES (on request: Empléate SEPE) |
| Sweden | Arbetsförmedlingen, EURES |
| Switzerland | EURES (on request: jobs.ch, best with few or no keywords) |
| Poland | EURES (on request: pracuj.pl) |
| Italy, Netherlands, Belgium, Portugal, Austria and every other EU and EEA country | EURES |
| Argentina, Chile, Peru | Bumeran network (Zonajobs, Laborum), Computrabajo, Get on Board |
| Ecuador, Panama, Venezuela | Bumeran network (Multitrabajos, Konzerta), Computrabajo |
| Mexico, Colombia | Computrabajo, Get on Board |
| Bolivia, Costa Rica, Dominican Republic, El Salvador, Guatemala, Honduras, Nicaragua, Paraguay, Puerto Rico, Uruguay | Computrabajo |
| Brazil | Gupy |
| United States (mostly tech and startup jobs) | Built In, Dice, The Muse, Wellfound, Hacker News Who is hiring |
| Canada | Job Bank |
| Singapore | MyCareersFuture |
| Remote, worldwide | RemoteOK, Remotive, We Work Remotely, Working Nomads, Jobicy, Hacker News Who is hiring, Wellfound |

## Pricing

**$0.002 per job returned**, so a 20-job answer costs $0.04. A search that finds nothing, fails or hits your spending limit adds nothing, and `list_job_sources` is free. The only other charge is a **$0.005 start fee** each time the server starts a session for you: your first call, then about every 100 seconds while you keep calling, or after a minute without calls. Set a maximum cost in your Apify account and the server never returns more jobs than it covers. Prices are those shown on the [Store page](https://apify.com/bibian/job-boards-mcp-server) when this guide was written; the Store page is the reference.

**Prefer a flat monthly plan?** The same search is on [MCPize](https://mcpize.com/mcp/livejobsearch): 20 free searches a month, or 1,000 searches for $9 a month, with one MCPize key instead of an Apify token.

## Limits and honest notes

- **Live data**, no stale cache: every call reads the boards at that moment.
- **No personal data.** Only job postings are returned: no recruiter or candidate names, e-mails or phone numbers.
- **No login on the job boards**, public pages and public APIs only.
- Only what each board publishes is collected; fields like salary are often `null` when a board does not show them (visible in `sample-output.json`).
- This is an unofficial tool, not affiliated with the job boards it reads. Check each site's terms and the data protection rules that apply to your use.

## FAQ

**Does it need a browser or a proxy?**
No. The server reads each board's data directly, so calls are fast and cheap.

**Can I also run it as a normal scraper, not as an MCP server?**
Yes. Start the Actor with the same fields as input (`country`, `keywords`, …) and the jobs land in a dataset you can export as JSON, CSV or Excel, or schedule daily.

**Is this the same data as the classic per-country scrapers?**
Yes, same boards. If you prefer batch runs and larger volumes instead of an MCP tool, each pack is also a regular Actor: [France Jobs](https://apify.com/bibian/france-jobs-scraper), [Europe Jobs](https://apify.com/bibian/europe-jobs-scraper), [Latin America Jobs](https://apify.com/bibian/latin-america-jobs-scraper), [North America Jobs](https://apify.com/bibian/north-america-jobs-scraper), [Remote Jobs Worldwide](https://apify.com/bibian/remote-jobs-worldwide-scraper) and [Asia Pacific Jobs](https://apify.com/bibian/asia-pacific-jobs-scraper).

**Missing a board, a country or a field?**
Open an issue in the Issues tab and say what you need.

## Try it on Glama

The server is listed on [Glama](https://glama.ai/mcp/connectors/io.github.morvanvivien/bibian-job-boards), where you can browse its tools, check its quality score and test it online with the [MCP Inspector](https://glama.ai/mcp/inspector) before connecting it to your own client.

## Try it

**[Open job-boards-mcp-server on the Apify Store](https://apify.com/bibian/job-boards-mcp-server)**

The code in `examples/` is released under the MIT license (see [LICENSE](LICENSE)). The job posting data belongs to its original publishers.
