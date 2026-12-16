<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/agent-skills · page 8 composition-patterns Skill · fetched 2026-11-19 -->

# composition-patterns Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/composition-patterns/AGENTS.md](skills/composition-patterns/AGENTS.md)
- [skills/composition-patterns/SKILL.md](skills/composition-patterns/SKILL.md)
- [skills/react-native-skills/SKILL.md](skills/react-native-skills/SKILL.md)

</details>



This page covers the `composition-patterns` skill: its purpose, trigger conditions, rule categories, directory layout, and how its rules are compiled into the `AGENTS.md` output that agents consume. For details on the shared build system that compiles this skill alongside `react-best-practices` and `react-native-skills`, see [Build System and Test Generation](#4.10). For broader context on the skill format itself, see [Skill Anatomy](#3.2).

---

## Purpose

The `composition-patterns` skill teaches agents to replace boolean prop proliferation with compound components, state lifting, and context-based dependency injection. It targets situations where a component accumulates boolean flags (`isThread`, `isEditing`, `isDMThread`) that double the number of possible states with each addition. The skill's core principle: **composition over conditionals**.

The skill is registered in the build system under the key `'composition-patterns'` and produces a single compiled document (`AGENTS.md`) from individual rule files in `rules/`.

Sources: [skills/composition-patterns/SKILL.md:1-13](), [skills/composition-patterns/AGENTS.md:15-18]()

---

## Trigger Conditions

The agent loads and applies this skill when any of the following are true:

| Trigger Context | Examples |
|---|---|
| Refactoring components | "This component has too many props", "clean up this component" |
| Building component libraries | "Make this reusable", "design a flexible API" |
| Designing APIs | "How should I structure this?", "review component architecture" |
| Reviewing existing code | "Is this pattern good?", "audit this component" |
| Working with React primitives | Compound components, context providers, render props |

Sources: [skills/composition-patterns/SKILL.md:24-30]()

---

## Skill Directory Layout

**Diagram: composition-patterns directory structure mapped to code entities**

```mermaid
graph TD
    ROOT["skills/composition-patterns/"]

    ROOT --> SKILL["SKILL.md\nfrontmatter: name=vercel-composition-patterns\nversion=1.0.0"]
    ROOT --> META["metadata.json\nversion · organization · date · abstract"]
    ROOT --> AGENTS["AGENTS.md\n(compiled output — do not edit directly)"]
    ROOT --> RULES["rules/"]

    RULES --> SEC["_sections.md\nsection titles · impact levels\n(build input only)"]
    RULES --> R1["architecture-avoid-boolean-props.md"]
    RULES --> R2["architecture-compound-components.md"]
    RULES --> R3["state-decouple-implementation.md"]
    RULES --> R4["state-context-interface.md"]
    RULES --> R5["state-lift-state.md"]
    RULES --> R6["patterns-explicit-variants.md"]
    RULES --> R7["patterns-children-over-render-props.md"]
    RULES --> R8["react19-no-forwardref.md"]

    META --> AGENTS
    RULES --> AGENTS
```

Sources: [skills/composition-patterns/SKILL.md:1-90](), [skills/composition-patterns/AGENTS.md:1-35](), [packages/react-best-practices-build/src/config.ts:71-85]()

---

## Rule Categories

The skill is divided into four sections. The build system maps filename prefixes to section numbers via the `sectionMap` in `config.ts`.

| # | Section | Prefix | Impact | Rule Count |
|---|---|---|---|---|
| 1 | Component Architecture | `architecture-` | HIGH | 2 |
| 2 | State Management | `state-` | MEDIUM | 3 |
| 3 | Implementation Patterns | `patterns-` | MEDIUM | 2 |
| 4 | React 19 APIs | `react19-` | MEDIUM | 1 |

The `sectionMap` entry in `config.ts` that drives this grouping:

```typescript
// From packages/react-best-practices-build/src/config.ts
architecture: 1,
state: 2,
patterns: 3,
react19: 4,
```

Sources: [packages/react-best-practices-build/src/config.ts:79-84](), [skills/composition-patterns/SKILL.md:34-39]()

---

## Build Pipeline Integration

The `composition-patterns` skill is one of three skills compiled by the `react-best-practices-build` package. The `SkillConfig` for this skill points the builder at its `rules/` directory and writes output to `AGENTS.md`.

**Diagram: build pipeline for composition-patterns**

```mermaid
flowchart LR
    CLI["tsx src/build.ts\n--skill=composition-patterns"]
    CONFIG["SKILLS[composition-patterns]\nSkillConfig in config.ts"]
    READDIR["readdir(rulesDir)\nfilter *.md\nexclude _sections.md\nsort alphabetically"]
    PARSER["parseRuleFile()\nfrontmatter: title · impact\nimpactDescription · tags"]
    SECTION["_sections.md\nsection titles · impacts"]
    META["metadata.json\nversion=1.0.0 · org=Engineering"]
    GROUP["Group by sectionMap prefix\narchitecture→1 state→2\npatterns→3 react19→4"]
    OUTPUT["skills/composition-patterns/AGENTS.md"]

    CLI --> CONFIG
    CONFIG --> READDIR
    READDIR --> PARSER
    SECTION --> GROUP
    PARSER --> GROUP
    META --> OUTPUT
    GROUP --> OUTPUT
```

Sources: [packages/react-best-practices-build/src/config.ts:71-85](), [skills/composition-patterns/AGENTS.md:1-12]()

---

## Section 1: Component Architecture (HIGH)

This section contains the two highest-priority rules that establish the foundational composition approach. For details, see [Component Architecture](#8.2).

### 1.1 — `architecture-avoid-boolean-props`
Each boolean prop doubles the number of possible states. The rule prohibits props like `isThread`, `isEditing`, and `isDMThread`, requiring replacement with distinct composed variants.

**Diagram: boolean prop proliferation vs. composition**

```mermaid
graph LR
    subgraph "Incorrect: boolean prop model"
        A["Composer\nisThread\nisDMThread\nisEditing\nisForwarding"] --> B["2^4 = 16 possible states\nmany invalid combinations"]
    end

    subgraph "Correct: composition model"
        C["ChannelComposer"] --> F["Composer.Frame\n+ Composer.Input\n+ Composer.Footer"]
        D["ThreadComposer"] --> G["Composer.Frame\n+ Composer.Input\n+ AlsoSendToChannelField\n+ Composer.Footer"]
        E["EditComposer"] --> H["Composer.Frame\n+ Composer.Input\n+ Composer.CancelEdit\n+ Composer.SaveEdit"]
    end
```

### 1.2 — `architecture-compound-components`
Complex components are exported as a plain object (`Composer`) containing sub-components like `Composer.Frame` and `Composer.Input`. These pieces share data via a `ComposerContext`.

Sources: [skills/composition-patterns/AGENTS.md:45-252]()

---

## Section 2: State Management (MEDIUM)

Three rules govern how state is isolated in provider components and exposed through a generic interface. For details, see [State Management and Context](#8.3).

### 2.1 — `state-decouple-implementation`
The provider component is the single place that knows the state implementation. UI sub-components consume only `ComposerContext`.

### 2.2 — `state-context-interface`
Defines `ComposerContextValue` as three separate interfaces: `ComposerState`, `ComposerActions`, and `ComposerMeta`. This makes the context a contract rather than an implementation.

### 2.3 — `state-lift-state`
State must be lifted into a dedicated provider so sibling components can access it, avoiding `useEffect` sync anti-patterns.

Sources: [skills/composition-patterns/AGENTS.md:263-698]()

---

## Section 3: Implementation Patterns (MEDIUM)

Documented implementation pattern rules. For details, see [Implementation Patterns](#8.4).

### 3.1 — `patterns-explicit-variants`
Rather than one component configured by boolean flags, each usage context gets its own named component like `ThreadComposer` or `EditMessageComposer`.

### 3.2 — `patterns-children-over-render-props`
Use `children` for structural composition (e.g., footers, headers). Use render props only when the parent must pass data back to the child.

Sources: [skills/composition-patterns/AGENTS.md:707-893]()

---

## Section 4: React 19 APIs (MEDIUM)

Documented React 19 API changes. For details, see [React 19 API Changes](#8.5).

### 4.1 — `react19-no-forwardref`
In React 19+, `ref` is a regular prop, making `forwardRef` obsolete. Additionally, the `use()` hook replaces `useContext()` for more flexible, conditional context consumption.

Sources: [skills/composition-patterns/AGENTS.md:896-939]()

---

## Config Entry

The `SkillConfig` object for this skill in the build system:

| Field | Value |
|---|---|
| `name` | `'composition-patterns'` |
| `title` | `'React Composition Patterns'` |
| `skillDir` | `skills/composition-patterns` |
| `outputFile` | `skills/composition-patterns/AGENTS.md` |
| `sectionMap` | `{ architecture:1, state:2, patterns:3, react19:4 }` |

Sources: [packages/react-best-practices-build/src/config.ts:71-85]()

---

## Rule Inventory

| Rule ID | File prefix | Section | Impact |
|---|---|---|---|
| 1.1 Avoid Boolean Prop Proliferation | `architecture-avoid-boolean-props` | Component Architecture | CRITICAL |
| 1.2 Use Compound Components | `architecture-compound-components` | Component Architecture | HIGH |
| 2.1 Decouple State Management from UI | `state-decouple-implementation` | State Management | MEDIUM |
| 2.2 Define Generic Context Interfaces | `state-context-interface` | State Management | MEDIUM |
| 2.3 Lift State into Provider Components | `state-lift-state` | State Management | MEDIUM |
| 3.1 Create Explicit Component Variants | `patterns-explicit-variants` | Implementation Patterns | MEDIUM |
| 3.2 Prefer Composing Children Over Render Props | `patterns-children-over-render-props` | Implementation Patterns | MEDIUM |
| 4.1 React 19 API Changes | `react19-no-forwardref` | React 19 APIs | MEDIUM |

Sources: [skills/composition-patterns/SKILL.md:43-70](), [skills/composition-patterns/AGENTS.md:22-35]()

---

