<!-- source: DeepWiki mcp.deepwiki.com · repo owainlewis/awesome-artificial-intelligence · extra page Guides and Playbooks · fetched 2026-11-19 -->

# Guides and Playbooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the **Guides & Playbooks** sub-section of the AI Engineering section in `README.md`. It covers practitioner-authored reference documents, white papers, and cookbooks intended to help engineers design and build AI agents and LLM-powered systems.

This page does not cover runnable frameworks (see [Agent Frameworks](#2.2.2)), RAG pipeline tools (see [RAG Systems](#2.2.3)), or evaluation tooling (see [Evaluation](#2.2.4)). For broader context on the AI Engineering section, see [AI Engineering](#2.2).

---

## Location in the README

The Guides & Playbooks content lives under the `🏗 AI Engineering` heading, within the `#### 📖 Guides & Playbooks` sub-section.

[README.md:33-39]()

**README document path:**

```
## 🏛 Core Resources (Evergreen)
  └── ### 🏗 AI Engineering
        └── #### 📖 Guides & Playbooks   ← this page
```

Sources: [README.md:29-39]()

---

## Diagram: Guides & Playbooks in the README Structure

**Diagram 1: Section hierarchy mapping to README headings**

```mermaid
graph TD
    README["README.md"]
    CR["## Core Resources (Evergreen)\n[README.md:11]"]
    AIE["### AI Engineering\n[README.md:29]"]
    GP["#### Guides and Playbooks\n[README.md:33]"]
    FR["#### Frameworks\n[README.md:41]"]
    RAG["#### RAG\n[README.md:49]"]
    EV["#### Evals\n[README.md:54]"]

    README --> CR
    CR --> AIE
    AIE --> GP
    AIE --> FR
    AIE --> RAG
    AIE --> EV

    GP --> BEA["Building Effective Agents"]
    GP --> OAG["OpenAI Agents Guide"]
    GP --> GAIP["Google AI Agents Paper"]
    GP --> GACP["Google Agents Companion Paper"]
    GP --> OC["OpenAI Cookbook"]
    GP --> LLMEH["LLM Engineer Handbook"]
```

Sources: [README.md:29-56]()

---

## Reference Table

The following table lists every entry in the Guides & Playbooks sub-section as it appears in the README, with its originating organization and described purpose.

| Title | Organization | Starred | Description | README Line |
|---|---|---|---|---|
| Building Effective Agents | Anthropic | ⭐ | Patterns, pitfalls, and tradeoffs for designing AI agents | [README.md:34]() |
| OpenAI Agents Guide | OpenAI | | Practical guide on building agents | [README.md:35]() |
| Google AI Agents Paper | Google | | Practical guide to building AI agents | [README.md:36]() |
| Google Agents Companion Paper | Google | | Supplementary guide to the AI Agents Paper | [README.md:37]() |
| OpenAI Cookbook | OpenAI | | Example code, recipes, and best practices for working with OpenAI APIs | [README.md:38]() |
| LLM Engineer Handbook | SylphAI-Inc (community) | | Curated reference links for AI engineers | [README.md:39]() |

Sources: [README.md:33-39]()

---

## Entry Details

### Building Effective Agents — Anthropic

The highest-priority entry in this section, marked with a ⭐ star in the README. This guide addresses the design of AI agents at a pattern level: when to use agents, how to structure them, and what failure modes to anticipate. It is referenced as a starting point for agent architecture decisions before selecting any framework.

[README.md:34]()

---

### OpenAI Agents Guide

A PDF guide published by OpenAI covering practical agent construction patterns. Focuses on actionable implementation rather than theory.

[README.md:35]()

---

### Google AI Agents Paper and Companion

Google published two related documents on agents as Kaggle white papers. The primary paper covers the full agent design space; the companion paper provides supplementary material. Both are authored from a practitioner perspective.

[README.md:36-37]()

---

### OpenAI Cookbook

A living reference of code examples, recipes, and API usage patterns for the OpenAI API surface. Unlike the guides above, it focuses on concrete, executable patterns rather than design philosophy.

[README.md:38]()

---

### LLM Engineer Handbook

A community-maintained GitHub repository (`SylphAI-Inc/LLM-engineer-handbook`) described in the README as "a goldmine of useful links for AI engineers." Functions as a secondary index of AI engineering resources.

[README.md:39]()

---

## Diagram: Organizational Coverage and Topic Focus

**Diagram 2: Mapping README guide entries to organizations and their topic focus**

```mermaid
graph LR
    subgraph "Anthropic"
        BEA["Building Effective Agents\n[README.md:34]"]
    end

    subgraph "OpenAI"
        OAG["OpenAI Agents Guide\n[README.md:35]"]
        OC["OpenAI Cookbook\n[README.md:38]"]
    end

    subgraph "Google"
        GAIP["Google AI Agents Paper\n[README.md:36]"]
        GACP["Google Agents Companion Paper\n[README.md:37]"]
    end

    subgraph "Community"
        LLMEH["LLM Engineer Handbook\n[README.md:39]"]
    end

    BEA --> AgentDesign["Agent Design Patterns\nand Tradeoffs"]
    OAG --> AgentImpl["Agent Implementation\nGuidelines"]
    GAIP --> AgentImpl
    GACP --> AgentImpl
    OC --> APIUsage["API Recipes\nand Code Examples"]
    LLMEH --> CuratedLinks["Curated Resource\nIndex"]
```

Sources: [README.md:33-39]()

---

## Editorial Notes

The README's introductory note for the entire AI Engineering section reads:

> _Personal note: you don't need tons of frameworks — start with simple LLM calls and work up._

[README.md:31]()

This reflects the editorial intent behind the Guides & Playbooks sub-section: the listed documents are meant to inform architectural decisions **before** committing to a specific framework. The star marker on *Building Effective Agents* signals that the Anthropic guide is the recommended first read.

The guides and playbooks in this section are all external documents (hosted by their respective organizations or on community platforms). They are not tooling or libraries — they are reference texts. This distinguishes them from the entries in [Agent Frameworks](#2.2.2), which are installable software components.

Sources: [README.md:29-39]()

---

