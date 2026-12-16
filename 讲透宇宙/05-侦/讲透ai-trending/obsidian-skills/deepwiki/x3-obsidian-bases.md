<!-- source: DeepWiki mcp.deepwiki.com · repo obsidianmd/obsidian-skills · extra page obsidian-bases · fetched 2026-12-07 -->

# obsidian-bases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/obsidian/skills/json-canvas/references/EXAMPLES.md](plugins/obsidian/skills/json-canvas/references/EXAMPLES.md)
- [plugins/obsidian/skills/knap/SKILL.md](plugins/obsidian/skills/knap/SKILL.md)
- [plugins/obsidian/skills/obsidian-bases/SKILL.md](plugins/obsidian/skills/obsidian-bases/SKILL.md)
- [plugins/obsidian/skills/obsidian-bases/references/FUNCTIONS_REFERENCE.md](plugins/obsidian/skills/obsidian-bases/references/FUNCTIONS_REFERENCE.md)

</details>



## Purpose and Scope

This page provides full technical documentation for the `obsidian-bases` skill (`plugins/obsidian/skills/obsidian-bases/SKILL.md:1-4`), which governs the creation and editing of Obsidian Bases (`.base` files). It details the YAML schema specification, filtering engines, property resolution rules, formula expressions, view configurations (`table`, `cards`, `list`, `map`, `kanban`), and the comprehensive function reference for data manipulation within vaults.

Sources: `plugins/obsidian/skills/obsidian-bases/SKILL.md:1-4`

---

## 1. The `.base` YAML Schema & Structure

Base files utilize the `.base` extension and must contain valid YAML representing structured database views over vault notes `[plugins/obsidian/skills/obsidian-bases/SKILL.md:17-20]`. A base file coordinates global filters, computed formulas, property display settings, custom summaries, and distinct multi-view layouts `[plugins/obsidian/skills/obsidian-bases/SKILL.md:21-72]`.

```yaml
filters:
  and:
    - 'status == "active"'
formulas:
  score: "price * quantity"
properties:
  note.status:
    displayName: "Current Status"
views:
  - type: table
    name: "Active Items"
```

The following diagram illustrates how the `.base` file schema maps user-configured YAML parameters into the underlying runtime parser evaluation spaces:

```mermaid
graph TD
    YAMLFile[".base YAML Document"] --> GlobalFilters["filters (Global Scope)"]
    YAMLFile --> FormulaDefs["formulas (Computed Properties)"]
    YAMLFile --> PropSettings["properties (Display Metadata)"]
    YAMLFile --> SummaryRules["summaries (Aggregation Formulas)"]
    YAMLFile --> ViewList["views (Table/Cards/List/Map/Kanban)"]
    
    GlobalFilters --> Evaluator["Obsidian Base Engine"]
    FormulaDefs --> Evaluator
    PropSettings --> Evaluator
    SummaryRules --> Evaluator
    ViewList --> Evaluator

    sub-graph "Code Entity Space"
    Evaluator
    end
```
Sources: `plugins/obsidian/skills/obsidian-bases/SKILL.md:17-72`

---

## 2. Filter Syntax and Operators

Filters narrow down note results globally or per-view `[plugins/obsidian/skills/obsidian-bases/SKILL.md:74-76]`. A filter can be a single expression string or a recursive object featuring exactly one logical key (`and`, `or`, or `not`) `[plugins/obsidian/skills/obsidian-bases/SKILL.md:23-29, 80-111]`.

### Filter Structure and Operators

* **Single Filter**: `'status == "done"'` `[plugins/obsidian/skills/obsidian-bases/SKILL.md:82]`
* **Logical AND**: All child conditions must be satisfied `[plugins/obsidian/skills/obsidian-bases/SKILL.md:84-88]`
* **Logical OR**: Any child condition can be satisfied `[plugins/obsidian/skills/obsidian-bases/SKILL.md:90-94]`
* **Logical NOT**: Exclude matching items `[plugins/obsidian/skills/obsidian-bases/SKILL.md:96-99]`

| Operator | Description |
|----------|-------------|
| `==` | equals `[plugins/obsidian/skills/obsidian-bases/SKILL.md:117]()` |
| `!=` | not equal `[plugins/obsidian/skills/obsidian-bases/SKILL.md:118]()` |
| `>` | greater than `[plugins/obsidian/skills/obsidian-bases/SKILL.md:119]()` |
| `<` | less than `[plugins/obsidian/skills/obsidian-bases/SKILL.md:120]()` |
| `>=` | greater than or equal `[plugins/obsidian/skills/obsidian-bases/SKILL.md:121]()` |
| `<=` | less than or equal `[plugins/obsidian/skills/obsidian-bases/SKILL.md:122]()` |
| `&&` | logical and `[plugins/obsidian/skills/obsidian-bases/SKILL.md:123]()` |
| `\|\|` | logical or `[plugins/obsidian/skills/obsidian-bases/SKILL.md:124]()` |
| `!` | logical not `[plugins/obsidian/skills/obsidian-bases/SKILL.md:125]()` |

Sources: `plugins/obsidian/skills/obsidian-bases/SKILL.md:74-126`

---

## 3. Properties and Metadata Resolution

Properties fall into three distinct classifications within a base file context `[plugins/obsidian/skills/obsidian-bases/SKILL.md:129-133]`:

1. **Note properties**: Retrieved from frontmatter, written bare (`author`) or explicitly prefixed (`note.author`) `[plugins/obsidian/skills/obsidian-bases/SKILL.md:131, 135]`. In the top-level `properties:` block, the `note.` prefix is mandatory to avoid Obsidian ignoring the setting `[plugins/obsidian/skills/obsidian-bases/SKILL.md:135]`.
2. **File properties**: Intrinsic file metadata such as `file.name`, `file.mtime`, `file.size`, etc. `[plugins/obsidian/skills/obsidian-bases/SKILL.md:132, 139-154]`. Note that `file.backlinks` and `file.properties` do not refresh dynamically when the vault updates and can be performance-heavy in large vaults `[plugins/obsidian/skills/obsidian-bases/SKILL.md:151-153]`.
3. **Formula properties**: Computed values defined via `formula.my_formula` `[plugins/obsidian/skills/obsidian-bases/SKILL.md:133]`.

The `this` keyword evaluates differently depending on context: main content areas reference the base file itself, embedded bases reference the embedding file, and sidebar instances target the active file `[plugins/obsidian/skills/obsidian-bases/SKILL.md:156-161]`.

The following state machine demonstrates how property resolution maps user identifiers to runtime object lookups:

```mermaid
graph TD
    PropLookup["Property Identifier Requested"] --> CheckType{"Prefix Type?"}
    
    CheckType -- "note.X or bare X" --> NoteEngine["NoteFrontmatterResolver"]
    CheckType -- "file.X" --> FileEngine["VaultMetadataProvider"]
    CheckType -- "formula.X" --> FormulaEngine["FormulaExpressionEvaluator"]

    NoteEngine --> Frontmatter["Frontmatter Cache"]
    FileEngine --> FileStat["File Stat / Tags / Links Index"]
    FormulaEngine --> AstParser["AST Expression Tree"]

    sub-graph "Code Entity Space"
    NoteEngine
    FileEngine
    FormulaEngine
    end
```
Sources: `plugins/obsidian/skills/obsidian-bases/SKILL.md:127-161`

---

## 4. Formulas and Function Reference

Formulas compute values from properties using standard expression strings `[plugins/obsidian/skills/obsidian-bases/SKILL.md:162-164]`.

```yaml
formulas:
  days_old: '(now() - file.ctime).days'
  formatted_price: 'if(price, price.toFixed(2) + " dollars")'
```
Sources: `plugins/obsidian/skills/obsidian-bases/SKILL.md:166-185`

### Key Function Categories

* **Global Functions**: `date()`, `duration()`, `now()`, `today()`, `if()`, `min()`, `max()`, `number()`, `link()`, `list()`, `file()`, `image()`, `icon()`, `html()`, `escapeHTML()` `[plugins/obsidian/skills/obsidian-bases/references/FUNCTIONS_REFERENCE.md:5-21]`.
* **Any Type**: `isTruthy()`, `isType()`, `toString()` `[plugins/obsidian/skills/obsidian-bases/references/FUNCTIONS_REFERENCE.md:25-29]`.
* **Date & Duration Mechanics**: Subtracting two dates returns a **Duration** object rather than a raw number `[plugins/obsidian/skills/obsidian-bases/references/FUNCTIONS_REFERENCE.md:43-45]`. Duration instances do *not* support direct rounding methods like `.round()` without first accessing a numeric property such as `.days` or `.hours` `[plugins/obsidian/skills/obsidian-bases/references/FUNCTIONS_REFERENCE.md:56-58]`.
* **String, Number, List, and File Functions**: Comprehensive method chains exist for string manipulation (`contains()`, `replace()`, `split()`), numeric rounding (`ceil()`, `floor()`, `round()`), list transformation (`filter()`, `map()`, `reduce()`, `unique()`), and file relation queries (`hasTag()`, `inFolder()`) `[plugins/obsidian/skills/obsidian-bases/references/FUNCTIONS_REFERENCE.md:92-153]`.

Sources: `plugins/obsidian/skills/obsidian-bases/SKILL.md:187-192`, `plugins/obsidian/skills/obsidian-bases/references/FUNCTIONS_REFERENCE.md:1-155`

---

## 5. Views and Summaries

Bases support five core view layouts configured under the `views:` block `[plugins/obsidian/skills/obsidian-bases/SKILL.md:49-51]`:
* `table`: Columnar data grid with optional sorting and property ordering `[plugins/obsidian/skills/obsidian-bases/SKILL.md:51, 60-69]`
* `cards`: Visual card presentation grid `[plugins/obsidian/skills/obsidian-bases/SKILL.md:51]`
* `list`: Compact itemized list view `[plugins/obsidian/skills/obsidian-bases/SKILL.md:51]`
* `map`: Geographical or spatial relationship view `[plugins/obsidian/skills/obsidian-bases/SKILL.md:51]`
* `kanban`: Board layout driven by grouping attributes `[plugins/obsidian/skills/obsidian-bases/SKILL.md:51]`

Views support custom limits, property-based grouping (`groupBy` with ascending/descending direction and explicit `groupOrder`), multi-property sorting, view-specific filters, property display ordering (`order`), and aggregate summaries `[plugins/obsidian/skills/obsidian-bases/SKILL.md:52-72]`. Custom summaries allow calculations like means and rounding expressions `[plugins/obsidian/skills/obsidian-bases/SKILL.md:45-47]`.

Sources: `plugins/obsidian/skills/obsidian-bases/SKILL.md:49-72`

---

