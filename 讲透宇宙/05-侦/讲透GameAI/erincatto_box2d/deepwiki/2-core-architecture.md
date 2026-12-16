<!-- source: DeepWiki mcp.deepwiki.com · repo erincatto/box2d · page 2 Core Architecture · fetched 2026-11-12 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/core.c
- src/physics_world.c
- src/solver.c

</details>



## Purpose and Scope

This document provides a high-level overview of Box2D's core architecture, explaining how fundamental subsystems are organized and how simulation flows through the engine. For detailed technical information, refer to the child pages covering world management, the simulation pipeline, bodies, joints, contacts, the solver, and solver sets.

- [World Management](#2.1) — Document `b2World` structure, creation/destruction, configuration, spatial queries, snapshot/restore, and recording entry points.
- [Simulation Pipeline](#2.2) — Detail the multi-stage step process: integration, constraint solving, position correction, sub-stepping, and the `b2Profile` timing system.
- [Bodies and Shapes](#2.3) — Explain `b2Body` and `b2Shape`, body types, shape attachment, mass data, and the split `b2Body`/`b2BodySim`/`b2BodyState` architecture.
- [Joints and Constraints](#2.4) — Document joint types, motors, springs, limits, and `b2JointSim` solver architecture.
- [Contact System](#2.5) — Explain contact creation and management, manifold generation, contact lifecycle, sensors, and the pre-solve callback.
- [Solver Architecture](#2.6) — Detail the constraint solver: solver stages, body states, iterative solving, warm starting, SIMD wide contact solving, and the soft step design.
- [Solver Sets and Islands](#2.7) — Explain solver sets (awake, sleeping, static, disabled), island management, and sleep/wake transitions.

Sources: [src/physics_world.c:144-216](), [src/core.c:35-108]()

## Core Architectural Principles

Box2D is designed around data-oriented layout, determinism, and encapsulation:
- **Data-Oriented Design**: Entity metadata is separated from contiguous simulation arrays to optimize cache performance and parallel execution [src/physics_world.c:186-216]().
- **Deterministic Simulation**: Execution order and platform considerations aim for cross-platform consistency, monitored by configuration checks like `b2IsDenormalFlushEnabled()` [src/physics_world.c:157-160]().
- **ID-Based API**: Opaque handles prevent dangling pointers and allow internal memory layout changes [src/physics_world.c:58-65]().

Sources: [src/physics_world.c:58-65](), [src/physics_world.c:144-216]()

Diagram: Core Architecture Overview
```mermaid
graph TB
    subgraph "World Management"
        World["b2World"]
    end
    subgraph "Simulation Pipeline"
        Integrate["b2IntegrateVelocitiesTask"]
        Positions["b2IntegratePositionsTask"]
    end
    World --> Integrate
    Integrate --> Positions
```
Sources: [src/physics_world.c:144-216](), [src/solver.c:40-136]()

---

## 2.1. World Management

The `b2World` structure acts as the central coordinator for the entire physics simulation, managing memory allocation pools, broad-phase spatial structures, and scheduling tasks [src/physics_world.c:144-216](). Creation and destruction functions like `b2CreateWorld()` validate definition parameters (`b2WorldDef`) and initialize thread worker contexts [src/physics_world.c:101-156]().

For details, see [World Management](#2.1).

Sources: [src/physics_world.c:101-216]()

---

## 2.2. Simulation Pipeline

The simulation pipeline drives the engine state forward through discrete steps. It handles velocity integration, constraint solving phases across constraint graph colors, position correction, and continuous collision handling via tasks like `b2IntegrateVelocitiesTask()` and `b2IntegratePositionsTask()` [src/solver.c:40-136]().

For details, see [Simulation Pipeline](#2.2).

Sources: [src/solver.c:40-136]()

---

## 2.3. Bodies and Shapes

Bodies and shapes divide entity representation from simulation states. The architecture employs a split layout where stable handles (`b2Body`) point to engine-managed simulation records (`b2BodySim`) and velocity states (`b2BodyState`) [src/physics_world.c:190-216]().

For details, see [Bodies and Shapes](#2.3).

Sources: [src/physics_world.c:190-216]()

---

## 2.4. Joints and Constraints

Joints connect bodies and enforce relative motion limitations using spring-damper models, limits, and motors. The solver evaluates these via `b2JointSim` configurations embedded in solver sets.

For details, see [Joints and Constraints](#2.4).

Sources: [src/physics_world.c:144-216]()

---

## 2.5. Contact System

The contact system detects overlaps, manages contact manifolds, tracks object lifecycles, handles sensors via broad-phase callbacks like `b2ContinuousQueryCallback()`, and drives pre-solve callbacks [src/solver.c:156-221]().

For details, see [Contact System](#2.5).

Sources: [src/solver.c:156-221]()

---

## 2.6. Solver Architecture

The constraint solver coordinates multi-stage iterative solving, warm starting, and SIMD-accelerated contact calculations over `b2BodyState` arrays [src/solver.c:40-136](). Soft step design parameters govern the spring-like relaxation behavior of constraints.

For details, see [Solver Architecture](#2.6).

Sources: [src/solver.c:40-136]()

---

## 2.7. Solver Sets and Islands

To maximize efficiency, bodies and constraints are grouped into `b2SolverSet` arrays (awake, static, disabled, and sleeping sets) [src/physics_world.c:186-216](). Island management handles sleep and wake transitions dynamically.

For details, see [Solver Sets and Islands](#2.7).

Sources: [src/physics_world.c:186-216]()

---

