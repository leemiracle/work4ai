<!-- source: DeepWiki mcp.deepwiki.com · repo phone-harness/phone-harness · page 6 Agent Integrations · fetched 2026-11-13 -->

# Agent Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [integrations/hermes/README.md](integrations/hermes/README.md)
- [integrations/openclaw/README.md](integrations/openclaw/README.md)

</details>



This page provides a high-level overview of how external AI agents and conversational platforms consume `phone-harness`. By standardizing on dynamic Python script execution via a unified tool interface (`phone_exec`), different agent systems can interact with local and cloud mobile devices safely, governed by configurable execution hooks, approval flows, and structured skill definitions.

For deep technical details, installation flows, and configuration parameters, see the child pages:
- [Hermes Plugin](#6.1)
- [OpenClaw Plugin](#6.2)
- [Skill Document and Agent Workspace](#6.3)

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Prompt: \"Check my weather app\""] --> B["Agent Model Reasoning"]
    end

    subgraph "Code Entity Space"
        B -->|Calls Tool| C["phone_exec(code)"]
        C --> D["phone_harness.run module"]
        D --> E["ensure_device()"]
        D --> F["open_app(\"Weather\")"]
        D --> G["screen() / tap()"]
    end

    style A fill:none,stroke:#333,stroke-width:2px
    style C fill:none,stroke:#333,stroke-width:2px
    style D fill:none,stroke:#333,stroke-width:2px
```
Sources: `integrations/hermes/README.md:5-9`, `integrations/openclaw/README.md:3-7`

---

## 6.1 Hermes Plugin

The Hermes integration provides a native plugin for the [NousResearch Hermes Agent](https://github.com/NousResearch/hermes-agent) framework `integrations/hermes/README.md:1-9`. It exposes the `phone_exec` tool, allowing the language model to write and execute short Python scripts containing pre-imported `phone-harness` helpers `integrations/hermes/README.md:5-8`. 

The plugin handles environment sandboxing, secure process termination, user approvals (`pre_tool_call` hooks), and optional heuristic auto-running for phone-only scripts `integrations/hermes/README.md:50-91`. Telemetry and agent workspaces are managed dynamically based on session settings and environment variables like `PH_AGENT_WORKSPACE` `integrations/hermes/README.md:58-81`.

For detailed coverage of the Hermes plugin manifest (`plugin.yaml`), `__init__.py` wiring, installation procedures, and test setups, see [Hermes Plugin](#6.1).

Sources: `integrations/hermes/README.md:1-103`

---

## 6.2 OpenClaw Plugin

The OpenClaw integration packages `phone-harness` for the OpenClaw gateway ecosystem `integrations/openclaw/README.md:1-7`. It registers the `phone_exec` tool across permitted tool profiles (`coding`, `full`, or custom configurations) while keeping messaging bots and sandboxed sessions restricted `integrations/openclaw/README.md:55-62`.

The OpenClaw plugin incorporates rigorous pre-execution approvals via control UI prompts, script-length validations, strict credential stripping from environment variables, and advanced process-tree termination routines to clean up lingering background processes upon timeout or cancellation `integrations/openclaw/README.md:64-135`.

For complete details on `phone-exec.ts`, approval workflows, classifier heuristics (`classifier.py`), skill packaging scripts, and build processes, see [OpenClaw Plugin](#6.2).

Sources: `integrations/openclaw/README.md:1-135`

---

## 6.3 Skill Document and Agent Workspace

To instruct models on how to drive phone screens effectively, `phone-harness` relies on a root-level `SKILL.md` document [SKILL.md:1-12]. This skill document exposes the system prompt frontmatter, supported device modes (personal iPhone, local Android, cloud instances), and a comprehensive function catalog of helper APIs (`ensure_device()`, `screen()`, `tap()`, `scroll()`, etc.) [SKILL.md:1-72].

When agents initialize, they provision an agent workspace directory (typically controlled via `PH_AGENT_WORKSPACE`) which copies over default helper extensions like `agent_helpers.py` if not already present `integrations/hermes/README.md:77-81`, `integrations/openclaw/README.md:105-106`.

For in-depth documentation on `SKILL.md` syntax, agent workspace registration, and custom helper behaviors, see [Skill Document and Agent Workspace](#6.3).

Sources: `SKILL.md:1-72`, `integrations/hermes/README.md:77-81`, `integrations/openclaw/README.md:105-106`

---

