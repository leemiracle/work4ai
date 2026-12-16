<!-- source: DeepWiki mcp.deepwiki.com · repo ag-ui-protocol/ag-ui · extra page Platform-Specific Implementations · fetched 2026-11-13 -->

# Platform-Specific Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sdks/community/kotlin/examples/chatapp-shared/src/commonMain/kotlin/com/agui/example/tools/RenderA2UiToolExecutor.kt](sdks/community/kotlin/examples/chatapp-shared/src/commonMain/kotlin/com/agui/example/tools/RenderA2UiToolExecutor.kt)
- [sdks/community/kotlin/library/client/src/commonMain/kotlin/com/agui/client/StatefulAgUiAgent.kt](sdks/community/kotlin/library/client/src/commonMain/kotlin/com/agui/client/StatefulAgUiAgent.kt)
- [sdks/community/kotlin/library/client/src/commonMain/kotlin/com/agui/client/agent/AbstractAgent.kt](sdks/community/kotlin/library/client/src/commonMain/kotlin/com/agui/client/agent/AbstractAgent.kt)
- [sdks/community/kotlin/library/client/src/commonMain/kotlin/com/agui/client/agent/AgentSubscriber.kt](sdks/community/kotlin/library/client/src/commonMain/kotlin/com/agui/client/agent/AgentSubscriber.kt)
- [sdks/community/kotlin/library/client/src/commonMain/kotlin/com/agui/client/chunks/ChunkTransform.kt](sdks/community/kotlin/library/client/src/commonMain/kotlin/com/agui/client/chunks/ChunkTransform.kt)
- [sdks/community/kotlin/library/client/src/commonMain/kotlin/com/agui/client/sse/SseParser.kt](sdks/community/kotlin/library/client/src/commonMain/kotlin/com/agui/client/sse/SseParser.kt)
- [sdks/community/kotlin/library/client/src/commonMain/kotlin/com/agui/client/state/DefaultApplyEvents.kt](sdks/community/kotlin/library/client/src/commonMain/kotlin/com/agui/client/state/DefaultApplyEvents.kt)
- [sdks/community/kotlin/library/client/src/commonMain/kotlin/com/agui/client/verify/EventVerifier.kt](sdks/community/kotlin/library/client/src/commonMain/kotlin/com/agui/client/verify/EventVerifier.kt)
- [sdks/community/kotlin/library/client/src/commonTest/kotlin/com/agui/client/ReviewRegressionTest.kt](sdks/community/kotlin/library/client/src/commonTest/kotlin/com/agui/client/ReviewRegressionTest.kt)
- [sdks/community/kotlin/library/client/src/commonTest/kotlin/com/agui/client/StatefulAgUiAgentTest.kt](sdks/community/kotlin/library/client/src/commonTest/kotlin/com/agui/client/StatefulAgUiAgentTest.kt)
- [sdks/community/kotlin/library/client/src/commonTest/kotlin/com/agui/client/agent/AbstractAgentTest.kt](sdks/community/kotlin/library/client/src/commonTest/kotlin/com/agui/client/agent/AbstractAgentTest.kt)
- [sdks/community/kotlin/library/client/src/commonTest/kotlin/com/agui/client/chunks/ChunkTransformTest.kt](sdks/community/kotlin/library/client/src/commonTest/kotlin/com/agui/client/chunks/ChunkTransformTest.kt)
- [sdks/community/kotlin/library/client/src/commonTest/kotlin/com/agui/client/sse/SseParserTest.kt](sdks/community/kotlin/library/client/src/commonTest/kotlin/com/agui/client/sse/SseParserTest.kt)
- [sdks/community/kotlin/library/client/src/commonTest/kotlin/com/agui/client/state/DefaultApplyEventsTest.kt](sdks/community/kotlin/library/client/src/commonTest/kotlin/com/agui/client/state/DefaultApplyEventsTest.kt)
- [sdks/community/kotlin/library/client/src/commonTest/kotlin/com/agui/client/verify/EventVerifierTest.kt](sdks/community/kotlin/library/client/src/commonTest/kotlin/com/agui/client/verify/EventVerifierTest.kt)
- [sdks/community/kotlin/library/core/src/commonMain/kotlin/com/agui/core/types/AgUiJson.kt](sdks/community/kotlin/library/core/src/commonMain/kotlin/com/agui/core/types/AgUiJson.kt)
- [sdks/community/kotlin/library/core/src/commonMain/kotlin/com/agui/core/types/AgUiSerializersModule.kt](sdks/community/kotlin/library/core/src/commonMain/kotlin/com/agui/core/types/AgUiSerializersModule.kt)
- [sdks/community/kotlin/library/core/src/commonMain/kotlin/com/agui/core/types/AgUiV1.kt](sdks/community/kotlin/library/core/src/commonMain/kotlin/com/agui/core/types/AgUiV1.kt)
- [sdks/community/kotlin/library/core/src/commonMain/kotlin/com/agui/core/types/Events.kt](sdks/community/kotlin/library/core/src/commonMain/kotlin/com/agui/core/types/Events.kt)
- [sdks/community/kotlin/library/core/src/commonMain/kotlin/com/agui/core/types/RunAgentInputSerializer.kt](sdks/community/kotlin/library/core/src/commonMain/kotlin/com/agui/core/types/RunAgentInputSerializer.kt)
- [sdks/community/kotlin/library/core/src/commonMain/kotlin/com/agui/core/types/Types.kt](sdks/community/kotlin/library/core/src/commonMain/kotlin/com/agui/core/types/Types.kt)
- [sdks/community/kotlin/library/core/src/commonTest/kotlin/com/agui/tests/AgUiV1Test.kt](sdks/community/kotlin/library/core/src/commonTest/kotlin/com/agui/tests/AgUiV1Test.kt)
- [sdks/community/kotlin/library/core/src/commonTest/kotlin/com/agui/tests/EventSerializationTest.kt](sdks/community/kotlin/library/core/src/commonTest/kotlin/com/agui/tests/EventSerializationTest.kt)
- [sdks/community/kotlin/library/core/src/commonTest/kotlin/com/agui/tests/LegacyBinaryRunInputTest.kt](sdks/community/kotlin/library/core/src/commonTest/kotlin/com/agui/tests/LegacyBinaryRunInputTest.kt)
- [sdks/community/kotlin/library/core/src/commonTest/kotlin/com/agui/tests/MessageProtocolComplianceTest.kt](sdks/community/kotlin/library/core/src/commonTest/kotlin/com/agui/tests/MessageProtocolComplianceTest.kt)
- [sdks/community/kotlin/library/tools/src/commonMain/kotlin/com/agui/tools/ToolExecutionManager.kt](sdks/community/kotlin/library/tools/src/commonMain/kotlin/com/agui/tools/ToolExecutionManager.kt)

</details>



This page documents the platform-specific implementations of the AG-UI Kotlin Multiplatform (KMP) SDK, covering JVM, Android, and iOS targets. It details the Ktor engine configurations, build system requirements, and how common business logic is bridged to native UI frameworks, along with platform-specific client mechanics like `SseParser` and event pipeline transformations.

For library structure and publishing details, refer to [6.1.1 Library Architecture and Build System]().

---

## Overview

The AG-UI Kotlin SDK utilizes Kotlin Multiplatform to share the vast majority of code while providing specialized implementations tailored for JVM, Android, and iOS environments. This enables consistent AG-UI protocol support across diverse platforms:

| Platform | Target Name                      | Minimum Version  | Ktor Engine                 | Storage Implementation  |
|----------|---------------------------------|------------------|-----------------------------|-------------------------|
| JVM      | `jvm`                           | Java 8+          | `ktor-client-java` / `ktor-client-cio` | Java Preferences (implementation detail) |
| Android  | `android`                       | API 26+          | `ktor-client-android`       | SharedPreferences (platform standard)  |
| iOS      | `iosX64`, `iosArm64`, `iosSimulatorArm64` | iOS 15.0+    | `ktor-client-darwin`        | NSUserDefaults (native storage)         |

These targets ensure that AG-UI clients can deploy across desktop JVM environments, modern Android devices, and iOS devices with minimal platform-specific overhead.

Sources: [sdks/community/kotlin/library/gradle/libs.versions.toml:27-30]()

---

## Build Configuration and Source Sets

The multiplatform build is orchestrated using Gradle Kotlin DSL (`build.gradle.kts`), which defines explicit source sets for each of the supported platforms. Each platform-specific source set brings in the appropriate Ktor HTTP engine to satisfy the `Accept: text/event-stream` transport requirement mandated by AG-UI.

### Source Set Hierarchy and Ktor Engine Mapping

```mermaid
graph TD
    subgraph "Common Logic"
        CommonMain["commonMain<br/>(abstract agent, event models, serializer)"]
    end

    subgraph "Platform Implementations"
        AndroidMain["androidMain<br/>ktor-client-android"]
        JvmMain["jvmMain<br/>ktor-client-java / ktor-client-cio"]
        IosMain["iosMain<br/>ktor-client-darwin"]
    end

    CommonMain --> AndroidMain
    CommonMain --> JvmMain
    CommonMain --> IosMain
    
    subgraph "iOS Specifics"
        IosMain --> IosX64["iosX64"]
        IosMain --> IosArm64["iosArm64"]
        IosMain --> IosSim["iosSimulatorArm64"]
    end
```

These source sets inherit common protocol definitions and base classes from `commonMain`, while injecting platform-specific dependencies and implementations where required, such as HTTP networking and persistence.

Sources: [sdks/community/kotlin/library/client/src/commonMain/kotlin/com/agui/client/agent/AbstractAgent.kt:20-68]()

---

## Platform-Specific Implementations Details

### 1. JVM Implementation

- **Runtime:** Java 8 and above.
- **Ktor Engine:** The JVM target utilizes `ktor-client-java` by default but can be optionally configured to use `ktor-client-cio`.
- **Storage:** Uses Java Preferences API (or similar JVM-side persistent storage) as needed for lightweight configuration or caching.

This setup provides compatibility with desktop environments and JVM-based servers, allowing AG-UI clients to run natively on desktops or backend platforms supporting Java.

---

### 2. Android Implementation

- **Minimum SDK:** API level 26 (Android 8.0 Oreo) or higher.
- **Ktor Engine:** `ktor-client-android` is used to integrate with the Android HTTP stack, including OkHttp support.
- **Packaging:** Android client is built as an `.aar` artifact, enabling easy inclusion into Android app projects.
- **Network Configuration:** Requires enabling `usesCleartextTraffic` in the manifest for development against local or non-HTTPS endpoints.
- **Storage:** Utilizes `SharedPreferences` for local storage needs consistent with Android platform conventions.

This target allows Android apps to integrate AG-UI agents easily without managing low-level network or storage details.

---

### 3. iOS Implementation

- **Targets:** Supports physical devices (`iosArm64`) and simulators (`iosX64`, `iosSimulatorArm64`).
- **Minimum iOS Version:** 15.0 or later.
- **Ktor Engine:** Utilizes `ktor-client-darwin`, which leverages native iOS networking APIs for protocol-compliant streaming and HTTPS support.
- **Interop:** The Kotlin code is compiled into a native framework exposing APIs consumable by Swift/SwiftUI or Objective-C applications.
- **UI Integration:** Compose Multiplatform can be wrapped in a `ComposeUIViewController` to expose the Kotlin UI components inside SwiftUI or UIKit apps.
- **Storage:** Uses `NSUserDefaults` for persistent configuration or caching.

This allows for full AG-UI client capabilities in native iOS apps with shared Kotlin logic.

---

## SSE Parsing and Protection Mechanisms

The client library provides robust parsing of Server-Sent Events (SSE) via `SseParser`, designed to operate reliably across all targets (including memory-constrained native targets where thread stack overflows can crash the process).

```mermaid
graph TD
    Raw["Raw SSE Stream (Flow<String>)"] --> Parser["SseParser.parseFlow"]
    Parser --> DepthCheck["exceedsMaxDepth()"]
    DepthCheck -->|Exceeds 128 levels| DropOrThrow["Drop or Throw (Strict V1)"]
    DepthCheck -->|Valid Depth| JsonDecode["AgUiJson.decodeFromJsonElement"]
    JsonDecode --> ValidEvent["Flow<BaseEvent>"]
```

- **`SseParser`**: Defined in `sdks/community/kotlin/library/client/src/commonMain/kotlin/com/agui/client/sse/SseParser.kt`, it transforms raw JSON strings into parsed `BaseEvent` flows while protecting against excessively nested payloads (`MAX_JSON_DEPTH = 128`) [sdks/community/kotlin/library/client/src/commonMain/kotlin/com/agui/client/sse/SseParser.kt:24-114]().
- **Iterative Depth Scanning**: `exceedsMaxDepth()` iterates over payloads tracking string literals and escape characters to avoid stack overflows on Kotlin/Native where recursion failures take down the entire process [sdks/community/kotlin/library/client/src/commonMain/kotlin/com/agui/client/sse/SseParser.kt:72-93]().

Sources: [sdks/community/kotlin/library/client/src/commonMain/kotlin/com/agui/client/sse/SseParser.kt:24-114]()

---

## AG-UI Interrupt Protocol Support

The Kotlin SDK fully implements the AG-UI Interrupt protocol, enabling agents to pause execution to request human interaction or external tool results. This is reflected in the Kotlin types and supported in all platforms.

### Interrupt Data Flow Diagram

```mermaid
sequenceDiagram
    participant Agent as "AG-UI Agent (Server)"
    participant SDK as "Kotlin SDK (AbstractAgent)"
    participant UI as "Client UI (Compose / Native)"

    Agent->>SDK: RUN_FINISHED { outcome: Interrupt }
    SDK->>UI: Emit state with active Interrupt object
    UI->>SDK: Call resume(List<ResumeEntry>)
    SDK->>Agent: POST /run with RunAgentInput.resume updated
```

- The `RunFinishedEvent` optionally carries an `outcome` representing terminal states or interrupts.
- The SDK tracks state in `AbstractAgent` and `StatefulAgUiAgent` and exposes APIs to drive resumption or cancellation.
- This enables complex workflows with manual approval or asynchronous external tool involvement.

Sources: [sdks/community/kotlin/library/client/src/commonMain/kotlin/com/agui/client/agent/AbstractAgent.kt:20-133](), [sdks/community/kotlin/library/client/src/commonMain/kotlin/com/agui/client/StatefulAgUiAgent.kt:13-118]()

---

## Event Verification Across Platforms

The Kotlin SDK enforces strict AG-UI protocol event ordering and lifecycle through the `EventVerifier` utility, which operates identically across JVM, Android, and iOS targets.

Key Features:
- Ensures runs begin with `RUN_STARTED` and handle terminal events properly [sdks/community/kotlin/library/client/src/commonMain/kotlin/com/agui/client/verify/EventVerifier.kt:102-136]().
- Tracks concurrent open messages and tool calls with attribution by `subagentRunId` [sdks/community/kotlin/library/client/src/commonMain/kotlin/com/agui/client/verify/EventVerifier.kt:30-49]().
- Prevents sending messages or tool-call events out of order.
- Throws `AGUIError` exceptions on protocol violations [sdks/community/kotlin/library/client/src/commonMain/kotlin/com/agui/client/verify/EventVerifier.kt:17]().

This verification effectively mirrors the behavior of TypeScript and Python SDKs to guarantee interoperability and consistent runtime behavior.

Sources: [sdks/community/kotlin/library/client/src/commonMain/kotlin/com/agui/client/verify/EventVerifier.kt:30-148]()

---

## A2UI (Agent-to-UI) Toolkit Support

All platforms support AG-UI's dynamic UI surface updates via the A2UI toolkit:

- **Surface Updates:** Real-time updates use RFC 6902 JSON Patch as implemented by `DefaultApplyEvents.kt` [sdks/community/kotlin/library/client/src/commonMain/kotlin/com/agui/client/state/DefaultApplyEvents.kt:67-111]().
- **Two-Way Binding:** Input components support two-way data synchronization by surface state mutation.
- **Rendering:** Platform-specific renderers can bind AG-UI surfaces to native or Compose Multiplatform UI elements.

This enables complex, interactive agent UIs beyond simple textual chat on all supported platforms.

Sources: [sdks/community/kotlin/library/client/src/commonMain/kotlin/com/agui/client/state/DefaultApplyEvents.kt:67-136]()

---

## Summary Table of Platform Support

| Feature                 | Core Logic (`commonMain`) | Android (`androidMain`) | JVM Desktop (`jvmMain`)       | iOS (`iosMain` and friends)    |
|-------------------------|--------------------------|------------------------|------------------------------|-------------------------------|
| SSE Event Streaming     | Yes                      | Yes                    | Yes                          | Yes                           |
| Ktor HTTP Engine        | Abstract / expects platform engine | `ktor-client-android`      | `ktor-client-java` or `ktor-client-cio` | `ktor-client-darwin`            |
| Interrupt Protocol      | Full support             | Full support           | Full support                 | Full support                  |
| JSON Patch Streaming    | Supported (RFC 6902)     | Supported              | Supported                    | Supported                     |
| Storage Implementation  | Abstract                 | SharedPreferences       | Java Preferences             | NSUserDefaults                |
| Packaging & Distribution| Kotlin Library (KMP)     | `.aar`                  | `.jar` or module             | Native Framework for iOS      |

Sources: [sdks/community/kotlin/library/gradle/libs.versions.toml:27-30]()

---

## Diagram: Natural Language Features to Core Kotlin Code Entities

```mermaid
graph LR
    "SSE_Parsing" -->|Implemented_by| "SseParser.kt"
    "Chunk_Transformation" -->|Pipeline| "ChunkTransform.kt"
    "Event_Verification" -->|Class| "EventVerifier.kt"
    "Interrupt Protocol" -->|Modelled_in| "Events.kt"
    "JSON Patch Application" -->|Logic_in| "DefaultApplyEvents.kt"
    "Chat Application State" -->|Controller| "StatefulAgUiAgent.kt"

    subgraph "Core Types"
        "BaseEvent"["BaseEvent (core/types/Events.kt)"]
        "Message"["Message (core/types/Types.kt)"]
        "RunAgentInput"["RunAgentInput (core/types/Types.kt)"]
    end

    subgraph "Client Logic"
        "AbstractAgent"["AbstractAgent (client/agent/AbstractAgent.kt)"]
        "StatefulAgUiAgent"["StatefulAgUiAgent (client/StatefulAgUiAgent.kt)"]
        "SseParser"["SseParser (client/sse/SseParser.kt)"]
    end

    "AbstractAgent" --> "BaseEvent"
    "StatefulAgUiAgent" --> "RunAgentInput"
    "SseParser" --> "BaseEvent"
```

Sources:  
- [sdks/community/kotlin/library/client/src/commonMain/kotlin/com/agui/client/StatefulAgUiAgent.kt:13-118]()  
- [sdks/community/kotlin/library/client/src/commonMain/kotlin/com/agui/client/verify/EventVerifier.kt:30-148]()  
- [sdks/community/kotlin/library/core/src/commonMain/kotlin/com/agui/core/types/Events.kt:47-164]()  
- [sdks/community/kotlin/library/client/src/commonMain/kotlin/com/agui/client/sse/SseParser.kt:24-114]()

---

## Diagram: AG-UI Protocol Event Flow and Chunk Handling in Kotlin SDK

```mermaid
sequenceDiagram
    participant Incoming as "Incoming SSE Stream"
    participant SseParser as "SseParser.kt"
    participant ChunkTransform as "ChunkTransform.kt"
    participant EventVerifier as "EventVerifier.kt"
    participant StatefulAgent as "StatefulAgUiAgent.kt"

    Incoming->>SseParser: Raw string payloads
    SseParser->>ChunkTransform: Emit parsed BaseEvents
    ChunkTransform->>EventVerifier: Transform chunks into start/content/end triads
    EventVerifier->>StatefulAgent: Validate event state machine rules
    StatefulAgent->>StatefulAgent: Update conversation history and state
```

This flow ensures that the complex chunked streaming protocol is safely parsed, verified, and applied to agent state, supporting rich interactive UIs across JVM, Android, and iOS targets.

Sources: [sdks/community/kotlin/library/client/src/commonMain/kotlin/com/agui/client/sse/SseParser.kt:35-62](), [sdks/community/kotlin/library/client/src/commonMain/kotlin/com/agui/client/chunks/ChunkTransform.kt:35-111](), [sdks/community/kotlin/library/client/src/commonMain/kotlin/com/agui/client/verify/EventVerifier.kt:30-148](), [sdks/community/kotlin/library/client/src/commonMain/kotlin/com/agui/client/StatefulAgUiAgent.kt:133-163]()

---

