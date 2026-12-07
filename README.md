# AI Board

> **TL;DR** AI Board is a five-agent boardroom (CEO, CTO, CMO, CFO, CLO) that calls the xAI API (model `grok-3`) from `app.py`; Sean built it in Feb 2026 with Replit's AI agent, about six months before Grok Bot's beta (we do not claim it predates Grok Heavy). Its code is sequential: four specialists each write a report, then the CEO agent synthesizes them; it has no debate, voting or consensus loop and no tools. It is the origin of ShovelAI LLC, a one-person company now run by 9 bots (a CEO plus 8 specialists) on Grok Bot, with Grok Build cloud agents writing the product code since Dec 6, 2026. Sean approves every post, spend and send. Everything Sean builds, he builds out of necessity: here, an LLC with no staff and nothing to sell yet.

**A five-agent AI "boardroom" (CEO, CTO, CMO, CFO, CLO), built on the xAI API in February 2026, about six months before Grok Bot's beta.**

This is the origin story of [ShovelAI](https://shovelaicompany-eng.github.io/agent-native/). Sean ODell had an LLC with nothing to sell yet and wanted AI to help run it. So, out of necessity, he built a board of AI executives that each keep their own identity, work a task from their own specialty, and report to an AI CEO. Ten months later, ShovelAI runs on Grok Bot with 9 bots (a CEO plus 8 specialists), and real code is built by Grok Build cloud agents.

> **Everything Sean builds, he builds out of necessity.** Here the need was simple: run a company with no staff, no product yet and a small monthly budget, using the tools he had (Replit and Grok). Nothing here is a demo built to be a demo.

## Dates (what is verifiable, and what is not)
All dates below come from files inside the original Replit project, not from memory.

| Evidence in the Replit project | Date |
|---|---|
| First design prompt pasted into the project (`attached_assets/Pasted-Build-a-deployable-web-application-in-Replit-using-Pyth_1770681172021.txt`; the number in the file name is a Unix time in milliseconds) | **Feb 9, 2026, 23:52 UTC** (3:52 PM PST) |
| First recorded board session (`timestamp` field in `session_history.json` and `boardroom_memory.json`, written by the app; time zone not recorded) | **2026-02-10 00:45:52** |
| Second prompt, adding persistent memory (`..._1770775709808.txt`) | **Feb 11, 2026, 02:08 UTC** |

Not verifiable from the Replit tools: the project's creation date (Replit's "last updated" for this project reads Oct 30, 2026, a date shared with six other imported projects). Sean can confirm the creation date in the Replit dashboard.

**Compared with xAI's own launches**
- **Grok Bot** went into early beta on **Aug 11, 2026** ([@bot announcement, reported by The Verge](https://www.theverge.com/ai-artificial-intelligence/978666/spacexai-grok-bot-ai-agent-beta-launch)). The board's earliest dated files are **about six months earlier**. This is a "built before" claim that the dates support.
- **Grok 4 Heavy** was announced on **Jul 9, 2025** ([xAI's Grok 4 post, archived](https://web.archive.org/web/20260509094258/https:/x.ai/news/grok-4); [TechCrunch](https://techcrunch.com/2025/07/09/elon-musks-xai-launches-grok-4-alongside-a-300-monthly-subscription/)). The board came **seven months after** it, so we do **not** claim it was built before Heavy. xAI describes Heavy as "parallel test-time compute, which allows Grok to consider multiple hypotheses at once." The board is a different, much simpler arrangement (distinct role personas, one task each, then a CEO synthesis). We independently arrived at a similar shape: specialists work the same problem and a lead reconciles them. We make no claim about how Heavy works inside.

## What the code does (and does not do)
Everything below is read from `app.py` and `prompts.py` in this repo.

- **Roles and personas.** Five agents with named identities, each with a long persona prompt (`prompts.py`): **Apex** (CEO), **Vanguard** (CTO), **Zenith** (CMO), **Quantum** (CFO), **Sentinel** (CLO). Each has its own goal, backstory and limits (`max_iter`, `max_retry_limit`).
- **Models.** One model for every agent: `grok-3` through the xAI API (`https://api.x.ai/v1`), temperature 0.7, via CrewAI's LLM wrapper. Memory summaries also use `grok-3`. The key comes from the `GROK_API_KEY` environment variable.
- **Per-agent assignments.** On "Convene Board" the app creates one task for each of the four specialists, written in that agent's voice and specialty (technical feasibility, marketing and psychology, finance and tax, legal and compliance), each with its own required output format. Each specialist works its own task independently. The specialists do not see each other's output.
- **Message passing and synthesis.** The CEO's task receives the four specialist reports as context (`context=[cto_task, cmo_task, cfo_task, clo_task]`) and is told to "identify synergies and conflicts" and produce one integrated report (executive summary, strategies, action plan, risks, final recommendation).
- **Process.** CrewAI `Process.sequential`: specialists first, CEO last. The CEO agent has `allow_delegation=True`, the others do not.
- **Shared memory.** A JSON memory bank keeps the last five full exchanges and has Grok summarize older ones; that context is injected into every agent's task on the next session, so the board remembers earlier decisions. A reset button clears it. Full reports are saved to a session history that can be downloaded.
- **Rate and logging.** `max_rpm=10`; a discussion log is written and shown in the UI.
- **What the code does not have.** No multi-round debate loop, no voting, no tools or web access for the agents, no task queue, no background or scheduled runs. Each board session is started by a person clicking a button, and agents act only inside that run.

**Design intent vs shipped code.** The original design prompt (Feb 9) asked for a hierarchical CrewAI process in which the CEO delegates and "facilitates back-and-forth discussions", with agents "talking" through delegations and iterating. The shipped `app.py` uses the simpler sequential version above. We describe the shipped code, not the intent.

**A note on tone.** The persona prompts are deliberately aggressive ("pursue victory ruthlessly", "success is not optional") and give the agents imaginary powers ("access to real-time data"). They are an early experiment in giving agents distinct identities. ShovelAI's current bots run under a different rule set: anything that posts, sends, spends or deletes waits for the owner's approval.

## Why it led to ShovelAI
The first recorded session asked the CEO agent to run ShovelAI LLC with four AI advisors (tech, marketing, investing, legal) reporting to it, with Sean in the loop. That structure, a lead agent coordinating specialists with persistent memory and a human at the top, is what ShovelAI runs today on Grok Bot (CEO, CFO, CIO, Editing, Product, Marketing, Content Chief, Research and Executive Assistant bots), with Grok Build cloud agents writing the real code. The lessons carried forward: agents need real tools and their own computer (the board had neither), outputs need machine-checkable scores (the board's reports could only be judged by reading them), and a human approval step for money and public actions. See the [thesis and design rules](https://github.com/shovelaicompany-eng/agent-native-software).

## What Sean built, honestly
Sean designed the board (roles, hierarchy, memory idea, and the task he gave it) in prompts and directed the build inside Replit. The app was generated with Replit's AI agent (the project's run configuration marks its workflow as authored by `agent`), so the code is not hand-written by Sean. This is the pre-Grok-Build way of working; today the code is written by Grok Build cloud agents under frozen specs.

## Run it
```
pip install -r requirements.txt
export GROK_API_KEY=your-xai-api-key        # never commit this
streamlit run app.py --server.port 5000
```
Python 3.11+. A run makes several `grok-3` calls and takes minutes. No hosted demo exists (the Replit project was never published) and there are no screenshots yet.

## What we changed from the Replit original
Only: file wrapper removed, no code edits. We replaced the Replit-generated `pyproject.toml` (about 1,100 lines of unrelated platform pins) with a five-line `requirements.txt` taken from its `dependencies`. We did not publish the runtime state (`boardroom_memory.json`, `session_history.json`, `boardroom_log.txt`), the Replit config, or the pasted prompt files. No hardcoded keys were present; the key is read from the environment.

## License
No license yet.
