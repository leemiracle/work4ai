<!-- source: DeepWiki mcp.deepwiki.com · repo aiming-lab/AutoResearchClaw · page 5 LLM Integration · fetched 2026-11-19 -->

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [researchclaw/llm/__init__.py](researchclaw/llm/__init__.py)
- [researchclaw/llm/acp_client.py](researchclaw/llm/acp_client.py)
- [researchclaw/llm/anthropic_adapter.py](researchclaw/llm/anthropic_adapter.py)
- [researchclaw/llm/client.py](researchclaw/llm/client.py)
- [researchclaw/mcp/server.py](researchclaw/mcp/server.py)
- [researchclaw/metaclaw_bridge/prm_gate.py](researchclaw/metaclaw_bridge/prm_gate.py)
- [researchclaw/pipeline/_helpers.py](researchclaw/pipeline/_helpers.py)
- [researchclaw/pipeline/stage_impls/_paper_writing.py](researchclaw/pipeline/stage_impls/_paper_writing.py)
- [researchclaw/server/routes/pipeline.py](researchclaw/server/routes/pipeline.py)
- [researchclaw/servers/dispatcher.py](researchclaw/servers/dispatcher.py)

</details>



This document provides an overview of how AutoResearchClaw integrates with Large Language Models (LLMs) to power the autonomous research pipeline. It covers the client architecture, provider options, and how LLM calls are dispatched throughout the 23-stage workflow.

For detailed configuration options and model fallback chains, see [LLM Client and Configuration](#5.1). For ACP protocol specifics and persistent session management, see [ACP Protocol Integration](#5.2). For multi-agent debate mechanics used in hypothesis generation and result analysis, see [Multi-Perspective Debate System](#5.3).

---

## Architecture Overview

AutoResearchClaw uses a **factory pattern** to abstract over different LLM integration approaches:

1.  **HTTP-based OpenAI-compatible API** — Stateless requests to any OpenAI-compatible endpoint (GPT-4, Azure OpenAI, DeepSeek, or local models).
2.  **Native Adapters** — Specialized translation layers for non-OpenAI APIs (Anthropic Messages API).
3.  **ACP (Agent Client Protocol)** — Stateful persistent sessions via the `acpx` binary for Claude Code and other ACP-compatible agents.

The factory function `create_llm_client()` examines `config.llm.provider` and returns either an `LLMClient` or an `ACPClient`, both of which implement a common `.chat()` interface.

**Factory Pattern with Concrete Client Types**

```mermaid
graph TB
    RCConfig["RCConfig<br/>(researchclaw/config.py)"]
    Factory["create_llm_client()<br/>[researchclaw/llm/__init__.py:44]()"]
    
    Factory --> Decision{"config.llm.provider<br/>== 'acp'?"}
    
    Decision -->|Yes| ACPPath["ACPClient.from_rc_config()<br/>[researchclaw/llm/acp_client.py:85]()"]
    Decision -->|No| LLMPath["LLMClient.from_rc_config()<br/>[researchclaw/llm/client.py:123]()"]
    
    ACPPath --> ACPClient["ACPClient<br/>Persistent Session"]
    LLMPath --> LLMClient["LLMClient<br/>HTTP Requests"]
    
    LLMClient --> Adapters{"Adapter Required?"}
    Adapters -->|Anthropic| Ant["AnthropicAdapter<br/>[researchclaw/llm/anthropic_adapter.py:31]()"]
    Adapters -->|Standard| HTTPInternals["urllib.request.urlopen()<br/>[researchclaw/llm/client.py:339]()"]
    
    ACPClient --> ACPInternals["acpx binary<br/>[researchclaw/llm/acp_client.py:47]()"]
    
    RCConfig --> Factory
    
    ACPClient --> CommonAPI["chat(messages, system)<br/>→ LLMResponse"]
    LLMClient --> CommonAPI
    
    CommonAPI --> Stages["Pipeline Stages<br/>1-23"]
```

**Sources:** [researchclaw/llm/__init__.py:44-69](), [researchclaw/llm/acp_client.py:61-94](), [researchclaw/llm/client.py:93-177]()

---

## Client Types and Key Differences

The client implementations have distinct operational characteristics:

| Aspect | `LLMClient` | `ACPClient` |
|--------|-------------|-------------|
| **Protocol** | HTTP POST (OpenAI/Anthropic) | `acpx` CLI → ACP-compatible agent |
| **Session State** | Stateless (no context between calls) | Persistent named session across all 23 stages |
| **Configuration** | `base_url`, `api_key`, `primary_model`, `fallback_models` | `agent`, `session_name`, `cwd`, `acpx_command` |
| **Model Selection** | Fallback chain with retry logic | Agent controls its own model |
| **Parameters** | `max_tokens`, `temperature`, `json_mode` honored | Parameters accepted but not forwarded |
| **Transport** | `urllib.request` or `httpx` (for Anthropic) | `subprocess.run()` to spawn `acpx` |
| **Context Preservation** | Manual via message history | Automatic via persistent session |

**Sources:** [researchclaw/llm/client.py:93-177](), [researchclaw/llm/acp_client.py:61-128](), [researchclaw/llm/anthropic_adapter.py:31-60]()

---

## Client Initialization Flow

The initialization sequence differs for each client type:

**LLMClient Initialization (HTTP-based)**

```mermaid
graph TB
    Start["RCConfig loaded"]
    
    Start --> Extract["Extract config.llm fields:<br/>provider, base_url, api_key<br/>[researchclaw/llm/client.py:126]()"]
    Extract --> Preset["Lookup PROVIDER_PRESETS<br/>[researchclaw/llm/__init__.py:13]()"]
    
    Preset --> APIKey{"api_key<br/>empty?"}
    APIKey -->|Yes| ReadEnv["Read from os.environ[api_key_env]<br/>[researchclaw/llm/client.py:131]()"]
    APIKey -->|No| UseInline["Use inline api_key"]
    
    ReadEnv --> Bridge{"MetaClaw Bridge<br/>Enabled?"}
    UseInline --> Bridge
    
    Bridge -->|Yes| Proxy["Point base_url to proxy_url<br/>[researchclaw/llm/client.py:151]()"]
    Bridge -->|No| Normal["Use direct base_url"]
    
    Proxy --> BuildConfig["LLMConfig dataclass<br/>[researchclaw/llm/client.py:157]()"]
    Normal --> BuildConfig
    
    BuildConfig --> CreateClient["LLMClient(config)<br/>[researchclaw/llm/client.py:167]()"]
    CreateClient --> DetectAdapter{"Provider in<br/>(anthropic, kimi-anthropic)?"}
    
    DetectAdapter -->|Yes| AttachAdapter["Initialize AnthropicAdapter<br/>[researchclaw/llm/client.py:174]()"]
    DetectAdapter -->|No| Ready["Client Ready"]
```

**Sources:** [researchclaw/llm/client.py:123-177](), [researchclaw/llm/__init__.py:13-41]()

**ACPClient Initialization (ACP Protocol)**

```mermaid
graph TB
    Start["RCConfig loaded"]
    
    Start --> Extract["Extract config.llm.acp:<br/>agent, cwd, session_name<br/>[researchclaw/llm/acp_client.py:87]()"]
    Extract --> CreateClient["ACPClient(ACPConfig)<br/>[researchclaw/llm/acp_client.py:73]()"]
    
    CreateClient --> Preflight["client.preflight()<br/>[researchclaw/llm/acp_client.py:129]()"]
    Preflight --> FindACPX["_find_acpx()<br/>Check PATH + ~/.openclaw/extensions/acpx<br/>[researchclaw/llm/acp_client.py:47]()"]
    
    FindACPX --> FoundACPX{"acpx found?"}
    FoundACPX -->|No| Fail["Return (False, 'acpx not found')"]
    FoundACPX -->|Yes| CheckAgent["shutil.which(agent)<br/>Verify agent on PATH<br/>[researchclaw/llm/acp_client.py:139]()"]
    
    CheckAgent --> FoundAgent{"Agent CLI<br/>found?"}
    FoundAgent -->|No| FailAgent["Return (False, 'agent not found')"]
    FoundAgent -->|Yes| CreateSession["_ensure_session()<br/>[researchclaw/llm/acp_client.py:200]()"]
    
    CreateSession --> Ensure["subprocess.run([acpx, agent, sessions, ensure])<br/>[researchclaw/llm/acp_client.py:210]()"]
    Ensure --> Ready["Session Ready<br/>_session_ready = True"]
```

**Sources:** [researchclaw/llm/acp_client.py:47-59](), [researchclaw/llm/acp_client.py:129-146](), [researchclaw/llm/acp_client.py:200-216]()

---

## Message Flow and Response Handling

Both clients implement `.chat(messages, system=None)` but handle the interaction differently:

**HTTP Client Message Flow (LLMClient)**

```mermaid
graph TB
    ChatCall["client.chat(messages, system)<br/>[researchclaw/llm/client.py:179]()"]
    
    ChatCall --> PrependSys{"system<br/>provided?"}
    PrependSys -->|Yes| InsertSys["Insert {'role': 'system', 'content': system}<br/>at messages[0]<br/>[researchclaw/llm/client.py:209]()"]
    PrependSys -->|No| UseMessages["Use messages as-is"]
    
    InsertSys --> AdapterCheck{"Adapter<br/>Exists?"}
    UseMessages --> AdapterCheck
    
    AdapterCheck -->|Yes| AdapterCall["adapter.chat_completion()<br/>[researchclaw/llm/anthropic_adapter.py:53]()"]
    AdapterCheck -->|No| TryPrimary["_call_with_retry(model_chain[i])<br/>[researchclaw/llm/client.py:221]()"]
    
    TryPrimary --> PrimaryOK{"Success?"}
    PrimaryOK -->|Yes| ParseResp["Parse JSON response<br/>[researchclaw/llm/client.py:321]()"]
    PrimaryOK -->|No| TryFallback["Iterate fallback chain<br/>[researchclaw/llm/client.py:211]()"]
    
    ParseResp --> BuildResponse["LLMResponse(<br/>content, model, tokens, finish_reason<br/>)<br/>[researchclaw/llm/client.py:56]()"]
    BuildResponse --> Return["Return LLMResponse"]
```

**Sources:** [researchclaw/llm/client.py:179-248](), [researchclaw/llm/client.py:285-350](), [researchclaw/llm/anthropic_adapter.py:53-65]()

---

## Native Adapters

AutoResearchClaw includes native adapters for major non-OpenAI providers to ensure high-quality research outputs without relying on third-party proxy stability.

### Anthropic Adapter
For `anthropic` or `kimi-anthropic` providers, the client uses an `AnthropicAdapter` to translate OpenAI-style requests to the Anthropic Messages API [researchclaw/llm/client.py:171-177]().
*   **Role Merging**: Anthropic requires strict user/assistant alternation; the adapter handles mapping the message structure [researchclaw/llm/anthropic_adapter.py:77-88]().
*   **Base URL Preservation**: The adapter uses the original provider URL even when the MetaClaw bridge is enabled to avoid proxy incompatibility [researchclaw/llm/client.py:137-141]().
*   **Thinking Models**: Claude 3.7+ models require specific temperature settings (1.0) which the adapter enforces [researchclaw/llm/anthropic_adapter.py:104-116]().

**Sources:** [researchclaw/llm/client.py:171-177](), [researchclaw/llm/anthropic_adapter.py:77-116](), [researchclaw/llm/client.py:137-141]()

---

## Reasoning Model Parameter Detection

`LLMClient` automatically detects models that require `max_completion_tokens` instead of the legacy `max_tokens` parameter.

```python
_NEW_PARAM_MODELS = frozenset(
    {
        "o3", "o3-mini", "o4-mini", "gpt-5", "gpt-5.1", "gpt-5.2", "gpt-5.3", "gpt-5.4",
    }
)
```

When calling these models, the request body is adjusted dynamically to use the correct parameter key [researchclaw/llm/client.py:26-37](), [researchclaw/llm/client.py:301-304](). It also detects models that do not support the `temperature` parameter [researchclaw/llm/client.py:39-45]().

**Sources:** [researchclaw/llm/client.py:26-45](), [researchclaw/llm/client.py:301-304]()

---

## Thinking Tags Stripping

The client supports a `strip_thinking` flag. When enabled (e.g., when generating paper artifacts in Stage 17), it removes `` tags from the LLM output [researchclaw/llm/client.py:188-203](). This ensures that the final research paper or script artifacts do not contain raw model reasoning, while preserving it for the internal pipeline logs.

**Sources:** [researchclaw/llm/client.py:188-203](), [researchclaw/llm/acp_client.py:120-122](), [researchclaw/pipeline/stage_impls/_paper_writing.py:117-124]()

---

