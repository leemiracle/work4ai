<!-- source: DeepWiki mcp.deepwiki.com · repo avante-corp/avante.nvim · page 3 Providers · fetched 2026-11-19 -->

# Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lua/avante/providers/bedrock.lua](lua/avante/providers/bedrock.lua)
- [lua/avante/providers/init.lua](lua/avante/providers/init.lua)
- [lua/avante/types.lua](lua/avante/types.lua)

</details>



This page provides a high-level overview of the provider abstraction layer in `avante.nvim`, which standardizes communication across diverse LLM backends, cloud APIs, local runtimes, and protocol clients. Avante abstracts model-specific payload generation, streaming responses, and credential management behind uniform interfaces [lua/avante/types.lua:74-117](), [lua/avante/providers/init.lua:27-39]().

```mermaid
---
title: "Provider Resolution Architecture"
---
graph TD
    User["User Selection"] --> Init["lua/avante/providers/init.lua"]
    Init --> MetaTable["__index Metatable Hook"]
    MetaTable --> LoadMod["pcall require avante.providers.k"]
    LoadMod --> Config["Utils.deep_extend_with_metatable"]
```
Sources: [lua/avante/providers/init.lua:165-190]()

---

## Provider Abstraction and Resolution

The core runtime interacts with providers through dynamic metatable resolution in `lua/avante/providers/init.lua`. When a provider is accessed, the metatable dynamically loads its configuration, inherits base settings if specified via `__inherited_from`, and wraps environment variable resolution [lua/avante/providers/init.lua:165-207](). Environment variables and API keys are automatically prompted or parsed using scoped prefixes [lua/avante/providers/init.lua:50-156]().

```mermaid
---
title: "Bedrock Provider Dispatch Flow"
---
graph TD
    Request["API Request"] --> Bedrock["lua/avante/providers/bedrock.lua"]
    Bedrock --> LoadHandler["M.load_model_handler()"]
    LoadHandler --> DetectType["detect_model_type()"]
    DetectType --> ModelMod["avante.providers.bedrock.*"]
```
Sources: [lua/avante/providers/bedrock.lua:87-95]()

---

## Child Pages & Detailed Topics

- **[Provider Framework](#3.1)** — Covers `providers/init.lua` resolution mechanics, environment variable handlers, API key prompts, model listing, and dynamic model/provider selectors.
- **[OpenAI and Claude Providers](#3.2)** — Details `parse_curl_args` and `parse_response` implementations, Response API formats, prompt caching configurations, and Claude OAuth/PKCE flows.
- **[Cloud and Local Providers](#3.3)** — Explores implementations and unique quirks for Copilot, Gemini, Vertex, Azure, Cohere, Ollama, Bedrock (`lua/avante/providers/bedrock.lua`), and WatsonX [lua/avante/providers/init.lua:27-39]().
- **[Agent Client Protocol (ACP)](#3.4)** — Examines the `acp_client` JSON-RPC library, session lifecycle management, error recovery, ACP selectors, and execution replay.

Sources: [lua/avante/providers/init.lua:27-39](), [lua/avante/providers/bedrock.lua:1-187]()

---

