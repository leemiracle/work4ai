<!-- source: DeepWiki mcp.deepwiki.com · repo Genesis-Embodied-AI/Genesis · page 8 Development and Testing · fetched 2026-11-12 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/contributing/ARCHITECTURE.md
- .github/contributing/CODING_CONVENTIONS.md
- .github/contributing/EXAMPLES.md
- .github/contributing/PULL_REQUESTS.md
- .github/contributing/TESTING.md
- .github/pull_request_template.md
- CLAUDE.md
- CODING_GUIDELINES.md
- genesis/constants.py
- genesis/engine/solvers/rigid/collider/broadphase.py
- tests/utils/assets.py

</details>



## Purpose and Scope

This document provides a high-level guide for developers contributing to the Genesis framework, covering development philosophies, coding standards, testing strategies, CI/CD pipelines, and validation infrastructure. It serves as an entry point to detailed child pages that document testing frameworks, MuJoCo parity validation, benchmarking, example applications, and reinforcement learning integration.

For related architectural details, see [Core Architecture](#2) and [Physics Solvers](#3).

Sources: [CODING_GUIDELINES.md:1-5](), [.github/contributing/TESTING.md:1-10]()

---

## Development Guidelines

Contributing to Genesis requires adhering to strict coding guidelines and priorities designed to maintain performance, numerical stability, and codebase cleanliness.

### Philosophy and Priorities

Genesis enforces specific trade-offs between initialization clarity and hot-path efficiency:
- **Code quality over source consistency**: Genesis conventions always take precedence over original patterns when porting external prototypes [CODING_GUIDELINES.md:12-13]().
- **Build time (maintainability first)**: Initialization code prioritizes clarity and public API usage [CODING_GUIDELINES.md:14-15]().
- **Runtime hot paths (efficiency first)**: Code executed every simulation step must minimize CPU-GPU transfers and use bulk vectorized operations [CODING_GUIDELINES.md:16-17]().
- **No legacy code**: Experimental subsystems and unused helpers are removed immediately rather than maintained for backward compatibility [CODING_GUIDELINES.md:18-19]().

Sources: [CODING_GUIDELines.md:10-19]()

### Naming and Data Access Conventions

Consistent naming and structured data access prevent review friction and maintainability debt:
- **Naming**: Use `snake_case` for variables and attributes (`link_idx`), fully spelled-out names (`joint_`), domain nouns (`entity`, `link`, `geom`), and boolean predicates with `is_` or `has_` prefixes (`is_hibernated`) [CODING_GUIDELINES.md:31-36]().
- **Data Access**: Use public getters during initialization and bulk tensor conversion utilities (`qd_to_numpy`/`qd_to_torch`) outside of tight hot paths [CLAUDE.md:43-48]().

Sources: [CODING_GUIDELINES.md:25-39](), [CLAUDE.md:43-48]()

---

## Testing and CI Architecture

The testing ecosystem integrates pytest-based verification, hardware fingerprinting, MuJoCo parity checks, and automated performance monitoring via GitHub Actions and Weights & Biases.

```mermaid
graph TB
    subgraph "Development & Testing Ecosystem"
        TestRunner["pytest Test Runner"]
        Validation["MuJoCo Parity Validation"]
        CI["GitHub Actions CI/CD"]
        WandB["Weights & Biases Monitoring"]
    end
    
    TestRunner --> Validation
    Validation --> CI
    CI --> WandB
    
    style TestRunner fill:#fff4e1
    style Validation fill:#fff4e1
    style CI fill:#fff4e1
    style WandB fill:#fff4e1
```
*Figure 1: High-level testing and CI/CD pipeline architecture linking local execution to regression tracking.*

Sources: [.github/contributing/TESTING.md:18-32](), [.github/workflows/alarm.yml:1-15]()

---

## 8.1 Testing Framework

The Genesis testing infrastructure relies on `pytest` combined with specialized fixtures, markers (`@pytest.mark.required`, `@pytest.mark.slow`, `@pytest.mark.benchmarks`), and asset management utilities from HuggingFace. Fixtures such as `initialize_genesis`, `backend`, and `precision` automatically configure the simulation context per test.

For detailed information on pytest configuration, fixtures, parameterization, and test suite organization, see [Testing Framework](#8.1).

Sources: [.github/contributing/TESTING.md:1-115](), [tests/utils/assets.py:104-171]()

---

## 8.2 Physics Validation Against MuJoCo

To ensure mathematical and physical correctness, Genesis runs continuous parity suites comparing its rigid solver against MuJoCo. This includes automated consistency checking of joint structures, mass matrices, gravity models, and contact dynamics across standard robotic benchmarks.

For details on the comparison methodology and validation test suite, see [Physics Validation Against MuJoCo](#8.2).

Sources: [tests/rigid/test_mujoco_parity.py:1-441]()

---

## 8.3 CI/CD and Benchmarking

The CI/CD pipeline runs on GitHub Actions, executing multi-backend test suites, memory profiling (`monitor_test_mem.py`), and automated performance regression detection via Weights & Biases (`alarm.py`). Performance metrics such as `runtime_fps` and `compile_time` are monitored continuously against strict thresholds.

For details on GitHub Actions workflows, regression detection rules, and benchmarking infrastructure, see [CI/CD and Benchmarking](#8.3).

Sources: [.github/workflows/alarm.yml:1-92](), [tests/monitor_test_mem.py:103-144]()

---

## 8.4 Example Applications

Genesis validates its public API surface through a rich collection of example applications spanning robotics, multi-physics coupling, and basic tutorials. These scripts double as integration tests executed automatically in headless environments.

For walkthroughs of example projects, drone simulations, collision diagnostics, and command-line conventions, see [Example Applications](#8.4).

Sources: [.github/contributing/EXAMPLES.md:1-82](), [tests/test_examples.py:1-104]()

---

## 8.5 RL Integration and Training

Genesis supports high-throughput parallel simulation tailored for reinforcement learning frameworks like `rsl-rl`. Custom environments for locomotion and manipulation leverage batched tensor operations to train robust control policies directly on GPU backends.

For a comprehensive guide on creating custom environments and training RL policies, see [RL Integration and Training](#8.5).

Sources: [.github/contributing/EXAMPLES.md:84-96](), [genesis/__init__.py:133-161]()

---

