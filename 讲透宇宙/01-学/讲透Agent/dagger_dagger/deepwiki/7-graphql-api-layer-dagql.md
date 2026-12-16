<!-- source: DeepWiki mcp.deepwiki.com · repo dagger/dagger · page 7 GraphQL API Layer (dagql) · fetched 2026-11-13 -->

# GraphQL API Layer (dagql)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dagql/builtins.go](dagql/builtins.go)
- [dagql/dagql_test.go](dagql/dagql_test.go)
- [dagql/directives.go](dagql/directives.go)
- [dagql/internal/pipes/schema.go](dagql/internal/pipes/schema.go)
- [dagql/internal/points/schema.go](dagql/internal/points/schema.go)
- [dagql/introspection/types.go](dagql/introspection/types.go)
- [dagql/nullables.go](dagql/nullables.go)
- [dagql/objects.go](dagql/objects.go)
- [dagql/server.go](dagql/server.go)
- [dagql/testdata/introspection.json](dagql/testdata/introspection.json)
- [dagql/types.go](dagql/types.go)

</details>



## Purpose and scope

`dagql` is Dagger’s GraphQL server layer. It provides a runtime-constructed schema, typed objects and fields, result identifiers, and query execution hooks. This parent page maps those responsibilities to the main code entities; detailed implementation guidance is in the child pages. [dagql/server.go:35-65]()

Sources: [dagql/server.go:35-65]()

## Overview

A `Server` holds the root result and registries for object, interface, scalar, and type definitions, as well as schema caches organized by `call.View`. `NewServer` creates the root class, installs the `Node` interface and core types, and adds the root `node` field. [dagql/server.go:35-65] [dagql/server.go:157-189]()

Dagql connects GraphQL types and field resolution to result and ID abstractions. `Typed` values expose GraphQL types; object results support selection; IDs identify values through the `call` package. The sections below orient these mechanisms without detailing their internal algorithms. [dagql/types.go:21-60] [dagql/types.go:102-157] [dagql/types.go:90-98]()

Sources: [dagql/server.go:35-65] [dagql/server.go:157-189] [dagql/types.go:21-60] [dagql/types.go:90-98] [dagql/types.go:102-157]()

### dagql concepts mapped to code

This overview links the conceptual API layer to the names used in the implementation: `Server`, `Class[T]`, `FieldFunc`, result interfaces, and `call.ID`. The child pages explain how these entities collaborate. [dagql/server.go:35-65] [dagql/objects.go:24-51] [dagql/types.go:82-98] [dagql/types.go:102-157]()

**Concept-to-code map**
```mermaid
flowchart LR
    GraphQLserver["GraphQL server"] --> Server["dagql.Server"]
    DynamicSchema["Dynamic schema"] --> Registries["Server.objects / interfaces / scalars"]
    ObjectType["GraphQL object"] --> Class["Class[T]"]
    FieldResolver["Field resolver"] --> FieldFunc["FieldFunc"]
    QueryResult["Resolved value"] --> AnyResult["AnyResult"]
    ObjectSelection["Selectable result"] --> AnyObjectResult["AnyObjectResult"]
    ObjectIdentity["Object identity"] --> CallID["call.ID"]
```

Sources: [dagql/server.go:35-65] [dagql/objects.go:24-51] [dagql/types.go:82-98] [dagql/types.go:102-157]()

### Schema and query path at a glance

The code exposes schema lookup and field parsing through the server and object-type interfaces. `ObjectType.ParseField` returns a `Selector` and expected GraphQL type; `AnyObjectResult.Select` evaluates a selector. The full request and caching flow is covered by the query execution child page. [dagql/types.go:38-60] [dagql/types.go:140-157]()

**Schema-to-resolution bridge**
```mermaid
flowchart LR
    TypeRegistration["Type registration"] --> ServerInstall["Server.InstallObject / InstallScalar"]
    ServerInstall --> Schema["Server.Schema"]
    Schema --> ParseField["ObjectType.ParseField"]
    ParseField --> Selector["Selector"]
    Selector --> Select["AnyObjectResult.Select"]
    Select --> Result["AnyResult"]
    Result --> Identity["call.ID"]
```

Sources: [dagql/server.go:35-65] [dagql/types.go:38-60] [dagql/types.go:140-157]()

## dagql Server Architecture

The `Server` owns schema registries, per-view schema caches, install hooks, and configuration for telemetry and ID loading. `NewServer` initializes a root class, registers the core `Node` interface and core scalars/directives, and installs `node` on the root object. [dagql/server.go:35-65] [dagql/server.go:157-189]()

`Class[T]` is a runtime-extensible object type: it stores fields and interface information, and can be forked for another server. The server also exposes hooks for custom node loading, result-server selection, and type installation. For details on schema building, views, middleware, and hooks, see [dagql Server Architecture](#7.1). [dagql/objects.go:24-51] [dagql/objects.go:187-199] [dagql/server.go:114-139]()

Sources: [dagql/server.go:35-65] [dagql/server.go:114-139] [dagql/server.go:157-189] [dagql/objects.go:24-51] [dagql/objects.go:187-199]()

## ID System and Content Addressing

Dagql’s result interfaces expose runtime IDs and semantic recipe IDs, and `AnyResult` also exposes a recipe digest. A `Class[T]` normally installs an `id` field; that field can choose a recipe ID with its `recipe` argument, otherwise it obtains the result’s regular ID. [dagql/types.go:90-98] [dagql/types.go:102-115] [dagql/objects.go:103-183]()

The `call.ID` representation, digest calculation, encoding, verification, and cache-key implications are described in [ID System and Content Addressing](#7.2). [dagql/types.go:90-98] [dagql/types.go:102-115]()

Sources: [dagql/types.go:90-98] [dagql/types.go:102-115] [dagql/objects.go:103-183]()

## Type System and Resolvers

`Typed` associates a value with a GraphQL AST type. `Type` names schema types; `ObjectType` adds object construction, field lookup, and field parsing; `AnyObjectResult` adds object selection. `Class[T]` provides a generic object-type implementation, while `Optional[T]` and nullable wrappers represent optional or nullable values. [dagql/types.go:21-60] [dagql/types.go:140-157] [dagql/objects.go:24-53] [dagql/nullables.go:14-40]()

Dagql also maps Go scalar values such as strings, integers, floats, and booleans to typed values. For the interface hierarchy, generic fields, builtins, and nullable behavior, see [Type System and Resolvers](#7.3). [dagql/builtins.go:15-37]()

Sources: [dagql/types.go:21-60] [dagql/types.go:140-157] [dagql/objects.go:24-53] [dagql/nullables.go:14-40] [dagql/builtins.go:15-37]()

## Query Execution and Caching

Field resolvers are represented by `FieldFunc`, and object results expose `Select` for evaluating a selector. Result abstractions include cache-related operations and lazy-evaluation interfaces, connecting selection resolution to result lifecycle and deferred work. [dagql/types.go:82-88] [dagql/types.go:140-157] [dagql/types.go:132-138] [dagql/types.go:165-178]()

The server defines `AroundFunc`, which wraps non-cached selections, and its ID-related paths support result loading. Parsing, selection trees, parallel resolution, cache integration, lazy evaluation, and profiling are covered in [Query Execution and Caching](#7.4). [dagql/server.go:141-149] [dagql/server.go:83-100]()

Sources: [dagql/types.go:82-88] [dagql/types.go:132-138] [dagql/types.go:140-157] [dagql/types.go:165-178] [dagql/server.go:83-100] [dagql/server.go:141-149]()

## Introspection System

Dagql installs `__schema`, `__type`, and `__schemaVersion` fields. These expose the active schema, look up a named type, and report the view associated with the current call. The introspection package also registers GraphQL introspection object types and their fields. [dagql/introspection/types.go:15-47] [dagql/introspection/types.go:53-80]()

Sources: [dagql/introspection/types.go:15-47] [dagql/introspection/types.go:53-80]()

---

