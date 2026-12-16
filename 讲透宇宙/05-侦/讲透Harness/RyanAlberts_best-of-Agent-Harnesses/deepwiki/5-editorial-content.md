<!-- source: DeepWiki mcp.deepwiki.com · repo RyanAlberts/best-of-Agent-Harnesses · page 5 Editorial Content · fetched 2026-11-13 -->

# Editorial Content

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [comparisons/memory-layers.md](comparisons/memory-layers.md)
- [comparisons/multi-agent-orchestration.md](comparisons/multi-agent-orchestration.md)
- [comparisons/terminal-coding-agents.md](comparisons/terminal-coding-agents.md)

</details>



This page provides an overview of the human-facing written content within the `best-of-Agent-Harnesses` repository. This includes detailed comparison guides for various AI agent technologies and foundational agent prompt templates, referred to as "agent skeletons." These resources are designed to help users understand, compare, and utilize the diverse range of agent harnesses cataloged in this project.

The editorial content serves two primary purposes:
1.  **Decision Guides**: To assist users in making informed choices about which agent harnesses or related technologies best suit their needs by providing structured comparisons.
2.  **Agent Skeletons**: To offer ready-to-use prompt templates that demonstrate how to interact with and leverage the catalog data for specific agent tasks.

For detailed information on the comparison documents, see [Decision Guides (comparisons/)](#5.1). For specifics on the agent prompt templates, refer to [Agent Skeletons (agents/)](#5.2).

## 5.1 Decision Guides (comparisons/)

The `comparisons/` directory contains 13 detailed decision guides, each focusing on a specific category of AI agent technology. These guides are designed to help users navigate the complex landscape of agent harnesses by providing structured comparisons of leading projects within each category. Each guide typically includes a high-level overview of the technology, a comparative table of key features, and a "Pick by situation" section that recommends specific projects based on common use cases.

For example, the "Terminal coding agents" guide compares `opencode`, `Gemini CLI`, `Codex`, `goose`, and `crush` based on factors like model lock-in, autonomy, recovery, and distinctive harness bets [comparisons/terminal-coding-agents.md:1-17](). Similarly, the "Agent memory layers" guide contrasts `Mem0`, `Zep`, `Letta`, and `claude-mem` by their "Shape" and "Memory model" [comparisons/memory-layers.md:1-13](). The "Multi-agent orchestration" guide analyzes `OpenAI Agents SDK`, `CrewAI`, `AutoGen`, `Agent Framework`, and `LangGraph` based on their "Coordination model" and "Status" [comparisons/multi-agent-orchestration.md:1-15]().

These documents are crucial for understanding the practical implications and trade-offs of different agent harness designs. They are regularly updated to reflect the latest developments and project statuses.

Sources:
* [comparisons/terminal-coding-agents.md]()
* [comparisons/memory-layers.md]()
* [comparisons/multi-agent-orchestration.md]()

## 5.2 Agent Skeletons (agents/)

The `agents/` directory houses prompt templates, referred to as "agent skeletons," which serve as examples for how AI agents can consume and interact with the `best-of-Agent-Harnesses` catalog. These skeletons are designed to demonstrate practical applications of the catalog data, enabling agents to perform tasks such as recommending harnesses, auditing technology stacks, or discovering new projects.

The primary agent skeletons include:
*   **harness-scout**: An agent designed to search and recommend agent harnesses based on specified criteria.
*   **stack-auditor**: An agent capable of analyzing a given technology stack and suggesting relevant agent harnesses or improvements.
*   **harness-radar**: An agent focused on discovering new or emerging agent harnesses and tracking their status.

These skeletons illustrate how an agent can leverage the structured data from the catalog, often through the MCP server, to provide intelligent assistance. For instance, the comparison documents explicitly state that "Agents can query this page's data directly: `claude mcp add agent-harnesses -- uvx agent-harnesses-mcp`" [comparisons/terminal-coding-agents.md:38](), indicating how agents can access the underlying data.

For detailed information on the structure and usage of these agent skeletons, refer to their respective child pages.

Sources:
* [comparisons/terminal-coding-agents.md]()

---

