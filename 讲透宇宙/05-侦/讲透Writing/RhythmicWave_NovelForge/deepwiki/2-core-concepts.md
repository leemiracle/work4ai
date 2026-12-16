<!-- source: DeepWiki mcp.deepwiki.com · repo RhythmicWave/NovelForge · page 2 Core Concepts · fetched 2026-11-12 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- backend/app/api/router.py
- backend/app/core/config.py
- backend/app/db/models.py
- backend/app/schemas/wizard.py
- backend/app/services/kg_provider.py
- frontend/package.json

</details>



This page explains the foundational abstractions that underpin every feature in NovelForge: **Cards**, **Card Types**, **Projects**, the **Schema-first design**, and the **@DSL context injection** system. Understanding these four pillars is a prerequisite for working with any other part of the codebase.

For detailed API documentation of each concept, see [Cards and Card Types](#2.1), [Projects](#2.2), [Schema System](#2.3), and [Context Injection](#2.4). For information about how the backend persists these models, see [Data Models](#3.1).

---

## The Four Pillars

NovelForge is organized around four interlocking design principles:

| Pillar | Purpose | Key Code Entity |
|---|---|---|
| Cards | Modular, hierarchical content units | `Card` (SQLModel) |
| Card Types | Reusable templates governing schema and AI behavior | `CardType` (SQLModel) |
| Schema-first output | JSON Schema drives both UI forms and AI output validation | `json_schema` field on `CardType` / `Card` |
| @DSL context injection | Reference project data by title, type, or position inside prompt templates | Prompt `template` strings; context resolver service |

---

## Cards

A **Card** is the atomic content unit in NovelForge. Everything a user writes—a character profile, a chapter outline, a scene description—is a Card. Cards are stored in the `Card` table and defined by the `Card` SQLModel class.

**Core fields on `Card`:**

[backend/app/db/models.py:89-131]()

| Field | Type | Description |
|---|---|---|
| `id` | `int` | Primary key |
| `title` | `str` | Display name; used by the @DSL to reference this card by title |
| `content` | `Any` (JSON) | The card's actual data, structured according to the effective schema |
| `card_type_id` | `int` (FK) | Points to the governing `CardType` |
| `project_id` | `int` (FK) | Owning `Project` |
| `parent_id` | `int` (FK, self-ref) | Enables parent/child tree structure |
| `display_order` | `int` | Sibling ordering within the same parent |
| `json_schema` | `dict` (JSON) | Per-instance schema override; `null` means inherit from `CardType` |
| `ai_params` | `dict` (JSON) | Per-instance AI parameters override; `null` means inherit from `CardType` |
| `ai_context_template` | `str` | Per-instance context injection template |
| `ai_modified` | `bool` | Whether AI has written to this card |
| `needs_confirmation` | `bool` | Whether the user still needs to accept AI changes |
| `last_modified_by` | `str` | `'user'`, `'ai'`, or `None` |

### Card Hierarchy

Cards form a tree structure via the `parent_id` self-referential foreign key. Children are cascade-deleted when their parent is deleted.

**Card Tree Structure:**

```mermaid
graph TD
    P["Project"]
    C1["Card: 故事大纲\n(Story Outline)"]
    C2["Card: 分卷大纲 Vol.1\n(Volume Outline 1)"]
    C3["Card: 分卷大纲 Vol.2\n(Volume Outline 2)"]
    C4["Card: 阶段大纲 1\n(Stage Outline 1)"]
    C5["Card: 章节大纲 1\n(Chapter Outline 1)"]
    C6["Card: 章节正文 1\n(Chapter Text 1)"]

    P --> C1
    C1 --> C2
    C1 --> C3
    C2 --> C4
    C4 --> C5
    C5 --> C6
```

Sources: [backend/app/db/models.py:89-131]()

### AI Modification State Machine

When the AI writes to a card, the card transitions through a set of boolean flags that track whether user confirmation is still needed. This is used to gate workflow triggers (e.g., a `card.saved` workflow only fires once the user has confirmed).

**AI Modification States:**

```mermaid
stateDiagram-v2
    [*] --> "Unmodified": "Card created"
    "Unmodified" --> "AI Modified\n(needs_confirmation=true)": "AI writes content"
    "AI Modified\n(needs_confirmation=true)" --> "Confirmed\n(needs_confirmation=false)": "User saves/confirms"
    "AI Modified\n(needs_confirmation=true)" --> "Rejected": "User discards AI output"
    "Confirmed\n(needs_confirmation=false)" --> "AI Modified\n(needs_confirmation=true)": "AI re-writes"
    "Rejected" --> "Unmodified": "Card restored"
```

The three fields involved are `ai_modified`, `needs_confirmation`, and `last_modified_by` on the `Card` model.

Sources: [backend/app/db/models.py:129-131]()

---

## Card Types

A **Card Type** defines the *template* for a class of cards. It stores the default JSON schema, default AI parameters, and behavioral flags. Individual `Card` instances inherit these defaults unless they supply their own overrides.

**Core fields on `CardType`:**

[backend/app/db/models.py:68-86]()

| Field | Type | Description |
|---|---|---|
| `name` | `str` | Display name (e.g., `"角色"`, `"章节"`) |
| `model_name` | `str` | Legacy alias used for backward compatibility |
| `json_schema` | `dict` (JSON) | Default JSON Schema for all cards of this type |
| `ai_params` | `dict` (JSON) | Default AI parameters (model, prompt, temperature, etc.) |
| `is_singleton` | `bool` | If `true`, only one card of this type may exist per project |
| `built_in` | `bool` | System-defined types that ship with the application |
| `is_ai_enabled` | `bool` | Whether AI generation is available for this type |
| `editor_component` | `str` | Optional custom Vue component (e.g., `'NovelEditor'`) |
| `default_ai_context_template` | `str` | Type-level default context injection template |
| `ui_layout` | `dict` (JSON) | Optional layout hint for `SectionedForm` on the frontend |

### Schema and AI Parameter Inheritance

Both `json_schema` and `ai_params` follow a two-level inheritance model. The `CardType` sets the default, and each `Card` instance may override it with its own value. A `null` instance value means "use the type default."

**Schema and ai_params resolution:**

```mermaid
flowchart LR
    CT["CardType\n.json_schema\n.ai_params"]
    CI["Card instance\n.json_schema (nullable)\n.ai_params (nullable)"]
    EFF["Effective schema/params\nused for generation & form rendering"]

    CT -->|"fallback if instance is null"| EFF
    CI -->|"takes precedence if not null"| EFF
```

Sources: [backend/app/db/models.py:68-131]()

---

## Projects

A **Project** is the top-level container for all cards that belong to a single novel. It is represented by the `Project` SQLModel.

[backend/app/db/models.py:9-15]()

| Field | Type | Description |
|---|---|---|
| `id` | `int` | Primary key |
| `name` | `str` | Unique project name |
| `description` | `str` | Optional description |
| `cards` | `List[Card]` | All cards belonging to this project (cascade delete) |

### The `__free__` Project

A special project named `__free__` acts as the container for unstructured "idea cards" created in the **Ideas Workbench** (灵感工作台). These cards are not constrained by a project structure and can later be moved or copied into a real project.

### Project Lifecycle

When a project is created, it can optionally trigger an `onprojectcreate` workflow that auto-populates a card tree (e.g., the built-in Snowflake Writing Method workflow). When a project is deleted, the cascade delete removes all associated cards, and the knowledge graph data for that project is also cleaned up.

For the full project API, see [Projects API](#3.3) and [Projects](#2.2).

Sources: [backend/app/db/models.py:9-15]()

---

## Schema-First Design

NovelForge follows a **schema-first** principle: a JSON Schema is attached to each Card Type (and optionally overridden per card instance). This schema drives three things simultaneously:

1. **Dynamic form generation** — the frontend renders form fields from the schema using `ModelDrivenForm`.
2. **AI output validation** — the schema is compiled into a Pydantic output model at generation time, so the LLM must conform to the declared structure.
3. **Schema Studio** — users can interactively edit a card's schema in the UI and optionally push changes back to the parent Card Type.

**How the schema flows through the system:**

```mermaid
flowchart TD
    CT["CardType.json_schema\n(type-level default)"]
    CI["Card.json_schema\n(instance override, nullable)"]
    EFF["Effective Schema\n(resolved at generation / render time)"]
    MDF["ModelDrivenForm\n(Vue frontend)"]
    LLM["LLM output model\n(Pydantic, constructed at runtime)"]
    SS["Schema Studio\n(interactive editor)"]

    CT --> EFF
    CI -->|"overrides if set"| EFF
    EFF --> MDF
    EFF --> LLM
    SS -->|"edits Card.json_schema"| CI
    SS -->|"apply to type"| CT
```

The schema stored in `json_schema` follows standard JSON Schema conventions and supports `$ref` to `$defs` for reusable embedded sub-schemas. Supported field types include strings, numbers, booleans, arrays, tuples, and special `relation` embed types.

For deeper details, see [Schema System](#2.3).

Sources: [backend/app/db/models.py:68-131](), [README.md:496-523]()

---

## @DSL Context Injection

The **@DSL** is a mini-language embedded inside prompt `template` strings (stored in the `Prompt` model). It lets prompt authors reference live project data—any card or group of cards—at the moment the prompt is rendered, without hardcoding content.

[backend/app/db/models.py:58-65]()

### Reference Forms

| Syntax | What it resolves to |
|---|---|
| `@卡片标题` | Card with that exact title |
| `@self` | The card currently being processed |
| `@parent` | The parent of `@self` |
| `@type:角色卡` | All cards of type `"角色卡"` in the project |
| `@KB{name=知识库名称}` | Contents of a named `Knowledge` record (knowledge base injection) |
| `@卡片标题.content.字段名` | A specific field from a card's content |

### Filters

Filters narrow down which cards are selected when referencing by type or relative position:

| Filter | Behavior |
|---|---|
| `[previous]` | The immediately preceding sibling card |
| `[previous:global:n]` | The `n` most recent cards of the same type in global tree pre-order |
| `[sibling]` | All siblings at the same level |
| `[index=expr]` | Card at a computed index (e.g., `$self.content.volume_number - 1`) |
| `[filter:condition]` | Field-level condition (e.g., `content.level > 5`, `content.name in $self.content.entity_list`) |

### Example

To inject the three most recent chapter cards (title + full text) into a continuation prompt:

```
@type:章节正文[previous:global:3].content
```

**How @DSL resolves at runtime:**

```mermaid
flowchart LR
    PT["Prompt.template\n(raw string with @refs)"]
    PR["Context resolver\n(backend service)"]
    DB["Card / CardType\n(SQLite via SQLModel)"]
    KB["Knowledge\n(SQLite via SQLModel)"]
    RP["Rendered prompt\n(injected context)"]
    LLM["LLM API call"]

    PT --> PR
    PR -->|"query cards by title/type/position"| DB
    PR -->|"@KB{name=...} lookup"| KB
    PR --> RP
    RP --> LLM
```

For the full specification including all filter syntax and field-level selectors, see [Context Injection](#2.4).

Sources: [README.md:532-549](), [backend/app/db/models.py:58-65](), [backend/app/db/models.py:147-153]()

---

## How the Four Pillars Relate

The diagram below shows how a typical AI generation request draws on all four pillars:

```mermaid
flowchart TD
    USER["User: generate card content"]
    PROJ["Project\n(scopes the card tree)"]
    CARD["Card\n(target instance)"]
    CT["CardType\n(provides json_schema, ai_params)"]
    DSL["@DSL resolver\n(assembles context from cards + Knowledge)"]
    SCHEMA["Effective JSON Schema\n(validates LLM output)"]
    LLM["LLM (via LLMConfig)"]
    RESULT["Structured output\nwritten back to Card.content"]

    USER --> CARD
    CARD --> PROJ
    CARD --> CT
    CT -->|"json_schema"| SCHEMA
    CT -->|"ai_params"| LLM
    CARD -->|"ai_context_template / prompt_name"| DSL
    PROJ -->|"card tree data"| DSL
    DSL -->|"rendered system + user prompt"| LLM
    SCHEMA -->|"output model"| LLM
    LLM --> RESULT
    RESULT -->|"sets ai_modified=true\nneeds_confirmation=true"| CARD
```

Sources: [backend/app/db/models.py:9-131](), [README.md:70-95]()

---

