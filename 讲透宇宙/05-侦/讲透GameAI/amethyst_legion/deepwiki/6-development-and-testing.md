<!-- source: DeepWiki mcp.deepwiki.com · repo amethyst/legion · page 6 Development and Testing · fetched 2026-11-12 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ci.yml
- .gitignore
- src/internals/systems/resources.rs
- src/systems.rs
- tests/query_api.rs
- tests/world_api.rs

</details>



This document provides an overview of Legion's development practices, testing infrastructure, and quality assurance processes. It covers the testing strategy, continuous integration pipeline, and build system configuration that ensures Legion's reliability and performance across different platforms and use cases.

For detailed information about specific testing approaches, see [Testing Strategy](#6.1). For performance validation and benchmarking details, see [Performance and Benchmarking](#6.2). For build configuration and CI setup, see [Build System and CI](#6.3).

## Development Philosophy

Legion follows a comprehensive testing strategy that emphasizes:

- **Cross-platform compatibility** - Testing on Windows, macOS, and Linux
- **Multi-toolchain validation** - Supporting stable, beta, and nightly Rust versions  
- **Feature-gated testing** - Ensuring optional features work correctly in isolation
- **Performance validation** - Stress testing and benchmarking critical operations
- **API contract validation** - Comprehensive testing of public interfaces

## Testing Infrastructure Overview

Legion's testing infrastructure is built around cargo's native testing framework, extended with feature-specific testing and parallel execution validation.

### Test Organization Structure

```mermaid
graph TB
    subgraph "Test Categories"
        UT["Unit Tests<br/>(inline in modules)"]
        IT["Integration Tests<br/>(tests/ directory)"]
        DT["Documentation Tests<br/>(embedded in docs)"]
    end
    
    subgraph "Integration Test Files"
        QA["query_api.rs<br/>Query System Tests"]
        WA["world_api.rs<br/>World Management Tests"]
        SA["systems_api.rs<br/>System Execution Tests"]
    end
    
    subgraph "Feature Testing"
        PF["parallel Feature Tests"]
        SF["serialize Feature Tests"] 
        EF["crossbeam-events Tests"]
        CF["codegen Macro Tests"]
    end
    
    IT --> QA
    IT --> WA  
    IT --> SA
    
    QA --> PF
    WA --> EF
    SA --> CF
    
    UT -.->|"validates"| "Component Storage"
    UT -.->|"validates"| "Resource Management"
    UT -.->|"validates"| "Query Logic"
    
    style PF fill:#e1f5fe
    style SF fill:#f3e5f5
    style EF fill:#e8f5e8
    style CF fill:#fff3e0
```

Sources: [tests/query_api.rs:1-512](), [tests/world_api.rs:1-351](), [src/internals/systems/resources.rs:444-483]()

## Continuous Integration Pipeline

Legion uses GitHub Actions to provide comprehensive CI/CD validation across multiple dimensions.

### CI Pipeline Architecture

```mermaid
graph TD
    subgraph "Trigger Events"
        PR["Pull Request"]
        PM["Push to main/master"]  
        BS["Bors Staging/Trying"]
    end
    
    subgraph "Build Matrix"
        subgraph "Operating Systems"
            UB["ubuntu-latest"]
            WIN["windows-latest"] 
            MAC["macos-latest"]
        end
        
        subgraph "Rust Toolchains"
            ST["stable"]
            BT["beta"]
            NT["nightly"]
        end
    end
    
    subgraph "Validation Steps"
        TC["Toolchain Installation"]
        FC["Format Check<br/>(rustfmt)"]
        CC["Clippy Linting"]
        FT["Feature Testing<br/>(cargo hack)"]
    end
    
    subgraph "Test Execution"
        WT["Workspace Tests"]
        EF["Each Feature Tests"]
        PT["Parallel Tests"]
    end
    
    PR --> TC
    PM --> TC
    BS --> TC
    
    TC --> FC
    FC --> CC
    CC --> FT
    FT --> WT
    WT --> EF
    EF --> PT
    
    UB -.->|"runs on"| TC
    WIN -.->|"runs on"| TC
    MAC -.->|"runs on"| TC
    
    ST -.->|"tested with"| TC
    BT -.->|"tested with"| TC
    NT -.->|"tested with"| TC
```

Sources: [.github/workflows/ci.yml:1-76]()

The CI pipeline implements several key validation stages:

| Stage | Command | Purpose |
|-------|---------|---------|
| Format Check | `cargo +nightly fmt --all -- --check` | Ensures consistent code formatting |
| Linting | `cargo +nightly clippy -Z unstable-options --workspace --all-targets --all-features` | Static analysis and code quality |
| Feature Testing | `cargo hack test --workspace --each-feature` | Validates each feature in isolation |
| Build Matrix | 3 OS × 3 toolchains = 9 combinations | Cross-platform compatibility |

Sources: [.github/workflows/ci.yml:52-60]()

## Test Component Ecosystem

Legion's tests use a standardized set of component types that represent common game development patterns:

### Standard Test Components

```mermaid
graph LR
    subgraph "Transform Components"
        POS["Pos(f32, f32, f32)<br/>Position"]
        ROT["Rot(f32, f32, f32)<br/>Rotation"] 
        SCL["Scale(f32, f32, f32)<br/>Scale"]
    end
    
    subgraph "Physics Components"
        VEL["Vel(f32, f32, f32)<br/>Velocity"]
        ACC["Accel(f32, f32, f32)<br/>Acceleration"]
    end
    
    subgraph "Metadata Components"
        MOD["Model(u32)<br/>Model ID"]
        STC["Static<br/>Marker Component"]
    end
    
    subgraph "Test Scenarios"
        QT["Query Tests"]
        WT["World Tests"] 
        ST["System Tests"]
    end
    
    POS --> QT
    ROT --> QT
    VEL --> WT
    MOD --> ST
    STC --> ST
    
    QT -.->|"validates"| "Read/Write Operations"
    WT -.->|"validates"| "Entity Lifecycle"
    ST -.->|"validates"| "System Execution"
```

Sources: [tests/query_api.rs:10-23](), [tests/world_api.rs:5-18]()

## Feature-Gated Testing Strategy

Legion extensively uses Cargo features to provide optional functionality, and the testing strategy reflects this modular approach:

### Feature Test Matrix

| Feature | Test Coverage | Key Validations |
|---------|---------------|-----------------|
| `parallel` | Parallel query execution, atomic operations | `par_for_each_chunk_mut`, `AtomicUsize` coordination |
| `crossbeam-events` | Event system integration | Entity removal notifications, channel communication |
| `serialize` | World state persistence | Component serialization, entity ID stability |
| `extended-tuple-impls` | Extended tuple support | Resource access with large tuple sizes |

The parallel feature testing demonstrates sophisticated validation of concurrent operations:

```rust
// Example from parallel testing
#[cfg(feature = "parallel")]
let count = AtomicUsize::new(0);
query.par_for_each_chunk_mut(&mut world, |chunk| {
    for (entity, pos) in chunk.into_iter_entities() {
        count.fetch_add(1, Ordering::SeqCst);
    }
});
```

Sources: [tests/query_api.rs:115-143](), [tests/world_api.rs:280-308]()

## Quality Assurance Practices

### Code Quality Tools

Legion employs multiple static analysis tools to maintain code quality:

- **rustfmt** - Automated code formatting with nightly toolchain features
- **clippy** - Comprehensive linting with all features enabled
- **cargo hack** - Feature combination testing to prevent feature interaction bugs

### Performance and Stress Testing

The test suite includes stress testing scenarios designed to validate performance under load:

```rust
// Stress test example - lots_of_deletes
#[test]
fn lots_of_deletes() {
    for _ in 0..10000 {
        let mut world = World::default();
        world.extend(components).to_vec();
        // World automatically dropped, testing cleanup performance
    }
}
```

Sources: [tests/world_api.rs:313-324]()

### Change Detection Validation

Legion includes comprehensive testing of its change detection system, ensuring that systems only process entities when their components have actually changed:

```rust
// Change detection testing
let mut query = <(Entity, Write<Pos>)>::query()
    .filter(maybe_changed::<Pos>());
    
// First iteration processes all entities
// Second iteration processes none (no changes)
```

Sources: [tests/query_api.rs:355-388](), [tests/query_api.rs:390-425]()

This comprehensive testing strategy ensures Legion maintains high reliability and performance across all supported platforms and feature combinations, providing confidence for production game development scenarios.

---

