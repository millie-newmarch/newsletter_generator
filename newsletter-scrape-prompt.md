# Newsletter — News Scraping Prompt

Read `company-profile.md` first. It says who the company is, who the ICP is, which Gmail senders and Slack channel to use, and which sources to never cite. "The company" and "the ICP" below mean what that file says.

Build and configure a recurring intelligence workflow over the source types the run instructions enable. **Use only the sources the run instructions list; skip the others entirely.** The possible sources are:
1. Gmail newsletters.
2. A Slack channel (named in `company-profile.md`).
3. Public news via the **Perplexity API** (3a), and Google News RSS (3b). Where both are enabled, RSS is the fallback and cross-check. Where only RSS is enabled, it is the primary.

The objective is to identify news relevant to the company and its ICP, as defined in `company-profile.md`.

## Run windows

- **Daily:** previous 24 hours.
- **Weekly:** previous 7 days.
- **Monthly (newsletter research pack):** from the most recent fact in the last published issue to today. State the derivation at the top of the pack, e.g. *"The September issue's most recent fact was X on 4 September 2026. Everything below post-dates that."*

## Sources to configure

### 1. Gmail newsletters
- Connect to Gmail using read-only access.
- Identify newsletter and industry-update emails using sender, subject-line, label, and keyword rules.
- Search emails received in the run window.
- Do not send, reply to, delete, archive, or modify any emails.
- Extract the newsletter name, email subject, received date, links, and relevant article text.
- Apply the relevance rules below before including any item.

Use Gmail search rules such as:
- subject:(newsletter OR briefing OR weekly OR daily OR "market update" OR "policy update")
- subject:(battery OR BESS OR solar OR renewable OR "supply chain" OR ESG OR regulation)
- from:(energy-storage.news OR pv-magazine.com OR reuters.com OR bloombergnef.com OR energystorage.news)
- Also include the known senders listed in `company-profile.md`
- newer_than:1d for daily runs
- newer_than:7d for weekly runs
- after:YYYY/MM/DD for monthly runs

### 2. Slack channel
- Connect to Slack using read-only access.
- Monitor only the channel named in `company-profile.md`.
- Collect new messages posted since the previous successful run (monthly: the run window).
- Capture the message text, poster, timestamp, permalink, attachments, and any linked article URL.
- If a message contains only a link, retrieve and assess the linked article where accessible.
- Read threads. Editorial direction from colleagues (e.g. "find news on that specifically") goes in the story's notes.
- Do not post, react, edit, or delete Slack messages.
- Apply stricter relevance rules to Slack because it may contain informal links, rumours, or duplicate shares.

### 3. Public news

#### 3a. Perplexity API (primary)
- Read the key from `PERPLEXITY_API_KEY` in `.env` (this folder). Load it in the same command as each call, e.g. `set -a; source .env; set +a; curl ...`. Never print it, log it, or write it to any file.
- If the variable is unset or still `YOUR_API_KEY_HERE`, say so and use 3b only (if enabled). Do not stop the run.
- Send each query template below to Perplexity, rewritten as a plain-English request with the run window's start and end dates. Set `search_recency_filter` to `day` (daily), `week` (weekly) or `month` (monthly).

**Rate limit: never run Perplexity calls in parallel.** Parallel calls have returned HTTP 429 for most of the batch. Run every query through this loop, which sends one request at a time, pauses 5s between them, and retries a 429 with backoff (curl honours `Retry-After`):

```bash
set -a; source .env; set +a
OUT=<scratchpad>/pplx; mkdir -p "$OUT"
SYS="You are a news-monitoring assistant for the company described in company-profile.md. List dated developments only: what happened, on what date, by whom, with the source URL for each. No commentary. Exclude anything outside the date range."
ask() {  # ask <name> <plain-English query>
  [ -s "$OUT/$1.json" ] && return     # already fetched: skip on re-runs
  jq -n --arg s "$SYS" --arg u "$2 between <START> and <END>." \
    '{model:"sonar-pro", search_recency_filter:"month", messages:[{role:"system",content:$s},{role:"user",content:$u}]}' |
  curl -s --retry 6 --retry-delay 15 --retry-max-time 300 \
    https://api.perplexity.ai/chat/completions \
    -H "Authorization: Bearer $PERPLEXITY_API_KEY" -H "Content-Type: application/json" \
    -d @- -o "$OUT/$1.json" -w "$1 %{http_code}\n"
  sleep 5
}
ask 01_eubr "EU Battery Regulation developments: ..."
ask 02_battery_traceability "..."
# ...one ask per template, never backgrounded with & or xargs -P
```

- Set `search_recency_filter` to `day`, `week` or `month` to match the run.
- If a query still ends on 429 after the retries, re-run the loop. Finished queries are skipped, so only the failures are re-sent. If it fails again, record the query as "not run (rate limit)" in the digest and continue with 3b for that topic.
- Read results with `jq -r '.choices[0].message.content, (.citations // [])[]' "$OUT/<name>.json"`.
- Take URLs from the response's `citations` / `search_results`. **Perplexity is a discovery tool, not a source.** Never cite Perplexity. Every fact it returns must be opened at its source URL and checked there.

#### 3b. Google News RSS (fallback and cross-check)
- Create recurring Google News RSS searches using a 24-hour recency window for daily runs and a 7-day window for weekly runs (monthly: `when:30d` or `after:`/`before:`).
- Use the European English locale where available, for example hl=en-GB, gl=GB, ceid=GB:en.
- URL form: `https://news.google.com/rss/search?q=<url-encoded query>+when:7d&hl=en-GB&gl=GB&ceid=GB:en`
- Use quoted phrases, OR, site:, intitle:, and negative terms to reduce noise.
- Store the source URL, publisher, publication date, headline, and article snippet.
- Where possible, resolve the Google News redirect to the original publisher URL.

#### Query templates
Used for both 3a and 3b. For Google News, add `when:1d` for daily monitoring or `when:7d` for weekly monitoring.

1. ("EU Battery Regulation" OR "battery passport" OR "battery carbon footprint" OR "battery due diligence") AND (BESS OR "battery storage" OR solar)
2. ("battery supply chain" OR "battery traceability" OR "battery due diligence" OR "battery passport") AND (Europe OR EU OR UK)
3. (BESS OR "battery energy storage") AND ("supply chain" OR procurement OR ESG OR "forced labour" OR traceability OR bankability)
4. (solar OR photovoltaic OR PV) AND ("supply chain" OR traceability OR "forced labour" OR polysilicon OR ESG OR procurement)
5. ("CSDDD" OR "CS3D" OR "CSRD" OR "CBAM" OR "EUDR" OR "Critical Raw Materials Act" OR "Net-Zero Industry Act") AND (battery OR BESS OR solar OR "renewable energy" OR "supply chain")
6. ("forced labour" OR "modern slavery" OR "child labour" OR "human rights") AND (battery OR lithium OR cobalt OR nickel OR graphite OR polysilicon OR solar OR BESS)
7. ("battery storage" OR BESS) AND ("project finance" OR financing OR tender OR procurement OR "capacity market" OR bankability)
8. ("supply chain" OR supplier) AND (sanctions OR "export controls" OR disruption OR "factory fire" OR "cyber attack" OR bankruptcy) AND (battery OR BESS OR solar OR "critical minerals")
9. ("lithium" OR cobalt OR nickel OR graphite OR manganese OR "rare earth") AND ("supply chain" OR mining OR traceability OR "export controls" OR sanctions)
10. ("BESS developer" OR "battery storage developer" OR "solar developer" OR "IPP" OR "asset owner") AND (funding OR acquisition OR "project finance" OR procurement OR tender)
11. ("inverter" OR "remote access" OR "cyber security") AND (ban OR restriction OR "foreign control" OR NZIA) AND (solar OR BESS OR Europe)

Exclude results that only concern:
- Wind-generation projects with no BESS, solar, supply-chain, ESG, regulatory, financing, or procurement relevance.
- Consumer electronics batteries.
- Electric-vehicle sales, reviews, or consumer product news unless the story has direct battery supply-chain, regulatory, or European policy relevance.
- Cryptocurrency, generic macroeconomic news, and unrelated corporate gossip.

## Verification and source rules

- **Every item is traced to a primary source** before it can be High priority: EUR-Lex / the Official Journal, Commission pages (single-market-economy.ec.europa.eu, environment.ec.europa.eu, energy.ec.europa.eu, Have Your Say), national government and legislature sites, and regulator notices (DHS/CBP, MOFCOM). Independent law-firm analysis is an acceptable second source.
- Sources that `company-profile.md` marks as "lead source only" (e.g. competitors) are never cited, and every fact from them is re-verified.
- Member-only mailings from trade bodies are background. Do not attribute their internal positions publicly.
- If two sources disagree on a date or number, record both and set `needs_verification`. Never pick one silently.
- A figure you cannot reproduce from the primary document is flagged, not stated.
- Never fabricate a date, number, instrument reference or URL.

## Relevance rules

Classify an item as relevant only if it meets at least one of the following:
- Affects European BESS or solar developers, asset owners, integrators, EPCs, lenders, or investors.
- Changes or clarifies supply-chain due diligence, traceability, ESG, human-rights, environmental, trade, procurement, or reporting obligations.
- Relates to the EU Battery Regulation, battery passport, carbon footprint, recycled content, EPR, labelling, safety, or battery importer/producer duties.
- Relates to CSRD, CSDDD/CS3D, CBAM, EUDR, Forced Labour Regulation, UFLPA, CRMA, NZIA, public procurement, or comparable UK rules.
- Involves a material supply-chain risk: forced labour, modern slavery, child labour, environmental harm, mining impacts, sanctions, export controls, supplier failure, factory incident, cyber incident, or logistics disruption.
- Affects critical minerals or battery/solar inputs: lithium, cobalt, nickel, graphite, manganese, rare earths, polysilicon, silicon, cells, modules, inverters, or enclosures.
- Affects BESS or solar project development, procurement, financing, bankability, insurance, permitting, grid connection, or recycling.
- Reveals a customer opportunity, competitive development, or market shift relevant to the ICP.

### Priority guide
Based on past issues, these topics have ranked highest, in this order:
1. Inverter bans, cyber security, foreign ownership/control of energy assets
2. EU Battery Regulation (passport, due diligence, recycled content, carbon footprint)
3. Forced labour (EU FLR, UFLPA), Modern Slavery Acts, EPR / WEEE
4. CSDDD, CSRD, CBAM, SFDR, Omnibus

Within a tier, rank by how soon the reader can or must act (consultation closing, deadline, enforcement).

## Output requirements

For every relevant item, return:
- Priority: High / Medium / Low
- Headline or message summary
- Source type: Gmail newsletter / Slack #news / Public news
- Original source name and URL or Slack permalink
- Publication or message date
- One- or two-sentence factual summary
- Why it matters to the company
- Why it matters to the ICP
- Category: Regulation / BESS / Solar / Supply-chain risk / Critical minerals / ESG & human rights / Financing & bankability / Market & procurement / Technology & safety
- Geography: EU / UK / Europe / China / Global / Other
- Suggested action: newsletter item / customer alert / sales trigger / content idea / regulatory tracker update

## Ranking and deduplication

- Put High-priority items first, then Medium, then Low.
- Merge duplicate stories across Gmail, Slack, and public news into one entry.
- Retain all source links where the same story appears in multiple sources.
- Flag a story as time-sensitive if it concerns a deadline, consultation closing date, enforcement action, sanctions change, supply disruption, or imminent policy implementation.
- If confidence is low because the source is unclear, paywalled, or unverified, mark it as "Needs verification" rather than High priority.

## Delivery

Create a daily digest at 08:00 UK time covering the previous 24 hours, and a weekly digest every Monday at 08:00 UK time covering the previous seven days.

Deliver each digest to:
1. A Slack channel or DM specified by the user.
2. A structured spreadsheet or database with one row per story.
3. Optionally, an email digest.

Use the following fields in the spreadsheet/database:
date | priority | category | geography | headline | source_type | source_name | url_or_permalink | summary | relevance_to_company | relevance_to_icp | suggested_action | duplicate_of | needs_verification

### Monthly Notion save
On the monthly run, save the most relevant items to the Notion database whose URL the run instructions give, one row per story. Its properties are: the title, `Edition`, `Source`, `Notes / Flags`, `Selected for News` (checkbox).
- `Edition`: the issue month, e.g. `Oct 2026` (add the option if it doesn't exist)
- `Source`: Slack / Newsletter / Perplexity / Google News / Manual link
- Priority, time-sensitivity and every ⚠ flag go in `Notes / Flags`
- Leave the `Selected for News` checkbox unticked. The human picks the stories to run.

### Monthly research pack
On the monthly run, also save `research-pack-YYYY-MM.md` in this folder, in this structure:
- Header: window, compile date, window derivation, scope decisions
- Per story: `## N. Headline` · `**Priority rule:** N (topic)` · `### Verified facts` · `### ⚠ Verification flags` · `### Sources` (primary first) · `### ICP implication` · `### Suggested angle for the company`
- If a story continues one from the last issue, lead with what changed. Do not re-explain.
- End with the editorial spine: the one-sentence theme linking the stories.

## Before the first production run
- Show me the exact Gmail search queries, Slack channel configuration, Perplexity requests, Google News RSS URLs, schedule, destination channel, and output schema.
- Run a one-week historical test.
- Present the top 20 results for my review.
- Ask me to confirm the relevance thresholds, excluded terms, priority rules, and delivery destination before enabling recurring runs.
