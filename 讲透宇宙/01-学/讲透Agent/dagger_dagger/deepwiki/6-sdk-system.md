<!-- source: DeepWiki mcp.deepwiki.com · repo dagger/dagger · page 6 SDK System · fetched 2026-11-13 -->

# SDK System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/current_docs/partials/version.js](docs/current_docs/partials/version.js)
- [helm/dagger/CHANGELOG.md](helm/dagger/CHANGELOG.md)
- [helm/dagger/Chart.yaml](helm/dagger/Chart.yaml)
- [sdk/elixir/CHANGELOG.md](sdk/elixir/CHANGELOG.md)
- [sdk/elixir/lib/dagger/core/engine_conn.ex](sdk/elixir/lib/dagger/core/engine_conn.ex)
- [sdk/elixir/lib/dagger/core/version.ex](sdk/elixir/lib/dagger/core/version.ex)
- [sdk/go/CHANGELOG.md](sdk/go/CHANGELOG.md)
- [sdk/java/dagger-codegen-maven-plugin/pom.xml](sdk/java/dagger-codegen-maven-plugin/pom.xml)
- [sdk/java/dagger-java-annotation-processor/pom.xml](sdk/java/dagger-java-annotation-processor/pom.xml)
- [sdk/java/dagger-java-samples/pom.xml](sdk/java/dagger-java-samples/pom.xml)
- [sdk/java/dagger-java-sdk/pom.xml](sdk/java/dagger-java-sdk/pom.xml)
- [sdk/java/pom.xml](sdk/java/pom.xml)
- [sdk/java/runtime/template/pom.xml](sdk/java/runtime/template/pom.xml)
- [sdk/php/CHANGELOG.md](sdk/php/CHANGELOG.md)
- [sdk/php/src/Connection/version.php](sdk/php/src/Connection/version.php)
- [sdk/python/CHANGELOG.md](sdk/python/CHANGELOG.md)
- [sdk/python/src/dagger/_engine/_version.py](sdk/python/src/dagger/_engine/_version.py)
- [sdk/rust/crates/dagger-sdk/src/core/mod.rs](sdk/rust/crates/dagger-sdk/src/core/mod.rs)
- [sdk/typescript/CHANGELOG.md](sdk/typescript/CHANGELOG.md)
- [sdk/typescript/src/provisioning/default.ts](sdk/typescript/src/provisioning/default.ts)

</details>



## Overview

This page describes Dagger’s multi-language SDK architecture: code generation, runtime dispatch, the shared type system, and communication with the engine through GraphQL. SDKs provide language-specific ways to define modules and use Dagger’s API; the surrounding SDK system coordinates generated clients, runtime integration, and version compatibility.

The architecture has two connected paths: generated client bindings let application code call Dagger APIs, while module runtimes and code generation connect language-specific module definitions to the engine. The sections below summarize these relationships; the linked child pages cover implementation details.

**SDK System Architecture**

```mermaid
graph TB
    subgraph UserCode["User Code"]
        GoMod["Go module"]
        PyMod["Python module"]
        TSMod["TypeScript module"]
        JavaMod["Java module"]
    end

    subgraph SDKRuntime["SDK Runtime Layer"]
        GoRT["goSDK"]
        SDKImpl["core.SDK"]
        JavaProcessor["DaggerModuleAnnotationProcessor"]
        JavaEntrypoint["io.dagger.gen.entrypoint.Entrypoint"]
    end

    subgraph CodeGen["Code Generation"]
        Introspect["introspectionJson"]
        Templates["SDK code generators"]
        Generated["Generated client bindings"]
    end

    subgraph TypeSystem["Type System"]
        TypeDef["TypeDef"]
        ModType["ModType"]
    end

    subgraph Communication["Communication Layer"]
        GraphQL["GraphQL API"]
        Engine["Dagger Engine"]
    end

    GoMod --> GoRT
    PyMod --> SDKImpl
    TSMod --> SDKImpl
    JavaMod --> JavaProcessor
    JavaProcessor --> JavaEntrypoint
    GoRT --> Introspect
    Introspect --> Templates
    Templates --> Generated
    Generated --> TypeDef
    TypeDef --> ModType
    ModType --> GraphQL
    GraphQL --> Engine
```

Sources: [sdk/java/dagger-java-annotation-processor/pom.xml:13-15](), [sdk/java/runtime/template/pom.xml:75-85](), [sdk/java/runtime/template/pom.xml:145-158](), [sdk/java/dagger-java-sdk/pom.xml:158-170](), [sdk/go/CHANGELOG.md:9-17]()

## Universal Type System

Dagger’s SDKs map language-specific representations onto a shared type system so modules and API values can be described consistently across languages. The existing SDK bindings include corresponding representations of core objects such as `Container`; details of type definitions, serialization, and interoperability are covered in [SDK Architecture and Type System](#6.1).

**Natural Language Concepts and Code Entities**

```mermaid
graph LR
    subgraph NaturalLanguage["Natural Language Space"]
        Object["Core object"]
        TypeKind["Type kind"]
        GeneratedClient["Generated client"]
    end

    subgraph CodeEntity["Code Entity Space"]
        ContainerGo["dagger.Container"]
        ContainerPython["dagger.client.gen.Container"]
        ContainerTS["Container extends BaseClient"]
        TypeDefKind["TypeDefKind"]
    end

    Object --- ContainerGo
    Object --- ContainerPython
    Object --- ContainerTS
    TypeKind --- TypeDefKind
```

The SDKs expose core objects through language-specific generated code. These bindings are different code entities for the same API concepts, rather than separate engine object models.

| Language | Code entity | Reference |
|---|---|---|
| Go | `dagger.Container` | [sdk/go/dagger.gen.go:561-561]() |
| Python | `Container` | [sdk/python/src/dagger/client/gen.py:266-266]() |
| TypeScript | `Container extends BaseClient` | [sdk/typescript/src/api/client.gen.ts:242-242]() |
| Elixir | `Dagger.Container` | [sdk/elixir/lib/dagger/gen/container.ex:2-2]() |
| PHP | `Container extends AbstractObject` | [sdk/php/generated/Container.php:14-14]() |

Sources: [sdk/go/dagger.gen.go:138-152](), [sdk/python/src/dagger/client/gen.py:210-270](), [sdk/rust/crates/dagger-sdk/src/gen.rs:13-220](), [docs/docs-graphql/schema.graphqls:59-89]()

## Code Generation System

Code generation provides language-specific bindings from the Dagger API schema, keeping SDK clients aligned with the API. In Java, the SDK build configures the `dagger-codegen-maven-plugin` with an introspection JSON input and runs its `codegen` goal. The Java module template also configures an annotation processor and generated source directories. See [SDK Architecture and Type System](#6.1) for the broader generation and serialization model.

**Code Generation Pipeline**

```mermaid
graph LR
    subgraph Schema["GraphQL Schema Input"]
        Introspection["introspectionJson"]
    end

    subgraph Generators["SDK Generators"]
        GoGen["goSDK.GenerateClient"]
        JavaGen["dagger-codegen-maven-plugin"]
        JavaProcessor["DaggerModuleAnnotationProcessor"]
    end

    subgraph Output["Generated Artifacts"]
        GoOut["dagger.gen.go"]
        JavaSources["generated-sources/dagger-io"]
        Entrypoint["io.dagger.gen.entrypoint.Entrypoint"]
    end

    Introspection --> JavaGen
    JavaGen --> JavaSources
    JavaProcessor --> JavaSources
    JavaSources --> Entrypoint
    GoGen --> GoOut
```

Sources: [sdk/java/dagger-java-sdk/pom.xml:158-170](), [sdk/java/runtime/template/pom.xml:75-85](), [sdk/java/runtime/template/pom.xml:114-138](), [sdk/java/runtime/template/pom.xml:145-158](), [core/sdk/go_sdk.go:106-152]()

## Runtime Dispatch and GraphQL Communication

SDK runtime integration connects module code to Dagger’s engine-facing API. The Java runtime template packages a generated `Entrypoint` as its main class, while the Java SDK depends on a GraphQL client implementation. These are examples of how runtime and client concerns meet; per-language dispatch and engine connection behavior are detailed in the child pages.

**From Module Code to Engine API**

```mermaid
graph LR
    Module["Java module code"]
    Processor["DaggerModuleAnnotationProcessor"]
    Sources["generated-sources/entrypoint"]
    Main["io.dagger.gen.entrypoint.Entrypoint"]
    GraphQLClient["smallrye-graphql-client"]
    Engine["Dagger Engine"]

    Module --> Processor
    Processor --> Sources
    Sources --> Main
    Main --> GraphQLClient
    GraphQLClient --> Engine
```

Sources: [sdk/java/dagger-java-annotation-processor/pom.xml:13-15](), [sdk/java/runtime/template/pom.xml:114-138](), [sdk/java/runtime/template/pom.xml:145-158](), [sdk/java/dagger-java-sdk/pom.xml:29-37]()

## SDK Versioning and Coordination

SDK versions are coordinated with engine and CLI releases. The Go and Python changelogs state that each SDK release uses the corresponding Engine and CLI version; the Java SDK Maven configuration also carries a project version and configures code generation with the engine version property. Generated version constants appear in SDK sources, including Python’s `CLI_VERSION` and PHP’s connection version. See [SDK Versioning and Release Coordination](#6.7) for the release process and synchronization details.

| Component | Version evidence |
|---|---|
| Go SDK release | SDK changelog identifies the Engine and CLI version. [sdk/go/CHANGELOG.md:9-17]() |
| Python SDK release | SDK changelog identifies the Engine and CLI version. [sdk/python/CHANGELOG.md:9-17]() |
| Java SDK | Maven parent and SDK artifact use the same project version. [sdk/java/pom.xml:7-16](), [sdk/java/dagger-java-sdk/pom.xml:7-15]() |
| Python generated version | `CLI_VERSION` is generated by Dagger. [sdk/python/src/dagger/_engine/_version.py:1-3]() |
| PHP generated version | Connection version is generated by Dagger. [sdk/php/src/Connection/version.php:1-4]() |

Sources: [sdk/go/CHANGELOG.md:9-17](), [sdk/python/CHANGELOG.md:9-17](), [sdk/java/pom.xml:7-16](), [sdk/java/dagger-java-sdk/pom.xml:7-15](), [sdk/java/dagger-java-sdk/pom.xml:158-170](), [sdk/python/src/dagger/_engine/_version.py:1-3](), [sdk/php/src/Connection/version.php:1-4]()

## Language-Specific SDKs

### Go SDK

The Go SDK has generated API bindings and an SDK implementation that participates in runtime and client generation. For details on struct-based modules, reflection-based dispatch, the `dag` package, `moduleMainSrc`, and `go.mod` integration, see [Go SDK](#6.2).

Sources: [core/sdk/go_sdk.go:44-82](), [sdk/go/dagger.gen.go:1-37]()

### Python SDK

The Python SDK includes generated client bindings and a generated engine-version constant. For details on decorators, `uv` and `pyproject` configuration, code generation, runtime dispatch, and documentation, see [Python SDK](#6.3).

Sources: [sdk/python/src/dagger/client/gen.py:1-13](), [sdk/python/src/dagger/_engine/_version.py:1-3]()

### TypeScript SDK

The TypeScript SDK includes generated API bindings. For details on class-based modules, Node/Bun/Deno runtimes, introspection, package configuration, and code generation templates, see [TypeScript SDK](#6.4).

Sources: [sdk/typescript/src/api/client.gen.ts:1-17]()

### Java SDK

The Java SDK is organized as a Maven parent project containing the Java SDK, code-generation plugin, samples, and annotation processor. The SDK build configures code generation using engine introspection input, while the module runtime template configures annotation processing and generated source directories. For details, see [Java SDK](#6.5).

Sources: [sdk/java/pom.xml:7-17](), [sdk/java/dagger-java-sdk/pom.xml:158-170](), [sdk/java/dagger-java-annotation-processor/pom.xml:13-15](), [sdk/java/runtime/template/pom.xml:75-85](), [sdk/java/runtime/template/pom.xml:114-138]()

### Other SDKs

Dagger also maintains SDKs for Rust, PHP, and Elixir. Their generated bindings and runtime integrations use language-specific code structures. For the corresponding package managers, generators, module runtimes, and integration patterns, see [Other SDKs](#6.6).

Sources: [sdk/rust/crates/dagger-sdk/src/gen.rs:106-220](), [sdk/elixir/lib/dagger/gen/container.ex:1-49](), [sdk/php/generated/Container.php:1-28]()

For version synchronization, generated version constants, and multi-SDK publishing, see [SDK Versioning and Release Coordination](#6.7).

---

