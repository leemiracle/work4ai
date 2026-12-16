<!-- source: DeepWiki mcp.deepwiki.com · repo gfx-rs/wgpu · page 1 Overview · fetched 2026-11-18 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.deny.toml](.deny.toml)
- [.github/workflows/changelog.yml](.github/workflows/changelog.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/cts.yml](.github/workflows/cts.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/generate.yml](.github/workflows/generate.yml)
- [.github/workflows/lazy.yml](.github/workflows/lazy.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/shaders.yml](.github/workflows/shaders.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [naga-cli/Cargo.toml](naga-cli/Cargo.toml)
- [naga/Cargo.toml](naga/Cargo.toml)
- [naga/fuzz/Cargo.toml](naga/fuzz/Cargo.toml)
- [renovate.json](renovate.json)
- [wgpu-core/Cargo.toml](wgpu-core/Cargo.toml)
- [wgpu-core/src/conv.rs](wgpu-core/src/conv.rs)
- [wgpu-core/src/instance.rs](wgpu-core/src/instance.rs)
- [wgpu-core/src/lib.rs](wgpu-core/src/lib.rs)
- [wgpu-core/src/validation.rs](wgpu-core/src/validation.rs)
- [wgpu-hal/Cargo.toml](wgpu-hal/Cargo.toml)
- [wgpu-types/Cargo.toml](wgpu-types/Cargo.toml)
- [wgpu-types/src/lib.rs](wgpu-types/src/lib.rs)
- [wgpu/Cargo.toml](wgpu/Cargo.toml)
- [wgpu/src/lib.rs](wgpu/src/lib.rs)

</details>



This document provides a high-level introduction to the `wgpu` repository, its purpose, organizational structure, and the relationships between its major components. `wgpu` is a cross-platform, safe, pure-Rust implementation of the WebGPU standard [w/src/lib.rs:1-8](). It serves as the graphics foundation for major projects including Firefox, Servo, and Deno [README.md:8-10]().

For detailed information about specific subsystems, refer to the child pages:
- **[Architecture](#1.1)** — Detailed breakdown of the layered architecture, hardware abstraction, and bridging crates.
- **[Crates Overview](#1.2)** — Comprehensive inventory and description of all workspace crates.
- **[Getting Started](#1.3)** — Setup guide, feature flags, and introductory rendering examples.

---

## Purpose and Scope

`wgpu` provides a safe and ergonomic public Rust API (`wgpu` crate) that mirrors the WebGPU standard while exposing powerful native extensions [wgpu/src/lib.rs:1-6](). The repository contains everything required to compile, validate, and execute graphics and compute workloads across multiple operating systems and hardware backends.

The repository contains:
- The **`wgpu`** public API and **`wgpu-core`** validation/logic engine [wgpu/src/lib.rs:11-12](), [wgpu-core/Cargo.toml:2-5]().
- The **`wgpu-hal`** unsafe hardware abstraction layer supporting Vulkan, Metal, DX12, and OpenGL [README.md:8-10](), [wgpu-hal/Cargo.toml:2-5]().
- The **`naga`** shader compiler and validator for cross-compiling WGSL, SPIR-V, and GLSL [naga/Cargo.toml:2-5]().
- Extensive developer tooling, test harnesses (`cts_runner`), bindings (`deno_webgpu`), and trace replay utilities (`player`) [Cargo.toml:3-33]().

Sources: [wgpu/src/lib.rs:1-7](), [README.md:8-10](), [Cargo.toml:3-33]()

---

## Architecture

The `wgpu` architecture is organized into distinct functional layers that isolate safe application code from unsafe native graphics drivers. 

```mermaid
graph TD
    subgraph "Application Layer"
        APP["Application Code"]
    end
    
    subgraph "Public API Layer"
        WGPU["wgpu crate<br/>wgpu::Instance / wgpu::Device"]
    end
    
    subgraph "Core Implementation Layer"
        CORE["wgpu-core crate<br/>Validation & Resource Tracking"]
    end
    
    subgraph "Hardware Abstraction Layer"
        HAL["wgpu-hal crate<br/>wgpu_hal::Api"]
    end
    
    subgraph "Native Backends"
        VK["Vulkan (ash)"]
        MTL["Metal (objc2)"]
        DX12["DirectX 12 (windows)"]
        GLES["OpenGL / GLES (glow)"]
    end
    
    subgraph "Shader Compiler"
        NAGA["naga crate<br/>Module IR & Validator"]
    end

    APP --> WGPU
    WGPU --> CORE
    CORE --> HAL
    CORE --> NAGA
    HAL --> VK
    HAL --> MTL
    HAL --> DX12
    HAL --> GLES
```

For a comprehensive explanation of the public API, `wgpu-core`, `wgpu-hal`, native backends, `naga`, `wgpu-naga-bridge`, `naga-types`, and `wgpu-sync`, see [Architecture](#1.1).

Sources: [wgpu/src/lib.rs:11-12](), [wgpu-core/src/instance.rs:90-121](), [wgpu-hal/Cargo.toml:72-169]()

---

## Crates Overview

The workspace is structured into core public APIs, backend implementation layers, shader compiler tools, and integration test utilities [Cargo.toml:3-33](). 

| Crate | Role | Path |
|-------|------|------|
| `wgpu` | Public-facing safe API | [wgpu/]() [Cargo.toml:31]() |
| `wgpu-core` | Validation, state management, and resource tracking | [wgpu-core/]() [Cargo.toml:22]() |
| `wgpu-hal` | Unsafe hardware abstraction layer | [wgpu-hal/]() [Cargo.toml:26]() |
| `wgpu-types` | Shared backend-agnostic types | [wgpu-types/]() [Cargo.toml:30]() |
| `naga` | Shader compiler and translation engine | [naga/]() [Cargo.toml:16]() |

For a complete inventory and description of all workspace crates (including `naga-cli`, `wgpu-naga-bridge`, `wgpu-sync`, `deno_webgpu`, `cts_runner`, `player`, and `xtask`), see [Crates Overview](#1.2).

Sources: [Cargo.toml:3-33](), [wgpu-types/src/lib.rs:1-3]()

---

## Getting Started

Using `wgpu` in an application begins with adding it as a dependency, configuring platform-specific feature flags, instantiating an [`Instance`], requesting an [`Adapter`], and initializing a [`Device`] and [`Queue`].

```rust
let instance = wgpu::Instance::new(&wgpu::InstanceDescriptor::default());
// Request an adapter for rendering/compute
```

For a step-by-step walkthrough of dependency setup, feature flags, instance/adapter creation, rendering a triangle, and exploring bundled examples, see [Getting Started](#1.3).

Sources: [wgpu/src/lib.rs:10-15](), [README.md:12-25]()

---

