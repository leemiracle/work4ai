<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/skills · page 7 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agents.ts](src/agents.ts)
- [src/installer.ts](src/installer.ts)
- [src/types.ts](src/types.ts)
- [tests/eve-agent.test.ts](tests/eve-agent.test.ts)
- [tests/installer-copy.test.ts](tests/installer-copy.test.ts)
- [tests/installer-symlink.test.ts](tests/installer-symlink.test.ts)

</details>



This page defines codebase-specific terminology, jargon, and technical abbreviations used within the `skills` CLI project. It serves as a reference for onboarding engineers to understand the internal mental model and data structures of the system.

## Core Domain Terms

### Skill
The primary unit of the ecosystem. A "skill" is a directory containing a `SKILL.md` file with specific YAML frontmatter (name and description).
*   **Implementation**: Represented by the `Skill` interface [src/types.ts:82-91]().
*   **Discovery**: Found via the `discoverSkills` function which scans directories and handles plugin manifests [src/skills.ts:175-179]().
*   **Validation**: Skills must have a valid name and description in their frontmatter to be parsed [src/skills.ts:97-103]().
*   **Internal Skills**: Skills marked as `internal: true` in metadata are hidden by default unless `INSTALL_INTERNAL_SKILLS=1` is set or explicitly requested [src/skills.ts:58-61](), [src/skills.ts:114-121]().

### Agent
An external AI tool (e.g., Claude Code, Cursor, OpenCode) that consumes skills. The CLI manages the delivery of skill files into directories where these agents can find them.
*   **AgentType**: A union type of all supported agent identifiers [src/types.ts:1-80]().
*   **AgentConfig**: Configuration defining how to detect an agent and where its skill directories reside [src/types.ts:93-106]().
*   **Detection**: Agents are identified on the system via `detectInstalled` functions that check for specific configuration directories or binaries [src/agents.ts:80-202]().

### Universal Agent
A category of agents that share a common, standardized directory structure rather than using unique, hidden folders for every individual tool.
*   **Canonical Path**: Universal agents default to using the canonical directory (e.g., `.agents/skills`) [src/installer.ts:157-159]().
*   **Logic**: Managed via `isUniversalAgent` in `src/agents.ts` to prevent redundant symlinking and double-listing of skills [src/installer.ts:24-24]().

### Canonical Skills Directory
The "Source of Truth" directory where skills are stored or symlinked from.
*   **Project**: `./.agents/skills/` [src/installer.ts:128-131]().
*   **Global**: `~/.agents/skills/` [src/installer.ts:128-131]().

## Technical Concepts

### Installation Modes
The CLI supports two ways of placing skills into agent directories:
1.  **Symlink**: Creates a symbolic link from the agent's specific directory to the **Canonical Skills Directory**. This allows for single-source updates [src/installer.ts:33-33]().
2.  **Copy**: Physically copies the skill files. Used when symlinks aren't supported or when specifically requested via `--copy` [src/installer.ts:33-33]().

### Source Types
The system parses various input strings into a `ParsedSource` object [src/types.ts:108-116]().
*   **GitHub/GitLab**: Remote git repositories [src/types.ts:109-109]().
*   **Local**: Filesystem paths [src/types.ts:109-109]().
*   **Well-Known**: Skills hosted at RFC 8615 well-known endpoints [src/types.ts:109-109]().
*   **Download**: Direct artifact downloads [src/types.ts:109-109]().

### Skill Lock File
A JSON file used to track installed skills, their versions (hashes), and metadata.
*   **Global Lock**: `.skill-lock.json` tracks global installations and update hashes [src/skill-lock.ts:67-73]().
*   **Local Lock**: `skills-lock.json` tracks project-level dependencies [src/skills.ts:183-183]().
*   **Folder Hash**: Uses a `skillFolderHash` (GitHub Tree SHA) to detect changes in remote skills without full clones [src/skill-lock.ts:24-29]().

### Blob Fast-Path
A performance optimization for GitHub-based skills that avoids full `git clone` operations by using the GitHub Trees API and a specialized download API.
*   **Implementation**: Managed in `src/blob.ts`.
*   **BlobSkill**: A specialized skill type carrying file contents in memory [src/blob.ts:37-44]().
*   **Allowed Repos**: A whitelist of repositories permitted to use the blob fast-path [src/blob.ts:51-56]().

### XDG Compliance
The CLI follows the XDG Base Directory Specification for config and state.
*   **Implementation**: Uses `xdgConfig` for global configuration paths [src/agents.ts:4-9]().
*   **Lock File**: Can use `$XDG_STATE_HOME/skills/.skill-lock.json` if available [src/skill-lock.ts:67-73]().

### Eve Subagents
A feature specific to the `eve` agent, allowing skills to be installed into sub-directories within the `agent/subagents/<name>/skills` structure. This enables more granular skill management for different sub-agents within Eve.
*   **Detection**: `getEveSubagents` discovers subagent directories [src/agents.ts:26-26](), [tests/eve-agent.test.ts:123-136]().
*   **Path Resolution**: `getEveSubagentSkillsDir` resolves the specific skills directory for a given subagent, sanitizing the name to prevent path traversal [src/installer.ts:137-141](), [tests/eve-agent.test.ts:147-151](), [tests/eve-agent.test.ts:156-161]().
*   **Installation**: Skills can be installed directly into a subagent's skills directory using the `eveSubagent` option in `installSkillForAgent` [src/installer.ts:39-40](), [tests/eve-agent.test.ts:163-186]().

## Architecture Diagrams

### From Natural Language to Code Entities
This diagram illustrates how user concepts (like "Installing a GitHub skill") map to specific code functions and types.

**Skill Installation Data Flow**
```mermaid
graph TD
    User["User Input: 'npx skills add vercel-labs/agent-skills'"] -- "1. Parse Input" --> PS["parseSource() in src/source-parser.ts"]
    PS -- "Returns ParsedSource" --> Dispatcher["cli.ts Dispatcher"]
    
    Dispatcher -- "2. Download/Locate" --> GitOps["cloneRepo() / tryBlobInstall()"]
    GitOps -- "3. Discover" --> Disc["discoverSkills() in src/skills.ts"]
    
    Disc -- "Returns Skill[]" --> Installer["installSkillForAgent() in src/installer.ts"]
    
    subgraph "Code Entity Space"
        Installer -- "4. Save Metadata" --> LockFile["addSkillToLock() in src/skill-lock.ts"]
        Installer -- "5. File Ops" --> Symlink["createSymlink() / cp()"]
    end
    
    Symlink -- "Result" --> AgentDir["Agent Directory (e.g. .claude/skills)"]
```
**Sources**: [src/types.ts:108-116](), [src/skills.ts:175-179](), [src/installer.ts:197-202](), [src/skill-lock.ts:177-193]()

### Path Resolution and Safety
The system must bridge the gap between abstract agent names and physical filesystem paths while maintaining security.

**Path Validation and Resolution Logic**
```mermaid
graph LR
    subgraph "Logic Layer"
        AN["Agent Name (e.g. 'amp')"] --> AC["AgentConfig in src/agents.ts"]
        AC --> ABD["getAgentBaseDir() in src/installer.ts"]
    end

    subgraph "Security Layer"
        ABD --> SN["sanitizeName() in src/installer.ts"]
        SN --> IPS["isPathSafe() in src/installer.ts"]
        IPS --> ISS["isSubpathSafe() in src/skills.ts"]
    end

    subgraph "Filesystem Space"
        ISS --> FinalPath["/Users/name/.config/agents/skills/skill-name"]
    end
```
**Sources**: [src/agents.ts:80-88](), [src/installer.ts:61-76](), [src/installer.ts:80-89](), [src/installer.ts:151-179](), [src/skills.ts:168-173]()

## Terminology Reference Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| `AgentType` | String literal union of all supported agents. | [src/types.ts:1-80]() |
| `ParsedSource` | Interface representing a resolved installation source. | [src/types.ts:108-116]() |
| `configHome` | Path derived from `xdgConfig` to find global config paths. | [src/agents.ts:9-9]() |
| `RemoteSkill` | Represents a skill fetched from a remote host provider. | [src/types.ts:121-138]() |
| `SkillLockEntry` | A single record in the lock file tracking a skill's source and hash. | [src/skill-lock.ts:13-38]() |
| `sanitizeName` | Function to convert strings into safe kebab-case filenames. | [src/installer.ts:61-76]() |
| `discoverSkills` | The engine that scans directories for `SKILL.md` files. | [src/skills.ts:175-212]() |
| `skillFolderHash` | GitHub tree SHA for tracking remote changes. | [src/skill-lock.ts:29-29]() |
| `isPathSafe` | Validates that a target path is within an expected base directory. | [src/installer.ts:80-89]() |
| `EVE_SUBAGENTS_DIR` | Directory where subagents for the 'eve' agent are stored. | [src/agents.ts:26-26]() |
| `WellKnownProvider` | Provider for skills hosted via RFC 8615 endpoints. | [src/providers/wellknown.ts:102-105]() |
| `toSkillSlug` | Converts a skill name to a URL-safe slug for blob downloads. | [src/blob.ts:68-75]() |
| `getEveSubagentSkillsDir` | Resolves the skills directory for a specific Eve subagent. | [src/installer.ts:137-141]() |

**Sources**: [src/types.ts:1-138](), [src/agents.ts:9-26](), [src/skill-lock.ts:13-38](), [src/installer.ts:61-76](), [src/skills.ts:175-212](), [src/providers/wellknown.ts:102-105](), [src/blob.ts:68-75](), [src/installer.ts:137-141]()