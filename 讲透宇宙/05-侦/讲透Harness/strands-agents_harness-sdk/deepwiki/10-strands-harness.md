<!-- source: DeepWiki mcp.deepwiki.com · repo strands-agents/harness-sdk · page 10 Strands Harness · fetched 2026-11-13 -->

# Strands Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [harness-py/README.md](harness-py/README.md)
- [harness-py/src/strands_harness/agent.py](harness-py/src/strands_harness/agent.py)
- [harness-py/src/strands_harness/defaults.py](harness-py/src/strands_harness/defaults.py)
- [harness-py/src/strands_harness/memory.py](harness-py/src/strands_harness/memory.py)
- [harness-py/tests/test_config.py](harness-py/tests/test_config.py)
- [harness-py/tests/test_models.py](harness-py/tests/test_models.py)
- [harness-ts/README.md](harness-ts/README.md)
- [harness-ts/src/agent.ts](harness-ts/src/agent.ts)
- [harness-ts/src/defaults.ts](harness-ts/src/defaults.ts)
- [harness-ts/src/memory.ts](harness-ts/src/memory.ts)
- [harness-ts/test/config.test.ts](harness-ts/test/config.test.ts)
- [harness-ts/test/models.test.ts](harness-ts/test/models.test.ts)
- [site/src/config/navigation.yml](site/src/config/navigation.yml)
- [site/src/content/docs/user-guide/harness/configure/memory.mdx](site/src/content/docs/user-guide/harness/configure/memory.mdx)
- [site/src/content/docs/user-guide/harness/versioning.mdx](site/src/content/docs/user-guide/harness/versioning.mdx)
- [site/src/content/docs/user-guide/sdk/memory/managing-memory.mdx](site/src/content/docs/user-guide/sdk/memory/managing-memory.mdx)
- [strands-cli/README.md](strands-cli/README.md)
- [team/COMPATIBILITY.md](team/COMPATIBILITY.md)
- [team/FEATURE_LIFECYCLE.md](team/FEATURE_LIFECYCLE.md)
- [team/README.md](team/README.md)

</details>



## Purpose and Scope

The **Strands Harness** (`strands-harness` in Python, `@strands-agents/harness` in TypeScript) provides a batteries-included, production-ready agent initialized in a single function call `[harness-ts/README.md:36-39]`, `[harness-py/README.md:37-40]()`. It composes the building blocks of the Strands Harness SDK—such as model loops, tool registries, just-in-time context management, session persistence, skills, long-term memory, and hooks—into a cohesive agent equipped with tested defaults and a tuned system prompt `[harness-ts/README.md:38-42]`, `[harness-py/README.md:39-43]()`. 

Because the harness returns a standard `Agent` instance (`strands.Agent` in Python, `Agent` in TypeScript), all defaults remain fully overridable and extensible `[harness-ts/README.md:40-42]`, `[harness-py/README.md:41-43]()`.

```mermaid
graph TD
Title: "Natural Language Space to Code Entity Space: Harness Initialization"
UserIntent[""User Intent / Harness Configuration""] --> Factory[""createHarness() / create_harness()""]
Factory --> AgentEntity[""Agent class (strands/agent.py / agent.ts)""]
Factory --> ToolSet[""Built-in Tools (_builtin_tools / buildBuiltinTools)""]
Factory --> ContextSys[""ContextOffloader & ContextManager""]
Factory --> MemorySys[""MemoryManager & AgentSkills""]
```

Sources: `[harness-py/src/strands_harness/agent.py:1-103]`, `[harness-ts/src/agent.ts:1-55]()`

---

## The Harness Factory (`create_harness` / `createHarness`)

The core entry point for both packages is the asynchronous factory function `create_harness()` (Python) and `createHarness()` (TypeScript) `[harness-py/src/strands_harness/agent.py:1-103]`, `[harness-ts/src/agent.ts:1-78]()`. Model providers are loaded on demand, requiring only the peer dependencies for the specific models in use `[harness-ts/README.md:79-80]()`.

```mermaid
graph LR
Title: "Harness Component Assembly Flow"
ConfigInput[""Harness Options / JSON Config""] --> Normalize[""normalize_harness_agent_config()""]
Normalize --> Resolution[""resolveModel() & resolveInterventions()""]
Resolution --> Assembly[""createHarness() Assembly Pipeline""]
Assembly --> OutputAgent[""Fully Assembled Agent Instance""]
```

Sources: `[harness-py/tests/test_config.py:27-56]`, `[harness-ts/test/config.test.ts:21-49]()`

---

## Sensible Defaults & The Harness Contract

Out of the box, the harness configures an agent with frontier model routing, reasoning enabled, pre-built shell and file utilities, web access, and automated session recording `[harness-ts/README.md:105-122]`, `[harness-py/README.md:102-120]()`. Default constants are defined centrally to ensure cross-SDK parity:

* **Default Model**: `bedrock/global.anthropic.claude-opus-5` `[harness-py/src/strands_harness/defaults.py:5-5]`, `[harness-ts/src/defaults.ts:5-5]()`
* **Default Effort Level**: `auto` `[harness-py/src/strands_harness/defaults.py:7-7]`, `[harness-ts/src/defaults.ts:7-7]()`
* **Built-in Tools**: `shell`, `read`, `write`, `edit`, `web_fetch`, `web_search`, `programmatic_tool_caller`, `subagent` `[harness-py/src/strands_harness/defaults.py:13-22]`, `[harness-ts/src/defaults.ts:13-22]()`
* **Built-in Plugins**: `todos`, `environment` `[harness-py/src/strands_harness/defaults.py:28-28]`, `[harness-ts/src/defaults.ts:24-24]()`
* **Storage Paths**: `./.agent/sessions`, `./.agent/skills`, `./.agent/memory` `[harness-py/src/strands_harness/defaults.py:35-39]`, `[harness-ts/src/defaults.ts:30-38]()`

Sources: `[harness-py/src/strands_harness/defaults.py:1-40]`, `[harness-ts/src/defaults.ts:1-38]()`

---

## Sub-Topics & Child Pages

For comprehensive technical documentation on the harness internals, refer to the following child pages:

* **10.1 Harness Configuration & Model Resolution**: Covers the harness configuration schema, normalization and validation rules, effort levels, prompt contracts, `resolveModel`/`resolve_model` spec parsing, caching flags, and web search injection. For details, see [Harness Configuration & Model Resolution](#10.1).
* **10.2 Harness Agent Assembly**: Details how `create_harness` assembles built-in tools, plugins, context managers, session persistence, skills, memory stores, and policy interventions into an executable `Agent`, along with harness telemetry and cross-SDK parity. For details, see [Harness Agent Assembly (tools, plugins, memory, interventions)](#10.2).

---

