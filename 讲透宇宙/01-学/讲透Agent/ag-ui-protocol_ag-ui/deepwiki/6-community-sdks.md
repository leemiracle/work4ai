<!-- source: DeepWiki mcp.deepwiki.com · repo ag-ui-protocol/ag-ui · page 6 Community SDKs · fetched 2026-11-13 -->

# Community SDKs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sdks/community/dart/CHANGELOG.md](sdks/community/dart/CHANGELOG.md)
- [sdks/community/dart/README.md](sdks/community/dart/README.md)
- [sdks/community/dart/lib/src/client/client.dart](sdks/community/dart/lib/src/client/client.dart)
- [sdks/community/dart/lib/src/client/errors.dart](sdks/community/dart/lib/src/client/errors.dart)
- [sdks/community/dart/lib/src/client/validators.dart](sdks/community/dart/lib/src/client/validators.dart)
- [sdks/community/dart/lib/src/encoder/decoder.dart](sdks/community/dart/lib/src/encoder/decoder.dart)
- [sdks/community/dart/lib/src/encoder/encoder.dart](sdks/community/dart/lib/src/encoder/encoder.dart)
- [sdks/community/dart/lib/src/encoder/stream_adapter.dart](sdks/community/dart/lib/src/encoder/stream_adapter.dart)
- [sdks/community/dart/lib/src/events/event_type.dart](sdks/community/dart/lib/src/events/event_type.dart)
- [sdks/community/dart/lib/src/events/events.dart](sdks/community/dart/lib/src/events/events.dart)
- [sdks/community/dart/lib/src/sse/sse_parser.dart](sdks/community/dart/lib/src/sse/sse_parser.dart)
- [sdks/community/dart/lib/src/types/base.dart](sdks/community/dart/lib/src/types/base.dart)
- [sdks/community/dart/lib/src/types/context.dart](sdks/community/dart/lib/src/types/context.dart)
- [sdks/community/dart/lib/src/types/message.dart](sdks/community/dart/lib/src/types/message.dart)
- [sdks/community/dart/lib/src/types/tool.dart](sdks/community/dart/lib/src/types/tool.dart)
- [sdks/community/dart/test/client/validators_test.dart](sdks/community/dart/test/client/validators_test.dart)
- [sdks/community/dart/test/encoder/stream_adapter_test.dart](sdks/community/dart/test/encoder/stream_adapter_test.dart)
- [sdks/community/dart/test/events/event_test.dart](sdks/community/dart/test/events/event_test.dart)
- [sdks/community/dart/test/fixtures/events.json](sdks/community/dart/test/fixtures/events.json)
- [sdks/community/dart/test/integration/event_decoding_integration_test.dart](sdks/community/dart/test/integration/event_decoding_integration_test.dart)
- [sdks/community/dart/test/integration/fixtures_integration_test.dart](sdks/community/dart/test/integration/fixtures_integration_test.dart)
- [sdks/community/dart/test/types/message_test.dart](sdks/community/dart/test/types/message_test.dart)
- [sdks/community/go/example/client/internal/message/message.go](sdks/community/go/example/client/internal/message/message.go)
- [sdks/community/go/pkg/core/events/activity_events.go](sdks/community/go/pkg/core/events/activity_events.go)
- [sdks/community/go/pkg/core/events/activity_events_test.go](sdks/community/go/pkg/core/events/activity_events_test.go)
- [sdks/community/go/pkg/core/events/additional_events_test.go](sdks/community/go/pkg/core/events/additional_events_test.go)
- [sdks/community/go/pkg/core/events/custom_events.go](sdks/community/go/pkg/core/events/custom_events.go)
- [sdks/community/go/pkg/core/events/decoder.go](sdks/community/go/pkg/core/events/decoder.go)
- [sdks/community/go/pkg/core/events/decoder_test.go](sdks/community/go/pkg/core/events/decoder_test.go)
- [sdks/community/go/pkg/core/events/events.go](sdks/community/go/pkg/core/events/events.go)
- [sdks/community/go/pkg/core/events/events_test.go](sdks/community/go/pkg/core/events/events_test.go)
- [sdks/community/go/pkg/core/events/id_utils_test.go](sdks/community/go/pkg/core/events/id_utils_test.go)
- [sdks/community/go/pkg/core/events/message_events.go](sdks/community/go/pkg/core/events/message_events.go)
- [sdks/community/go/pkg/core/events/reasoning_events.go](sdks/community/go/pkg/core/events/reasoning_events.go)
- [sdks/community/go/pkg/core/events/run_events.go](sdks/community/go/pkg/core/events/run_events.go)
- [sdks/community/go/pkg/core/events/run_outcome_test.go](sdks/community/go/pkg/core/events/run_outcome_test.go)
- [sdks/community/go/pkg/core/events/state_events.go](sdks/community/go/pkg/core/events/state_events.go)
- [sdks/community/go/pkg/core/events/state_events_test.go](sdks/community/go/pkg/core/events/state_events_test.go)
- [sdks/community/go/pkg/core/events/subagent_events.go](sdks/community/go/pkg/core/events/subagent_events.go)
- [sdks/community/go/pkg/core/events/subagent_events_test.go](sdks/community/go/pkg/core/events/subagent_events_test.go)
- [sdks/community/go/pkg/core/events/thinking_events.go](sdks/community/go/pkg/core/events/thinking_events.go)
- [sdks/community/go/pkg/core/events/token_usage.go](sdks/community/go/pkg/core/events/token_usage.go)
- [sdks/community/go/pkg/core/events/token_usage_test.go](sdks/community/go/pkg/core/events/token_usage_test.go)
- [sdks/community/go/pkg/core/events/tool_events.go](sdks/community/go/pkg/core/events/tool_events.go)
- [sdks/community/go/pkg/core/types/message_helpers.go](sdks/community/go/pkg/core/types/message_helpers.go)
- [sdks/community/go/pkg/core/types/metadata_test.go](sdks/community/go/pkg/core/types/metadata_test.go)
- [sdks/community/go/pkg/core/types/types.go](sdks/community/go/pkg/core/types/types.go)
- [sdks/community/go/pkg/core/types/types_test.go](sdks/community/go/pkg/core/types/types_test.go)
- [sdks/community/go/pkg/encoding/json/json_decoder.go](sdks/community/go/pkg/encoding/json/json_decoder.go)

</details>



This document covers community-contributed SDKs that implement the AG-UI protocol in languages beyond the official TypeScript and Python implementations. These SDKs enable developers to build AG-UI-compatible agents and clients in their preferred programming languages.

For official SDKs, see [TypeScript SDK](#4) and [Python SDK](#5). For framework-specific integrations built on top of these SDKs, see [Framework Integrations](#7).

## Purpose and Scope

Community SDKs are independently maintained implementations of the AG-UI protocol in various programming languages. They provide the same core functionality as official SDKs but are contributed and maintained by community members with expertise in specific language ecosystems.

This page provides a high-level overview of all community SDKs. Detailed technical documentation and usage instructions for each SDK are available in the following child pages:

- [Kotlin Multiplatform SDK](#6.1) — Comprehensive coverage of the Kotlin implementation supporting JVM, Android, and iOS platforms.
- [Java SDK](#6.2) — Java-specific implementation details, including modular architecture and Spring AI integration.
- [Go, Dart, and Other SDKs](#6.3) — Documentation for Go, Dart, Rust, Ruby, and C++ community SDKs, including event models and client implementations.
- [Contributing Community SDKs](#6.4) — Guide for contributing new language SDKs, outlining protocol conformance requirements and best practices.

Sources: [.github/CODEOWNERS:1-14]()

## SDK Ecosystem Overview

```mermaid
graph TB
    subgraph "AG-UI Protocol"
        Protocol[""AG-UI Protocol Specification (~16 Event Types)""]
    end
    
    subgraph "Official SDKs"
        TSCore[""@ag-ui/core, @ag-ui/client, @ag-ui/encoder""]
        PyCore[""ag_ui.core, ag_ui.encoder""]
    end
    
    subgraph "Community SDKs"
        Kotlin[""kotlin-core, kotlin-client, kotlin-tools""]
        Java[""java-core, java-server, java-client""]
        Go[""go/pkg/core/events, go/pkg/core/types""]
        Dart[""Dart SDK (ag_ui)""]
        Others[""Rust, Ruby, C++, etc.""]
    end
    
    Protocol --> TSCore
    Protocol --> PyCore
    Protocol --> Kotlin
    Protocol --> Java
    Protocol --> Go
    Protocol --> Dart
    Protocol --> Others
    
    TSCore -.maintained by.-> CopilotKit[""CopilotKit Team""]
    PyCore -.maintained by.-> CopilotKit
    Kotlin -.maintained by.-> KotlinMaintainer[""@contextablemark""]
    Java -.maintained by.-> JavaMaintainer[""@pascalwilbrink""]
```

**AG-UI SDK Ecosystem**

The AG-UI Protocol defines a language-agnostic specification encompassing approximately 16 core event types. Official SDKs covering TypeScript and Python are actively maintained by the core CopilotKit team. Community SDKs expand the ecosystem into languages like Kotlin, Java, Go, Dart, Rust, Ruby, and C++, each maintained by dedicated community contributors.

Sources: [.github/CODEOWNERS:1-14]()

## Available Community SDKs

| Language | Status            | Platforms         | Maintainer           | Location                     | Package Coordinates               |
|----------|-------------------|-------------------|----------------------|------------------------------|----------------------------------|
| **Kotlin** | ✅ Published     | JVM, Android, iOS | @contextablemark     | `sdks/community/kotlin/`      | `com.ag-ui.community:kotlin-*`   |
| **Java**   | 🚧 In Development | JVM               | @pascalwilbrink      | `sdks/community/java/`        | `com.ag-ui.community:java-*`     |
| **Go**     | 🚧 In Development | All Go platforms  | @mattsp1290          | `sdks/community/go/`          | N/A                              |
| **Dart**   | ✅ Published      | All Dart platforms| @contextablemark     | `sdks/community/dart/`        | `ag_ui`                          |

These SDKs generally cover event modeling, protocol parsing and serialization, client implementations to run agents and handle streaming, and platform-specific integrations where applicable.

Sources: [sdks/community/kotlin/library/build.gradle.kts:30-31](), [sdks/community/java/pom.xml:7-9](), [sdks/community/dart/README.md:9-18]()

## Repository Structure

```mermaid
graph TB
    Root[""ag-ui/""]
    
    SDKs[""sdks/""]
    Official[""official/""]
    Community[""community/""]
    
    TSCore[""typescript/ (@ag-ui packages)""]
    PYCore[""python/ (ag_ui packages)""]
    
    KotlinRoot[""kotlin/""]
    KotlinLib[""library/""]
    
    JavaRoot[""java/""]
    JavaPackages[""packages/""]

    DartRoot[""dart/""]
    DartLib[""lib/""]
    DartSrc[""src/""]
    DartEvents[""events/""]
    DartTypes[""types/""]
    DartEncoder[""encoder/""]
    DartClient[""client/""]
    DartSse[""sse/""]
    
    Root --> SDKs
    SDKs --> Official
    SDKs --> Community
    
    Official --> TSCore
    Official --> PYCore
    
    Community --> KotlinRoot
    Community --> JavaRoot
    Community --> DartRoot

    KotlinRoot --> KotlinLib
    JavaRoot --> JavaPackages

    DartRoot --> DartLib
    DartLib --> DartSrc
    DartSrc --> DartEvents
    DartSrc --> DartTypes
    DartSrc --> DartEncoder
    DartSrc --> DartClient
    DartSrc --> DartSse
```

Each community SDK resides under `sdks/community/<language>/` organized according to conventions and tooling appropriate to the language. For example:

- The Kotlin SDK has a Gradle-based multiplatform library layout with modules for core protocol types, client implementations, and additional tools [sdks/community/kotlin/library/build.gradle.kts:152-165]().
- The Java SDK separates core, client, HTTP, and server modules with Maven build configuration [sdks/community/java/pom.xml:12-27]().
- The Dart SDK arranges its code under `lib/src` with explicit submodules for event types, encoders, and client logic [sdks/community/dart/lib/src/events/events.dart:1-16]().

Sources: [sdks/community/kotlin/library/build.gradle.kts:152-165](), [sdks/community/java/pom.xml:12-27](), [sdks/community/dart/lib/src/events/events.dart:1-16]()

## Core Implementation Entities

Community SDKs map natural language concepts in agent interaction to specific code structures implementing the AG-UI protocol.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Agent[""AI Agent""]
        Run[""Agent Run""]
        TextStream[""Streaming Text""]
        ToolCall[""Tool Execution""]
        StateUpdate[""State Update""]
    end

    subgraph "Java Code Space"
        LocalAgent[""LocalAgent""]
        AgentSub[""AgentSubscriber""]
        Emit[""emitEvent()""]
    end

    subgraph "Go Code Space"
        GoEvents[""EventType""]
        GoDecoder[""EventDecoder""]
        GoBase[""BaseEvent""]
    end

    subgraph "Dart Code Space"
        DartBaseEvent[""BaseEvent""]
        DartEventDecoder[""EventDecoder""]
        DartStreamAdapter[""EventStreamAdapter""]
        DartAgUiClient[""AgUiClient""]
    end

    Agent --> LocalAgent
    Run --> AgentSub
    TextStream --> Emit
    ToolCall --> Emit
    StateUpdate --> Emit

    Agent --> DartAgUiClient
    Run --> DartAgUiClient.runAgent()
    TextStream --> DartStreamAdapter
    ToolCall --> DartStreamAdapter
    StateUpdate --> DartStreamAdapter

    GoEvents --> GoDecoder
    GoBase --> GoDecoder
    DartBaseEvent --> DartEventDecoder
    DartEventDecoder --> DartStreamAdapter
```

- **Java SDK:** The `LocalAgent` abstract class provides polymorphic dispatch for multiple `EventType`s, forwarding streaming events like `TEXT_MESSAGE_CHUNK` to an `AgentSubscriber` interface implementation [sdks/community/java/packages/server/src/main/java/com/agui/server/LocalAgent.java:30-166]().
- **Go SDK:** Defines an `EventDecoder` that transforms raw SSE input into strongly typed event structs such as `RunStartedEvent`, implementing the protocol event model in Go idioms [sdks/community/go/pkg/core/events/decoder.go:24-40]().
- **Dart SDK:** Implements a hierarchy of `BaseEvent` subclasses corresponding to protocol event types (`BaseEvent`) [sdks/community/dart/lib/src/events/events.dart:81-86](). `EventDecoder` deserializes JSON events (`EventDecoder`) [sdks/community/dart/lib/src/encoder/decoder.dart:24-25](), while `EventStreamAdapter` converts SSE raw streams into typed AG-UI events (`EventStreamAdapter`) [sdks/community/dart/lib/src/encoder/stream_adapter.dart:19-20]() consumed by `AgUiClient` [sdks/community/dart/lib/src/client/client.dart:39-45]().

Sources: [sdks/community/java/packages/server/src/main/java/com/agui/server/LocalAgent.java:30-166](), [sdks/community/go/pkg/core/events/decoder.go:24-40](), [sdks/community/dart/lib/src/events/events.dart:81-86](), [sdks/community/dart/lib/src/encoder/decoder.dart:24-25](), [sdks/community/dart/lib/src/encoder/stream_adapter.dart:19-20](), [sdks/community/dart/lib/src/client/client.dart:39-45]()

## SDK Architecture Layers

Community SDKs typically follow a layered architecture pattern to ensure modularity, clarity, and protocol conformance:

1. **Core Protocol Layer:**  
   Defines event types, message roles, state mutation schemas, and core protocol types.  
   - Kotlin’s `kotlin-core` module contains shared protocol types for JVM, Android, and iOS targets [sdks/community/kotlin/library/build.gradle.kts:152-156]().  
   - Go’s `events.go` articulates the protocol `EventType` constants including agent lifecycle and messaging events [sdks/community/go/pkg/core/events/events.go:13-35]().  
   - Dart’s `events.dart` enumerates all protocol event classes and enums [sdks/community/dart/lib/src/events/events.dart:1-16]().

2. **Server / Client Layer:**  
   Implements logic for running agent sessions, handling HTTP/SSE transport, and processing event streams.  
   - Java’s `LocalAgent` class manages agent lifecycle, event subscribers, and streaming output [sdks/community/java/packages/server/src/main/java/com/agui/server/LocalAgent.java:97-117]().  
   - Go’s `EventDecoder` parses protocol events from byte streams [sdks/community/go/pkg/core/events/decoder.go:24-31]().  
   - Dart’s `AgUiClient` class manages HTTP requests and consumes streaming events via `EventStreamAdapter` [sdks/community/dart/lib/src/client/client.dart:39-57]().

3. **Integration / Middleware Layer:**  
   High-level wrappers or extensions to integrate with platform-specific frameworks or middleware.  
   - Java includes a `SpringAIAgent` integrating Spring AI’s chat client into the AG-UI protocol [sdks/community/java/integrations/spring-ai/src/main/java/com/agui/spring/ai/SpringAIAgent.java:51-56]().

Sources: [sdks/community/kotlin/library/build.gradle.kts:152-156](), [sdks/community/go/pkg/core/events/events.go:13-35](), [sdks/community/dart/lib/src/events/events.dart:1-16](), [sdks/community/java/packages/server/src/main/java/com/agui/server/LocalAgent.java:97-117](), [sdks/community/go/pkg/core/events/decoder.go:24-31](), [sdks/community/dart/lib/src/client/client.dart:39-57](), [sdks/community/java/integrations/spring-ai/src/main/java/com/agui/spring/ai/SpringAIAgent.java:51-56]()

## Build and Publishing Systems

| SDK     | Build Tool | Current Version | Publishing Pipeline                                                             |
|---------|------------|-----------------|--------------------------------------------------------------------------------| 
| Kotlin  | Gradle     | 0.4.1           | `publish.sh` script orchestrates builds and uses JReleaser to publish to Maven  |
| Java    | Maven      | 0.0.1           | Multi-module `pom.xml` manages compile, test, and publish steps                 |
| Go      | Go Modules | N/A             | Usage verified via `go test` suites                                             |
| Dart    | Dart Pub   | 0.3.0           | Published to pub.dev via `dart pub publish` in CI workflows                     |

The Kotlin SDK leverages GitHub Actions to run cross-platform tests on JVM, Android, and iOS before publishing [.github/workflows/publish-kotlin-sdk.yml:50-100](). Dart SDK 0.3.0 notably addressed protocol parity improvements such as preserving snake_case `raw_event` fields across event factories, and cipher-proofing sensitive encrypted value fields in activity and reasoning events [sdks/community/dart/CHANGELOG.md:8-106]().

Sources: [sdks/community/kotlin/library/build.gradle.kts:30-31](), [sdks/community/java/pom.xml:7-9](), [sdks/community/kotlin/publish.sh:71](), [.github/workflows/publish-kotlin-sdk.yml:1-52](), [sdks/community/go/pkg/core/events/events_test.go:12-43](), [sdks/community/dart/CHANGELOG.md:8-106]()

---

## Child Page References & High-Level Overviews

### 6.1 Kotlin Multiplatform SDK
The Kotlin Multiplatform SDK brings AG-UI support across JVM, Android, and iOS targets. It uses a shared core module (`kotlin-core`) and platform client engines via Ktor. For detailed information, see [Kotlin Multiplatform SDK](#6.1).

### 6.2 Java SDK
The Java SDK is designed for enterprise Java backends, featuring modular packages (`core`, `client`, `http`, `server`) and native Spring AI integration. For detailed information, see [Java SDK](#6.2).

### 6.3 Go, Dart, and Other SDKs
Community SDKs for Go, Dart, Rust, Ruby, and C++ implement event decoding, SSE parsing, and robust client models tailored to each language's idioms. For detailed information, see [Go, Dart, and Other SDKs](#6.3).

### 6.4 Contributing Community SDKs
Guidelines and requirements for building and contributing new language SDKs to the AG-UI protocol ecosystem, detailing conformance testing and serialization expectations. For detailed information, see [Contributing Community SDKs](#6.4).

Sources: [.github/CODEOWNERS:1-14](), [sdks/community/dart/README.md:1-221]()

---

