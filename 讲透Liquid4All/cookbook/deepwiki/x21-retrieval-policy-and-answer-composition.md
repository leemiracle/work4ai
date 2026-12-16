<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/cookbook · extra page Retrieval, Policy, and Answer Composition · fetched 2026-11-26 -->

# Retrieval, Policy, and Answer Composition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/telco-triage-ios/ARCHITECTURE.md](examples/telco-triage-ios/ARCHITECTURE.md)
- [examples/telco-triage-ios/INTEGRATION_GUIDE.md](examples/telco-triage-ios/INTEGRATION_GUIDE.md)
- [examples/telco-triage-ios/TelcoTriage/Core/Composer/ComposerGrading.swift](examples/telco-triage-ios/TelcoTriage/Core/Composer/ComposerGrading.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Composer/ComposerRoute.swift](examples/telco-triage-ios/TelcoTriage/Core/Composer/ComposerRoute.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/RegexQueryExtractor.swift](examples/telco-triage-ios/TelcoTriage/Core/Intelligence/RegexQueryExtractor.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/RAG/RAGUnit.swift](examples/telco-triage-ios/TelcoTriage/Core/RAG/RAGUnit.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/RAG/RAGUnitCorpus.swift](examples/telco-triage-ios/TelcoTriage/Core/RAG/RAGUnitCorpus.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Retrieval/BM25HierarchyRetriever.swift](examples/telco-triage-ios/TelcoTriage/Core/Retrieval/BM25HierarchyRetriever.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Retrieval/RetrievalContext.swift](examples/telco-triage-ios/TelcoTriage/Core/Retrieval/RetrievalContext.swift)
- [examples/telco-triage-ios/TelcoTriage/Features/Chat/ChatViewModel+GroundedQA.swift](examples/telco-triage-ios/TelcoTriage/Features/Chat/ChatViewModel+GroundedQA.swift)
- [examples/telco-triage-ios/TelcoTriage/Resources/knowledge-base.json](examples/telco-triage-ios/TelcoTriage/Resources/knowledge-base.json)
- [examples/telco-triage-ios/TelcoTriage/Resources/rag-units-v1.json](examples/telco-triage-ios/TelcoTriage/Resources/rag-units-v1.json)
- [examples/telco-triage-ios/TelcoTriageTests/AnswerComposerTests.swift](examples/telco-triage-ios/TelcoTriageTests/AnswerComposerTests.swift)
- [examples/telco-triage-ios/TelcoTriageTests/BM25HierarchyRetrieverSwiftParityTests.swift](examples/telco-triage-ios/TelcoTriageTests/BM25HierarchyRetrieverSwiftParityTests.swift)
- [examples/telco-triage-ios/TelcoTriageTests/Fixtures/retriever_parity_v1.json](examples/telco-triage-ios/TelcoTriageTests/Fixtures/retriever_parity_v1.json)
- [examples/telco-triage-ios/TelcoTriageTests/TelcoDispatcherComposerPathTests.swift](examples/telco-triage-ios/TelcoTriageTests/TelcoDispatcherComposerPathTests.swift)

</details>



## Purpose and Scope

This page documents the RAG corpus architecture, BM25 retrieval engine with Python parity guarantees, retrieval context management, routing policy engines, composer routes, and deterministic answer composition for the Telco Triage reference application (`examples/telco-triage-ios`) in the Liquid AI Cookbook repository. 

For the broader architecture of the Telco Triage assistant, see [examples/telco-triage-ios/ARCHITECTURE.md]() and [examples/telco-triage-ios/INTEGRATION_GUIDE.md]().

---

## 1. RAGUnit Corpus (`rag-units-v1.json`)

The support knowledge base is structured as a collection of canonical RAG units loaded from `Resources/rag-units-v1.json`. Each unit represents a distinct support topic, deep-link destination, or task objective.

### `RAGUnit` Structure

The Swift struct `RAGUnit` mirrors the canonical schema produced by the private ingestion pipeline:

```swift
public struct RAGUnit: Codable, Sendable, Equatable {
    public let pageID: String
    public let taskID: String?
    public let title: String
    public let section: String
    public let level: Int
    public let parentPageID: String?
    public let linkID: String
    public let canonicalURL: String
    public let aliases: [String]
    public let steps: [String]
    public let body: String
    public let sourceDoc: String
    public let citationLabel: String?
    public let actionAffordance: String?
    public let availability: String?
    public let answerSummary: String?
    public let answerFacts: [String]?
    // ...
}
```
*Sources: [examples/telco-triage-ios/TelcoTriage/Core/RAG/RAGUnit.swift:24-61]()*

### Corpus In-Memory Management

`RAGUnitCorpus` loads the JSON file once at application startup, constructing indexed lookups by page ID (`unitsByPageID`), link ID (`unitsByLinkID`), and canonical URL sets (`allCanonicalURLsSet`):

```swift
public final class RAGUnitCorpus: Sendable {
    private let unitsByPageID: [String: RAGUnit]
    private let unitsByLinkID: [String: [RAGUnit]]
    private let allCanonicalURLsSet: Set<String>
    // ...
}
```
*Sources: [examples/telco-triage-ios/TelcoTriage/Core/RAG/RAGUnitCorpus.swift:19-61]()*

Key utility methods on `RAGUnit` include:
* `canonicalURLBare`: Strips query parameters (e.g., `?launchPoint=...`) for equivalence tests [examples/telco-triage-ios/TelcoTriage/Core/RAG/RAGUnit.swift:65-70]().
* `displayLabel`: Resolves user-facing citation labels with a fallback to `title` [examples/telco-triage-ios/TelcoTriage/Core/RAG/RAGUnit.swift:74-77]().
* `queryTargetsTaskObjective(_:minPrecision:)`: Determines whether a query specifically addresses a task objective rather than an internal sub-step [examples/telco-triage-ios/TelcoTriage/Core/RAG/RAGUnit.swift:89-97]().
* `groundingCoverage(forQuery:)`: Computes a length-normalized lexical overlap score between content tokens in the query and the unit's aboutness fields (`title`, `taskID`, `aliases`, `steps`, `section`), used as a policy veto against false-positive scope declines [examples/telco-triage-ios/TelcoTriage/Core/RAG/RAGUnit.swift:129-138]().

Sources: [examples/telco-triage-ios/TelcoTriage/Core/RAG/RAGUnit.swift](), [examples/telco-triage-ios/TelcoTriage/Core/RAG/RAGUnitCorpus.swift]()

---

## 2. BM25HierarchyRetriever & Python Parity

The local ranking engine (`BM25HierarchyRetriever`) is designed for byte-for-byte behavioral parity with the reference Python script (`scripts/telco/retriever.py`). 

### Tokenization & Normalization

`BM25Tokenizer` executes lowercasing, regex-based Wi-Fi variant normalization (`wi-fi`, `Wi‑Fi`, `wi fi` $\rightarrow$ `wifi`), digit-letter boundary splitting (`5GHz` $\rightarrow$ `5 ghz`), alphanumeric filtering, stopword removal, and suffix-stripping stemming:

```swift
public enum BM25Tokenizer {
    private static let stopwords: Set<String> = [
        "a", "an", "and", "are", "as", "at", "be", "by", "can",
        "do", "does", "for", "from", "have", "how", "i", "in", "is",
        "it", "its", "me", "my", "of", "on", "or", "please", "that",
        "the", "this", "to", "what", "when", "where", "which", "will",
        "with", "you", "your", "u", "ur", "im", "ive", "id", "ill",
    ]
    // ...
    public static func tokenize(_ text: String) -> [String] { ... }
}
```
*Sources: [examples/telco-triage-ios/TelcoTriage/Core/Retrieval/BM25HierarchyRetriever.swift:26-90]()*

### Parity Assurance Architecture

```mermaid
graph TD
    NL["Natural Language Query"] --> Tok["BM25Tokenizer.tokenize"]
    Tok --> Rank["BM25HierarchyRetriever.rank"]
    Rank --> Gold["retriever_parity_v1.json"]
    Gold --> Assert["BM25HierarchyRetrieverSwiftParityTests"]
    
    subgraph "Code Entity Space"
    Tok
    Rank
    Assert
    end
```
*Figure 2.1: Retrieval flow mapping text inputs to code verification.*  
Sources: [examples/telco-triage-ios/TelcoTriage/Core/Retrieval/BM25HierarchyRetriever.swift](), [examples/telco-triage-ios/TelcoTriageTests/BM25HierarchyRetrieverSwiftParityTests.swift]()

The test suite `BM25HierarchyRetrieverSwiftParityTests` validates top-1 and top-3 page ID ranking against golden assertions stored in `Fixtures/retriever_parity_v1.json`:

```swift
final class BM25HierarchyRetrieverSwiftParityTests: XCTestCase {
    func test_top1_pageID_matches_python_reference() { ... }
    func test_top3_pageIDs_match_python_reference_in_order() { ... }
}
```
*Sources: [examples/telco-triage-ios/TelcoTriageTests/BM25HierarchyRetrieverSwiftParityTests.swift:16-101]()*

Sources: [examples/telco-triage-ios/TelcoTriage/Core/Retrieval/BM25HierarchyRetriever.swift](), [examples/telco-triage-ios/TelcoTriageTests/BM25HierarchyRetrieverSwiftParityTests.swift]()

---

## 3. Retrieval Context

`RetrievalContext` preserves conversational state across multi-turn exchanges, passing prior assistant responses, active page IDs, and link IDs into the retriever ranking pipeline to prioritize contextually relevant follow-up units:

```swift
let context = RetrievalContext(
    priorAssistantText: "To restart router: select Equipment tile...",
    priorPageID: "02.07",
    priorLinkID: "restart-router"
)
let hits = retriever.rank(query: "Where is the equipment tile", context: context, k: 3)
```
*Sources: [examples/telco-triage-ios/TelcoTriageTests/BM25HierarchyRetrieverSwiftParityTests.swift:123-134]()*

Sources: [examples/telco-triage-ios/TelcoTriage/Core/Retrieval/RetrievalContext.swift](), [examples/telco-triage-ios/TelcoTriageTests/BM25HierarchyRetrieverSwiftParityTests.swift]()

---

## 4. TelcoPolicyEngine Routing Lanes

The `TelcoPolicyEngine` acts as the single deterministic owner for routing decisions, safety checks, handoffs, tool gating, and fallback behaviors, consuming classification signals from the on-device understanding stack.

```mermaid
graph TD
    Query["User Message"] --> Classifiers["LFMEngine / ClassifierHeads"]
    Classifiers --> Understanding["TelcoSharedUnderstanding"]
    Understanding --> PolicyEngine["TelcoPolicyEngine"]
    PolicyEngine -->|localAnswer| RAG["BM25 Retriever & Composer"]
    PolicyEngine -->|localTool| Tool["ToolRegistry / Action Flow"]
    PolicyEngine -->|cloudAssist| Cloud["Account Navigation / Deflection"]
    PolicyEngine -->|humanEscalation| Agent["Live Agent Hand-off"]

    subgraph "Code Entity Space"
    PolicyEngine
    Understanding
    Tool["ToolRegistry"]
    end
```
*Figure 4.1: Policy routing architecture mapping model inferences to execution lanes.*  
Sources: [examples/telco-triage-ios/ARCHITECTURE.md:40-67](), [examples/telco-triage-ios/TelcoTriageTests/TelcoDispatcherComposerPathTests.swift:26-145]()

### Routing Lanes

* `localAnswer`: Handled entirely on-device via RAG evidence lookup and deterministic composition [examples/telco-triage-ios/TelcoTriageTests/TelcoDispatcherComposerPathTests.swift:85-98]().
* `localTool`: Maps user requests to registered `ToolIntent` actions (e.g., `.restartRouter`, `.runSpeedTest`) with confirmation safety gates [examples/telco-triage-ios/TelcoTriageTests/TelcoDispatcherComposerPathTests.swift:50-72]().
* `cloudAssist`: Deflects billing or account-state queries to external systems before RAG evaluation [examples/telco-triage-ios/TelcoTriageTests/TelcoDispatcherComposerPathTests.swift:115-138]().
* `humanEscalation`: Triggers agent handoffs when support complexity exceeds on-device bounds [examples/telco-triage-ios/TelcoTriageTests/TelcoDispatcherComposerPathTests.swift:140-152]().

Sources: [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoPolicyEngine.swift](), [examples/telco-triage-ios/TelcoTriageTests/TelcoDispatcherComposerPathTests.swift]()

---

## 5. ComposerRoute & DeterministicAnswerComposer

Once a policy route and RAG unit are selected, `DeterministicAnswerComposer` formats the final response string without free-form generative hallucination.

### Composer Routes (`ComposerRoute`)

| Route | Behavior |
| :--- | :--- |
| `.ragAnswer` | Formats step-by-step instructions or summarized RAG unit facts with citations [examples/telco-triage-ios/TelcoTriageTests/AnswerComposerTests.swift:96-137]() |
| `.toolAction` | Executes or prompts for confirmation on a registered tool intent [examples/telco-triage-ios/TelcoTriageTests/AnswerComposerTests.swift:139-166]() |
| `.answerPlusAction` | Explains the action procedure while offering to execute the tool [examples/telco-triage-ios/TelcoTriageTests/AnswerComposerTests.swift:168-173]() |
| `.greeting` | Renders a standard welcome response [examples/telco-triage-ios/TelcoTriageTests/AnswerComposerTests.swift:59-65]() |
| `.outOfScope` | Directs unsupported inquiries back to Telco Home Internet scope [examples/telco-triage-ios/TelcoTriageTests/AnswerComposerTests.swift:67-71]() |
| `.liveAgent` | Supplies live support phone contacts [examples/telco-triage-ios/TelcoTriageTests/AnswerComposerTests.swift:78-82]() |

### Rendering Helpers & Dialogue Repair

* `renderLink(label:url:)`: Formats markdown links and escapes brackets safely [examples/telco-triage-ios/TelcoTriageTests/AnswerComposerTests.swift:20-29]().
* `renderStepChain(label:url:steps:)`: Concatenates nested step structures using ` > ` separators while defusing internal conflicting symbols [examples/telco-triage-ios/TelcoTriageTests/AnswerComposerTests.swift:30-47]().
* **Dialogue Repair Verbalizer**: Powered by `telco-dialogue-repair-v4.gguf`, this bounded generative model refines conversational phrasing for follow-up and repair turns under strict prompt constraints [examples/telco-triage-ios/INTEGRATION_GUIDE.md:122]().

Sources: [examples/telco-triage-ios/TelcoTriage/Core/Composer/AnswerComposer.swift](), [examples/telco-triage-ios/TelcoTriage/Core/Composer/ComposerRoute.swift](), [examples/telco-triage-ios/TelcoTriageTests/AnswerComposerTests.swift]()

---

