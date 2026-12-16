<!-- source: DeepWiki mcp.deepwiki.com · repo ai-boost/awesome-harness-engineering · page 1 Overview: Awesome Harness Engineering · fetched 2026-11-13 -->

# Overview: Awesome Harness Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [assets/banner.jpg](assets/banner.jpg)

</details>



This wiki provides a technical deep-dive into the **Awesome Harness Engineering** repository, a curated collection of resources, patterns, and templates dedicated to the scaffolding that surrounds AI agents. While traditional AI research focuses on model weights and architectures, harness engineering focuses on the deterministic systems—context delivery, tool interfaces, and verification loops—that enable models to operate reliably in production environments.

The repository serves as both a library of high-quality external resources and a source of production-validated templates for building agentic systems.

## What Is Harness Engineering?

Harness engineering is defined as the discipline of designing the environment and supporting infrastructure that determines whether an AI agent succeeds or fails at a task [README.md:26-27](). It operates on the "harness, not the model" philosophy: every component in a harness exists because of a current model limitation [README.md:28-29]().

Key principles include:
*   **Co-evolution:** Harness components are designed with the expectation that they will become unnecessary as models improve [README.md:28-29]().
*   **Problem-First Taxonomy:** Resources are organized by the engineering challenge they solve (e.g., memory, planning, sandboxing) rather than by vendor or model [README.md:15-15](), [AGENTS.md:15-15]().
*   **Deterministic Scaffolding:** Using systems like linters, structural tests, and state machines to provide "guardrails" for non-deterministic model outputs [README.md:75-75]().

For a detailed exploration of these principles and the "harness-first" mindset, see **[What Is Harness Engineering?](#1.1)**.

### Harness Conceptual Architecture
The following diagram illustrates how the harness mediates between the "Natural Language Space" of the LLM and the "Code Entity Space" of the target environment.

**Agent-Harness Boundary Map**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["LLM/Model"]
    end

    subgraph "HarnessEngineeringSpace"
        B["AgentLoop_ReAct_Plan_Execute"]
        C["ContextDelivery_Compaction_RAG"]
        D["ToolInterface_MCP_JSONSchema"]
        E["PlanningArtifacts_PLAN.md_IMPLEMENT.md"]
        F["VerificationLoop_Evals_CI"]
    end

    subgraph "ExecutionSpace"
        G["Runtime_E2B_Firecracker"]
        H["Filesystem/State"]
    end

    A <--> B
    B --> C
    B --> D
    B --> E
    B --> F
    D --> G
    E --> H
```
Sources: [README.md:26-29](), [README.md:75-76](), [README.md:104-106]()

## Repository Structure & Navigation

The repository is organized to support both discovery of new research and the immediate application of patterns via templates.

*   **Primary Artifact:** `README.md` contains the curated list of resources, categorized by design primitives [README.md:32-57]().
*   **Templates:** The `templates/` directory provides reusable files like `AGENTS.md`, `PLAN.md`, and `IMPLEMENT.md` to bootstrap agent projects [README.md:55-55](), [AGENTS.md:35-37]().
*   **Governance:** `AGENTS.md`, `CLAUDE.md`, and `CONTRIBUTING.md` define the rules for contributors and AI agents, ensuring consistency in entry formats and opinionated notes [AGENTS.md:1-46]().
*   **Tooling:** `verify_urls.py` is a specialized Python utility used to maintain the integrity of the list by checking for dead links using an async `URLValidator` class [verify_urls.py:32-32]().

For a full breakdown of the file structure and how to use the automated tooling, see **[Repository Structure & Navigation](#1.2)**.

### System Interaction Diagram
This diagram shows how the repository's internal files and scripts interact to maintain the "Awesome" list.

**Repository Maintenance Workflow**
```mermaid
flowchart LR
    subgraph "InputSpace"
        CONTRIB["Contributor/Agent"]
        RULES["AGENTS.md/CLAUDE.md"]
    end

    subgraph "ProcessingSpace"
        V_URL["verify_urls.py"]
        VALIDATOR["URLValidator_Class"]
        CACHE["url_verification_cache.json"]
    end

    subgraph "ArtifactSpace"
        README["README.md_Curated_List"]
        TEMPLATES["templates/PLAN.md_etc"]
    end

    CONTRIB -- "Follows" --> RULES
    CONTRIB -- "Updates" --> README
    V_URL -- "Uses" --> VALIDATOR
    VALIDATOR -- "Checks" --> README
    VALIDATOR -- "Reads/Writes" --> CACHE
```
Sources: [AGENTS.md:1-46](), [verify_urls.py:32-45](), [README.md:32-57]()

## Navigation of the Wiki

This wiki is structured to mirror the repository's logic, moving from high-level foundations to specific implementation details:

1.  **Harness Design Primitives**: Deep dives into the core domains such as the Agent Loop, Planning, Context Delivery, Tool Design (MCP), Memory, and Security. See **[Harness Design Primitives](#2)**.
2.  **Templates & Reusable Artifacts**: Technical documentation for the production-ready files in the `templates/` folder. See **[Templates & Reusable Artifacts](#3)**.
3.  **Reference Implementations**: Analysis of production case studies (e.g., Microsoft Azure SRE Agent, Meta REA) and meta-harness patterns. See **[Reference Implementations & Meta-Harnesses](#4)**.
4.  **Contributing**: Guidelines for adding new resources and using the `verify_urls.py` script. See **[Contributing to the Repository](#5)**.
5.  **Glossary**: A comprehensive list of terms like "Context Rot," "LATS," and "MCP." See **[Glossary](#6)**.

---
**Sources:**
* [README.md:26-57]()
* [AGENTS.md:1-46]()
* [verify_urls.py:1-45]()

---

