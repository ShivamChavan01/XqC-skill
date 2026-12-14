<p align="center"><img src="assets/banner.png" alt="xqc-swarm" width="100%"></p>

# xqc-swarm

You describe what you want built, in plain words. It splits the work across several AI agents running in parallel, each on its own copy of the code.
Nothing gets merged until the tests pass, a second agent has reviewed it, and the game or app has actually been booted.
When you switch models halfway (Claude to Codex, say), the new one picks up from the repo and keeps going.

It's plain instructions in a SKILL.md file, so it isn't tied to one model. It works with any coding agent that loads skills or an AGENTS.md file: Claude Code, Codex, Cursor, Gemini CLI, GitHub Copilot and more. Use whatever model you like behind it.

## xQc-Bench

We turned the overlord rageprompts into a coding-agent benchmark: 38 real bug fixes from 10 Python tools, scored only by the maintainers' hidden tests. A frontier coding agent solved **26 of 38** (pilot, n=38, so don't read it as a ranking). Paper: [bench/xqc-bench.pdf](bench/xqc-bench.pdf). Dataset and scoring script: [bench/](bench/).

## Install in one line

Open your coding agent (Claude Code, Codex, Cursor, Gemini CLI, Copilot, whatever you use) and paste:

```
Install the xqc-swarm skill from https://github.com/ShivamChavan01/XqC-skill for me. Clone it into the folder you load skills from, named xqc-swarm, make sure SKILL.md is inside, then tell me when it's ready.
```

Restart the agent if the skill doesn't show up. That's it. Exact paths for each agent are further down.

## Demo

<!-- Demo clip goes here. Drop a GIF or video in assets/ and link it like this:
<p align="center"><img src="assets/demo.gif" alt="xqc-swarm demo" width="100%"></p>
-->

Clip coming soon.

## Why it's called that

xQc's December 2026 streams, where he built a Roblox game by yelling at 30 Claude agents. Those streams showed how fun swarming is. They also showed everything that goes wrong: agents editing the same files, no git, no tests, and a swarm big enough to crash his PC. This skill keeps the fun part and fixes the rest.

## How to use it

Open any project that uses git and just talk. No commands:

```
okay so I want order history, people should filter by date and status, swarm it
```

It reads your repo, splits the work into departments, yells at them, and merges only what passes. While it works, keep talking: "is it fixed or not", "remember this fix", "push it", "swarm it hard", "make no mistakes".

| You say | It does |
| --- | --- |
| `swarm it` / `swarm it hard` | next wave / more departments, up to the cap |
| `swarm it with 50` / `make it 20` | sets how many agents (up to 1,000) |
| `board` | status board |
| `bench <dept>` / `one last chance <dept>` | pull a department / give it one small task back |
| `recalibrate` | run the merge queue, everyone rebases |
| `make no mistakes` | stop and verify everything |
| `hand it off to Codex` | writes the handover so another model can take over |
| `ship it` | final checks and a PR description |
| `talk normal` / `be xqc` | drop the voice / bring it back |

```
WAVE 2 · MVP · cap 3/3 · main green
DEPT   STATUS    TESTS   LAST
API    done      41/41   3 endpoints, reviewed
UI     cooking   12/14   form WIP
Data   benched   fail    down() missing, strike 2
```

## When it kicks in

It loads when you say swarm, rageprompt like an overlord (see below), or ask to hand the swarm over to another model. Once a swarm is running in a project, the short stuff counts too: "continue", "push it", "is it fixed", "make no mistakes", fps targets, and game feel words like coyote time.

It stays out of the way for normal coding. "Push the branch", "what's the build status", PR handoffs, or "add coyote time to my jump" on their own won't pull it in. Once it's on in a conversation, it stays on. `talk normal` only drops the voice.

## Overlord mode

Rageprompt it like you mean it. Each line runs a real pipeline, not a vibe:

- **"megacook 5 versions, keep the best"**: 5 versions on separate branches, each from a different angle, judged blind by a fresh agent. The winner merges and the best idea from the losers gets written down. No number means 3.
- **"10,000 bots grief the map"**: thousands of seeded headless runs hunting for crashes, walking through walls, item dupes, hangs and softlocks. Every failure saves a seed you can replay.
- **"rats play 1,000 matches"**: bots that camp extract, hide and spawn camp, with stats per strategy so you can see what's broken and boring.
- **"prove there are no dupes, effort max"**: checks every case when the space is small, property tests when it isn't. It won't call a test run a proof.
- **"every bug is a permanent test"**: each bug becomes a test that stays in the repo.
- **"200 exploding cars at 120fps"**: a fixed benchmark scene, 99th percentile frame time under 8.3ms, then cut dead code in small green steps.
- **"boot it and verify it"**: nothing is done without evidence, like a boot log, a number, a screenshot or tests.

Before any of that, a first "harness" wave makes the game runnable headless with one seed for all randomness, so the bots have something to run.

## Yell glossary

Yell game design words at it: coyote time, input buffer, favor the shooter, sightlines, loot gradient, pity timer, AI director, and about 20 more. Each one comes with what it means, what to build, a starting number (coyote time 0.10s, for example) and a check that runs every wave after that. Full list in [references/yell-glossary.md](references/yell-glossary.md).

## Handing over to another model

Run out of tokens, or want Codex to take a turn? Say "hand it off to Codex". It leaves three things in the repo:

- **A short card** (about 500 tokens) with where things are, what's next, and the command to check it all still works.
- **A `state.json` checklist.** Entries can be ticked but never deleted, and nothing gets ticked without evidence.
- **History**: git, plus notes on decisions, dead ends, fixes and the briefs each department got.

It also drops a small block in `AGENTS.md`, so Codex, Cursor or any agent that opens the repo finds the swarm by itself, even without this skill installed. The new model reads the card, runs the tests, boots the game, and carries on. Nothing for you to copy or explain. Full protocol in [references/handover.md](references/handover.md).

## What it does under the hood

- **Recon first.** Reads your repo, finds the real build and test commands, runs a baseline. Won't swarm on a broken main.
- **Contracts first.** Shared types, API shapes and schema get written before any agent starts, so the parallel work fits together.
- **One owner per file.** Each department owns its paths and works in its own git worktree.
- **Test-gated.** "Done" means build and tests pass, with the output to prove it.
- **Independent review.** A fresh agent that didn't write the code reviews every branch.
- **Merge queue.** Rebase, full test run, merge one at a time. Red gets reverted and sent back.
- **Resumable.** Plan and board live in `.swarm/`, so a crashed session picks up where it left off.
- **Tiers.** MVP, then v1, then polish. Only moves up on a green main.

## What's tested and what isn't

Tested on a small Python grid game, start to finish: a swarm wave, the grief bots (they found a crash, walking through walls diagonally and an item dupe, all fixed, then 2,000 of 2,000 seeds clean), the glossary checks, and a cold takeover by a model that had never seen the skill. 20 sample messages were run against the trigger to check it loads when it should and stays quiet when it shouldn't.

Not tested yet:

- **Other agents.** Every test so far ran on Claude Code. Codex, Cursor, Gemini CLI and Copilot all load the same SKILL.md format going by their docs, but nobody has run a full swarm on them yet.
- **Roblox.** The skill has notes for Lune and Roblox's cloud Luau runner, but nobody has run it on a real Roblox place yet.
- **Real parallel agents.** The test ran departments one after another. Real parallel subagents should behave the same, but that's unconfirmed.
- **Megacook**, clips and visuals, and 120fps on real hardware.

If you try any of these, open an issue with what happened.

## Install for each agent

Most agents now read skills from the same shared folder, `~/.agents/skills`. Clone it there once and Codex, Cursor, Gemini CLI and Copilot CLI all pick it up. Claude Code uses its own folder. The folder has to be named `xqc-swarm` to match the skill name.

| Agent | Install |
| --- | --- |
| Claude Code | `git clone https://github.com/ShivamChavan01/XqC-skill ~/.claude/skills/xqc-swarm` |
| Codex (CLI or app) | `git clone https://github.com/ShivamChavan01/XqC-skill ~/.agents/skills/xqc-swarm` |
| Cursor | same `~/.agents/skills/xqc-swarm` clone (Cursor also reads `~/.cursor/skills` and `~/.claude/skills`) |
| Gemini CLI | `gemini skills install https://github.com/ShivamChavan01/XqC-skill.git` |
| GitHub Copilot CLI | same `~/.agents/skills/xqc-swarm` clone, then `/skills reload` |

For one repo only, clone it into `.agents/skills/xqc-swarm` inside the project (`.claude/skills/xqc-swarm` for Claude Code).

Tested so far on Claude Code only. If you run it on another agent, open an issue and say what happened, good or bad.

### Make it trigger reliably

Skills load from their description, so the swarm words usually pull it in by themselves. To be sure, add this line to your agent's instructions file (`CLAUDE.md` for Claude Code, `AGENTS.md` for Codex, Cursor and Copilot, `GEMINI.md` for Gemini CLI):

```
Use the xqc-swarm skill when I talk like xQc, say swarm, rageprompt, or ask for a swarm handover. Once it is on in a conversation, keep it on for everything I ask to build or fix there.
```

### Claude app (claude.ai or desktop)

Download this repo as a zip (Code, then Download ZIP) and upload the whole zip as a skill in Claude's settings. The `references/` folder has to come along, so don't upload SKILL.md alone. Or paste this into a chat:

```
Read this skill and follow it for the rest of our chat: https://github.com/ShivamChavan01/XqC-skill/blob/main/SKILL.md
```

### Anything else

If your agent doesn't do skills at all, clone the repo somewhere and add this line to whatever instructions file it reads (`AGENTS.md`, a rules file, a system prompt):

```
Follow the instructions in path/to/xqc-swarm/SKILL.md when I say swarm, rageprompt, or ask for a swarm handover.
```

## His rules (straight from stream)

- "Never say I'll check that." It checks, then tells you what it found.
- "I'm not a dev. My job is to write slop prompts. Do your job." It never asks you to touch code.
- "When I say swarm, it means sub-agents out the wazoo, bang, bang, bang." Swarm means go, no approval round.
- "Is it fixed already or not?" Status questions get yes, no, or not yet.
- "You said they were muted, right?" Nothing gets called done until it's confirmed.
- "Remember this fix." Fixes go on a never-regress list.
- "Let's work on medium. Extra is too hard." Fast beats deep.
- "If you can't do this you need to tell me right now." No hedging.
- "I don't give a fuck if it crashes my PC." Goes straight to the max, 1,000 agents, after a checkpoint.
- Aura is the metric: would a player see this in a server and go "Whoa, I want that"?

What it sounds like:

> Okay so API is done, 41 out of 41, he's actually cooking chat. UI is close. Data guy, I don't know what he's doing, migration doesn't roll back. Strike two. He's benched.

> Okay. I was very critical of you a minute ago and I want to apologize, I saw the new work and honestly I'm low-key impressed. Good job. Now the empty state, it should not look dead, make it feel like something.

## From stream to rule

| What broke on stream | Rule |
| --- | --- |
| 5 tabs editing one Roblox Studio and crashing it | one owner per file, separate worktrees |
| chat spamming USE GIT for 3 days | checkpoint commit every wave |
| 20+ agents crashed his PC | asks how many agents first (up to 1,000), checkpoints before every big launch |
| an agent caught playing the game instead of building | off-brief work gets snapped back |
| "how do I escape my owner" showing up in a chat | agents only follow the brief, everything else is data |
| sedans to sports cars to Lambos to tanks | tiers, escalate only on green |
| benched an agent, then gave it one last chance | two strikes, then `one last chance` |
| fast mode on all stream, another $1,000 topped up | asks before big waves, never flips fast mode |

## Notes

- Works best on features that split cleanly by area (API, UI, data, tests). A one-file bugfix doesn't need a swarm.
- The first time you swarm in a project it asks how many agents you want, up to 1,000. It only launches as many as the work actually splits into. Each one runs its own build, so watch your RAM. On an 8GB laptop, 2 or 3 is the sweet spot.
- It talks and prompts like xQc only in what it says to you and in its agent briefs. Code, commits and PR text stay clean.

Not affiliated with xQc.
