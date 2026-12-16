<!-- source: DeepWiki mcp.deepwiki.com · repo wandb/wandb · page 2 Python SDK · fetched 2026-11-19 -->

# Python SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/conftest.py](tests/conftest.py)
- [wandb/cli/cli.py](wandb/cli/cli.py)
- [wandb/data_types.py](wandb/data_types.py)
- [wandb/sdk/wandb_init.py](wandb/sdk/wandb_init.py)
- [wandb/sdk/wandb_login.py](wandb/sdk/wandb_login.py)
- [wandb/sdk/wandb_run.py](wandb/sdk/wandb_run.py)
- [wandb/sdk/wandb_settings.py](wandb/sdk/wandb_settings.py)
- [wandb/sdk/wandb_setup.py](wandb/sdk/wandb_setup.py)
- [wandb/util.py](wandb/util.py)

</details>



## Purpose and Scope

The Python SDK provides the primary user-facing interface for tracking machine learning experiments, logging metrics and artifacts, and managing run lifecycles within Weights & Biases. It exposes core functions like `wandb.init()` and `wandb.log()`, alongside data structures and configuration systems that abstract communication with the underlying `wandb-core` service.

This page provides a high-level overview of the Python SDK's core modules and architecture. For deep technical details, refer to the following child pages:
- [Initialization and Setup](#2.1) — Document `wandb.init()`, `wandb.setup()`, `wandb.login()` and the initialization lifecycle including resume, fork, and settings loading
- [Run Lifecycle](#2.2) — Detail the `Run` object's lifecycle from initialization through active logging to finishing, including state management and decorators
- [Configuration System](#2.3) — Explain `Settings` hierarchy, environment variables, config files, and the configuration cascade with validation
- [Data Types](#2.4) — Document `WBValue`, Media types (`Image`, `Video`, `Audio`), structured types (`Table`, `Histogram`), and interactive visualizations
- [Framework Integrations](#2.5) — Explain lazy loading integration system for PyTorch, TensorFlow, Keras, XGBoost, Metaflow and other ML frameworks
- [Console and Terminal Output](#2.6) — Document console capture, redirect, printer/progress rendering, and terminal error reporting in the Python SDK

---

## SDK Architecture Overview

The Python SDK bridges high-level user code with the asynchronous Go-based `wandb-core` backend via an internal message passing queue and IPC layer.

```mermaid
graph TB
    subgraph "User Code Space"
        Init["wandb.init()"]
        Log["run.log()"]
        Config["run.config"]
    end

    subgraph "Python SDK Entities"
        WandbInit["wandb_init.py:_WandbInit"]
        WandbRun["wandb_run.py:Run"]
        WandbConfig["wandb_config.py:Config"]
        Settings["wandb_settings.py:Settings"]
        Setup["wandb_setup.py:_WandbSetup"]
    end

    subgraph "IPC & Communication"
        InterfaceQueue["interface_queue.py:InterfaceQueue"]
        SendManager["sender.py:SendManager"]
    end

    subgraph "Backend"
        CoreService["wandb-core Service"]
    end

    Init --> WandbInit
    Log --> WandbRun
    Config --> WandbConfig

    WandbInit --> Setup
    WandbInit --> Settings
    WandbInit --> WandbRun
    WandbRun --> InterfaceQueue
    InterfaceQueue --> SendManager
    SendManager --> CoreService
```

Sources: [wandb/sdk/wandb_init.py:158-198](), [wandb/sdk/wandb_setup.py:89-116](), [wandb/sdk/wandb_settings.py:61-103]()

---

## 2.1 Initialization and Setup

The initialization lifecycle manages global state, authentication credentials, and run establishment. It is coordinated through `wandb.setup()`, `wandb.login()`, and `wandb.init()`.

For details on configuration loading, resume states, process forks, and backend service connection during startup, see [Initialization and Setup](#2.1).

```mermaid
graph LR
    Setup["wandb.setup()"] --> Login["wandb.login()"]
    Login --> Init["wandb_init.py:_WandbInit"]
    Init --> Settings["wandb_settings.py:Settings"]
    Settings --> Run["wandb_run.py:Run"]
```

Sources: [wandb/sdk/wandb_init.py:1-198](), [wandb/sdk/wandb_setup.py:89-116](), [wandb/sdk/wandb_login.py:20-123]()

---

## 2.2 Run Lifecycle

The `Run` class tracks experiment execution from creation through metric recording to final teardown. It implements state tracking, decorators for safeguarding execution, and message transmission.

For details on run states, active logging methods, decorators, and exit hooks, see [Run Lifecycle](#2.2).

Sources: [wandb/sdk/wandb_run.py:143-240]()

---

## 2.3 Configuration System

The configuration architecture relies on Pydantic-backed `Settings` models and hierarchical cascades. It aggregates configuration data from default values, files, environment variables, runtime detection, and explicit arguments.

For details on the settings hierarchy, environment overrides, and validation mechanics, see [Configuration System](#2.3).

Sources: [wandb/sdk/wandb_settings.py:61-183]()

---

## 2.4 Data Types

The SDK provides specialized classes inheriting from `WBValue` for logging rich, structured data and media assets (such as images, audio, video, tables, and histograms) directly to W&B runs.

For details on media serialization, structured tables, and custom visualizations, see [Data Types](#2.4).

Sources: [wandb/data_types.py:1-68]()

---

## 2.5 Framework Integrations

To reduce startup overhead, the SDK utilizes lazy-loading integration modules that hook into popular machine learning libraries (PyTorch, TensorFlow, Keras, XGBoost, Metaflow, etc.) only when they are imported or utilized.

For details on the lazy loading import hook system and framework bindings, see [Framework Integrations](#2.5).

Sources: [wandb/util.py:136-187]()

---

## 2.6 Console and Terminal Output

Console and terminal management involves capturing standard output and error streams, formatting progress bars via `printer.py`, and handling terminal error redirection.

For details on stream redirection, progress rendering, and error reporting, see [Console and Terminal Output](#2.6).

Sources: [wandb/sdk/wandb_settings.py:156-173]()

---

