# Words he yells at the swarm

When he yells one of these, it isn't flavor. Each term is a known game design idea with a thing to build and a way to check it. Look the term up here, turn it into an entry in `.swarm/state.json` (`kind: feel`, `from: glossary`), give it to the department that owns that area, and run its check every wave from then on.

Numbers below are starting points to tune by feel, not laws. If he says it feels wrong, his feel wins and the new number goes in `taste.md`.

If a term doesn't apply yet (he yells "drift forgiveness" and there are no cars), say so in one line and park it in state.json as `passes: false, note: "no cars yet"`.

## Contents

- Shooting: favor the shooter, bullet magnetism, hit confirmation, oneshot protection
- Movement: air strafing, momentum preservation, coyote time, input buffering, encumbrance
- Vehicles and physics: weight transfer, drift forgiveness, active ragdolls, rubber banding
- Sound: sound occlusion, audio prioritization, audio ducking
- Look and readability: silhouette readability, diegetic UI
- World and level: the 40 second rule, visual weenies, sightlines, systemic interactions, invisible tutorial
- Loot and economy: loot gradient, variable ratio rewards, pity timer, economy sink
- Pacing: AI director

## Shooting

**favor the shooter**
Means: if it hit on the shooter's screen, it hits. The server rewinds other players to where the shooter saw them (lag compensation).
Build: server-side rewind of hitboxes by the shooter's latency, capped (start at 200ms) so victims don't die too far behind cover.
Check: bots at 50, 100 and 150ms ping. A shot that hits on the client registers on the server at least 95% of the time. Count "died behind cover" events and keep them rare.

**bullet magnetism**
Means: shots bend slightly toward a target that's almost under the crosshair. Gentle aim help.
Build: small cone (start around 2 degrees) that pulls the shot to the nearest valid target. Never through walls, never to a target that isn't visible.
Check: bots with slightly shaky aim land more hits with it on than off. Zero hits through solid geometry over a full bot run.

**hit confirmation**
Means: you instantly know you hit. Hitmarker, sound, flinch, damage number.
Build: every confirmed hit fires one feedback event. Headshot and kill get their own distinct versions.
Check: every server-confirmed hit produces feedback, measured from hit to feedback under 100ms. No feedback without a real hit.

**oneshot protection**
Means: from full health, one normal hit can't kill you.
Build: damage clamp that leaves at least 1 HP from full, except hits that are designed to one-shot (and those are listed).
Check: property test across every weapon and damage source: full HP plus any single hit leaves 1 HP or more, except the listed exceptions.

## Movement

**air strafing**
Means: you can steer while in the air using strafe input.
Build: air control value (start at 30 to 50% of ground control).
Check: a bot can change direction mid jump and land on a target it couldn't reach going straight.

**momentum preservation**
Means: speed carries through slides, jumps, landings and vaults instead of resetting.
Build: keep horizontal velocity through state changes, with deliberate friction, not hard stops.
Check: speed right before and right after each transition doesn't drop to zero unless the player stopped.

**coyote time**
Means: you can still jump for a moment after running off a ledge.
Build: grace window (start at 0.10s).
Check: automated test, jump pressed 0.08s after leaving the ledge succeeds, at 0.20s it doesn't.

**input buffering**
Means: press a little early and the action still fires as soon as it's possible.
Build: buffer window (start at 0.10 to 0.15s) for jump, reload, interact, attack.
Check: test presses jump 0.10s before landing and the jump fires on landing.

**encumbrance**
Means: carrying more slows you down.
Build: a speed curve by weight, with a floor so you can always move or drop things.
Check: property test: at any weight, speed stays above zero or dropping is possible. No softlock from loot.

## Vehicles and physics

**weight transfer**
Means: the car's mass shifts when you brake, speed up or turn. Nose dips on braking, body rolls in turns.
Build: suspension and center of mass setup that pitches and rolls, and grip that changes with load.
Check: scripted brake test shows forward pitch, turn test shows roll, both settle without bouncing forever.

**drift forgiveness**
Means: drifting is easy to start and hard to mess up. Sloppy input doesn't spin you out.
Build: assisted counter-steer and a wide recovery window at normal speeds.
Check: bots with noisy steering complete a lap of corners with spin-outs under 5%.

**active ragdolls**
Means: bodies are physics driven but still try to stay up and react, not limp dolls.
Build: ragdoll with motors that pull toward an animation pose and blend back.
Check: no jitter or launching into space over a bot run, ragdoll count stays inside the frame budget in the stress scene.

**rubber banding**
Means two things. In racing it's AI catch-up and slow-down that keeps races close. In netcode it's the bug where you snap backward.
Build: for racing, a speed adjustment by gap to the leader, invisible to the player. For netcode, smooth correction.
Check: racing sims keep the pack within a set gap most of the race. Netcode bots at 150ms ping see no snap-backs over a set distance.

## Sound

**sound occlusion**
Means: walls muffle sound. You hear that a gunshot is behind a wall.
Build: ray check from sound to listener, blocked sounds get quieter and duller.
Check: test plays a sound behind a wall and in the open and compares volume and filter.

**audio prioritization**
Means: when lots plays at once, the important sounds win. Footsteps near you and shots at you beat distant ambience.
Build: priority tiers and a voice limit, low priority sounds drop first.
Check: in the 200-car stress scene, critical sounds (nearby footsteps, incoming fire) still play every time.

**audio ducking**
Means: music and ambience get quieter when something important plays.
Build: mixer rule that lowers those buses while important sounds play.
Check: test triggers an alert and measures the music bus dropping and coming back.

## Look and readability

**silhouette readability**
Means: you can tell what something is from its outline alone, at distance.
Build: distinct shapes per class or enemy, contrast against the environment.
Check: screenshots turned to grayscale and blurred, a fresh reviewer still names each enemy type.

**diegetic UI**
Means: information shown inside the world (ammo on the gun, map in the hand) instead of on the HUD.
Build: move the key info into world objects where it reads clearly.
Check: core info (ammo, health state, objective direction) readable with the HUD hidden.

## World and level

**the 40 second rule**
Means: in an open world, something interesting should come into view about every 40 seconds of travel. The idea is usually credited to The Witcher 3's open world design.
Build: place points of interest so travel routes keep hitting them.
Check: bots travel random routes, log how long they go with nothing interesting in view. Flag gaps over 40 seconds on a map.

**visual weenies**
Means: a big landmark you can see from far away that pulls you toward it. The term comes from Walt Disney's theme park design.
Build: one tall, distinctive landmark per area, visible from spawn and main paths.
Check: screenshots from every spawn point show at least one landmark.

**sightlines**
Means: what can see what. Long open lines make sniping dominant, no lines makes it a maze.
Build: cover breaks on main paths, a few deliberate long lanes.
Check: ray-cast heatmap of the map from common paths, flag lanes longer than the intended max. Rat swarm checks if any sniper spot dominates.

**systemic interactions**
Means: systems react to each other by rules, not scripted one-offs. Fire spreads to grass, explosions push cars, water puts out fire.
Build: a small table of element versus material rules applied everywhere.
Check: test runs every element against every material and checks the rule happens.

**invisible tutorial**
Means: the level teaches you without popups or text.
Build: first area designed so the safe path teaches the core moves one at a time.
Check: a fresh bot or reviewer with no instructions finishes the first objective. Also rule 9: no popups.

## Loot and economy

**loot gradient**
Means: better loot where it's riskier or harder to reach.
Build: loot tables tied to zone danger and distance.
Check: sample loot across zones, average value goes up with risk.

**variable ratio rewards**
Means: rewards come at unpredictable times, which keeps people going.
Build: random reward timing for earned in-game rewards.
Guardrail: keep this to rewards earned by playing. If anything bought with real money or Robux is random, show the odds and follow the platform's rules. Never build pressure loops aimed at kids' spending.
Check: simulate reward timing, confirm the average rate matches the design.

**pity timer**
Means: after enough bad luck you're guaranteed the good drop.
Build: counter that forces a rare drop after N misses.
Check: simulate a million rolls, the longest dry streak never goes past N. Then check it can actually fire in a real match: if a match only ever has 5 rolls and N is 7, the pity timer is decoration. That's a product question for him (more drops, or lower N).

**economy sink**
Means: ways for currency to leave the game so it doesn't inflate.
Build: repairs, fees, upgrades, cosmetics that cost currency.
Check: simulate many sessions, total currency grows slower than it's earned and prices stay meaningful.

## Pacing

**AI director**
Means: a system that watches how the players are doing and adjusts spawns and pacing to keep tension up with breaks in between. Made famous by Left 4 Dead.
Build: intensity score from damage taken and enemies nearby, spawns go up when it's low and pause after a peak.
Check: bot matches show an intensity curve with peaks and quiet stretches, not flat and not maxed the whole time.
