<!-- source: DeepWiki mcp.deepwiki.com · repo akfamily/akquant · page 11 Development · fetched 2026-11-12 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [examples/textbook/ch01_quickstart.py](examples/textbook/ch01_quickstart.py)
- [examples/textbook/ch08_options.py](examples/textbook/ch08_options.py)
- [examples/textbook/ch11_optimization.py](examples/textbook/ch11_optimization.py)
- [pyproject.toml](pyproject.toml)
- [python/akquant/backtest/engine.py](python/akquant/backtest/engine.py)
- [python/akquant/strategy.py](python/akquant/strategy.py)
- [python/akquant/strategy_trading_api.py](python/akquant/strategy_trading_api.py)
- [scripts/dev-check.sh](scripts/dev-check.sh)
- [tests/test_engine.py](tests/test_engine.py)
- [tests/test_strategy_extras.py](tests/test_strategy_extras.py)

</details>



This page serves as the parent guide for contributors to the AKQuant project, covering the hybrid build system, testing infrastructure, CI/CD pipelines, and contribution workflow. As a high-performance quantitative trading framework combining a Rust core with a Python interface, developing for AKQuant requires familiarity with both ecosystems [Cargo.toml:1-14](), [pyproject.toml:5-47](). 

For detailed technical specifications, refer to the child pages:
- [Build System and Environment](#11.1)
- [Testing](#11.2)
- [CI/CD and Release](#11.3)
- [Contributing Guide](#11.4)

---

## 11.1 Build System and Environment

AKQuant utilizes a hybrid build system that integrates Rust compilation via `Cargo` with Python packaging via `maturin` [Cargo.toml:1-14](), [pyproject.toml:1-3](). This design allows performance-critical modules in the engine to run natively while exposing an ergonomic Python API [pyproject.toml:5-14](). 

Developers set up their environment using `uv` for fast dependency management and virtual environments, installing development extras and compiling the Rust extension in editable or development mode [CONTRIBUTING.md:34-51](). Version synchronization between Python (`pyproject.toml`) and Rust (`Cargo.toml`) is strictly enforced [CONTRIBUTING.md:105-109]().

```mermaid
graph TB
    subgraph "Source_Code"
        C_TOML["Cargo.toml"]
        P_TOML["pyproject.toml"]
        RUST_SRC["src/**/*.rs"]
        PY_SRC["python/akquant/**/*.py"]
    end
    
    subgraph "Compilation"
        MATURIN["maturin develop"]
        CARGO["cargo build"]
        PYO3["PyO3 Bindings"]
    end
    
    subgraph "Distribution"
        WHEEL["akquant-*.whl"]
    end
    
    C_TOML --> CARGO
    RUST_SRC --> CARGO
    CARGO --> PYO3
    P_TOML --> MATURIN
    PY_SRC --> MATURIN
    PYO3 --> MATURIN
    MATURIN --> WHEEL
    
    style C_TOML fill:#none
    style P_TOML fill:#none
    style MATURIN fill:#none
    style WHEEL fill:#none
```

For details, see [Build System and Environment](#11.1).

Sources: [Cargo.toml:1-14](), [pyproject.toml:1-107](), [CONTRIBUTING.md:29-51]()

---

## 11.2 Testing

The project maintains an extensive test suite covering unit logic, gateway contracts, MCP server tools, and regression checks [CONTRIBUTING.md:121-143](). Code quality is continuously validated using `ruff` for formatting and linting, alongside `mypy` for static type checking with pinned stub versions [pyproject.toml:93-166](), [.pre-commit-config.yaml:12-36]().

A key component of the test infrastructure is the **Golden Test Suite**, which compares current backtest results against verified baselines to detect unintended changes in financial calculations or order matching [CONTRIBUTING.md:132-143]().

```mermaid
graph TD
    subgraph "Test_Suites"
        PYTEST["uv run pytest"]
        GOLDEN["tests/golden/test_golden.py"]
        CARGO_TEST["scripts/cargo-test.sh"]
    end
    
    subgraph "Quality_Checks"
        RUFF["ruff check"]
        MYPY["mypy --config-file=pyproject.toml"]
    end
    
    PYTEST -->|Unit_and_Integration| CORE["Engine_Logic"]
    GOLDEN -->|Regression_Baselines| BASELINE["golden_baselines/"]
    CARGO_TEST -->|Rust_Unit_Tests| RUST_ENGINE["Rust_Event_Loop"]
    RUFF -->|Lint_Validation| PEP8["Code_Standards"]
    MYPY -->|Type_Safety| STUBS["Type_Annotations"]

    style PYTEST fill:#none
    style GOLDEN fill:#none
    style RUFF fill:#none
    style MYPY fill:#none
```

For details, see [Testing](#11.2).

Sources: [CONTRIBUTING.md:121-152](), [.pre-commit-config.yaml:1-49]()

---

## 11.3 CI/CD and Release

Continuous integration and delivery are managed via GitHub Actions workflows [CONTRIBUTING.md:156-164](). Automated pipelines handle multi-platform wheel compilation for Linux, macOS, and Windows, quality assurance on documentation links and API examples, and publication to PyPI upon git tag creation [.github/workflows/release.yml:1-224]().

Additionally, tooling under `scripts/` supports release verification (`check_release.py`) and metadata maintenance for registries such as `server.json` for Model Context Protocol (MCP) clients [pyproject.toml:54-60]().

For details, see [CI/CD and Release](#11.3).

Sources: [pyproject.toml:54-60](), [.github/workflows/release.yml:1-224]()

---

## 11.4 Contributing Guide

AKQuant adopts a simplified Git Flow branching model where `main` tracks stable releases and `dev` serves as the integration branch for daily development [CONTRIBUTING.md:9-13](). Contributors fork the repository, configure upstream remotes, and create feature or bug-fix branches [CONTRIBUTING.md:14-68]().

All submissions must pass local pre-commit hooks (`uv run pre-commit run --all-files`), comply with coding standards, maintain documentation parity, and include relevant tests before opening a Pull Request [CONTRIBUTING.md:73-85](), [CONTRIBUTING.md:156-164]().

For details, see [Contributing Guide](#11.4).

Sources: [CONTRIBUTING.md:1-169](), [.pre-commit-config.yaml:1-49]()

---

