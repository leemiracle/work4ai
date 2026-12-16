<!-- source: DeepWiki mcp.deepwiki.com · repo AgriciDaniel/claude-obsidian · page 12 Frontmatter Schema & Conventions · fetched 2026-11-19 -->

# Frontmatter Schema & Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/wiki/references/css-snippets.md](skills/wiki/references/css-snippets.md)
- [skills/wiki/references/frontmatter.md](skills/wiki/references/frontmatter.md)

</details>



This page defines the structural and stylistic requirements for all notes within the `claude-obsidian` vault. Adherence to these schemas ensures compatibility with Obsidian's Properties UI, Dataview querying, and the LLM's ability to parse and update the knowledge base reliably.

The vault uses **Obsidian Flavored Markdown (OFM)**, extending standard Markdown with wikilinks, callouts, and flat YAML frontmatter [skills/wiki/references/frontmatter.md:1-5]().

## Universal Frontmatter Schema

Every wiki page, regardless of its specific type, must include a set of universal YAML fields. These fields are used for global indexing, status tracking, and relationship mapping [skills/wiki/references/frontmatter.md:7-25]().

### Core Requirements
- **Flat YAML Only**: Nested mappings are strictly prohibited to maintain compatibility with Obsidian's Properties UI and simplify programmatic parsing [skills/wiki/references/frontmatter.md:3-4]().
- **Date Format**: Use `YYYY-MM-DD` strings. Do not manufacture metadata if a date is unknown [skills/wiki/references/frontmatter.md:50-51](), [skills/wiki/references/frontmatter.md:86-86]().
- **List Format**: Use block lists (e.g., `- item`) for generated multi-value properties [skills/wiki/references/frontmatter.md:87-87]().
- **Quoted Wikilinks**: Any wikilink placed inside a YAML field must be wrapped in double quotes (e.g., `"[[Note Name]]"`) [skills/wiki/references/frontmatter.md:88-88]().
- **Numeric Tags**: Quote numeric-only tag values (e.g., `- "2024"`) to ensure they remain strings [skills/wiki/references/frontmatter.md:95-96]().

### Universal Field Definitions
| Field | Type | Description |
| :--- | :--- | :--- |
| `type` | String | The note category: `source`, `entity`, `concept`, `comparison`, `question`, `overview`, or `meta` [skills/wiki/references/frontmatter.md:27-28](). |
| `title` | String | Human-readable title [skills/wiki/references/frontmatter.md:12-12](). |
| `created` | Date | Creation date in `YYYY-MM-DD` format [skills/wiki/references/frontmatter.md:13-13](). |
| `updated` | Date | Updated only when content or assessed state changes [skills/wiki/references/frontmatter.md:91-91](). |
| `status` | String | Lifecycle: `seed`, `developing`, `mature`, or `evergreen` [skills/wiki/references/frontmatter.md:29-31](). |
| `tags` | List | Category tags; always includes the note `type` [skills/wiki/references/frontmatter.md:16-17](). |
| `related` | List | Quoted wikilinks to related internal wiki pages [skills/wiki/references/frontmatter.md:18-19](). |
| `sources` | List | Quoted wikilinks to the specific source records supporting the page [skills/wiki/references/frontmatter.md:20-21](). |

For a complete breakdown of every field and allowed value, including DragonScale `address` fields (e.g., `c-NNNNNN`), see **[YAML Frontmatter Fields](#12.1)**.

**Sources**: [skills/wiki/references/frontmatter.md:1-32](), [skills/wiki/references/frontmatter.md:83-97]()

---

## Type-Specific Extensions

Notes are categorized into functional types, each requiring additional metadata fields beyond the universal set. These extensions allow skills to perform specialized filtering and validation [skills/wiki/references/frontmatter.md:53-81]().

### Metadata Mapping Diagram
This diagram bridges conceptual information types to their specific metadata fields and the templates that define them.

```mermaid
graph TD
    subgraph "Natural Language Space"
        N1["Organizations/People"]
        N2["Abstract Patterns"]
        N3["Published Articles/URLs"]
        N4["Comparative Research"]
    end

    subgraph "Code Entity Space (Templates)"
        T1["entity.md"]
        T2["concept.md"]
        T3["source.md"]
        T4["comparison.md"]
    end

    subgraph "Frontmatter Fields"
        F1["entity_type, role, first_mentioned"]
        F2["complexity, domain, aliases"]
        F3["source_type, author, url, key_claims"]
        F4["subjects, dimensions, assessment"]
    end

    N1 --> T1
    N2 --> T2
    N3 --> T3
    N4 --> T4

    T1 --- F1
    T2 --- F2
    T3 --- F3
    T4 --- F4
```
**Sources**: [skills/wiki/references/frontmatter.md:33-81](), [skills/wiki/references/css-snippets.md:23-29]()

For details on all type-specific fields (including `question` and `source` types), see **[YAML Frontmatter Fields](#12.1)**.

---

## Writing Style & Custom Callouts

The `claude-obsidian` system enforces specific formatting and linguistic conventions to ensure clarity for both human readers and automated processing.

### Naming & Style
- **Wikilinks**: Always use `[[Wikilink]]` syntax for internal relationships.
- **Style**: Use declarative, present-tense writing. Avoid em-dashes and unnecessary adjectives.
- **Normalization**: All text must follow NFC Unicode normalization.

### Custom Callouts
The vault defines **four custom callout types** to flag data quality issues and insights. These render correctly when the `vault-colors.css` snippet is enabled [skills/wiki/references/css-snippets.md:74-76]().

| Callout Type | Color | Icon | Usage |
| :--- | :--- | :--- | :--- |
| `> [!contradiction]` | Red-Brown | `alert-triangle` | When a new source conflicts with an existing claim [skills/wiki/references/css-snippets.md:80-80](). |
| `> [!gap]` | Beige | `help-circle` | Signals a topic has no source yet or missing info [skills/wiki/references/css-snippets.md:81-81](). |
| `> [!key-insight]` | Bright Blue | `lightbulb` | Highlights the most important takeaways [skills/wiki/references/css-snippets.md:82-82](). |
| `> [!stale]` | Gray | `clock` | Signals a claim may be outdated (e.g., old source) [skills/wiki/references/css-snippets.md:83-83](). |

### System Logic Diagram: Callout Triggering
This diagram shows how the `wiki-ingest` and `wiki-lint` logic paths lead to the insertion of custom callouts.

```mermaid
graph LR
    subgraph "wiki-ingest Skill"
        P1["Read Source"] --> P2["Check claim-ledger.json"]
        P2 --> C1{"Contradiction?"}
        C1 -- "Yes" --> O1["Insert [!contradiction]"]
    end
    
    subgraph "wiki-lint Skill"
        L1["Scan Frontmatter"] --> L2{"Missing Field?"}
        L2 -- "Yes" --> O3["Insert [!gap]"]
        L1 --> L3{"Stale Claim?"}
        L3 -- "Yes" --> O4["Insert [!stale]"]
    end
```
**Sources**: [skills/wiki/references/css-snippets.md:32-49](), [skills/wiki/references/css-snippets.md:74-118]()

For detailed usage rules, CSS definitions, and writing style constraints, see **[Writing Style & Custom Callouts](#12.2)**.

---

## Related Pages
- **[YAML Frontmatter Fields](#12.1)**: Detailed reference for every field across all note types.
- **[Writing Style & Custom Callouts](#12.2)**: Deep dive into linguistic rules and custom visual components.

---

