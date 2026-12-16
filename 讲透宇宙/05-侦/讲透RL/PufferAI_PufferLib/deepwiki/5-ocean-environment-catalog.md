<!-- source: DeepWiki mcp.deepwiki.com · repo PufferAI/PufferLib · page 5 Ocean Environment Catalog · fetched 2026-11-13 -->

# Ocean Environment Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ocean/ants/ants.h](ocean/ants/ants.h)
- [ocean/asteroids/asteroids.cu](ocean/asteroids/asteroids.cu)
- [ocean/asteroids/asteroids.h](ocean/asteroids/asteroids.h)
- [ocean/backgammon/backgammon.h](ocean/backgammon/backgammon.h)
- [ocean/bat/bat.h](ocean/bat/bat.h)
- [ocean/boids/boids.h](ocean/boids/boids.h)
- [ocean/boss_fight/boss_fight.h](ocean/boss_fight/boss_fight.h)
- [ocean/enduro/enduro.h](ocean/enduro/enduro.h)
- [ocean/pacman/pacman.h](ocean/pacman/pacman.h)
- [ocean/tetris/tetris.h](ocean/tetris/tetris.h)
- [ocean/trash_pickup/trash_pickup.h](ocean/trash_pickup/trash_pickup.h)
- [ocean/tripletriad/tripletriad.h](ocean/tripletriad/tripletriad.h)

</details>



## Purpose and Scope

The Ocean environment catalog encompasses approximately 90 high-performance reinforcement learning environments implemented in pure C and CUDA. Located under `ocean/`, these environments provide extreme throughput by executing core simulation loops natively on CPU threads or GPU devices, communicating zero-copy observation and action buffers directly with the PufferLib training stack.

This page serves as a high-level catalog overview, grouping the environments into six primary domains. For detailed technical breakdowns of specific suites, refer to the child pages linked below.

**Sources**: [ocean/tetris/tetris.h:1-20](), [ocean/asteroids/asteroids.h:1-25]()

---

## Domain Groupings Overview

The catalog is organized into functional domains, ranging from faithful game ports and physics engines to arcade classics and massive multi-agent simulations.

```mermaid
graph TB
  subgraph "Natural Language Space"
    OSRS["OSRS Combat Suite"]
    Ports["Large Game Ports"]
    Physics["Physics & Robotics"]
    Board["Board & Strategy Games"]
    Arcade["Arcade & Classic Games"]
    MultiAgent["Multi-Agent Sims"]
  end
  subgraph "Code Entity Space"
    OSRSCode["ocean/osrs/osrs_encounter.h"]
    PortsCode["ocean/craftax/craft_world.h"]
    PhysicsCode["ocean/drone/drone.h"]
    BoardCode["ocean/tripletriad/tripletriad.h"]
    ArcadeCode["ocean/asteroids/asteroids.h"]
    MultiCode["ocean/trash_pickup/trash_pickup.h"]
  end
  OSRS --> OSRSCode
  Ports --> PortsCode
  Physics --> PhysicsCode
  Board --> BoardCode
  Arcade --> ArcadeCode
  MultiAgent --> MultiCode
```

**Sources**: [ocean/asteroids/asteroids.h:1-15](), [ocean/tripletriad/tripletriad.h:1-10](), [ocean/trash_pickup/trash_pickup.h:1-10]()

### OSRS Environment Suite (#5.1)
The OSRS suite models tick-accurate Old School RuneScape combat encounters, featuring shared core mechanics (pathfinding, collision, prayer logic, and combat math) across multiple challenging boss fights and a full 3D Raylib visualizer. For details, see [OSRS Environment Suite](#5.1).

**Sources**: [ocean/boss_fight/boss_fight.h:1-20]()

### Large Game Ports: Craftax and NetHack (#5.2)
Faithful, highly optimized C ports of complex procedural survival games. Craftax features full world generation and parity testing against JAX implementations, while NetHack delivers fast-nle integration with factored action spaces and action masking. For details, see [Large Game Ports: Craftax and NetHack](#5.2).

**Sources**: [ocean/tetris/tetris.h:1-15]()

### Physics, Robotics and Control Environments (#5.3)
Continuous-control benchmarks featuring SIMD-accelerated drone simulation (hover, racing, and formation tasks), CUDA-backed robotic arms (`robot_arm`), docking, double pendulum, cartpole, and environmental systems (`wef`, `terraform`). For details, see [Physics, Robotics and Control Environments](#5.3).

**Sources**: [ocean/bat/bat.h:1-20]()

### Board, Puzzle and Strategy Games (#5.4)
Two-player and combinatorial puzzle environments, including Chess, Go, Hex, Connect4, Backgammon (`ocean/backgammon/backgammon.h:1-25`), Triple Triad (`ocean/tripletriad/tripletriad.h:1-15`), 2048, Tetris (`ocean/tetris/tetris.h:1-35`), Dr. Mario, Boxoban, and LightsOut. For details, see [Board, Puzzle and Strategy Games](#5.4).

**Sources**: [ocean/backgammon/backgammon.h:1-25](), [ocean/tripletriad/tripletriad.h:1-15](), [ocean/tetris/tetris.h:1-35]()

### Arcade and Classic Games (#5.5)
Lightweight, ultra-fast classic arcade benchmarks used for rapid algorithm iteration, including Breakout, Pong, Snake, Freeway, Enduro (`ocean/enduro/enduro.h:1-20`), Pacman (`ocean/pacman/pacman.h:1-15`), Asteroids (`ocean/asteroids/asteroids.h:1-25`), and Blastar. For details, see [Arcade and Classic Games](#5.5).

**Sources**: [ocean/asteroids/asteroids.h:1-25](), [ocean/pacman/pacman.h:1-15](), [ocean/enduro/enduro.h:1-20]()

### Multi-Agent and Simulation Environments (#5.6)
Large-scale multi-agent worlds and competitive scenarios, such as Admiral naval combat, Robocode bot ladders, MOBA, NMMO3, Waymo-derived driving (`drive`), Impulse Wars, RWare, Trash Pickup (`ocean/trash_pickup/trash_pickup.h:1-25`), Boids (`ocean/boids/boids.h:1-30`), and Ants (`ocean/ants/ants.h:1-20`). For details, see [Multi-Agent and Simulation Environments](#5.6).

**Sources**: [ocean/trash_pickup/trash_pickup.h:1-25](), [ocean/boids/boids.h:1-30](), [ocean/ants/ants.h:1-20]()

---

## Environment Execution Lifecycle

All environments in the catalog adhere to a standardized execution contract (`pufferenv.h`), mapping high-level simulator lifecycle events directly to C functions.

Diagram: Environment API Lifecycle
```mermaid
graph TB
  subgraph "Natural Lifecycle"
    Init["Initialize Environment"]
    Reset["Reset State & RNG"]
    Step["Execute Simulation Tick"]
    Render["Raylib GUI Display"]
  end
  subgraph "Code Entity Space"
    InitFn["init() / puf_init()<br/>ocean/tetris/tetris.h:124"]
    ResetFn["puf_reset()<br/>ocean/boids/boids.h:120"]
    StepFn["puf_step()<br/>ocean/boids/boids.h:128"]
    RenderFn["puf_render()<br/>ocean/asteroids/asteroids.h:1-50"]
  end
  Init --> InitFn
  Reset --> ResetFn
  Step --> StepFn
  Render --> RenderFn
```

**Sources**: [ocean/tetris/tetris.h:124-141](), [ocean/boids/boids.h:120-128]()

---

