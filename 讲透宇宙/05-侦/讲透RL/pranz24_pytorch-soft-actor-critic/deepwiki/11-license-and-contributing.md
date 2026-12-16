<!-- source: DeepWiki mcp.deepwiki.com · repo pranz24/pytorch-soft-actor-critic · page 11 License and Contributing · fetched 2026-12-07 -->

# License and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [main.py](main.py)

</details>



This document describes the licensing terms for the PyTorch Soft Actor-Critic implementation and provides information about the repository's maintenance status and guidelines for extending the codebase.

## Purpose and Scope

This page covers:
- The MIT License terms governing this codebase
- The repository's archived and unmaintained status
- Guidelines for forking and extending the implementation

For information about setting up a development environment, see [Development Environment](#9.2). For testing infrastructure, see [Test Infrastructure](#9.1).

---

## Repository Status

The repository is **archived and unmaintained** as explicitly stated in the README. This has important implications for users and potential contributors.

```mermaid
graph TD
    Repo["pytorch-soft-actor-critic<br/>Repository"]
    Status["ARCHIVED<br/>Unmaintained"]
    Implications["Implications"]
    
    Repo --> Status
    Status --> Implications
    
    NoIssues["No issue tracking"]
    NoPRs["No pull request reviews"]
    NoDeps["No dependency updates"]
    NoSecurity["No security patches"]
    ReadOnly["Read-only reference"]
    
    Implications --> NoIssues
    Implications --> NoPRs
    Implications --> NoDeps
    Implications --> NoSecurity
    Implications --> ReadOnly
    
    Alternatives["User Options"]
    Fork["Fork repository"]
    Reference["Use as reference"]
    Adapt["Adapt for own projects"]
    
    Status --> Alternatives
    Alternatives --> Fork
    Alternatives --> Reference
    Alternatives --> Adapt
```

**Archived Repository Implications**

| Aspect | Status | Details |
|--------|--------|---------|
| Issue Tracking | Disabled | Cannot open new issues |
| Pull Requests | Disabled | Cannot submit PRs |
| Dependency Updates | None | Dependencies remain at 2018 versions |
| Security Patches | None | No security updates will be applied |
| Documentation Updates | None | Documentation frozen as-is |
| Recommended Use | Reference Only | Fork for active development |

Sources: [README.md:1]()

---

## License

The codebase is licensed under the **MIT License**, one of the most permissive open-source licenses. The copyright holder is Pranjal Tandon, with the copyright established in 2018.

### MIT License Terms

The MIT License grants extensive permissions while providing no warranty. The complete license text is located in [LICENSE:1-21]().

```mermaid
graph LR
    subgraph "MIT License Structure"
        License["MIT License"]
        Copyright["Copyright (c) 2018<br/>Pranjal Tandon"]
        
        License --> Copyright
    end
    
    subgraph "Permissions Granted"
        Use["Use"]
        Copy["Copy"]
        Modify["Modify"]
        Merge["Merge"]
        Publish["Publish"]
        Distribute["Distribute"]
        Sublicense["Sublicense"]
        Sell["Sell"]
        
        License --> Use
        License --> Copy
        License --> Modify
        License --> Merge
        License --> Publish
        License --> Distribute
        License --> Sublicense
        License --> Sell
    end
    
    subgraph "Conditions"
        NoticeReq["Copyright notice<br/>must be included"]
        LicenseReq["License text<br/>must be included"]
        
        License --> NoticeReq
        License --> LicenseReq
    end
    
    subgraph "Limitations"
        NoWarranty["NO WARRANTY"]
        NoLiability["NO LIABILITY"]
        
        License --> NoWarranty
        License --> NoLiability
    end
```

**Permission Details**

The MIT License permits anyone to:
- Use the software for any purpose, including commercial applications
- Copy and distribute the software
- Modify the source code
- Merge the code into other projects
- Publish derived works
- Distribute under different terms (sublicense)
- Sell copies of the software

**Mandatory Requirements**

When using, copying, or distributing this software, you **must** include:
1. The copyright notice: `Copyright (c) 2018 Pranjal Tandon`
2. The full MIT License text from [LICENSE:1-21]()

Both the copyright notice and license text must appear in all copies or substantial portions of the software.

**Liability and Warranty Disclaimer**

The software is provided "AS IS" without warranty of any kind. The authors are not liable for any claims, damages, or other liability arising from the software's use. This includes:
- No warranty of merchantability
- No warranty of fitness for particular purpose
- No warranty of non-infringement
- No liability for contract claims
- No liability for tort claims
- No liability for any other claims

Sources: [LICENSE:1-21]()

---

## Covered Files and Components

All source code, documentation, and configuration files in the repository are covered by the MIT License.

```mermaid
graph TB
    subgraph "Licensed Components"
        Source["Source Code Files"]
        Config["Configuration Files"]
        Docs["Documentation"]
        Tests["Test Files"]
    end
    
    subgraph "Core Source Files"
        main["main.py<br/>Training orchestration"]
        sac["sac.py<br/>SAC agent implementation"]
        model["model.py<br/>Neural network models"]
        memory["replay_memory.py<br/>Experience buffer"]
        utils["utils.py<br/>Helper functions"]
    end
    
    subgraph "Configuration"
        pyproject["pyproject.toml<br/>Dependencies & config"]
        poetry["poetry.lock<br/>Version locking"]
        git[".gitignore<br/>VCS exclusions"]
    end
    
    subgraph "Documentation Files"
        readme["README.md<br/>Usage guide"]
        license["LICENSE<br/>MIT License text"]
    end
    
    subgraph "Test Infrastructure"
        conftest["conftest.py<br/>Pytest configuration"]
        testfiles["tests/*.py<br/>Unit & integration tests"]
    end
    
    Source --> main
    Source --> sac
    Source --> model
    Source --> memory
    Source --> utils
    
    Config --> pyproject
    Config --> poetry
    Config --> git
    
    Docs --> readme
    Docs --> license
    
    Tests --> conftest
    Tests --> testfiles
    
    MIT["MIT License<br/>Applies to ALL files"]
    
    Source -.covered by.-> MIT
    Config -.covered by.-> MIT
    Docs -.covered by.-> MIT
    Tests -.covered by.-> MIT
```

**File-Level License Coverage**

| File Category | Files | License Coverage |
|--------------|-------|------------------|
| Core Implementation | `main.py`, `sac.py`, `model.py`, `replay_memory.py`, `utils.py` | Full MIT License |
| Configuration | `pyproject.toml`, `poetry.lock`, `.gitignore` | Full MIT License |
| Documentation | `README.md`, `LICENSE` | Full MIT License |
| Testing | `conftest.py`, `tests/*.py` | Full MIT License |

Sources: [LICENSE:1-21](), [main.py:1-143]()

---

## Forking and Extending

Since the repository is archived, the recommended approach for building upon this work is to **fork the repository** and maintain your own version.

### Forking Workflow

```mermaid
sequenceDiagram
    participant User as "Developer"
    participant GH as "GitHub"
    participant Original as "pranz24/pytorch-soft-actor-critic<br/>(ARCHIVED)"
    participant Fork as "your-username/pytorch-soft-actor-critic<br/>(ACTIVE)"
    participant Local as "Local Clone"
    
    User->>GH: Click "Fork" button
    GH->>Original: Read repository
    GH->>Fork: Create fork
    Note over Fork: Fork is now writable
    
    User->>Fork: git clone your-fork
    Fork->>Local: Clone repository
    
    User->>Local: Make modifications
    Note over Local: Develop new features,<br/>update dependencies,<br/>fix bugs
    
    User->>Local: git commit
    User->>Local: git push origin main
    Local->>Fork: Push changes
    
    Note over Fork: Fork remains independent<br/>Original remains archived
```

**Forking Steps**

1. **Create Fork**: Visit https://github.com/pranz24/pytorch-soft-actor-critic and click "Fork"
2. **Clone Your Fork**:
   ```bash
   git clone https://github.com/YOUR-USERNAME/pytorch-soft-actor-critic.git
   cd pytorch-soft-actor-critic
   ```
3. **Set Up Development Environment**: See [Development Environment](#9.2)
4. **Make Changes**: Modify, extend, or update as needed
5. **Maintain Your Version**: You are responsible for updates, bug fixes, and dependency management

### Common Extension Scenarios

| Scenario | Approach | Key Files to Modify |
|----------|----------|-------------------|
| Add new environments | Extend environment support in `main.py` | [main.py:51]() |
| Implement new policy types | Add policy classes in `model.py` | [model.py]() |
| Modify SAC algorithm | Update algorithm logic in `sac.py` | [sac.py]() |
| Add new evaluation metrics | Extend logging in `main.py` | [main.py:90-95](), [main.py:113-139]() |
| Update dependencies | Modify `pyproject.toml` | `pyproject.toml` |
| Add new network architectures | Create new network classes in `model.py` | [model.py]() |

### Attribution Requirements

When forking or extending this codebase, you **must** maintain attribution to the original author per the MIT License requirements:

1. **Keep the LICENSE file**: Do not remove [LICENSE:1-21]()
2. **Maintain copyright notice**: Keep `Copyright (c) 2018 Pranjal Tandon` in the LICENSE
3. **Add your own copyright**: If making substantial modifications, add your copyright line:
   ```
   Copyright (c) 2018 Pranjal Tandon
   Copyright (c) 2024 Your Name
   ```
4. **Document changes**: Consider adding a CHANGELOG or updating README to note your modifications

Sources: [LICENSE:1-21](), [README.md:1]()

---

## Historical Contributing Guidelines

Although contributions are no longer accepted to the original repository, understanding the original development practices can inform your fork maintenance.

### Development Workflow (Historical Reference)

```mermaid
graph TB
    subgraph "Development Cycle"
        Feature["Develop Feature"]
        Test["Run Tests"]
        Lint["Code Quality"]
        Commit["Commit Changes"]
    end
    
    subgraph "Testing Infrastructure"
        Pytest["pytest<br/>Test runner"]
        Fixtures["conftest.py<br/>Test fixtures"]
        Coverage["Test coverage<br/>reports"]
    end
    
    subgraph "Code Quality Tools"
        Style["Code style<br/>consistency"]
        Types["Type hints<br/>(if added)"]
        Docs["Documentation<br/>updates"]
    end
    
    subgraph "Dependencies"
        Poetry["Poetry<br/>Dependency manager"]
        Lock["poetry.lock<br/>Version pinning"]
        PyProject["pyproject.toml<br/>Configuration"]
    end
    
    Feature --> Test
    Test --> Lint
    Lint --> Commit
    
    Test --> Pytest
    Pytest --> Fixtures
    Fixtures --> Coverage
    
    Lint --> Style
    Lint --> Types
    Lint --> Docs
    
    Poetry --> Lock
    Poetry --> PyProject
    Lock -.ensures.-> Test
```

### Code Style and Standards

The codebase follows standard Python conventions:

| Aspect | Standard | Example Location |
|--------|----------|-----------------|
| Class Names | PascalCase | `SAC`, `ReplayMemory`, `GaussianPolicy` in [sac.py](), [replay_memory.py](), [model.py]() |
| Function Names | snake_case | `select_action`, `update_parameters`, `soft_update` in [sac.py](), [utils.py]() |
| Constants | UPPER_SNAKE_CASE | Not extensively used in this codebase |
| Private Methods | Prefix with `_` | `weights_init_` in [model.py]() |
| Module Imports | Grouped: stdlib, third-party, local | [main.py:1-9]() |

### Testing Practices

The repository includes a test infrastructure that can serve as a template for your fork:

- **Test Framework**: pytest
- **Configuration**: `conftest.py` (pytest fixtures and configuration)
- **Test Location**: `tests/` directory
- **Test Discovery**: `testpaths = ["tests"]` in `pyproject.toml`

See [Test Infrastructure](#9.1) for detailed testing documentation.

### Dependency Management

The project uses Poetry for dependency management:

- **Configuration File**: `pyproject.toml`
- **Lock File**: `poetry.lock`
- **Key Dependencies**: PyTorch, OpenAI Gym, NumPy, TensorBoard

When forking, you may want to update these dependencies to current versions, as the original repository dependencies are from 2018.

Sources: [main.py:1-9](), [README.md:11-15]()

---

## Citing This Work

If you use this implementation in academic research or publications, cite the original papers and consider acknowledging the implementation:

### Papers to Cite

1. **SAC (2018)**: Haarnoja et al., "Soft Actor-Critic: Off-Policy Maximum Entropy Deep Reinforcement Learning with a Stochastic Actor", arXiv:1801.01290
2. **SAC (2019)**: Haarnoja et al., "Soft Actor-Critic Algorithms and Applications", arXiv:1812.05905

### Implementation Attribution

```
Implementation based on: pytorch-soft-actor-critic
Author: Pranjal Tandon
URL: https://github.com/pranz24/pytorch-soft-actor-critic
License: MIT
```

Sources: [README.md:5-9](), [LICENSE:3]()

---

## Summary

| Topic | Key Information |
|-------|-----------------|
| **License Type** | MIT License |
| **Copyright** | Copyright (c) 2018 Pranjal Tandon |
| **Repository Status** | Archived and unmaintained |
| **Contributions** | Not accepted to original repository |
| **Recommended Use** | Fork for active development |
| **Attribution** | Required: Include copyright notice and license |
| **Permissions** | Use, modify, distribute, sublicense, sell |
| **Warranty** | None - provided "AS IS" |
| **Liability** | Authors not liable for any claims |

The MIT License provides maximum flexibility for using, modifying, and extending this codebase. Since the repository is archived, fork the repository to create your own maintained version while preserving the required copyright notices and license terms.

Sources: [LICENSE:1-21](), [README.md:1]()