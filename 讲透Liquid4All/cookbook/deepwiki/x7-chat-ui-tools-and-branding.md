<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/cookbook · extra page Chat UI, Tools, and Branding · fetched 2026-11-26 -->

# Chat UI, Tools, and Branding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/telco-triage-ios/TelcoTriage/Core/Composer/DialogueRepairVerbalizer.swift](examples/telco-triage-ios/TelcoTriage/Core/Composer/DialogueRepairVerbalizer.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/ConversationSupportTypes.swift](examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/ConversationSupportTypes.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Orchestration/TelcoSupportSession.swift](examples/telco-triage-ios/TelcoTriage/Core/Orchestration/TelcoSupportSession.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Routing/RoutingTypes.swift](examples/telco-triage-ios/TelcoTriage/Core/Routing/RoutingTypes.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Tools/ToolRegistry.swift](examples/telco-triage-ios/TelcoTriage/Core/Tools/ToolRegistry.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Voice/LFMAudioTranscriber.swift](examples/telco-triage-ios/TelcoTriage/Core/Voice/LFMAudioTranscriber.swift)
- [examples/telco-triage-ios/TelcoTriage/Features/Branding/AppModeEnvironment.swift](examples/telco-triage-ios/TelcoTriage/Features/Branding/AppModeEnvironment.swift)
- [examples/telco-triage-ios/TelcoTriage/Features/Branding/BrandRegistry.swift](examples/telco-triage-ios/TelcoTriage/Features/Branding/BrandRegistry.swift)
- [examples/telco-triage-ios/TelcoTriage/Features/Branding/BrandTheme.swift](examples/telco-triage-ios/TelcoTriage/Features/Branding/BrandTheme.swift)
- [examples/telco-triage-ios/TelcoTriage/Features/Chat/ChatMessage.swift](examples/telco-triage-ios/TelcoTriage/Features/Chat/ChatMessage.swift)
- [examples/telco-triage-ios/TelcoTriage/Features/Chat/ChatView.swift](examples/telco-triage-ios/TelcoTriage/Features/Chat/ChatView.swift)
- [examples/telco-triage-ios/TelcoTriage/Features/Chat/TraceRow.swift](examples/telco-triage-ios/TelcoTriage/Features/Chat/TraceRow.swift)
- [examples/telco-triage-ios/TelcoTriage/Features/DemoCustomer/CustomerProfile.swift](examples/telco-triage-ios/TelcoTriage/Features/DemoCustomer/CustomerProfile.swift)
- [examples/telco-triage-ios/TelcoTriage/Features/DemoTools/DemoToolRegistry.swift](examples/telco-triage-ios/TelcoTriage/Features/DemoTools/DemoToolRegistry.swift)
- [examples/telco-triage-ios/TelcoTriage/Features/DemoTools/RestartRouterTool.swift](examples/telco-triage-ios/TelcoTriage/Features/DemoTools/RestartRouterTool.swift)
- [examples/telco-triage-ios/TelcoTriage/Features/DemoTools/ToggleParentalControlsTool.swift](examples/telco-triage-ios/TelcoTriage/Features/DemoTools/ToggleParentalControlsTool.swift)
- [examples/telco-triage-ios/TelcoTriage/Features/Settings/SettingsView.swift](examples/telco-triage-ios/TelcoTriage/Features/Settings/SettingsView.swift)
- [examples/telco-triage-ios/TelcoTriageTests/ConversationStateTests.swift](examples/telco-triage-ios/TelcoTriageTests/ConversationStateTests.swift)

</details>



This document details the chat user interface, conversation state management, routing types, tool registries, voice transcription integration, and branding layers of the Telco Triage reference application (`examples/telco-triage-ios/TelcoTriage/`).

---

## 1. SwiftUI Chat Architecture and Components

The chat interface is anchored by `ChatView` and `ChatViewModel`, rendering rich conversational turns via `ChatMessage` structs and performance/audit metadata via `TraceRow`.

### ChatView and ChatMessage Model

`ChatMessage` encapsulates message metadata including role, timestamps, PII spans, deep links, tool decisions, attached images, and a detailed `CallTrace` [examples/telco-triage-ios/TelcoTriage/Features/Chat/ChatMessage.swift:4-87](). 

`ChatView` [examples/telco-triage-ios/TelcoTriage/Features/Chat/ChatView.swift:4-153]() coordinates the message list, input bar, starter chips, and sheet presentations (such as `PIIInspectSheet`, `KBArticleView`, `PhotoPicker`, and `ToolConfirmationSheet`). It also manages the engineering mode toggle via a 2-second long-press gesture on the title lockup [examples/telco-triage-ios/TelcoTriage/Features/Chat/ChatView.swift:65-83]().

```mermaid
graph TD
    CV["ChatView"] --> VM["ChatViewModelHolder / ChatViewModel"]
    VM --> CM["ChatMessage"]
    CM --> TR["CallTrace"]
    CM --> TD["ToolDecision"]
    CV --> TS["ToolConfirmationSheet"]
    CV --> PS["PIIInspectSheet"]
    
    subsup["Natural Language Space to Code Entity Space"]
    style subsup fill:none,stroke:none
```
*Sources: [examples/telco-triage-ios/TelcoTriage/Features/Chat/ChatMessage.swift:1-87](), [examples/telco-triage-ios/TelcoTriage/Features/Chat/ChatView.swift:4-153]()*

### TraceRow Telemetry

`TraceRow` displays an always-on 4-cell audit row under each assistant message [examples/telco-triage-ios/TelcoTriage/Features/Chat/TraceRow.swift:3-37](). The cells display:
1. **POLICY / INTENT**: Active telco policy lane or legacy intent with a confidence tint [examples/telco-triage-ios/TelcoTriage/Features/Chat/TraceRow.swift:46-67]().
2. **SOURCE**: Tool identifier or RAG page citation ID [examples/telco-triage-ios/TelcoTriage/Features/Chat/TraceRow.swift:110-130]().
3. **LATENCY**: Wall-clock time and stage breakdown (`understanding`, `retrieval`, `policy`, `composer`) [examples/telco-triage-ios/TelcoTriage/Features/Chat/TraceRow.swift:151-167]().
4. **EGRESS**: Zero bytes egress confirmation indicator (`0 bytes on-device ✓`) [examples/telco-triage-ios/TelcoTriage/Features/Chat/TraceRow.swift:30-31]().

*Sources: [examples/telco-triage-ios/TelcoTriage/Features/Chat/TraceRow.swift:1-175]()*

---

## 2. Conversation State Management & Detectors

Session-scoped conversation state is maintained using `ConversationState` and pure-function detectors within `ConversationStateRecorder` [examples/telco-triage-ios/TelcoTriage/Features/Chat/ChatMessage.swift](), [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/ConversationSupportTypes.swift:76-124]().

### Natural Language to Code Entity Bridge: Conversation State Detectors

```mermaid
graph TD
    NL1["User: 'Can I talk to a real person?'"] --> DS1["ConversationStateRecorder.isLiveAgentRequest()"]
    NL2["User: 'That didn't work'"] --> DS2["ConversationStateRecorder.isDidntWorkContinuation()"]
    NL3["User: 'Yes / Sure / OK'"] --> DS3["ConversationStateRecorder.isBareAffirmative()"]
    
    DS1 --> CS["ConversationState / ConversationSnapshot"]
    DS2 --> CS
    DS3 --> CS
    
    subsup["Natural Language Space to Code Entity Space"]
    style subsup fill:none,stroke:none
```
*Sources: [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/ConversationSupportTypes.swift:76-124](), [examples/telco-triage-ios/TelcoTriageTests/ConversationStateTests.swift:16-90]()*

The detectors use regular expressions with strict word boundaries to avoid false positives (e.g., rejecting "travel agency" or "agentic pre-flight" when checking for live agent requests) [examples/telco-triage-ios/TelcoTriage/TelcoTriageTests/ConversationStateTests.swift:30-36](). A `ConversationSnapshot` provides a sendable, immutable projection of session stats for the policy and NBA layers [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/ConversationSupportTypes.swift:7-44]().

*Sources: [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/ConversationSupportTypes.swift:7-44](), [examples/telco-triage-ios/TelcoTriageTests/ConversationStateTests.swift:1-144]()*

---

## 3. Routing Types & Tool Intents

The application routes queries through local inference lanes defined by `RoutingPath` and maps intents via `ToolIntent` [examples/telco-triage-ios/TelcoTriage/Core/Routing/RoutingTypes.swift:6-113]().

| Routing Path | Description | UI Representation |
| --- | --- | --- |
| `answerWithRAG` | Grounded Q&A using BM25 retrieval over canonical support units. | RAG citation chip & "Read full article" link |
| `toolCall` | LFM selects a tool execution (e.g., restart router, speed test). | `ToolDecisionCard` with confirmation |
| `personalized` | Direct reasoning over `CustomerContext` snapshot (plan, equipment). | Summary card / direct text |
| `outOfScope` | Intent classifier emitted out-of-scope or unknown with low confidence. | Privacy-reinforcing deflection reply |

`ToolIntent` maps hyphenated model output strings (e.g., `"restart-router"`, `"enable-wps"`) to Swift enum cases and indicates whether execution requires user confirmation (`requiresConfirmation`) [examples/telco-triage-ios/TelcoTriage/Core/Routing/RoutingTypes.swift:44-96]().

*Sources: [examples/telco-triage-ios/TelcoTriage/Core/Routing/RoutingTypes.swift:1-121]()*

---

## 4. Tool Registry and Individual Device Tools

`ToolRegistry` provides plugin-style lookup for concrete `Tool` implementations by intent or identifier [examples/telco-triage-ios/TelcoTriage/Core/Tools/ToolRegistry.swift:3-28](). 

```swift
public final class ToolRegistry: Sendable {
    private let tools: [Tool]
    public func tool(for intent: ToolIntent) -> Tool? { ... }
    public func tool(id: String) -> Tool? { ... }
    public var all: [Tool] { tools }
}
```
*Sources: [examples/telco-triage-ios/TelcoTriage/Core/Tools/ToolRegistry.swift:12-28]*

Concrete tools interact with the customer's managed state (`CustomerContext.managedDevices`). Destructive or state-mutating actions (such as `RestartRouterTool` or `ToggleParentalControlsTool`) check confirmation flags before execution.

*Sources: [examples/telco-triage-ios/TelcoTriage/Core/Tools/ToolRegistry.swift:1-28]()*

---

## 5. Customer Context & Settings Layer

`SettingsView` lets users and engineers toggle app modes, inspect active on-device models, view RAG status, reset session telemetry, and inspect build metadata [examples/telco-triage-ios/TelcoTriage/Features/Settings/SettingsView.swift:3-138]().

| Section | Customer Mode | Engineering Mode |
| --- | --- | --- |
| **Experience mode** | Clean chat experience (traces hidden) | Full instrumentation (traces, latency counters) |
| **Local AI runtime** | Status indicator | Detailed corpus unit counts, retriever type, and repair verbalizer status |
| **Active artifacts** | Hidden | Lists active base model, understanding adapters, and packaged heads |
| **Session metrics** | Hidden | Token ledger stats, on-device answers, and tool deflections |

*Sources: [examples/telco-triage-ios/TelcoTriage/Features/Settings/SettingsView.swift:1-142]()*

---

## 6. Voice Transcription & Pipeline Integration

`LFMAudioTranscriber` implements `VoiceTranscriber`, providing on-device speech-to-text powered by `LFM2.5-Audio-1.5B` via the LEAP SDK [examples/telco-triage-ios/TelcoTriage/Core/Voice/LFMAudioTranscriber.swift:6-28]().

* **Model Source**: Loaded via manifest URL pointing to HuggingFace (`LiquidAI/LFM2.5-Audio-1.5B-GGUF-LEAP`) with `Q4_0` quantization [examples/telco-triage-ios/TelcoTriage/Core/Voice/LFMAudioTranscriber.swift:37-57]().
* **ASR Mode**: Driven by the prompt `"Perform ASR."` for sequential audio-in, text-out generation [examples/telco-triage-ios/TelcoTriage/Core/Voice/LFMAudioTranscriber.swift:59-64]().
* **Resource Lifecycle**: Manages lazy loading on initial listening requests and unloads models cleanly via `ModelRunner.unload()` to release Metal command queues and memory-mapped buffers [examples/telco-triage-ios/TelcoTriage/Core/Voice/LFMAudioTranscriber.swift:101-137]().

*Sources: [examples/telco-triage-ios/TelcoTriage/Core/Voice/LFMAudioTranscriber.swift:1-152]()*

---

## 7. Branding and Theme Layer

`BrandRegistry` provides a plugin-style registry for white-label brand themes (`BrandTheme`) [examples/telco-triage-ios/TelcoTriage/Features/Branding/BrandRegistry.swift:4-29](). 

* Adding a new theme requires implementing `BrandTheme` and registering it in `BrandRegistry.init(available:)` [examples/telco-triage-ios/TelcoTriage/Features/Branding/BrandRegistry.swift:14-19]().
* Selected themes persist via `UserDefaults` (`selectedBrandID`), allowing zero-change view re-skinning across carriers or enterprise deployments [examples/telco-triage-ios/TelcoTriage/Features/Branding/BrandRegistry.swift:11-28]().

*Sources: [examples/telco-triage-ios/TelcoTriage/Features/Branding/BrandRegistry.swift:1-29]()*

---

