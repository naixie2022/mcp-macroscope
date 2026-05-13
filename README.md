# mcp-macroscope

> Ask Claude (or any MCP client) about US companies and the economy. Real SEC filings, real Fed data, no plumbing.

`mcp-macroscope` is a [Model Context Protocol](https://modelcontextprotocol.io) server that exposes two of the richest free financial data sources on the internet — [SEC EDGAR](https://www.sec.gov/edgar.shtml) and the Federal Reserve's [FRED](https://fred.stlouisfed.org/) — to LLMs as a small, well-shaped set of tools.

It is **not a thin HTTP wrapper.** Three design choices make it actually useful:

1. **Semantic search over FRED's 800,000 series.** Series IDs like `LNS14000061` are unfindable by keyword. The server builds a local embeddings index of the FRED catalog so you can ask for "unemployment rate, prime-age men" and get the right series.
2. **Filing section extraction.** A 10-K is 200+ pages. Tools return *just* Item 1A (Risk Factors), Item 7 (MD&A), etc. — so the LLM sees the 5 relevant pages, not the whole document.
3. **Cross-source time-series alignment.** A helper aligns EDGAR XBRL facts (e.g. NVIDIA's quarterly R&D spend) and FRED series (e.g. semiconductor industry employment) onto a common date axis with YoY/percent-change transforms built in.

## Status

Early development — building feature by feature. See commits for progress.

| Feature | Status |
|---|---|
| Project scaffold | ✅ |
| EDGAR: `lookup_company` | ✅ |
| EDGAR: `list_filings` | ⏳ |
| EDGAR: `get_filing_section` | ⏳ |
| EDGAR: `get_company_facts` | ⏳ |
| FRED: `get_observations` | ⏳ |
| FRED: `search_series` (semantic) | ⏳ |
| FRED: `align_series` | ⏳ |

## Quickstart

> ⚠️ The server runs but has no tools yet. Check back as features land.

```bash
git clone https://github.com/<you>/mcp-macroscope
cd mcp-macroscope
uv sync
uv run mcp-macroscope
```

Then add it to Claude Desktop's config (`~/Library/Application Support/Claude/claude_desktop_config.json` on macOS):

```json
{
  "mcpServers": {
    "macroscope": {
      "command": "uv",
      "args": ["--directory", "/absolute/path/to/mcp-macroscope", "run", "mcp-macroscope"],
      "env": {
        "SEC_USER_AGENT": "Your Name your.email@example.com",
        "FRED_API_KEY": "your_fred_key_here"
      }
    }
  }
}
```

`SEC_USER_AGENT` is required by the SEC's fair-use policy. A FRED API key is free at <https://fred.stlouisfed.org/docs/api/api_key.html>.

## Tools

_Will populate as features land. Each tool gets a row with arguments and an example prompt._

| Tool | Source | Args | Example prompt |
|---|---|---|---|
| `lookup_company` | EDGAR | `query`, `limit` | "What's the CIK for NVIDIA?" |

## Demos

Three target demos this server is designed to make easy. _Screenshots/GIFs coming once tools are in._

### 1. Compare R&D intensity across competitors

> "Compare NVIDIA's R&D spend as a percent of revenue against AMD's, 2020–2025."

The server fetches XBRL facts (`ResearchAndDevelopmentExpense`, `Revenues`) for both CIKs, returns aligned annual series, and the LLM does the ratio + comparison.

### 2. Diff Risk Factors year over year

> "What changed in Tesla's latest 10-K Risk Factors versus the prior year?"

`list_filings(form_type="10-K")` finds both filings; `get_filing_section(item="1A")` returns just the risk factors text from each. The LLM does the diff and summary.

### 3. Macro snapshot on a common axis

> "Plot Fed funds rate, 10-year Treasury yield, and 30-year mortgage rate on a common monthly timeline since 2020."

`search_series` finds the three FRED IDs semantically; `align_series` returns them on a shared date axis ready to chart.

## How it works

### Semantic FRED search

FRED has ~800K series with terse IDs. At install time the server downloads the series catalog and builds a [sentence-transformers](https://www.sbert.io/) embeddings index over `(title, notes, units)`. Search is a hybrid of BM25 (for exact term matches like "CPI") and dense retrieval (for natural language).

### Filing section extraction

The server pulls the primary HTML document for a filing and uses anchor patterns (`Item 1A`, `Item 7`, etc.) to slice out the section the caller asked for, then strips tables of contents and inline XBRL noise.

### Cross-source alignment

`align_series` accepts mixed FRED series IDs and `(CIK, XBRL concept)` pairs, resamples each to a target frequency (`D`, `W`, `M`, `Q`, `A`), and applies optional transforms (`pct_change`, `yoy`, `log_diff`).

## Roadmap

**v0.1** — the seven tools above, working in Claude Desktop, with screenshots in the README.

**v0.2 (maybe)** — BLS jobs data, BEA national accounts, basic caching layer.

**Out of scope** — real-time prices, options data, news/sentiment, charting (the MCP client renders).

## Architecture

```
mcp_macroscope/
├── server.py         # MCP entry point, tool registration
├── edgar/            # SEC EDGAR client + filing parsing
├── fred/             # FRED client + semantic index
└── align.py          # cross-source time-series alignment
```

## Contributing

Issues and PRs welcome. The scope is intentionally narrow — please open an issue before adding a new data source.

## License

MIT
