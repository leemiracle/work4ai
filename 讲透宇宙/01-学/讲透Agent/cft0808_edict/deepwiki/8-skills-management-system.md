<!-- source: DeepWiki mcp.deepwiki.com · repo cft0808/edict · page 8 Skills Management System · fetched 2026-11-13 -->

# Skills Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/remote-skills-guide.md](docs/remote-skills-guide.md)
- [docs/remote-skills-quickstart.md](docs/remote-skills-quickstart.md)
- [scripts/skill_manager.py](scripts/skill_manager.py)
- [scripts/sync_agent_config.py](scripts/sync_agent_config.py)
- [scripts/sync_officials_stats.py](scripts/sync_officials_stats.py)
- [tests/test_skill_manager.py](tests/test_skill_manager.py)

</details>



The Skills Management System provides the infrastructure for extending agent capabilities through modular, reusable skill definitions. It supports both local skill creation and remote skill installation from URLs or the official Skills Hub. The system includes CLI tools, REST API endpoints, and automatic validation to ensure skill integrity.

For details on the `SKILL.md` format and workspace discovery mechanism, see [Skills Architecture](#8.1). For information about the official Skills Hub and remote installation workflows, see [Remote Skills and Official Hub](#8.2).

---

## Purpose and Scope

The Skills Management System enables:

- **Local Skill Creation**: Generate new skills with standardized templates via dashboard or API.
- **Remote Skill Installation**: Download and install skills from HTTPS URLs or local file paths [docs/remote-skills-guide.md:7-10]().
- **Version Management**: Track skill sources, checksums, and update history [scripts/skill_manager.py:102-112]().
- **Security Validation**: Path traversal protection, URL validation, and content verification [scripts/skill_manager.py:75-77]().
- **Hub Integration**: Access to a curated list of skills with automatic discovery [scripts/skill_manager.py:17]().

This system operates at the workspace level, with skills stored in `~/.openclaw/workspace-<agent_id>/skills/<skill_name>/SKILL.md` [scripts/skill_manager.py:80-82]().

---

## Skill Storage Architecture

Skills are stored in agent-specific workspaces. Each skill is a self-contained directory containing the definition and metadata.

### Workspace Directory Structure

```
~/.openclaw/
└── workspace-<agent_id>/
    └── skills/
        ├── <skill_name>/
        │   ├── SKILL.md          # Skill definition with YAML frontmatter
        │   └── .source.json      # Remote skill metadata (generated for remote skills)
        └── <another_skill>/
            └── SKILL.md
```

**Sources**: [scripts/skill_manager.py:80-82](), [docs/remote-skills-guide.md:316-327]()

---

## Skill Types and Metadata

### Local Skills
Local skills are created manually or via the dashboard. They follow a standardized Markdown structure with YAML frontmatter [docs/remote-skills-guide.md:215-244]().

### Remote Skills
Remote skills are downloaded from external sources. The system creates a `.source.json` file to track the origin and integrity of the skill [scripts/skill_manager.py:111-112]().

**Metadata Schema** ([docs/remote-skills-guide.md:331-343]()):

| Field | Type | Description |
|-------|------|-------------|
| `skillName` | string | Skill identifier |
| `sourceUrl` | string | Origin URL (HTTPS or file://) |
| `description` | string | Human-readable description |
| `addedAt` | ISO 8601 | Installation timestamp |
| `lastUpdated` | ISO 8601 | Last update timestamp |
| `checksum` | string | SHA256 hash (first 16 chars) |
| `status` | string | `valid` or `not-found` |

**Sources**: [scripts/skill_manager.py:102-112](), [docs/remote-skills-guide.md:331-343]()

---

## Skill Lifecycle State Machine

```mermaid
stateDiagram-v2
    [*] --> NotInstalled: "Initial state"
    
    NotInstalled --> LocalCreated: "Manual creation"
    NotInstalled --> RemoteDownloaded: "skill_manager.py add-remote"
    NotInstalled --> HubImported: "skill_manager.py import-official-hub"
    
    state RemoteDownloaded {
        [*] --> URLValidation: "scripts/skill_manager.py:75"
        URLValidation --> ContentDownload: "_download_file()"
        ContentDownload --> ChecksumCompute: "_compute_checksum()"
        ChecksumCompute --> MetadataSaved: "Write .source.json"
        MetadataSaved --> [*]
    }
    
    LocalCreated --> Active: "sync_agent_config.py scan"
    RemoteDownloaded --> Active: "sync_agent_config.py scan"
    HubImported --> Active: "sync_agent_config.py scan"
    
    Active --> Updated: "skill_manager.py update-remote"
    Updated --> Active: "Checksum verification"
    
    Active --> Removed: "skill_manager.py remove-remote"
    Removed --> [*]
```

**Sources**: [scripts/skill_manager.py:73-117](), [scripts/sync_agent_config.py:60-81]()

---

## CLI Interface: skill_manager.py

The `skill_manager.py` tool is the primary interface for managing skills outside of the manual file system operations.

### Command Reference

| Command | Function | Description |
|---------|----------|-------------|
| `add-remote` | `add_remote()` | Download and install a skill from a URL [scripts/skill_manager.py:73]() |
| `list-remote` | `list_remote()` | List all installed skills that have a source URL [scripts/skill_manager.py:120]() |
| `update-remote` | `update_remote()` | Re-download a skill to get the latest version [scripts/skill_manager.py:171]() |
| `remove-remote` | `remove_remote()` | Delete a skill and its metadata from the workspace [scripts/skill_manager.py:198]() |
| `import-official-hub` | `import_official_hub()` | Batch import recommended skills from the Hub [scripts/skill_manager.py:17]() |

### Usage Examples

**Add Single Remote Skill**:
```bash
python3 scripts/skill_manager.py add-remote --agent menxia --name mmx_cli \
  --source https://raw.githubusercontent.com/MiniMax-AI/cli/main/skill/SKILL.md \
  --description "MiniMax CLI Skill"
```

**Sources**: [scripts/skill_manager.py:7-18](), [docs/remote-skills-quickstart.md:17-21]()

---

## Security and Validation

### Input Sanitization
The system uses `safe_name()` to validate `agent_id` and `skill_name`, preventing path traversal or shell injection [scripts/skill_manager.py:75]().

### URL and Content Validation
- **HTTPS Enforcement**: Downloads are performed via `urllib.request` with specific User-Agents [scripts/skill_manager.py:39]().
- **Size Limits**: Downloads are capped at 10MB to prevent memory exhaustion [scripts/skill_manager.py:41]().
- **Integrity**: SHA256 checksums are calculated for every downloaded skill to detect corruption or unauthorized changes [scripts/skill_manager.py:67-70]().

**Sources**: [scripts/skill_manager.py:34-70]()

---

## Skill Discovery and Synchronization

Skills are discovered by the `sync_agent_config.py` script, which scans agent workspaces and updates the global configuration.

### Discovery Flow

```mermaid
graph LR
    subgraph "Workspace Space"
        WS["workspace-{agent_id}/skills/"]
        SKILL["SKILL.md"]
    end
    
    subgraph "Code Entity Space"
        SYNC["scripts/sync_agent_config.py"]
        GET_SKILLS["get_skills() function"]
        DATA["data/agent_config.json"]
    end
    
    WS --> GET_SKILLS
    SKILL --> GET_SKILLS
    GET_SKILLS --> SYNC
    SYNC --> DATA
```

**Discovery Logic**:
1. `get_skills(workspace)` scans the `skills` subdirectory [scripts/sync_agent_config.py:60-61]().
2. It iterates through directories and looks for `SKILL.md` [scripts/sync_agent_config.py:65-67]().
3. It extracts the first non-comment line as a short description [scripts/sync_agent_config.py:71-75]().
4. The metadata is then aggregated into the global agent configuration [scripts/sync_agent_config.py:155]().

**Sources**: [scripts/sync_agent_config.py:60-81](), [scripts/sync_agent_config.py:147-156]()

---

## Official Skills Hub Integration

The system includes a curated list of recommended skills. If the official `openclaw-ai/skills-hub` is unavailable, it defaults to specific verified skills like `mmx_cli` [tests/test_skill_manager.py:27-37]().

### Hub Resolution Logic

```mermaid
graph TD
    subgraph "Natural Language Space"
        USER["User requests 'import-official-hub'"]
    end

    subgraph "Code Entity Space"
        MGR["scripts/skill_manager.py"]
        ENV["OPENCLAW_SKILLS_HUB_BASE (Env Var)"]
        DEFAULT["OFFICIAL_SKILLS_HUB (Dict)"]
        DL["_download_file()"]
    end

    USER --> MGR
    MGR --> ENV
    ENV -- "If missing" --> DEFAULT
    DEFAULT -- "Resolves to" --> DL
```

- **Custom Hubs**: Users can define their own hub via the `OPENCLAW_SKILLS_HUB_BASE` environment variable [tests/test_skill_manager.py:15]().
- **Recommended Agents**: Skills are automatically mapped to specific agents (e.g., `mmx_cli` is mapped to `menxia` and `shangshu`) [tests/test_skill_manager.py:72-88]().

**Sources**: [scripts/skill_manager.py:221-222](), [tests/test_skill_manager.py:39-58](), [tests/test_skill_manager.py:72-88]()

---

## Summary

The Skills Management System provides a robust way to extend agent capabilities:
- **Automation**: `skill_manager.py` handles the lifecycle of remote skills.
- **Integrity**: Checksums and source tracking ensure skills remain valid.
- **Discovery**: `sync_agent_config.py` bridges the gap between the file system and the agent runtime.

For detailed technical specifications, refer to [Skills Architecture](#8.1) and [Remote Skills and Official Hub](#8.2).

---

