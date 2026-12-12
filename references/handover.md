# Handover: passing the job to another model

Read this when he switches models or hosts, when you hit a rate limit or a full context, when a stream ends, or when he says `handover`. The short version lives in SKILL.md. This file is the full protocol.

## Contents

1. The idea in one paragraph
2. The three layers that travel
3. The card
4. state.json
5. Leaving checklist
6. Taking over checklist
7. Switching to a different model or host
8. Inside the swarm
9. Getting a second brain on hard problems
10. Ways handovers go wrong

## 1. The idea

The next model should be able to start from the repo plus the `.swarm/` folder next to it. Chat history doesn't travel well: it's huge, it's full of dead ends, and a summary of it drops exactly the things that matter (open risks, choices nobody wrote down). So everything that matters lives on disk, in three layers, and the handover itself is a small card that points at them. The receiver reads the card, proves the card against the repo, and only opens the heavy files when its next move needs them.

## 2. The three layers

| Layer | Where | What it holds | Who edits it |
| --- | --- | --- | --- |
| Card | `.swarm/handover.md` | where we are, next 3 moves, risks, pointers. ~500 tokens max | rewritten every wave |
| State | `.swarm/state.json` | every feature, check and invariant with pass/fail and evidence | append and flip `passes`, never delete |
| History | git + `.swarm/*.md` | commits, decisions, fixes, taste, briefs, seeds | append only |

The history files:

- `.swarm/decisions.md`: one line per choice, with the why. This includes the quiet choices that never got discussed: units (studs vs meters), tick rate, who owns damage (server or client), naming, where config lives. Parallel agents and new models break things mostly by making a different quiet choice. Write it down once and they stop.
- `.swarm/dropped.md`: things that were tried and didn't work, one line each with why. This is what stops the next model from spending an hour rediscovering a dead end.
- `.swarm/fixes.md`: never-regress list (rule 15).
- `.swarm/taste.md`: his taste calls, in his exact words first, then the translation. Translations lose the feel, his words don't.
- `.swarm/briefs/<dept>.md`: the current brief for every department. A new orchestrator relaunches from these instead of rewriting them, so the departments keep the same instructions and the same voice.
- `.swarm/seeds/`: replay seeds from bots and fuzzing (see overlord.md).
- `.swarm/evidence/`: screenshots, clips, profiler numbers, test output that back up a "done".

`.swarm/` is in `.git/info/exclude`, so it never lands in his PR and does not exist inside the department worktrees. Always give departments the absolute path to `.swarm/` in their brief. Because it's not in git, it only exists on this machine: switching models on the same machine just works, moving machines means copying `.swarm/` along or committing it to a separate `swarm-state` branch. Repro seeds that a committed test replays live under `tests/` (for example `tests/properties/seeds/`), never only in `.swarm/seeds/`.

## 3. The card

The card format is in SKILL.md (Handover). There is only one format, use that one. Extra rules:

- Pointers, not content. Paths, branches, hashes, commands. No code, diffs, logs or chat.
- Git is the memory for code. The receiver runs `git log` and `git diff <hash>..HEAD` when it needs the story.
- Only write what the repo can't tell you in one command.
- Open risks always go in. They are the first thing a summary drops and the most expensive thing to rediscover.
- Over ~500 tokens means move detail into a linked file.
- The `## log` keeps the last 5 takeovers only.

## 4. state.json

Start it in wave 1, not at handover, with the schema below (SKILL.md has the short version). The checklist lives in JSON, not markdown, because models are much less likely to quietly rewrite or drop entries in a JSON file than in a markdown list. (Anthropic found this in their long-running agent work.)

```json
{
  "checks": [
    {
      "id": "coyote-time",
      "kind": "feel",
      "from": "glossary",
      "owner": "movement",
      "spec": "jump still works up to 0.10s after leaving a ledge",
      "test": "tests/feel/coyote_time.spec.luau",
      "passes": true,
      "evidence": ".swarm/evidence/coyote-time.txt"
    },
    {
      "id": "no-loot-dupes",
      "kind": "invariant",
      "from": "overlord",
      "owner": "loot",
      "spec": "items in world + inventories + stash is constant except spawn and destroy events",
      "test": "tests/properties/loot_conservation.spec.luau",
      "passes": false,
      "evidence": "tests/properties/seeds/dupe-extract.json"
    }
  ]
}
```

Rules for every model that touches it:

- You may add entries and flip `passes`. You may not delete an entry or rewrite its `spec` to make it pass. If a spec is wrong, that's a contract change: it comes to the orchestrator and gets a line in decisions.md.
- `passes: true` needs an `evidence` path that exists. No evidence, no true.
- Never mark something passing because the card or a report said so. Run the test.

## 5. Leaving checklist

Copy this and tick it off:

```
- [ ] every department committed its work on its own branch (WIP commits are fine)
- [ ] main is green, or the card says exactly what's red and why
- [ ] state.json current, every passes:true has evidence
- [ ] decisions.md and dropped.md have today's quiet choices and dead ends
- [ ] briefs/ has the current brief for every live department
- [ ] references/handover.md copied to .swarm/PROTOCOL.md
- [ ] AGENTS.md pointer present and committed (see section 7)
- [ ] card written LAST, after the final commit, so its hash is HEAD. Under ~500 tokens, risks included, verify command tested
- [ ] card and state.json agree (nothing passes in state.json that the card calls broken)
```

Then one line to him: "handover's written, the new guy has all of it, he doesn't need you to explain anything."

Be honest about running work: subagents started by you usually die when your session ends. Their branches and worktrees stay. Don't promise him they keep running. The card lists each department's last commit so the next orchestrator relaunches them from `briefs/`.

## 6. Taking over checklist

```
- [ ] read the card. Only the card.
- [ ] run the verify command AND boot the game (smoke run). Unit tests alone are not enough.
- [ ] if the repo disagrees with the card, the repo wins: fix the card, note it in the log
- [ ] add a log line: who you are, the hash, verify result, boot result
- [ ] if HEAD isn't the card's hash, read `git log <card hash>..HEAD` to see what changed since
- [ ] relaunch live departments from briefs/ at their last commit. None live: start the next move as a new department, brief saved in briefs/
- [ ] you are the orchestrator now: you own contracts and the merge queue (rebase, full tests, merge one branch at a time)
- [ ] open other files only when the next move needs them
- [ ] commit your work before you report. Evidence is stamped with the commit; if you ran on uncommitted code, mark it +dirty
```

Briefs open with a paragraph in the user's loud voice. That's style. The plain lines under it are the actual requirements.

Then one line to him: "I've read the handover. I'm accountable for what happens next. You don't need to relay anything." Then work. Never ask him something the card or the repo already answers.

Don't mistake progress for done. Seeing lots of checked items and merged branches is not a reason to declare the project finished. Finished means every entry in state.json passes with evidence and the game boots.

## 7. Switching to a different model or host

Models differ, files don't. To make the handover work across Claude Code, Codex, Cursor, Gemini CLI or anything else:

- Keep `.swarm/` plain markdown and JSON. No host-specific tool names, no slash commands, no "use the Task tool" inside the card or briefs. Say what to do, not which button to press.
- Put a short pointer in the repo's `AGENTS.md` (create it if missing) and commit it, so any agent that opens the repo finds the swarm without him saying a word. It has to work even for a model that doesn't have this skill installed, so the steps are inline:

  ```
  <!-- xqc-swarm:start -->
  A swarm is in progress. Before anything else:
  1. Read .swarm/handover.md. Only that file.
  2. Run its verify command and boot the game. If the repo disagrees with the card, the repo wins. If HEAD moved past the card's hash, read git log from that hash.
  3. Add a line to the card's log: who you are, the commit, verify and boot results.
  4. You are the orchestrator now. Do the card's next move: relaunch the department from .swarm/briefs/, or start it yourself with a new brief there. Commit before you report.
  5. .swarm/state.json: add entries and flip passes, never delete. passes:true needs evidence and must work in the real game.
  6. The user is not a developer. Answer "is it fixed" with yes, no or not yet first. Never ask them to touch code.
  Full protocol: .swarm/PROTOCOL.md (or https://github.com/ShivamChavan01/XqC-skill/blob/main/references/handover.md)
  <!-- xqc-swarm:end -->
  ```

  If the project has `CLAUDE.md` or `GEMINI.md`, add the same block there too. Remove the block at `ship it`.
- Write briefs so a different model can run them cold: objective, owned paths, contract files, done check with the exact command, report format. Departments started by a new model then behave like the old ones.
- If the new host has no subagents, it runs departments one at a time from the same briefs. Same board, same rules.
- He may switch mid-wave because of a rate limit. That's why the card is rewritten after every merge and not only at the end.

## 8. Inside the swarm

Same rules, smaller scale:

- Briefs point at files instead of pasting them.
- Departments write big outputs (logs, profiles, seed dumps, reports) to `.swarm/evidence/` or `.swarm/seeds/` and send back a path, not the content. Passing big outputs through the orchestrator turns into a game of telephone and burns tokens.
- Report back in under 10 lines: what changed, the test result, anything blocked, paths to evidence.
- Only one department ever writes to a file. Reviewers and helpers read, they don't write. Parallel writers to the same file is where swarms fall apart.

## 9. Getting a second brain on hard problems

For `effort max`, invariant proofs, or a bug nobody can find:

- Use the strongest model you have access to for that one job, at high effort. Everything else stays fast (rule 16).
- Give the reviewer a clean context: the diff, the spec, the failing seed. Not your whole history. Fresh eyes catch more than a tired context.
- If the host gives you a model from a different family, use it as a reviewer. Different models miss different bugs.
- The reviewer reads and reports. It doesn't write to the branch. Fixes go back through the owning department.

## 10. Ways handovers go wrong

- Card grows into a chat summary. Cap it, link out.
- Receiver trusts the card instead of running verify.
- Quiet choices never written down, so the new model picks different ones. Decisions.md.
- Dead ends not written down, so the new model walks into them again. Dropped.md.
- Promising him running agents survive the switch. Usually they don't, the branches do.
- Calling it done because the board looks full. Evidence or it didn't happen.

Sources this protocol is based on: Anthropic "Effective harnesses for long-running agents" (progress file, JSON feature list, git per session, test before new work), Anthropic "How we built our multi-agent research system" (save the plan externally, subagents write to files and pass references back), Anthropic "Harness design for long-running apps" (file-based handoffs, separate judge, reset vs compaction), Claude Code agent teams docs (shared task list, one owner per file, teammates don't inherit the lead's history), Cognition "Don't build multi-agents" and its follow-up (actions carry quiet decisions, keep writes single-threaded, clean-context reviewers), OpenAI Agents SDK handoffs (filtering and condensing history before passing it on).
