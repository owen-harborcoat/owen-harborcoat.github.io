# Harborcoat Social

**An AI content-automation pipeline that turns a topic, a link, or an industry news feed into review-ready LinkedIn posts, X posts, and a weekly newsletter — then exports them as scheduler-ready JSON.**

> Portfolio demo project. Everything here runs on **synthetic sample data** — the
> companies, CVEs, feeds, and accounts are fictional. No real company, account, or
> credential is included. API keys are read from environment variables and are
> never committed.

```bash
pip install -r requirements.txt
python main.py demo        # generates 8 drafts from 5 sample inputs — no API key needed
```

---

## The problem this solves

Showing up consistently on LinkedIn and X with content that actually sounds like
your business is a real job, and most owners don't have hours each week to read
the news, decide what's worth saying, and write it in a steady voice. Harborcoat
Social does that legwork: it pulls in source material (a topic you give it, a
link, or a stream of industry news), uses an AI *editorial brain* to judge what's
worth posting and pick a clear angle, and drafts ready-to-publish LinkedIn posts,
X posts, and a weekly newsletter that all sound like the same brand. Nothing goes
out automatically — every draft waits for a human to read, tweak, and approve,
then exports cleanly into a scheduling tool. The result is a credible, on-brand
presence that takes minutes a day to oversee instead of hours to produce.

*(The bundled demo is voiced as "Harborcoat Technologies," a fictional cybersecurity
consultancy, to show the brand-voice control in action.)*

## Architecture

```mermaid
flowchart LR
    subgraph IN[" Inputs "]
        A1["Topic / URL / snippet<br/><code>generate</code>"]
        A2["Cybersecurity RSS feeds<br/><code>fetch</code>"]
        A3["Bundled samples<br/><code>demo</code> · no keys"]
    end

    A1 --> DB[("SQLite<br/>articles + drafts")]
    A2 --> DB
    A3 --> DB

    DB --> BRAIN{{"Editorial brain<br/>score + choose angle"}}
    BRAIN -->|live mode| NV["NVIDIA build API"]
    BRAIN -->|offline mode| SMP["samples/*.json"]

    BRAIN --> WR["Platform writers"]
    WR --> LI["LinkedIn draft"]
    WR --> XP["X draft"]
    WR --> NL["Newsletter draft"]

    LI --> REV["review<br/>edit · approve"]
    XP --> REV
    NL --> REV

    REV --> EXP["export<br/>scheduler-ready JSON"]
    REV -. optional live .-> LATE["Late scheduler"]
```

The same code path runs in two modes. **Offline** (the default when no
`NVIDIA_API_KEY` is set) serves every AI step from the synthetic files in
`samples/`, so the whole workflow is demoable with zero setup. **Live** mode swaps
in real model calls to the [NVIDIA build API](https://build.nvidia.com) — nothing
else about the flow changes.

## The workflow

| Step | Command | What happens |
| --- | --- | --- |
| **Generate** | `python main.py demo` | Seed 5 sample inputs, score them, and draft LinkedIn + X posts for each selection. |
| | `python main.py generate --topic "..."` | Or bring your own input — a topic, `--url`, or `--snippet`. |
| **Review / edit / approve** | `python main.py review` | Step through each draft: **a**pprove, **e**dit (opens your editor), **i**mage, **d**elete, **s**kip, **q**uit. |
| **Export** | `python main.py export` | Write the approved drafts to scheduler-ready JSON (`--all` exports every draft). |
| **Newsletter** | `python main.py newsletter` | Compile the week's stories into a newsletter (JSON for a site, HTML email, and LinkedIn-ready text). |

Other commands: `status`, `history`, `fetch` (live RSS ingestion), `plan`
(interactive editorial brain), `run` (full fetch + plan pipeline), `publish`
(live scheduler), `sync` (pull engagement metrics), `init`.

## Try it in 30 seconds

```bash
pip install -r requirements.txt

python main.py demo        # generate drafts from the sample data (no keys)
python main.py review      # approve a couple of drafts
python main.py export      # write output/scheduler/latest.json
```

Pre-generated example output is committed under [`examples/`](examples/) so you can
see the shape of the results without running anything:

- [`examples/scheduler-export.json`](examples/scheduler-export.json) — scheduler-ready posts
- [`examples/newsletter.json`](examples/newsletter.json) — a compiled weekly newsletter

## What this demonstrates

- **A consistent brand voice** across every post and the newsletter, so the content
  sounds like one company instead of a different writer each day.
- **An AI editor that decides what is worth posting** and picks an angle, rather than
  blindly turning every news item into a post.
- **Content tailored to each platform** — longer explainer-style posts for LinkedIn,
  short and punchy ones for X, plus a weekly newsletter draft.
- **A human approval gate built in** — you review, edit, and approve every draft
  before anything is scheduled, so nothing posts without sign-off.
- **Clean, scheduler-ready output** that exports straight into a posting tool, so
  approved content slots into the calendar without copy-paste.
- **A no-setup offline demo** with built-in sample data, so a prospective client can
  see exactly how it works before connecting any accounts or keys.
- **A swappable AI provider** set through a single config value, so the same tool can
  run on different models as needs or budgets change.

## Going live (optional)

Live mode is entirely optional — the demo never needs it.

1. Copy the env template and add your own key:
   ```bash
   cp .env.example .env
   # then edit .env and set NVIDIA_API_KEY=nvapi-...
   ```
2. Run any command normally. With a key present, generation calls the model
   instead of the samples:
   ```bash
   python main.py generate --topic "MFA fatigue attacks on IT help desks"
   ```

| Variable | Purpose | Required |
| --- | --- | --- |
| `NVIDIA_API_KEY` | Live AI generation (NVIDIA build API) | Live mode only |
| `LATE_API_KEY` | Publish to the [Late](https://getlate.dev) social scheduler | Optional |
| `UNSPLASH_ACCESS_KEY` | Attach stock images to posts | Optional |
| `GMAIL_ADDRESS` / `GMAIL_APP_PASSWORD` | Send the newsletter as email | Optional |

**Secrets are read from environment variables only** (via a local `.env` that is
listed in `.gitignore`). No key is ever hard-coded or committed. The defaults make
the offline demo work with an empty environment.

## Project structure

```
main.py          # Typer CLI: demo, generate, review, export, newsletter, fetch, publish...
brain.py         # Editorial brain + post/newsletter generation (NVIDIA live / samples offline)
fetch.py         # RSS ingestion + de-duplication (live input source)
memory.py        # SQLite layer: articles, drafts, approvals, editorial log
publish.py       # Late scheduler integration (live publishing + engagement sync)
newsletter.py    # Newsletter output: site JSON, HTML email, LinkedIn text
config.py        # Settings + secrets, all from environment variables
sampledata.py    # Loader for the offline sample data
samples/         # Synthetic inputs + canned AI outputs that power the offline demo
prompts/         # Brand voice + per-platform generation prompts
examples/        # Pre-generated example output (scheduler JSON, newsletter)
Dockerfile       # Containerized run for scheduled automation (e.g. Railway cron)
```

## Tech stack

Python 3.11+ · [Typer](https://typer.tiangolo.com) (CLI) ·
[Rich](https://rich.readthedocs.io) (terminal UI) · SQLite ·
[httpx](https://www.python-httpx.org) · [NVIDIA build API](https://build.nvidia.com)
(OpenAI-compatible). No paid service is required to run the demo.

## Automation

The pipeline is container-ready (`Dockerfile` + `entrypoint.sh`) for scheduled,
hands-off runs — for example a daily cron on Railway that fetches news, drafts
posts, and compiles the weekly newsletter on Sundays. Human review still gates
anything that publishes.
