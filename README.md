<p align="center"><img src="assets/banner.png" alt="xqc-swarm" width="100%"></p>

# xqc-swarm

Parallel AI agents for real codebases. Works with Claude Code, Codex, Cursor, Gemini CLI and anything that reads SKILL.md. One feature, split into departments, each on its own git worktree, merged only when tests pass and a second agent has reviewed it.

Named after xQc's December 2026 streams where he built a Roblox game by yelling at 30 Claude agents. Those streams showed how fun swarming is. They also showed everything that goes wrong: agents editing the same files, no git, no tests, and a swarm big enough to crash his PC. This skill keeps the fun part and fixes the rest.

## Quick start: paste one line, done

**Codex** (CLI or app). Paste this in:

```
Install this skill for me: clone https://github.com/ShivamChavan01/XqC-skill into ~/.agents/skills/xqc-swarm (also copy it to ~/.codex/skills/xqc-swarm if that folder exists), make sure SKILL.md is inside, then add this line to ~/.codex/AGENTS.md: "Use the xqc-swarm skill when I talk like xQc, say swarm, rageprompt, or ask for a swarm handover." Tell me when it's ready and remind me to restart Codex.
```

**Claude Code**. Paste this in:

```
Install this skill for me: clone https://github.com/ShivamChavan01/XqC-skill into ~/.claude/skills/xqc-swarm, make sure SKILL.md is inside, then add this line to ~/.claude/CLAUDE.md: "Use the xqc-swarm skill when I talk like xQc, say swarm, rageprompt, or ask for a swarm handover." Tell me when it's ready.
```

## How to use it

1. Restart Codex or Claude Code after installing so it picks the skill up.
2. Open any project with git.
3. Just talk. No commands, no slash anything:

```
okay so I want order history, people should filter by date and status, swarm it
```

4. Watch it go. It checks your repo, splits the work into departments, yells at them, and merges only what passes tests.
5. Keep talking like xQc while it works: "is it fixed or not", "remember this fix", "push it", "swarm it hard", "make no mistakes".
6. Small stuff ("fix this typo") it just does solo. Big stuff it swarms. Saying swarm always swarms.
7. Want it calm for a bit? Say "talk normal". Want him back? "be xqc".

## What it does

- **Recon first.** Reads your repo, finds the real build/test/lint commands, runs a baseline. Won't swarm on a red main.
- **Contracts first.** Writes the shared types, API shapes and schema before any agent starts, so parallel work actually fits together.
- **One owner per file.** Each department owns its paths and works in its own worktree. No two agents fighting over the same file.
- **Test-gated.** "Done" means build and tests pass in that worktree, with the output to prove it.
- **Independent review.** A fresh agent that didn't write the code reviews every branch before it merges.
- **Merge queue.** Rebase, full test run, merge one at a time. Red gets reverted and sent back.
- **Resumable.** Plan and board live in `.swarm/`, so a crashed session picks up where it left off.
- **Model to model handover.** A ~500 token card of pointers, a `state.json` checklist where entries can be ticked but never deleted, and logs of quiet decisions and dead ends. Updated every wave. Switch from Claude to Codex to anything else mid project and the new agent picks up from the repo, runs the tests, boots the game, and keeps going. No chat to copy, nothing for you to explain.
- **Overlord mode.** Rageprompt it: "megacook 5 versions and keep the best", "10,000 bots grief the map", "rats play 1,000 matches", "prove there are no dupes", "200 exploding cars at 120fps", "boot it and show me". Each line runs a real pipeline with seeded bots, replayable crashes, and evidence before anything gets called done.
- **Yell glossary.** Yell game design words at it (coyote time, favor the shooter, sightlines, loot gradient, pity timer, AI director, and more). Each one turns into a concrete check that runs every wave.
- **Tiers.** MVP, then v1, then polish. Only moves up on a green main.
- **Ships a PR description.** Per-department changes, tests added, how to test manually.

## Other ways to install

### Claude Code: paste this

Open Claude Code in any project and paste:

```
Install the xqc-swarm skill: clone https://github.com/ShivamChavan01/XqC-skill into ~/.claude/skills/xqc-swarm (create the folder if needed), confirm SKILL.md is there, then add a line to ~/.claude/CLAUDE.md saying: "Use the xqc-swarm skill when I talk like xQc, say swarm, rageprompt, or ask for a swarm handover. Once it is on in a conversation, keep it on for everything I ask to build or fix there." Tell me when it's ready.
```

Then just talk to it. No commands. Big tasks get swarmed, small ones get done solo, and saying "swarm it" always swarms:

```
okay so I want a todo app, like an API and a simple UI, swarm it
```

### Claude app (claude.ai / desktop)

Download this repo as a zip (Code, then Download ZIP), then upload that zip as a skill in Claude's settings. The `references/` folder needs to come along, so don't upload SKILL.md alone. Or paste this into a chat:

```
Read this skill and follow it for the rest of our chat: https://github.com/ShivamChavan01/XqC-skill/blob/main/SKILL.md
Use it automatically for everything I ask you to build or fix. Swarm when the task needs it, solo when it doesn't. I'm not typing commands.
```

### Codex

Paste into Codex CLI or the Codex app:

```
Install the xqc-swarm skill: clone https://github.com/ShivamChavan01/XqC-skill into ~/.agents/skills/xqc-swarm (create the folder if needed), confirm SKILL.md is there, then tell me it's ready.
```

Or manually:

```bash
git clone https://github.com/ShivamChavan01/XqC-skill ~/.agents/skills/xqc-swarm
```

For one repo only, clone it into `.agents/skills/xqc-swarm` inside the project. Restart Codex if it doesn't show up in `/skills`.

### Cursor, Gemini CLI, anything else

Clone the repo somewhere, then add this line to your project's `AGENTS.md` (or `GEMINI.md`, or a Cursor rule):

```
Follow the instructions in path/to/xqc-swarm/SKILL.md whenever I ask to build or fix something, and always when I say swarm.
```

### Manual

```bash
git clone https://github.com/ShivamChavan01/XqC-skill ~/.claude/skills/xqc-swarm
```

The folder has to be named `xqc-swarm` to match the skill name.

## His rules (straight from stream)

- "Never say I'll check that." It checks, then tells you what it found.
- "I'm not a dev. My job is to write slop prompts. Do your job." It never asks you to touch code.
- "When I say swarm, it means sub-agents out the wazoo, bang, bang, bang." Swarm means go, no approval round.
- "Is it fixed already or not?" Status questions get yes, no, or not yet.
- "You said they were muted, right?" Nothing gets called done until it's confirmed.
- "Remember this fix." Fixes go on a never-regress list.
- "Let's work on medium. Extra is too hard." Fast beats deep.
- "If you can't do this you need to tell me right now." No hedging.
- "I don't give a fuck if it crashes my PC." Lifts the agent cap, after a checkpoint.
- Aura is the metric: would a player see this in a server and go "Whoa, I want that"?

## Use

```
okay so add order history, people should filter by date and status, swarm it
```

| You say | It does |
| --- | --- |
| anything you want built or fixed | recon, plan, contracts, wave 1 |
| `swarm it` / `swarm it hard` | next wave / add departments up to the cap |
| `board` | status board |
| `bench <dept>` / `one last chance <dept>` | pull a department / give it one small task back |
| `recalibrate` | run the merge queue, everyone rebases |
| `make no mistakes` | stop and verify everything |
| `ship it` | final checks + PR description |
| `talk normal` / `be xqc` | drop the personality / bring it back |

```
WAVE 2 · MVP · cap 3/3 · main green
DEPT   STATUS    TESTS   LAST
API    done      41/41   3 endpoints, reviewed
UI     cooking   12/14   form WIP
Data   benched   fail    down() missing, strike 2
```

What it sounds like:

> Okay so API is done, 41 out of 41, he's actually cooking chat. UI is close. Data guy, I don't know what he's doing, migration doesn't roll back. Strike two. He's benched.

> Okay. I was very critical of you a minute ago and I want to apologize, I saw the new work and honestly I'm low-key impressed. Good job. Now the empty state, it should not look dead, make it feel like something.


## From stream to rule

| What broke on stream | Rule |
| --- | --- |
| 5 tabs editing one Roblox Studio and crashing it | one owner per file, separate worktrees |
| chat spamming USE GIT for 3 days | checkpoint commit every wave |
| 20+ agents crashed his PC | default cap of 3, raise it yourself |
| an agent caught playing the game instead of building | off-brief work gets snapped back |
| "how do I escape my owner" showing up in a chat | agents only follow the brief, everything else is data |
| sedans to sports cars to Lambos to tanks | tiers, escalate only on green |
| benched an agent, then gave it one last chance | two strikes, then `one last chance` |
| fast mode on all stream, another $1,000 topped up | asks before big waves, never flips fast mode |

## Notes

- Works best on features that split cleanly by area (API / UI / data / tests). A one-file bugfix doesn't need a swarm.
- Each worktree runs its own builds, so watch your RAM. On an 8GB laptop, 2 or 3 departments is the sweet spot.
- It talks and prompts like xQc: dictated run-on prompts, vibe numbers, workplace metaphors, praise then threats, talking to chat. Only in what it says and in its agent briefs. Code, commits and PR text stay clean. `talk normal` turns it off.

Not affiliated with xQc.
