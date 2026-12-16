<!-- source: DeepWiki mcp.deepwiki.com · repo matplotlib/matplotlib · page 4 Configuration System · fetched 2026-11-19 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/matplotlib/__init__.py](lib/matplotlib/__init__.py)
- [lib/matplotlib/mpl-data/matplotlibrc](lib/matplotlib/mpl-data/matplotlibrc)
- [lib/matplotlib/mpl-data/stylelib/classic.mplstyle](lib/matplotlib/mpl-data/stylelib/classic.mplstyle)
- [lib/matplotlib/rcsetup.py](lib/matplotlib/rcsetup.py)
- [lib/matplotlib/tests/test_cycles.py](lib/matplotlib/tests/test_cycles.py)
- [lib/matplotlib/tests/test_rcparams.py](lib/matplotlib/tests/test_rcparams.py)

</details>



## Purpose and Scope

Matplotlib's configuration architecture provides hierarchical control over plot appearance, behavior, backend selection, and runtime options. The system bridges user-facing configuration files, style sheets, and environment variables with core rendering and plotting components through validated dictionaries and runtime context managers. 

This page serves as a high-level overview of the configuration subsystem. For detailed technical specifications, refer to the child pages:
- [rcParams and Configuration Loading](#4.1) — rcParams system, `matplotlibrc` parsing, style sheets, and runtime modification.
- [Validation and Backend Selection](#4.2) — Parameter validation in `rcsetup`, backend resolution logic, and environment variables.
- [Utility Modules](#4.3) — `cbook` utilities, `mlab` numerical functions, `_api` deprecation machinery, docstring helpers, and typing stubs.

---

## Configuration Architecture Overview

The configuration system centers around global state dictionaries (`rcParams`, `rcParamsDefault`), configuration file locators, validation rules, and runtime context managers defined across `[lib/matplotlib/__init__.py]()` and `[lib/matplotlib/rcsetup.py]()`.

Title: Configuration System Architecture Bridge
```mermaid
graph TD
    subgraph "Natural Language Space"
        ConfigLoading["Configuration Loading & Files"]
        Validation["Type & Value Validation"]
        RuntimeControl["Runtime Contexts & Styles"]
    end
    
    subgraph "Code Entity Space"
        init["lib/matplotlib/__init__.py"]
        rcsetup["lib/matplotlib/rcsetup.py"]
        matplotlibrc["lib/matplotlib/mpl-data/matplotlibrc"]
        style["lib/matplotlib/style/core.py"]
    end
    
    ConfigLoading --> init
    ConfigLoading --> matplotlibrc
    Validation --> rcsetup
    RuntimeControl --> init
    RuntimeControl --> style
```
Sources: `[lib/matplotlib/__init__.py:110-135](), [lib/matplotlib/rcsetup.py:1-15]()`

---

## 4.1. rcParams and Configuration Loading

The configuration state is stored in the `RcParams` class (`[lib/matplotlib/__init__.py:664-829]()`), which extends `MutableMapping` to enforce validation upon assignment. Configuration is loaded from default templates, project-level `matplotlibrc` files, and user configuration directories (`[lib/matplotlib/__init__.py:580-658]()`).

Additionally, Matplotlib supports style sheets (stored in `lib/matplotlib/mpl-data/stylelib/` or user directories) which can be applied globally or temporarily via context managers to override default rc parameters.

For details, see [rcParams and Configuration Loading](#4.1).

Sources: `[lib/matplotlib/__init__.py:580-829]()`, `[lib/matplotlib/mpl-data/matplotlibrc:1-70]()`

---

## 4.2. Validation and Backend Selection

Every setting in `rcParams` is bound to a validator function located in `[lib/matplotlib/rcsetup.py]()`. Validators such as `validate_bool`, `validate_float`, `validate_color`, and `ValidateInStrings` guarantee type safety and valid bounds before parameters are committed.

Backend selection is handled during initialization, evaluating `MPLBACKEND` environment variables, explicit `matplotlib.use()` calls, and `rcParams['backend']` settings through a deferred sentinel mechanism (`[lib/matplotlib/rcsetup.py:270-279]()`).

Title: Configuration Loading and Validation Pipeline
```mermaid
graph LR
    File["matplotlib_fname()"] --> Parse["rc_params_from_file()"]
    Parse --> RcParams["RcParams"]
    RcParams --> Validate["rcsetup._validators"]
    Validate --> Apply["_set()"]
```
Sources: `[lib/matplotlib/__init__.py:616-778](), [lib/matplotlib/rcsetup.py:37-190]()`

For details, see [Validation and Backend Selection](#4.2).

Sources: `[lib/matplotlib/__init__.py:82-84](), [lib/matplotlib/rcsetup.py:37-210]()`

---

## 4.3. Utility Modules

Matplotlib includes shared internal utility modules that support the configuration system and general library operations. These include `cbook` for container and helper utilities, `mlab` for numerical functions, `_api` for versioning and deprecation warnings, and type stub files ensuring static analysis support.

For details, see [Utility Modules](#4.3).

Sources: `[lib/matplotlib/__init__.py:138-165]()`

---

