<!-- source: DeepWiki mcp.deepwiki.com · repo isaac-sim/IsaacLab · page 4 Physics Backends · fetched 2026-11-13 -->

# Physics Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_static/concepts/backend-architecture-dark.svg](docs/source/_static/concepts/backend-architecture-dark.svg)
- [docs/source/_static/concepts/backend-architecture-light.svg](docs/source/_static/concepts/backend-architecture-light.svg)
- [docs/source/concepts/backends_and_presets.rst](docs/source/concepts/backends_and_presets.rst)
- [docs/source/overview/core-concepts/multi_backend_architecture.rst](docs/source/overview/core-concepts/multi_backend_architecture.rst)
- [skills/user/migrate-2x-to-3x/supplemental-checks.md](skills/user/migrate-2x-to-3x/supplemental-checks.md)
- [skills/user/migrate-from-isaac-gym/SKILL.md](skills/user/migrate-from-isaac-gym/SKILL.md)
- [skills/user/select-backends/SKILL.md](skills/user/select-backends/SKILL.md)

</details>



This page provides an overview of the pluggable physics backends supported in Isaac Lab, how backend selections are resolved via configuration presets, and how backend-agnostic scene APIs map to underlying simulation engines. For detailed technical information, configuration references, and solver-specific guides, refer to the child pages linked below.

## Selecting a Physics Backend

Isaac Lab uses a decoupled, pluggable architecture where environment definitions, assets, and sensors interact through unified base classes while simulation execution is delegated to a selected backend engine [docs/source/concepts/backends_and_presets.rst:12-42](). Users select physics backends at configuration or runtime via command-line arguments like `physics=newton_mjwarp` or `physics=isaacsim_physx` [docs/source/concepts/backends_and_presets.rst:20-24]().

The following diagram maps natural language backend names to concrete code entities responsible for instantiation and lifecycle management:

```mermaid
graph TD
    sub5["Code Entity Space"]
    sub6["Natural Language Space"]
    
    NL1["Isaac Sim PhysX Preset"] --> CE1["isaaclab_physx.sim.schemas.PhysxCfg"]
    NL2["Newton MJWarp Preset"] --> CE2["isaaclab_newton.sim.schemas.NewtonCfg"]
    NL3["OVPhysX Preset"] --> CE3["isaaclab_ov.sim.schemas.OvPhysxCfg"]
    
    CE1 --> CE4["SimulationContext.get_or_create_backend('PhysxManager')"]
    CE2 --> CE5["SimulationContext.get_or_create_backend('NewtonManager')"]
    CE3 --> CE6["SimulationContext.get_or_create_backend('OVPhysxManager')"]
    
    CE4 --> CE7["isaaclab_physx.backend.PhysxManager"]
    CE5 --> CE8["isaaclab_newton.backend.NewtonManager"]
    CE6 --> CE9["isaaclab_ov.backend.OVPhysxManager"]
```
*Figure 1: Mapping physics presets to backend manager code entities.*

Sources: [docs/source/concepts/backends_and_presets.rst:20-42](), [skills/user/select-backends/SKILL.md:10-34]()

## PhysX and OVPhysX Backends

The PhysX backend integrates NVIDIA PhysX via Isaac Sim, providing robust rigid-body dynamics, GPU-accelerated collision detection, and tight synchronization with Omniverse Fabric [docs/source/overview/core-concepts/physical-backends/physx/supported-features.rst](). The `isaaclab_ov` extension provides an alternative `OVPhysX` manager for fully kit-less or specialized headless workflows.

For details on `PhysxManager` and `OVPhysXManager` lifecycles, Fabric synchronization, configuration parameters, and direct API access, see [PhysX and OVPhysX Backends](#4.1).

The following diagram illustrates how abstract asset factories resolve to backend-specific implementations:

```mermaid
graph TD
    sub7["Code Entity Space"]
    sub8["Natural Language Space"]
    
    NL4["User Articulation Config"] --> CE10["isaaclab.assets.Articulation"]
    CE10 --> CE11["FactoryBase.__new__()"]
    CE11 -- "physics='physx'" --> CE12["isaaclab_physx.assets.articulation.PhysxArticulation"]
    CE11 -- "physics='newton'" --> CE13["isaaclab_newton.assets.articulation.NewtonArticulation"]
    CE11 -- "physics='ovphysx'" --> CE14["isaaclab_ov.assets.articulation.OVPhysxArticulation"]
    
    CE12 --> CE15["PhysxSceneDataBackend"]
    CE13 --> CE16["NewtonSceneDataBackend"]
    CE14 --> CE17["OVPhysxSceneDataBackend"]
```
*Figure 2: Asset factory resolution across physical backends.*

Sources: [docs/source/_static/concepts/backend-architecture-dark.svg:1-83](), [skills/user/select-backends/SKILL.md:10-34]()

## Newton Physics Backend

The Newton physics backend (`isaaclab_newton`) offers a modular suite of high-performance solvers including MJWarp (MuJoCo Warp), XPBD, VBD, Featherstone, Kamino, and MPM [docs/source/concepts/physics-backends/newton.rst](). It supports CUDA graph capture, rigid and articulated joint formulations, and strict determinism.

For a comprehensive breakdown of `NewtonManager`, solver configurations, collision pipelines, and asset preparation requirements for Newton, see [Newton Physics Backend](#4.2).

Sources: [docs/source/concepts/physics-backends/newton.rst](), [skills/user/select-backends/SKILL.md:10-34]()

## Deformables, MPM and Coupled Solvers

Isaac Lab supports soft bodies, cloth, cables, and implicit Material Point Method (MPM) simulations across supported backends. Additionally, the `isaaclab_contrib` extension implements multi-solver coupling systems (such as proxy and ADMM couplers) for complex multi-physics interaction tasks.

For detailed documentation on deformable assets, implicit MPM solvers, and solver coupling frameworks, see [Deformables, MPM and Coupled Solvers](#4.3).

Sources: [docs/source/api/lab_contrib/isaaclab_contrib.coupling.rst]()

## Sim-to-Sim Policy Transfer and Solver Differences

Policies trained in one physics backend (such as PhysX) can be deployed or fine-tuned in another backend (such as Newton). Achieving successful transfer requires accounting for joint ordering conventions, constraint solver tolerances, contact model dynamics, and inertia representation differences.

For guidance on policy transfer strategies, joint mapping conventions, and behavioral mitigation techniques, see [Sim-to-Sim Policy Transfer and Solver Differences](#4.4).

Sources: [docs/source/how-to/transfer_policies_between_physx_and_newton.rst:21-111]()

---

