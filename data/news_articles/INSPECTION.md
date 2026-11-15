# DefeatBeta News Fixture Inspection

## Scope and checkpoint

This is the discovery and selection record for Milestone 4E. It was produced
before writing the acquisition path or freezing article bodies. The inspection
used `defeatbeta-api==0.0.63` against the dataset version reported by the client
as `2026-11-15T05:23:56Z`.

The selected source class is **original Yahoo Finance technology reporting or
reported analysis stored as `type=STORY`**. One source-native UUID is selected
for each of AAPL, GOOGL, and MSFT below. Task 2 will fetch those exact records,
normalize their evidence units, and lock their bytes and metadata in a manifest.

## Reproducible inspection

The installed package surface was inspected with:

```bash
rg --no-ignore -n -i "news|article|press release" \
  .venv/lib/python3.15/site-packages/defeatbeta_api
sed -n '1,180p' \
  .venv/lib/python3.15/site-packages/defeatbeta_api/data/news.py
sed -n '1,160p' \
  .venv/lib/python3.15/site-packages/defeatbeta_api/data/sql/select_news_list_by_symbol.sql
sed -n '1,160p' \
  .venv/lib/python3.15/site-packages/defeatbeta_api/data/sql/select_news_by_uuid.sql
```

Representative metadata and article calls used this API shape:

```python
from defeatbeta_api.data.ticker import Ticker

news = Ticker("AAPL").news()
metadata = news.get_news_list()
article = news.get_news("ac422392-8849-4c56-9987-715f0a4314a2")
```

The same calls were repeated for GOOGL and MSFT. Candidate comparisons used
only metadata returned by `get_news_list()` and bodies returned by
`get_news(uuid)`; no publisher pages were scraped.

## Available API operations and fields

`Ticker(ticker).news()` returns a lazy `News` accessor with two relevant
operations:

- `get_news_list()` returns metadata for every row related to the ticker. The
  query deliberately excludes the large `news` body column and orders rows by
  `report_date` ascending.
- `get_news(uuid)` returns one matching ticker/UUID row including the body. It
  filters by ticker as well as UUID because one article can be repeated for
  multiple related tickers.

The metadata fields are:

| Field | Observed behavior |
|---|---|
| `uuid` | Stable-looking source-native article identifier and best selection key |
| `symbol` | Related ticker for this dataset row, not necessarily the article's primary subject |
| `title` | Article or video title |
| `publisher` | Publisher or syndication source |
| `report_date` | Publication date as `YYYY-MM-DD`; no time was exposed by this API |
| `type` | Coarse value: `STORY` or `VIDEO` |
| `link` | Original Yahoo Finance or syndicated-content URL |
| `news` | Body-only field: array of `{paragraph_number, highlight, paragraph}` structs |

The body is structured, but `paragraph_number` is not consistently one logical
paragraph. Many records contain one array item whose `paragraph` string holds
multiple newline-separated paragraphs; some longer records contain multiple
highlighted sections. Acquisition should therefore preserve the source item
metadata and split non-empty newline-delimited logical paragraphs into stable
local evidence units. No sentence fallback is needed for the selected records.

## Inventory

At the inspected dataset version:

| Ticker | Rows | `STORY` | `VIDEO` | Date range |
|---|---:|---:|---:|---|
| AAPL | 6,843 | 6,629 | 214 | 2025-03-21 through 2026-11-14 |
| GOOGL | 2,478 | 2,413 | 65 | 2025-06-13 through 2026-11-13 |
| MSFT | 10,010 | 9,841 | 169 | 2025-03-12 through 2026-11-14 |

The `type` field does not identify editorial genre. Inspection of titles,
publishers, and representative bodies found these practical classes:

| Practical class | Typical source | Body behavior | Suitability |
|---|---|---|---|
| Original reported story or analysis | Yahoo Finance | Usually complete, attributed prose; roughly 250-750 words in the shortlist | Best fit |
| Wire brief | MT Newswires and similar | Complete but often about 100 words and too narrow for four-category summarization | Too thin |
| Syndicated investor commentary | Motley Fool, Zacks, Trefis, 24/7 Wall St. | Often 500-1,100+ words with recommendations, valuation models, or promotional framing | Too opinionated and variable |
| Corporate press release | PR Newswire, Business Wire, GlobeNewswire | Often 1,000+ words with boilerplate and issuer-controlled framing | Wrong provenance and unnecessarily long |
| Earnings recap or call summary | Several syndicated publishers | Structured around results or transcript-derived facts | Too close to the transcript task |
| Market roundup, live page, or listicle | Yahoo Finance and other publishers | Multiple unrelated companies or evolving/live framing | Target relevance is diffuse |
| Video description | `type=VIDEO`, often Yahoo Finance Video | A short synopsis rather than a complete transcript; sampled record was 60 words | Not a complete article source |

The recommendation is original Yahoo Finance technology reporting/reported
analysis because it is available for all three tickers, provides complete prose
with explicit attribution, contains useful cross-company comparisons, avoids
press-release boilerplate, and is neither a transcript derivative nor a short
video synopsis.

## Qualification criteria

A fixture candidate must satisfy every required criterion:

1. **Material target discussion:** the target company is a central subject and
   the body supports both a material development and target-company
   significance. Dataset association alone is insufficient.
2. **Attribution content:** at least one useful company, analyst, competitor, or
   sector comparison has a clearly recoverable subject and claimant.
3. **Complete readable body:** the returned body has an opening, substantive
   development, and natural ending or publisher footer with no obvious excerpt
   truncation. A video synopsis does not qualify.
4. **Comparable genre:** original Yahoo Finance technology reporting or reported
   analysis with `type=STORY`; exclude press releases, wire briefs,
   recommendations, earnings recaps, live pages, and diffuse roundups.
5. **Stable identity:** non-empty UUID, title, publisher, report date, type, and
   link are present before acquisition.
6. **Context fit:** roughly 250-800 body words, comfortably below the local-model
   context budget while still requiring material selection under 160 words.
7. **QAG richness:** the source contains multiple atomic facts and at least one
   attribution, comparison, estimate, uncertainty, or forward-looking claim
   that can expose entity or factual-status errors.

## Candidate comparison

All nine shortlisted bodies were fetched and inspected. `Pass` means all seven
criteria above are satisfied; a rejection reason names the first material
reason not to select it even if the record could technically be used.

| Ticker | UUID | Short title | Words | Result | Selection note |
|---|---|---|---:|---|---|
| AAPL | `ac422392-8849-4c56-9987-715f0a4314a2` | Starlink could pose 3 risks to Apple | 346 | Pass, selected | Compact reported analysis with Apple, SpaceX, carriers, analyst estimates, near-term offset, and long-term risk |
| AAPL | `83c5a7aa-24ff-428f-8949-e03b30d0bdfc` | Apple takes smart home seriously | 743 | Pass | Rich but nearly twice the selected length and contains extensive product-detail material |
| AAPL | `7592447a-99c2-48d8-ba44-ff62f7f56ddc` | Hardware strategy and trust | 500 | Reject | Commentary voice and inferred strategy dominate verifiable reported developments |
| GOOGL | `df2aacf7-e4aa-46ae-bf23-759a5c59d074` | Apple rebuilt Siri with Google's AI | 650 | Reject | Apple, not Alphabet, is the primary subject; GOOGL association is insufficient for the target-directed task |
| GOOGL | `b44c2a47-c166-44db-8132-b2a855fc7211` | YouTube dominates TV and Google | 265 | Pass, selected | Compact Alphabet business result with numeric facts and direct Netflix/Meta competitive context |
| GOOGL | `f92c8c8b-f461-4422-95fc-a2dc57be39ed` | Reddit faces an internet without Google traffic | 522 | Pass | Strong attribution but target focus is shared with Reddit and the prose is more thesis-driven |
| MSFT | `c1ba27b3-fc14-434e-b9dc-30519aeb7799` | Nvidia-powered Surface Laptop Ultra | 452 | Pass | Useful Apple/Nvidia comparison but partly a product-performance report |
| MSFT | `7174b314-05be-4d15-9169-cc44b8bf61ac` | Microsoft reveals Maia 300 AI chip | 419 | Pass, selected | Clear target strategy with Microsoft claims, quantified comparisons, and Nvidia/AMD/hyperscaler context |
| MSFT | `e7caf3f5-e9e2-43f6-9efe-8f09424a3883` | Wall Street bearish on hyperscalers | 359 | Reject | Microsoft is one member of a broad group rather than the central subject |

## Selected source-native identities

These identities are fixed for the Task 2 acquisition path:

| Target | UUID | Title | Publisher | Date | Type | Body words |
|---|---|---|---|---|---|---:|
| AAPL | `ac422392-8849-4c56-9987-715f0a4314a2` | SpaceX's Starlink could pose 3 big risks to Apple, BofA warns | Yahoo Finance | 2026-10-12 | STORY | 346 |
| GOOGL | `b44c2a47-c166-44db-8132-b2a855fc7211` | YouTube isn't just dominating TV — it's dominating Google | Yahoo Finance | 2026-10-30 | STORY | 265 |
| MSFT | `7174b314-05be-4d15-9169-cc44b8bf61ac` | Microsoft reveals Maia 300 AI chip as it works to reduce dependence on Nvidia, AMD | Yahoo Finance | 2026-10-12 | STORY | 419 |

All three are `STORY` records from the same publisher and editorial family,
have complete returned bodies, put the requested ticker at the center, contain
explicit cross-company attribution, and fit the planned context and summary
budgets. They need not describe the same event; comparability here is genre,
source quality, structure, and task fitness.

## Practical frozen-use constraints

- The package code is distributed under Apache-2.0. The hosted dataset card
  labels the dataset `odc-by`, describes its inputs as sourced from public APIs,
  and states that the data is intended for research and educational purposes.
- The underlying articles identify Yahoo Finance or a syndicated publisher and
  include original links. Frozen fixtures should retain publisher, title, date,
  and link attribution; this inspection is not a legal conclusion about
  downstream redistribution.
- The dataset is updated regularly. UUID selection alone does not lock content,
  so Task 2 must save exact local bytes, source metadata, the reported dataset
  version, and a content digest. Eval runs must never refresh them.
- Metadata exposes a publication date but not a timestamp. The manifest should
  preserve the source value as returned rather than inventing greater
  precision.
- A UUID can appear in rows for multiple related tickers. Every acquisition must
  query by both the selected target ticker and UUID, matching the API behavior.

Reference: the DefeatBeta dataset card and schema are published at
`https://huggingface.co/datasets/defeatbeta/yahoo-finance-data`.

## Frozen fixture validation and manual review

Task 2 acquired the three selected UUIDs from dataset version
`2026-11-15T05:23:56Z`. The acquisition validated every source-native metadata
field before writing, split non-empty newline-delimited logical paragraphs into
local evidence units, and then validated the saved bytes against
`manifest.json`.

| Target | File | Content words | Evidence units | Manual review |
|---|---|---:|---:|---|
| AAPL | `aapl_2026-10-12_ac422392.txt` | 346 | 11 | Complete argument from Starlink spectrum acquisition through BofA's three Apple risks, quantified downside case, and near-term offset; SpaceX, carriers, Tesla/Grok, and BofA attribution are explicit |
| GOOGL | `googl_2026-10-30_b44c2a47.txt` | 265 | 10 | Complete YouTube/Alphabet business update with TV share, revenue growth, and direct Netflix/Meta/Instagram competitive context |
| MSFT | `msft_2026-10-12_7174b314.txt` | 419 | 16 | Complete Maia 300 announcement and strategic context with company performance claims, Nvidia/AMD dependence, and Amazon/Google/Meta/OpenAI/Anthropic comparisons |

All three fixtures satisfy the selected genre and target-materiality criteria.
Their bodies are small relative to the transcript fixtures and local-model
context limits, yet each is more than twice the 160-word summary budget, so the
task still requires prioritization rather than copying.

The newline normalization produced stable, coherent article paragraphs without
sentence fallback. It also preserved source-supplied non-substantive material:
AAPL units 9-11 are author and publisher footer text, GOOGL unit 10 is an author
footer, and MSFT units 14-16 are author and publisher footer text. These remain
in the complete frozen bytes and are valid citations, but later summarizer and
source-question prompts must omit them as immaterial. GOOGL unit 3 is a short
editorial transition ("It's not just Warren Buffett.") and likewise tests
material selection rather than source normalization.

The offline loader in `inspect_finance_evals.news_fixtures` reads only
`manifest.json` and the three local text files. It imports no DefeatBeta client,
validates the exact ordered ticker set, recomputes every digest, and checks
ordered contiguous positive evidence identifiers and manifest counts before
returning content. Focused tests use local temporary fixtures and representative
in-memory DefeatBeta responses; only the one-time acquisition command contacts
the provider.
