<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/claude-plugins-official · extra page claude-md-management · fetched 2026-11-22 -->

# claude-md-management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/claude-code-setup/.claude-plugin/plugin.json](plugins/claude-code-setup/.claude-plugin/plugin.json)
- [plugins/claude-code-setup/README.md](plugins/claude-code-setup/README.md)
- [plugins/claude-code-setup/automation-recommender-example.png](plugins/claude-code-setup/automation-recommender-example.png)
- [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md](plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md)
- [plugins/claude-code-setup/skills/claude-automation-recommender/references/hooks-patterns.md](plugins/claude-code-setup/skills/claude-automation-recommender/references/hooks-patterns.md)
- [plugins/claude-code-setup/skills/claude-automation-recommender/references/mcp-servers.md](plugins/claude-code-setup/skills/claude-automation-recommender/references/mcp-servers.md)
- [plugins/claude-code-setup/skills/claude-automation-recommender/references/plugins-reference.md](plugins/claude-code-setup/skills/claude-automation-recommender/references/plugins-reference.md)
- [plugins/claude-code-setup/skills/claude-automation-recommender/references/skills-reference.md](plugins/claude-code-setup/skills/claude-automation-recommender/references/skills-reference.md)
- [plugins/claude-code-setup/skills/claude-automation-recommender/references/subagent-templates.md](plugins/claude-code-setup/skills/claude-automation-recommender/references/subagent-templates.md)
- [plugins/claude-md-management/.claude-plugin/plugin.json](plugins/claude-md-management/.claude-plugin/plugin.json)

</details>



## Purpose and Scope

`claude-md-management` is an Anthropic plugin described as providing tools to maintain and improve `CLAUDE.md` files. Its stated scope includes auditing file quality, capturing session learnings, and keeping project memory current. The available plugin manifest identifies the plugin but does not include its skill, command, or other implementation files, so their workflows and behavior cannot be verified from the supplied source material. [plugins/claude-md-management/.claude-plugin/plugin.json:1-9]()

Sources: [plugins/claude-md-management/.claude-plugin/plugin.json:1-9]()

## Plugin Metadata

The manifest gives the plugin the name `claude-md-management`, version `1.0.0`, and Anthropic as its author. Its description establishes the intended product scope; the manifest does not enumerate component paths, entry points, or invocation details. [plugins/claude-md-management/.claude-plugin/plugin.json:1-9]()

| Manifest field | Value |
|---|---|
| `name` | `claude-md-management` |
| `description` | Tools to maintain and improve `CLAUDE.md` files: audit quality, capture session learnings, and keep project memory current |
| `version` | `1.0.0` |
| `author.name` | `Anthropic` |
| `author.email` | `support@anthropic.com` |

Sources: [plugins/claude-md-management/.claude-plugin/plugin.json:1-9]()

## Stated Capabilities

The manifest names three goals: quality audits of `CLAUDE.md` files, capture of session learnings, and keeping project memory current. These are stated capabilities, not a documented execution sequence: no skill or command definitions were included in the supplied files. [plugins/claude-md-management/.claude-plugin/plugin.json:2-4]()

| Capability named in the manifest | Intended subject |
|---|---|
| Audit quality | `CLAUDE.md` files |
| Capture session learnings | Learnings from Claude Code sessions |
| Keep project memory current | Project memory represented by `CLAUDE.md` |

Sources: [plugins/claude-md-management/.claude-plugin/plugin.json:2-4]()

### Natural-Language Goals and Manifest Entities

This diagram associates the manifest’s descriptive language with the plugin identity and metadata fields. It does not imply that a particular command or skill implements any capability. [plugins/claude-md-management/.claude-plugin/plugin.json:2-4]()

#### Title: "Manifest Description Mapped to Plugin Identity"

```mermaid
flowchart LR
    subgraph NL["Natural Language Space"]
        AUDIT["Audit quality"]
        CAPTURE["Capture session learnings"]
        MEMORY["Keep project memory current"]
    end

    subgraph CODE["Code Entity Space"]
        PLUGIN["claude-md-management"]
        MANIFEST["plugins/claude-md-management/.claude-plugin/plugin.json"]
        DESCRIPTION["description field"]
        NAME["name field"]
    end

    AUDIT --> DESCRIPTION
    CAPTURE --> DESCRIPTION
    MEMORY --> DESCRIPTION
    DESCRIPTION --> MANIFEST
    MANIFEST --> PLUGIN
    NAME --> PLUGIN
```

Sources: [plugins/claude-md-management/.claude-plugin/plugin.json:1-4]()

### Capability-to-Source Traceability

The supplied code source exposes the stated goals through one manifest field. The mapping below distinguishes those goals from implementation entities, which are not present in the supplied files. [plugins/claude-md-management/.claude-plugin/plugin.json:1-9]()

#### Title: "Capability Statements and Available Code Entities"

```mermaid
flowchart TD
    subgraph NL["Natural Language Space"]
        QUALITY["CLAUDE.md quality audits"]
        LEARNINGS["Session learning capture"]
        CURRENT["Current project memory"]
    end

    subgraph CODE["Code Entity Space"]
        PATH["plugins/claude-md-management/.claude-plugin/plugin.json"]
        FIELD["description"]
        ID["name: claude-md-management"]
        IMPL["Skill or command implementation"]
    end

    QUALITY --> FIELD
    LEARNINGS --> FIELD
    CURRENT --> FIELD
    FIELD --> PATH
    PATH --> ID
    PATH -. "Not included in supplied files" .-> IMPL
```

Sources: [plugins/claude-md-management/.claude-plugin/plugin.json:1-9]()

## Implementation and Data-Flow Boundaries

The available source establishes plugin metadata only. It does not specify an audit rubric, file-discovery rules, session-learning extraction process, approval flow, write behavior, or named functions and classes. Those details therefore cannot be documented as codebase facts from the supplied files. [plugins/claude-md-management/.claude-plugin/plugin.json:1-9]()

The following diagram shows the documented boundary: capability descriptions are present in the manifest, while execution details are not shown by that file. [plugins/claude-md-management/.claude-plugin/plugin.json:1-9]()

#### Title: "Documented Metadata Boundary"

```mermaid
flowchart LR
    USER["User goal"]
    MANIFEST["plugin.json"]
    DESCRIPTION["Description: audits, session learnings, project memory"]
    DETAILS["Execution details not shown"]

    USER --> MANIFEST
    MANIFEST --> DESCRIPTION
    MANIFEST -. "No implementation details in this source" .-> DETAILS
```

Sources: [plugins/claude-md-management/.claude-plugin/plugin.json:1-9]()

## Sources and Limits

The only supplied file for this plugin is its manifest. It confirms the plugin identity, version, author, and high-level description, but provides no skill or command definitions from which to substantiate implementation-level documentation. [plugins/claude-md-management/.claude-plugin/plugin.json:1-9]()

Sources: [plugins/claude-md-management/.claude-plugin/plugin.json:1-9]()

---

