<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/agent-skills · page 4 react-best-practices Skill · fetched 2026-11-19 -->

# react-best-practices Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/react-best-practices-build/test-cases.json](packages/react-best-practices-build/test-cases.json)
- [skills/react-best-practices/AGENTS.md](skills/react-best-practices/AGENTS.md)
- [skills/react-best-practices/SKILL.md](skills/react-best-practices/SKILL.md)
- [skills/react-best-practices/rules/bundle-analyzable-paths.md](skills/react-best-practices/rules/bundle-analyzable-paths.md)
- [skills/react-best-practices/rules/js-request-idle-callback.md](skills/react-best-practices/rules/js-request-idle-callback.md)
- [skills/react-best-practices/rules/rendering-usetransition-loading.md](skills/react-best-practices/rules/rendering-usetransition-loading.md)
- [skills/react-best-practices/rules/server-hoist-static-io.md](skills/react-best-practices/rules/server-hoist-static-io.md)
- [skills/react-best-practices/rules/server-parallel-nested-fetching.md](skills/react-best-practices/rules/server-parallel-nested-fetching.md)

</details>



The `react-best-practices` skill is a compiled instructional skill located at `skills/react-best-practices/`. It packages over 40 rules across 8 priority-based categories for AI agents to use when reviewing, refactoring, or generating React and Next.js code.

This is the top-level page for the skill. Sub-pages cover each rule category in detail:

- **[Skill Overview and Rule Categories](#4.1)** — trigger conditions, full category listing
- **[Eliminating Waterfalls (CRITICAL)](#4.2)** — `async-*` rules
- **[Bundle Size Optimization (CRITICAL)](#4.3)** — `bundle-*` rules
- **[Server-Side Performance (HIGH)](#4.4)** — `server-*` rules
- **[Client-Side Data Fetching (MEDIUM-HIGH)](#4.5)** — `client-*` rules
- **[Re-render Optimization (MEDIUM)](#4.6)** — `rerender-*` rules
- **[Rendering Performance (MEDIUM)](#4.7)** — `rendering-*` rules
- **[JavaScript Performance (LOW-MEDIUM)](#4.8)** — `js-*` rules
- **[Advanced Patterns (LOW)](#4.9)** — `advanced-*` rules
- **[Build System and Test Generation](#4.10)** — how `AGENTS.md` is compiled

For information about all skills in the repository, see [Overview (page 1)]. For the framework that loads and invokes skills, see [Agent Skills Framework (page 3)].

## Summary

| Property | Value |
|---|---|
| Skill directory | `skills/react-best-practices/` |
| `SKILL.md` name | `vercel-react-best-practices` |
| Rule count | 40+ rules across 8 categories |
| Primary output | `skills/react-best-practices/AGENTS.md` |
| Source rules | `skills/react-best-practices/rules/*.md` |
| Build package | `packages/react-best-practices-build/` |
| Skill type | Compiled instructional (rules baked into `AGENTS.md` at build time) |

**Primary trigger conditions** (from `SKILL.md` description field):
- Writing new React components or Next.js pages
- Implementing data fetching (client or server-side)
- Reviewing code for performance issues
- Refactoring existing React/Next.js code
- Optimizing bundle size or load times

Sources: [skills/react-best-practices/SKILL.md:1-21](), [skills/react-best-practices/AGENTS.md:1-17]()

## Skill File Structure

The skill uses the rules-based pattern: individual rule markdown files are the source of truth and are compiled into `AGENTS.md` by the build tool.

**Skill directory layout: `skills/react-best-practices/`**

Title: React Best Practices File Structure
```mermaid
graph TD
    skilldir["skills/react-best-practices/"]
    skilldir --> SKILLMD["SKILL.md\nfrontmatter: name, description, license\nquick-reference rule index by ID"]
    skilldir --> AGENTSMD["AGENTS.md\ngenerated: all rules compiled inline\nversion 1.0.0 · Vercel Engineering"]
    skilldir --> metajson["metadata.json\nversion · organization · date · abstract"]
    skilldir --> rulesdir["rules/"]
    rulesdir --> templatemd["_template.md\nrule authoring template"]
    rulesdir --> sectionsmd["_sections.md\nsection titles and intro text"]
    rulesdir --> asyncfiles["async-*.md\nEliminating Waterfalls"]
    rulesdir --> bundlefiles["bundle-*.md\nBundle Size Optimization"]
    rulesdir --> serverfiles["server-*.md\nServer-Side Performance"]
    rulesdir --> clientfiles["client-*.md\nClient-Side Data Fetching"]
    rulesdir --> rerenderfiles["rerender-*.md\nRe-render Optimization"]
    rulesdir --> renderingfiles["rendering-*.md\nRendering Performance"]
    rulesdir --> jsfiles["js-*.md\nJavaScript Performance"]
    rulesdir --> advancedfiles["advanced-*.md\nAdvanced Patterns"]
```

**File roles:**

| File | Role | Audience |
|---|---|---|
| `SKILL.md` | Agent metadata, trigger description, quick-reference rule IDs | Agent discovery phase |
| `AGENTS.md` | All rules compiled with examples and metrics | Agent execution phase |
| `rules/*.md` | Individual rule source files (frontmatter + code examples) | Build system input |
| `metadata.json` | Version, author, abstract — injected into `AGENTS.md` header | Build system |
| `_sections.md` | Section titles and introductory text for each category | Build system |
| `test-cases.json` | Extracted incorrect/correct code pairs for LLM evaluation | Testing |

`SKILL.md` is intentionally lightweight — it holds the `name` and `description` fields used for trigger matching, plus a quick-reference table of all rule IDs. Full rule content lives in `AGENTS.md`, which agents load only after the skill is triggered.

Sources: [skills/react-best-practices/SKILL.md:1-137](), [skills/react-best-practices/AGENTS.md:1-21](), [skills/react-best-practices/AGENTS.md:22-88]()

## Rule Categories

Rules are organized into 8 categories based on performance impact. Each category has a filename prefix used to sort rules during the build process.

**Category overview:**

| # | Impact | Category | File prefix | Wiki sub-page |
|---|---|---|---|---|
| 1 | CRITICAL | Eliminating Waterfalls | `async-` | [4.2] |
| 2 | CRITICAL | Bundle Size Optimization | `bundle-` | [4.3] |
| 3 | HIGH | Server-Side Performance | `server-` | [4.4] |
| 4 | MEDIUM-HIGH | Client-Side Data Fetching | `client-` | [4.5] |
| 5 | MEDIUM | Re-render Optimization | `rerender-` | [4.6] |
| 6 | MEDIUM | Rendering Performance | `rendering-` | [4.7] |
| 7 | LOW-MEDIUM | JavaScript Performance | `js-` | [4.8] |
| 8 | LOW | Advanced Patterns | `advanced-` | [4.9] |

**Rule ID convention:** `<file-prefix>-<descriptive-name>`, e.g.:

- `async-parallel` → "Promise.all() for Independent Operations" [skills/react-best-practices/AGENTS.md:28-28]()
- `bundle-barrel-imports` → "Avoid Barrel File Imports" [skills/react-best-practices/AGENTS.md:31-31]()
- `server-cache-react` → "Per-Request Deduplication with React.cache()" [skills/react-best-practices/AGENTS.md:46-46]()
- `rerender-functional-setstate` → "Use Functional setState Updates" [skills/react-best-practices/AGENTS.md:64-64]()

Sources: [skills/react-best-practices/SKILL.md:23-117](), [skills/react-best-practices/AGENTS.md:21-88]()

## Rule File Format

Each file in `rules/*.md` uses a standardized structure. The build tool's `parseRuleFile()` function extracts frontmatter fields and identifies code block examples by their heading labels.

Title: Rule Source File Structure
```mermaid
graph TD
    A["rules/async-parallel.md"]
    A --> FM["YAML frontmatter\ntitle: string\nimpact: CRITICAL|HIGH|MEDIUM|LOW|LOW-MEDIUM|MEDIUM-HIGH\nimpactDescription: string\ntags: string[]"]
    A --> H2["## Rule Title heading"]
    A --> Body["Explanation prose"]
    A --> Incorrect["Section headed 'Incorrect:'\ncode block with language tag\nexplanation text"]
    A --> Correct["Section headed 'Correct:'\ncode block with language tag\nexplanation text"]
    A --> Refs["Reference: URL"]
```

The `extract-tests` script reads the same rule files and emits `test-cases.json` with one entry per `Incorrect`/`Correct` pair.

Sources: [skills/react-best-practices/rules/server-hoist-static-io.md:1-10](), [skills/react-best-practices/rules/rendering-usetransition-loading.md:1-8](), [packages/react-best-practices-build/test-cases.json:1-10]()

## Agent Consumption Pattern

The skill uses the standard two-phase loading pattern.

Title: Agent Consumption Workflow
```mermaid
sequenceDiagram
    participant User
    participant Agent
    participant SKILLmd["SKILL.md"]
    participant AGENTSmd["AGENTS.md"]

    User->>Agent: "Review this component for performance"

    Note over Agent,SKILLmd: Discovery phase (startup)
    Agent->>SKILLmd: "Read name + description"
    SKILLmd-->>Agent: "name: vercel-react-best-practices\ndescription: ...React/Next.js code..."
    Agent->>Agent: "Trigger match: performance review task"

    Note over Agent,AGENTSmd: Execution phase (on trigger)
    Agent->>AGENTSmd: "Load full compiled guide"
    AGENTSmd-->>Agent: "Abstract + ToC + 40+ rules with examples"
    Agent->>Agent: "Apply rules in priority order\nCRITICAL first, LOW last"
    Agent->>User: "Issues found:\nasync-parallel: use Promise.all()\nbundle-barrel-imports: use direct imports"
```

Sources: [skills/react-best-practices/SKILL.md:1-8](), [skills/react-best-practices/AGENTS.md:1-88]()

## Build System Overview

The `packages/react-best-practices-build/` package compiles `rules/*.md` into `AGENTS.md` and `test-cases.json`.

Title: Build Pipeline for React Best Practices
```mermaid
flowchart LR
    rulesDir["rules/*.md\nSource files"]
    sectionsmd["rules/_sections.md\nSection titles"]
    metajson["metadata.json\nVersion 1.0.0"]
    parser["parseRuleFile()\nparser.ts"]
    generator["generateMarkdown()\nbuild.ts"]
    AGENTSmd["AGENTS.md\nCompiled output"]
    extractTests["extractTests()\nextract-tests.ts"]
    testjson["test-cases.json"]

    rulesDir --> parser
    parser --> generator
    sectionsmd --> generator
    metajson --> generator
    generator --> AGENTSmd
    parser --> extractTests
    extractTests --> testjson
```

Full documentation of the build system is in [4.10 Build System and Test Generation].

Sources: [packages/react-best-practices-build/test-cases.json:1-10](), [skills/react-best-practices/AGENTS.md:1-18]()

---

