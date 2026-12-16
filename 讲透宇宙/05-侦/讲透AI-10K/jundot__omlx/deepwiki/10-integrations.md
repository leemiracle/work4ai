<!-- source: DeepWiki mcp.deepwiki.com · repo jundot/omlx · page 10 Integrations · fetched 2026-11-19 -->

# Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omlx/cli.py](omlx/cli.py)
- [omlx/integrations/__init__.py](omlx/integrations/__init__.py)
- [omlx/integrations/base.py](omlx/integrations/base.py)
- [omlx/integrations/claude.py](omlx/integrations/claude.py)
- [omlx/integrations/codex.py](omlx/integrations/codex.py)
- [omlx/integrations/codex_app.py](omlx/integrations/codex_app.py)
- [omlx/integrations/copilot.py](omlx/integrations/copilot.py)
- [omlx/integrations/hermes.py](omlx/integrations/hermes.py)
- [omlx/integrations/openclaw.py](omlx/integrations/openclaw.py)
- [omlx/integrations/opencode.py](omlx/integrations/opencode.py)
- [omlx/integrations/pi.py](omlx/integrations/pi.py)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_integrations.py](tests/test_integrations.py)

</details>



This page documents oMLX's integration with external development tools and AI assistants. oMLX provides OpenAI and Anthropic-compatible API endpoints that enable seamless integration with various third-party tools, including Claude Code, OpenCode, OpenClaw, Codex, Copilot CLI, Hermes Agent, and Pi. These integrations allow external tools to leverage locally-hosted MLX models optimized for Apple Silicon.

For detailed information about specific integrations:
- **Claude Code Integration**: Cloud vs local mode, tier mapping (Opus/Sonnet/Haiku), context scaling, and command-line setup. See [Claude Code Integration](#10.1).
- **CLI Tool Integrations**: Setup for OpenCode (terminal assistant), OpenClaw (messaging with tools), Codex (code completion), Copilot CLI (GitHub Copilot), Hermes Agent (NousResearch agent), and Pi (coding agent). See [CLI Tool Integrations](#10.2).

## Integration Architecture

oMLX exposes standard API endpoints that external tools can connect to as drop-in replacements for cloud services. The integration layer provides configuration persistence and automated setup for local tools via the `Integration` base class [omlx/integrations/base.py:68-76](). This registry-based system [omlx/integrations/__init__.py:16-28]() handles environment variable injection and configuration file management through the `IntegrationContext` [omlx/integrations/base.py:27-49]().

### Natural Language to Code Entity Space: API Mapping

The following diagram bridges user-facing integration names to the specific code entities that handle their requests and configuration logic.

### API Mapping Architecture
```mermaid
graph TB
    subgraph "ExternalToolsSpace"
        ClaudeCode["ClaudeCode"]
        OpenCode["OpenCode"]
        OpenClaw["OpenClaw"]
        Codex["Codex"]
        CopilotCLI["CopilotCLI"]
    end
    
    subgraph "oMLXCodeEntitySpace"
        AnthropicAPI["omlx/api/anthropic_routes.py"]
        OpenAIAPI["omlx/api/openai_routes.py"]
        CompletionsAPI["omlx/api/openai_routes.py"]
        ResponsesAPI["omlx/api/openai_routes.py"]
    end
    
    subgraph "IntegrationLogic"
        CodexInt["omlx/integrations/codex.py:CodexIntegration"]
        OpenCodeInt["omlx/integrations/opencode.py:OpenCodeIntegration"]
        OpenClawInt["omlx/integrations/openclaw.py:OpenClawIntegration"]
        CopilotInt["omlx/integrations/copilot.py:CopilotIntegration"]
        HermesInt["omlx/integrations/hermes.py:HermesIntegration"]
    end
    
    ClaudeCode -->|"POST"| AnthropicAPI
    OpenCode -->|"POST"| OpenAIAPI
    OpenClaw -->|"POST"| OpenAIAPI
    Codex -->|"POST"| CompletionsAPI
    CopilotCLI -->|"POST"| ResponsesAPI
    
    CodexInt -.->|"Updates"| CodexConfig["~/.codex/config.toml"]
    OpenCodeInt -.->|"Updates"| OCConfig["~/.config/opencode/opencode.json"]
    OpenClawInt -.->|"Updates"| ClawConfig["~/.openclaw/openclaw.json"]
    HermesInt -.->|"Updates"| HermesConfig["~/.hermes/config.yaml"]
```
Sources: [omlx/integrations/codex.py:16-16](), [omlx/integrations/opencode.py:15-15](), [omlx/integrations/openclaw.py:22-22](), [omlx/integrations/hermes.py:33-33](), [omlx/integrations/copilot.py:11-21]()

## Claude Code Integration Overview

Claude Code is Anthropic's AI coding assistant. oMLX supports a local mode where Claude Code connects to the local `/v1/messages` endpoint.

- **Environment Injection**: The `ClaudeCodeIntegration` class injects `ANTHROPIC_BASE_URL` [omlx/integrations/claude.py:96-96]() and `ANTHROPIC_AUTH_TOKEN` [omlx/integrations/claude.py:99-99]() to redirect traffic to the local oMLX server.
- **Model Tier Mapping**: oMLX allows mapping `ANTHROPIC_DEFAULT_OPUS_MODEL`, `SONNET_MODEL`, and `HAIKU_MODEL` to specific local MLX models [omlx/integrations/claude.py:133-142]().
- **Context Management**: Supports `CLAUDE_CODE_AUTO_COMPACT_WINDOW` and `CLAUDE_CODE_MAX_CONTEXT_TOKENS` to manage context window limits on local hardware [omlx/integrations/claude.py:148-161]().
- **Constraint Enforcement**: Enforces a minimum context window of 48K tokens for Claude Code compatibility [omlx/integrations/claude.py:12-12](), [omlx/integrations/claude.py:47-56]().

For details, see [Claude Code Integration](#10.1).

Sources: [omlx/integrations/claude.py:12-161]()

## CLI Tool Integrations Overview

oMLX provides native integration classes for common terminal-based AI tools. These classes handle automatic configuration file updates and process launching via the `launch` method [omlx/integrations/base.py:91-93]().

### Natural Language to Code Entity Space: Integration Implementation

The diagram below shows how different CLI tools are implemented as subclasses of the `Integration` base class and which local configuration files or environment variables they manage.

### Integration Implementation Architecture
```mermaid
graph LR
    subgraph "BaseLogic"
        Base["omlx/integrations/base.py:Integration"]
    end
    
    subgraph "Implementations"
        Codex["CodexIntegration"]
        OC["OpenCodeIntegration"]
        Claw["OpenClawIntegration"]
        Pi["PiIntegration"]
        Copilot["CopilotIntegration"]
    end
    
    subgraph "SystemTargets"
        CodexFile["~/.codex/config.toml"]
        OCFile["~/.config/opencode/opencode.json"]
        ClawFile["~/.openclaw/openclaw.json"]
        PiFile["~/.pi/agent/models.json"]
        CopilotEnv["COPILOT_PROVIDER_BASE_URL"]
    end
    
    Base --> Codex
    Base --> OC
    Base --> Claw
    Base --> Pi
    Base --> Copilot
    
    Codex -->|"configure()"| CodexFile
    OC -->|"configure()"| OCFile
    Claw -->|"configure()"| ClawFile
    Pi -->|"configure()"| PiFile
    Copilot -->|"launch()"| CopilotEnv
```

### Supported Tools

1. **OpenCode**: A terminal AI coding assistant. The `OpenCodeIntegration` class writes to `~/.config/opencode/opencode.json` [omlx/integrations/opencode.py:15-15]() and supports VLM modalities for image input [omlx/integrations/opencode.py:33-42]().
2. **OpenClaw**: An AI assistant with tool-calling capabilities. The `OpenClawIntegration` class manages `~/.openclaw/openclaw.json` [omlx/integrations/openclaw.py:22-22]() and configures `exec-approvals.json` based on a `tools_profile` [omlx/integrations/openclaw.py:132-150]().
3. **Codex**: A code completion tool. The `CodexIntegration` class uses process-scoped configuration arguments [omlx/integrations/codex.py:97-117]() to point at oMLX, including special handling for "reasoning" models by setting `model_reasoning_effort = "high"` [omlx/integrations/codex.py:108-115]().
4. **Copilot CLI**: GitHub Copilot for the terminal. `CopilotIntegration` uses `COPILOT_PROVIDER_WIRE_API = "responses"` to ensure compatibility with local models [omlx/integrations/copilot.py:35-35]().
5. **Hermes Agent**: A specialized agent from NousResearch. `HermesIntegration` manages `~/.hermes/config.yaml` [omlx/integrations/hermes.py:33-33]() and enforces a minimum context length of 64k tokens [omlx/integrations/hermes.py:15-27]().
6. **Pi**: A terminal AI coding agent. The `PiIntegration` class configures `~/.pi/agent/models.json` and `settings.json` [omlx/integrations/pi.py:25-26](), supporting reasoning flags and cost metadata [omlx/integrations/pi.py:43-79]().

For details, see [CLI Tool Integrations](#10.2).

Sources: [omlx/integrations/base.py:68-93](), [omlx/integrations/codex.py:97-129](), [omlx/integrations/opencode.py:12-42](), [omlx/integrations/openclaw.py:19-150](), [omlx/integrations/pi.py:21-79](), [omlx/integrations/copilot.py:11-36](), [omlx/integrations/hermes.py:15-46]()

---

