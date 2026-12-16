<!-- source: DeepWiki mcp.deepwiki.com · repo openai/neural-mmo · page 1 Neural MMO Overview · fetched 2026-11-13 -->

# Neural MMO Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a high-level introduction to Neural MMO, a massively multi-agent research platform designed for training and evaluating intelligent agents in complex environments. It covers the system's purpose, overall architecture, and key components that enable multi-agent AI research.

For detailed information about running simulations and getting started, see [Getting Started](#2). For implementation details of specific subsystems, see [Core Architecture](#3), [Entity System](#4), [Action System](#5), and [AI and Research Framework](#7).

## What is Neural MMO?

Neural MMO is a research platform that simulates massively multiplayer online role-playing game (MMORPG) environments to study multi-agent AI behavior. The system is designed as a proxy for real-world complexity, providing a persistent world where hundreds of agents can interact simultaneously through resource competition, combat, and economic systems.

The platform addresses the challenge of creating "agents that scale to their environment" and "environments that scale to the real world" by providing:

- **Persistent multi-agent environments** supporting 100+ concurrent agents
- **Complex interaction mechanics** including combat, resource gathering, and item trading  
- **Emergent behavior opportunities** through open-ended gameplay and agent interactions
- **Scalable research infrastructure** with dual API design for different research needs

*Sources: [README.md:19-20](), [README.md:57-61]()*

## System Architecture

Neural MMO follows a modular architecture organized into four main modules that separate engineering concerns from research functionality:

### High-Level Module Structure

```mermaid
graph TB
    subgraph "Research Components"
        Trinity["Trinity<br/>Native Research API<br/>forge/trinity/"]
        Ethyr["Ethyr<br/>Neural Network Tools<br/>forge/ethyr/"]
    end
    
    subgraph "Engineering Components"  
        Blade["Blade<br/>Core Simulation Engine<br/>forge/blade/"]
        Embyr["Embyr<br/>Web-based Renderer<br/>forge/embyr/"]
    end
    
    subgraph "Entry Points"
        Forge["Forge.py<br/>Main Orchestrator"]
        Smith["smith<br/>Environment Factory<br/>forge/trinity/smith.py"]
    end
    
    Forge --> Trinity
    Forge --> Blade
    Trinity --> Smith
    Smith --> Blade
    Trinity --> Ethyr
    Blade --> Embyr
```

*Sources: [README.md:50-56](), [README.md:63-65](), [README.md:102-105]()*

### Core Simulation Architecture

```mermaid
graph TB
    subgraph "forge/blade/core"
        Config["Config<br/>config.py<br/>Game Parameters"]
        Env["Env<br/>env.py<br/>Environment State Manager"]
        Realm["Realm<br/>realm.py<br/>Simulation Orchestrator"]
        Map["Map<br/>map.py<br/>Tile-based World"]
        Tile["Tile<br/>tile.py<br/>Individual Grid Cells"]
    end
    
    subgraph "forge/blade/entity"
        Entity["Entity<br/>Base Agent Class"]
        Player["Player<br/>player.py<br/>Controllable Agents"]
        NPC["NPC<br/>npc/npc.py<br/>Scripted Agents"]
    end
    
    subgraph "forge/blade/action"
        ActionTree["ActionTree<br/>action/tree.py<br/>Action Hierarchy"]
        ActionV2["ActionV2<br/>action/v2.py<br/>Action Implementations"]
    end
    
    Config --> Env
    Env --> Realm
    Realm --> Map
    Map --> Tile
    
    Realm --> Entity
    Entity --> Player
    Entity --> NPC
    
    Player --> ActionTree
    NPC --> ActionTree
    ActionTree --> ActionV2
```

*Sources: [README.md:161-181](), [README.md:166-172]()*

## Core Modules

### Blade: Simulation Engine

Blade (`forge/blade/`) contains the core simulation engine comprising approximately 2,000 lines of code. It implements the persistent world simulation, entity management, and game mechanics:

| Component | File Path | Purpose |
|-----------|-----------|---------|
| **Config** | `forge/blade/core/config.py` | Game parameters, entity stats, spawn locations |
| **Environment** | `forge/blade/core/env.py` | Full game state wrapper, market systems |
| **Realm** | `forge/blade/core/realm.py` | Game loop orchestration, entity updates |
| **Map/Tile** | `forge/blade/core/map.py`, `forge/blade/core/tile.py` | Tile-based world representation |
| **Entities** | `forge/blade/entity/` | Player and NPC agent implementations |
| **Actions** | `forge/blade/action/` | Movement, combat, and interaction systems |
| **Items** | `forge/blade/item/` | Equipment, consumables, economic items |

*Sources: [README.md:161-181]()*

### Trinity: Research API

Trinity (`forge/trinity/`) provides the native research API with approximately 350 lines of code. It implements a three-tier architecture for distributed AI research:

- **Pantheon** (`forge/trinity/pantheon.py`): Cluster-level coordination, gradient aggregation, optimization
- **God** (`forge/trinity/god.py`): Server-level management, entity spawning, population control  
- **Sword** (`forge/trinity/sword.py`): Agent-level execution, neural network inference, rollout collection

*Sources: [README.md:63-72](), [README.md:143-149]()*

### Ethyr: Neural Network Tools

Ethyr (`forge/ethyr/`) contains research utilities and neural network components with approximately 250 lines of code:

- **Rollout Management** (`forge/ethyr/rollouts.py`): Experience collection and aggregation
- **Stimulus Processing** (`forge/ethyr/stim.py`): Observation preprocessing from game state
- **PyTorch Integration** (`forge/ethyr/torch/`): Framework-specific optimization, loss computation, and utilities

*Sources: [README.md:99-100](), [README.md:151-159]()*

### Embyr: Visualization

Embyr (`forge/embyr/`) provides web-based rendering through an independent THREE.js client. It enables real-time visualization of agent behavior and world state for debugging and analysis purposes.

*Sources: [README.md:104-105](), [README.md:182]()*

## Dual API Design

Neural MMO supports two distinct APIs to accommodate different research needs:

### Native API (Trinity)

The native API provides direct integration with the Trinity research framework:

```python
from forge.trinity import smith, Trinity, Pantheon, God, Sword
trinity = Trinity(Pantheon, God, Sword)
envs = smith.Native(config, args, trinity)
envs.run()
```

This approach minimizes inter-process communication overhead and provides 10-1000x better performance than traditional VecEnv approaches for multi-agent scenarios.

*Sources: [README.md:66-72]()*

### VecEnv API (Gym Compatible)

The VecEnv API provides compatibility with standard reinforcement learning frameworks:

```python
from forge.trinity import smith
envs = smith.VecEnv(config, args, step_function)
obs = envs.reset()
actions = your_algorithm_here(obs)
obs, rewards, dones, infos = envs.step(actions)
```

This interface supports external decision-making systems and integrates with existing RL libraries while handling variable agent populations.

*Sources: [README.md:74-90]()*

## Research Platform Features

Neural MMO is specifically designed to support AI research through several key capabilities:

### Multi-Agent Scale
- Supports 100+ concurrent agents in persistent environments
- Handles dynamic agent populations (agents spawn and die during simulation)
- Enables emergent behavior through large-scale interactions

### Configurable Complexity
- Multiple environment configurations (Law vs Chaos modes)
- Adjustable combat mechanics, resource scarcity, and economic systems
- Scalable difficulty as agent capabilities improve

### Analysis Tools
- Built-in experiment management and data collection
- Visualization tools for agent behavior analysis (`figures.py`)
- Tournament systems for cross-validation of approaches

*Sources: [README.md:107-141]()*

The platform represents a significant step toward environments that can scale to real-world complexity while remaining computationally tractable for AI research. Its modular design allows researchers to focus on agent development while providing a robust simulation foundation.

---

