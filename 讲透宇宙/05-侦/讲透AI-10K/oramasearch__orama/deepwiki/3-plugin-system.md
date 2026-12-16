<!-- source: DeepWiki mcp.deepwiki.com · repo oramasearch/orama · page 3 Plugin System · fetched 2026-11-19 -->

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/orama/README.md](packages/orama/README.md)
- [packages/orama/src/components/hooks.ts](packages/orama/src/components/hooks.ts)
- [packages/orama/src/components/pinning.ts](packages/orama/src/components/pinning.ts)
- [packages/orama/src/errors.ts](packages/orama/src/errors.ts)
- [packages/orama/src/methods/create.ts](packages/orama/src/methods/create.ts)
- [packages/orama/src/methods/search-hybrid.ts](packages/orama/src/methods/search-hybrid.ts)
- [packages/orama/src/methods/search-vector.ts](packages/orama/src/methods/search-vector.ts)
- [packages/orama/src/methods/serialization.ts](packages/orama/src/methods/serialization.ts)
- [packages/orama/tests/pinning.test.ts](packages/orama/tests/pinning.test.ts)
- [packages/orama/tests/search.hybrid.test.ts](packages/orama/tests/search.hybrid.test.ts)
- [packages/plugin-analytics/README.md](packages/plugin-analytics/README.md)
- [packages/plugin-data-persistence/README.md](packages/plugin-data-persistence/README.md)
- [packages/plugin-data-persistence/src/errors.ts](packages/plugin-data-persistence/src/errors.ts)
- [packages/plugin-nextra/README.md](packages/plugin-nextra/README.md)
- [packages/plugin-parsedoc/README.md](packages/plugin-parsedoc/README.md)
- [packages/plugin-pt15/src/index.ts](packages/plugin-pt15/src/index.ts)
- [packages/plugin-qps/src/index.ts](packages/plugin-qps/src/index.ts)
- [packages/plugin-qps/test/index.test.ts](packages/plugin-qps/test/index.test.ts)
- [packages/plugin-secure-proxy/README.md](packages/plugin-secure-proxy/README.md)
- [packages/plugin-vitepress/README.md](packages/plugin-vitepress/README.md)
- [packages/stemmers/README.md](packages/stemmers/README.md)
- [packages/stopwords/README.md](packages/stopwords/README.md)

</details>



## Overview

The Orama Plugin System provides two primary extension mechanisms: **component override** and **lifecycle hooks**. Plugins can replace core components (such as the index, document store, or tokenizer) with custom implementations, or inject custom logic at specific points in the document and search lifecycle.

This page documents the plugin architecture, the `OramaPlugin` interface, component override mechanisms, lifecycle hooks, and provides examples of how plugins integrate with the core engine.

For information about specific official plugins, see [Plugin Architecture](#3.1).

Sources: [packages/orama/src/methods/create.ts:100-122](), [packages/orama/src/components/hooks.ts:14-21]()

## Plugin Interface

### OramaPlugin Type

Plugins in Orama implement the `OramaPlugin` interface, which defines two optional methods:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `getComponents(schema)` | Returns components to override defaults | `Partial<ObjectComponents>` |
| Lifecycle hooks | Various hooks like `beforeInsert`, `afterSearch`, etc. | Functions registered via hook arrays |

A plugin object has a `name` property and can optionally provide:
- Component overrides via `getComponents()`
- Hook implementations that are automatically registered

### Plugin Structure

```typescript
interface OramaPlugin {
  name: string
  getComponents?: (schema: AnySchema) => Partial<ObjectComponents>
  // Lifecycle hooks are registered automatically via hook arrays
}
```

**Component Override Example** (plugin-qps):
```typescript
export function pluginQPS(): OramaPluginSync<unknown> {
  return {
    name: 'qps',
    getComponents(schema: AnySchema) {
      return qpsComponents(schema)
    }
  }
}
```

Sources: [packages/plugin-qps/src/index.ts:83-90](), [packages/orama/src/methods/create.ts:100-122]()

## Component Override Mechanism

### Replaceable Components

Orama defines several core components that plugins can replace. The `OBJECT_COMPONENTS` array defines which components are replaceable:

| Component | Purpose | Default Implementation |
|-----------|---------|------------------------|
| `tokenizer` | Text tokenization and normalization | `createTokenizer()` |
| `index` | Document indexing and search | `createIndex()` |
| `documentsStore` | Document storage | `createDocumentsStore()` |
| `sorter` | Result sorting | `createSorter()` |
| `pinning` | Result pinning rules | `createPinning()` |

### Component Registration Flow

**Diagram: Component Override During Database Creation**

```mermaid
flowchart TD
    A["create(options)"] --> B["Initialize default components"]
    B --> C["Loop through plugins"]
    C --> D{"Plugin has getComponents()?"}
    D -->|No| C
    D -->|Yes| E["Call plugin.getComponents(schema)"]
    E --> F["Get plugin components"]
    F --> G{"Component already defined?"}
    G -->|Yes| H["Throw PLUGIN_COMPONENT_CONFLICT error"]
    G -->|No| I["Merge plugin components"]
    I --> C
    C --> J["Components merged into Orama instance"]
    J --> K["Initialize data structures"]
    K --> L["Register hooks"]
    L --> M["Return Orama instance"]
```

When `create()` is called, plugins are processed in order:

1. Each plugin's `getComponents()` method is called with the schema
2. Returned components are checked for conflicts (same component defined by multiple plugins)
3. Plugin components override defaults
4. The merged components are used to initialize the database

**Conflict Detection**: If multiple plugins try to override the same component, an error is thrown:

```
PLUGIN_COMPONENT_CONFLICT: The component "index" is already defined. 
The plugin "plugin-name" is trying to redefine it.
```

Sources: [packages/orama/src/methods/create.ts:100-122](), [packages/orama/src/components/hooks.ts:14](), [packages/orama/src/errors.ts:47]()

### Example: Plugin QPS Component Override

The QPS plugin (`@orama/plugin-qps`) demonstrates component override by replacing the default `index` component:

**Plugin Structure**:
```typescript
function qpsComponents(schema: AnySchema): Partial<ObjectComponents> {
  return {
    index: {
      create: function create() { /* custom implementation */ },
      insert: function insert(...) { /* custom implementation */ },
      remove: function remove(...) { /* custom implementation */ },
      search: function search(...) { /* custom implementation */ },
      searchByWhereClause: function searchByWhereClause(...) { /* custom implementation */ },
      getSearchableProperties: function(...) { /* custom implementation */ },
      load: function load(...) { /* custom implementation */ },
      save: function save(...) { /* custom implementation */ }
    }
  }
}
```

The QPS index component:
- Replaces string indexing with a RadixTree-based approach optimized for descriptive text
- Delegates non-string types (numbers, booleans, etc.) to default implementations
- Provides custom search algorithms with different performance characteristics

Sources: [packages/plugin-qps/src/index.ts:92-350]()

## Lifecycle Hooks

### Available Hooks

Orama provides lifecycle hooks that allow plugins to inject custom logic at specific execution points. The `AVAILABLE_PLUGIN_HOOKS` constant defines all available hooks:

| Hook | Execution Point | Parameters | Use Case |
|------|-----------------|------------|----------|
| `beforeInsert` | Before a document is inserted | `(orama, id, doc)` | Modify document, generate embeddings |
| `afterInsert` | After a document is inserted | `(orama, id, doc)` | Trigger side effects, logging |
| `beforeRemove` | Before a document is removed | `(orama, id)` | Cleanup, validation |
| `afterRemove` | After a document is removed | `(orama, id)` | Logging, cache invalidation |
| `beforeUpdate` | Before a document is updated | `(orama, id, doc)` | Modify document |
| `afterUpdate` | After a document is updated | `(orama, id, doc)` | Index recalculation |
| `beforeSearch` | Before a search is executed | `(orama, params, language)` | Modify query, generate embeddings |
| `afterSearch` | After a search is executed | `(orama, params, language, results)` | Send analytics, modify results |
| `beforeInsertMultiple` | Before batch insert | `(orama, docs)` | Batch preprocessing |
| `afterInsertMultiple` | After batch insert | `(orama, docs)` | Batch post-processing |
| `afterCreate` | After database creation | `(orama)` | Initialize plugin state |

### Hook Registration

Hooks are automatically registered when plugins are passed to `create()`:

**Diagram: Hook Registration Flow**

```mermaid
flowchart TD
    A["create(options)"] --> B["Merge plugin components"]
    B --> C["Initialize data structures"]
    C --> D["Loop through AVAILABLE_PLUGIN_HOOKS"]
    D --> E["For each hook type"]
    E --> F["Call getAllPluginsByHook(orama, hookType)"]
    F --> G["Collect all plugin functions for this hook"]
    G --> H["Append to orama[hookType] array"]
    H --> D
    D --> I["Execute afterCreate hooks"]
    I --> J["Return Orama instance"]
```

Plugins expose hooks by implementing them as methods. During `create()`, these hooks are collected and stored in arrays on the Orama instance:

```typescript
for (const hook of AVAILABLE_PLUGIN_HOOKS) {
  orama[hook] = (orama[hook] ?? []).concat(getAllPluginsByHook(orama, hook))
}
```

### Hook Execution

Hooks are executed in registration order. The execution can be synchronous or asynchronous:

**Synchronous Execution**: If no hooks are async, they execute synchronously in a loop.

**Asynchronous Execution**: If any hook is async, all hooks are awaited sequentially.

**Example: beforeSearch Hook Execution**

```typescript
async function executeSearchAsync(): Promise<Results<ResultDocument>> {
  if (orama.beforeSearch) {
    await runBeforeSearch(orama.beforeSearch, orama, params, language)
  }
  
  const results = performSearchLogic()
  
  if (orama.afterSearch) {
    await runAfterSearch(orama.afterSearch, orama, params, language, results)
  }
  
  return results
}
```

The `runBeforeSearch()` function iterates through all registered hooks:

```typescript
export function runBeforeSearch<T extends AnyOrama>(
  hooks: BeforeSearch<T>[],
  db: T,
  params: SearchParams<T, TypedDocument<any>>,
  language: string | undefined
): Promise<void> | void {
  const needAsync = hooks.some(isAsyncFunction)
  if (needAsync) {
    return (async () => {
      for (const hook of hooks) {
        await hook(db, params, language)
      }
    })()
  } else {
    for (const hook of hooks) {
      hook(db, params, language)
    }
  }
}
```

Sources: [packages/orama/src/methods/create.ts:208-215](), [packages/orama/src/components/hooks.ts:89-107](), [packages/orama/src/methods/search-hybrid.ts:82-94]()

### Example: Embeddings Plugin Hook Usage

The `@orama/plugin-embeddings` plugin demonstrates hook usage without component override. It uses `beforeInsert` and `beforeSearch` hooks to generate embeddings:

**beforeInsert Hook**: Generates embeddings for document properties and stores them in the specified vector field.

**beforeSearch Hook**: When `mode` is `'vector'` or `'hybrid'`, generates an embedding for the search term and injects it into the search parameters.

This allows the plugin to add vector search capabilities without replacing any core components.

Sources: [README.md:173-217](), [packages/orama/README.md:173-214]()

## Plugin Execution Flow

### Search Pipeline with Hooks

**Diagram: Search Execution with Plugin Hooks**

```mermaid
flowchart TD
    A["search(db, params)"] --> B{"beforeSearch hooks exist?"}
    B -->|Yes| C["Execute beforeSearch hooks sequentially"]
    B -->|No| D["Start search logic"]
    C --> D
    D --> E["innerHybridSearch / innerFullTextSearch / innerVectorSearch"]
    E --> F["Merge and rank results"]
    F --> G["applyPinningRules"]
    G --> H["Calculate facets if requested"]
    H --> I["Apply grouping if requested"]
    I --> J["Apply pagination (offset, limit)"]
    J --> K["Fetch documents from documentsStore"]
    K --> L["removeVectorsFromHits if needed"]
    L --> M{"afterSearch hooks exist?"}
    M -->|Yes| N["Execute afterSearch hooks sequentially"]
    M -->|No| O["Return results"]
    N --> O
```

This flow shows how hooks integrate into the search pipeline:
1. `beforeSearch` hooks execute before any search logic
2. Core search logic executes (with potential custom components)
3. `afterSearch` hooks execute after results are prepared
4. Results are returned

Sources: [packages/orama/src/methods/search-hybrid.ts:82-103](), [packages/orama/src/components/hooks.ts:67-87]()

### Insert Pipeline with Hooks

**Diagram: Document Insert with Plugin Hooks**

```mermaid
flowchart TD
    A["insert(db, doc)"] --> B{"beforeInsert hooks exist?"}
    B -->|Yes| C["Execute beforeInsert hooks"]
    B -->|No| D["Validate document against schema"]
    C --> D
    D --> E["Get or assign document ID"]
    E --> F["Store document in documentsStore"]
    F --> G["Index document properties"]
    G --> H["Update sorting structures"]
    H --> I{"afterInsert hooks exist?"}
    I -->|Yes| J["Execute afterInsert hooks"]
    I -->|No| K["Return document ID"]
    J --> K
```

The insert pipeline demonstrates:
1. `beforeInsert` hooks can modify the document (e.g., generate embeddings)
2. Core insert logic stores and indexes the document
3. `afterInsert` hooks can trigger side effects (e.g., analytics)

Sources: [packages/orama/src/methods/create.ts:176-195]()

## Plugin Examples

### Component Override: QPS Plugin

The QPS plugin (`@orama/plugin-qps`) demonstrates pure component override without using hooks. It replaces the default index component with a custom RadixTree-based implementation optimized for string search:

**Key Implementation Details**:

| Method | Purpose | Custom Behavior |
|--------|---------|-----------------|
| `create()` | Initialize index structure | Creates `QPSIndex` with RadixTree nodes for strings |
| `insert()` | Insert document values | Uses `insertString()` for strings, delegates to default for other types |
| `remove()` | Remove document values | Uses `removeString()` for strings, delegates to default for other types |
| `search()` | Execute search | Custom search algorithm via `searchString()` |
| `searchByWhereClause()` | Filter by WHERE conditions | Custom string filtering, delegates non-strings to default |

**Selective Override**: The QPS plugin only overrides string indexing. For other data types (numbers, booleans, geopoints, vectors), it delegates to the default `Index` implementation:

```typescript
if (!(schemaType === 'string' || schemaType === 'string[]')) {
  return Index.insert(
    implementation as unknown as IIndex<Index.Index>,
    indexDatastorage as unknown as Index.Index,
    prop, id, internalId, value, schemaType, language, tokenizer, docsCount
  )
}
```

**Save/Load Support**: The plugin implements custom serialization for its RadixTree structures while using default serialization for non-string indexes.

Sources: [packages/plugin-qps/src/index.ts:92-350]()

### Hook Usage: Analytics Plugin

The `@orama/plugin-analytics` plugin demonstrates hook-only usage via the `afterSearch` hook to send search telemetry without modifying core components:

**Configuration**:
```javascript
import { pluginAnalytics } from '@orama/plugin-analytics'

const db = await create({
  schema: { /* ... */ },
  plugins: [
    pluginAnalytics({
      apiKey: '<API-KEY>',
      endpoint: '<ENDPOINT>'
    })
  ]
})
```

**Behavior**: After each search completes, the plugin sends analytics data to a configured endpoint. This happens asynchronously without affecting search performance or results.

Sources: [packages/plugin-analytics/README.md:13-29]()

### Hook Usage: Secure Proxy Plugin

The `@orama/plugin-secure-proxy` plugin uses multiple hooks to provide AI-powered features:

**beforeInsert Hook**: Generates embeddings for documents by calling a secure API endpoint.

**beforeSearch Hook**: When vector or hybrid search is requested, generates embeddings for the search term.

**Configuration**:
```javascript
import { pluginSecureProxy } from '@orama/plugin-secure-proxy'

const db = await create({
  schema: {
    title: 'string',
    description: 'string',
    embeddings: 'vector[384]'
  },
  plugins: [
    pluginSecureProxy({
      apiKey: 'xyz',
      embeddings: {
        defaultProperty: 'embeddings',
        model: 'orama/gte-small',
        onInsert: {
          generate: true,
          properties: ['title', 'description']
        }
      },
      chat: {
        model: 'openai/gpt-4o'
      }
    })
  ]
})
```

The plugin enables:
- Automatic embedding generation at insert-time
- Automatic embedding generation at search-time for vector/hybrid searches
- Chat/RAG capabilities via answer sessions

Sources: [packages/plugin-secure-proxy/README.md:13-41](), [README.md:222-262]()

## Writing Custom Plugins

### Basic Plugin Structure

A minimal plugin requires only a `name` property:

```typescript
export function myPlugin(): OramaPlugin {
  return {
    name: 'my-plugin'
  }
}
```

### Adding Component Override

To override components, implement `getComponents()`:

```typescript
export function myPlugin(): OramaPlugin {
  return {
    name: 'my-plugin',
    getComponents(schema: AnySchema) {
      return {
        tokenizer: {
          tokenize(text: string, language?: string): string[] {
            // Custom tokenization logic
            return text.toLowerCase().split(/\s+/)
          },
          language: 'custom'
        }
      }
    }
  }
}
```

### Adding Lifecycle Hooks

Hooks are implemented as methods on the plugin object. During `create()`, Orama automatically detects and registers them:

```typescript
export function myPlugin(): OramaPlugin {
  return {
    name: 'my-plugin',
    
    async beforeInsert(orama, id, doc) {
      // Modify document before insertion
      doc.timestamp = Date.now()
    },
    
    async afterSearch(orama, params, language, results) {
      // Send analytics after search
      console.log(`Search for "${params.term}" returned ${results.count} results`)
    }
  }
}
```

### Plugin Composition

Multiple plugins can be used together. They are processed in order, and their hooks execute in registration order:

```typescript
const db = create({
  schema: { /* ... */ },
  plugins: [
    pluginQPS(),         // Component override: custom index
    pluginAnalytics(),   // Hook: afterSearch for telemetry
    pluginEmbeddings()   // Hooks: beforeInsert, beforeSearch for vectors
  ]
})
```

**Execution Order**:
1. Component overrides are merged (conflicts throw errors)
2. Hooks from all plugins are collected
3. During operations, hooks execute in plugin registration order

Sources: [packages/orama/src/methods/create.ts:100-122](), [packages/orama/src/methods/create.ts:208-210]()

## Official Plugins

Orama provides several official plugins for common use cases:

### Indexing Algorithm Plugins

| Plugin | Description | Override |
|--------|-------------|----------|
| `@orama/plugin-qps` | RadixTree-based indexing for descriptive text | `index` component |
| `@orama/plugin-pt15` | Position-based storage indexing | `index` component |

See [Indexing Algorithm Plugins](#3.4) for details.

### Feature Plugins

| Plugin | Description | Mechanism |
|--------|-------------|-----------|
| `@orama/plugin-embeddings` | Local embedding generation via TensorFlow.js | `beforeInsert`, `beforeSearch` hooks |
| `@orama/plugin-secure-proxy` | Secure AI integration (embeddings, chat) | `beforeInsert`, `beforeSearch` hooks |
| `@orama/plugin-analytics` | Search telemetry collection | `afterSearch` hook |
| `@orama/plugin-match-highlight` | Search result highlighting | Result post-processing |

See [Embeddings Plugin](#3.6), [Secure Proxy Plugin](#6.3), [Analytics Plugin](#3.7), [Match Highlighting](#3.9) for details.

### Data Management Plugins

| Plugin | Description | Mechanism |
|--------|-------------|-----------|
| `@orama/plugin-data-persistence` | Index serialization (msgpack, dpack, seqproto) | Extends `save()`/`load()` |
| `@orama/plugin-parsedoc` | HTML/Markdown parsing for indexing | Document preprocessing |

See [Data Persistence](#3.5), [Document Parsing](#3.8) for details.

### Framework Integration Plugins

| Plugin | Description |
|--------|-------------|
| `@orama/plugin-docusaurus-v3` | Docusaurus v3 integration |
| `@orama/plugin-vitepress` | VitePress integration |
| `@orama/plugin-astro` | Astro integration |
| `@orama/plugin-nextra` | Nextra integration |

See [Docusaurus Integration](#3.2), [Framework Plugins](#3.3) for details.

Sources: [README.md:270-282]()

## Summary

The Orama Plugin System provides a flexible and extensible architecture for enhancing the core search engine functionality. Through various plugin categories, Orama can be integrated with different web frameworks, enhanced with additional features, and extended with data management capabilities.

For more information about specific plugins, please refer to the relevant documentation pages:
- For Docusaurus integration, see [Docusaurus Integration](#3.1)
- For VitePress integration, see [Vitepress Integration](#3.2)
- For match highlighting, see [Match Highlighting](#3.3)
- For data persistence, see [Data Persistence](#3.4)
- For embeddings generation, see [Embeddings Generation](#3.5)

Sources: [package.json:1-81]()

---

