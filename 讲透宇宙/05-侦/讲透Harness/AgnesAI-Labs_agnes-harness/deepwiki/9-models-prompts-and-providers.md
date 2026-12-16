<!-- source: DeepWiki mcp.deepwiki.com · repo AgnesAI-Labs/agnes-harness · page 9 Models, Prompts and Providers · fetched 2026-11-13 -->

# Models, Prompts and Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ai/src/adapters/pi/index.ts](packages/ai/src/adapters/pi/index.ts)
- [packages/ai/src/adapters/pi/translate.ts](packages/ai/src/adapters/pi/translate.ts)
- [packages/ai/src/guard.ts](packages/ai/src/guard.ts)
- [packages/ai/src/provider.ts](packages/ai/src/provider.ts)
- [packages/ai/test/guard.test.ts](packages/ai/test/guard.test.ts)
- [packages/ai/test/pi-errors.test.ts](packages/ai/test/pi-errors.test.ts)
- [packages/ai/test/sent-body-matrix.test.ts](packages/ai/test/sent-body-matrix.test.ts)
- [packages/ai/test/usage.test.ts](packages/ai/test/usage.test.ts)
- [packages/code/prompts/environment.md](packages/code/prompts/environment.md)
- [packages/code/src/extensions/code-mode/environment.ts](packages/code/src/extensions/code-mode/environment.ts)
- [packages/code/src/extensions/code-mode/prompts.ts](packages/code/src/extensions/code-mode/prompts.ts)
- [packages/code/test/prompt-host.test.ts](packages/code/test/prompt-host.test.ts)
- [packages/code/test/prompt-operation.test.ts](packages/code/test/prompt-operation.test.ts)
- [packages/core/test/derive.test.ts](packages/core/test/derive.test.ts)
- [packages/host/test/cache-prefix/cross-session.test.ts](packages/host/test/cache-prefix/cross-session.test.ts)
- [packages/protocol/fixtures/events/i2-types.jsonl](packages/protocol/fixtures/events/i2-types.jsonl)
- [packages/protocol/schema/resource-control.json](packages/protocol/schema/resource-control.json)
- [packages/resource-control-contracts/src/gen/resource-control.ts](packages/resource-control-contracts/src/gen/resource-control.ts)

</details>



The Models, Prompts, and Providers subsystem handles the interface between Agnes Harness (AGH) and external Large Language Models. It manages vendor adapters (`pi`), provider registries, API keys and secure credentials, usage accounting, error classification, and deterministic prompt assembly via code mode operations.

For detailed technical references, refer to the child pages:
- [AI Provider Adapters](#9.1) — Pi adapter architecture, provider registry, credential resolution, usage accounting, guards, and error mapping.
- [Prompt Assembly and Code Mode](#9.2) — Prompt host, coding doctrine, environment prompts, presets matrix, and cache prefix behavior.

---

## 9.1 AI Provider Adapters

The AI adapter layer abstracts vendor-specific wire protocols, normalizing them into a unified stream of inference events [packages/ai/src/adapters/pi/index.ts:1-21](). Through the `PiAdapter` and `ManualRoute` configurations, Agnes routes requests to OpenAI, Anthropic, Bedrock, Vertex, or custom gateways while enforcing security invariants like absolute URL validation [packages/ai/src/adapters/pi/index.ts:106-118]() and credential separation [packages/ai/src/adapters/pi/index.ts:77-88]().

The inference lifecycle [packages/ai/src/provider.ts:47-102]() resolves routes using `resolveSelection()`, validates contracts against the `ContractStore`, and runs guarded streams that handle timeouts (`firstToken`, `total`), rate limits, and structured error mapping via `classifyPiError()` [packages/ai/test/pi-errors.test.ts:35-55]().

```mermaid
graph TD
  A["ClientRequest"] -->|req| B["runInference()"]
  B -->|resolveSelection()| C["RegistryLookup"]
  C -->|hit.adapter.stream()| D["PiAdapter"]
  D -->|Wire Protocol| E["Vendor Endpoint"]
  E -->|Raw Stream| F["classifyPiError() & Guard"]
  F -->|InferenceEvents| G["Ledger / Kernel"]

  subgraph "Code Entity Space"
    B
    C
    D
    F
  end

  subgraph "Natural Language Space"
    A["Client Request"]
    E["Vendor Endpoint"]
    G["Ledger and Turn Result"]
  end
```
*Diagram 1: Natural Language to Code Entity Mapping for Inference Routing.*

For complete implementation details, error mapping strategies, and usage accounting mechanics, see [AI Provider Adapters](#9.1).

**Sources:**
- `packages/ai/src/adapters/pi/index.ts:1-118`
- `packages/ai/src/provider.ts:47-102`
- `packages/ai/test/pi-errors.test.ts:35-55`

---

## 9.2 Prompt Assembly and Code Mode

Prompt construction in Agnes separates stable installation-wide facts from volatile request-scoped parameters to maximize prompt caching efficiency across turns and sessions [packages/code/src/extensions/code-mode/prompts.ts:72-123](). 

The `code:prompts` operation (`createPromptOperation`) divides context into two channels [packages/code/src/extensions/code-mode/prompts.ts:84-121]():
1. **Prompt Sections**: Static or semi-static markdown parts (such as `persona`, `environment` [packages/code/src/extensions/code-mode/environment.ts:8-12](), `coding-doctrine`, and SDK definitions) that maintain a byte-identical prefix across sessions [packages/host/test/cache-prefix/cross-session.test.ts:38-110]().
2. **Runtime Context**: Volatile parameters (such as `date`, `sessionKey`, `model`, `cwd`, and `enforcement` level) that are injected into a tail user-role message [packages/code/src/extensions/code-mode/environment.ts:27-37]() rather than breaking the system-prompt cache prefix [packages/code/test/prompt-host.test.ts:101-113]().

```mermaid
graph TD
  A["OpContext & PromptDeps"] -->|createPromptOperation()| B["PromptOperation"]
  B -->|promptSections| C["System Prefix Cache"]
  B -->|runtimeSnapshotFacts()| D["Tail Runtime Context Message"]
  C -->|Byte-Identical Wire Payload| E["Vendor LLM API"]
  D -->|Volatile Request Facts| E

  subgraph "Code Entity Space"
    B
    C
    D
  end

  subgraph "Natural Language Space"
    A["Agent Session and Environment"]
    E["LLM Inference Engine"]
  end
```
*Diagram 2: Natural Language to Code Entity Mapping for Prompt Assembly.*

For details on the prompt host, preset matrices, environment markdown templates [packages/code/prompts/environment.md:1-7](), and caching behavior, see [Prompt Assembly and Code Mode](#9.2) (referencing [Prompt Assembly and Code Mode](#9.2)).

**Sources:**
- `packages/code/src/extensions/code-mode/prompts.ts:72-123`
- `packages/code/src/extensions/code-mode/environment.ts:1-52`
- `packages/code/prompts/environment.md:1-8`
- `packages/code/test/prompt-host.test.ts:101-145`
- `packages/host/test/cache-prefix/cross-session.test.ts:38-110`

---

