<!-- source: DeepWiki mcp.deepwiki.com · repo google/adk-recipes · page 5 Core Recipes (core/) · fetched 2026-11-13 -->

# Core Recipes (core/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contrib/python/brand-aligned-presentations/README.md](contrib/python/brand-aligned-presentations/README.md)
- [contrib/python/financial-advisor/README.md](contrib/python/financial-advisor/README.md)
- [contrib/python/multiformat-hybrid-rag/README.md](contrib/python/multiformat-hybrid-rag/README.md)
- [contrib/python/on-brand-genmedia/README.md](contrib/python/on-brand-genmedia/README.md)
- [core/python/cross-session-memory/README.md](core/python/cross-session-memory/README.md)
- [core/python/deep-search/README.md](core/python/deep-search/README.md)
- [core/python/oauth-user-consent-flow/README.md](core/python/oauth-user-consent-flow/README.md)
- [core/python/safety-plugins/README.md](core/python/safety-plugins/README.md)

</details>



The `core/` directory contains canonical, machine-level Agent Development Kit (ADK) design patterns curated for developer tooling and automated agent workflows [core/python/deep-search/README.md:1-3](). These recipes provide foundational reference architectures—ranging from long-horizon multi-step research agents and multimodal commerce pipelines to voice interactions, observability agents, retrieval systems, and security guardrails.

This is a parent overview page. For granular implementation details, configuration guides, and code walkthroughs, consult the linked child pages.

---

## 5.1. Long-Horizon Harness

The long-horizon harness recipes (such as `deep-search`) implement advanced research workflows that combine multi-step planning, reflection, and Human-in-the-Loop (HITL) validations [core/python/deep-search/README.md:1-23](). These harnesses manage iterative search loops, context window budgets, and subagent delegation over full-stack FastAPI and React frontends [core/python/deep-search/README.md:1-15]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace: Complex Research"
      A["UserResearchPrompt"] --> B["MultiStepPlanningAndStrategy"]
    end

    subgraph "CodeEntitySpace: Harness Infrastructure"
      C["app.config: ResearchConfiguration"] --> D["app.agent: root_agent"]
      D --> E["app: FastAPI Application"]
      F["tests/test_runnability.py: test_agent_runnability"] --> D
    end

    B --> C
```
*Diagram 1: Mapping natural language research goals to code entities in the long-horizon harness.*

For details, see [Long-Horizon Harness](#5.1).

Sources:
- `core/python/deep-search/README.md:1-23`

---

## 5.2. GenMedia for Commerce

The `genmedia4commerce` recipes provide end-to-end multimodal pipelines for retail merchandising, virtual try-on, video transformations, and automated catalog enrichment. These recipes integrate specialized agent teams, image manipulation utilities, and FastAPI serving layers with Model Context Protocol (MCP) clients.

For details, see [GenMedia for Commerce](#5.2).

Sources:
- `core/python/deep-search/README.md:1-15`

---

## 5.3. ADK Voice Agent

The Gemini Live voice recipe implements real-time, non-blocking voice tool interactions supported by thread engines and event log tracking. It supports cross-platform computer execution providers (local, Docker, and Google Compute Engine), connected applications via MCP, and built-in sandbox environments for voice evaluations.

For details, see [ADK Voice Agent](#5.3).

Sources:
- `core/python/deep-search/README.md:1-10`

---

## 5.4. Ambient Quality Agent (AQuA)

The Ambient Quality Agent (AQuA) serves as a specialized observability and telemetry suite for production ADK agents. It aggregates telemetry streams from BigQuery Agent Analytics, Cloud Ops `_AllSpans`, and Cloud Logging to perform automated investigations, duplicate insight reduction, custom metric tracking, and agents-cli extension handling.

For details, see [Ambient Quality Agent (AQuA)](#5.4).

Sources:
- `core/python/deep-search/README.md:1-10`

---

## 5.5. RAG, Memory and Search Patterns

Retrieval-Augmented Generation and search patterns—such as `rag-agent-search`, `rag-vector-search`, and `cross-session-memory`—provide modular knowledge grounding [core/python/cross-session-memory/README.md:1-29](). These patterns implement automated document ingestion pipelines, vector indexing, cross-session preference caching via managed memory topics, and hybrid search tools [core/python/cross-session-memory/README.md:1-29]().

For details, see [RAG, Memory and Search Patterns](#5.5).

Sources:
- `core/python/cross-session-memory/README.md:1-29`

---

## 5.6. Auth, Safety and Small Core Patterns

Atomic core recipes encapsulate user consent flows, runtime authorization, and security filters [core/python/oauth-user-consent-flow/README.md:1-10](). Examples include the `oauth-user-consent-flow` utilizing the `negotiate_creds()` three-stage pattern, pluggable safety filters like `LlmAsAJudge` and the Model Armor API, the `ambient-expense-agent`, and `core/go` placeholders [core/python/oauth-user-consent-flow/README.md:50-92](), [core/python/safety-plugins/README.md:1-22]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace: User Consent & Guardrails"
      U["UserDriveReadRequest"] --> V["OAuthPermissionConsentFlow"]
      W["PromptOrToolViolationCheck"] --> X["SafetyGuardrailEnforcement"]
    end

    subgraph "CodeEntitySpace: Security Implementation"
      Y["app.tools: negotiate_creds"] --> Z["app.plugins: ModelArmorSafetyFilterPlugin"]
      Z --> AA["app.main: Runner Guardrails"]
    end

    V --> Y
    X --> Z
```
*Diagram 2: Bridging natural language security requirements to authentication and safety plugin code entities.*

For details, see [Auth, Safety and Small Core Patterns](#5.6).

Sources:
- `core/python/oauth-user-consent-flow/README.md:1-10`
- `core/python/safety-plugins/README.md:1-22`

---

