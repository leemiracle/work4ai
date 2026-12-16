<!-- source: DeepWiki mcp.deepwiki.com · repo amethyst/legion · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Cargo.toml
- readme.md
- src/lib.rs
- src/query.rs
- src/storage.rs

</details>



## Purpose and Scope

This document provides a comprehensive introduction to the Legion ECS (Entity Component System) library, covering its core architecture, key features, and how its various subsystems integrate together. Legion is a high-performance ECS framework designed primarily for game development in Rust, emphasizing minimal boilerplate while providing advanced features like parallel execution and serialization.

For detailed information about specific subsystems, see [Core ECS Concepts](#2), [System Execution](#3), [Advanced Features](#4), and [Internal Architecture](#5).

## What is Legion

Legion is a feature-rich, high-performance Entity Component System library that implements the archetype-based storage model. It provides a complete framework for organizing game logic around entities (unique identifiers), components (data), and systems (behavior), with automatic parallelization and advanced query capabilities.

**Core Design Principles:**
- **Performance First**: Optimized for cache-friendly memory access patterns
- **Safety**: Compile-time and runtime safety guarantees for concurrent access
- **Ergonomics**: Minimal boilerplate through procedural macros and intuitive APIs
- **Modularity**: Optional features allow users to include only what they need

Sources: [Cargo.toml:1-11](), [src/lib.rs:3-4](), [readme.md:12]()

## Core Architecture Overview

Legion's architecture is built around several key abstractions that work together to provide efficient entity-component management:

### High-Level System Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        World["World"]
        Entity["Entity"]
        Query["Query<T>"]
        Schedule["Schedule"]
    end
    
    subgraph "Data Management"
        Archetype["Archetype"]
        ComponentStorage["ComponentStorage"]
        EntityStore["EntityStore"]
        Resources["Resources"]
    end
    
    subgraph "Execution Layer"
        SystemBuilder["SystemBuilder"]
        Executor["Executor"]
        CommandBuffer["CommandBuffer"]
        SubWorld["SubWorld"]
    end
    
    subgraph "Storage Layer"
        PackedStorage["PackedStorage"]
        ComponentSlice["ComponentSlice"]
        SliceVec["SliceVec"]
    end
    
    World -->|"contains"| EntityStore
    World -->|"organizes"| Archetype
    Entity -->|"stored in"| Archetype
    Archetype -->|"backed by"| ComponentStorage
    ComponentStorage -->|"implements"| PackedStorage
    
    Query -->|"operates on"| Archetype
    Query -->|"returns"| ComponentSlice
    
    Schedule -->|"contains"| SystemBuilder
    SystemBuilder -->|"executed by"| Executor
    Executor -->|"creates"| SubWorld
    Executor -->|"uses"| CommandBuffer
    
    SubWorld -->|"partitions"| World
    CommandBuffer -->|"defers changes to"| World
```

Sources: [src/lib.rs:192-214](), [src/query.rs:1-103](), [src/storage.rs:1-95]()

### Data Flow Architecture

```mermaid
graph LR
    subgraph "Component Definition"
        ComponentTypes["Component Types\n(Rust structs)"]
        GroupDef["GroupDef"]
        WorldOptions["WorldOptions"]
    end
    
    subgraph "World State"
        WorldStorage["World storage"]
        ArchetypeIndex["ArchetypeIndex"]
        EntityLocation["Entity locations"]
    end
    
    subgraph "Query Processing"
        QueryFilter["Query filters"]
        ChunkIter["ChunkIter"]
        ViewTuple["View tuples"]
    end
    
    subgraph "System Execution"
        SystemMacro["#[system] macro"]
        ParallelExecution["Parallel execution"]
        ResourceAccess["Resource access"]
    end
    
    ComponentTypes -->|"grouped by"| GroupDef
    GroupDef -->|"configured in"| WorldOptions
    WorldOptions -->|"creates optimized"| WorldStorage
    
    WorldStorage -->|"maintains"| ArchetypeIndex
    WorldStorage -->|"tracks"| EntityLocation
    
    QueryFilter -->|"processes"| ArchetypeIndex
    QueryFilter -->|"produces"| ChunkIter
    ChunkIter -->|"yields"| ViewTuple
    
    SystemMacro -->|"generates"| ParallelExecution
    ParallelExecution -->|"uses"| ViewTuple
    ParallelExecution -->|"accesses"| ResourceAccess
```

Sources: [src/storage.rs:46-77](), [src/lib.rs:150-175](), [src/systems.rs]()

## Key Features and Capabilities

### Entity-Component Management

| Feature | Description | Key Types |
|---------|-------------|-----------|
| **Entity Creation** | Unique identifiers for game objects | `Entity`, `World::push()`, `World::extend()` |
| **Component Storage** | Archetype-based component organization | `Component`, `Archetype`, `ComponentStorage` |
| **Dynamic Access** | Runtime component addition/removal | `world::Entry`, `CommandBuffer` |

### Query System

| Query Type | Purpose | Performance |
|------------|---------|-------------|
| **Basic Queries** | Component iteration with type safety | Cache-optimized |
| **Filtered Queries** | Conditional entity selection | Archetype-level filtering |
| **Parallel Queries** | Multi-threaded iteration | Automatic work distribution |

### System Execution

| Feature | Implementation | Benefits |
|---------|----------------|----------|
| **Automatic Parallelization** | `Schedule` + `Executor` | Maximum CPU utilization |
| **Dependency Resolution** | Static analysis of system access | Deadlock prevention |
| **Resource Sharing** | `Resources` container | Global state management |

Sources: [src/lib.rs:7-46](), [src/lib.rs:74-130](), [src/lib.rs:132-175]()

## Module Organization

The Legion codebase is organized into several key modules, each serving a specific architectural purpose:

### Module Dependency Structure

```mermaid
graph TD
    subgraph "Public API Modules"
        QueryMod["query module"]
        StorageMod["storage module"] 
        SystemsMod["systems module"]
        WorldMod["world module"]
        SerializeMod["serialize module"]
    end
    
    subgraph "Internal Implementation"
        Internals["internals module"]
        QueryImpl["query implementation"]
        StorageImpl["storage implementation"]
        SystemsImpl["systems implementation"]
    end
    
    subgraph "Code Generation"
        LegionCodegen["legion_codegen crate"]
        SystemMacro["#[system] macro"]
    end
    
    QueryMod -->|"re-exports from"| QueryImpl
    StorageMod -->|"re-exports from"| StorageImpl
    SystemsMod -->|"re-exports from"| SystemsImpl
    WorldMod -->|"uses"| StorageImpl
    
    QueryImpl -->|"part of"| Internals
    StorageImpl -->|"part of"| Internals
    SystemsImpl -->|"part of"| Internals
    
    SystemMacro -->|"provided by"| LegionCodegen
    SystemsMod -->|"uses"| SystemMacro
    
    SerializeMod -->|"optional feature"| StorageImpl
```

**Module Responsibilities:**

- **`world`**: Entity lifecycle, world state management, entry API
- **`query`**: High-performance entity iteration and filtering  
- **`storage`**: Archetype-based component storage and memory layout
- **`systems`**: System definition, scheduling, and parallel execution
- **`serialize`**: Optional world state persistence via serde

Sources: [src/lib.rs:191-214](), [src/lib.rs:188-189]()

## Performance Characteristics

Legion is designed with performance as a primary concern, implementing several optimization strategies:

### Storage Optimization

- **Archetype Storage**: Components grouped by type combinations for cache efficiency
- **Packed Arrays**: Contiguous memory layout for each component type
- **Group Optimization**: User-defined component groups for query optimization

### Execution Optimization  

- **Parallel Iteration**: Automatic parallelization via `rayon` integration
- **Work Stealing**: Dynamic load balancing across CPU cores
- **Minimal Allocations**: Reuse of internal data structures

### Memory Access Patterns

- **Sequential Access**: Component arrays accessed in order for optimal cache usage
- **Batch Operations**: Bulk entity operations minimize per-entity overhead
- **Layout Hints**: `WorldOptions` allow optimization for specific query patterns

Sources: [src/storage.rs:20-50](), [Cargo.toml:15](), [Cargo.toml:35]()

## Feature Configuration

Legion uses Cargo feature flags to allow selective compilation of functionality:

| Feature | Default | Dependencies | Purpose |
|---------|---------|--------------|---------|
| `parallel` | ✓ | `rayon` | Parallel query iteration and system execution |
| `serialize` | ✓ | `serde`, `uuid` | World state serialization/deserialization |
| `crossbeam-events` | ✓ | `crossbeam-channel` | Event system integration |
| `codegen` | ✓ | `legion_codegen` | `#[system]` procedural macro |
| `extended-tuple-impls` | ✗ | None | Support for larger component tuples (8→24) |

**Platform Considerations:**
- **WebAssembly**: Requires `default-features = false` due to single-threaded execution
- **Embedded**: Can disable unused features to reduce binary size
- **Development**: All features enabled by default for full functionality

Sources: [Cargo.toml:13-23](), [src/lib.rs:179-186](), [readme.md:135-150]()

## Getting Started

Legion provides a straightforward path from basic entity-component operations to advanced parallel system execution:

**Basic Usage Pattern:**
1. Create a `World` to contain entities and components
2. Insert entities with component tuples using `World::push()` or `World::extend()`
3. Query entities using type-safe query builders
4. Define systems with the `#[system]` macro
5. Execute systems in parallel using a `Schedule`

**Typical Application Structure:**
- **Initialization**: Create world, register component groups, build schedule
- **Game Loop**: Execute schedule, process command buffers, handle events
- **Cleanup**: Optional world state serialization

For detailed examples and API usage, see [Core ECS Concepts](#2) and [System Execution](#3).

Sources: [src/lib.rs:12-46](), [src/lib.rs:150-175](), [readme.md:14-131]()

---

