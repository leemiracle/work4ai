<!-- source: DeepWiki mcp.deepwiki.com · repo wshobson/agents · page 11 Repository Configuration · fetched 2026-11-19 -->

# Repository Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [plugins/conductor/.claude-plugin/plugin.json](plugins/conductor/.claude-plugin/plugin.json)
- [plugins/conductor/README.md](plugins/conductor/README.md)
- [plugins/conductor/commands/implement.md](plugins/conductor/commands/implement.md)
- [plugins/conductor/commands/manage.md](plugins/conductor/commands/manage.md)
- [plugins/conductor/commands/new-track.md](plugins/conductor/commands/new-track.md)
- [plugins/conductor/commands/revert.md](plugins/conductor/commands/revert.md)
- [plugins/conductor/commands/setup.md](plugins/conductor/commands/setup.md)
- [plugins/conductor/commands/status.md](plugins/conductor/commands/status.md)
- [plugins/conductor/templates/tracks.md](plugins/conductor/templates/tracks.md)
- [tools/requirements.txt](tools/requirements.txt)
- [tools/yt-design-extractor.py](tools/yt-design-extractor.py)

</details>



This document provides a technical reference for the repository structure, configuration files, development setup, and the **Conductor** context-driven development plugin. The repository implements a hierarchical plugin architecture with 72 plugins containing 112 agents, 146 skills, 79 tools, and 16 multi-agent orchestrators.

For information about installing and using plugins, see [Installation & Plugin Management](#3.1). For details on development utilities, see [Development Tools & Makefile](#11.2).

## Repository Structure Overview

The repository is organized as a plugin marketplace with a central registry and hierarchical plugin directories. Each plugin contains specialized agents, skills, and commands.

### High-Level Directory Structure

```mermaid
graph TD
    subgraph "Repository Root"
        MJ["marketplace.json<br/>Central Plugin Registry"]
        PluginsDir["plugins/<br/>72 Plugin Directories"]
        ToolsDir["tools/<br/>Development Utilities"]
        Make["Makefile<br/>Build & Setup Targets"]
    end
    
    subgraph "Plugin Directory: Conductor"
        Cond["plugins/conductor/"]
        CondMeta[".claude-plugin/plugin.json"]
        CondCmds["commands/<br/>setup, implement, etc."]
        CondSkills["skills/<br/>context-driven-development"]
    end
    
    subgraph "Development Tools"
        YT["tools/yt-design-extractor.py<br/>Design Reference Tool"]
        Reqs["tools/requirements.txt<br/>Python Dependencies"]
    end
    
    MJ -.->|"Registers"| PluginsDir
    PluginsDir --> Cond
    Cond --> CondMeta
    Cond --> CondCmds
    Cond --> CondSkills
    ToolsDir --> YT
    ToolsDir --> Reqs
    Make --> ToolsDir
```

**Sources:** [plugins/conductor/.claude-plugin/plugin.json:1-10](), [Makefile:1-36](), [tools/yt-design-extractor.py:1-31]()

## Conductor: Context-Driven Development

The **Conductor** plugin transforms Claude Code into a project management tool by enforcing a structured workflow: **Context → Spec & Plan → Implement** [plugins/conductor/README.md:1-4](). It treats project context as a managed artifact alongside code to establish a persistent, project-aware foundation for AI interactions [plugins/conductor/README.md:5-7]().

### Core Workflow Artifacts
When initialized via `/conductor:setup`, the plugin generates a `conductor/` directory to store project intelligence [plugins/conductor/README.md:28-34]():

| Artifact | Purpose | File Path |
| :--- | :--- | :--- |
| **Product Vision** | Defines "What" and "Why" (goals, users) | `conductor/product.md` |
| **Tech Stack** | Documents "With What" (languages, deps) | `conductor/tech-stack.md` |
| **Workflow** | Defines "How" (TDD, commit strategy) | `conductor/workflow.md` |
| **Track Registry** | Master list of all work units | `conductor/tracks.md` |
| **Track Assets** | Specific `spec.md` and `plan.md` per feature | `conductor/tracks/<id>/` |

For a deep dive into the command lifecycle and TDD enforcement, see [Conductor Plugin & Context-Driven Development](#11.1).

**Sources:** [plugins/conductor/README.md:35-54](), [plugins/conductor/templates/tracks.md:1-63]()

## Development Tools & Makefile

The repository includes a `Makefile` and a `tools/` directory to assist contributors in setting up their environment and extracting design context from external sources.

### Makefile Targets
The `Makefile` provides entry points for installing dependencies and running the `yt-design-extractor` utility [Makefile:10-27]().

```mermaid
graph LR
    subgraph "Setup Targets"
        Inst["make install<br/>Python deps"]
        OCR["make install-ocr<br/>System tools"]
        Deps["make deps<br/>Check environment"]
    end
    
    subgraph "Execution Targets"
        Run["make run<br/>Basic extraction"]
        Full["make run-full<br/>OCR + Colors + Scene"]
        Trans["make run-transcript<br/>Transcript + metadata only"]
    end
    
    Inst --> Run
    OCR --> Full
```

**Sources:** [Makefile:10-36]()

### YouTube Design Extractor
The `tools/yt-design-extractor.py` script allows developers to extract transcripts and keyframes from YouTube videos to produce structured markdown reference documents for agents [tools/yt-design-extractor.py:1-6](). It supports:
*   **OCR Engines**: Tesseract (default) or EasyOCR for stylized text [tools/yt-design-extractor.py:22-27]().
*   **Visual Analysis**: Color palette extraction via `ColorThief` [tools/yt-design-extractor.py:29-30]().
*   **Scene Detection**: Keyframe extraction at specific intervals [tools/yt-design-extractor.py:195-198]().

For detailed usage instructions and dependency requirements, see [Development Tools & Makefile](#11.2).

**Sources:** [Makefile:10-36](), [tools/yt-design-extractor.py:1-31](), [tools/requirements.txt:1-20]()

## Git & Repository Configuration

### Excluded Files (`.gitignore`)
The repository excludes local installation artifacts and environment-specific files to maintain a clean source.

*   **`.claude/`**: Local plugin installations and user-specific configurations.
*   **`yt-extract-*`**: Temporary directories created during design extraction [Makefile:119]().
*   **`venv/` / `.venv/`**: Python virtual environments for tool execution.

### Plugin Metadata (`plugin.json`)
Each plugin in the marketplace includes a `.claude-plugin/plugin.json` file defining its identity and versioning [plugins/conductor/.claude-plugin/plugin.json:1-10]().

```json
{
  "name": "conductor",
  "version": "1.2.1",
  "description": "Context-Driven Development plugin...",
  "author": { "name": "Seth Hobson" },
  "license": "Apache-2.0"
}
```

**Sources:** [plugins/conductor/.claude-plugin/plugin.json:1-10]()

---

