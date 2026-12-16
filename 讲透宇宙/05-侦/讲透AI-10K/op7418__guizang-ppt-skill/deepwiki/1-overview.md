<!-- source: DeepWiki mcp.deepwiki.com · repo op7418/guizang-ppt-skill · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [README.md](README.md)

</details>



The `guizang-ppt-skill` is a technical framework and AI agent skill designed to generate high-end, single-file HTML presentations [README.md:5-5](). It is specifically engineered for [Claude Code](https://agentskills.io/) and other AI agents to automate the creation of slide decks that follow an "**Electronic Magazine × Electronic Ink**" aesthetic [README.md:5-5]().

The project prioritizes structural integrity and typography over traditional presentation software decorations, resulting in decks that resemble high-quality editorial layouts like *Monocle* magazine [README.md:105-106]().

## Project Purpose & Scope

This repository provides the necessary assets, layout skeletons, and quality constraints for an AI agent to function as a professional presentation designer.

### Ideal Use Cases
*   **Offline Keynotes:** Industry sharing, AI product launches, and demo days [README.md:22-22]().
*   **Personal Branding:** Presentations requiring a strong, unique visual voice [README.md:22-22]().
*   **Single-File Portability:** Decks that must run in any browser without a server or build step [README.md:18-18]().

### Non-Goals
*   **Data-Heavy Reporting:** Not suitable for massive tables or high-density training materials [README.md:24-24]().
*   **Collaborative Editing:** As the output is static HTML, it is not designed for real-time multi-user editing like Google Slides [README.md:24-24]().

## System Architecture

The system bridges natural language requests (e.g., "Make me a magazine-style deck") to a rigid CSS/JS engine via a structured 6-step workflow.

### Workflow to Code Entity Mapping

The following diagram illustrates how the AI agent's conceptual workflow interacts with specific files and code entities within the repository.

**Agent Workflow Integration**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Request"]
        Trigger["'Make me a magazine-style deck'"]
    end

    subgraph "Agent Logic (SKILL.md)"
        Step1["1. Clarify Requirements"]
        Step2["2. Initialize Template"]
        Step3["3. Content Population"]
        Step4["4. Self-Inspection"]
    end

    subgraph "Code Entity Space"
        Template["assets/template.html"]
        Themes["references/themes.md"]
        Layouts["references/layouts.md"]
        Checklist["references/checklist.md"]
        
        CSS_Vars[":root CSS Variables"]
        Grid_System[".frame & .grid- classes"]
    end

    User --> Trigger
    Trigger --> Step1
    Step1 -.-> Step2
    Step2 --> Template
    Step2 --> Themes
    Themes --> CSS_Vars
    Step3 --> Layouts
    Layouts --> Grid_System
    Step4 --> Checklist
```
Sources: [README.md:54-65](), [SKILL.md:1-10](), [assets/template.html:1-50]()

## Repository Organization

The repository is structured to separate the execution logic from the design assets and reference documentation.

| Path | Description | Role |
| :--- | :--- | :--- |
| `SKILL.md` | The main entry point for AI agents. | Defines the 6-step workflow and core rules [README.md:71-71](). |
| `assets/template.html` | The "Seed" file for every presentation. | Contains the CSS engine, WebGL background system, and JS navigation [README.md:74-74](). |
| `references/layouts.md` | 10 pre-defined HTML skeletons. | Provides copy-paste structures for various slide types [README.md:77-77](). |
| `references/themes.md` | 5 curated color presets. | Enforces aesthetic constraints by forbidding custom hex codes [README.md:78-78](). |
| `references/components.md` | UI Primitives library. | Catalog of typography, icons, and specialized UI components [README.md:76-76](). |
| `references/checklist.md` | Quality Assurance tiers. | P0-P3 priority list for the agent to verify output quality [README.md:79-79](). |

Sources: [README.md:67-80]()

## Core Technical Components

The generated PPTs rely on three internal sub-systems embedded within the `template.html` file.

**Presentation Engine Components**
```mermaid
graph LR
    subgraph "assets/template.html"
        direction TB
        subgraph "Visual Layer"
            WebGL["WebGL Backgrounds"]
            CSS_Engine["CSS Layout Engine"]
        end
        subgraph "Logic Layer"
            Nav_JS["Navigation & State"]
        end
    end

    subgraph "Code Entities"
        FragmentShaders["Holographic/Spiral Shaders"]
        LayoutAPI[".frame / .grid-2-8-4 / .h-hero"]
        KeyEvents["go(n) / wheelAcc / ESC Index"]
    end

    WebGL --- FragmentShaders
    CSS_Engine --- LayoutAPI
    Nav_JS --- KeyEvents
```
Sources: [README.md:11-18](), [assets/template.html:1-100]()

## Navigation to Child Pages

For detailed documentation on specific areas of the `guizang-ppt-skill`, please refer to the following sections:

*   **[Getting Started & Installation](#1.1)**: Learn how to install the skill into `~/.claude/skills/magazine-web-ppt` and trigger it using natural language.
*   **[Core Design Philosophy](#1.2)**: Understand the "Electronic Ink" aesthetic and the mandatory design constraints that ensure high-quality output.
*   **[The SKILL.md Workflow](#2)**: A deep dive into the 6-step agent process, from requirement clarification to final iteration.
*   **[Template Engine (assets/template.html)](#3)**: Technical details of `assets/template.html`, including the CSS Grid system, WebGL shaders, and Javascript navigation.
*   **[Reference Library](#4)**: Documentation for the layouts, theme presets, and components used to build slides.

---
Sources: [README.md:1-121](), [README.en.md:1-120]()

---

