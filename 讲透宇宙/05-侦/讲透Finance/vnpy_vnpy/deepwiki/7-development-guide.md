<!-- source: DeepWiki mcp.deepwiki.com · repo vnpy/vnpy · page 7 Development Guide · fetched 2026-11-12 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pythonapp.yml](.github/workflows/pythonapp.yml)
- [README_ENG.md](README_ENG.md)
- [docs/community/info/contribution.md](docs/community/info/contribution.md)
- [examples/veighna_trader/run.py](examples/veighna_trader/run.py)
- [pyproject.toml](pyproject.toml)
- [tests/alpha/test_dataproxy.py](tests/alpha/test_dataproxy.py)
- [tests/alpha/test_expression.py](tests/alpha/test_expression.py)
- [vnpy/alpha/dataset/factor_performance.py](vnpy/alpha/dataset/factor_performance.py)

</details>



## Purpose and Scope

This document provides guidance for developers who want to extend VeighNa or contribute to the project. It covers development environment setup, code quality standards, build systems, and the overall extension architecture.

As a parent page, this section introduces the high-level framework extension points. For detailed guides on specific development tasks, refer to the child pages:
- **Creating custom trading strategies**: see [Creating Custom Strategies](#7.1)
- **Implementing new gateway connections**: see [Creating Custom Gateways](#7.2)
- **Contributing code to the core project**: see [Contributing to VeighNa](#7.3)
- **Internationalization and localization**: see [Internationalization and Localization](#7.4)
- **Documentation site build**: see [Documentation Site Build](#7.5)

---

## Development Environment Setup

### System Requirements

VeighNa supports modern Python environments across major platforms:
- **Python**: 3.10 to 3.13 (64-bit) [pyproject.toml:14-18](), [pyproject.toml:24]()
- **Operating Systems**: Windows, Linux (POSIX), and macOS [pyproject.toml:11-13]()
- **Core Dependencies**: `PySide6` for UI, `numpy`/`pandas` for data processing, and `ta-lib` for technical analysis [pyproject.toml:25-41]()

### Development Dependencies

For active development and contribution, install the `dev` and `alpha` (AI/ML) optional dependency groups defined in the project configuration:

```bash
# Install core + research + development tools
pip install -e .[alpha,dev]
```

Key development packages:
- **ruff**: Fast Python linter and formatter [pyproject.toml:89-101]()
- **mypy**: Static type checker [pyproject.toml:103-116]()
- **hatchling**: Build backend [pyproject.toml:68-70]()
- **babel**: Internationalization support [pyproject.toml:58]()

Sources: [pyproject.toml:44-59](), [.github/workflows/pythonapp.yml:27-32]()

---

## Project Structure

### Core Package Organization

VeighNa follows a modular architecture where the core framework provides the engine, and specific functionalities are added via external or internal plugins.

```mermaid
graph TB
    subgraph "vnpy/"
        trader["vnpy.trader"]
        event["vnpy.event"]
        rpc["vnpy.rpc"]
        chart["vnpy.chart"]
        alpha["vnpy.alpha"]
    end
    
    subgraph "ExternalPlugins"
        gateways["Gateways"]
        apps["Apps"]
    end
    
    trader --> event
    trader --> rpc
    trader --> alpha
    gateways -.-> trader
    apps -.-> trader
```

Sources: [pyproject.toml:76-78](), [vnpy/__init__.py:1-25]()

---

## Extension Architecture

VeighNa's extension system relies on abstract base classes that define standard interfaces. Developers implement these interfaces to add new functionality.

### Bridging Concepts to Code

The following diagram maps high-level system components to their corresponding code entities in the `vnpy.trader` package.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        S1["TradingStrategy"]
        S2["ExchangeConnection"]
        S3["MarketDataFeed"]
        S4["DatabaseStorage"]
    end

    subgraph "CodeEntitySpace"
        C1["BaseApp<br/>vnpy.trader.app"]
        C2["BaseGateway<br/>vnpy.trader.gateway"]
        C3["BaseDatafeed<br/>vnpy.trader.datafeed"]
        C4["BaseDatabase<br/>vnpy.trader.database"]
    end

    S1 <--> C1
    S2 <--> C2
    S3 <--> C3
    S4 <--> C4
```

### Plugin Registration

Extensions are integrated into the execution runtime via the `MainEngine` orchestrator.

```mermaid
graph TD
    ME["MainEngine<br/>vnpy.trader.engine"]
    
    subgraph "RegistrationMethods"
        AG["add_gateway()"]
        AA["add_app()"]
    end

    ME --> AG
    ME --> AA

    G["GatewayClass"] --> AG
    A["AppClass"] --> AA
```

Sources: [vnpy/__init__.py:1-25](), [examples/veighna_trader/run.py:50-83]()

---

## Code Quality Standards

### Linting and Formatting

VeighNa uses `ruff` to enforce code style. The configuration targets Python 3.10 and includes rules for bugbear (`B`), pycodestyle (`E`, `W`), and pyflakes (`F`) [pyproject.toml:89-101]().
- **Command**: `ruff check .` [ .github/workflows/pythonapp.yml:35]()
- **Auto-fix**: `ruff check --fix .` [docs/community/info/contribution.md:76]()

### Static Type Checking

Strict type checking is enforced using `mypy` [pyproject.toml:103-116](). All new code should include type hints for parameters and return values.
- **Command**: `mypy vnpy` [ .github/workflows/pythonapp.yml:38]()

Sources: [pyproject.toml:88-116](), [.github/workflows/pythonapp.yml:35-39](), [docs/community/info/contribution.md:71-81]()

---

## Build and Localization System

VeighNa uses `hatchling` as its build backend [pyproject.toml:67-70](), which includes a custom build hook for processing internationalization files [pyproject.toml:82-84]().
- **Build Hook**: The script `vnpy/trader/locale/build_hook.py` automatically compiles `.po` translation files into `.mo` binary files during the wheel building process [pyproject.toml:83-84]().
- **Package Inclusion**: Compiled `.mo` files are explicitly included in distribution wheels [pyproject.toml:85-87]().

For details on adding translations, see [Internationalization and Localization](#7.4). For documentation generation specifics, see [Documentation Site Build](#7.5).

Sources: [pyproject.toml:67-87]()

---

## Continuous Integration (CI)

The project uses GitHub Actions to ensure code quality across all contributions on the `master` and `dev` branches [.github/workflows/pythonapp.yml:1-7]().

**Workflow Stages:**
1. **Checkout**: Clones the repository [.github/workflows/pythonapp.yml:20]().
2. **Setup**: Configures Python 3.13 [.github/workflows/pythonapp.yml:22-25]().
3. **Dependency Install**: Installs core, `alpha`, and `dev` dependencies [.github/workflows/pythonapp.yml:27-32]().
4. **Linting**: Runs `ruff check .` [.github/workflows/pythonapp.yml:35]().
5. **Type Check**: Runs `mypy vnpy` [.github/workflows/pythonapp.yml:38]().
6. **Test**: Runs pytest suite [.github/workflows/pythonapp.yml:41-42]().
7. **Build**: Verifies wheel compilation via `uv build` [.github/workflows/pythonapp.yml:44-45]().

Sources: [.github/workflows/pythonapp.yml:1-45]()

---

## Next Steps

- To build a trading strategy, proceed to [Creating Custom Strategies](#7.1).
- To connect to a new broker, proceed to [Creating Custom Gateways](#7.2).
- To understand the contribution process, proceed to [Contributing to VeighNa](#7.3).
- To update translation strings, proceed to [Internationalization and Localization](#7.4).
- To build the Sphinx documentation site, proceed to [Documentation Site Build](#7.5).

---

