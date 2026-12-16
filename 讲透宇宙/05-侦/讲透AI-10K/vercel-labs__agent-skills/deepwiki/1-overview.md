<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/agent-skills · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [skills.sh.json](skills.sh.json)
- [skills/writing-guidelines/SKILL.md](skills/writing-guidelines/SKILL.md)

</details>



This page describes the `vercel-labs/agent-skills` repository: what it is, the skills it contains, how they are classified, and how to install them. It includes the latest skills for Vercel optimization, CLI authentication, documentation auditing, and advanced React transitions.

---

## What This Repository Is

`vercel-labs/agent-skills` is a monorepo containing a collection of **skills** for AI coding agents. A skill is a packaged set of instructions, rules, and/or scripts that extends what an agent can do. Skills follow the [Agent Skills](https://agentskills.io/) format: each skill lives in its own directory under `skills/` and is defined by a mandatory `SKILL.md` file that tells the agent when and how to apply it [AGENTS.md:13-22]().

The repository contains:
- **Ten active and instructional skills** under `skills/` [README.md:11-160]() [skills.sh.json:8-30]().
- **Tooling and build packages** under `packages/` for compiling rule files [README.md:147]().

Sources: [README.md:1-5](), [AGENTS.md:1-22](), [skills.sh.json:1-33]()

---

## Repository Layout

**Diagram: Directory Structure and Key Entities**

```mermaid
graph TD
    ROOT["vercel-labs/agent-skills"]
    ROOT --> SKILLS["skills/"]
    ROOT --> PKGS["packages/"]
    ROOT --> AGENTS_ROOT["AGENTS.md (Skill Authoring Guide)"]

    subgraph "Vercel & Deployment Skills"
        SKILLS --> VO["vercel-optimize/"]
        SKILLS --> DTV["deploy-to-vercel/"]
        SKILLS --> VDC["vercel-deploy-claimable/"]
        SKILLS --> VCT["vercel-cli-with-tokens/"]
    end

    subgraph "React & UI Skills"
        SKILLS --> RBP["react-best-practices/"]
        SKILLS --> RVT["react-view-transitions/"]
        SKILLS --> RNS["react-native-skills/"]
        SKILLS --> CP["composition-patterns/"]
    end

    subgraph "Guidelines & Audits"
        SKILLS --> WDG["web-design-guidelines/"]
        SKILLS --> WG["writing-guidelines/"]
    end

    PKGS --> BUILD["react-best-practices-build/"]
```

Sources: [README.md:1-147](), [skills.sh.json:1-33]()

---

## Skill Classification

Skills are categorized into two behavioral modes: **Instructional** (providing knowledge) and **Active** (executing code).

| Category | Description | Skills |
|---|---|---|
| **Instructional** | Extends the agent's knowledge base via rules. Can be local (compiled) or remote (fetched via WebFetch). | `react-best-practices`, `react-native-skills`, `composition-patterns`, `web-design-guidelines`, `writing-guidelines`, `react-view-transitions` |
| **Active** | Extends the agent's capability by providing executable scripts to interact with APIs or local files. | `vercel-optimize`, `deploy-to-vercel`, `vercel-deploy-claimable`, `vercel-cli-with-tokens` |

### Skill Implementation Patterns

**Diagram: Skill Patterns Mapped to Code Entities**

```mermaid
graph TD
    subgraph "Compiled Instructional (Local Rules)"
        RBP_MD["skills/react-best-practices/SKILL.md"]
        RBP_RULES["skills/react-best-practices/rules/*.md"]
        RBP_AGENTS["skills/react-best-practices/AGENTS.md"]
        RBP_RULES -->|"build.ts"| RBP_AGENTS
    end

    subgraph "Dynamic Instructional (Remote Rules)"
        WG_SKILL["skills/writing-guidelines/SKILL.md"]
        WG_REMOTE["raw.githubusercontent.com/.../command.md"]
        WG_SKILL -->|"WebFetch"| WG_REMOTE
    end

    subgraph "Active (Scripts & APIs)"
        VO_SKILL["skills/vercel-optimize/SKILL.md"]
        VO_SCRIPTS["skills/vercel-optimize/scripts/*.mjs"]
        VO_SKILL -->|"Invokes"| VO_SCRIPTS
        VO_SCRIPTS -->|"Vercel REST API"| VERCEL["Vercel Platform"]
    end
```

Sources: [README.md:11-160](), [AGENTS.md:71-88](), [skills/writing-guidelines/SKILL.md:14-29]()

---

## Summary of Skills

### Vercel & Deployment
*   **`vercel-optimize`**: An observability-first audit pipeline. It collects Vercel metrics (Observability Plus) to investigate specific slow or expensive routes [README.md:11-21]().
*   **`deploy-to-vercel`**: The standard path for production setups. Handles Git-push linking, authenticated CLI deployments, and environment variable sync [README.md:160]().
*   **`vercel-deploy-claimable`**: Designed for instant, unauthenticated deployments (e.g., from a Claude conversation). Returns a Preview URL and a Claim URL for ownership transfer [README.md:160-185]().
*   **`vercel-cli-with-tokens`**: Enables non-interactive Vercel CLI use by discovering tokens in `.env` files or environment variables instead of requiring `vercel login` [README.md:160]().

### React & Performance
*   **`react-best-practices`**: 40+ rules from Vercel Engineering focusing on waterfalls, bundle size, and SSR performance [README.md:23-43]().
*   **`react-view-transitions`**: Instructions for implementing smooth animations using the browser's View Transition API and Next.js integration [README.md:118-141]().
*   **`react-native-skills`**: 35+ rules for Expo and React Native, covering FlashList, Reanimated, and platform-specific patterns [README.md:97-117]().
*   **`composition-patterns`**: Architectural guidance to avoid "boolean prop explosion" through compound components and state lifting [README.md:142-159]().

### Design & Writing Audits
*   **`web-design-guidelines`**: Audits UI code against 100+ rules for accessibility (Aria), UX, and performance [README.md:44-69]().
*   **`writing-guidelines`**: Reviews documentation and prose against the Vercel writing handbook, checking voice, tone, and structure [README.md:70-96]().

Sources: [README.md:11-192](), [skills/writing-guidelines/SKILL.md:1-8]()

---

## Trigger Conditions

Agents decide which skill to use based on the `description` and `name` in the `SKILL.md` frontmatter [AGENTS.md:71-80]().

**Diagram: Natural Language to Skill Mapping**

```mermaid
flowchart TD
    PROMPT["User Prompt"]

    PROMPT -->|"Optimize my Vercel bill"| VO["vercel-optimize"]
    PROMPT -->|"Deploy this app"| DTV["deploy-to-vercel"]
    PROMPT -->|"Review my UI/Accessibility"| WDG["web-design-guidelines"]
    PROMPT -->|"Check my docs/writing"| WG["writing-guidelines"]
    PROMPT -->|"Make this component faster"| RBP["react-best-practices"]
    PROMPT -->|"Add a page transition"| RVT["react-view-transitions"]
```

Sources: [README.md:15-169](), [skills/writing-guidelines/SKILL.md:1-3]()

---

## Installation

Skills can be installed via the `skills.sh` registry:

```bash
npx skills add vercel-labs/agent-skills
```

This command adds the collection to the agent's environment. For manual installation into specific agents (like Claude Code), files are typically copied to `~/.claude/skills/` [AGENTS.md:90-103]().

Sources: [README.md:194-196](), [AGENTS.md:90-109]()

---

