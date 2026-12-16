<!-- source: DeepWiki mcp.deepwiki.com · repo dagger/dagger · page 4 Module System · fetched 2026-11-13 -->

# Module System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/integration/gitcredential_test.go](core/integration/gitcredential_test.go)
- [core/integration/module_call_test.go](core/integration/module_call_test.go)
- [core/integration/module_config_test.go](core/integration/module_config_test.go)
- [core/interface.go](core/interface.go)
- [core/modfunc.go](core/modfunc.go)
- [core/module.go](core/module.go)
- [core/modules/config.go](core/modules/config.go)
- [core/modulesource.go](core/modulesource.go)
- [core/object.go](core/object.go)
- [core/schema/coremod.go](core/schema/coremod.go)
- [core/schema/module.go](core/schema/module.go)
- [core/schema/modulesource.go](core/schema/modulesource.go)
- [core/typedef.go](core/typedef.go)
- [docs/static/reference/dagger.schema.json](docs/static/reference/dagger.schema.json)

</details>



## Purpose and scope

The Module System is Dagger’s extensibility mechanism: a module source is loaded with SDK and dependency information, its definitions are represented in Dagger’s type system, and its functions can be exposed for invocation. The `Module` model connects a source and SDK configuration with the module’s definitions and dependency schema [core/module.go:21-73](). This page summarizes those parts and points to child pages for implementation detail.

Sources: [core/module.go:21-73](), [core/modulesource.go:179-205]()

## Module architecture

A module’s path through the system runs from a source reference to a loaded module and its definitions. The schema exposes operations for creating a `ModuleSource` from a reference and for loading a directory as a module source [core/schema/modulesource.go:66-99](). A `ModuleSource` carries module configuration and SDK state, while a `Module` holds the resulting type definitions and dependency schema [core/modulesource.go:179-205](), [core/module.go:21-73]().

**Diagram: Module concepts mapped to code entities**

```mermaid
flowchart LR
    subgraph "Module_definition_space"
        Config["dagger-module.toml<br/>modules.Filename"]
        Ref["Module source reference"]
        DepConfig["Module dependencies"]
    end
    subgraph "Code_entity_space"
        Source["core.ModuleSource"]
        Module["core.Module"]
        TypeDefs["core.TypeDef"]
        Function["core.ModuleFunction"]
        Schema["dagql.Server"]
    end
    Config --> Source
    Ref --> Source
    DepConfig --> Source
    Source --> Module
    Module --> TypeDefs
    Module --> Function
    TypeDefs --> Schema
    Function --> Schema
```

Sources: [core/modules/config.go:16-20](), [core/modulesource.go:179-205](), [core/module.go:21-73](), [core/modfunc.go:47-68]()

**Diagram: Function authoring concepts mapped to runtime entities**

```mermaid
flowchart LR
    subgraph "Module_author_space"
        Object["Module object"]
        Method["Function"]
        Parameter["Function argument"]
        Return["Return type"]
    end
    subgraph "Runtime_code_space"
        Metadata["core.Function"]
        ArgMetadata["core.FunctionArg"]
        ModFunction["core.ModuleFunction"]
        UserArg["core.UserModFunctionArg"]
        ModType["core.ModType"]
    end
    Method --> Metadata
    Parameter --> ArgMetadata
    Return --> Metadata
    Metadata --> ModFunction
    ArgMetadata --> UserArg
    ModFunction --> ModType
    Object --> ModFunction
```

Sources: [core/typedef.go:23-61](), [core/modfunc.go:47-61](), [core/modfunc.go:63-105]()

## Module Structure and Configuration

The current module configuration filename is `dagger-module.toml`; `dagger.json` is recognized as the legacy filename. Configuration parsing distinguishes current TOML from legacy JSON, and the source model retains fields such as the module name, engine version, SDK, includes, and dependencies [core/modules/config.go:16-20](), [core/modules/config.go:33-69](), [core/modulesource.go:179-205](). A module source can be local, Git-based, or directory-based, represented by `LOCAL_SOURCE`, `GIT_SOURCE`, and `DIR_SOURCE` [core/modulesource.go:51-61]().

For details, see [Module Structure and Configuration](#4.1).

Sources: [core/modules/config.go:16-20](), [core/modules/config.go:33-69](), [core/modulesource.go:51-61](), [core/modulesource.go:179-205]()

## Module Functions and Types

A module exposes type definitions, including objects, interfaces, and enums [core/module.go:66-73](). Function metadata describes names, arguments, return types, and annotations such as checks, generators, and cache policy [core/typedef.go:23-61](). `NewModFunction` resolves the declared return and argument types into module types, and `setCallInputs` converts supplied arguments for SDK input [core/modfunc.go:63-105](), [core/modfunc.go:178-208]().

For details, see [Module Functions and Types](#4.2).

Sources: [core/module.go:66-73](), [core/typedef.go:23-61](), [core/modfunc.go:63-105](), [core/modfunc.go:178-208]()

## Module Dependencies

A module’s `Deps` field holds its dependency schema builder, and its source tracks configured dependencies separately from loaded dependency sources [core/module.go:38-43](), [core/modulesource.go:200-205](). Dependency relationships are also part of the module-source API, which includes operations to append, update, and remove dependencies [core/schema/modulesource.go:153-169](). These relationships let module schemas be assembled for use together; resolution and graph validation are covered in the child page.

For details, see [Module Dependencies](#4.3).

Sources: [core/module.go:38-43](), [core/modulesource.go:200-205](), [core/schema/modulesource.go:153-169]()

## Code Generation

The module-source schema exposes SDK selection and module-source mutations, while the source model stores both SDK configuration and an SDK implementation [core/schema/modulesource.go:141-150](), [core/modulesource.go:190-193](). Code generation is therefore connected to the module’s SDK and source, but the specific introspection and generator workflows are covered in the child page.

For details, see [Code Generation](#4.4).

Sources: [core/schema/modulesource.go:141-150](), [core/modulesource.go:190-193]()

## Checks and Toolchains

Function metadata includes flags for checks and generators, and the module schema defines the corresponding `check` and `generate` directives [core/typedef.go:41-48](), [core/schema/module.go:158-173](). The same schema defines an `up` directive for functions that return a service [core/schema/module.go:175-181](). Check execution and toolchain setup are described in the child page.

For details, see [Checks and Toolchains](#4.5).

Sources: [core/typedef.go:41-48](), [core/schema/module.go:158-181]()

## Dang SDK

SDK configuration identifies the SDK source, and the module-source implementation recognizes SDKs that provide module type definitions rather than loading definitions from a container runtime [core/modulesource.go:127-132](), [core/module.go:47-53](). The current module configuration parser also supports an entrypoint-based manifest format whose accepted entrypoint kind is Dang [core/modules/config.go:115-143](). The `.dang` format and its schema-specific features are covered in the child page.

For details, see [Dang SDK](#4.6).

Sources: [core/modulesource.go:127-132](), [core/module.go:47-53](), [core/modules/config.go:115-143]()

---

