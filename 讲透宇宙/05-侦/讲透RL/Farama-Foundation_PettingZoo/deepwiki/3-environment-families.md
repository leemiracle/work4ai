<!-- source: DeepWiki mcp.deepwiki.com · repo Farama-Foundation/PettingZoo · page 3 Environment Families · fetched 2026-11-13 -->

# Environment Families

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content/environment_tests.md](docs/content/environment_tests.md)
- [docs/environments/atari.md](docs/environments/atari.md)
- [docs/environments/butterfly.md](docs/environments/butterfly.md)
- [docs/environments/classic.md](docs/environments/classic.md)
- [docs/environments/magent.md](docs/environments/magent.md)
- [docs/environments/mpe.md](docs/environments/mpe.md)
- [docs/environments/sisl.md](docs/environments/sisl.md)
- [pettingzoo/atari/__init__.py](pettingzoo/atari/__init__.py)
- [pettingzoo/butterfly/__init__.py](pettingzoo/butterfly/__init__.py)
- [pettingzoo/classic/__init__.py](pettingzoo/classic/__init__.py)
- [pettingzoo/magent/__init__.py](pettingzoo/magent/__init__.py)
- [pettingzoo/mpe/README.md](pettingzoo/mpe/README.md)
- [pettingzoo/mpe/__init__.py](pettingzoo/mpe/__init__.py)
- [pettingzoo/sisl/__init__.py](pettingzoo/sisl/__init__.py)

</details>



This page provides a high-level overview of the environment families shipped with PettingZoo, as well as those that have been migrated to external packages (such as MPE2 and MAgent2). Each family groups multi-agent environments by origin, theme, and mechanics. For details on core APIs, see [Core API Architecture](#2).

This is a parent page. For detailed documentation, implementation mechanics, and usage examples, refer to the child pages:
- [Atari Environments](#3.1)
- [Classic Environments](#3.2)
- [Butterfly Environments](#3.3)
- [SISL Environments](#3.4)
- [Deprecated and Migrated Environments (MPE, MAgent)](#3.5)

---

## Overview of Environment Families

PettingZoo structures environments into distinct families, each tailored to specific multi-agent challenges (such as pixel-based arcade competition, turn-based tactical planning, or physics-based continuous coordination). 

Title: Environment Families to Code Mapping
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        A["Atari Games"] -->|Implemented via| B["BaseAtariEnv / ParallelAtariEnv"]
        C["Classic Board Games"] -->|Implemented via| D["AECEnv / action_mask"]
        E["Butterfly Physics Games"] -->|Implemented via| F["ParallelEnv / Pygame"]
        G["SISL Simulations"] -->|Implemented via| H["Box2D / Multiwalker / Pursuit"]
        I["Migrated MPE/MAgent"] -->|Handled via| J["deprecated_handler / ImportError"]
    end

    subgraph "Code Entity Space"
        B --> B_CODE["pettingzoo.atari"]
        D --> D_CODE["pettingzoo.classic"]
        F --> F_CODE["pettingzoo.butterfly"]
        H --> H_CODE["pettingzoo.sisl"]
        J --> J_CODE["pettingzoo.mpe / pettingzoo.magent"]
    end
```
Sources: [docs/environments/atari.md:36-42](), [docs/environments/classic.md:25-28](), [docs/environments/butterfly.md:19-22](), [docs/environments/sisl.md:18-21](), [pettingzoo/atari/__init__.py:8-9]()

---

## 3.1 Atari Environments

The Atari family adapts classic Atari 2600 multi-player games using the Arcade Learning Environment (ALE). These environments feature pixel-based RGB observations, discrete action spaces, and a mix of competitive and cooperative objectives.

For comprehensive details on ROM installation, `obs_type` parameters, frame flickering, and game modules, see [Atari Environments](#3.1).

Sources: [docs/environments/atari.md:36-52]()

---

## 3.2 Classic Environments

Classic environments consist of traditional human turn-based board and card games (such as Chess, Go, Connect Four, Tic-Tac-Toe, and poker variants). Most of these environments are competitive and rely on observation dictionaries containing `action_mask` vectors to indicate legal moves.

Title: Classic Environment Execution Flow
```mermaid
flowchart TD
    subgraph "Code Entity Space"
        A["pettingzoo.classic"] -->|makes| B["AECEnv"]
        B --> C["env.agent_iter()"]
        C --> D["env.last()"]
        D -->|Extracts| E["observation['action_mask']"]
        E -->|Feeds into| F["env.action_space(agent).sample(mask)"]
        F --> G["env.step(action)"]
    end
```
Sources: [docs/environments/classic.md:25-34](), [pettingzoo/classic/__init__.py:4-5]()

For details on action masking, RLCard integration, and terminal rendering, see [Classic Environments](#3.2).

---

## 3.3 Butterfly Environments

Butterfly environments are visually-oriented, highly cooperative physics simulations created with Pygame and Pymunk. They require complex coordination and emergent behaviors among agents (e.g., Pistonball, Knights Archers Zombies, Cooperative Pong).

For implementation details, observation modes, and manual policies, see [Butterfly Environments](#3.3).

Sources: [docs/environments/butterfly.md:19-33]()

---

## 3.4 SISL Environments

The SISL (Stanford Intelligent Systems Laboratory) family includes cooperative multi-agent benchmark environments featuring continuous Box2D physics simulations, such as Pursuit and Multiwalker.

For details on agent layers, physics controllers, and utility modules, see [SISL Environments](#3.4).

Sources: [docs/environments/sisl.md:18-26]()

---

## 3.5 Deprecated and Migrated Environments (MPE, MAgent)

Certain environments formerly shipped with PettingZoo have been migrated to dedicated standalone packages maintained by Farama:
- **MPE**: Migrated to **[MPE2](https://mpe2.farama.org/)** (`pip install mpe2`) [docs/environments/mpe.md:8-13](), [pettingzoo/mpe/__init__.py:1-3]().
- **MAgent**: Migrated to **[MAgent2](https://magent2.farama.org/)** (`pip install magent2`) [pettingzoo/magent/__init__.py:1-3]().

Title: Deprecation and Import Handler Routing
```mermaid
flowchart TD
    subgraph "Code Entity Space"
        A["import pettingzoo.mpe"] -->|Triggers| B["ImportError"]
        C["import pettingzoo.atari.space_invaders"] -->|Handled by| D["deprecated_handler()"]
        D --> E["pettingzoo/utils/deprecated_module.py"]
    end
```
Sources: [pettingzoo/mpe/__init__.py:1-3](), [pettingzoo/magent/__init__.py:1-3](), [pettingzoo/atari/__init__.py:8-9]()

For details on version suffix conventions, import errors, and migration guides, see [Deprecated and Migrated Environments (MPE, MAgent)](#3.5).

---

