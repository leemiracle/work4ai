<!-- source: DeepWiki mcp.deepwiki.com · repo obsidianmd/obsidian-skills · page 2 Plugin Packaging and Manifests · fetched 2026-12-07 -->

# Plugin Packaging and Manifests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [plugins/obsidian/plugin.json](plugins/obsidian/plugin.json)

</details>



## Purpose and Scope

This page provides a high-level overview of the manifest-per-host architecture utilized in `plugins/obsidian` and the repository-root marketplace registries. The repository structures metadata to support multiple distinct agent ecosystems simultaneously through centralized marketplace definitions and per-host plugin manifests. 

For detailed breakdowns of schema structures, required fields, and host-specific extensions, see the child pages:
- [Marketplace Manifests](#2.1)
- [Per-Host Plugin Manifests](#2.2)

---

## Architecture Overview

The packaging system decouples repository distribution from host-specific execution requirements. At the root of the repository, marketplace manifests aggregate available plugins and point to their relative paths [`.claude-plugin/marketplace.json:1-17`](). Inside the plugin directory, `plugins/obsidian/plugin.json` defines the core Agent Plugins specification alongside vendor-specific extensions like `com.openai` [plugins/obsidian/plugin.json:1-64]().

```mermaid
graph TD
    Root[""Repository Root""] --> ClaudeMarketplace[".claude-plugin/marketplace.json"]
    Root --> CursorMarketplace[".cursor-plugin/marketplace.json"]
    Root --> AgentsMarketplace[".agents/plugins/marketplace.json"]
    
    ClaudeMarketplace --> PluginDir[""plugins/obsidian/""]
    CursorMarketplace --> PluginDir
    AgentsMarketplace --> PluginDir
    
    PluginDir --> CoreManifest[""plugins/obsidian/plugin.json""]
    CoreManifest --> OpenAIExtension[""extensions.com.openai""]
    CoreManifest --> AgentSchema[""$schema: agent-plugins.org""]

    subgraph "Natural Language Space"
        A[""Marketplace Registries""]
        B[""Core Plugin Definition""]
        C[""OpenAI Host Extension""]
    end

    subgraph "Code Entity Space"
        ClaudeMarketplace
        CoreManifest
        OpenAIExtension
    end
```

**Sources:**
- `.claude-plugin/marketplace.json:1-17`
- `plugins/obsidian/plugin.json:1-64`

---

## Marketplace Registries

Marketplace manifests situated at the root of the repository act as top-level registries for various agent runners. They declare repository ownership, description, and an array of available plugins with their respective local source directories and current semantic versioning [`.claude-plugin/marketplace.json:1-17`]().

For detailed schema fields, validation rules, and multi-host registry layouts, see [Marketplace Manifests](#2.1).

**Sources:**
- `.claude-plugin/marketplace.json:1-17`

---

## Per-Host Plugin Manifests and Extensions

Inside the plugin directory, `plugins/obsidian/plugin.json` provides the primary metadata conforming to the Agent Plugins schema [plugins/obsidian/plugin.json:1-2](). It defines baseline parameters such as `name`, `version`, `description`, `author`, `repository`, `license`, and `keywords` [plugins/obsidian/plugin.json:3-20](). 

Host-specific capabilities are injected via the `extensions` dictionary [plugins/obsidian/plugin.json:21-63](). For instance, the `com.openai` extension configures local execution flags (`requires_local_executor`), UI presentation layers (`interface`), review prompts (`review`), and release update notes (`publication`) [plugins/obsidian/plugin.json:22-61]().

```mermaid
graph TD
    PluginJson[""plugins/obsidian/plugin.json""] --> Schema[""scalar: $schema""]
    PluginJson --> Meta[""scalar: name, version, license""]
    PluginJson --> Ext[""object: extensions""]
    
    Ext --> OpenAI[""object: com.openai""]
    OpenAI --> Exec[""boolean: requires_local_executor""]
    OpenAI --> Interface[""object: interface (displayName, logo, brandColor)""]
    OpenAI --> Review[""object: review (prompts)""]
    OpenAI --> Pub[""object: publication (release_notes)""]

    subgraph "Natural Language Space"
        D[""Agent Plugin Schema Root""]
        E[""OpenAI Extensions""]
        F[""UI and Execution Metadata""]
    end

    subgraph "Code Entity Space"
        PluginJson
        OpenAI
        Exec
    end
```

For complete implementation details regarding `plugins/obsidian/plugin.json`, `.claude-plugin`, `.cursor-plugin`, `.antigravity-plugin`, `gemini-extension.json`, asset bundles, and licensing requirements, see [Per-Host Plugin Manifests](#2.2).

**Sources:**
- `plugins/obsidian/plugin.json:1-64`

---

