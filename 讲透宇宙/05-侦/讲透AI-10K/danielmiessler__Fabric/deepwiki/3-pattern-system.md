<!-- source: DeepWiki mcp.deepwiki.com · repo danielmiessler/Fabric · page 3 Pattern System · fetched 2026-11-19 -->

# Pattern System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/patterns/concall_summary/system.md](data/patterns/concall_summary/system.md)
- [data/patterns/eisenhower_matrix/system.md](data/patterns/eisenhower_matrix/system.md)
- [data/patterns/generate_code_rules/system.md](data/patterns/generate_code_rules/system.md)
- [data/patterns/pattern_explanations.md](data/patterns/pattern_explanations.md)
- [data/patterns/suggest_pattern/system.md](data/patterns/suggest_pattern/system.md)
- [data/patterns/suggest_pattern/user.md](data/patterns/suggest_pattern/user.md)
- [scripts/pattern_descriptions/extract_patterns.py](scripts/pattern_descriptions/extract_patterns.py)
- [scripts/pattern_descriptions/pattern_descriptions.json](scripts/pattern_descriptions/pattern_descriptions.json)
- [scripts/pattern_descriptions/pattern_extracts.json](scripts/pattern_descriptions/pattern_extracts.json)

</details>



## Purpose and Scope

The Pattern System is Fabric's core mechanism for organizing, discovering, and reusing AI prompts. Patterns are structured templates that define how AI models should process input, what perspective they should take, and what format their output should follow. This system transforms raw LLM capabilities into discrete, task-oriented tools.

As a parent page, this document provides a high-level overview of the pattern architecture. For detailed implementations and advanced workflows, see the following child pages:
- [Pattern Management and Loading](#3.2) — Document pattern storage locations, updating patterns, listing available patterns, and the pattern loading mechanism (`PatternsEntity`, `PopulateDB`, path migration, loaded marker).
- [Pattern Variables and Substitution](#3.5) — Explain variable syntax (`{{#var}}`), passing variables via CLI, and dynamic pattern customization using the template engine.
- [Strategies](#3.6) — Document the strategy system for applying additional prompting techniques (Chain of Thought, Tree of Thought, Reflexion) stored as JSON files.
- [Pattern Discovery with suggest_pattern](#3.7) — Explain the AI-powered `suggest_pattern` feature for finding appropriate patterns based on user intent, including the category taxonomy and ranked output format.
- [Pattern Metadata and Registry](#3.8) — Document the pattern catalog system (`pattern_descriptions.json`, `pattern_extracts.json`), `extract_patterns.py`, notable pattern families (`generate_frontmatter`, commerce intelligence patterns, `t_*` telos patterns), and maintenance tooling.
- [Workflows: Chaining Patterns](#3.9) — Document the `--workflow` flag, YAML/JSON workflow file format, step execution and output passing (`internal/cli/workflow.go`), and the example workflows in `docs/examples`.

Sources: [internal/plugins/db/fsdb/patterns.go:15-39]()

---

## Pattern Structure and Format

### The system.md File

Every pattern is organized as a directory containing a `system.md` file that defines the pattern's behavior. This file serves as the system message prepended to user input when the pattern is invoked. The `PatternsEntity` in the `fsdb` package specifically looks for the filename defined in `SystemPatternFile` (defaulting to `system.md`) when loading patterns from storage [internal/plugins/db/fsdb/patterns.go:15-20](), [internal/plugins/db/fsdb/patterns.go:125-145]().

```text
~/.config/fabric/patterns/
├── summarize/
│   └── system.md
├── extract_wisdom/
│   └── system.md
└── analyze_claims/
    └── system.md
```

### Standard Pattern Sections

Patterns follow a conventional structure to ensure high-quality LLM outputs. Standard sections include:

| Section | Purpose | Code Reference |
|---------|---------|----------------|
| `# IDENTITY and PURPOSE` | Defines the AI's role and objective | [data/patterns/suggest_pattern/system.md:1-3]() |
| `# STEPS` | Lists the sequential processing steps | [data/patterns/suggest_pattern/system.md:7-15]() |
| `# OUTPUT INSTRUCTIONS` | Specifies format, constraints, and structure | [data/patterns/suggest_pattern/system.md:58-69]() |
| `# INPUT` | Marks the delimiter where user data is inserted | [scripts/pattern_descriptions/pattern_extracts.json:5-6]() |

Sources: [data/patterns/suggest_pattern/system.md:1-69](), [scripts/pattern_descriptions/pattern_extracts.json:5-6]()

---

## Pattern Discovery and Metadata System

Pattern discovery bridges natural language user intent with structured catalog data. The metadata subsystem extracts excerpts and descriptions to power discovery tools like `suggest_pattern` [data/patterns/suggest_pattern/system.md:3-4](), [scripts/pattern_descriptions/extract_patterns.py:27-32]().

Title: "Natural Language Space to Code Entity Space: Pattern Discovery and Metadata Flow"
```mermaid
graph TD
    UserQuery["UserNaturalLanguageQuery"] --> SuggestPatternPrompt["data/patterns/suggest_pattern/system.md"]
    SuggestPatternPrompt --> ExtractScript["scripts/pattern_descriptions/extract_patterns.py"]
    ExtractScript --> ExtractMethod["extract_patterns.py:get_pattern_extract()"]
    ExtractMethod --> ExtractsJSON["scripts/pattern_descriptions/pattern_extracts.json"]
    ExtractScript --> InfoMethod["extract_patterns.py:extract_pattern_info()"]
    InfoMethod --> DescriptionsJSON["scripts/pattern_descriptions/pattern_descriptions.json"]
    ExtractsJSON --> RankedOutput["suggest_pattern Output Ranked Patterns"]
    DescriptionsJSON --> RankedOutput
```
Sources: [scripts/pattern_descriptions/extract_patterns.py:27-51](), [data/patterns/suggest_pattern/system.md:3-6](), [scripts/pattern_descriptions/pattern_extracts.json:1-28](), [scripts/pattern_descriptions/pattern_descriptions.json:1-235]()

For comprehensive details on metadata catalogs, extraction scripts, and categorization, see [Pattern Metadata and Registry](#3.8) and [Pattern Discovery with suggest_pattern](#3.7).

Sources: [scripts/pattern_descriptions/extract_patterns.py:27-51](), [data/patterns/suggest_pattern/system.md:3-6]()

---

## Pattern Storage and Loading

Fabric resolves patterns using the `PatternsEntity` component. It checks the custom directory `CustomPatternsDir` first, then falls back to the main patterns directory `Dir` [internal/plugins/db/fsdb/patterns.go:135-162](). Patterns can also be loaded directly from absolute or relative file paths [internal/plugins/db/fsdb/patterns.go:61-79]().

Title: "Natural Language Space to Code Entity Space: Pattern Resolution and Loading Architecture"
```mermaid
graph TD
    CLIEntryPoint["HandlersAndCLIEntrypoint"] --> LoadPatternMethod["fsdb.PatternsEntity.loadPattern()"]
    LoadPatternMethod --> CheckPathFunc["fsdb.LooksLikePatternFilePath()"]
    CheckPathFunc -->|True| GetFromFileMethod["fsdb.PatternsEntity.getFromFile()"]
    CheckPathFunc -->|False| GetFromDBMethod["fsdb.PatternsEntity.getFromDB()"]
    GetFromDBMethod --> CustomCheck["fsdb.PatternsEntity.CustomPatternsDir"]
    GetFromDBMethod --> MainFallback["fsdb.StorageEntity.Dir"]
```
Sources: [internal/plugins/db/fsdb/patterns.go:61-162]()

For detailed documentation on storage locations, synchronization, and the loader lifecycle, see [Pattern Management and Loading](#3.2).

Sources: [internal/plugins/db/fsdb/patterns.go:61-162]()

---

## Pattern Variables and Substitution

Patterns support dynamic customization through template variables. The template engine processes placeholders while protecting user input via sentinel tokens [internal/plugins/db/fsdb/patterns.go:102-122]().

- **Input Guarantee**: If a pattern lacks a `{{input}}` placeholder, `applyInput` automatically handles embedding [internal/plugins/db/fsdb/patterns.go:94-97]().
- **Variable Substitution**: `applyVariables` integrates user-supplied variables into the pattern before merging input [internal/plugins/db/fsdb/patterns.go:99-123]().

For detailed syntax (`{{#var}}`), CLI flag usage, and template engine behavior, see [Pattern Variables and Substitution](#3.5).

Sources: [internal/plugins/db/fsdb/patterns.go:94-123]()

---

## Strategies

In addition to standard patterns, Fabric supports advanced prompting strategies (such as Chain of Thought, Tree of Thought, and Reflexion) stored as configuration structures [internal/plugins/db/fsdb/patterns.go:11-13](). These techniques can be layered onto pattern executions to guide complex reasoning paths.

For full details on strategy implementation and JSON configuration files, see [Strategies](#3.6).

Sources: [internal/plugins/db/fsdb/patterns.go:11-13]()

---

## Workflows: Chaining Patterns

Fabric allows users to chain multiple patterns together into a workflow, enabling complex, multi-step AI operations. Workflows are defined in YAML or JSON files and executed using the `--workflow` CLI flag. Each step in a workflow can pass its output as input to the next step, facilitating sophisticated automation.

For detailed information on workflow file formats, execution logic, and examples, see [Workflows: Chaining Patterns](#3.9).

Sources: [internal/plugins/db/fsdb/patterns.go:15-39]()

---

