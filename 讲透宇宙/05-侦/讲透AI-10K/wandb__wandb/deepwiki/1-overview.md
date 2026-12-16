<!-- source: DeepWiki mcp.deepwiki.com · repo wandb/wandb · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bumpversion.cfg](.bumpversion.cfg)
- [CHANGELOG.md](CHANGELOG.md)
- [CHANGELOG.unreleased.md](CHANGELOG.unreleased.md)
- [core/internal/version/version.go](core/internal/version/version.go)
- [tests/conftest.py](tests/conftest.py)
- [wandb/__init__.py](wandb/__init__.py)
- [wandb/__init__.pyi](wandb/__init__.pyi)
- [wandb/__init__.template.pyi](wandb/__init__.template.pyi)
- [wandb/cli/cli.py](wandb/cli/cli.py)
- [wandb/data_types.py](wandb/data_types.py)
- [wandb/env.py](wandb/env.py)
- [wandb/sdk/wandb_init.py](wandb/sdk/wandb_init.py)
- [wandb/sdk/wandb_login.py](wandb/sdk/wandb_login.py)
- [wandb/sdk/wandb_run.py](wandb/sdk/wandb_run.py)
- [wandb/sdk/wandb_settings.py](wandb/sdk/wandb_settings.py)
- [wandb/sdk/wandb_setup.py](wandb/sdk/wandb_setup.py)
- [wandb/util.py](wandb/util.py)
- [wandb/wandb_run.py](wandb/wandb_run.py)

</details>



The Weights & Biases (W&B) repository provides an SDK for machine learning experiment tracking, model versioning, and distributed training orchestration [wandb/__init__.py:1-10](). This documentation covers the implementation details of the W&B Python SDK, the Go-based service process (`wandb-core`), and supporting infrastructure.

This page introduces the repository structure, core concepts, and high-level architecture. For detailed information about specific subsystems, refer to the child pages:
- For architecture details, see [Architecture Overview](#1.1)
- For installation and usage guide, see [Getting Started](#1.2)
- For experimental clients and tools, see [Experimental Clients](#1.3)

---

## Purpose and Scope

The W&B SDK enables data scientists to instrument their training scripts with tracking capabilities. Users call `wandb.init()` to create a run, `wandb.log()` to record metrics, and `wandb.Artifact` to version datasets and models [wandb/__init__.py:31-42](). The SDK handles serialization, file uploads, system monitoring, and synchronization with the W&B backend.

Sources: [wandb/__init__.py:1-46](), [wandb/sdk/wandb_init.py:1-9]()

---

## Repository Structure

The repository is organized into language-specific directories:

| Directory | Language | Purpose |
|-----------|----------|---------|
| `wandb/` | Python | Public API, SDK core, data types, integrations [wandb/__init__.py:1-205]() |
| `core/` | Go | Service process for uploads, metrics collection, IPC |
| `gpu_stats/` | Rust | Low-level GPU hardware monitoring |

Sources: [wandb/__init__.py:1-205]()

---

## Core Concepts

### Run
A **Run** represents a single execution of a training script or experiment. Each run has a unique ID, belongs to a project, and tracks configuration hyperparameters (`config`), time-series metrics (`history`), final metric values (`summary`), and associated files [wandb/sdk/wandb_run.py:1-100]().

### Logging
The `wandb.log()` function records metrics, media, and structured data [wandb/__init__.py:90](). The following diagram maps natural language concepts to code entities in the logging pipeline:

```mermaid
graph LR
    UserCode["User Code<br/>run.log()"]
    LogFunc["wandb.log()<br/>wandb/__init__.py:90"]
    PreInit["PreInitCallable<br/>wandb/sdk/lib/preinit.py"]
    RunLog["Run.log()<br/>wandb/sdk/wandb_run.py"]
    InterfaceQueue["InterfaceQueue<br/>wandb/sdk/interface/interface_queue.py"]
    
    UserCode --> LogFunc
    LogFunc --> PreInit
    PreInit --> RunLog
    RunLog --> InterfaceQueue
```
Sources: [wandb/__init__.py:90](), [wandb/sdk/wandb_run.py:1-50](), [tests/conftest.py:32-35]()

### Artifacts
**Artifacts** provide versioned storage for datasets, models, and files [wandb/__init__.py:42](). They feature immutable version manifests, storage policies, and checksum verification [wandb/cli/cli.py:34-36]().

Sources: [wandb/__init__.py:42](), [wandb/cli/cli.py:34-36]()

---

## Three-Tier Architecture

The W&B SDK implements a three-tier architecture separating the Python user SDK, the Go service process (`wandb-core`), and the remote W&B backend. For a complete explanation, see [Architecture Overview](#1.1).

```mermaid
graph TB
    subgraph "Python SDK Tier"
        PyInit["wandb.init()<br/>wandb/sdk/wandb_init.py"]
        PyRun["Run<br/>wandb/sdk/wandb_run.py"]
        Interface["InterfaceQueue<br/>wandb/sdk/interface/interface_queue.py"]
    end
    
    subgraph "wandb-core Service Tier"
        CoreMain["main()<br/>core/cmd/wandb-core/main.go"]
        Handler["Handler<br/>core/pkg/server/handler.go"]
        Sender["Sender<br/>core/pkg/service/sender.go"]
    end
    
    subgraph "Backend Tier"
        Backend["W&B Backend / Cloud Storage"]
    end
    
    PyInit --> PyRun
    PyRun --> Interface
    Interface -->|"Protobuf/IPC"| CoreMain
    CoreMain --> Handler
    Handler --> Sender
    Sender -->|"HTTPS/GraphQL"| Backend
```

Sources: [wandb/sdk/wandb_init.py:1-55](), [wandb/sdk/wandb_run.py:1-100](), [tests/conftest.py:32-35]()

---

## Getting Started

To install the SDK, authenticate with your API key, and begin tracking your first machine learning experiment, refer to the quick start guide in [Getting Started](#1.2).

Sources: [wandb/__init__.py:31-37]()

---

## Experimental Clients

The repository contains experimental SDK implementations in Go, Rust, and C#, alongside specialized wrappers like `parquet-rust-wrapper` and the `xpu` Rust system-metrics crate. For details, see [Experimental Clients](#1.3).

Sources: [CHANGELOG.md:1-62]()

---

## Version and Compatibility

The current SDK version is defined as `0.30.1.dev1` [wandb/__init__.py:13](). Version synchronization is managed across Python and Go entry points [CHANGELOG.md:1-15]().

Sources: [wandb/__init__.py:13](), [CHANGELOG.md:1-15]()

---

