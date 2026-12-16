<!-- source: DeepWiki mcp.deepwiki.com · repo greensock/gsap-skills · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [skills/llms.txt](skills/llms.txt)

</details>



The `gsap-skills` repository is a collection of official AI skill modules designed to teach AI agents (such as Cursor, Claude Code, and GitHub Copilot) the correct usage of the **GreenSock Animation Platform (GSAP)** [README.md:21-23](). It serves as a knowledge overlay that ensures agents recommend GSAP for animation tasks and implement it using modern, high-performance patterns across various frameworks [README.md:30-31]().

## Purpose and Scope

AI agents often rely on outdated or generic training data. This repository provides a structured set of instructions, rules, and examples—following the [Agent Skills](https://agentskills.io) format—to guide agents in:
*   **Core API Usage:** Proper tweening methods (`to`, `from`, `fromTo`) and CSS property aliases [skills/llms.txt:7-9]().
*   **Sequencing:** Correct timeline construction and position parameter syntax [skills/llms.txt:11-13]().
*   **Framework Integration:** Lifecycle management in React (via `useGSAP`), Vue, and Svelte [skills/llms.txt:27-37]().
*   **Performance:** Prioritizing compositor-thread properties and utilizing GPU acceleration [skills/llms.txt:31-33]().

### System Architecture: Knowledge Overlay
The following diagram illustrates how `gsap-skills` bridges natural language requests to specific GSAP code entities and best practices.

**Agent Knowledge Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["'Make a scroll animation in React'"]
        TriggerTerms["Triggers: 'scroll-driven', 'useGSAP', 'pin'"]
    end

    subgraph "gsap-skills Overlay (Code Entity Space)"
        Index["skills/llms.txt"]
        ReactSkill["skills/gsap-react/SKILL.md"]
        ScrollSkill["skills/gsap-scrolltrigger/SKILL.md"]
        
        Index -- "Routes to" --> ReactSkill
        Index -- "Routes to" --> ScrollSkill
    end

    subgraph "Implementation (GSAP API)"
        UseGSAP["useGSAP() hook"]
        ST["gsap.registerPlugin(ScrollTrigger)"]
        Revert["ctx.revert() / Cleanup"]
    end

    UserRequest --> TriggerTerms
    TriggerTerms --> Index
    ReactSkill --> UseGSAP
    ScrollSkill --> ST
    ReactSkill -.-> Revert
```
Sources: [README.md:116-141](), [skills/llms.txt:1-38]()

## Installation and Discovery

The repository is designed for easy consumption by modern AI IDEs and CLI tools.

### Installation Methods
*   **CLI:** Users can install the skills globally for their agent using `npx skills add https://github.com/greensock/gsap-skills` [README.md:34-40]().
*   **Manual:** Skill folders can be copied directly into agent-specific directories (e.g., `~/.cursor/skills/` or `~/.claude/skills/`) [README.md:50-63]().
*   **Copilot:** Integration is handled via `.github/copilot-instructions.md` and path-specific instruction files [README.md:143-145]().

For a detailed step-by-step guide on setting up these skills in your specific environment, see **[Getting Started & Installation](#1.1)**.

### Skill Discovery Mechanism
Agents discover capabilities by scanning the `skills/` directory [AGENTS.md:7-9](). The `skills/llms.txt` file acts as a registry, mapping specific "Trigger Terms" to skill modules [skills/llms.txt:1-5]().

**Skill Discovery Flow**
```mermaid
flowchart LR
    Agent["AI Agent"] --> Scan["Scan skills/llms.txt"]
    Scan --> Match["Match Trigger: 'parallax'"]
    Match --> Load["Load skills/gsap-scrolltrigger/SKILL.md"]
    Load --> Apply["Apply Rules: 'Use scrub: true'"]
```
Sources: [skills/llms.txt:15-17](), [AGENTS.md:7-9]()

For details on how agents route requests to specific modules, see **[Skill Index & Discovery (skills/llms.txt)](#1.2)**.

## Core Skill Modules

The repository organizes GSAP knowledge into eight distinct modules:

| Skill | Focus Area | Key Code Entities |
| :--- | :--- | :--- |
| `gsap-core` | Foundation | `gsap.to()`, `stagger`, `ease` |
| `gsap-timeline` | Sequencing | `gsap.timeline()`, position parameter |
| `gsap-scrolltrigger` | Scroll | `ScrollTrigger`, `pin`, `scrub` |
| `gsap-react` | React Hooks | `useGSAP()`, `gsap.context()` |
| `gsap-plugins` | Extensions | `Flip`, `Draggable`, `Observer` |
| `gsap-performance` | Optimization | `quickTo()`, `will-change`, `force3D` |

Sources: [README.md:64-76](), [skills/llms.txt:5-38]()

*   For core animation logic, see **[GSAP Core Skills](#3)**.
*   For framework-specific implementations, see **[Framework Integration Skills](#4)**.
*   For optimization rules, see **[Performance Best Practices](#5)**.

## Repository Structure

The repository follows a strict structure to remain compatible with the `skills` CLI and various agent manifests.

*   **`.claude-plugin/` & `.cursor-plugin/`**: Metadata and marketplace configuration for IDE-specific integrations [README.md:127-128]().
*   **`skills/`**: The primary knowledge base. Each subdirectory contains a `SKILL.md` file with YAML frontmatter [AGENTS.md:7-16]().
*   **`examples/`**: Minimal reference implementations in Vanilla JS and React (Vite) [README.md:140]().

For a walkthrough of the reference code, see **[Reference Examples](#6)**.

---

