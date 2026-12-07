# Newsletter runner

A small local web app that drives Claude Code through a monthly newsletter workflow:

1. **Run news scrape**: collects stories from the sources you tick (Gmail newsletters, a Slack channel, Perplexity, Google News RSS) and saves them as rows in a Notion database.
2. **Pick stories in Notion**: you tick *Selected for News* on the rows you want.
3. **Draft**: Claude writes `draft-YYYY-MM.md` from the ticked rows, following `newsletter-draft-prompt.md`. Optionally it then lays the draft out as a Claude Design canvas.

There is also a **LinkedIn** tab: paste a draft post and get a lightly edited version, four hook options and a restructure plan.

The app is one Python file using only the standard library. All the AI work is done by the `claude` command (Claude Code) running the prompt files in this folder.

> **Licence:** this repository has no LICENSE file. Check licensing with the owner before you reuse or redistribute it.

> **Tuning:** the example scrape queries and topic priorities in `newsletter-scrape-prompt.md` are written for EU battery-storage and solar supply-chain news. Rewrite them for your sector.

## 1. Prerequisites

Verified on this setup (other versions are untested):

| Tool | Version verified | Notes |
|---|---|---|
| macOS | 15.6.1 | The app uses `osascript` and `open`, so it is **macOS only**. Claude Code's docs list macOS 13.0+ as its minimum. |
| Python | 3.9.6 (`/usr/bin/python3`) | Standard library only. There is no `pip install` step. |
| Claude Code | 2.1.337 | Needs a Pro, Max, Ultra, Team, Enterprise or Console account; the free claude.ai plan does not include it ([setup docs](https://code.claude.com/docs/en/setup)). |
| `curl`, `jq` | 8.7.1, 1.7.1 | Only for the Perplexity source. Both ship with or install easily on macOS. |
| Git | 2.39.5 | To clone this repository. |
| Google Chrome | optional | If present, the app opens as a Chrome app window; otherwise it opens your default browser. |

You also need a free or paid **Notion** account, and, depending on the sources you tick, **Gmail** and **Slack** accounts.

## 2. Install Claude Code and log in

```bash
curl -fsSL https://claude.ai/install.sh | bash
```

Open a **new** terminal window, then:

```bash
claude --version     # should print a version
claude               # follow the browser prompts to log in, then quit with /exit
```

(Homebrew alternative: `brew install --cask claude-code`.)

## 3. Connect Notion, Gmail and Slack to Claude

The app calls these through your Claude account's connectors:

1. Go to <https://claude.ai/customize/connectors>.
2. Click **+** next to *Connectors*, pick **Notion**, click Connect and follow the prompts. Repeat for **Gmail** and **Slack** if you will use those sources.
3. Team/Enterprise plans: an Owner must first enable the connector in organization settings. Each person still authenticates individually.

Claude's docs say connectors work in Claude Code, but give no separate Claude Code steps. If a source fails with `✗ blocked: ...` lines in the log, see Troubleshooting.

## 4. Get the code

```bash
git clone https://github.com/millie-newmarch/newsletter_generator.git newsletter-runner
cd newsletter-runner
```

There are no dependencies to install.

## 5. Fill in your company profile

Open `company-profile.md` and replace every `[bracketed]` value. The prompts read it.

## 6. Create the Notion database

In Notion create a database with these properties (types inferred from how the prompts use them):

| Property | Type |
|---|---|
| Name (the title) | Title |
| Edition | Select (e.g. `Dec 2026`; the scrape adds new options itself) |
| Source | Select |
| Notes / Flags | Text |
| Selected for News | Checkbox |

Open the database as a full page and copy its URL from the browser address bar.

## 7. Add your keys and settings

```bash
cp .env.example .env
```

Edit `.env` (it is git-ignored; never commit it):

- `NOTION_DATABASE_URL`: the URL from step 6. **Required.**
- `PERPLEXITY_API_KEY`: **optional**, only for the Perplexity source. Create a key in the Perplexity API Console under **API Keys → Generate API Key** (<https://console.perplexity.ai/project/keys>); the project needs API credits. It is shown once, so copy it straight away. If you skip it, untick Perplexity in the app.

Note: the scrape step runs `source .env` through Claude's shell tool so it can call Perplexity, which means Claude can read this file during a scrape.

## 8. Choose your news sources

The app can pull stories from four built-in sources. In the app, tick the ones you want for each run; unticked sources are skipped completely.

| Source | What it reads | Needs | Where you configure it |
|---|---|---|---|
| Gmail newsletters | Newsletter and industry emails in your inbox for the run window (read-only) | Gmail connector (step 3) | `company-profile.md` → *Gmail known senders*; the subject/sender search rules in `newsletter-scrape-prompt.md` → *1. Gmail newsletters* |
| Slack channel | New messages and threads in one channel (read-only) | Slack connector (step 3) | `company-profile.md` → *Slack channel to monitor* (one channel only) |
| Perplexity | Public news found by asking Perplexity your query templates | API key in `.env` (step 7), `curl`, `jq` | The *Query templates* list in `newsletter-scrape-prompt.md` |
| Google News RSS | Public news from Google News searches; fallback and cross-check for Perplexity | Nothing extra | The same *Query templates* list |

**Specific websites.** There is no separate "website" source. Two ways to cover a site:
- **Free chat** mode (tick the box in the app): paste links, one per line. Each link becomes one researched story.
- Add `site:example.com` to a query template. The prompt says the RSS queries can use `site:`.

**Other communication channels** (for example Teams or WhatsApp) are **not supported**. Only Gmail and Slack have built-in readers.

**Tailoring for your sector.** The shipped query templates, relevance rules and priority guide are for EU battery-storage and solar supply-chain news. Replace them in `newsletter-scrape-prompt.md` with your own topics before the first run.

## 9. Create a newsletter design template in Claude Design

This step is optional. Without it, the app still writes `draft-YYYY-MM.md`; the template only turns that draft into a laid-out email canvas.

1. In Claude Design, build **one** finished canvas for your newsletter: your logo, colours, fonts and the sections below. Treat it as the template; the tool never edits it.
2. Publish or save it so it has a URL, and paste that URL into `company-profile.md` → *Design template URL*. Leave it blank to skip the design step.
3. After each draft, the app opens Terminal and Claude copies your template into a **new** canvas for that month, replacing only the copy.

Build the template with these parts, in this order (they match the sections of the draft the prompt copies in):
- A masthead label, for example `MONTHLY NEWSLETTER · <MONTH YYYY>`.
- A greeting line, `Hi [First name],`. Do not put `{{ }}` tokens in a design canvas: Claude Design treats them as template holes.
- An intro paragraph, then an "In brief" panel with one sentence per story.
- A story block that can repeat: headline, a key-dates line, a prose paragraph, a "What it means for you" line and source links (a number and topic tag are optional extras).
- A reply panel with one filled button that is a `mailto:` link to your reply-to address.
- A sign-off line and a footer.

The tool's draft prompt says the template canvas contains `project/canvas.json` and `project/Main.dc.html`, plus logo and design-system token files. I could not verify the exact Claude Design menu steps for building a canvas or getting its URL, so follow Claude Design's own help for those.

## 10. Run

```bash
python3 newsletter_app.py
```

A window opens at `http://127.0.0.1:8765/` (pass `--no-window` to start only the server). The page loads two fonts from Google Fonts, so it needs an internet connection to look right.

1. Set **Edition** (format `Dec 2026`), tick the sources you want, click **Run news scrape**. The log fills like this:

```
=== scrape · Dec 2026 ===
  → Bash
  → mcp__claude_ai_Notion__notion-create-pages
...
✓ done (scrape)
```

   Notion opens when it finishes.
2. In Notion, tick **Selected for News** on the stories to run. Back in the app tick *I've ticked the stories for this edition*.
3. Click **Create draft and design**. The draft is written to `draft-2026-12.md` (for that edition). Afterwards the app opens Terminal and starts a Claude Design session; if `company-profile.md` has no design template URL, Claude says so and stops. Use **Open draft** to open the file.

**Free chat** mode researches only links you paste, one story per link.

Quit with the **Quit** button.

## 11. Tests

```bash
python3 test_linkedin.py
```

Makes one real `claude` call (it uses your Claude usage) and checks the LinkedIn editor's output. It prints `PASS` followed by the edited post and hooks.

## Troubleshooting

| Symptom | Fix |
|---|---|
| `Set NOTION_DATABASE_URL in .env ...` | Do step 7. The file must be named `.env` and sit next to `newsletter_app.py`. |
| `command not found: claude` / nothing happens on Run | Redo step 2 in a new terminal. The app looks for `claude` on your PATH, then at `~/.local/bin/claude`. |
| `✗ blocked: mcp__claude_ai_...` in the log | That connector is not connected or not permitted. Redo step 3, or untick that source. |
| Perplexity returns HTTP 429, or the key is missing | The scrape retries and falls back to Google News RSS. Check the key in `.env`. |
| `Edition must look like 'Oct 2026'` | Use a three-letter month and four-digit year. |
| `No draft-YYYY-MM.md yet.` | Run **Create draft** first. |
| Running `python3 newsletter_app.py` just re-opens the window | The app is already running on port 8765. Use **Quit** in the existing window first. |
| `Tick at least one scrape source.` | Tick a source, or use Free chat with at least one link. |

## Files

- `newsletter_app.py`: the app
- `company-profile.md`, `newsletter-scrape-prompt.md`, `newsletter-draft-prompt.md`, `newsletter-structure-spec.md`: newsletter prompts and format
- `linkedin-draft-prompt.md`, `linkedin-hook-guidelines.md`: LinkedIn tab prompts
- `test_linkedin.py`, `.env.example`, `.gitignore`
