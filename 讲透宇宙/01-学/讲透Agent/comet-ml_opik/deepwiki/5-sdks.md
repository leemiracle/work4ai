<!-- source: DeepWiki mcp.deepwiki.com · repo comet-ml/opik · page 5 SDKs · fetched 2026-11-13 -->

# SDKs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deployment/helm_chart/opik/Chart.yaml](deployment/helm_chart/opik/Chart.yaml)
- [sdks/typescript/package-lock.json](sdks/typescript/package-lock.json)
- [sdks/typescript/package.json](sdks/typescript/package.json)
- [sdks/typescript/src/opik/integrations/opik-gemini/package-lock.json](sdks/typescript/src/opik/integrations/opik-gemini/package-lock.json)
- [sdks/typescript/src/opik/integrations/opik-gemini/package.json](sdks/typescript/src/opik/integrations/opik-gemini/package.json)
- [sdks/typescript/src/opik/integrations/opik-langchain/package-lock.json](sdks/typescript/src/opik/integrations/opik-langchain/package-lock.json)
- [sdks/typescript/src/opik/integrations/opik-langchain/package.json](sdks/typescript/src/opik/integrations/opik-langchain/package.json)
- [sdks/typescript/src/opik/integrations/opik-openai/package-lock.json](sdks/typescript/src/opik/integrations/opik-openai/package-lock.json)
- [sdks/typescript/src/opik/integrations/opik-openai/package.json](sdks/typescript/src/opik/integrations/opik-openai/package.json)
- [sdks/typescript/src/opik/integrations/opik-vercel/package-lock.json](sdks/typescript/src/opik/integrations/opik-vercel/package-lock.json)
- [sdks/typescript/src/opik/integrations/opik-vercel/package.json](sdks/typescript/src/opik/integrations/opik-vercel/package.json)
- [version.txt](version.txt)

</details>



## Purpose and Scope

This page provides an overview of the Opik client SDKs: the TypeScript/JavaScript SDK and the Python SDK. It covers their structure, design philosophy, and the auto-generated REST API client layer that both SDKs share. As a parent page, it summarizes the architecture at a high level and points to specialized child pages for deep technical details.

---

## SDK Overview

Opik provides two first-party SDKs that allow application code to send traces, spans, feedback scores, datasets, and experiments to the Opik backend.

| SDK | Language | Package Name | Location |
|-----|----------|-------------|----------|
| TypeScript/JavaScript SDK | TypeScript | `opik` (npm) | `sdks/typescript/` |
| Python SDK | Python | `opik` (PyPI) | `sdks/python/` |

Both SDKs wrap the same Opik REST API. Rather than hand-writing HTTP client code in each SDK, both use a **Fern-generated REST client layer** derived from the OpenAPI specification.

```mermaid
---
title: "TypeScript SDK Package Map"
---
graph TD
    core["opik"]
    langchain["opik-langchain"]
    openai["opik-openai"]
    gemini["opik-gemini"]
    vercel["opik-vercel"]

    langchain -->|"peerDep"| core
    openai -->|"peerDep"| core
    gemini -->|"peerDep"| core
    vercel -->|"peerDep"| core
```
Sources: [sdks/typescript/package.json:1-121](), [sdks/typescript/src/opik/integrations/opik-langchain/package.json:1-73](), [sdks/typescript/src/opik/integrations/opik-openai/package.json:1-73](), [sdks/typescript/src/opik/integrations/opik-gemini/package.json:1-79](), [sdks/typescript/src/opik/integrations/opik-vercel/package.json:1-81]()

---

## Architecture and Code Mapping

The SDK architecture bridges high-level user intents (such as tracking execution or evaluating metrics) directly to concrete Python and TypeScript code entities.

```mermaid
---
title: "Opik SDK Client and Pipeline Architecture"
---
graph TD
    UserApp["User Application"] -->|"calls"| OpikClient["Opik class (sdks/python/src/opik/api_objects/opik_client.py)"]
    OpikClient -->|"queues messages"| BatchMgr["BatchManager (sdks/python/src/opik/message_processing/batch_manager.py)"]
    OpikClient -->|"makes REST calls"| RestApi["OpikApi (sdks/python/src/opik/rest_api/__init__.py)"]
```
Sources: [sdks/python/src/opik/api_objects/opik_client.py:1-90](), [sdks/python/src/opik/rest_api/__init__.py:1-10]()

---

## Auto-Generated REST Client Layer

Both SDKs contain a `rest_api/` subdirectory that is **entirely auto-generated** by the Fern tool from the OpenAPI specification. Developers should not edit these files by hand.

| SDK | Generated directory | Entry point |
|-----|--------------------|----|
| Python | `sdks/python/src/opik/rest_api/` | `rest_api/__init__.py` |
| TypeScript | `sdks/typescript/src/opik/rest_api/` | `rest_api/Client.ts` |

The Python generated client exposes a top-level class `OpikApi` (imported as `rest_api_client.OpikApi` within the SDK). The `Opik` client class instantiates it directly [sdks/python/src/opik/api_objects/opik_client.py:188-195]().
Sources: [sdks/python/src/opik/api_objects/opik_client.py:188-195](), [sdks/python/src/opik/rest_api/__init__.py:1-50]()

---

## Design Philosophy

**1. Thin high-level API over generated low-level client**
The developer-facing surface (`Opik` class in Python, the core `opik` package in TypeScript) provides ergonomic methods like `@opik.track`, `create_trace`, `evaluate`, and `get_or_create_dataset`. These methods translate to calls into the generated REST client.

**2. Asynchronous, non-blocking data delivery**
The Python SDK sends trace and span data through a background message processing pipeline using `BatchManager`. This ensures instrumented code is not blocked waiting for HTTP responses. The TypeScript SDK similarly avoids blocking the main event loop.

**3. Integration sub-packages as optional peer dependencies**
In the TypeScript ecosystem, framework integrations (LangChain, OpenAI, Gemini, Vercel AI SDK) are published as separate npm packages. They declare the core `opik` package as a peer dependency to keep the core package lightweight.

**4. Common versioning**
All TypeScript packages and the Helm chart share version identifiers managed via repository state files like `version.txt` [version.txt:1-1]() and `deployment/helm_chart/opik/Chart.yaml:24-29]().
Sources: [version.txt:1-1](), [deployment/helm_chart/opik/Chart.yaml:24-29]()

---

## Child Pages

For detailed technical information on specific SDK components, refer to the following child pages:

- [TypeScript SDK](#5.1) — Overview of the TypeScript SDK ecosystem: the core `opik` package and integration sub-packages.
- [Python SDK](#5.2) — Overview of the Python SDK: `Opik` client, configuration, message pipeline, evaluation framework, CLI.
- [LLM Framework Integrations](#5.3) — LangChain `OpikTracer`, LangGraph, LlamaIndex, Haystack, DSPy, Anthropic, OpenAI/Agents, Bedrock, Google ADK; usage extraction into `OpikUsage`.
- [SDK vs OpenTelemetry Integration Patterns](#5.4) — Compare native SDK integration with OTel-based integration and when each is appropriate.
- [Test Suites and Agent Runner SDK Features](#5.5) — TypeScript `EvaluationEngine`/`TestSuite`/`LLMJudge`, Python `test_suite` objects, `agent_config` APIs, and the in-process runner/pairing bridge used by `opik connect`.

Sources: [sdks/typescript/package.json:1-121]()

---

