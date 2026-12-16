<!-- source: DeepWiki mcp.deepwiki.com · repo greensock/gsap-skills · page 2 AI Agent Integration · fetched 2026-11-19 -->

# AI Agent Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.cursor-plugin/plugin.json](.cursor-plugin/plugin.json)
- [README.md](README.md)
- [assets/gsap-icon-inverted.svg](assets/gsap-icon-inverted.svg)

</details>



This page provides an overview of how `gsap-skills` integrates with modern AI-powered IDEs and coding assistants. The repository is structured as an "AI Knowledge Overlay," providing a standardized set of rules and reference materials that agents consume to ensure high-quality GSAP code generation.

## Supported Platforms

`gsap-skills` is designed to be platform-agnostic, supporting over 40 agents via the `npx skills` protocol while providing specialized configurations for the industry's leading AI editors.

| Platform | Integration Method | Primary Config Files |
| :--- | :--- | :--- |
| **Cursor** | Remote Rules / Plugin | `.cursor-plugin/plugin.json`, `skills/` |
| **Claude Code** | Plugin Marketplace | `.claude-plugin/plugin.json`, `marketplace.json` |
| **GitHub Copilot** | Custom Instructions | `.github/copilot-instructions.md`, `.github/instructions/` |
| **Windsurf / Others** | Skills CLI | `skills/llms.txt` |

Sources: [README.md:23-27](), [README.md:34-49](), [README.md:143-145]()

## Integration Architecture

The integration bridges the gap between natural language requests (e.g., "Make this box scroll-triggered") and the specific GSAP API entities required to implement them correctly.

### Natural Language to Code Entity Mapping

The following diagram illustrates how the AI agent identifies the correct skill module based on user intent and maps it to the relevant GSAP code symbols.

**Skill Discovery and Symbol Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Request"]
        Trigger["Trigger Terms: 'scrub', 'pin', 'scroll'"]
    end

    subgraph "Skill Discovery (skills/llms.txt)"
        ST_Skill["gsap-scrolltrigger"]
    end

    subgraph "Code Entity Space"
        Plugin["gsap.registerPlugin(ScrollTrigger)"]
        Config["scrollTrigger: { trigger, scrub, pin }"]
        Lifecycle["ScrollTrigger.refresh()"]
    end

    User --> Trigger
    Trigger --> ST_Skill
    ST_Skill --> Plugin
    ST_Skill --> Config
    ST_Skill --> Lifecycle
```
Sources: [README.md:66-75](), [README.md:96-107](), [skills/llms.txt:1-20]() (implied index structure)

## Plugin Manifests (Cursor & Claude)

For editors that support a plugin-based architecture, `gsap-skills` provides manifest files that define the tool's identity and where the agent can find the knowledge base. These files allow the repository to be added as a "Remote Rule" or "Plugin" without manual copy-pasting of text.

*   **Metadata**: Defines the name `gsap-skills`, version, and author (GreenSock) [[.cursor-plugin/plugin.json:2-9]()].
*   **Skill Pointer**: Explicitly directs the agent to the `skills/` directory as the source of truth [[.claude-plugin/plugin.json:5-5]()].
*   **Visual Assets**: Links to the official GSAP icon for display within the IDE UI [[.cursor-plugin/plugin.json:20-20]()].

For details on manifest fields and marketplace registration, see **[Cursor & Claude Plugin Configuration](#2.1)**.

## GitHub Copilot Instructions

GitHub Copilot utilizes a different mechanism, relying on `.github` directory conventions rather than plugin manifests.

**Instruction Flow for Copilot**
```mermaid
graph LR
    subgraph "Global Context"
        Global[".github/copilot-instructions.md"]
    end

    subgraph "Path-Specific Context"
        ReactIns[".github/instructions/react.instructions.md"]
        STIns[".github/instructions/scrolltrigger.instructions.md"]
    end

    subgraph "Project Files"
        AppJS["src/App.jsx"]
        ScrollJS["src/animations/scroll.js"]
    end

    Global --> AppJS
    ReactIns --> AppJS
    Global --> ScrollJS
    STIns --> ScrollJS
```
Sources: [README.md:122-126](), [README.md:143-145]()

The instructions enforce strict patterns, such as preferring `useGSAP()` in React environments and mandating `autoAlpha` over `opacity` for performance.

For details on how Copilot consumes these files, see **[GitHub Copilot Instructions](#2.2)**.

## Installation Methods

Users can integrate these skills into their local development environment using several methods:

1.  **CLI**: Using `npx skills add <repo-url>` to automatically symlink or copy skills into the agent's local configuration [[README.md:38-40]()].
2.  **Manual**: Copying the `skills/` folder into platform-specific directories like `~/.cursor/skills/` or `~/.claude/skills/` [[README.md:52-62]()].
3.  **Remote Rules**: Adding the GitHub repository directly in IDE settings (specifically for Cursor) [[README.md:46-48]()].

Sources: [README.md:32-63]()

---

