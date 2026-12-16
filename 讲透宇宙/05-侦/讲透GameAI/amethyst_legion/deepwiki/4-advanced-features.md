<!-- source: DeepWiki mcp.deepwiki.com · repo amethyst/legion · page 4 Advanced Features · fetched 2026-11-12 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Cargo.toml
- src/lib.rs
- src/query.rs
- src/storage.rs

</details>



This document covers the advanced capabilities of the Legion ECS library that extend beyond the core entity-component-system functionality. These features are primarily controlled through Cargo feature flags and provide optional functionality for specialized use cases such as parallel processing, serialization, WebAssembly deployment, and code generation.

For detailed information about the internal architecture and implementation details, see [Internal Architecture](#5). For basic ECS concepts and usage patterns, see [Core ECS Concepts](#2).

## Feature Flag Architecture

Legion uses a modular architecture where advanced features are enabled through Cargo feature flags. This allows users to include only the functionality they need, reducing compile times and binary size for applications that don't require all capabilities.

### Feature Flag Dependencies

```mermaid
graph TB
    subgraph "Default Features"
        parallel["parallel"]
        serialize["serialize"]
        crossbeam_events["crossbeam-events"]
        codegen["codegen"]
    end
    
    subgraph "Optional Features"
        extended_tuple["extended-tuple-impls"]
        stdweb["stdweb"]
        wasm_bindgen["wasm-bindgen"]
        reexport["reexport"]
        no_reexport["no-reexport"]
    end
    
    subgraph "External Dependencies"
        rayon["rayon"]
        serde["serde"]
        uuid["uuid"]
        erased_serde["erased-serde"]
        scoped_tls["scoped-tls-hkt"]
        crossbeam_channel["crossbeam-channel"]
        legion_codegen["legion_codegen"]
    end
    
    parallel --> rayon
    serialize --> serde
    serialize --> uuid
    serialize --> erased_serde
    serialize --> scoped_tls
    crossbeam_events --> crossbeam_channel
    codegen --> legion_codegen
    stdweb --> uuid
    wasm_bindgen --> uuid
    reexport --> legion_codegen
    no_reexport --> legion_codegen
```

Sources: [Cargo.toml:13-23]()

### Feature Flag Configuration

| Feature | Default | Purpose | Dependencies |
|---------|---------|---------|-------------|
| `parallel` | ✓ | Enables parallel query iteration and system execution | rayon |
| `serialize` | ✓ | Enables world and component serialization | serde, uuid, erased-serde, scoped-tls-hkt |
| `crossbeam-events` | ✓ | Event system integration | crossbeam-channel |
| `codegen` | ✓ | Procedural macro support for system definition | legion_codegen |
| `extended-tuple-impls` | ✗ | Extends tuple size limits from 8 to 24 components | - |
| `stdweb` | ✗ | WebAssembly support via stdweb | uuid/stdweb |
| `wasm-bindgen` | ✗ | WebAssembly support via wasm-bindgen | uuid/wasm-bindgen |

Sources: [Cargo.toml:13-24]()

## Parallel Processing

Legion provides comprehensive parallel processing capabilities through the `parallel` feature flag, which integrates with the Rayon library for work-stealing parallelism.

### Parallel Query Execution

The parallel processing system extends the core query functionality with parallel iterators that can automatically distribute work across multiple CPU cores.

```mermaid
graph LR
    subgraph "Query Types"
        serial_query["Query::iter()"]
        parallel_query["Query::par_iter()"]
    end
    
    subgraph "Execution Models"
        single_thread["Single Thread"]
        thread_pool["Rayon Thread Pool"]
    end
    
    subgraph "Performance Characteristics"
        sequential["Sequential Access"]
        work_stealing["Work Stealing"]
    end
    
    serial_query --> single_thread
    parallel_query --> thread_pool
    single_thread --> sequential
    thread_pool --> work_stealing
```

Sources: [src/query.rs:83-84](), [Cargo.toml:54-56]()

### System Schedule Parallelization

The system execution framework automatically parallelizes compatible systems within a schedule, maintaining logical ordering while maximizing CPU utilization.

For detailed information about parallel processing implementation, see [Parallel Processing](#4.2).

Sources: [src/lib.rs:147-148]()

## Serialization and Persistence

The `serialize` feature enables comprehensive serialization support for world state persistence, save games, and network synchronization.

### Serialization Architecture

```mermaid
graph TB
    subgraph "Serialization Components"
        registry["Registry"]
        world_serializer["WorldSerializer"]
        entity_serializer["EntitySerializer"]
        component_mapping["Component Type Mapping"]
    end
    
    subgraph "Serialization backends"
        serde_json["serde_json"]
        bincode["bincode"]
        custom_format["Custom Formats"]
    end
    
    subgraph "Persistence Targets"
        file_system["File System"]
        network["Network"]
        database["Database"]
    end
    
    registry --> world_serializer
    registry --> entity_serializer
    registry --> component_mapping
    
    world_serializer --> serde_json
    world_serializer --> bincode
    world_serializer --> custom_format
    
    serde_json --> file_system
    bincode --> network
    custom_format --> database
```

Sources: [src/lib.rs:197-198](), [Cargo.toml:17]()

The serialization system provides:
- **Type-safe component serialization** through the `Registry` system
- **Entity ID stability** across serialization boundaries  
- **Selective serialization** of world subsets
- **Version compatibility** handling for evolving schemas

For comprehensive serialization documentation, see [Serialization and Persistence](#4.1).

Sources: [src/lib.rs:204-205]()

## WebAssembly Support

Legion provides WebAssembly compatibility through two feature flags that integrate with different WASM ecosystems.

### WASM Feature Integration

```mermaid
graph TB
    subgraph "WASM Features"
        stdweb_feature["stdweb"]
        wasm_bindgen_feature["wasm-bindgen"]
    end
    
    subgraph "UUID Integration"
        uuid_stdweb["uuid/stdweb"]
        uuid_wasm_bindgen["uuid/wasm-bindgen"]
    end
    
    subgraph "WASM Runtimes"
        browser["Browser"]
        node["Node.js"]
        wasi["WASI"]
    end
    
    stdweb_feature --> uuid_stdweb
    wasm_bindgen_feature --> uuid_wasm_bindgen
    
    uuid_stdweb --> browser
    uuid_wasm_bindgen --> browser
    uuid_wasm_bindgen --> node
    uuid_wasm_bindgen --> wasi
```

Sources: [Cargo.toml:20-21]()

The WebAssembly support ensures that:
- **Entity IDs remain stable** in WASM environments
- **Random number generation** works correctly across platforms
- **Memory management** is compatible with WASM constraints

## Event System Integration

The `crossbeam-events` feature provides integration with crossbeam channels for event-driven architectures.

### Event Architecture

```mermaid
graph LR
    subgraph "Event Sources"
        system_events["System Events"]
        component_changes["Component Changes"]
        entity_lifecycle["Entity Lifecycle"]
    end
    
    subgraph "Event Channels"
        crossbeam_sender["crossbeam::Sender"]
        crossbeam_receiver["crossbeam::Receiver"]
    end
    
    subgraph "Event Consumers"
        event_systems["Event Handler Systems"]
        external_systems["External Systems"]
        ui_systems["UI Systems"]
    end
    
    system_events --> crossbeam_sender
    component_changes --> crossbeam_sender
    entity_lifecycle --> crossbeam_sender
    
    crossbeam_sender --> crossbeam_receiver
    
    crossbeam_receiver --> event_systems
    crossbeam_receiver --> external_systems
    crossbeam_receiver --> ui_systems
```

Sources: [Cargo.toml:18](), [src/lib.rs:185]()

## Code Generation Features

The `codegen` feature enables procedural macros that significantly reduce boilerplate when defining systems.

### Macro System Architecture

```mermaid
graph TB
    subgraph "Macro Input"
        system_fn["#[system] fn"]
        for_each_attr["#[system(for_each)]"]
        resource_attr["#[resource]"]
    end
    
    subgraph "Code Generation"
        legion_codegen["legion_codegen crate"]
        proc_macro["Procedural Macro"]
        system_builder["SystemBuilder generation"]
    end
    
    subgraph "Generated Output"
        system_struct["System Implementation"]
        query_builder["Query Builder"]
        resource_access["Resource Access"]
    end
    
    system_fn --> legion_codegen
    for_each_attr --> legion_codegen
    resource_attr --> legion_codegen
    
    legion_codegen --> proc_macro
    proc_macro --> system_builder
    
    system_builder --> system_struct
    system_builder --> query_builder
    system_builder --> resource_access
```

Sources: [Cargo.toml:19](), [src/lib.rs:201-202]()

### System Macro Features

The `#[system]` macro provides:
- **Automatic query generation** from function parameters
- **Resource injection** through `#[resource]` attributes  
- **Parallel execution support** with `for_each` semantics
- **Type safety** at compile time

Example macro expansion workflow:
1. User defines function with `#[system]` attribute
2. `legion_codegen` processes the function signature
3. Generates appropriate `SystemBuilder` implementation
4. Integrates with Legion's execution framework

Sources: [src/lib.rs:159-175]()

## Performance Optimization Features

### Extended Tuple Support

The `extended-tuple-impls` feature extends the maximum number of components that can be accessed in a single query from 8 to 24, at the cost of longer compile times.

```mermaid
graph LR
    subgraph "Standard Tuples"
        tuple_8["(A, B, C, D, E, F, G, H)"]
    end
    
    subgraph "Extended Tuples"
        tuple_24["(A, B, ..., X)"]
    end
    
    subgraph "Trade-offs"
        compile_time["Longer Compile Time"]
        flexibility["Greater Flexibility"]
    end
    
    tuple_8 --> flexibility
    tuple_24 --> flexibility
    tuple_24 --> compile_time
```

Sources: [Cargo.toml:16](), [src/lib.rs:183]()

### Reexport Control

The `reexport` and `no-reexport` features control whether the `legion_codegen` crate re-exports its symbols, allowing fine-grained control over the public API surface.

Sources: [Cargo.toml:22-23]()

## Integration Patterns

### Feature Combination Matrix

| Use Case | Required Features | Optional Features |
|----------|------------------|-------------------|
| Game Development | `parallel`, `codegen` | `serialize`, `extended-tuple-impls` |
| Web Games | `wasm-bindgen`, `codegen` | `parallel` |
| Server Applications | `parallel`, `serialize` | `crossbeam-events` |
| Embedded Systems | None (minimal) | `codegen` |

### Development vs Production

Different feature combinations are typically used during development versus production:

- **Development**: All default features enabled for maximum functionality
- **Production**: Selective features based on deployment requirements
- **Testing**: Additional features like benchmarking capabilities

Sources: [Cargo.toml:42-47]()

---

