<!-- source: DeepWiki mcp.deepwiki.com · repo zenstory-ai/oh-story-dsh · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- README.md
- README_EN.md
- docs/ARCHITECTURE.md
- package.json

</details>



`@oh-story/dsh` is a Cordis plugin for DeepSeek Harness (DSH) that embeds novel, short-drama, interactive game, and video-recap creative workbenches directly into DSH chat sessions [README.md:15-16](), [docs/ARCHITECTURE.md:1-3](). It bridges specialized creative writing pipelines and production runtimes with the core harness infrastructure of DSH [README.md:15]().

Sources: [README.md:15-16](), [docs/ARCHITECTURE.md:1-3]()

---

## High-Level Topology

The system is organized into a monorepo containing server-side Host contributions, client-side Browser workbenches, and pinned upstream knowledge assets [docs/ARCHITECTURE.md:3-4](). 

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        H1["Host Entry (Server-side Plugin)"]
        B1["Browser Entry (Creative Workbenches)"]
        K1["Pinned Knowledge Assets"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        H2["packages/dsh-plugin/src/ (Cordis Context & Routes)"]
        B2["packages/dsh-plugin/src/browser/ (shell.overlay & Workbenches)"]
        K2["packages/knowledge/ (Skills, Manifests & Parity)"]
    end

    H1 --> H2
    B1 --> B2
    K1 --> K2
```
*Figure 1: Topology bridging natural language domains to code entities.*

Sources: [docs/ARCHITECTURE.md:3-4](), [package.json:1-52]()

---

## Ownership Boundary

DSH and `@oh-story/dsh` maintain a strict ownership boundary. DSH retains authority over durable storage, conversation loops, model selection, tool execution, and approval workflows, while the plugin contributes domain-specific skills, project contracts, and workspace UI workbenches [docs/ARCHITECTURE.md:5-17]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        DSH_Core["DSH Harness Core"]
        Plugin_Layer["Oh Story Plugin Layer"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        DSH_Code["SessionStore, AgentLoop, ToolDispatcher, ApprovalGate"]
        Plugin_Code["shell.overlay, SkillProviders, ProjectContracts"]
    end

    DSH_Core --> DSH_Code
    Plugin_Layer --> Plugin_Code
```
*Figure 2: Ownership boundary mapping DSH runtime components to plugin UI seats.*

Sources: [docs/ARCHITECTURE.md:5-17]()

---

## Child Pages

For detailed technical specifications, explore the child pages:
- **1.1. Getting Started and Repository Layout**: Monorepo layout, prerequisites, environment setup, and key execution scripts. For details, see [Getting Started and Repository Layout](#1.1).
- **1.2. Ownership Boundary and Design Principles**: Detailed breakdown of DSH vs. plugin responsibilities, fail-closed validation, and single source of truth Markdown design. For details, see [Ownership Boundary and Design Principles](#1.2).
- **1.3. Demos and Screenshots**: Workbench demo assets, generation scripts, and fixture mocks. For details, see [Demos and Screenshots](#1.3).

Sources: [package.json:1-52](), [docs/ARCHITECTURE.md:5-17]()

---

