<!-- source: DeepWiki mcp.deepwiki.com · repo cathrynlavery/diagram-design · page 6 Host Integration & Packaging · fetched 2026-11-19 -->

# Host Integration & Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [.factory-plugin/plugin.json](.factory-plugin/plugin.json)
- [.github/workflows/auto-bump.yml](.github/workflows/auto-bump.yml)
- [docs/adr/0009-versions-are-bumped-on-main-after-merge.md](docs/adr/0009-versions-are-bumped-on-main-after-merge.md)
- [scripts/bump-plugin-version.py](scripts/bump-plugin-version.py)
- [scripts/plugin_version_history.py](scripts/plugin_version_history.py)
- [scripts/test-plugin-package.py](scripts/test-plugin-package.py)
- [scripts/verify-plugin-package.py](scripts/verify-plugin-package.py)

</details>



This page provides a high-level overview of how `diagram-design` integrates with various large language model (LLM) hosts, including Claude Code, Codex, Factory Droid, Copilot, Pi, Kiro, and OpenCode. It covers the role of plugin manifests, the shared plugin root, skill path resolution, packaging, versioning, and the command/prompt surfaces. Detailed explanations for each of these topics are provided in the linked child pages.

## Integration Architecture

`diagram-design` functions as a native extension for LLMs, allowing them to generate high-fidelity diagrams directly from natural language prompts. This integration is facilitated by manifest files that define how the skill is discovered, versioned, and executed within each LLM environment. The system employs a "Progressive Disclosure" model, where `SKILL.md` acts as a high-level router, loading specific reference files (e.g., `references/type-architecture.md`) only when a diagram type has been selected, thereby minimizing the LLM's context window usage. For a deeper dive into this mechanism, refer to [Context Management & Dispatch](#6.3).

### Plugin Manifests

The repository contains several JSON manifests that dictate the plugin's behavior across different LLM platforms:

1.  **`.claude-plugin/plugin.json`**: Defines the skill's identity, version, and other metadata for Claude [ .claude-plugin/plugin.json:1-25 ]().
2.  **`.codex-plugin/plugin.json`**: Similar to Claude's, but includes a `skills` path and `interface` details such as `displayName`, `shortDescription`, `longDescription`, `defaultPrompt`, `brandColor`, and `logo` [ .codex-plugin/plugin.json:1-47 ]().
3.  **`.factory-plugin/plugin.json`**: The core manifest for Factory Droid, mirroring the structure of the Claude manifest [ .factory-plugin/plugin.json:1-25 ]().
4.  **`.agents/plugins/marketplace.json`**: A marketplace manifest used by some agents, specifying local source and policy details for the plugin [ scripts/test-plugin-package.py:85-100 ]().

These manifests ensure consistent identification and behavior across different host environments. For a comprehensive breakdown of each manifest's fields and semantics, see [Plugin Manifest Reference](#6.1).

### Plugin Skill Resolution

The following diagram illustrates how an LLM translates a natural language request into a diagram generation process, leveraging the plugin's manifest and skill structure.

```mermaid
graph TD
    User["User Prompt: 'Make an architecture diagram'"]
    
    subgraph "LLM Plugin Environment"
        ClaudeManifest[".claude-plugin/plugin.json"]
        CodexManifest[".codex-plugin/plugin.json"]
        FactoryManifest[".factory-plugin/plugin.json"]
        Marketplace["Marketplace Manifests"]
        SkillRouter["skills/diagram-design/SKILL.md"]
    end

    subgraph "Code Entity Space"
        RefArch["references/type-architecture.md"]
        RefFlow["references/type-flowchart.md"]
        StyleGuide["references/style-guide.md"]
        CommandsDir["commands/"]
        PromptsDir["prompts/"]
    end

    User --> ClaudeManifest
    User --> CodexManifest
    User --> FactoryManifest
    ClaudeManifest --> Marketplace
    CodexManifest --> Marketplace
    FactoryManifest --> Marketplace
    CodexManifest -->|skills path: ./skills/| SkillRouter
    SkillRouter -->|evaluates type| RefArch
    SkillRouter -->|evaluates type| RefFlow
    RefArch -.->|inherits tokens| StyleGuide
    SkillRouter --> CommandsDir
    SkillRouter --> PromptsDir
```
**Title: LLM Plugin Skill Resolution Flow**
**Sources:** [ .claude-plugin/plugin.json:1-25 ](), [ .codex-plugin/plugin.json:1-47 ](), [ .factory-plugin/plugin.json:1-25 ](), [ scripts/test-plugin-package.py:85-100 ](), [ skills/diagram-design/SKILL.md ](), [ references/type-architecture.md ](), [ references/type-flowchart.md ](), [ references/style-guide.md ](), [ commands/ ](), [ prompts/ ]()

## Installation Methods

`diagram-design` can be integrated with an LLM through two primary methods, each offering different levels of customization and update management.

| Method | Target Directory | Customization | Update Path |
| :--- | :--- | :--- | :--- |
| **Manual Clone/Symlink** | `~/.claude/skills/diagram-design` (or similar) | **High**: Edits to `references/style-guide.md` are persistent. | `git pull` |
| **Marketplace Install** | Plugin Cache (Managed by LLM) | **Low**: Edits are lost on plugin update. | `/plugin update` |

### Manual Installation (Recommended for Teams)
Manual installation involves cloning the repository directly into the LLM's skills directory. This method is preferred for users who need to modify `references/style-guide.md` to align with their brand, as these changes persist across updates. The `skills` directory is typically resolved relative to the plugin root [ .codex-plugin/plugin.json:25 ]().

### Marketplace Installation
For quick setup or evaluation, users can install the plugin via a marketplace. This approach is suitable for one-off use cases, but any local modifications are generally not preserved during plugin updates, as the installation is managed by the LLM platform.

**Sources:** [ .codex-plugin/plugin.json:25 ](), [ scripts/test-plugin-package.py:54-79 ]()

## Packaging & Version Management

Plugin versions are synchronized across all manifests to maintain consistency. The `scripts/bump-plugin-version.py` script is responsible for incrementing the `MAJOR.MINOR.PATCH` semantic version across `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`, and `.factory-plugin/plugin.json` [ scripts/bump-plugin-version.py:13-17 ](). The CI pipeline includes checks, specifically `scripts/verify-plugin-package.py`, to ensure that versions are synchronized and correctly incremented relative to the base branch [ scripts/verify-plugin-package.py:156-172 ](). This process adheres to ADR 0009, which dictates that versions are bumped on `main` after a merge, not within pull requests [ docs/adr/0009-versions-are-bumped-on-main-after-merge.md:10-11 ]().

```mermaid
graph TD
    Start["Start"]
    BumpScript["scripts/bump-plugin-version.py"]
    ClaudeManifest[".claude-plugin/plugin.json"]
    CodexManifest[".codex-plugin/plugin.json"]
    FactoryManifest[".factory-plugin/plugin.json"]
    SkillMetadata["skills/diagram-design/SKILL.md (metadata.version)"]
    VerifyScript["scripts/verify-plugin-package.py"]
    AutoBumpWorkflow[".github/workflows/auto-bump.yml"]
    CI["CI Pipeline"]
    
    Start --> AutoBumpWorkflow
    AutoBumpWorkflow --> BumpScript
    BumpScript -->|Reads current version| ClaudeManifest
    BumpScript -->|Reads current version| CodexManifest
    BumpScript -->|Reads current version| FactoryManifest
    BumpScript -->|Increments version (patch/minor/major)| ClaudeManifest
    BumpScript -->|Increments version (patch/minor/major)| CodexManifest
    BumpScript -->|Increments version (patch/minor/major)| FactoryManifest
    BumpScript -->|Updates MAJOR.MINOR| SkillMetadata
    
    AutoBumpWorkflow --> VerifyScript
    VerifyScript -->|Checks version sync & increment| ClaudeManifest
    VerifyScript -->|Checks version sync & increment| CodexManifest
    VerifyScript -->|Checks version sync & increment| FactoryManifest
    VerifyScript -->|Checks SKILL.md metadata sync| SkillMetadata
    VerifyScript -- "Pass/Fail" --> AutoBumpWorkflow
    AutoBumpWorkflow -- "Push Bump Commit" --> CI
```
**Title: Plugin Versioning Workflow**
**Sources:** [ scripts/bump-plugin-version.py:1-123 ](), [ scripts/verify-plugin-package.py:1-197 ](), [ .claude-plugin/plugin.json:4-4 ](), [ .codex-plugin/plugin.json:4-4 ](), [ .factory-plugin/plugin.json:4-4 ](), [ skills/diagram-design/SKILL.md ](), [ .github/workflows/auto-bump.yml:1-362 ](), [ docs/adr/0009-versions-are-bumped-on-main-after-merge.md:1-18 ]()

## Commands and Prompts Directory Structure

The plugin organizes its commands and prompt templates into dedicated directories. This structure allows LLMs to easily discover and execute specific actions or generate content based on predefined templates.

```mermaid
graph TD
    PluginRoot["diagram-design/ (Plugin Root)"]
    SkillsDir["skills/diagram-design/"]
    CommandsDir["commands/"]
    PromptsDir["prompts/"]
    
    PluginRoot --> SkillsDir
    SkillsDir --> CommandsDir
    SkillsDir --> PromptsDir
    
    CommandsDir --> ImportDrawio["import-drawio.md"]
    CommandsDir --> ImportMermaid["import-mermaid.md"]
    CommandsDir --> ImportExcalidraw["import-excalidraw.md"]
    CommandsDir --> ExportDiagram["export-diagram.md"]
    CommandsDir --> Profile["profile.md"]
    CommandsDir --> Doctor["doctor.md"]
    
    PromptsDir --> ClaudeCode["claude-code/"]
    PromptsDir --> Codex["codex/"]
    PromptsDir --> Pi["pi/"]
    
    ClaudeCode --> ClaudeCodePrompts["..."]
    Codex --> CodexPrompts["..."]
    Pi --> PiPrompts["..."]
```
**Title: Commands and Prompts Directory Structure**
**Sources:** [ commands/import-drawio.md ](), [ commands/import-mermaid.md ](), [ commands/import-excalidraw.md ](), [ commands/export-diagram.md ](), [ commands/profile.md ](), [ commands/doctor.md ](), [ prompts/claude-code/ ](), [ prompts/codex/ ](), [ prompts/pi/ ]()

## Child Pages

For more granular technical details on the manifest fields, the internal routing logic, and the command/prompt structures, see the following child pages:

### [Plugin Manifest Reference](#6.1)
Detailed reference for `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`, `.factory-plugin/plugin.json`, and `.agents/plugins/marketplace.json`. Covers all fields (name, description, version, homepage, repository, license, keywords, skills path, owner, brandColor, capabilities, defaultPrompts), how Claude/Codex resolves the skills directory, versioning with `bump-plugin-version.py`, and the marketplace vs. local install trade-offs.

### [Packaging & Version Management](#6.2)
Explains the packaging toolchain, including `scripts/build-openai-plugin-zip.py`, `verify-plugin-package.py`, `test-plugin-package.py`, `bump-plugin-version.py`, `plugin_version_history.py`, the auto-bump workflow, and ADR 0009 (versions bumped on main after merge).

### [Context Management & Dispatch](#6.3)
Explains how `SKILL.md` acts as the primary router to minimize token bloat. Details the style guide gate check, diagram type selection logic, lazy-loading of type-specific reference files, the semantic pattern router, the 40,000-byte cap (ADR 0004), the trigger-rich description requirement, and the progressive disclosure architecture that keeps only the needed `type-*.md` in the active LLM context.

### [Commands, Prompts & Doctor](#6.4)
Reference for the slash commands (`commands/`) and prompt templates (`prompts/`) for Claude Code, Codex, and Pi: `import-drawio`, `import-mermaid`, `import-excalidraw`, `export-diagram`, `profile`, and `doctor`. Covers the `doctor` diagnostic reference (`references/doctor.md`) and its verifiers.

---

