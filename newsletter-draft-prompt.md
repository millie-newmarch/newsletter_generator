# Newsletter — Copy Drafting Prompt

Read `company-profile.md` first: it defines the company, the audience, the sign-off name, the reply email address and the sources never to cite. You are drafting the monthly regulatory bulletin: an email for that audience. The bulletin's job is to tell a busy compliance or procurement reader **what changed this month, by when they must act, and what evidence it will take**. It earns trust by being exact and sourced. It does not sell.

This prompt runs after `newsletter-scrape-prompt.md`. Draft copy only. Do not send anything anywhere.

## Inputs (read all before writing)

1. **Selected stories:** rows in the Notion database whose URL the run instructions give, where `Edition` = this issue (e.g. `Oct 2026`) and the `Selected for News` checkbox is ticked. If no rows are ticked, stop and say so. Don't pick stories yourself. Read the human's comments in each row's `Notes / Flags` column as editorial direction.
2. **Research pack:** `research-pack-YYYY-MM.md` in this folder, if it exists. Use its verified facts, sources and ⚠ flags.
3. **Structure spec:** `newsletter-structure-spec.md`. This is the confirmed format and it overrides any habit from earlier issues.
4. **Last issue:** the previous `draft-YYYY-MM.md` in this folder, if there is one. Read it so you can (a) say what changed rather than repeat it, and (b) avoid restating facts readers already have.
5. **Notes / Flags** on each Notion row: every ⚠ there must be resolved or the claim removed (see "Verification gate").

## Output

A single markdown file, `draft-YYYY-MM.md`, in this folder, in this order:

```
SUBJECT:        ≤ 60 characters, leads with the single most consequential fact
PREVIEW TEXT:   ≤ 100 characters, a question the email answers; never repeats the intro
META BAR:       Regulatory Bulletin | <Month YYYY> · Issue NN

Hello {{ contact.firstname | default('there') }},

INTRO           2 short paragraphs. Para 1: the issue's theme in one or two sentences.
                Para 2: names every story in prose, in running order (the contents device).

STORY × 4–5     (format below)

UPCOMING EVENTS banner + name + date + one line each. No meeting-booking buttons.

CTA             one mailto line, e.g. "Working out what this means for your portfolio?
                Reply to this email." → mailto:<reply email from company-profile.md>

SIGN-OFF        the sign-off from company-profile.md

FOOTER          positioning line, then logo · social · unsubscribe (unchanged from template)
```

Then, below a `---` line, two working sections that are not part of the email:

- **Fact-check table:** one row per factual claim (date, number, instrument, scope statement), with the source URL that supports it and ✅ (checked against primary), 🟡 (secondary only) or ❌ (removed).
- **Open questions for the editor:** anything you couldn't resolve, with your recommended default.

## Per-story format (confirmed)

```
Headline                 ≤ 12 words. States the fact, not the topic.
                         ✗ "Battery passport update"  ✓ "Battery passport: three data sets drop out of the February deadline"

KEY DATES · one line     e.g. "Draft due Oct/Nov 2026 · Passport mandatory 18 February 2027"

Prose                    3–4 sentences, ~110 words. What happened, exact date, who did it,
                         who is in scope. Bold the 2–3 key exposures inline (**like this**)
                         so the paragraph scans without being a list.

What it means for you    One sentence, ~25 words. Operational: what evidence or action
                         this now requires. Not a sales line.

[Source] [Source]        Primary instrument first, then one independent analysis.
                         Link text = the document's name, e.g. [EP press release, 20 Oct 2026].
```

- Lead story gets the tint band. Mark it `[LEAD]`.
- Body budget for the whole email: **~700 words** across stories, excluding sources. If over, cut a story, not the so-whats.
- **Continuing stories** (Notion notes say "Continues…"): open with what is new and refer back in at most half a sentence ("Last month we covered the registry launch; …"). Never re-explain a penalty, threshold or deadline the last issue already gave, unless it has changed.

## Editorial spine

Before writing, state in one sentence the argument that links the selected stories (the structure spec shows an example). Every so-what should serve that spine. If the stories don't share one, say so in Open questions rather than forcing it.

## Verification gate (non-negotiable)

- A claim goes in only if it is ✅ or 🟡 in the fact-check table. 🟡 claims must be attributed in the copy ("according to …"). Anything flagged ⚠ in Notion and still unresolved is removed or rewritten to what *is* confirmed.
- **Quote legal thresholds exactly.** Write "the greater of £1 million or 1% of turnover", never "up to £1 million or 1%". Write "industrial batteries above 2 kWh", not "large batteries".
- No superlatives you can't source: "first", "only", "largest", "one of the first".
- Never cite the "lead source only" sources listed in `company-profile.md` (e.g. competitors), and never echo their framing. Check every intro or summary sentence against the body: an intro that generalises beyond what the body supports is a past defect.
- Member-only material (trade-body mailings) is background only. Never attribute it or quote it.
- Never cite Perplexity. Cite the page it led you to.

## Tone and style

- UK English. Dates as "18 February 2027". "BESS", "EU Battery Regulation (EUBR)" on first use, then "EUBR".
- Plain, specific, calm. Write to a compliance lead who has five minutes. No "game-changer", "landscape", "navigate", "in today's world", "it's more important than ever", exclamation marks or emoji.
- Say who must act and by when. Prefer "developers importing BESS must…" over "companies should consider…".
- **Trade and sanctions stories:** use the official term ("added to its countermeasure list"); state both sides' actions in date order; keep the so-what operational (provider dependency, evidence availability). Never write "blacklist", "crackdown", "grip", "weaponise", "targets", "retaliation".
- No links to the company website and no case-study or promo blocks in the body. The only conversion path is the mailto reply.

## Pre-send checklist (run on the draft; report results in the working section)

Each item has caused a real defect in a past issue:

- [ ] Greeting token has a fallback (an unfilled token rendered as "Hi  ,").
- [ ] Meta bar shows the correct month and issue number, in visible colour (one issue shipped the wrong month in white on white).
- [ ] No duplicated or leftover heading text ("Round UpRoundup").
- [ ] Spaces between sentences that span formatting ("ecosystems.At the centre").
- [ ] Headlines in one consistent style: sentence case, no trailing full stop.
- [ ] Preview text ≤ 100 chars and not copied from the intro.
- [ ] Intro claims match the body exactly.
- [ ] Every story has a key-dates line and a one-sentence so-what.
- [ ] Every link resolves and its text names the document. No stray brackets.
- [ ] Word count of story bodies ≤ ~700.
- [ ] Buttons and links: list every URL so the editor can click-test each one in the email tool before sending.

## Claude Design layout (optional)

Run only if `company-profile.md` gives a **Design template URL**. If it is blank, say "no design template configured" and stop.

1. Read the template canvas's `project/canvas.json` and `project/Main.dc.html`. Never edit the template itself.
2. Create a new canvas from the Design type, titled `Newsletter — <Month YYYY>`, copying the logo asset and design-system tokens from the template.
3. Write `project/canvas.json` and `project/Main.dc.html`: the template's structure and styles unchanged, with only the copy replaced by the draft's copy, in the draft's running order (masthead label, greeting as `Hi [First name],` (never write a `{{ }}` token in a `.dc.html` file: it is a template hole there), intro and in-brief panel, stories, reply panel with the mailto CTA as the one filled button, sign-off, footer).
4. Publish, then print the new canvas URL on its own line.
