<!-- source: DeepWiki mcp.deepwiki.com · repo obsidianmd/obsidian-skills · extra page obsidian-markdown · fetched 2026-12-07 -->

# obsidian-markdown

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/obsidian/skills/obsidian-markdown/SKILL.md](plugins/obsidian/skills/obsidian-markdown/SKILL.md)
- [plugins/obsidian/skills/obsidian-markdown/references/CALLOUTS.md](plugins/obsidian/skills/obsidian-markdown/references/CALLOUTS.md)
- [plugins/obsidian/skills/obsidian-markdown/references/EMBEDS.md](plugins/obsidian/skills/obsidian-markdown/references/EMBEDS.md)
- [plugins/obsidian/skills/obsidian-markdown/references/PROPERTIES.md](plugins/obsidian/skills/obsidian-markdown/references/PROPERTIES.md)

</details>



## Purpose and Scope

The `obsidian-markdown` skill defines the conventions, syntax extensions, and reference documentation for Obsidian Flavored Markdown (OFM). Obsidian extends standard CommonMark and GitHub Flavored Markdown (GFM) with proprietary elements designed for Personal Knowledge Management (PKM). This page details internal links (wikilinks), embeds, callouts, frontmatter properties, tags, and formatting rules as specified for AI agents interacting with vaults via `plugins/obsidian/skills/obsidian-markdown/SKILL.md`.

Sources: [plugins/obsidian/skills/obsidian-markdown/SKILL.md:1-202]()

---

## Architecture and Data Flow

The `obsidian-markdown` skill coordinates formatting rules between the agent's natural language generation space and Obsidian's parser engine. It relies on modular reference files for deep dives into specific subsystems like frontmatter properties, callouts, and file embeds.

### Component Relationship Diagram

```mermaid
graph TD
    A["AgentGenerationSpace"] -->|"WritesMarkdown"| B["SKILL.md"]
    B -->|"References"| C["PROPERTIES.md"]
    B -->|"References"| D["CALLOUTS.md"]
    B -->|"References"| E["EMBEDS.md"]
    C -->|"DefinesYAMLSchema"| F["VaultFrontmatterParser"]
    D -->|"DefinesBlockquoteSyntax"| G["ObsidianCalloutRenderer"]
    E -->|"DefinesInliningRules"| H["ObsidianEmbedResolver"]
```
Sources: [plugins/obsidian/skills/obsidian-markdown/SKILL.md:1-202](), [plugins/obsidian/skills/obsidian-markdown/references/PROPERTIES.md:1-63](), [plugins/obsidian/skills/obsidian-markdown/references/CALLOUTS.md:1-58](), [plugins/obsidian/skills/obsidian-markdown/references/EMBEDS.md:1-70]()

---

## Internal Links (Wikilinks) and Block IDs

Obsidian uses double square brackets for internal note traversal. Unlike standard Markdown links, wikilinks resolve dynamically via file name rather than file path, and Obsidian automatically tracks renames within the vault.

### Syntax Rules

- **Basic Link**: `[[Note Name]]` links directly to a note [plugins/obsidian/skills/obsidian-markdown/SKILL.md:24]().
- **Custom Display Text**: `[[Note Name|Display Text]]` [plugins/obsidian/skills/obsidian-markdown/SKILL.md:25]().
- **Heading / Block Targeting**: `[[Note Name#Heading]]` or `[[Note Name#^block-id]]` [plugins/obsidian/skills/obsidian-markdown/SKILL.md:26-27]().
- **Table Escaping**: Inside Markdown tables, alias pipes must be escaped as `[[Note\|Alias]]` to prevent parsing breaks [plugins/obsidian/skills/obsidian-markdown/SKILL.md:30]().

Block IDs are appended to paragraphs via `^block-id` [plugins/obsidian/skills/obsidian-markdown/SKILL.md:34-38](). For lists and quotes, the block ID is placed on a separate trailing line [plugins/obsidian/skills/obsidian-markdown/SKILL.md:40-46]().

Sources: [plugins/obsidian/skills/obsidian-markdown/SKILL.md:21-47]()

---

## Embeds

Prefixing any wikilink with an exclamation mark (`!`) renders the target inline instead of creating a clickable link. Supported embed targets include notes, sections, images, audio, PDFs, bases, lists, and live search queries [plugins/obsidian/skills/obsidian-markdown/references/EMBEDS.md:1-70]().

### Embed Types Summary

| Target Type | Syntax Example | Behavior / Parameters |
| :--- | :--- | :--- |
| **Notes / Sections** | `![[Note Name#Heading]]` | Inlines section content dynamically [plugins/obsidian/skills/obsidian-markdown/references/EMBEDS.md:7]() |
| **Images** | `![[image.png|640x480]]` | Supports width/height or width-only scaling [plugins/obsidian/skills/obsidian-markdown/references/EMBEDS.md:15-16]() |
| **PDFs** | `![[document.pdf#page=3]]` | Supports page and height parameters [plugins/obsidian/skills/obsidian-markdown/references/EMBEDS.md:37-38]() |
| **Bases** | `![[BaseFile.base#View Name]]` | Embeds database views [plugins/obsidian/skills/obsidian-markdown/references/EMBEDS.md:45]() |
| **Search Queries** | ``` ```query tag:#project ``` ``` | Embedded dynamic search blocks [plugins/obsidian/skills/obsidian-markdown/references/EMBEDS.md:67-69]() |

Sources: [plugins/obsidian/skills/obsidian-markdown/SKILL.md:48-60](), [plugins/obsidian/skills/obsidian-markdown/references/EMBEDS.md:1-70]()

---

## Callouts

Callouts use blockquote syntax combined with `[!type]` identifiers [plugins/obsidian/skills/obsidian-markdown/SKILL.md:62-78](). They support custom titles, foldability (`-` for collapsed, `+` for expanded), and nesting [plugins/obsidian/skills/obsidian-markdown/references/CALLOUTS.md:1-32]().

### Common Callout Types and Aliases

- `note` [plugins/obsidian/skills/obsidian-markdown/references/CALLOUTS.md:37]()
- `abstract` (aliases: `summary`, `tldr`) [plugins/obsidian/skills/obsidian-markdown/references/CALLOUTS.md:38]()
- `info` [plugins/obsidian/skills/obsidian-markdown/references/CALLOUTS.md:39]()
- `tip` (aliases: `hint`, `important`) [plugins/obsidian/skills/obsidian-markdown/references/CALLOUTS.md:41]()
- `success` (aliases: `check`, `done`) [plugins/obsidian/skills/obsidian-markdown/references/CALLOUTS.md:42]()
- `question` (aliases: `help`, `faq`) [plugins/obsidian/skills/obsidian-markdown/references/CALLOUTS.md:43]()
- `warning` (aliases: `caution`, `attention`) [plugins/obsidian/skills/obsidian-markdown/references/CALLOUTS.md:44]()
- `failure` (aliases: `fail`, `missing`) [plugins/obsidian/skills/obsidian-markdown/references/CALLOUTS.md:45]()
- `danger` (aliases: `error`) [plugins/obsidian/skills/obsidian-markdown/references/CALLOUTS.md:46]()
- `bug` [plugins/obsidian/skills/obsidian-markdown/references/CALLOUTS.md:47]()
- `example` [plugins/obsidian/skills/obsidian-markdown/references/CALLOUTS.md:48]()
- `quote` (aliases: `cite`) [plugins/obsidian/skills/obsidian-markdown/references/CALLOUTS.md:49]()

Custom styling is supported via CSS selectors targeting `data-callout` attributes [plugins/obsidian/skills/obsidian-markdown/references/CALLOUTS.md:54-57]().

Sources: [plugins/obsidian/skills/obsidian-markdown/SKILL.md:62-78](), [plugins/obsidian/skills/obsidian-markdown/references/CALLOUTS.md:1-58]()

---

## Properties (Frontmatter)

Notes may begin with YAML frontmatter containing metadata properties [plugins/obsidian/skills/obsidian-markdown/references/PROPERTIES.md:3-22](). 

### Supported Property Types

- **Text**: `title: My Title` [plugins/obsidian/skills/obsidian-markdown/references/PROPERTIES.md:28]()
- **Number**: `rating: 4.5` [plugins/obsidian/skills/obsidian-markdown/references/PROPERTIES.md:29]()
- **Checkbox**: `completed: true` [plugins/obsidian/skills/obsidian-markdown/references/PROPERTIES.md:30]()
- **Date**: `date: 2024-01-15` [plugins/obsidian/skills/obsidian-markdown/references/PROPERTIES.md:31]()
- **Date & Time**: `due: 2024-01-15T14:30:00` [plugins/obsidian/skills/obsidian-markdown/references/PROPERTIES.md:32]()
- **List**: `tags: [one, two]` [plugins/obsidian/skills/obsidian-markdown/references/PROPERTIES.md:33]()

> [!IMPORTANT]
> Wikilinks inside frontmatter properties must always be quoted (e.g., `related: "[[Other Note]]"`). Unquoted brackets are parsed as nested YAML lists rather than links [plugins/obsidian/skills/obsidian-markdown/references/PROPERTIES.md:36]().

Sources: [plugins/obsidian/skills/obsidian-markdown/SKILL.md:79-97](), [plugins/obsidian/skills/obsidian-markdown/references/PROPERTIES.md:1-63]()

---

## Additional Syntax Extensions

### Tags
Tags incorporate letters, numbers, underscores, hyphens, and forward slashes (for nesting), requiring at least one non-numerical character (`#1984book`, not `#1984`) [plugins/obsidian/skills/obsidian-markdown/SKILL.md:106]().

### Comments
Comments are wrapped in double percentage signs and are hidden in reading view:
```markdown
This is visible %%but this is hidden%% text.
```
[plugins/obsidian/skills/obsidian-markdown/SKILL.md:110-116]()

### Formatting and Highlights
- Highlights: `==Highlighted text==` [plugins/obsidian/skills/obsidian-markdown/SKILL.md:121]()
- Colored Highlights: `==🔴Highlighted text==` (supported with specific emoji indicators right after `==`) [plugins/obsidian/skills/obsidian-markdown/SKILL.md:125]()

Sources: [plugins/obsidian/skills/obsidian-markdown/SKILL.md:99-160]()

---

