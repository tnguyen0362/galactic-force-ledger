# Terminid Swarm AI — Case Study for the Bug-Faction Pivot

*Compiled 2026-12-13. Context: the owner has pivoted Galactic Force's enemy faction away from the
Ascendancy humanoid military toward a bug/swarm faction in the Helldivers 2 Terminid tradition.
Doc 07 covers the spawn economy (patrol bucket, heat, reinforcement microgame) which is
faction-agnostic and still applies wholesale. This doc covers what doc 07 does not: the
unit-level behavioral repertoire of a melee swarm, the senses model, the bug-specific delivery
mechanics (breach/holes/nests), and what all of it means for GF's existing military-squad brain.*

*Sources: helldivers.wiki.gg unit/structure pages (Scavenger, Hunter, Warrior, Charger, Impaler,
Bile Titan, Shrieker, Brood Commander, Alpha Commander, Bug Breach, Bug Nest, Bug Hole, Stealth,
Demolition), the Gergin/Psyker101/LexLocatelli patrol reverse-engineering (as indexed in doc 07),
helldivers.fandom.com unit tactics pages, en.namu.wiki behavior breakdowns (machine-translated —
treat as informed observation, not gospel), GamesRadar reporting on Arrowhead design philosophy
(Patrik Lasota's "trainwreck in slow motion" posts, June 2025) and the Pilestedt/Lasota
OperatorDrewski interview on enemy senses (March 2024). HD2 internals are not datamined; behavior
notes are the community's controlled-experiment consensus plus developer-confirmed mechanics.*

---

## 1. The design philosophy — read this first

Arrowhead's own stated guiding stars, in Patrik Lasota's words:

**"A trainwreck in slow motion."** *"A lot of effort went into ensuring that the combat doesn't
escalate too fast, and is recoverable at those points. We don't want the player to feel suddenly
overwhelmed by the amount of enemies or pressure, but to feel their control of the situation
slipping slowly. And once it has gotten out of control, still be a situation that is recoverable."*

The mechanism: **balance spawn count against enemy movement speed** — *"so you always feel like
you're getting outmatched, even though you can normally just run away."* The horde is almost never
faster than the player. Pressure comes from numbers, encirclement, and debuffs (slows), not from
raw pursuit speed. Escape is the always-available pressure valve; what kills players is getting
surrounded, slowed, or cornered — losing the mobility battle, not the DPS race.

**"The tingle in the ass."** Moments that make you lean in and tense up. For enemy design this
means: things toss you around or *almost* kill you instead of killing you outright — you get the
"oh shit" beat before dying or surviving. Knockdowns, concussions, near-misses are pacing tools,
not cruelty.

**Readability over cleverness** (doc 07, restated because it is the swarm's raison d'être):
in a 30-body mass the player parses threat priority — the charger, the spewer, the screamer —
because chaff behavior is *predictable*. The mass is the puzzle; individuals are simple.
Composition is the difficulty knob, not per-unit intelligence.

**Sensory believability, not stealth mechanics.** Pilestedt: *"It's not really that we have
stealth gameplay, it's just that everything just has to make sense — all the enemies, they have
hearing, sight, some have an approximation of smell within a close radius."*

---

## 2. The senses model — how bugs find you

Enemy detection in HD2 is a three-level escalation ladder shared across factions:

1. **Suspicion** — heard a noise but no visual. Enemy investigates the noise area for 15-20s,
   then returns to post. Hearing range depends on enemy type AND noise source. Critical detail:
   non-explosive gunfire draws enemies toward *the shooter*, but explosions/autocannon impacts
   draw them toward *the impact point* — you can misdirect with impact noise.
2. **Alert** — brief visual contact. Unique alert animation/audio. Once alerted, enemies are
   much quicker to call reinforcements on re-contact.
3. **Engaged** — actively attacking the Helldiver or last known position, *including the general
   direction a stratagem or shot came from*. Offensive stratagems auto-escalate passive enemies
   to this level — but they only know direction, not position.

Detection modifiers:

- **Stance is the player's visibility knob**: sprinting most visible, crouched less, prone least —
   prone players can get extremely close. Vision cones are at most 180°.
- **Awareness propagates**: an aware enemy extends awareness to nearby enemies; aware enemies
   actively search behind cover.
- **Smell**: sensory-aware units (Stalkers canonically) detect players within a close radius
   *regardless of line of sight* — this is why bugs seem to track you down unfairly. It is a
   short-range perfect-detection bubble layered on imperfect senses.
- POI guards are notably deaf to even close-by fights unless noise lands near them; patrols are
   more noise-sensitive. GF equivalent: garrisons should be less twitchy than patrols.

**GF mapping: we already own this machinery.** NPCPerception's evidence accumulation, weapon-scaled
hearing, uncertainty-decay memory, and investigate/search FSM is exactly this model. The changes
are additive, not structural: (a) smell bubbles for sensory units, (b) impact-vs-shooter noise
attribution, (c) stance-scaled detection radii if not already tuned, (d) direction-only escalation
from player stratagem use.

---

## 3. The unit roster — behavioral repertoire by role

HD2's terminid roster is a *combined-arms melee ecology*. Every unit is one simple trick executed
predictably; the game is in how the tricks compose. Organized by battlefield function:

### 3.1 Chaff — the mass (fodder tier)

**Scavenger** — the lowest unit and the most important design in the faction.
- Slow, weak, claw melee. *After striking, retreats a short distance before approaching again* —
  a hit-and-run micro-rhythm that makes the mass feel alive rather than a textureless blob.
- Rarely: burrows underground when the player is out of reach, emerges to attack. (Ambush flavor,
  uncommon enough to be a surprise.)
- **Can call the bug breach.** The weakest unit carrying the most dangerous ability is deliberate:
  every piece of chaff is a priority-targeting decision. (Patch 1.000.300: dead scavengers stop
  screaming if killed mid-call — the interrupt is real.)

**Pouncer** — scavenger-variant with a leap. Slightly deadlier, same role.

**Bile Spitter / Caustic Spitter** — green scavenger-variant that lobs a small bile blob at range:
slow+DoT applicator in the chaff tier. The mass is never purely melee — even chaff has a ranged
debuff threat that punishes kiting-in-open-ground forever.

### 3.2 The core melee infantry (warrior tier)

**Warrior** — the faction's default soldier, bulk of most spawns.
- Rushes the player OR **crab-walks sideways to flank**. With other terminids present, actively
  **encircles stationary players** — movement is survival, standing still is death by surround.
- Melee flurry "stunlock" escapable by diving — commit-window attacks, not a damage aura.
- Rarely: burrows and emerges *behind* the player.
- **Berserk-on-decapitation**: headless warriors charge the player's last known position and
  attack relentlessly while bleeding out — a corpse-with-momentum threat that punishes standing
  where you just killed something.
- Limb destruction as soft disable: shooting legs off drastically slows them (usually not worth it
  vs. just killing — but valuable when covering a retreating teammate).

**Hive Guard** — the warrior-tier defensive pivot, red, nests/objectives.
- **Hunkers down behind heavy front-facing armor when taking direct fire** — directional immunity
  that forces the player to either flank, use medium-penetration, or splash. The one unit that
  changes the geometry of a firefight by standing still.
- Can call breaches.

### 3.3 Skirmishers — the mobility threat (hunter tier)

**Hunter** — the most feared light unit. The namu.wiki behavioral breakdown reads almost like a
state machine and is worth stealing wholesale:

- *Distant contact*: sidesteps and approaches **outside the player's line of sight** — instinctive
  flanking, never a frontal conga line.
- *Mid-range (15-20m) + no other hunter already leaping at that target*: **leap** — covering huge
  distance with a pounce attack. Note the coordination: **one leaper per target at a time** —
  the swarm self-throttles its most dangerous move so it's deadly but escapable.
- *Aimed at or attacked while approaching*: **evasive lateral dodge, then jumps** — erratic strafing
  that throws off aim. Developer flavor text insists it reads as intelligence but is "base instinct,
  like a housefly avoiding a swat" — cheap randomness reading as cleverness.
- *Close*: claw slash or **tongue attack — a short-medium range slow+burn debuff** (Challenging+).
  The slow is the real killer: it converts "almost escaped" into "swarmed". Multiple hunters
  chaining slows is the classic death spiral.
- Limb consequences: claws destroyed = cannot slash; legs destroyed = cannot leap.
- Counterplay baked in: the pounce wind-up is loud and slow (audio telegraph = dodge window), and
  a mid-air hunter is a stationary target with a generous hitbox. **Melee-attacking a hunter stuns
  it** — breathing space by design.

**Stalker** — the rare genuinely-evasive ambush unit.
- Camouflage/near-invisibility (can't sustain it — attack windows are visible), very fast,
  devastating claws.
- **Retreats when injured** — hit-and-run as a personality, the only terminid that disengages.
- Hunts stragglers: uses chaff distraction or waits on the outskirts for a player to wander off.
  The anti-splitting enforcement unit.
- The canonical **smell** unit — detects hidden players at close range regardless of LOS.
- Stalker Lairs (1-2 holes) exist as their own optional-objective producer structure.

### 3.4 Leaders — the force multipliers

**Brood Commander** — leadership-class large unit.
- **Periodically summons a trio of Warriors** from nearby ground — a walking producer. Alpha
  Commanders (Impossible+) summon faster Alpha Warriors or sometimes Hive Guards.
- **Bull rush charge at 15-20m** — knockdown + possible concussion, dodgeable, stopped by terrain
  or collision with bigger bodies.
- **Strafes sideways to cut off fleeing players** — blocking behavior, not just pursuit.
- Berserk-on-decapitation like warriors — and *can still call a breach headless*.
- Can call breaches.

### 3.5 Ranged/artillery — the area denial tier

**Bile Spewer** — medium-armored artillery piece.
- Spews bile directly in a wide cone AND **rains mortar-style volleys** — indirect fire that
  punishes cover-turtling, the exact job description of artillery.
- Post-spew cooldown is the punish window; glowing hindquarters are the weak spot.
- Acid = damage on hit + **slow + damage over time**. The slow is the faction-wide force
  multiplier: artillery exists to feed the melee mass.

**Nursing Spewer** — lighter variant, releases spore fog (visual denial).

**Bile Titan** — the boss-tier anchor.
- Roar + front-leg slam telegraph, **and the background music changes** — the encounter
  announces itself diegetically.
- Bile spew at 25-30m, 10s cooldown — heavy area denial.
- Leg slams in front, rapid stomps if you get underneath, *legs damage you while it walks*;
  near-misses knock down. The body itself is a hazard zone, which makes positioning the fight.

### 3.6 Heavy melee — the armor tier

**Charger** — the linear bulldozer.
- **Stationary and passive until it notices you** — then turns, **roars (the telegraph)**, and
  commits to a charge that *does not stop* until it passes the player, hits terrain, or collides
  with another charger. Knockdown + concussion on hit.
- Heavily armored front; destroying the rear or blowing off torso armor cripples and bleeds it.
  The dance is the fight: bait the charge, dodge, punish the rear. A pure positioning puzzle.

**Impaler** — the disruption platform.
- Burrows its head; **three bladed tentacles emerge near players in its line of sight** — area
  denial that attacks positioning rather than health bars. Tentacles can be damaged to force
  retraction; retracts when it loses sight.
- Frontal crush if you get close. The anti-retreat unit: it appears where you're trying to run.

### 3.7 Air — the hit-and-run fliers

**Shrieker** — flying pack hunter.
- **Circles above the fight, then dive-slashes and climbs back out** — hit-and-run with a vertical
  dimension no ground unit has.
- Almost always misses prone/diving players — the counterplay is a stance, not a weapon.
- **Corpse falls as a physics hazard** — killing one mid-dive over your own head is a self-own.
- Spawns from **Shrieker Nests** (2-3 destructible towers) when players come within ~130-150m —
  a proximity-triggered producer. Roving shrieker patrols exist as an operation modifier.

---

## 4. The bug breach — the reinforcement microgame, bug-flavored

The faction-agnostic reinforcement design is in doc 07 §4. The terminid delivery specifics:

- **Who calls**: nearly every small/medium unit — Scavenger, Pouncer, Hunter, Warrior, Hive Guard,
  Brood Commander (and variants). Not the heavies. In practice the little ones do it most.
- **The tell**: the bug stops, rears up (turns slightly, raises its head ~0.5s), emits a distinct
  screech melody, and **vents a visible orange pheromone cloud**. Total window is short — community
  consensus is you have roughly 1-2 seconds of actionable time once the cloud starts.
- **The interrupt**: kill OR stagger the caller before the pheromone release completes and *no
  breach happens at all*. Dead scavengers stop screaming mid-call. A perfectly attentive squad can
  theoretically prevent every breach — the skill ceiling.
- **The delivery**: ~10 seconds later, **one or more indestructible, temporary bug holes open in
  the ground near the caller's position** and the horde pours out. Not a walk-in, not a dropship:
  emergence from the terrain itself, which means it works on any ground and reads as infestation.
- **The limits**: one breach event at a time map-wide, 2-5 minute cooldown scaling with difficulty
  (shorter = harder) and player count. Localization Confusion-type effects extend it.
- Clearing a nest by force can itself trigger a breach — assaulting producer structures is a
  commitment, not a freebie.

**GF mapping: ReinforcementService is already 80% of this.** Channel → visible interruptible
telegraph → warning delay → squad delivery exists end-to-end (officer flare, 2s channel, kill/
stagger interrupt, 15s lead, 210s cooldown, 3-per-mission cap). The bug pivot replaces: (a) the
channeler — any chaff unit, not just officers; (b) the visual — rear-up scream + orange mist instead
of a flare; (c) the delivery — ground holes erupting near the caller instead of a gunship drop.
The economy bones are correct already.

---

## 5. Nests and holes — the producer spawn type (GF's missing fourth leg)

Doc 07 flagged fabricators as the missing spawn type. The terminid version is the better fit for
a bug faction and better game design than HD2's own automaton fabricators, because the hole IS
the terrain — no building asset required to read correctly.

- **Bug Nests** are optional-objective locations (visible as red marks, ringed by green-orange
  spore fog) containing **1-14 bug holes** depending on nest size, each hole continuously
  producing terminids until destroyed.
- **Tiering by difficulty**: small nests (1-3 holes) spawn fodder (scavengers/spitters/pouncers);
  medium (4-7 holes) up to warriors/hunters/hive guards — holes often open toward the nest's
  center, forcing a circuit or a descent into the bowl; large nests and Super Helldive mega-hives
  spawn everything including charger-class. Hole SIZE telegraphs unit class.
- **Defense-in-depth**: nests have dedicated defenders *plus* production — attacking a nest means
  fighting the garrison while holes keep pumping. Entering a nest triggers breach calls and
  increased production: assaults are commitments.
- **The counterplay economy**: holes close only to explosives — a grenade *into* the hole (demo
  force 20, explosive required) or heavy demolition (40+) on the outer structure. Grenades are
  scarce (4 per diver); resupply is time-gated. **Closing holes is a resource-expenditure decision,
  not a shooting decision** — that is what makes it strategic. Specialized structures (Stalker
  Lairs, Shrieker Nests) are their own optional objectives with their own counterplay.
- Hole production is never infinite-pressure: produced units gather into patrols and wander —
  the nest is a *source*, the map pressure is still the patrol economy.

**GF mapping**: this is the cleanest possible answer to the fabricator gap. GF terrain is
procedural; holes are decal-and-crater objects that can stamp anywhere. The counterplay resource
already exists (grenades/explosives in the player arsenal). Nests give operations/strongholds a
living defense economy and give players permanent agency over spawn pressure — clearing a nest is
a decision with a cost (grenades, time, triggering breaches) and a durable reward (production
stops, heat dies).

---

## 6. What the swarm does NOT do — the negative space

Equally important for the rework. Terminids never:

- use cover, fire lanes, suppression, or any ballistic reasoning (they ARE the projectile problem,
  they don't have one)
- coordinate roles, assign flankers, reserve positions, or share blackboards — swarm coordination
  is limited to *emergent* encirclement and tiny self-throttles (one leaper per target)
- retreat, moralize, or surrender (the Stalker's hit-and-run is predation, not fear)
- hold positions, guard zones with discipline, or patrol in formation — they *mill*, wander, and
  congregate
- telegraph with military discipline — their telegraphs are animal tells: the roar, the rear-up,
  the wind-up noise

Which means **most of GF's military-squad brain is the wrong shape for chaff bugs**: cover
evaluation, fire slots, dispersion aiming, bounding overwatch, wedge formations, radio reports,
commander directives. That machinery was built for soldiers who shoot. Bugs don't shoot, don't
take cover, don't talk. Keeping it for a melee swarm is wasted compute AND wrong behavior.

---

## 7. What this means for GF — the adaptation architecture

### 7.1 The brain split: swarm brain vs soldier brain

EnemyService today is one unified military brain. The pivot implies a fork at the behavior-config
level (`def.behavior` already exists as the dispatch key):

**SWARM BRAIN (new, for melee units)** — per-unit simple, cheap, mass-scaled:
- **Close-and-attack locomotion**: run at the target's estimated position. No standoff range,
  no cover evaluation, no fire slots. Contact-range attack with a commit animation.
- **Encirclement slots**: approaching units bias their approach angle away from already-crowded
  vectors — the simplest possible surround behavior (assign each unit a clock-position slot around
  the target, reassess every few seconds). This is emergent surround, not coordination.
- **Hit-and-run rhythm** (chaff): after a successful strike, hop back 3-5 studs, pause briefly,
  re-approach. One boolean per unit; makes the mass breathe.
- **Evasive strafing** (hunter-class): random lateral jinks while approaching, frequency up when
  aimed at — cheap housefly randomness.
- **Leap self-throttle** (hunter-class): one active leaper per target, claim/release through the
  squad blackboard — the one piece of coordination worth keeping.
- **Charge commitment** (charger-class): telegraph roar → unstoppable linear run → collision or
  overshoot ends it → turn, re-acquire. No steering mid-charge.
- **Berserk death-throes** (warrior-class): lethal head damage → few seconds of bleeding-out
  charge at last-known position instead of instant death. Cheap, terrifying, memorable.
- **Directional hunker** (hive-guard-class): under fire, plant and gain frontal damage reduction;
  rear stays soft. Static puzzle unit.
- **Summon** (brood-class): periodic trio-of-warriors emergence from nearby ground. A walking
  micro-producer.
- **Artillery** (spewer-class): indirect arcing bile volleys + direct spew cone, both applying
  slow+DoT. The debuff that feeds the mass.
- **Tentacle emergence** (impaler-class, later): spawn attack proxies near players in LOS.
- **Dive-and-climb** (shrieker-class, later): flier locomotion — genuinely new movement family,
  defer until core swarm lands.

**What survives unchanged**: NPCPerception (evidence/hearing/memory — the senses model IS this),
the investigate/search FSM, stuck detection, locomotion primitives, spawn paths (patrols/waves/
garrisons/rare-encounters), the entire spawn economy.

**What gets shelved for bugs** (kept in codebase, unused by swarm units): cover evaluation, fire
slots, dispersion/accuracy model, bounding/formation/directives, radio reports. If humanoid
enemies ever return, the soldier brain is intact — but it is *not* the bug brain.

### 7.2 The breach conversion (highest-value single item)

ReinforcementService refactor, small surface area:
1. **Channeler eligibility**: any chaff-tier unit with LOS contact, not just squad officers.
   Weight small units highest (the scavenger doctrine).
2. **The tell**: freeze in place, rear-up pose, orange pheromone particle cloud + distinct screech
   (the existing channel orb becomes the mist). Window stays ~2s.
3. **The interrupt**: unchanged — kill/stagger cancels. Already implemented.
4. **The delivery**: replace gunship fast-drop with **1-3 ground holes erupting near the caller
   over ~2s, units climbing out across ~5-10s**. Emergence reads as infestation and costs no
   ship choreography. Composition: chaff-heavy with one warrior-tier, scaling with difficulty.
5. Economy unchanged: one-at-a-time, mission cap, post-objective cooldown halving.

### 7.3 Nests — the producer layer (second large item)

1. Hole object: crater/decal + emergence animation + continuous production timer (unit type by
   hole size/nest tier). Producer units join the world as wanderers/patrols, not instant aggro.
2. Nest placement: leverage operation sites/strongholds (medium-large) plus standalone small
   nests as POIs. Spore-fog ring and map marking as the readability layer.
3. Defenders separate from production: a nest garrison (hive guards, warriors) placed at
   generation, distinct from trickle production.
4. Counterplay: holes destructible only by explosives above a demolition threshold (in-hole
   grenade or heavy outer damage). Production stops per-hole; nest cleared when all holes close;
   reward via existing objective/loot economy.
5. Attacking a nest raises local heat and can trigger breach calls — commitment cost.

### 7.4 Pacing doctrine — the trainwreck dial

The Lasota constraint becomes a tuning invariant for GF swarm difficulty:

> **Total spawn pressure must be escapable: the mass closes slower than the player sprints.**
> Pressure = numbers × encirclement × slows, never raw pursuit speed.

Concrete implications: chaff run speed stays below player sprint (HD2 warriors are slow); the
slow debuff is the enemy's answer to kiting (and therefore must be dodgeable/resistible);
charger/charge-class are the speed exception but self-trivializing (linear, terrain-stoppable).
Difficulty scales body count and composition, not per-unit speed. If playtests show players
dying while running away in open ground, the doctrine is violated — fix speeds, not damage.

### 7.5 Attack-commitment doctrine

Every melee attack is a commit window the player can dive out of; nothing is a damage aura.
Wind-ups are animal tells (roar/rear/crouch) with audio. Near-misses knock down/concuss rather
than chunk-kill (tingle-in-the-ass: almost-death beats death for pacing). Stunlock-length is
capped — a swarm surround is lethal through sustained contact, not through one unbreakable chain.

### 7.6 Composition tables (the difficulty knob)

Patrols/breaches/nests draw from mixed templates, randomized per spawn (HD2: templates random,
composition NOT scaled by player action — only player count). Worked baseline suggestion:

| template | weight | contents |
|---|---|---|
| scavenger pack | common | 6-10 scavengers/spitters/pouncers |
| hunting party | common | 3-5 hunters + pouncers |
| warrior line | common | 4-6 warriors + scavenger screen |
| mixed mass | uncommon | warriors + hunters + scavengers |
| armored fist | rare+ | charger or hive guards + warriors |
| artillery section | mid+ | 1-2 spewers + escort |
| brood retinue | mid+ | brood commander + warriors |
| titan event | high diff only | bile titan ± escort — the music-change moment |

### 7.7 Open questions for the owner (tomorrow morning)

1. **Faction identity/name** — "terminid" is HD2's word; GF's bugs need their own. Also the lore
   relationship to the Ascendancy (are the bugs the Ascendancy's enemy too? is the Ascendancy now
   the player faction wholesale?).
2. **Which units make the beta cut** — HD2's roster is ~15 units deep but shipped with fewer.
   A GF v1 swarm could be: scavenger-analog, pouncer/hunter-analog, warrior-analog, hive-guard
   analog, brood-commander analog, charger analog, one spewer — 7 units covers the ecology.
3. **Flier timing** — shrieker-class requires true flight locomotion; recommend deferring.
4. **The smell question** — which GF unit (if any) gets close-range perfect detection. Recommend
   exactly one rare sensory unit, per HD2.
5. **Do any humanoid enemies survive** in fiction (Ascendancy defectors/infected?) or is the
   enemy faction 100% bugs — determines whether the soldier brain is dormant or dead code.

---

## 8. Calibration numbers worth stealing until playtesting overrides

| parameter | HD2 value | notes |
|---|---|---|
| breach call window | ~0.5s head-raise + release; ~1-2s actionable | shorter than GF's current 2s channel — tune |
| breach delivery delay | ~10s after call completes | GF currently 15s — fine |
| breach cooldown | 2-5 min, shorter at higher difficulty | GF has 210s — aligned |
| hunter leap range | 15-20m (~50-65 studs) | one leaper per target |
| charger charge trigger | after roar, linear until pass/collision | never steer mid-charge |
| bile titan spew range/cooldown | 25-30m, 10s | artillery cadence |
| shrieker nest trigger radius | ~130-150m player proximity | producer activation distance |
| suspicion search duration | 15-20s then return to post | matches GF search exhaustion |
| smell radius | close range only, sensory units only | perfect detection bubble |
| nest hole counts | small 1-3, medium 4-7, large/mega more | production scales with size |
| grenades-per-hole | 1 in-hole explosive (demo 20+) | scarcity is the strategy |
