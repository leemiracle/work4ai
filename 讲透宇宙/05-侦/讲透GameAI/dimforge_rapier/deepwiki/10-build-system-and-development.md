<!-- source: DeepWiki mcp.deepwiki.com · repo dimforge/rapier · page 10 Build System and Development · fetched 2026-11-12 -->

# Build System and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ARCHITECTURE.md
- CODE_OF_CONDUCT.md
- CONTRIBUTING.md
- README.md

</details>



This document provides a high-level overview of Rapier's build and development system. It introduces how the various crates are organized into a Cargo workspace, the shared source approach that enables compile-time dimension and precision variants, feature flag usage for controlling optional capabilities and performance optimizations, and the continuous integration and documentation workflows that support a robust development cycle.

For detailed technical information on each topic, please refer to the linked child pages:
- [Workspace Structure and Dependencies](#10.1) for workspace membership and external crate usage.
- [Feature Flags and Compilation Options](#10.2) for the comprehensive list of Cargo features.
- [CI/CD Pipeline and Testing](#10.3) for GitHub Actions workflows and quality assurance.
- [Documentation Website](#10.4) for the website build system and user guide management.

---

## Workspace Structure and Organization

Rapier is organized as a multi-crate Cargo workspace located at the repository root. It includes multiple core physics engine crates, extension crates for robotics and mesh loading, testbed applications, language bindings, and example scenes.

### Workspace Crate Categories:
| Category            | Crates / Paths              | Purpose                               |
|---------------------|-----------------------------|-------------------------------------|
| **Core Physics**    | `crates/rapier2d` <br> `crates/rapier3d` <br> `crates/rapier2d-f64` <br> `crates/rapier3d-f64` | 2D/3D physics engines with 32- or 64-bit floats |
| **Extension Crates**| `crates/rapier3d-urdf` <br> `crates/rapier3d-mjcf` <br> `crates/rapier3d-meshloader` | Robot importers and mesh loading    |
| **Testbeds**        | `crates/rapier_testbed2d` <br> `crates/rapier_testbed3d` | Interactive 2D/3D simulation viewers |
| **Bindings**        | `bindings/python` <br> `bindings/c` <br> `bindings/typescript` <br> `bindings/bevy_rapier` | Language bindings for Python, C/C++, JavaScript/TypeScript, and the Bevy game engine |

### Key Source Layout:
- `src/` contains the core physics engine implementation shared by all four main crates.
- `src_testbed/` hosts shared source for the testbed applications.
- `examples2d/` and `examples3d/` provide illustrative scenes and demos.
- `benchmarks2d/` and `benchmarks3d/` facilitate performance testing and regression.

### Workspace Member Dependency Diagram

```mermaid
graph TB
    subgraph "Shared Source"
        LIBRS["src/lib.rs"]
        TBRS["src_testbed/lib.rs"]
    end

    subgraph "Core Physics Crates"
        R2D["rapier2d"]
        R3D["rapier3d"]
        R2D64["rapier2d-f64"]
        R3D64["rapier3d-f64"]
    end

    subgraph "Extension Crates"
        URDF["rapier3d-urdf"]
        MJCF["rapier3d-mjcf"]
        MESH["rapier3d-meshloader"]
    end

    subgraph "Testbeds & Examples"
        TB2D["rapier_testbed2d"]
        TB3D["rapier_testbed3d"]
        EX2D["examples2d"]
        EX3D["examples3d"]
    end

    LIBRS -->|"Compile with dim2+f32"| R2D
    LIBRS -->|"Compile with dim3+f32"| R3D
    LIBRS -->|"Compile with dim2+f64"| R2D64
    LIBRS -->|"Compile with dim3+f64"| R3D64

    R3D --> URDF
    R3D --> MJCF
    R3D --> MESH

    TBRS --> TB2D
    TBRS --> TB3D

    R2D --> TB2D
    R3D --> TB3D
    TB2D --> EX2D
    TB3D --> EX3D
```

Sources: [Cargo.toml:1-23](), [examples3d/Cargo.toml:28-41](), [examples2d/Cargo.toml:25-30]()

---

## Shared Source and Compilation Variants

Rapier's core physics engine code is implemented once in the `src/lib.rs` source tree and compiled into four distinct crates based on dimensionality (`dim2` vs `dim3`) and floating-point precision (`f32` vs `f64`).

**This design supports:**
- Zero code duplication of core physics logic.
- Easy maintenance and feature parity across all variants.
- Conditional compilation via Cargo features that toggle dimensionality and precision at build time.

The testbeds follow a similar pattern using `src_testbed/lib.rs`, which contains shared code with conditional compilation to support 2D and 3D variants.

### Compilation Flow Diagram:

```mermaid
graph LR
    subgraph "Implementation Source"
        SRC["src/lib.rs"]
        TESTBED_SRC["src_testbed/lib.rs"]
    end
    
    subgraph "Dimension Flag"
        DIM2["dim2 feature"]
        DIM3["dim3 feature"]
    end
    
    subgraph "Precision Flag"
        F32["f32 (default)"]
        F64["f64 feature"]
    end
    
    subgraph "Output Crates"
        R2D["rapier2d"]
        R3D["rapier3d"]
        R2D64["rapier2d-f64"]
        R3D64["rapier3d-f64"]
    end

    SRC --> DIM2
    SRC --> DIM3

    DIM2 --> F32 --> R2D
    DIM3 --> F32 --> R3D
    DIM2 --> F64 --> R2D64
    DIM3 --> F64 --> R3D64
```

One concrete example of this shared pattern is the `GraphicsManager` in the testbed code (`src_testbed/graphics.rs`), which uses `#[cfg(feature = "dim2")]` and `#[cfg(feature = "dim3")]` to switch implementations while exposing the same API.

Sources: [src_testbed/graphics.rs:11-14](), [Cargo.toml:29-45]()

---

## Feature Flags and Optional Compilation

Rapier employs Cargo feature flags to enable or disable optional functionality and performance optimizations, allowing customizable builds for different use cases.

### Notable Feature Flags Include:
- **`parallel`**: Enables multithreaded physics stepping using the `rayon` thread pool, accelerating broad phase, narrow phase, and constraint solving on multi-core systems.
- **`simd-stable` / `simd-nightly`**: Turns on SIMD vectorization for collision detection and constraint solving, leveraging 128-bit or wider CPU instructions when available.
- **`serde-serialize`**: Adds `serde` support for serializing/deserializing physics objects like rigid bodies and colliders.
- **`enhanced-determinism`**: Ensures strict cross-platform deterministic results by using the `libm` math library for floating-point operations.
- **`debug-render`**: Adds debug rendering hooks for testbed visualization and debugging.
- **`fem`**: Activates the experimental finite element method solver for soft bodies.
- **`block-solver`**: Uses the block sparse solver for constraint resolution.
- **`unsync-callbacks`**: Disables synchronization for event callbacks to improve performance in single-threaded contexts.
- **`profiler_ui`**: Enables the profiling UI integration in the testbed.

Detailed descriptions and the full list of features and their interdependencies are covered in the child page [Feature Flags and Compilation Options](#10.2).

Sources: [examples3d/Cargo.toml:9-14](), [examples2d/Cargo.toml:9-14](), [Cargo.toml:92-93]()

---

## Continuous Integration and Testing Pipeline

Rapier's CI/CD setup is automated mainly through GitHub Actions workflows defined in `.github/workflows/rapier-ci-build.yml`. This pipeline covers:

1. **Code Quality Checks**
   - Formatting enforcement using `cargo fmt`.
   - Linting with `clippy`.
   - Documentation generation using `cargo doc`.
2. **Cross-Compilation Validation**
   - Building for native Linux targets.
   - Building to WASM targets (`wasm32-unknown-unknown`).
   - Cross-compiling for embedded targets like `thumbv7em-none-eabihf` with and without the `alloc` feature.
3. **Comprehensive Testing**
   - Running the full test suite on multiple feature combinations (SIMD enabled/disabled, parallel enabled/disabled, determinism checks).
   - Running benchmarks to detect regressions.
4. **Bindings and Examples Validation**
   - Testing language bindings (Python, C, TypeScript).
   - Running the testbed examples in 2D and 3D.
5. **Documentation Checks**
   - Validating user guide snippet compilation.
   - Running typo checks.

This robust CI/CD pipeline helps maintain codebase quality, ensures cross-platform compatibility, and reduces regressions.

Further information is available in the child topic [CI/CD Pipeline and Testing](#10.3).

Sources: [.github/workflows/rapier-ci-build.yml:13-134]()

---

## Documentation Website

The Rapier project hosts a documentation website built with Docusaurus 3 located in the `website/` directory. This site serves as the user guide and API reference for Rapier.

Key features of the website system:
- The user guides are written in Markdown with code snippets organized in the `website/docs-examples` directory.
- The documentation supports both 2D and 3D variants with tailored examples and snippets.
- Automated snippet compilation checks guarantee code samples remain up to date.
- Custom Docusaurus plugins inject additional functionality for embedding demonstrations and interactive examples.
- The website build integrates demo build scripts and deployment automation to GitHub Pages.

Development contributions involving documentation follow a dedicated workflow to ensure sample correctness and site consistency.

The child page [Documentation Website](#10.4) covers more details about the website infrastructure.

Sources: [CONTRIBUTING.md:31-53](), [website/README.md]()

---

# Summary

This page provided a bird’s-eye view over Rapier’s build system and development environment, focusing on the multi-crate workspace layout, the shared source pattern enabling multiple physics variants, feature flags for tuning builds, and the CI/CD pipeline ensuring high code quality.

To dive deeper, please consult the respective child pages:
- [Workspace Structure and Dependencies](#10.1)
- [Feature Flags and Compilation Options](#10.2)
- [CI/CD Pipeline and Testing](#10.3)
- [Documentation Website](#10.4)

---

# References

- Workspace and dependency layout: [Cargo.toml:1-23](), [examples3d/Cargo.toml:28-41](), [examples2d/Cargo.toml:25-30]()
- Shared source and compilation variants: [src_testbed/graphics.rs:11-14](), [Cargo.toml:29-45]()
- Feature flags: [examples3d/Cargo.toml:9-14](), [examples2d/Cargo.toml:9-14](), [Cargo.toml:92-93]()
- CI/CD workflows: [.github/workflows/rapier-ci-build.yml:13-134]()
- Documentation website and contribution guide: [CONTRIBUTING.md:31-53]()

Sources: as listed above

---

