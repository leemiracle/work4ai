<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/json-render · page 20 Migration and Changelog · fetched 2026-11-19 -->

# Migration and Changelog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [apps/web/content/docs/changelog.mdx](apps/web/content/docs/changelog.mdx)
- [apps/web/tests/fixtures/docs-baseline.json](apps/web/tests/fixtures/docs-baseline.json)
- [packages/codegen/CHANGELOG.md](packages/codegen/CHANGELOG.md)
- [packages/core/CHANGELOG.md](packages/core/CHANGELOG.md)
- [packages/react-native/CHANGELOG.md](packages/react-native/CHANGELOG.md)
- [packages/react/CHANGELOG.md](packages/react/CHANGELOG.md)
- [packages/remotion/CHANGELOG.md](packages/remotion/CHANGELOG.md)
- [packages/shadcn/CHANGELOG.md](packages/shadcn/CHANGELOG.md)

</details>



This page documents breaking changes, migration guides, and version history across packages in the `json-render` monorepo. It details the evolution from early string-token patterns to structured expressions, external state management adapters, and multi-platform generative UI rendering.

**Sources:** [CHANGELOG.md:1-30](), [packages/core/CHANGELOG.md:1-50]()

---

## Current Version

The latest stable release series is **v0.21.x**, featuring synchronized package versioning across the monorepo [CHANGELOG.md:3-12](). 

- **v0.21.1**: Fixed dotted form values, strict numeric validation, and Zod 4 `s.any()` type inference [CHANGELOG.md:3-25]().
- **v0.21.0**: Introduced the `@json-render/tanstack-start` renderer and experimental `experimental_composeSpec` Jev composition APIs [CHANGELOG.md:27-44]().
- **v0.20.0**: Added named slots for React components and item-relative nested repeats (`repeat.statePath`) [CHANGELOG.md:45-73]().
- **v0.19.0**: Added `defineDirective` and the `@json-render/directives` package for `$math`, `$format`, and `$t` [CHANGELOG.md:74-88]().
- **v0.18.0**: Introduced the Devtools suite (`@json-render/devtools` and framework adapters) [CHANGELOG.md:89-109]().

**Sources:** [CHANGELOG.md:3-110](), [packages/core/CHANGELOG.md:1-20]()

---

## Version Timeline and Code Entities

The following diagram bridges natural language feature names to their corresponding code entities and package modules across version milestones.

Title: Version Evolution and Code Entities
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        N21["TanStackStartRenderer"]
        N20["NamedSlots"]
        N19["CustomDirectives"]
        N18["DevtoolsSuite"]
    end
    subgraph "CodeEntitySpace"
        C21["TanStackStart @json-render/tanstack-start"]
        C20["defineRegistry @json-render/react"]
        C19["defineDirective @json-render/core"]
        C18["JsonRenderDevtools @json-render/devtools-react"]
    end
    N21 --> C21
    N20 --> C20
    N19 --> C19
    N18 --> C18
```
**Sources:** [CHANGELOG.md:1-110](), [packages/core/CHANGELOG.md:1-60]()

---

## Breaking Changes by Version

### v0.20.0

#### Custom Renderer Bridge `executeAction` Signature Change
Custom renderer bridges implementing the core `executeAction` callback must now accept an `ActionBinding` object instead of a bare action name string [CHANGELOG.md:63-66]().

**Migration:**
Update custom renderer bridge implementations to accept `ActionBinding`:
```typescript
// Before (conceptual)
executeAction(actionName: string, params: Record<string, unknown>)

// After (conceptual)
executeAction(binding: ActionBinding)
```
**Sources:** [CHANGELOG.md:63-66]()

### v0.12.1

#### Generation Mode Names Renamed
Generation modes were renamed from `"generate"` / `"chat"` to `"standalone"` / `"inline"` [packages/core/CHANGELOG.md:66-70]().

| Old Name | New Name | Description |
|----------|----------|-------------|
| `"generate"` | `"standalone"` | JSONL-only output stream [packages/core/CHANGELOG.md:68-69]() |
| `"chat"` | `"inline"` | Mixed text and JSONL output stream [packages/core/CHANGELOG.md:68-69]() |

**Sources:** [packages/core/CHANGELOG.md:66-70]()

### v0.9.0

#### `onStateChange` Signature Changed
The `onStateChange` callback now receives an array of change entries instead of being invoked once per individual path update [packages/codegen/CHANGELOG.md:93-104]().

**Migration:**
```typescript
// Before
onStateChange?: (path: string, value: unknown) => void

// After
onStateChange?: (changes: Array<{ path: string; value: unknown }>) => void
```

#### Server-Safe Schema Imports
To support Next.js App Router (RSC), catalog schema definitions must be imported from the `/schema` subpath to prevent client-side context initialization errors [packages/codegen/CHANGELOG.md:105-108]().

**Sources:** [packages/codegen/CHANGELOG.md:76-109](), [packages/react/CHANGELOG.md:142-179]()

---

## State Management Architecture

The following diagram maps the external state store abstractions (`StateStore`) to their respective framework implementations and adapter functions.

Title: State Store Architecture and Code Entities
```mermaid
classDiagram
    class StateProvider {
        +StateStore store
        +Record initialState
        +onStateChange(changes)
    }
    class StateStore {
        <<interface>>
        +get(path)
        +set(path, value)
        +update(updates)
        +subscribe(fn)
    }
    class ZustandAdapter {
        +zustandStateStore(config)
    }
    class ReduxAdapter {
        +reduxStateStore(config)
    }
    
    StateProvider o-- StateStore : "uses"
    ZustandAdapter ..|> StateStore : "implements"
    ReduxAdapter ..|> StateStore : "implements"
```
**Sources:** [packages/codegen/CHANGELOG.md:76-92](), [packages/react/CHANGELOG.md:146-162]()

---

## New Features and Improvements

- **v0.21.0**: Added `@json-render/tanstack-start` for JSON-defined full-stack applications with SSR loaders and file routes [CHANGELOG.md:27-32]().
- **v0.20.0**: Added named slots support (`header`, `footer`, `default`) across React and multi-platform renderers [CHANGELOG.md:45-50]().
- **v0.19.0**: Introduced `defineDirective` and `@json-render/directives` for computed expressions like `$math`, `$format`, and `$t` [CHANGELOG.md:74-79]().
- **v0.18.0**: Introduced `@json-render/devtools` and associated framework adapters with shadow-DOM isolation and element picking via `data-jr-key` [CHANGELOG.md:89-95]().

**Sources:** [CHANGELOG.md:27-110](), [packages/core/CHANGELOG.md:1-50]()

---

## Package Compatibility Matrix

| Package | Peer Dependencies | Supported Versions |
|---------|-------------------|--------------------|
| `@json-render/react` | `react`, `zod` | `^19.0.0`, `^4.0.0` |
| `@json-render/vue` | `vue`, `zod` | `^3.5.0`, `^4.0.0` |
| `@json-render/svelte` | `svelte`, `zod` | `^5.0.0`, `^4.0.0` |

**Sources:** [CHANGELOG.md:1-30](), [packages/core/CHANGELOG.md:1-20]()

---

