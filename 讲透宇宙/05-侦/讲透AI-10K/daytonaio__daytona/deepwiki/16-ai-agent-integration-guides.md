<!-- source: DeepWiki mcp.deepwiki.com · repo daytonaio/daytona · page 16 AI Agent Integration Guides · fetched 2026-11-19 -->

# AI Agent Integration Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/assets/sidebar/mastra.svg](apps/docs/src/assets/sidebar/mastra.svg)
- [apps/docs/src/content/docs/en/architecture.mdx](apps/docs/src/content/docs/en/architecture.mdx)
- [apps/docs/src/content/docs/en/guides/claude/claude-agent-sdk-connect-service-sandbox.mdx](apps/docs/src/content/docs/en/guides/claude/claude-agent-sdk-connect-service-sandbox.mdx)
- [apps/docs/src/content/docs/en/guides/claude/claude-agent-sdk-interactive-terminal-sandbox.mdx](apps/docs/src/content/docs/en/guides/claude/claude-agent-sdk-interactive-terminal-sandbox.mdx)
- [apps/docs/src/content/docs/en/guides/codex/codex-sdk-interactive-terminal-sandbox.mdx](apps/docs/src/content/docs/en/guides/codex/codex-sdk-interactive-terminal-sandbox.mdx)
- [apps/docs/src/content/docs/en/guides/data-analysis-with-ai.mdx](apps/docs/src/content/docs/en/guides/data-analysis-with-ai.mdx)
- [apps/docs/src/content/docs/en/guides/letta-code/letta-code-agent.mdx](apps/docs/src/content/docs/en/guides/letta-code/letta-code-agent.mdx)
- [apps/docs/src/content/docs/en/guides/opencode/opencode-web-agent.mdx](apps/docs/src/content/docs/en/guides/opencode/opencode-web-agent.mdx)
- [guides/typescript/mastra/coding-agent/openai/.env.example](guides/typescript/mastra/coding-agent/openai/.env.example)
- [guides/typescript/mastra/coding-agent/openai/.gitignore](guides/typescript/mastra/coding-agent/openai/.gitignore)
- [guides/typescript/mastra/coding-agent/openai/README.md](guides/typescript/mastra/coding-agent/openai/README.md)
- [guides/typescript/mastra/coding-agent/openai/package.json](guides/typescript/mastra/coding-agent/openai/package.json)
- [guides/typescript/mastra/coding-agent/openai/pnpm-lock.yaml](guides/typescript/mastra/coding-agent/openai/pnpm-lock.yaml)
- [guides/typescript/mastra/coding-agent/openai/src/mastra/agents/coding-agent.ts](guides/typescript/mastra/coding-agent/openai/src/mastra/agents/coding-agent.ts)
- [guides/typescript/mastra/coding-agent/openai/src/mastra/index.ts](guides/typescript/mastra/coding-agent/openai/src/mastra/index.ts)
- [guides/typescript/mastra/coding-agent/openai/src/mastra/tools/daytona/tools.ts](guides/typescript/mastra/coding-agent/openai/src/mastra/tools/daytona/tools.ts)
- [guides/typescript/mastra/coding-agent/openai/src/mastra/tools/daytona/utils.ts](guides/typescript/mastra/coding-agent/openai/src/mastra/tools/daytona/utils.ts)

</details>



Daytona serves as a robust infrastructure layer for AI agents, providing secure, isolated, and persistent execution environments. By integrating Daytona, AI agents transition from generating static code to executing it in real-time, performing file operations, and managing complex development workflows within sandboxes.

The integration architecture typically involves a host-side agent framework (e.g., Mastra, OpenCode, or DSPy) communicating with the Daytona API to provision and control sandboxes.

## Integration Architecture Overview

The following diagram illustrates how Daytona bridges the gap between natural language reasoning and concrete code execution through its SDK and Sandbox infrastructure.

### Natural Language to Code Entity Mapping
This diagram shows how high-level agent intents are mapped to specific Daytona SDK classes and methods used in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space (Agent Reasoning)"
        A["Intent: 'Run this python script'"]
        B["Intent: 'Create a new file'"]
        C["Intent: 'Monitor directory changes'"]
    end

    subgraph "Daytona SDK Interface"
        D["Sandbox.process.codeRun()"]
        E["Sandbox.fs.uploadFiles()"]
        F["Sandbox.fs.watchDirectory()"]
    end

    subgraph "Code Entity Space (Daytona Infrastructure)"
        G["Runner Service"]
        H["Docker Container"]
        I["Persistent Volume"]
    end

    A --> D
    B --> E
    C --> F

    D --> G
    E --> G
    F --> G

    G --> H
    G --> I
```
Sources: [guides/typescript/mastra/coding-agent/openai/src/mastra/tools/daytona/tools.ts:80-99](), [guides/typescript/mastra/coding-agent/openai/src/mastra/tools/daytona/tools.ts:157-174](), [guides/typescript/mastra/coding-agent/openai/src/mastra/tools/daytona/tools.ts:241-255]()

## Core Integration Patterns

Daytona supports several patterns for AI agent integration, ranging from simple code execution to complex recursive reasoning loops and autonomous assistants.

### 1. Tool-Based Execution
In this pattern, Daytona operations are exposed as "Tools" that an LLM can call. This is common in frameworks like Mastra. The agent uses the `@daytona/sdk` to implement functions like `createSandbox`, `runCode`, and `writeFile` [guides/typescript/mastra/coding-agent/openai/src/mastra/tools/daytona/tools.ts:11-56]().

For details, see [TypeScript Agent Frameworks](#16.1).

### 2. Plugin and SDK-Based Agents
Frameworks like OpenCode can integrate with Daytona via plugins that override standard tools (like `bash` or `read`) to redirect them into a secure sandbox [apps/docs/src/content/docs/en/guides/opencode/opencode-web-agent.mdx:117-143](). Alternatively, agents can use the OpenCode SDK to communicate with an OpenCode server running *inside* a Daytona sandbox.

### 3. Always-On Autonomous Assistants
For agents requiring 24/7 availability (e.g., Telegram or WhatsApp bots), Daytona provides persistent sandboxes. Using the `--auto-stop 0` flag via the CLI ensures the environment remains active for the agent's gateway service.

```mermaid
graph LR
    subgraph "External Channels"
        T["Telegram Bot"]
        W["WhatsApp QR"]
    end

    subgraph "Daytona Sandbox (Persistent)"
        G["OpenClaw Gateway"]
        C["Agent Core"]
        S["Shell/Tools"]
    end

    T <--> G
    W <--> G
    G <--> C
    C <--> S
```
Sources: [apps/docs/src/content/docs/en/guides/opencode/opencode-web-agent.mdx:117-143]()

## Framework Guides

### TypeScript Agent Frameworks
This section covers integrations for the Node.js ecosystem, focusing on frameworks that utilize the TypeScript SDK.
*   **Mastra:** Building coding agents with full filesystem and process control [guides/typescript/mastra/coding-agent/openai/package.json:20-30]().
*   **Anthropic Claude SDK:** Integrating single and multi-agent systems with Daytona for secure code execution [apps/docs/src/content/docs/en/guides/claude/claude-agent-sdk-interactive-terminal-sandbox.mdx:10-14](), [apps/docs/src/content/docs/en/guides/claude/claude-agent-sdk-connect-service-sandbox.mdx:6-8]().
*   **OpenAI Codex:** Building autonomous coding agents using the Codex SDK within Daytona sandboxes [apps/docs/src/content/docs/en/guides/codex/codex-sdk-interactive-terminal-sandbox.mdx:10-14]().
*   **Letta Code:** Running stateful coding agents with persistent memory inside Daytona sandboxes [apps/docs/src/content/docs/en/guides/letta-code/letta-code-agent.mdx:10-14]().
*   **OpenCode:** Running OpenCode's web interface, an open-source coding agent, inside Daytona sandboxes [apps/docs/src/content/docs/en/guides/opencode/opencode-web-agent.mdx:10-14]().

For details, see [TypeScript Agent Frameworks](#16.1).

### Python Agent Frameworks
This section covers integrations for the Python ecosystem, focusing on data science, RAG, and recursive reasoning.
*   **LangChain/AG2:** Standard tool-calling patterns for sandbox-based code execution.
*   **Google ADK:** Integrating Google's Agent Development Kit for advanced agent capabilities.
*   **DSPy RLMs:** Implementing Recursive Language Models with sandbox-based execution patterns.
*   **Claude Managed Agents:** Utilizing Claude's managed agent services with Daytona for enhanced control.
*   **Data Analysis with AI:** Using Daytona to run AI-generated Python code for data analysis and visualization [apps/docs/src/content/docs/en/guides/data-analysis-with-ai.mdx:21-27]().

For details, see [Python Agent Frameworks](#16.2).

### Reinforcement Learning with Sandboxes
This section covers using Daytona as an evaluation and rollout environment for RL training.
*   **TRL + GRPO:** Using parallel sandbox pools for reward evaluation.
*   **OpenEnv + FinQA:** Integrating with OpenEnv for financial question answering tasks.
*   **VERL-ReTool:** Utilizing VERL-ReTool frameworks for reinforcement learning.
*   **Isolated Rollouts:** Running untrusted model-generated code during training cycles.

For details, see [Reinforcement Learning with Sandboxes](#16.3).

## Key Components Reference

| Component | Code Entity / Path | Description |
| :--- | :--- | :--- |
| **Sandbox** | `Sandbox` [guides/typescript/mastra/coding-agent/openai/src/mastra/tools/daytona/tools.ts:9]() | The primary interface for interacting with an isolated environment. |
| **Process API** | `sandbox.process` [guides/typescript/mastra/coding-agent/openai/src/mastra/tools/daytona/tools.ts:88]() | Used for executing shell commands and code snippets (`codeRun`). |
| **FileSystem API** | `sandbox.fs` [guides/typescript/mastra/coding-agent/openai/src/mastra/tools/daytona/tools.ts:124]() | Used for reading, writing, and managing files within the sandbox. |
| **Tool Creation** | `createTool` [guides/typescript/mastra/coding-agent/openai/src/mastra/tools/daytona/tools.ts:11]() | Mastra-specific utility to wrap Daytona SDK calls for agent use. |

Sources: [guides/typescript/mastra/coding-agent/openai/src/mastra/tools/daytona/tools.ts:1-221](), [apps/docs/src/content/docs/en/guides/opencode/opencode-web-agent.mdx:117-143]()

---

