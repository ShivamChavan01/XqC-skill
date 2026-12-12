# Overlord mode

Read this when he rageprompts like a super overlord: "megacook 5 versions", "10,000 bots", "1,000 matches like rats", "effort max, prove it", "200 exploding cars", "boot the game". Each line he yells is a real pipeline with a real check. The rant is the energy. This file is what the swarm actually runs.

## Contents

1. Before any of it: make the game testable
2. Megacook: N versions, keep the best
3. Grief swarm: headless bots until nothing breaks
4. Rat swarm: find degenerate strategies
5. Invariants: prove it or show a counterexample
6. Every bug becomes a permanent test
7. Stress and cut: 120fps, then delete dead code
8. Proof of life: boot it, show it
9. Engine cheat sheet
10. What to tell him

## 1. Before any of it: make the game testable

Every overlord pipeline needs three things. Build them once, in wave 0, as their own department (`harness`):

- **Headless run.** The game, or at least its rules, runs with no window. See the engine cheat sheet.
- **Determinism.** One seed drives all randomness, the sim runs on a fixed tick, and every bot's inputs are recorded. Same seed plus same inputs means same match. Without this a crash can't be replayed and a fix can't be proven.
- **Rules split from rendering.** Loot, inventory, damage, extraction and economy live in plain modules that don't need the engine to run. That's what makes 10,000 runs cheap.

`./scripts/smoke.sh` (or the engine's version) boots the game, runs one scripted match, exits non-zero on any error. That's the boot check every other step leans on.

## 2. Megacook: N versions, keep the best

He says: "spawn a fuckton of agents to megacook 5 different versions in parallel. keep the best and delete the others."

1. Checkpoint commit. Pick N: his number if he gave one ("5 versions" means 5), otherwise 3. Every version is a full worktree with its own builds, so RAM goes fast. Say the count out loud before launching (rule: cost).
2. One worktree per version: `swarm/v1` ... `swarm/vN`, all from the same commit.
3. Same brief for all, plus one different angle each, so they aren't five copies of the same idea. Example angles: speed first, chaos first, loot first, map first, weird pick.
4. Each version must boot and pass smoke. Anything that doesn't boot is out before judging.
5. Judging, by a fresh reviewer that didn't build any of them, with versions shuffled and unnamed:
   - does it boot and run a full match
   - glossary checks that apply (section in yell-glossary.md)
   - frame time on the stress scene
   - one 20 to 30 second clip or screenshot set per version in `.swarm/evidence/megacook/`
   - the aura question: would a player who sees this go "I want that"
6. Keep the winner. Before deleting the rest, write one line per loser in `decisions.md`: the one thing it did better ("v3 had the best drift feel, steal it"). Then `git worktree remove` and delete the branches.
7. If he wants to pick himself, show him the clips and let him pick by number. That's a product question, he's allowed those.

Versions never merge into each other. Only the winner merges. Good bits from losers come back as new tasks.

## 3. Grief swarm: headless bots until nothing breaks

He says: "mass swarm 10,000 headless bots to grief the map until they clip through walls, dupe loot, or crash the server. save every crash as a replay seed and don't stop until all 10,000 pass."

What "10,000 bots" really means: 10,000 seeded runs, not 10,000 clients on one server. No server holds that. Run many short headless sims in parallel batches, each with a few griefer bots.

Griefer bot behaviors (mix them):
- walk into every wall, corner and seam at every angle, jump at them, crouch at them
- spam every input in random orders, including two at once
- interact with loot and doors at the exact moment of extracting, dying, disconnecting
- drop, pick up, drop, pick up the same item as fast as allowed
- rejoin mid action
- stand where things spawn

Oracles, checked every tick:
- position inside the map bounds and not inside solid geometry
- movement never passes through a wall: check the path between old and new position, not only the target (diagonal corner cutting, squeezing between two walls, high speed tunneling all have a free target spot)
- item count conserved (no dupes, nothing vanishes outside a destroy event)
- no script error, no crash
- no hang: tick time stays under 10x the median tick time of a clean run
- no softlock: from the current state, a scripted "go home" bot (walk to the exit or objective, drop what blocks you) still gets there within a set number of ticks. For a small map, a reachability search over the map does the same job

Saving seeds without drowning:
- Each failure gets a signature: which oracle broke, plus where in the code (exception type and line, or the check name).
- Keep the first 3 seeds per signature in `.swarm/seeds/<signature>/`, with the seed, the build hash and the input log. Count the rest, don't save them.
- The shortest seed per signature gets copied to `tests/properties/seeds/` and becomes a permanent test (section 6).

Runs stop at their first failure, so a big bug hides smaller ones. Loop: run, fix the biggest signature, re-run. A fix often uncovers the next bug.

"Don't stop until all 10,000 pass" means two things on the current build: every seed that ever failed now passes, and a fresh range of 10,000 new seeds passes in a row. A fix resets the fresh count. Report it like a counter: "7,412 out of 10,000 clean, two dupes found, both fixed, counter reset".

## 4. Rat swarm: find degenerate strategies

He says: "have bots play 1,000 matches like the most disgusting rats imaginable. find every degenerate strategy and patch out the boring ones."

Rat policies, each a bot script:
- camp the extraction point
- hide in a corner all match and extract at the end
- spawn camp
- loot-reset loop (die, respawn, grab the same loot)
- hoard and never fight
- third-party every fight
- abuse whatever is strongest per the current numbers

Run 1,000 matches mixing rats with normal bots. Track per strategy: win or extract rate, loot per minute, kills, match length, how much action happened. A strategy is degenerate when it beats everything else by a wide margin or makes matches boring (long stretches with nothing happening).

Patch the ones that are both strong and boring, then re-run the same seeds to prove the patch worked and didn't create a new rat. Strong but fun stays (that's skill). If it's a real product call ("camping extract wins 70% of the time, nerf it or keep it?") ask him in one line.

## 5. Invariants: prove it or show a counterexample

He says: "effort max. find every implicit invariant in the loot and extraction loop (no dupes, no softlocks, no clipping out of bounds). prove them or hand me a counterexample. make no mistakes."

1. This one runs at the highest effort, on the strongest model you have, with a clean context (handover.md section 9).
2. Write every invariant down in `state.json` as `kind: invariant`, in plain words. Start with his three, then find the hidden ones by reading the loop: an item is in exactly one place, extraction can't fire twice, a dead player can't pick up, a stash write can't half-finish, every state has a way out.
3. For each one, in order of strength:
   - small enough to check every case (state machine with few states): check them all and say so
   - otherwise: a property-based test that generates thousands of random action sequences, plus the grief swarm
   - if a run breaks it: that's the counterexample. Save the seed, shrink it to the shortest input sequence that still breaks it, show him that
4. Be honest about what "proved" means. Exhaustive check = proved. Property tests passing = "held for N random runs", not proved. Never call a test run a proof.

## 6. Every bug becomes a permanent test

He says: "turn every scuffed bug into a permanent property test so the next swarm can never reintroduce it."

For every bug found by anyone, bots, reviewers or him:
- the shortest replay seed goes in `tests/properties/seeds/` (committed, so the test works on any machine and in any model's hands)
- a test goes in `tests/properties/` (or the repo's test folder), named after the bug, that replays the seed and checks the broken invariant, then also checks the same property on a few hundred random runs
- the department that fixes it owns those test and seed files, say so in its brief
- a line goes in `.swarm/fixes.md` (rule 15)
- the verify command runs all of them, every merge

A department that makes one of these fail gets a strike.

## 7. Stress and cut: 120fps, then delete dead code

He says: "spawn 200 exploding cars downtown, profile until it holds 120fps, then delete half the codebase without breaking anything."

Stress:
- a scripted benchmark scene (200 cars exploding downtown) that runs the same way every time
- measure frame time, not average fps. 120fps means every frame under about 8.3ms. Report the 99th percentile, because the spikes are what players feel
- profile, fix the biggest cost, re-run, repeat. Typical wins: pooling cars and effects, capping particles and sounds by distance, cheaper physics for far wrecks, fewer scripts running per frame
- measure on the hardware that matters. If you can only measure on the dev machine, say so on the card as an open risk

Cut:
- "delete half the codebase" is a vibe number. The real target: remove everything that isn't used, in small commits, each one green
- find dead code with coverage from the bot runs plus unused-reference search
- report the real number: "deleted 38% of the code, everything still passes, still 120"
- never delete a test to make it green, never fake the percentage

## 8. Proof of life: boot it, show it

He says: "stop telling me it works. boot the game, verify it empirically, and get everybody back to work."

From now on every "done" comes with evidence in `.swarm/evidence/`:
- the game booted and the smoke match ran (the smoke script prints the commit hash, add that if it doesn't)
- the specific thing he asked for, shown: a screenshot or short clip for a visual game, the relevant log lines for a text or server game, or the measured number
- the test output

"It works" without evidence doesn't get said (rule 7). If you can't boot it here, say exactly that and what's missing.

## 9. Engine cheat sheet

Detect the engine in recon, then use the matching headless path. Check the repo's own scripts first, they win.

| Engine | Headless run | Tests |
| --- | --- | --- |
| Roblox | rules modules run outside Studio with Lune; full place runs through Open Cloud Luau Execution (each task up to 5 minutes, up to 10 running per place, so batch the seeds) | Jest-Lua or TestEZ |
| Godot | `godot --headless` with a test scene | GUT or gdUnit4 |
| Unity | `-batchmode -nographics` | Unity Test Framework |
| Unreal | `-nullrhi` with an automation command | Automation tests, Gauntlet |
| Web / JS | node for rules, Playwright for the real page | Vitest or Jest, fast-check for property tests |
| Plain code (Python, Go, Rust, C#...) | run the game module or binary with no window | the repo's test runner, plus a property test library (Hypothesis, proptest, FsCheck) or a seeded random loop if none is installed |

If the engine can't run headless at all, split the rules into plain modules (section 1) and fuzz those. Say on the card what the bots couldn't cover.

## 10. What to tell him

Same voice, real numbers:

- "Okay so five versions cooked, two didn't even boot, they're gone. Number four is the best, way better, way better, the drift is insane. Number two had better explosions, stealing that. Deleted the rest."
- "Bots are griefing. 6,000 out of 10,000 clean. They found a dupe on extract, dude, a DUPE. Fixed it, it's a permanent test now, counter reset. Back to work."
- "Rats found it. Camping extract wins like 70% of the time. That's boring, that's so boring. Nerf it or keep it?"
- "Holds 120 now, worst frame 7.9 milliseconds with 200 cars blowing up. Deleted 38% of the code, everything still passes. Clip's in the evidence folder."
