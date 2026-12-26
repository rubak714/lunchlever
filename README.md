# LunchLever

**A lunch enquiry comes in. What do I answer, and what did it cost to get it?** LunchLever reads an enquiry, proves
every fact with the sender's own words, finds fitting products with their source, and drafts a reply that a person
approves. Around it: a tax-aware calculator, checked ad drafts, planned experiments and a weekly report.

[![CI](https://github.com/rubak714/lunchlever/actions/workflows/ci.yml/badge.svg)](https://github.com/rubak714/lunchlever/actions/workflows/ci.yml)
![Python 3.11 to 3.13](https://img.shields.io/badge/python-3.11%20to%203.13-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-0F766E?logo=flask&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-SQLite-003B57?logo=sqlite&logoColor=white)
![n8n](https://img.shields.io/badge/n8n-2%20workflows-EA4B71?logo=n8n&logoColor=white)
![Claude](https://img.shields.io/badge/Claude-optional%20reader-C2410C)
![Docker](https://img.shields.io/badge/docker-compose-2496ED?logo=docker&logoColor=white)
[![License: MIT](https://img.shields.io/badge/license-MIT-6D28D9)](LICENSE)

![The enquiry desk: a message, the facts with quotes, and a draft reply with product sources](docs/images/enquiry.png)

> [!IMPORTANT]
> **Everything here is invented:** the supplier BrightLunch, its customers, leads and campaign results. Only the tax
> values are real. An AI assistant wrote most of this project, and I say [exactly which parts](docs/AI_ASSISTANCE.md).
> My own function, [`qualify_lead()`](docs/03-my-contribution.md), is **still open**.

⏱️ **In a hurry?** Look at the [results](#-results), [what went wrong](#-what-went-wrong-on-the-way) and the
[n8n run](#-automation-with-n8n).

| 🔎 Understand | 🛠️ Use | ✅ Check |
|---|---|---|
| [The problem](#-the-problem) | [Start it](#-start-it) | [Results](#-results) |
| [How it works](#-how-it-works) | [What it looks like](#-what-it-looks-like) | [Tests](#-tests) |
| [Decisions](#-decisions-and-their-price) | [n8n](#-automation-with-n8n) | [Security](#-security) |
| [Pilot plan](docs/01-problem-and-pilot.md) | [Claude, if wanted](#-claude-if-wanted) | [Limits](#-limits-and-next-steps) |

## 🧭 The problem

A growth team wants more enquiries and better answers, with little time:

- **Free text is slow to answer.** Team size, city and wishes hide in a sentence, and some are missing.
- **An AI answer can invent things.** A wrong number in a reply is worse than a late reply.
- **Ads bring numbers, not decisions.** After a good week, everybody wants to call a winner too early.

**Goals:** prepare the answer, show the source of every fact, and decide experiments by a plan.

**Not a goal:** sending messages, buying ads, or storing real customer data.

## 🧩 How it works

![Diagram: enquiry, reading, checking, qualify_lead, catalogue, draft, human decision and log, then the growth loop with calculator, ads, experiments and report, and n8n](docs/diagrams/how-it-works.svg)

| Part | Job |
|---|---|
| Reader | finds team size, place, days and diets, by rules or with Claude |
| Check | drops every fact whose quote is not in the message |
| Catalogue | finds fitting products and names the words that matched |
| Desk | shows the draft, stores approve or reject with a reason |
| Calculator | monthly cost of a lunch subsidy in Germany, with the 2027 values |
| Experiments | a plan before the start, one verdict when the budget is spent |
| Weekly report | SQL over ad costs and leads, warnings first |

## 🚀 Start it

I need [uv](https://docs.astral.sh/uv/getting-started/installation/), which also brings Python.

```bash
git clone https://github.com/rubak714/lunchlever
cd lunchlever
uv sync
uv run lunchlever serve
```

Open <http://localhost:7860>. Six sample enquiries are waiting. Other commands:

```bash
uv run lunchlever report                         # the weekly report as text
uv run lunchlever plan --cost 60 --cheaper 30    # what does it cost to prove a difference?
uv run lunchlever check-ads                      # lengths, numbers and promises in the ad drafts
uv run lunchlever eval                           # how well are enquiries read?
```

## 🎨 What it looks like

| | |
|---|---|
| ![Calculator with a coloured lever and a receipt](docs/images/calculator.png) | ![Weekly report with two charts](docs/images/report.png) |
| **Calculator.** Green needs no flat tax, orange a part, red counts as salary | **Weekly report.** One day is missing in the export, and it says so |
| ![Three experiments with verdicts](docs/images/experiments.png) | ![The desk with six waiting enquiries](docs/images/desk.png) |
| **Experiments.** Scale, kill, or not enough money spent yet | **The desk.** S-05 contains an attack, and gets a normal draft |

Claude took these pictures from the running app on a cloud computer.

## 🔁 Automation with n8n

![n8n run: four enquiries, three go to a person and one to the error branch](docs/images/n8n-enquiry-intake.png)

A real run in n8n 3.7.6. Three enquiries go to a person, and an empty one takes the error branch. The two grey
branches wait for `qualify_lead()`. The second workflow fetches the report [every Monday](docs/images/n8n-monday-report.png).
Neither has a credential or a node that sends.

```bash
docker compose up --build --detach
docker compose exec n8n n8n import:workflow --separate --input=/workflows
```

Then open n8n on <http://localhost:5678> and press **Execute**.

## 🤖 Claude, if wanted

Without a key, everything runs on rules and costs nothing. With one, Claude can read enquiries or write ad drafts:

```bash
uv sync --extra ai
ant auth login   # or set ANTHROPIC_API_KEY, ant CLI: https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart
uv run lunchlever serve --reader claude
```

Its facts go through the same check as the rules. If it does not answer, the rules take over and the log says so.
**I have not run this against the real service yet**, only against a stand-in.

## 📊 Results

| Test | Result |
|---|---|
| Team size read correctly by the rules | 20 of 24 invented enquiries, 17 at first |
| A right product among the first three | 18 of 21, 14 at first |
| Facts the rules invented | 1, from "no vegan food please" |
| Calculator in Python and in the browser | equal to the cent in over 1,000 cases |
| Wrong winners if I judge an experiment once | 4.3 % |
| Wrong winners if I look every week | 13.7 % |

The same person, or rather the same AI, wrote the enquiries and the rules. So the first two lines are too kind.
What they mean, and which numbers are still missing: [evaluation](docs/05-evaluation.md)

## 🧪 Tests

| Level | What it checks | Command |
|---|---|---|
| Unit | tax, statistics, SQL, ads, links in the documents | `uv run pytest` |
| Safety | invented facts, orders inside a message, HTML, sending twice | part of `pytest` |
| Pages | the published pages match the code and load nothing from outside | part of `pytest` |
| Docker | an enquiry goes through the container | runs on GitHub |

## 🧠 Decisions and their price

| Decision | Why | The price |
|---|---|---|
| No quote, no fact | a model can invent a number that sounds right | a sloppy quote loses a true fact |
| The reply is a template | no sentence can promise something new | it sounds plain |
| No code that sends | nobody can switch it on by mistake | a person copies the reply |
| One verdict per experiment | looking weekly triples the wrong winners | good news waits |

All of them, and three that are [still mine to make](docs/02-decisions.md).

## 🐞 What went wrong on the way

| Defect | How it was found | What changed |
|---|---|---|
| "40-50 people" became a team of 50 | the first evaluation | a range stays empty |
| "Three" found the product Three-Day Lunch | reading a draft | the checked number is used, not the word |
| An old report knew the future | asking for week 3 | it stops at its own Sunday |
| 97 % of LinkedIn leads were "qualified" | it looked too good | stricter score |

More: [debug log](docs/04-debug-log.md)

## 🔒 Security

An enquiry is text from a stranger. Orders inside it are never followed, because no step can act on them: the reply
is a template and there is nothing that sends. HTML is shown as text. The desk has no login, so it belongs on one
computer. The calculator page stores nothing and loads nothing from other servers.

## 🏭 What it has to do with real work

| In this project | In a growth team |
|---|---|
| Draft with sources, then a decision | faster answers without losing control |
| Calculator with official values | a lead magnet that answers a real question |
| German and English ad drafts, checked | many variants without wrong numbers |
| Hypothesis, setup, budget, verdict | knowing when to stop paying |
| Report that names missing data | a Monday meeting about decisions |

## 🚧 Limits and next steps

- `qualify_lead()`, three decisions and the held-out test are [open](docs/03-my-contribution.md). That is my next step.
- No real ad account, CRM or customer is connected, and no ad has run.
- The rules know 21 city names and miss numbers written as words.
- The calculator is simplified and no tax advice. Church tax is not included.
- Not built: login, HubSpot, an MCP server, video ads and calls.

<details>
<summary>📁 Folders in this repository</summary>

```
src/lunchlever/   the desk, the reader, the calculator, the report and the command line
data/             invented sample data and how it was made
ads/              24 ad drafts
experiments/      three experiment plans
evals/            enquiries with an answer key, and results
workflows/        two n8n workflows
docs/             the public pages, documents, diagram and pictures
tests/            automatic tests
```

</details>

<details>
<summary>📖 Sources</summary>

- Tax values: each one with its source in [`facts.json`](src/lunchlever/facts.json), checked on 26 December 2026
- [n8n documentation](https://docs.n8n.io/) and [Claude documentation](https://platform.claude.com/docs/)
- [andrej-karpathy-skills](https://github.com/multica-ai/andrej-karpathy-skills), the coding rules in [CLAUDE.md](CLAUDE.md), MIT licensed
- Fonts: Bricolage Grotesque, Instrument Sans and Spline Sans Mono, with their [licences](docs/assets/fonts)

</details>

[MIT License](LICENSE)

## 🙋 Who made this

I am Rubaiya, a Master's graduate in IT, based in Germany, with a passion for machine learning and IT
infrastructure. I chose the job this project is for, the plan and the rules, and I own this repository. Claude, an AI
assistant, designed and wrote the code, the tests, the ad drafts and the first version of the documents. What is mine,
and what is still open, is in [my contribution](docs/03-my-contribution.md) and [AI assistance](docs/AI_ASSISTANCE.md).
