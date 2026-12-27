# LunchLever

**LunchLever turns a messy lunch enquiry into a checked reply that a person approves, and shows a growth team what
its ads really bring.**

[![CI](https://github.com/rubak714/lunchlever/actions/workflows/ci.yml/badge.svg)](https://github.com/rubak714/lunchlever/actions/workflows/ci.yml)
![Python 3.11 to 3.13](docs/badges/python.svg)
![Web: Flask](docs/badges/flask.svg)
![Data: SQLite and SQL](docs/badges/sqlite.svg)
![n8n: 2 workflows](docs/badges/n8n.svg)
![Claude: optional reader](docs/badges/claude.svg)
![Docker compose](docs/badges/docker.svg)
[![License: MIT](docs/badges/license.svg)](LICENSE)

![The enquiry desk: a message, the facts with quotes, and a draft reply with product sources](docs/images/enquiry.png)

> [!IMPORTANT]
> **Everything here is invented:** the supplier BrightLunch, its customers, leads and campaign results. Only the tax
> values are real. An AI assistant wrote most of this project, and I say [exactly which parts](docs/AI_ASSISTANCE.md).
> My own function, [`qualify_lead()`](docs/03-my-contribution.md), is **still open**.

👉 **Try it in the browser:** [calculator, weekly report, experiments and ad drafts](https://rubak714.github.io/lunchlever/)

## 🌍 The real problem, and who it helps

A company writes: "We are 80 people in Bonn and need lunch three days a week." Somebody has to read this, find the
facts, look through the products and write an answer. Then the next message comes. If the answer is late, the
customer may ask somebody else. If it is wrong, trust is gone.

These people have the problem, and this is how the project could help them:

<table>
<tr><th width="280" align="left">Who</th><th width="560" align="left">What gets easier</th></tr>
<tr><td>Sales team</td><td>The reply is already drafted. They check it and decide, and do not start from an empty page.</td></tr>
<tr><td>Marketing team</td><td>They see what one good lead costs, and stop an ad because of a plan and not because of a feeling.</td></tr>
<tr><td>Office or HR manager</td><td>The calculator tells them what a lunch subsidy costs in Germany, without a sales call.</td></tr>
</table>

**The business value:** answer sooner, promise nothing wrong, and spend ad money on what works. I have not measured
this in a real company. How a company could test it: [pilot plan](docs/01-problem-and-pilot.md)

## 🧒 How I would explain it to a 10-year-old

Imagine you run a sandwich shop. You get a letter: "We are 80 people. We like cheese. Can you help us?"

My program is your helper. It reads the letter and underlines the important words: **80 people** and **cheese**.
Then it looks at your menu and finds the cheese sandwiches. Then it writes a nice answer for you.

But the helper may not post the answer. **You read it first. You say yes or no.**

The helper also has one rule: no guessing. If the letter does not say how many people, the helper may not make up a
number.

And the ads? You hang up two posters to see which one brings more people. After one day, the red poster is winning.
Is it really better, or just lucky? You wait until the end, and then you count.

## 🎨 What it does

It has one desk for enquiries, and pages that anybody can open:

<table>
<tr><th width="420" align="left">For the team</th><th width="420" align="left">For everybody</th></tr>
<tr><td><img src="docs/images/desk.png" alt="The desk with six waiting enquiries" width="410"><br><b>Desk.</b> Every enquiry waits here for a person.</td><td><img src="docs/images/calculator.png" alt="Calculator with a coloured lever and a receipt" width="410"><br><b>Calculator.</b> Pull the lever and read the monthly cost.</td></tr>
<tr><td><img src="docs/images/report.png" alt="Weekly report with two charts" width="410"><br><b>Weekly report.</b> Problems come first, then the numbers.</td><td><img src="docs/images/experiments.png" alt="Three experiments with verdicts" width="410"><br><b>Experiments.</b> Keep an ad, stop it, or wait.</td></tr>
</table>

There are also [24 ad drafts](ads/variants.json) in German and English. A program checks every number in them.

## 🧩 How it works

![Diagram: enquiry, reading, checking, qualify_lead, catalogue, draft, human decision and log, then the growth loop with calculator, ads, experiments and report, and n8n](docs/diagrams/how-it-works.svg)

The same way in words, step by step:

<table>
<tr><th width="280" align="left">Step</th><th width="560" align="left">What happens</th></tr>
<tr><td>1. Read</td><td>It looks for team size, place, days and diets.</td></tr>
<tr><td>2. Check</td><td>Every fact needs a quote from the message. No quote, no fact.</td></tr>
<tr><td>3. Search</td><td>It finds products and shows their number, such as P-02, and the words that matched.</td></tr>
<tr><td>4. Draft</td><td>It fills in a fixed letter. So it cannot promise something new.</td></tr>
<tr><td>5. Decide</td><td>A person approves or rejects. The reason is saved. <b>Nothing is sent.</b></td></tr>
</table>

n8n connects the steps. In this real run, three enquiries go to a person and an empty one goes to the error branch.
The two grey branches wait for `qualify_lead()`:

![n8n run: four enquiries, three go to a person and one to the error branch](docs/images/n8n-enquiry-intake.png)

Why it is built this way, and what each choice costs: [decisions](docs/02-decisions.md)

## 📊 Results

I tested the reading rules on 24 invented enquiries. The first run was weaker, so they were improved once:

![Bar chart: how often the rules were right, first run and after one round of fixes](docs/images/results.svg)

**Be careful with this picture.** The same AI wrote the rules and the enquiries, and the blue bars use the enquiries
that showed the mistakes. A fair test with new enquiries is [still open](evals/README.md).

The other checks, and what they mean:

<table>
<tr><th width="280" align="left">Check</th><th width="560" align="left">Result</th></tr>
<tr><td>Invented facts</td><td>1. The rules read “no vegan food please” as a wish for vegan food.</td></tr>
<tr><td>Calculator</td><td>Python and the web page agree to the cent in more than 1,000 cases.</td></tr>
<tr><td>Waiting until the end of an ad test</td><td>A lucky ad wins in 4 of 100 tests.</td></tr>
<tr><td>Looking every week and stopping early</td><td>A lucky ad wins in 14 of 100 tests. That is why I wait.</td></tr>
</table>

All numbers: [evaluation](docs/05-evaluation.md). What broke on the way: [debug log](docs/04-debug-log.md)

## 🛠️ Tools I used, and why

Each tool has one clear job:

<table>
<tr><th width="280" align="left">Tool</th><th width="560" align="left">Why this one</th></tr>
<tr><td>Python and Flask</td><td>Python does the work, and Flask shows it in the browser.</td></tr>
<tr><td>SQLite and SQL</td><td>All data is in one file. The report is made of short SQL questions.</td></tr>
<tr><td>n8n</td><td>It connects the steps, and people can see the flow without reading code.</td></tr>
<tr><td>Claude (optional)</td><td>It can read messages the rules do not understand. Its answers go through the same check.</td></tr>
<tr><td>Docker</td><td>The desk and n8n start together with one command.</td></tr>
<tr><td>pytest and GitHub Actions</td><td>Every change is tested before anybody trusts it.</td></tr>
</table>

## 🚀 Try it yourself

You need [uv](https://docs.astral.sh/uv/getting-started/installation/). It also brings Python.

```bash
git clone https://github.com/rubak714/lunchlever
cd lunchlever
uv sync
uv run lunchlever serve
```

Open <http://localhost:7860>. Six sample enquiries are waiting.

<details>
<summary>⚙️ More commands, n8n and Claude</summary>

```bash
uv run lunchlever report                         # the weekly report as text
uv run lunchlever plan --cost 60 --cheaper 30    # what does it cost to prove a difference?
uv run lunchlever check-ads                      # check the ad drafts
uv run lunchlever eval                           # how well are enquiries read?
uv run pytest                                    # all tests
```

The desk and n8n together, then open <http://localhost:5678> and press **Execute**:

```bash
docker compose up --build --detach
docker compose exec n8n n8n import:workflow --separate --input=/workflows
```

With Claude as the reader. This costs a little money, and it **has not been run against the real service yet**:

```bash
uv sync --extra ai
ant auth login   # or set ANTHROPIC_API_KEY, ant CLI: https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart
uv run lunchlever serve --reader claude
```

</details>

## 🌱 What I learned, and my proof

This part has to come from me. It stays open until I have really done it:

<table>
<tr><th width="280" align="left">My part</th><th width="560" align="left">Status</th></tr>
<tr><td>My own function</td><td><a href="docs/03-my-contribution.md"><code>qualify_lead()</code> and its two tests</a>: open</td></tr>
<tr><td>My three decisions</td><td><a href="docs/02-decisions.md">the questions are ready</a>, my answers are open</td></tr>
<tr><td>My own test enquiries</td><td><a href="evals/README.md">10 to 15 new ones</a>: open</td></tr>
<tr><td>My own screenshot and debug entry</td><td><a href="docs/04-debug-log.md">from my own computer</a>: open</td></tr>
</table>

## 🚧 What is left

- **My parts** in the table above. They come first.
- **Real use:** no ad account, CRM or customer is connected, and no ad has run.
- **Login:** the desk has none, so it belongs on one computer. The messages would contain personal data.
- **Reading:** the rules know 21 city names, and they miss numbers written as words, such as "sixty".
- **Tax:** the calculator is simplified and is no tax advice. Church tax is not included.

<details>
<summary>📖 Sources</summary>

- Tax values: each one with its source in [`facts.json`](src/lunchlever/facts.json), checked on 26 December 2026
- [n8n documentation](https://docs.n8n.io/) and [Claude documentation](https://platform.claude.com/docs/)
- [andrej-karpathy-skills](https://github.com/multica-ai/andrej-karpathy-skills), the coding rules in [CLAUDE.md](CLAUDE.md), MIT licensed
- Fonts: Bricolage Grotesque, Instrument Sans and Spline Sans Mono, with their [licences](docs/assets/fonts)

</details>

## 🙋 Who did what

I am Rubaiya, a Master's graduate in IT, based in Germany, with a passion for machine learning. I own this repository.

<table>
<tr><th width="280" align="left">Who</th><th width="560" align="left">What</th></tr>
<tr><td>Rubaiya</td><td>Chose the job this project is for, the plan and the rules. Writes the open parts above.</td></tr>
<tr><td>Claude, an AI assistant</td><td>Designed and wrote the code, the tests, the ad drafts and the first version of the documents.</td></tr>
<tr><td>ChatGPT</td><td>Helped with the plan for the enquiry path.</td></tr>
</table>

Thank you, Claude. The full list, with what I have reviewed so far: [AI assistance](docs/AI_ASSISTANCE.md)
