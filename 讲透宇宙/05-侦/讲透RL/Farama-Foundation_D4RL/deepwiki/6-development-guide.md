<!-- source: DeepWiki mcp.deepwiki.com · repo Farama-Foundation/D4RL · page 6 Development Guide · fetched 2026-11-13 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/ISSUE_TEMPLATE/bug.md](.github/ISSUE_TEMPLATE/bug.md)
- [.github/ISSUE_TEMPLATE/proposal.md](.github/ISSUE_TEMPLATE/proposal.md)
- [.github/ISSUE_TEMPLATE/question.md](.github/ISSUE_TEMPLATE/question.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/stale.yml](.github/stale.yml)

</details>



This document provides essential information for developers and contributors working on the D4RL codebase. It covers the project's current maintenance status, contribution workflows, GitHub processes, and internal code organization patterns.

For detailed information about the internal package structure and base classes, see [Package Architecture](#6.1). For specific contribution guidelines and development workflows, see [Contributing](#6.2).

## Project Status and Development Philosophy

D4RL is currently in **maintenance mode** as part of a broader migration strategy within the Farama Foundation ecosystem. The project focuses on:

- **Stability over new features**: Priority on bug fixes and compatibility maintenance
- **Ecosystem migration**: Transitioning components to specialized libraries (Gymnasium, Minari, Gymnasium-Robotics)
- **Legacy support**: Maintaining existing functionality while discouraging new environment additions

```mermaid
graph TD
    subgraph "Current D4RL Status"
        A["D4RL Repository"] --> B["Maintenance Mode"]
        B --> C["Bug Fixes Only"]
        B --> D["Legacy Support"]
        B --> E["Migration Support"]
    end
    
    subgraph "Migration Target Libraries"
        F["Gymnasium"]
        G["Minari"]
        H["Gymnasium-Robotics"] 
        I["MiniGrid"]
    end
    
    E --> F
    E --> G
    E --> H
    E --> I
    
    subgraph "Development Focus"
        J["Stability"]
        K["Compatibility"]
        L["Documentation"]
    end
    
    C --> J
    D --> K
    D --> L
```

Sources: [.github/FUNDING.yml:1-2]()

## GitHub Issue and Pull Request Management

The project uses structured templates and automated workflows to manage contributions and issue tracking.

### Issue Management System

```mermaid
graph TB
    subgraph "Issue Types"
        A["bug.md"] --> A1["Bug Reports"]
        B["question.md"] --> B1["Questions"] 
        C["proposal.md"] --> C1["Feature Proposals"]
    end
    
    subgraph "Issue Processing"
        D["Issue Triage"]
        E["Stale Bot"]
        F["Label Management"]
    end
    
    subgraph "Issue Labels"
        G["more-information-needed"]
        H["stale"]
        I["pinned"]
        J["security"]
    end
    
    A1 --> D
    B1 --> D
    C1 --> D
    
    D --> F
    F --> G
    F --> H
    F --> I
    F --> J
    
    E --> H
```

**Issue Template Requirements:**

| Template | Required Fields | Validation |
|----------|----------------|------------|
| Bug Report | Description, Code example, System info | Checklist verification |
| Question | Advanced/nontrivial questions only | Beginner redirect |
| Proposal | Motivation, Pitch, Alternatives | Duplicate check required |

Sources: [.github/ISSUE_TEMPLATE/bug.md:1-26](), [.github/ISSUE_TEMPLATE/question.md:1-15](), [.github/ISSUE_TEMPLATE/proposal.md:1-32]()

### Pull Request Workflow

The PR process enforces code quality through mandatory checklists and automated validation.

```mermaid
graph TD
    subgraph "PR_Submission"
        A["PULL_REQUEST_TEMPLATE.md"] --> B["Description Required"]
        A --> C["Type Classification"]
        A --> D["Issue Linking"]
    end
    
    subgraph "Quality_Gates"
        E["pre-commit_checks"]
        F["Code_Comments"]
        G["Documentation_Updates"]
        H["Test_Coverage"]
        I["Warning_Free_Build"]
    end
    
    subgraph "PR_Types"
        J["Bug Fix"]
        K["New Feature"] 
        L["Breaking Change"]
        M["Documentation Update"]
    end
    
    C --> J
    C --> K
    C --> L
    C --> M
    
    B --> E
    B --> F
    B --> G
    B --> H
    B --> I
```

**PR Checklist Requirements:**
- Pre-commit hooks execution: `pre-commit run --all-files`
- Code documentation in complex areas
- Corresponding documentation updates
- Zero new warnings
- Test coverage for fixes/features
- All tests passing locally

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-49]()

## Automated Issue Management

The repository uses a stale bot configuration to manage inactive issues automatically.

### Stale Bot Configuration

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `daysUntilStale` | 60 days | Mark inactive issues as stale |
| `daysUntilClose` | 14 days | Close stale issues |
| `onlyLabels` | `more-information-needed` | Target specific issue types |
| `exemptLabels` | `pinned`, `security`, `[Status] Maybe Later` | Protect important issues |
| `limitPerRun` | 30 actions/hour | Rate limiting |

**Exemption Rules:**
- Issues in projects: `exemptProjects: true`
- Issues in milestones: `exemptMilestones: true` 
- Issues with assignees: `exemptAssignees: true`

Sources: [.github/stale.yml:1-62]()

## Development Environment Setup

### Prerequisites and Dependencies

D4RL requires careful environment setup due to its diverse physics engine dependencies:

**Core Requirements:**
- Python 3.7+
- MuJoCo (primary physics engine)
- OpenAI Gym compatibility
- HDF5 for dataset management

**Optional Dependencies:**
- PyBullet (for bullet-based environments)
- CARLA simulator (for autonomous driving)
- SUMO/Flow (for traffic simulation)

### Pre-commit Hook Setup

Quality assurance relies on pre-commit hooks for consistent code formatting and validation:

```bash
# Setup pre-commit hooks
pip install pre-commit
pre-commit install

# Run checks on all files
pre-commit run --all-files
```

## Code Organization Patterns

### Domain-Based Module Structure

The codebase follows a domain-driven architecture where each environment category maintains its own registration and implementation modules.

```mermaid
graph TB
    subgraph "Domain_Modules"
        A["d4rl/locomotion/__init__.py"] --> A1["AntMaze Registration"]
        B["d4rl/gym_mujoco/__init__.py"] --> B1["MuJoCo Env Registration"]
        C["d4rl/hand_manipulation_suite/__init__.py"] --> C1["Hand Task Registration"]
        D["d4rl/kitchen/__init__.py"] --> D1["Kitchen Task Registration"]
        E["d4rl/carla/__init__.py"] --> E1["CARLA Env Registration"]
        F["d4rl/flow/__init__.py"] --> F1["Flow Traffic Registration"]
    end
    
    subgraph "Central_Registry"
        G["gym.envs.registration.register"]
    end
    
    subgraph "Base_Classes"
        H["OfflineEnv"]
        I["MujocoEnv"] 
        J["CarlaEnv"]
    end
    
    A1 --> G
    B1 --> G
    C1 --> G
    D1 --> G
    E1 --> G
    F1 --> G
    
    G --> H
    H --> I
    H --> J
```

### Registration Pattern Implementation

Each domain module follows a consistent pattern for environment registration:

1. **Factory Functions**: Create configured environment instances
2. **Registration Calls**: Register with `gym.envs.registration.register`
3. **Metadata Binding**: Link to dataset URLs and reference scores
4. **Wrapper Application**: Apply `OfflineEnv` wrapper for dataset access

**Common Registration Parameters:**
- `id`: Environment identifier (e.g., `"antmaze-umaze-v0"`)
- `entry_point`: Factory function path
- `max_episode_steps`: Episode length limit
- `kwargs`: Environment-specific configuration

Sources: Based on domain module analysis from architecture diagrams

## Quality Assurance Framework

### Testing Strategy

The project emphasizes:
- **Integration Testing**: Environment instantiation and dataset loading
- **Regression Testing**: Ensuring existing functionality remains stable  
- **Compatibility Testing**: Cross-platform and dependency validation

### Code Review Process

**Review Criteria:**
- Adherence to existing patterns
- Impact on maintenance burden
- Compatibility with migration strategy
- Documentation completeness

### Maintenance Philosophy

Given the project's maintenance mode status:
- **Conservative Changes**: Prefer minimal, low-risk modifications
- **Backward Compatibility**: Maintain existing API stability
- **Clear Justification**: Document rationale for any changes
- **Migration Alignment**: Consider impact on ecosystem transition

This development guide reflects D4RL's current status as a stable, maintenance-mode project focused on reliability and ecosystem integration rather than active feature development.

---

