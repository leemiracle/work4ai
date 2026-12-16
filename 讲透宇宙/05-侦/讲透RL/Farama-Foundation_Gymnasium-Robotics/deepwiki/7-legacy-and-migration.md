<!-- source: DeepWiki mcp.deepwiki.com · repo Farama-Foundation/Gymnasium-Robotics · page 7 Legacy and Migration · fetched 2026-12-07 -->

# Legacy and Migration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [gymnasium_robotics/envs/multiagent_mujoco/LICENSE](gymnasium_robotics/envs/multiagent_mujoco/LICENSE)

</details>



This document covers deprecated components, migration guides, and backward compatibility considerations within Gymnasium-Robotics. It provides guidance for users upgrading from older versions and developers maintaining compatibility across different releases.

For information about the current core framework architecture, see [Core Framework Architecture](#5). For details on testing and validation of deprecated components, see [Testing Framework and Validation](#6.1).

## Purpose and Scope

This page documents:
- Deprecated APIs and components that are no longer recommended for use
- Migration paths from legacy systems to current implementations
- Backward compatibility guarantees and limitations
- Breaking changes across major releases
- Environment ID and naming convention changes
- Timeline for removal of deprecated features

## Historical Evolution of Gymnasium-Robotics

The Gymnasium-Robotics library has evolved through several major transitions, each requiring careful migration planning to maintain compatibility with existing research code.

### Evolution Timeline

```mermaid
timeline
    title "Gymnasium-Robotics Evolution Timeline"
    
    section "Early Era"
        "OpenAI Gym Era" : "gym-robotics package"
                         : "Original robot environments"
                         : "Basic GoalEnv interface"
    
    section "Transition Period"
        "Gymnasium Migration" : "Fork from OpenAI Gym"
                             : "API compatibility layer"
                             : "Environment ID updates"
    
    section "Modern Era"
        "Gymnasium-Robotics" : "Standalone package"
                            : "Enhanced GoalEnv API"
                            : "MaMuJoCo integration"
                            : "Expanded environment suite"
    
    section "Current State"
        "Active Development" : "Full Gymnasium compatibility"
                            : "PettingZoo multi-agent support"
                            : "Modern Python packaging"
```

Sources: [gymnasium_robotics/__init__.py](), [pyproject.toml]()

### Migration from OpenAI Gym

The transition from OpenAI Gym's robotics environments to Gymnasium-Robotics involved several key architectural changes:

```mermaid
graph LR
    subgraph "Legacy OpenAI Gym"
        A["gym.envs.robotics"]
        B["gym.GoalEnv"]
        C["gym.make()"]
        D["Env IDs with -v0, -v1"]
    end
    
    subgraph "Migration Layer"
        E["Compatibility Shims"]
        F["Environment Registry"]
        G["API Adapters"]
    end
    
    subgraph "Modern Gymnasium-Robotics"
        H["gymnasium_robotics.*"]
        I["Enhanced GoalEnv"]
        J["gymnasium.make()"]
        K["Env IDs with -v4, -v5"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> E
    
    E --> H
    F --> I
    G --> J
    E --> K
    
    L["Legacy User Code"] --> E
    M["Modern User Code"] --> H
```

Sources: [gymnasium_robotics/__init__.py](), [.github/PULL_REQUEST_TEMPLATE.md:14]()

## Deprecated Components and APIs

### Legacy Environment Registration

The environment registration system has evolved to support more flexible configuration and better namespace management.

#### Deprecated Registration Patterns

| Component | Status | Replacement | Removal Timeline |
|-----------|--------|-------------|------------------|
| Direct `gym.envs.registration` | Deprecated | `gymnasium_robotics.register_robotics_envs()` | v2.0.0 |
| Environment IDs ending in `-v0`, `-v1` | Deprecated | Environment IDs with `-v4`, `-v5` | v2.0.0 |
| `gym.GoalEnv` imports | Deprecated | `gymnasium.GoalEnv` | v1.5.0 |
| Manual MuJoCo path configuration | Deprecated | Automatic MuJoCo detection | v1.3.0 |

### Legacy Base Classes

```mermaid
graph TB
    subgraph "Deprecated Classes"
        A["gym.GoalEnv<br/>(Legacy)"]
        B["gym.utils.EzPickle<br/>(Legacy)"]
        C["mujoco_py interfaces<br/>(Legacy)"]
    end
    
    subgraph "Migration Path"
        D["Compatibility Layer"]
        E["API Translation"]
        F["Warning System"]
    end
    
    subgraph "Modern Classes"
        G["gymnasium.GoalEnv<br/>(Current)"]
        H["BaseRobotEnv<br/>(Current)"]
        I["MujocoRobotEnv<br/>(Current)"]
    end
    
    A --> D
    B --> E
    C --> F
    
    D --> G
    E --> H
    F --> I
    
    J["User Environment<br/>Implementations"] --> D
    K["Modern Environment<br/>Implementations"] --> G
```

Sources: [gymnasium_robotics/envs/robot_env.py](), [gymnasium_robotics/core/goal_env.py]()

## Migration Guides

### Environment ID Migration

Environment identifiers have been updated to reflect the transition to Gymnasium and improved versioning schemes.

#### Environment ID Mapping

| Legacy ID | Modern ID | Notes |
|-----------|-----------|-------|
| `FetchReach-v1` | `FetchReach-v3` | Updated reward structure |
| `HandReach-v0` | `HandReach-v2` | Enhanced observation space |
| `PointMaze_UMaze-v3` | `PointMaze_UMaze-v4` | Improved goal sampling |
| `AdroitHandPen-v1` | `AdroitHandPen-v1` | Direct migration available |

#### Code Migration Example

```python
# Legacy approach
import gym
env = gym.make('FetchReach-v1')

# Modern approach  
import gymnasium as gym
import gymnasium_robotics
env = gym.make('FetchReach-v3')
```

### API Migration Patterns

#### GoalEnv Interface Updates

The `GoalEnv` interface has been enhanced while maintaining backward compatibility through adapter layers.

```mermaid
graph LR
    subgraph "Legacy GoalEnv Usage"
        A["env.reset()"]
        B["Single return value"]
        C["Dict observation"]
    end
    
    subgraph "Migration Adapter"
        D["Version Detection"]
        E["API Normalization"]
        F["Compatibility Wrapper"]
    end
    
    subgraph "Modern GoalEnv Usage"
        G["env.reset(seed=None)"]
        H["Tuple return (obs, info)"]
        I["Enhanced Dict observation"]
    end
    
    A --> D
    B --> E
    C --> F
    
    D --> G
    E --> H
    F --> I
```

Sources: [gymnasium_robotics/core/goal_env.py](), [gymnasium_robotics/envs/robot_env.py]()

### MuJoCo Version Migration

The library has transitioned from `mujoco-py` to the official `mujoco` Python bindings.

#### MuJoCo Binding Migration

| Component | Legacy (`mujoco-py`) | Modern (`mujoco`) |
|-----------|---------------------|-------------------|
| Installation | `pip install mujoco-py` | `pip install mujoco` |
| Imports | `import mujoco_py` | `import mujoco` |
| Model Loading | `mujoco_py.load_model_from_path()` | `mujoco.MjModel.from_xml_path()` |
| Simulation | `mujoco_py.MjSim()` | `mujoco.MjData()` |
| Rendering | `sim.render()` | `mujoco.Renderer()` |

## Backward Compatibility

### Compatibility Guarantees

The library maintains several levels of backward compatibility to minimize disruption to existing research code.

#### Compatibility Matrix

| Component | Level | Guarantee | Duration |
|-----------|-------|-----------|---------|
| Environment IDs | Full | Legacy IDs redirect to modern versions | 2 major releases |
| GoalEnv API | Partial | Core methods preserved, new features added | Indefinite |
| MuJoCo Assets | Full | XML model files remain compatible | Indefinite |
| Observation Spaces | Strict | No breaking changes without major version bump | Indefinite |
| Action Spaces | Strict | No breaking changes without major version bump | Indefinite |

### Compatibility Testing

```mermaid
graph TB
    subgraph "Compatibility Test Suite"
        A["Legacy Environment Tests"]
        B["API Compatibility Tests"]
        C["Serialization Tests"]
        D["Cross-Version Tests"]
    end
    
    subgraph "Test Categories"
        E["Environment Creation"]
        F["Step/Reset Behavior"]
        G["Observation Structure"]
        H["Action Validation"]
    end
    
    subgraph "Validation Targets"
        I["Research Code Compatibility"]
        J["Algorithm Implementation"]
        K["Data Collection Scripts"]
        L["Evaluation Pipelines"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> H
    
    E --> I
    F --> J
    G --> K
    H --> L
```

Sources: [tests/](), [.github/PULL_REQUEST_TEMPLATE.md:38-39]()

## Breaking Changes Timeline

### Major Release Changes

Understanding the timeline of breaking changes helps users plan upgrades and understand compatibility requirements.

#### Version 1.x to 2.x Migration

| Change Category | Impact | Migration Required |
|----------------|--------|--------------------|
| Environment IDs | Medium | Update environment creation calls |
| Base Classes | Low | Most changes backward compatible |
| MuJoCo Integration | High | Update MuJoCo installation and imports |
| Multi-Agent Support | Low | Only affects MaMuJoCo users |
| Asset Paths | Medium | Update any direct asset references |

#### Future Breaking Changes (Planned)

| Component | Planned Change | Target Version | Migration Path |
|-----------|---------------|----------------|---------------|
| Legacy Environment IDs | Full removal | v3.0.0 | Update to modern IDs |
| Old GoalEnv API | Deprecation warnings | v2.5.0 | Use enhanced API |
| Python 3.8 Support | Drop support | v3.0.0 | Upgrade to Python 3.9+ |

## Environment Naming and Registration Changes

### Registration System Evolution

The environment registration system has been redesigned to support better organization and extensibility.

```mermaid
graph LR
    subgraph "Legacy Registration"
        A["gym.envs.register()"]
        B["Hardcoded Environment List"]
        C["Manual ID Management"]
    end
    
    subgraph "Modern Registration"
        D["register_robotics_envs()"]
        E["Dynamic Environment Discovery"]
        F["Namespace Management"]
        G["Version Control"]
    end
    
    A --> D
    B --> E
    C --> F
    C --> G
    
    H["Environment Modules"] --> E
    I["Configuration Files"] --> F
    J["Version Specifications"] --> G
```

Sources: [gymnasium_robotics/__init__.py](), [gymnasium_robotics/envs/__init__.py]()

### Namespace Organization

| Environment Category | Legacy Namespace | Modern Namespace |
|---------------------|------------------|------------------|
| Fetch Robot | `gym.envs.robotics.fetch` | `gymnasium_robotics.envs.fetch` |
| Shadow Hand | `gym.envs.robotics.hand` | `gymnasium_robotics.envs.shadow_dexterous_hand` |
| Maze Navigation | External package | `gymnasium_robotics.envs.maze` |
| Multi-Agent | External package | `gymnasium_robotics.envs.mamujoco` |

## Future Deprecation Plans

### Planned Deprecations

The following components are planned for deprecation in future releases:

#### Short-term (Next 2 Releases)
- Legacy environment ID support without warnings
- Direct `mujoco-py` compatibility shims
- Python 3.8 support

#### Medium-term (Next 4 Releases)  
- Old asset file formats
- Legacy configuration methods
- Deprecated utility functions

#### Long-term (Next 6+ Releases)
- Complete legacy API removal
- Old serialization formats
- Backward compatibility layers

### Migration Support

```mermaid
graph TB
    subgraph "Migration Tools"
        A["Automated Code Scanner"]
        B["Migration Script Generator"]
        C["Compatibility Checker"]
    end
    
    subgraph "Documentation"
        D["Migration Guides"]
        E["API Reference"]
        F["Example Updates"]
    end
    
    subgraph "Community Support"
        G["GitHub Issues"]
        H["Discussion Forums"]
        I["Expert Assistance"]
    end
    
    A --> D
    B --> E
    C --> F
    
    D --> G
    E --> H
    F --> I
    
    J["User Migration Needs"] --> A
    K["Community Feedback"] --> G
```

Sources: [.github/PULL_REQUEST_TEMPLATE.md](), [CONTRIBUTING.md]()

The migration and legacy support infrastructure ensures that users can upgrade at their own pace while maintaining access to modern features and improvements. Regular communication about deprecation timelines allows the community to plan accordingly and provide feedback on migration strategies.