# Files

- [Battlefield planning: pure-data world layout](battlefield-planning.md)
- [Client runtime: input, camera, HUD](client-runtime.md)
- [Combat: hitscan, damage, downing](combat.md)
- [Enemy AI: perception, squads, navigation](enemy-ai.md)
- [Extraction, rewards and settlement](extraction-and-settlement.md) - The end-of-mission contract — strict-majority extraction votes, validated landing zones, committed boarding, shared salvage, reward computation, and durable settlement before any return teleport.
- [Galactic war: strategic layer](galactic-war.md)
- [Mission lifecycle: contract, world, objective, extraction](mission-lifecycle.md)
- [Operation generation and the objective DAG](operation-generation.md) - OperationService as the orchestration layer — versioned operation manifests, dependency-gated objectives with explicit states, idempotent completion events, and the family generators that shape distinct mission structures.
- [Presentation: animation, VFX and audio](presentation.md)
- [Profiles, economy and progression](progression-economy.md) - Persistent player state and every path that mutates it — profile schema and memory fallback, the transaction gateway, armory ownership, augments, caches, requisitions, and the monetization receipt boundary.
- [Station hub, squads and matchmaking](station-and-squads.md) - The lobby half of the game — station geometry and spawn contract, pods as the deploy front door, squad caps and join refusals, local-first matchmaking, and cross-server dispatch beacons.
- [UI system: tokens, components, menu shell](ui-system.md)
- [Procedural world generation and terrain writing](world-generation.md) - How a seed becomes terrain — foundation selection and validation, the compressed heightfield format, adaptive voxel writing, biome and vegetation coupling, the offline bake tool, and the readiness gate.
