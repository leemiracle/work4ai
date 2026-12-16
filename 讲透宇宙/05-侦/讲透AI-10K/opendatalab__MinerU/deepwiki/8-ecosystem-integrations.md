<!-- source: DeepWiki mcp.deepwiki.com · repo opendatalab/MinerU · page 8 Ecosystem & Integrations · fetched 2026-11-19 -->

# Ecosystem & Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [projects/README.md](projects/README.md)
- [projects/README_zh-CN.md](projects/README_zh-CN.md)

</details>



MinerU is designed as an open and extensible platform, serving as the foundational document parsing layer for a broad ecosystem of AI applications. This ecosystem spans from high-level Retrieval-Augmented Generation (RAG) frameworks to agent platforms, developer plugins, and agent execution skills.

The primary goal of MinerU's integration strategy is to bridge the gap between complex unstructured documents (PDFs, images, Office files) and the structured Markdown/JSON formats required by Large Language Models (LLMs). Community contributions and ecosystem projects are tracked via the community resource repository [awesome-mineru](https://github.com/opendatalab/awesome-mineru), following the archival of the internal projects directory [projects/README.md:1-6](). For details on specific sub-topics, see child pages [RAG & Plugin Integrations](#8.1) and [Agent Skill & FAQ](#8.2).

**MinerU Integration Architecture**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        ["RAG_Frameworks"] -- "Includes" --> ["RagFlow"]
        ["RAG_Frameworks"] -- "Includes" --> ["Dify"]
        ["Agent_Platforms"] -- "Includes" --> ["Coze"]
        ["Agent_Platforms"] -- "Includes" --> ["Cherry_Studio"]
    end

    subgraph "Code_Entity_Space"
        ["MCP_Server"] -- "Entry" --> ["mineru-mcp"]
        ["Web_API"] -- "Entry" --> ["mineru-api"]
        ["Core_Engine"] -- "API" --> ["do_parse"]
    end

    ["RAG_Frameworks"] -- "HTTP_POST" --> ["Web_API"]
    ["Agent_Platforms"] -- "stdio/SSE" --> ["MCP_Server"]
    ["MCP_Server"] -- "calls" --> ["Web_API"]
    ["Web_API"] -- "invokes" --> ["aio_do_parse"]
```
Sources: [projects/README.md:1-6]()

---

## 8.1 RAG & Plugin Integrations

MinerU is a preferred document parser for many RAG platforms and agent environments due to its high-quality Markdown output, which preserves complex layouts, tables, and mathematical formulas. Integrations range from native engine inclusions to Model Context Protocol (MCP) servers and marketplace plugins.

Key consumer platforms include RagFlow, Cherry Studio (using MCP integration), Dify, FastGPT, BISHENG, Coze, Sider, ModelWhale, and DataFlow. These integrations allow systems to ingest multi-format enterprise documentation seamlessly.

For details, see [RAG & Plugin Integrations](#8.1).

Sources: [projects/README.md:1-6]()

---

## 8.2 Agent Skill & FAQ

Agentic systems leverage MinerU through standardized contracts and command specifications. The agent skill specification defines tool commands, locators, error codes, and execution tier guidance for autonomous LLM agents interacting with MinerU services. 

Additionally, bundled demo assets and troubleshooting FAQ documentation help developers resolve common environment setup, model weights configuration, and parsing pipeline anomalies. As noted in the project repository guidelines, community resources are centralized via [awesome-mineru](https://github.com/opendatalab/awesome-mineru) [projects/README.md:1-6]().

For details, see [Agent Skill & FAQ](#8.2).

Sources: [projects/README.md:1-6]()

---

## Ecosystem Entity Mapping

This diagram bridges integration concepts to specific code entrypoints and API endpoints, mapping user-facing tools to underlying code identifiers.

**Ecosystem Entity Map**
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        ["Dify_Workflow"]
        ["Coze_Bot"]
        ["RagFlow_Parser"]
        ["Cherry_Studio_MCP"]
    end

    subgraph "Code_Entity_Space"
        ["PARSE_FUNC"] -- "Function" --> ["do_parse"]
        ["ASYNC_FUNC"] -- "Function" --> ["aio_do_parse"]
        ["MCP_TOOL"] -- "Identifier" --> ["parse_documents"]
    end

    ["Dify_Workflow"] -- "REST_API" --> ["ASYNC_FUNC"]
    ["Coze_Bot"] -- "REST_API" --> ["ASYNC_FUNC"]
    ["RagFlow_Parser"] -- "subprocess" --> ["PARSE_FUNC"]
    ["Cherry_Studio_MCP"] -- "stdio" --> ["MCP_TOOL"]
```
Sources: [projects/README.md:1-6]()

---

