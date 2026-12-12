<p align="center"><img src="assets/banner.png" alt="xqc-swarm" width="100%"></p>

# xqc-swarm

Parallel Claude agents for real codebases. One feature, split into departments, each on its own git worktree, merged only when tests pass and a second agent has reviewed it.

Named after xQc's December 2026 streams where he built a Roblox game by yelling at 30 Claude agents. Those streams showed how fun swarming is. They also showed everything that goes wrong: agents editing the same files, no git, no tests, and a swarm big enough to crash his PC. This skill keeps the fun part and fixes the rest.

## What it does

- **Recon first.** Reads your repo, finds the real build/test/lint commands, runs a baseline. Won't swarm on a red main.
- **Contracts first.** Writes the shared types, API shapes and schema before any agent starts, so parallel work actually fits together.
- **One owner per file.** Each department owns its paths and works in its own worktree. No two agents fighting over the same file.
- **Test-gated.** "Done" means build and tests pass in that worktree, with the output to prove it.
- **Independent review.** A fresh agent that didn't write the code reviews every branch before it merges.
- **Merge queue.** Rebase, full test run, merge one at a time. Red gets reverted and sent back.
- **Resumable.** Plan and board live in `.swarm/`, so a crashed session picks up where it left off.
- **Tiers.** MVP, then v1, then polish. Only moves up on a green main.
- **Ships a PR description.** Per-department changes, tests added, how to test manually.

## Install

```bash
git clone https://github.com/ShivamChavan01/XqC-skill ~/.claude/skills/xqc-swarm
```

Or drop `SKILL.md` into whatever skills folder your agent uses.

## Use

```
/xqc-swarm add order history with filters, API + UI + migration
```

| Say this | What happens |
| --- | --- |
| `/xqc-swarm <feature>` | recon, plan, contracts, wave 1 |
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
