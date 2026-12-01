# Files

- [Remote contract and network input defense](remote-contract.md) - The single shared remote registry, its contract version, idempotent server-side creation, and the NetGuard throttle/validation layer that guards expensive client requests.
- [Repository layout and source-of-truth rules](repository-layout.md) - What each top-level directory is for, which artifacts are generated, and which copy of the game is authoritative when the mirror, staging directory, and generated data disagree.
- [Runtime topology and boot sequence](runtime-topology.md) - How a Galactic Force server comes up in either place role, which invariants the boot enforces, how services are started and isolated, and why workspace attributes are the cross-VM truth channel.
- [Shared configuration and the data contract](shared-config.md) - How ReplicatedStorage.GF.Shared turns balance, rosters and mission structure into typed data modules with stable ids, plus the validation layers that catch drift at boot.
