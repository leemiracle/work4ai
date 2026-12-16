<!-- source: DeepWiki mcp.deepwiki.com · repo YouMind-OpenLab/awesome-gpt-image-2 · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [README_de-DE.md](README_de-DE.md)
- [package.json](package.json)

</details>



The `awesome-gpt-image-2` repository is a curated, community-driven collection of high-quality prompts designed for OpenAI's **GPT Image 2** (internally codenamed **duct-tape**). This project serves as both a showcase of the model's advanced capabilities—such as pixel-perfect text rendering and complex layout control—and a technical pipeline for managing a multi-language prompt library across GitHub and a web-based gallery.

## What is GPT Image 2 (duct-tape)?

GPT Image 2 represents a significant leap in AI image generation, offering commercial-grade illustration and true art style induction. Unlike previous models, it excels at rendering legible text, maintaining cross-image consistency, and following intricate JSON-based layout instructions. This repository exists to document these capabilities and provide users with reproducible, high-quality starting points for their creative work.

For details, see [What is GPT Image 2 (duct-tape)?](#1.1).

## System Architecture

The system operates as a bridge between community contributions on GitHub and a centralized Content Management System (CMS) that powers the [YouMind Web Gallery](https://youmind.com/gpt-image-2-prompts). The architecture is designed to automate the synchronization of prompts, images, and translations.

### End-to-End Data Flow

The following diagram illustrates how a prompt moves from a GitHub Issue to the localized README files and the web gallery.

**Prompt Lifecycle Diagram**
```mermaid
graph TD
    subgraph "GitHub Interface"
        A["Issue: submit-prompt.yml"] -- "Label: approved" --> B["sync-approved-to-cms.yml"]
    end

    subgraph "Automation Layer (scripts/)"
        B -- "Calls" --> C["sync-approved-to-cms.ts"]
        D["update-readme.yml"] -- "Calls" --> E["generate-readme.ts"]
    end

    subgraph "External Systems"
        C -- "POST /api/prompts" --> F["Payload CMS"]
        E -- "GET /api/prompts" --> F
    end

    subgraph "Output Targets"
        E -- "Writes" --> G["README.md"]
        E -- "Writes" --> H["README_*.md (15 Locales)"]
        F -- "Serves" --> I["YouMind Web Gallery"]
    end
```
**Sources:** [package.json:7-8](), [README.md:12-13](), [README.md:25-33]()

## Repository Structure

The repository is organized to support automated workflows, multi-language documentation, and community contributions. It uses TypeScript for its automation scripts and GitHub Actions for orchestration.

| Directory/File | Purpose |
|:---|:---|
| `scripts/` | Contains the core logic for CMS synchronization (`sync-approved-to-cms.ts`) and README generation (`generate-readme.ts`). |
| `.github/workflows/` | CI/CD pipelines for updating the README, syncing labels, and processing approved prompts. |
| `public/images/` | Static assets, including localized cover images used in the READMEs. |
| `README_*.md` | 15 localized versions of the main documentation (e.g., `README_zh.md`, `README_ja-JP.md`). |

For details, see [Repository Structure and Key Files](#1.2).

## Key Code Entities

The following diagram maps high-level system components to the specific code entities that implement them.

**Code Entity Map**
```mermaid
graph LR
    subgraph "Logic & Automation"
        direction TB
        S1["generate-readme.ts"]
        S2["sync-approved-to-cms.ts"]
        S3["i18n.ts"]
    end

    subgraph "Data Models & Config"
        direction TB
        D1["package.json"]
        D2[".env.example"]
        D3["submit-prompt.yml"]
    end

    S1 -->|"Uses"| S3
    S2 -->|"Parses"| D3
    D1 -->|"Defines Scripts"| S1
    D1 -->|"Defines Scripts"| S2
```
**Sources:** [package.json:6-9](), [README.md:12-13]()

## Navigation Guide

To explore the technical details of this repository, follow the links below:

*   **Prompt Engineering**: Learn about the JSON-based schema, UI overlays, and Raycast integration in the [Prompt Library](#2) section.
*   **Automation**: Understand how the GitHub Actions and TypeScript scripts interact with Payload CMS in the [Automation Pipeline](#3).
*   **Localization**: Discover how the system manages 16 different languages through the [Localization System](#4).
*   **Contributing**: Find out how to submit your own prompts and the quality standards required in the [Contributing Guide](#5).
*   **Setup**: Instructions for local development and environment configuration are in the [Local Development Setup](#6).

---

