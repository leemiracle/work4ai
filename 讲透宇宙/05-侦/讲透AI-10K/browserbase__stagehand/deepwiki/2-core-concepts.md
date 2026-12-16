<!-- source: DeepWiki mcp.deepwiki.com · repo browserbase/stagehand · page 2 Core Concepts · fetched 2026-11-19 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/protocol/schemas.ts](packages/protocol/schemas.ts)
- [packages/protocol/stagehand.v4.json](packages/protocol/stagehand.v4.json)
- [packages/sdk-go/client_test.go](packages/sdk-go/client_test.go)
- [packages/sdk-go/models_test.go](packages/sdk-go/models_test.go)
- [packages/sdk-python/src/stagehand/_generated/models.py](packages/sdk-python/src/stagehand/_generated/models.py)
- [packages/sdk-python/tests/test_generated_models.py](packages/sdk-python/tests/test_generated_models.py)
- [packages/sdk-ts/tests/packageContract.test.ts](packages/sdk-ts/tests/packageContract.test.ts)
- [packages/sdk-ts/tests/stagehandCreate.test.ts](packages/sdk-ts/tests/stagehandCreate.test.ts)

</details>



**Purpose and Scope**: This document explains the fundamental design philosophy and architectural concepts of Stagehand v4. It covers the transition from agent-centric to code-centric automation, the protocol-first architecture enabling multi-language parity, core AI primitives (`act`, `extract`, `observe`), caching strategies, and execution patterns. For detailed technical deep-dives, refer to the linked child pages.

---

## 2.1 AI-Driven Browser Automation Philosophy

Stagehand v4 embraces a hybrid model combining AI primitives with deterministic Playwright-style APIs to deliver robust and maintainable browser automation [README.md:49-89](). The previous all-in-one agent abstraction was removed, focusing instead on explicit AI-powered primitives and fine-grained code control [README.md:59-83]().

- **AI Primitives:**
  - `act()` — Execute natural language instructions to perform UI actions with AI self-healing [README.md:73-75]().
  - `extract()` — Pull structured, schema-validated data from pages [README.md:77-83]().
  - `observe()` — Discover actionable elements on a page, returning selectors usable deterministically [README.md:67-71]().

- **Deterministic APIs:** Use conventional Playwright-style methods (`page.goto`, `page.locator().fill()`, etc.) when no inference or AI is desired [README.md:65-71]().

This design lets developers mix AI-driven steps with classical, deterministic browser control within the same workflow, balancing reliability and flexibility. For details, see [AI-Driven Browser Automation Philosophy](#2.1).

### Natural Language Space to Code Entity Space: AI Primitives

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Act["\"Click the login button\""]
        NL_Extract["\"Extract product price\""]
        NL_Observe["\"Find submit buttons\""]
    end

    subgraph "CodeEntitySpace"
        FnAct["Stagehand.act()"]
        FnExtract["Stagehand.extract()"]
        FnObserve["Stagehand.observe()"]
        FnLocator["Page.locator()"]
    end

    NL_Act --> FnAct
    NL_Extract --> FnExtract
    NL_Observe --> FnObserve
    FnObserve --> FnLocator
```

Sources:  
- [README.md:49-89]()

---

## 2.2 Protocol-First Architecture and Multi-Language SDKs

Stagehand v4 employs a *protocol-first* design: a shared JSON-RPC protocol defined by configuration and schema specifications drives consistent SDK implementations across TypeScript, Python, and Go [README.md:53-198](). 

- **In-Browser Extension Runtime:** Commands are executed by a Chrome DevTools Protocol (CDP) extension runtime running next to the page, minimizing latency and improving reliability.

- **SDK Factories:**  
  Creation and initialization across languages are parallel, with factory methods such as:
  - TypeScript: `Stagehand.create()` [README.md:59-62]()
  - Python: `Stagehand.create()` [README.md:116-120]()
  - Go: `stagehand.Create()` [README.md:195-199]()

This architecture enables consistent APIs, error handling, and behavior across language bindings without duplication. For details, see [Protocol-First Architecture and Multi-Language SDKs](#2.2).

### Natural Language Space to Code Entity Space: SDK Factories and Protocols

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Task["\"Launch browser and initialize Stagehand\""]
    end

    subgraph "CodeEntitySpace"
        TS_Factory["Stagehand.create()"]
        Py_Factory["Stagehand.create()"]
        Go_Factory["stagehand.Create()"]
        BrowserBase["localBrowser.launch()"]
    end

    NL_Task --> BrowserBase
    BrowserBase --> TS_Factory
    BrowserBase --> Py_Factory
    BrowserBase --> Go_Factory
```

Sources:  
- [README.md:53-198]()

---

## 2.3 Caching and Deterministic Replay

To reduce inference costs and improve stability, Stagehand v4 integrates server-side caching via the Browserbase Cache service. The results of AI primitives (`act()`, `observe()`, `extract()`) are stored keyed by the natural language instruction, page state, and context.

- **Observe+Act Pattern:** Using `observe()` to discover actionable selectors, then passing those selectors deterministically into `act()` reduces redundant inference by reusing cached analysis [README.md:67-74]().

- **Cache Keys:** Constructed from instructions and DOM snapshots to reliably identify identical requests for reuse.

This system enables deterministic replay of automations, eliminating per-run LLM calls and making production usage feasible. For details, see [Caching and Deterministic Replay](#2.3).

Sources:  
- [README.md:49-89]()

---

## 2.4 Code Mode vs. Tool Calling

Stagehand v4's design supports two complementary usage patterns:

1. **Code Mode:**  
   Developers and assistants author Stagehand scripts upfront as code. AI primitives are embedded in code but the workflow runs deterministically. This supports debugging, maintainability, and version control [README.md:53-89]().

2. **Tool Calling:**  
   External LLMs drive live browser sessions by invoking Stagehand primitives remotely as tools (for example, via the MCP protocol). This supports dynamic, interactive agent workflows.

Choosing between these depends on the use case: development and testing favor code mode, while live agent deployments often use tool calling. For details, see [Code Mode vs. Tool Calling](#2.4).

Sources:  
- [README.md:49-89]()

---

# Summary

Stagehand v4’s core concepts unify AI-powered and deterministic browser automation through a protocol-driven architecture enabling multi-language SDK parity. The clear separation of AI primitives (`act`, `extract`, `observe`), combined with server-side caching, underpins its reliable, scalable automation model. The shift from agent-driven to code-centric workflows enables developer control, transparency, and debuggability, while tool calling remains an option for interactive applications.

For detailed technical explanations, implementation specifics, and best practices see the child pages:

- [AI-Driven Browser Automation Philosophy](#2.1)  
- [Protocol-First Architecture and Multi-Language SDKs](#2.2)  
- [Caching and Deterministic Replay](#2.3)  
- [Code Mode vs. Tool Calling](#2.4)  

---

Sources:  
- [README.md:49-198]()

---

