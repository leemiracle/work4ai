<!-- source: DeepWiki mcp.deepwiki.com · repo SimoneAvogadro/android-reverse-engineering-skill · page 2 Claude Code Plugin Integration · fetched 2026-11-16 -->

# Claude Code Plugin Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [plugins/android-reverse-engineering/.claude-plugin/plugin.json](plugins/android-reverse-engineering/.claude-plugin/plugin.json)

</details>



## Purpose and Scope

This document explains how the android-reverse-engineering-skill integrates with the Claude Code platform through a two-level registration system. It covers the marketplace registration mechanism (`.claude-plugin/marketplace.json`), the plugin manifest structure (`plugins/android-reverse-engineering/.claude-plugin/plugin.json`), and the discovery-to-execution flow that enables users to install and invoke the skill.

For details on the workflow orchestration logic that executes after plugin invocation, see [Five-Phase Workflow](#4). For user-facing command documentation, see [The /decompile Command](#3.1).

## Integration Architecture

The android-reverse-engineering-skill uses a two-tier registration architecture:

1. **Marketplace Level** - The root `.claude-plugin/marketplace.json` file declares the skill to the Claude Code marketplace, enabling discovery and indexing
2. **Plugin Level** - The nested `plugins/android-reverse-engineering/.claude-plugin/plugin.json` file defines the actual capabilities exposed by the plugin

This separation allows a single repository to host multiple plugins while providing centralized marketplace metadata. The marketplace file serves as the entry point for Claude Code's scanning and indexing systems, while the plugin manifest controls runtime behavior.

### Registration Flow Diagram

```mermaid
sequenceDiagram
    participant Repo as "GitHub Repository"
    participant Market as "Claude Code Marketplace"
    participant Runtime as "Claude Code Runtime"
    participant User as "End User"
    
    Note over Repo: Developer pushes manifest files
    Repo->>Market: "marketplace.json discovered"
    Market->>Market: "Validate against schema"
    Market->>Market: "Index keywords: android, reverse-engineering, apk, jadx, decompile, api-extraction"
    Market->>Market: "Register category: security"
    
    User->>Market: "Search 'decompile APK'"
    Market->>User: "Return android-reverse-engineering-skill"
    
    User->>Runtime: "Install plugin"
    Runtime->>Repo: "Fetch plugins/android-reverse-engineering/"
    Runtime->>Runtime: "Load plugin.json"
    Runtime->>Runtime: "Register /decompile command"
    Runtime->>Runtime: "Load skills from ./skills/"
    Runtime->>User: "Plugin ready"
    
    User->>Runtime: "/decompile app.apk"
    Runtime->>Runtime: "Execute SKILL.md workflow"
```

**Sources:**
- [.claude-plugin/marketplace.json:1-27]()
- [plugins/android-reverse-engineering/.claude-plugin/plugin.json:1-13]()

## Marketplace Registration (`marketplace.json`)

The `.claude-plugin/marketplace.json` file provides top-level metadata for marketplace discovery and indexing.

### Schema Validation

The marketplace manifest references the official Claude Code schema for validation:

```json
{
  "$schema": "https://anthropic.com/claude-code/marketplace.schema.json"
}
```

This ensures the file structure conforms to Claude Code's requirements and enables IDE-based validation during development.

**Sources:**
- [.claude-plugin/marketplace.json:2]()

### Skill Metadata

The marketplace file declares skill-level metadata:

| Field | Value | Purpose |
|-------|-------|---------|
| `name` | `"android-reverse-engineering-skill"` | Unique identifier for the skill collection |
| `description` | `"Claude Code plugins for Android reverse engineering"` | Human-readable skill summary |
| `owner.name` | `"Simone Avogadro"` | Skill author/maintainer |
| `metadata.version` | `"1.0.0"` | Skill collection version |

**Sources:**
- [.claude-plugin/marketplace.json:3-11]()

### Plugin Declaration

The marketplace file registers individual plugins through the `plugins` array. Each entry specifies:

| Field | Value | Purpose |
|-------|-------|---------|
| `name` | `"android-reverse-engineering"` | Plugin identifier |
| `source` | `"./plugins/android-reverse-engineering"` | Path to plugin directory containing `plugin.json` |
| `description` | `"Decompile Android APK/JAR/AAR with jadx, trace call flows through libraries, and document extracted APIs."` | Detailed capability description |
| `version` | `"1.0.0"` | Plugin version (semantic versioning) |
| `repository` | `"https://github.com/SimoneAvogadro/android-reverse-engineering-skill"` | Source code location |
| `license` | `"Apache-2.0"` | Open source license |
| `keywords` | `["android", "reverse-engineering", "apk", "jadx", "decompile", "api-extraction"]` | Search index terms |
| `category` | `"security"` | Marketplace categorization |

The `keywords` array enables users to discover the plugin through natural language searches. Terms like "android", "apk", and "decompile" match common reverse engineering queries.

The `category: "security"` classification places the plugin in the security tools section of the Claude Code marketplace, improving discoverability for users browsing by category.

**Sources:**
- [.claude-plugin/marketplace.json:12-26]()

## Plugin Manifest (`plugin.json`)

The `plugins/android-reverse-engineering/.claude-plugin/plugin.json` file defines the plugin's runtime capabilities.

### Plugin Identity

The manifest declares core plugin identity fields:

```json
{
  "name": "android-reverse-engineering",
  "version": "1.0.0",
  "description": "Decompile Android APK/JAR/AAR with jadx, trace call flows through libraries, and document extracted APIs.",
  "author": {
    "name": "Simone Avogadro"
  },
  "repository": "https://github.com/SimoneAvogadro/android-reverse-engineering-skill",
  "license": "Apache-2.0",
  "keywords": ["android", "reverse-engineering", "apk", "jadx", "decompile", "api-extraction"]
}
```

These fields mirror the marketplace declaration but apply specifically to this plugin instance. The `name` field must match the `name` specified in the marketplace's `plugins` array entry.

**Sources:**
- [plugins/android-reverse-engineering/.claude-plugin/plugin.json:2-10]()

### Capability Declaration

The plugin exposes two types of capabilities through directory references:

```json
{
  "skills": "./skills/",
  "commands": "./commands/"
}
```

| Field | Path | Contents |
|-------|------|----------|
| `skills` | `./skills/` | Directory containing `SKILL.md` workflow definitions |
| `commands` | `./commands/` | Directory containing `decompile.md` command definitions |

The Claude Code runtime scans these directories at plugin load time to register available commands and skills.

**Sources:**
- [plugins/android-reverse-engineering/.claude-plugin/plugin.json:11-12]()

## Directory Structure and File Relationships

```mermaid
graph TB
    subgraph "Repository Root"
        MarketJSON["'.claude-plugin/marketplace.json'<br/>Marketplace registration"]
    end
    
    subgraph "Plugin Directory: plugins/android-reverse-engineering/"
        PluginJSON["'.claude-plugin/plugin.json'<br/>Plugin manifest"]
        
        subgraph "Commands Directory: ./commands/"
            DecompileCmd["decompile.md<br/>Slash command definition"]
        end
        
        subgraph "Skills Directory: ./skills/android-reverse-engineering/"
            SkillMD["SKILL.md<br/>5-phase workflow"]
            
            subgraph "Scripts: ./scripts/"
                CheckDeps["check-deps.sh"]
                InstallDep["install-dep.sh"]
                DecompileSh["decompile.sh"]
                FindAPI["find-api-calls.sh"]
            end
            
            subgraph "References: ./references/"
                SetupGuide["setup-guide.md"]
                JADXUsage["jadx-usage.md"]
                FernUsage["fernflower-usage.md"]
                APIPatterns["api-extraction-patterns.md"]
                CallFlow["call-flow-analysis.md"]
            end
        end
    end
    
    MarketJSON -->|"declares plugin at"| PluginJSON
    PluginJSON -->|"skills: './skills/'"| SkillMD
    PluginJSON -->|"commands: './commands/'"| DecompileCmd
    
    DecompileCmd -.->|"invokes"| SkillMD
    SkillMD -->|"executes"| CheckDeps
    SkillMD -->|"executes"| InstallDep
    SkillMD -->|"executes"| DecompileSh
    SkillMD -->|"executes"| FindAPI
    
    SkillMD -.->|"references"| SetupGuide
    SkillMD -.->|"references"| JADXUsage
    SkillMD -.->|"references"| FernUsage
    SkillMD -.->|"references"| APIPatterns
    SkillMD -.->|"references"| CallFlow
```

**Sources:**
- [.claude-plugin/marketplace.json:12-26]()
- [plugins/android-reverse-engineering/.claude-plugin/plugin.json:1-13]()

## Discovery and Loading Sequence

```mermaid
stateDiagram-v2
    [*] --> MarketplaceScan: "Marketplace scans repository"
    
    state "Marketplace Indexing" as Indexing {
        MarketplaceScan --> ValidateSchema: "Find marketplace.json"
        ValidateSchema --> ExtractMetadata: "Schema validation passes"
        ExtractMetadata --> IndexKeywords: "Extract name, description, version"
        IndexKeywords --> RegisterCategory: "Index: android, reverse-engineering, apk, jadx, decompile, api-extraction"
        RegisterCategory --> PublishListing: "Register category: security"
    }
    
    PublishListing --> SearchableState: "Skill appears in marketplace"
    
    state "User Discovery" as Discovery {
        SearchableState --> UserSearch: "User searches 'decompile APK'"
        UserSearch --> MatchKeywords: "Keyword match"
        MatchKeywords --> DisplayResult: "Return listing"
    }
    
    DisplayResult --> UserInstall: "User clicks install"
    
    state "Runtime Loading" as Loading {
        UserInstall --> FetchPlugin: "Download plugin directory"
        FetchPlugin --> ParsePluginJSON: "Read plugin.json"
        ParsePluginJSON --> LoadCommands: "Scan ./commands/ directory"
        LoadCommands --> RegisterSlashCommand: "Register /decompile"
        RegisterSlashCommand --> LoadSkills: "Scan ./skills/ directory"
        LoadSkills --> LoadSKILLMD: "Load SKILL.md workflow"
    }
    
    LoadSKILLMD --> PluginReady: "Plugin registered"
    PluginReady --> [*]: "Ready for invocation"
```

**Sources:**
- [.claude-plugin/marketplace.json:1-27]()
- [plugins/android-reverse-engineering/.claude-plugin/plugin.json:1-13]()

## Keyword Optimization for Discovery

The `keywords` array in both manifest files is critical for user discovery. The android-reverse-engineering-skill uses six strategically chosen terms:

| Keyword | Search Intent | Matches User Query |
|---------|---------------|-------------------|
| `android` | Platform identification | "android app analysis", "android decompiler" |
| `reverse-engineering` | Primary domain | "reverse engineering tools", "reverse engineer APK" |
| `apk` | File format | "apk decompiler", "analyze apk" |
| `jadx` | Tool name | "jadx integration", "use jadx" |
| `decompile` | Core action | "decompile android app", "decompile to java" |
| `api-extraction` | Specific capability | "extract api endpoints", "find api calls" |

This keyword strategy balances broad terms (android, reverse-engineering) with specific technical terms (jadx, api-extraction) to capture both novice users and domain experts.

**Sources:**
- [.claude-plugin/marketplace.json:23]()
- [plugins/android-reverse-engineering/.claude-plugin/plugin.json:10]()

## Versioning and Updates

Both manifest files declare version numbers:

- **Marketplace version** (`metadata.version: "1.0.0"`): Represents the entire skill collection version
- **Plugin version** (`version: "1.0.0"`): Represents this specific plugin version

The two-level versioning enables:
1. Independent versioning of individual plugins within a multi-plugin repository
2. Collection-level version tracking for coordinated releases
3. Semantic versioning for dependency management

When the marketplace scanner detects a version change, it re-indexes the plugin, updating the marketplace listing and notifying users with installed versions of available updates.

**Sources:**
- [.claude-plugin/marketplace.json:10,17]()
- [plugins/android-reverse-engineering/.claude-plugin/plugin.json:3]()

## Multi-Plugin Extensibility

The marketplace manifest's `plugins` array structure supports multiple plugins in a single repository:

```json
{
  "plugins": [
    {
      "name": "android-reverse-engineering",
      "source": "./plugins/android-reverse-engineering",
      ...
    }
    // Additional plugins can be added here
  ]
}
```

This architecture enables future expansion, such as adding specialized plugins for:
- iOS reverse engineering
- Web application analysis  
- Binary analysis tools

Each plugin maintains its own `plugin.json` manifest in its `source` directory, ensuring isolated capability declarations and independent versioning.

**Sources:**
- [.claude-plugin/marketplace.json:12-26]()

## License and Repository Metadata

Both manifests declare the Apache 2.0 license and repository URL:

```json
{
  "repository": "https://github.com/SimoneAvogadro/android-reverse-engineering-skill",
  "license": "Apache-2.0"
}
```

The `repository` field enables:
- One-click navigation to source code from the marketplace
- Automatic linking of issues and pull requests
- Version control system integration

The `license` field ensures users understand usage rights and obligations before installation. Apache 2.0 permits commercial use, modification, and distribution while providing patent protection and requiring license preservation.

**Sources:**
- [.claude-plugin/marketplace.json:21-22]()
- [plugins/android-reverse-engineering/.claude-plugin/plugin.json:8-9]()

## File Path Resolution

The Claude Code runtime resolves capability paths relative to the plugin directory:

```mermaid
graph LR
    Runtime["Claude Code Runtime"] -->|"Reads"| PluginJSON["plugin.json"]
    
    PluginJSON -->|"skills: './skills/'"| SkillsDir["plugins/android-reverse-engineering/skills/"]
    PluginJSON -->|"commands: './commands/'"| CommandsDir["plugins/android-reverse-engineering/commands/"]
    
    SkillsDir -->|"Contains"| SkillSubdir["android-reverse-engineering/"]
    SkillSubdir -->|"Contains"| SKILLMD["SKILL.md"]
    
    CommandsDir -->|"Contains"| DecompileMD["decompile.md"]
    
    SKILLMD -.->|"References scripts at"| ScriptsPath["./scripts/"]
    SKILLMD -.->|"References docs at"| RefsPath["./references/"]
    
    ScriptsPath -->|"Relative to SKILL.md"| ScriptFiles["check-deps.sh<br/>install-dep.sh<br/>decompile.sh<br/>find-api-calls.sh"]
    
    RefsPath -->|"Relative to SKILL.md"| RefFiles["setup-guide.md<br/>jadx-usage.md<br/>fernflower-usage.md<br/>api-extraction-patterns.md<br/>call-flow-analysis.md"]
```

All paths in `plugin.json` use forward slashes and are relative to the plugin directory root (`plugins/android-reverse-engineering/`), ensuring cross-platform compatibility.

**Sources:**
- [plugins/android-reverse-engineering/.claude-plugin/plugin.json:11-12]()

---

