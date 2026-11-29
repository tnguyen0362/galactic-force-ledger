# Special-forces small-unit case study

This document abstracts public infantry and special-operations doctrine into game-design lessons for Galactic Force. It intentionally avoids real-world operational detail, exact assault sequences, breaching methods, weapon-employment instructions, and medical procedures.

The useful question is not “how do real units fight?” in a literal sense. The useful question is:

> What organizational and decision-making patterns make small units appear disciplined, adaptive, and believable under uncertainty?

## Executive conclusion

Small units behave as layered information and control systems, not collections of independent shooters.

The most important transferable pattern is:

```text
leader intent
→ team coordination
→ individual execution
→ continuous security
→ imperfect reporting
→ contact reaction
→ assessment
→ adaptation
→ consolidation or withdrawal
```

Elite units are not primarily elite because of superhuman aim. They are elite because they manage uncertainty, communication, timing, casualties, and adaptation better than less-trained units.

---

# 1. Unit organization and command relationships

## Sourced pattern

A conventional infantry squad is commonly built around:

- a squad leader;
- two fire teams;
- team leaders;
- individual members with roles and sectors.

The squad leader works through team leaders rather than directly controlling every movement of every soldier. Patrols may be organized around mission roles such as reconnaissance, security, support, assault, search, casualty handling, or detainee handling.

## Game abstraction

The AI equivalent should be:

```text
SquadBrain
├─ mission intent
├─ threat posture
├─ movement technique
├─ casualty/accountability state
├─ rally/withdrawal decision
│
├─ FireTeamA
│  ├─ overwatch/moving/search/security role
│  └─ members
│
└─ FireTeamB
   ├─ overwatch/moving/search/security role
   └─ members
```

Individual agents should execute local behavior, but the squad/team level should decide:

- broad objective;
- movement posture;
- investigation allocation;
- flanker/investigator caps;
- withdrawal thresholds;
- casualty-response priorities.

## Design implication

Do not make every NPC equally aware or decisive.

- Leaders should consume broader squad information.
- Subordinates should act on narrower local awareness plus orders.
- Leaders should publish intent, not micromanage every step.

---

# 2. Formations, spacing, dispersion, and sectors

## Doctrine-level lessons

Formations are flexible control and observation tools, not rigid geometric shapes.

Important principles:

- formations deform around terrain;
- spacing expands/contracts with visibility and control;
- each member owns an observation/fire sector;
- sectors overlap or interlock;
- dispersion should be as wide as control permits, not fixed;
- restrictive terrain often forces file/column behavior;
- open terrain allows broader wedges or dispersed shapes.

## Formation abstraction

| Formation abstraction | Purpose | Game interpretation |
|---|---|---|
| fire-team wedge | balanced control/security | default open-terrain patrol shape |
| file/column | control in restrictive terrain | dense forest, corridors, narrow crossings |
| squad column | controlled movement in depth | standard patrol or route movement |
| squad line | frontal emphasis | short committed pushes, not general patrol |
| outward halt perimeter | local all-around security | scan halt, casualty response, regrouping |

## Implementation implication

Formation slots should be soft constraints.

A member should not rubber-band into a wall just to preserve perfect geometry. If a slot is blocked, the member should:

- deform around the obstacle;
- compress temporarily;
- choose nearby usable cover;
- preserve approximate sector responsibility;
- rejoin the formation when possible.

The goal is not visual perfection. The goal is readable organization.

---

# 3. Movement techniques as a threat dial

The most portable doctrinal movement model is:

| Technique | Trigger | Trade-off | Game behavior |
|---|---|---|---|
| traveling | contact unlikely; speed needed | fastest, least secure | brisk patrol, tighter spacing, normal scanning |
| traveling overwatch | contact possible | slower, more security | wider spacing, increased scanning, lead/trail separation |
| bounding overwatch | contact expected | slowest, most secure | one element moves while the other observes/covers |

## Important distinction

Bounding overwatch is primarily a pre-contact movement technique. Once contact begins, the related concept becomes fire and movement:

- one element suppresses or protects;
- another element moves.

## Why this matters in games

Movement posture is a player-readable threat signal.

A player should be able to infer:

- relaxed patrol: probably unaware;
- cautious patrol: suspicious or alert;
- bounding movement: they expect contact or are hunting.

This creates stealth and ambush depth without requiring UI markers.

## Implementation recommendation

Represent movement posture explicitly on the squad blackboard:

```lua
movementPosture = "traveling" | "travelingOverwatch" | "boundingOverwatch"
```

Posture should influence:

- movement speed;
- spacing;
- scan frequency;
- pause frequency;
- weapon posture;
- barks/animation;
- formation width;
- mover/overwatch allocation.

---

# 4. Patrols as security systems

Real patrol behavior is not simply “walk waypoints forever.”

A plausible patrol loop includes:

```text
move
→ scan
→ temporary halt
→ investigate anomalies
→ cross exposed area cautiously
→ regroup
→ continue, abort, or report
```

## Useful patrol behaviors

- periodic scan pauses;
- outward-facing halt posture;
- leader checking terrain/route;
- members covering different sectors;
- cautious crossing of exposed lanes;
- rally-point awareness;
- post-contact heightened patrol.

## Tactical annotations

Maps can support this with lightweight annotations:

- `DangerArea` / exposed crossing;
- `CoverPoint`;
- `ConcealmentVolume`;
- `ObservationPoint`;
- `RallyPoint`;
- `CasualtyCollectionPoint`;
- `SearchObjective`.

These do not need to be perfect handcrafted marks. They can be generated or validated from terrain and cover data.

---

# 5. Observation, scanning, stealth, noise, light, and concealment

## Multi-channel detection

Detection should not be a single binary visual cone.

Useful channels include:

- visual exposure;
- movement speed and silhouette;
- facing/scan sector;
- sound;
- active light;
- time in view;
- camouflage/familiarity;
- alertness posture.

## Scanning abstraction

A practical doctrine-inspired scan hierarchy is:

1. rapid scan — broad check for obvious anomalies;
2. slow scan — methodical examination;
3. detailed search — focused scrutiny of suspicious areas.

In game terms:

- relaxed patrols use broad low-rate scans;
- suspicious units scan more deliberately;
- search teams concentrate attention on plausible areas;
- elites maintain better sector discipline.

## Cover versus concealment

These should remain distinct:

- **cover** protects against fire;
- **concealment** protects against observation.

Examples:

- dense foliage may conceal but not stop projectiles;
- rock may both conceal and protect;
- thin wood may visually obscure but offer unreliable protection.

This distinction is already important to Galactic Force's vegetation and cover work and should remain explicit.

---

# 6. Contact reaction, communication, suppression, and maneuver

## Contact response loop

A useful AI loop is:

```text
patrol/investigate
→ contact reaction
→ locate/report/assess
→ choose one:
   - hold and engage
   - maneuver
   - avoid/continue mission
   - break contact/withdraw
→ execute
→ consolidate/reorganize
→ search/resume/withdraw
```

## Drill versus judgment

The first seconds of contact should be partially automatic:

- drop to cover or reduce exposure;
- face approximate threat;
- report contact;
- avoid bunching;
- establish local security.

Then leadership should decide:

- hold;
- maneuver;
- withdraw;
- avoid;
- reinforce;
- search.

This produces a more believable response than instant full aggression.

## Reporting

Reports should be imperfect and structured around observable facts:

- approximate number;
- activity;
- location;
- direction of movement;
- time observed;
- equipment/type if confidently identified.

The important game abstraction is not the exact report format. It is that information has:

- a source;
- a timestamp;
- uncertainty;
- propagation delay;
- degradation over time.

## Suppression and fixing

These should be separate states:

- `Suppressed` — reduced willingness to peek, degraded aim/scan/reaction, reluctance to leave cover;
- `Fixed` — movement is effectively denied because crossing exposure is judged unacceptable.

Suppression should:

- build from credible fire and near misses;
- be reduced by hard cover;
- decay when fire stops;
- create temporary tactical windows;
- avoid becoming an infinite stunlock.

---

# 7. Casualty response, accountability, and reorganization

Casualty response should be systemic, not suicidal.

A believable abstraction is:

```text
casualty occurs
→ maintain security
→ identify casualty location
→ decide whether recovery is safe
→ protect/move casualty
→ abstract treatment/stabilization
→ account for personnel
→ redistribute roles
→ continue or withdraw
```

## Leader loss

Leader loss should matter without causing permanent collapse.

Recommended sequence:

1. temporary coordination disruption;
2. delayed orders/reports;
3. successor assumes control;
4. elite units recover faster;
5. conventional units may become conservative or confused longer.

This makes commander-sniping meaningful but not a permanent win button.

## Post-contact reorganization

After contact, squads should not instantly reset.

A plausible sequence is:

- hold security;
- account for members;
- respond to casualties;
- report status;
- redistribute roles;
- search/mark area;
- resume in heightened posture or withdraw.

This creates continuity and makes fights feel consequential.

---

# 8. Searching, clearing, investigating, and post-contact behavior

## Investigation restraint

A realistic squad does not send every member to the same noise.

Better:

- squad halts or adopts security;
- one small element investigates;
- remaining members observe likely approaches;
- results return to the squad blackboard.

This creates both realism and player counterplay.

## Search memory

Areas can have simple persistent states:

- unknown;
- suspicious;
- cleared;
- searched;
- re-entered/compromised.

This avoids the feeling that enemies either know everything or forget everything instantly.

## Post-contact behavior

Enemies should remain altered after combat:

- more cautious patrol posture;
- increased scan pauses;
- tighter spacing or deliberate dispersion;
- casualty-site investigation;
- withdrawal to stronger positions if badly hurt.

---

# 9. Leadership, initiative, and mission command

Real command is better represented as intent plus constraints than step-by-step scripts.

A game-friendly squad intent object might look like:

```lua
SquadIntent = {
    objective = "PatrolValley",
    priority = "AvoidDetection", -- or Engage, Search, Reinforce, Withdraw
    constraints = { "StayInRegion", "ProtectRelay" },
    riskTolerance = 0.35,
    abortCriteria = { "HeavyCasualties", "Compromised", "ObjectiveComplete" },
    rallyPoint = "RP_North",
}
```

This is a game structure, not a real command format.

## Disciplined initiative

Initiative should mean bounded local adaptation:

- a team chooses better cover;
- a squad investigates a credible report;
- a leader withdraws when losses are too high;
- a flanker abandons a lane if it becomes exposed.

It should not mean random disobedience.

## Elite adaptation

Elite units should recognize common player patterns faster:

- repeated sniping from one position;
- baiting investigation;
- flanking behavior;
- use of foliage concealment;
- avoidance of patrol routes.

They should adapt visibly, not perfectly.

---

# 10. Conventional, elite, and special-operations distinctions

## Important caveat

“Elite light infantry” and “special operations forces” are not clean universal categories. Some forces overlap both. For game design, the useful distinction is behavioral rather than legal.

## Game-feel comparison

| Dimension | Conventional infantry | Elite light infantry / Ranger-like | SOF-like specialists |
|---|---|---|---|
| encounter mass | fire team/squad | squad/platoon-like discipline | very small teams |
| primary feel | organized mutual support | crisp, fast, rehearsed infantry | quiet, observant, autonomous specialists |
| formation discipline | good but variable | consistent, rapid recovery | terrain-sensitive and often dispersed |
| contact response | cover/report/assess | faster clean transitions | longer observation then decisive action |
| communications | audible explicit chatter | short clear reports | sparse gestures/preplanned cues |
| stealth | mission-dependent | strong before contact | core attribute |
| casualty response | organized but disruptive | rehearsed and fast | redundant, adaptive |
| best tuning | baseline discipline | lower latency, better coordination | better perception, autonomy, uncertainty handling |

## Key design rule

Do not make elites merely:

- faster;
- tankier;
- more accurate.

Make them:

- quieter;
- better coordinated;
- harder to surprise;
- faster to reorganize;
- more selective in commitment;
- more capable of withdrawal and adaptation.

---

# 11. High-value transfers into Galactic Force

## Very high value

1. squad/team hierarchy;
2. soft formations;
3. movement-posture model;
4. alternating mover/overwatch behavior;
5. contact drill then leader judgment;
6. suppression as behavior degradation;
7. security-first casualty response;
8. rally points and regrouping;
9. post-contact reorganization;
10. noise/light/movement signature model.

## Transfer symbolically

- structured reports;
- mission command;
- clearing/search procedures;
- communication latency;
- human error;
- target discrimination.

## Avoid direct transfer

- exact real distances or firing procedures;
- real-world breach/assault choreography;
- realistic medical complexity;
- full administrative reporting;
- perfect lethality;
- speculative or classified tactics.

---

# 12. Doctrine-profile idea

A single shared AI system can represent conventional, elite, and specialist enemies through doctrine profiles:

```lua
DoctrineProfile = {
    reactionDelayMult = 1.0,
    scanQuality = 0.6,
    commsLatency = 1.2,
    spacingDiscipline = 0.7,
    suppressionResistance = 0.5,
    initiativeRadius = 0.4,
    casualtyResponsePriority = 0.6,
    noiseSignatureMult = 1.0,
    formationRecoverySpeed = 0.8,
}
```

This is preferable to building separate hard-coded AI for every enemy type.

---

# 13. Bottom line

The strongest special-forces lesson is:

> realism comes from disciplined information flow and adaptation under uncertainty, not superhuman lethality.

For Galactic Force, the highest-value realism package is:

1. soft formations with interlocking scan sectors;
2. movement posture based on perceived threat;
3. alternating mover/overwatch behavior;
4. contact reaction → assess → choose action;
5. suppression as a decaying behavior state;
6. mission-dependent engage/avoid/withdraw logic;
7. security-first casualty response;
8. post-contact consolidation and heightened patrol;
9. intent-constrained initiative;
10. enemy quality tiers expressed through coordination and judgment rather than health inflation.
