<!-- source: DeepWiki mcp.deepwiki.com · repo oramasearch/orama · page 6 Orama Cloud Integration · fetched 2026-11-19 -->

# Orama Cloud Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/plugin-docusaurus-v3/.npmrc](packages/plugin-docusaurus-v3/.npmrc)
- [packages/plugin-docusaurus-v3/src/index.ts](packages/plugin-docusaurus-v3/src/index.ts)
- [packages/plugin-docusaurus-v3/src/theme/SearchBar/index.tsx](packages/plugin-docusaurus-v3/src/theme/SearchBar/index.tsx)
- [packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts](packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts)
- [packages/plugin-docusaurus-v3/src/theme/SearchBar/utils.ts](packages/plugin-docusaurus-v3/src/theme/SearchBar/utils.ts)
- [packages/plugin-docusaurus-v3/src/types.ts](packages/plugin-docusaurus-v3/src/types.ts)
- [packages/plugin-docusaurus-v3/src/utils.ts](packages/plugin-docusaurus-v3/src/utils.ts)
- [packages/plugin-docusaurus-v3/tsconfig.json](packages/plugin-docusaurus-v3/tsconfig.json)
- [packages/plugin-secure-proxy/package.json](packages/plugin-secure-proxy/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [sandboxes/plugin-docusaurus-v3-sandbox/package.json](sandboxes/plugin-docusaurus-v3-sandbox/package.json)

</details>



Orama provides flexible deployment options that allow applications to use either self-hosted (OSS) search indexes or cloud-managed infrastructure. The integration layer enables seamless switching between these deployment modes with minimal code changes, while providing additional capabilities like RAG-powered conversational AI and secure client-side embedding generation.

For information about the core search engine functionality, see [Core Search Engine](#2).

## Deployment Architecture

The Orama ecosystem supports two primary deployment models that can be configured at build time or runtime. Both modes use the same core search engine but differ in where indexes are hosted and how queries are executed.

### Dual Deployment Model

```mermaid
graph TB
    subgraph "Application Build Time"
        PluginConfig["Plugin Configuration<br>(e.g., Docusaurus)"]
        CloudCheck{"cloud config<br>present?"}
    end
    
    subgraph "Cloud Deployment Path"
        CloudSync["CloudManager.index()"]
        CloudDeploy["index.deploy()"]
        CloudEndpoint["Cloud API Endpoint"]
    end
    
    subgraph "OSS Deployment Path"
        OSSCreate["create() + insertMultiple()"]
        OSSSave["save() + gzip"]
        OSSStatic["Static Index File<br>(orama-search-index-*.json.gz)"]
    end
    
    subgraph "Client Runtime"
        BrowserInit["Browser Initialization"]
        CloudClient["CollectionManager<br>or OramaClient"]
        OSSClient["create() + load()"]
        Search["search() execution"]
    end
    
    PluginConfig --> CloudCheck
    CloudCheck -->|"Yes"| CloudSync
    CloudCheck -->|"No"| OSSCreate
    
    CloudSync --> CloudDeploy
    CloudDeploy --> CloudEndpoint
    
    OSSCreate --> OSSSave
    OSSSave --> OSSStatic
    
    BrowserInit --> CloudClient
    BrowserInit --> OSSClient
    
    CloudClient --> CloudEndpoint
    OSSClient --> OSSStatic
    
    CloudClient --> Search
    OSSClient --> Search
```

Sources:
- [packages/plugin-docusaurus-v3/src/index.ts:116-159]()
- [packages/plugin-docusaurus-v3/src/index.ts:174-189]()
- [packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts:74-125]()

### Framework Plugin Integration Architecture

Framework plugins like `@orama/plugin-docusaurus-v3` implement the dual-mode pattern by detecting configuration at build time and initializing the appropriate client at runtime.

```mermaid
graph TB
    subgraph "Build Time (Docusaurus)"
        AllContent["allContentLoaded hook"]
        FetchDocs["fetchOramaDocs()"]
        ValidateCloud["validateCloudConfiguration()"]
        CloudPath["syncOramaIndex()"]
        OSSPath["createOramaGzip()"]
        SetGlobal["actions.setGlobalData()"]
    end
    
    subgraph "Runtime (Browser)"
        UseOrama["useOrama() hook"]
        LoadCheck{"isCloudData()?"}
        InitCloud["new CollectionManager()"]
        InitOSS["fetch + ungzip + load()"]
        SearchBox["OramaSearchBox component"]
    end
    
    AllContent --> FetchDocs
    FetchDocs --> ValidateCloud
    ValidateCloud -->|"cloudConfig"| CloudPath
    ValidateCloud -->|"no cloudConfig"| OSSPath
    CloudPath --> SetGlobal
    OSSPath --> SetGlobal
    
    SetGlobal -.oramaMode.-> UseOrama
    UseOrama --> LoadCheck
    LoadCheck -->|"cloud"| InitCloud
    LoadCheck -->|"oss"| InitOSS
    InitCloud --> SearchBox
    InitOSS --> SearchBox
```

Sources:
- [packages/plugin-docusaurus-v3/src/index.ts:311-379]()
- [packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts:61-128]()
- [packages/plugin-docusaurus-v3/src/theme/SearchBar/index.tsx:1-141]()

## Cloud vs OSS Deployment

The choice between cloud and OSS deployment depends on application requirements, infrastructure preferences, and feature needs.

### Configuration Comparison

| Aspect | OSS Mode | Cloud Mode |
|--------|----------|------------|
| **Index Storage** | Static file (gzipped JSON) | Hosted on Orama Cloud infrastructure |
| **Build-time Action** | `create()` + `save()` + gzip | `CloudManager.index().insert()` + `deploy()` |
| **Runtime Action** | `fetch()` + `ungzip()` + `load()` | Initialize `CollectionManager` or endpoint config |
| **Search Execution** | Local `search()` call | API request to cloud endpoint |
| **Answer Engine** | Not available | Available via `createAnswerSession()` |
| **Analytics** | Optional `pluginAnalytics()` | Built-in analytics |
| **Scalability** | Limited to client resources | Auto-scaling cloud infrastructure |
| **Offline Support** | Fully offline-capable | Requires network connectivity |

Sources:
- [packages/plugin-docusaurus-v3/src/types.ts:8-66]()
- [packages/plugin-docusaurus-v3/src/index.ts:116-159]()

### Cloud Mode Configuration

Cloud mode is configured by providing a `cloud` configuration object with either a legacy `indexId` or newer `collectionId`:

```typescript
// Legacy Orama Cloud configuration
const cloudConfig: CloudConfig = {
  apiKey: "your-api-key",
  indexId: "your-index-id",
  deploy: DeployType.DEFAULT // or DeployType.SNAPSHOT_ONLY
}

// OramaCore configuration
const cloudConfig: CloudConfig = {
  apiKey: "your-api-key",
  collectionId: "your-collection-id"
}
```

The presence of `collectionId` determines whether to use the newer OramaCore API or the legacy Orama Cloud API.

Sources:
- [packages/plugin-docusaurus-v3/src/types.ts:3-14]()
- [packages/plugin-docusaurus-v3/src/index.ts:123-158]()

### OSS Mode Build Process

In OSS mode, the build process creates a static search index file:

1. **Index Creation**: `createOramaInstance()` creates an Orama instance with the preset schema
2. **Data Insertion**: `insertMultiple()` populates the index with documents
3. **Serialization**: `save()` serializes the index to a JSON structure
4. **Compression**: `gzip()` compresses the JSON for efficient transfer
5. **Output**: File saved as `orama-search-index-current.json.gz`

Sources:
- [packages/plugin-docusaurus-v3/src/index.ts:174-189]()
- [packages/plugin-docusaurus-v3/src/utils.ts:53-64]()

### Cloud Mode Build Process

In cloud mode, the build process syncs data to Orama Cloud:

1. **Validation**: `validateCloudConfiguration()` ensures required fields are present
2. **API Initialization**: `CloudManager` or `CollectionManager` is initialized
3. **Index Reset**: `index.empty()` clears existing data (if deploying)
4. **Batch Insertion**: `insertChunkDocumentsIntoIndex()` uploads documents in batches of 50
5. **Deployment**: `index.deploy()` makes changes live (optional based on `deploy` config)

Sources:
- [packages/plugin-docusaurus-v3/src/index.ts:116-159]()
- [packages/plugin-docusaurus-v3/src/index.ts:161-172]()
- [packages/plugin-docusaurus-v3/src/index.ts:284-309]()

## Client Abstraction Layer

The `@orama/switch` package provides a unified query interface that works across multiple Orama backends: Orama Cloud, OramaCore, and local Orama JS instances.

### Switch Package Architecture

```mermaid
graph TB
    subgraph "Application Code"
        AppQuery["Unified search() call"]
    end
    
    subgraph "@orama/switch"
        Switch["OramaSwitch<br>Backend Detection"]
    end
    
    subgraph "Backend Implementations"
        CloudBackend["@oramacloud/client<br>Legacy Orama Cloud"]
        CoreBackend["@orama/core<br>OramaCore Collections"]
        JSBackend["@orama/orama<br>Local JS Instance"]
    end
    
    AppQuery --> Switch
    Switch --> CloudBackend
    Switch --> CoreBackend
    Switch --> JSBackend
```

The switch package detects the backend type at initialization and routes queries to the appropriate implementation, abstracting away differences in API signatures.

Sources:
- [pnpm-lock.yaml:715-735]()

## Secure Proxy Plugin

The `@orama/plugin-secure-proxy` package enables secure client-side AI integrations by proxying embedding generation and other AI operations through Orama Cloud infrastructure, preventing API key exposure in client applications.

### Secure Proxy Architecture

```mermaid
graph TB
    subgraph "Client Application"
        ClientCode["User Query"]
        SecureProxy["@orama/plugin-secure-proxy"]
    end
    
    subgraph "Orama Cloud Infrastructure"
        ProxyEndpoint["Secure Proxy Endpoint"]
        EmbedGen["Embedding Generation"]
        AIModels["AI Models<br>(OpenAI, etc.)"]
    end
    
    ClientCode --> SecureProxy
    SecureProxy -->|"Request without API keys"| ProxyEndpoint
    ProxyEndpoint --> EmbedGen
    EmbedGen --> AIModels
    AIModels -->|"Generated embeddings"| ProxyEndpoint
    ProxyEndpoint -->|"Embeddings"| SecureProxy
    SecureProxy --> ClientCode
```

This architecture keeps sensitive API keys server-side while allowing client applications to leverage AI capabilities for vector search without security risks.

Sources:
- [packages/plugin-secure-proxy/package.json:1-61]()
- [pnpm-lock.yaml:614-649]()

### Integration with @oramacloud/client

The secure proxy plugin depends on `@oramacloud/client` for communication with Orama Cloud services:

```typescript
// From plugin-secure-proxy/package.json
{
  "dependencies": {
    "@oramacloud/client": "^1.3.11"
  }
}
```

This dependency enables the plugin to use Orama Cloud's embedding generation services without exposing API keys in client-side code.

Sources:
- [packages/plugin-secure-proxy/package.json:58-60]()

## Answer Engine Integration

The Answer Engine provides RAG (Retrieval Augmented Generation) capabilities, allowing applications to create conversational AI experiences on top of search indexes. This feature is only available in cloud mode.

### AnswerSession Lifecycle

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Client as "OramaClient<br>(@oramacloud/client)"
    participant Session as "AnswerSession"
    participant Cloud as "Orama Cloud<br>Answer Engine API"
    
    App->>Client: createAnswerSession(config)
    Client->>Session: new AnswerSession()
    
    App->>Session: ask("What is Orama?")
    Session->>Cloud: POST /answer
    Cloud->>Cloud: Retrieve relevant documents
    Cloud->>Cloud: Generate contextualized answer
    Cloud-->>Session: Streaming response
    Session-->>App: onMessageChange events
    Session-->>App: onSourceChange events
    Session-->>App: Final answer + sources
```

### Answer Session Configuration

The Answer Engine can be configured with various options to customize the conversational experience:

| Configuration | Purpose | Example |
|---------------|---------|---------|
| `userContext` | Provides context about the user | "The user is a developer learning Orama" |
| `inferenceType` | Sets the type of inference | "documentation", "general", etc. |
| `systemPrompt` | Custom system prompt for AI | "You are a helpful search assistant" |
| `events.onMessageChange` | Handles streaming message updates | `(messages) => updateUI(messages)` |
| `events.onSourceChange` | Handles source document updates | `(sources) => displaySources(sources)` |

Sources:
- [packages/plugin-docusaurus-v3/src/theme/SearchBar/index.tsx:1-141]()

### Chat Feature Availability

The chat/answer engine feature is conditionally enabled based on deployment mode:

```typescript
// From useOrama.ts
setSearchBoxConfig({
  basic: {
    ...searchBoxBasicConfig,
    facetProperty: 'category',
    disableChat: !isCloudData(oramaData) // Disabled in OSS mode
  },
  custom: oramaData.searchbox ?? {}
})
```

This ensures that the chat interface is only shown when connected to Orama Cloud, as the Answer Engine functionality requires cloud infrastructure.

Sources:
- [packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts:108-116]()

## Framework Integration: Docusaurus Example

The Docusaurus v3 plugin (`@orama/plugin-docusaurus-v3`) demonstrates a complete integration pattern that supports both deployment modes.

### Runtime Initialization Differences

```mermaid
graph TB
    subgraph "Cloud Initialization Path"
        CloudData["indexConfig from globalData"]
        CheckCollection{"collectionId<br>present?"}
        NewAPI["new CollectionManager({<br>collectionID, apiKey})"]
        LegacyAPI["endpoint + api_key config"]
        CloudSearch["OramaSearchBox with<br>collectionManager or endpoint"]
    end
    
    subgraph "OSS Initialization Path"
        FetchGzip["fetch(orama-search-index-current.json.gz)"]
        Ungzip["ungzip(buffer)"]
        Parse["JSON.parse()"]
        CreateDB["create({ schema, plugins })"]
        LoadDB["load(db, parsedData)"]
        OSSSearch["OramaSearchBox with<br>clientInstance"]
    end
    
    CheckCollection -->|"Yes"| NewAPI
    CheckCollection -->|"No"| LegacyAPI
    NewAPI --> CloudSearch
    LegacyAPI --> CloudSearch
    
    FetchGzip --> Ungzip
    Ungzip --> Parse
    Parse --> CreateDB
    CreateDB --> LoadDB
    LoadDB --> OSSSearch
```

Sources:
- [packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts:74-116]()
- [packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts:30-55]()

### Version Filtering Implementation

The Docusaurus plugin implements version-aware search by adding version filters to queries. The filter format differs between cloud backends:

```typescript
// Format search params based on backend
function formatSearchParams(versionName: string, collectionManager: CollectionManager | undefined) {
  if (collectionManager) {
    // OramaCore format
    return {
      version: versionName
    }
  }
  
  // Legacy Orama Cloud format
  return {
    version: { eq: versionName }
  }
}
```

This abstraction allows the same component to work with both OramaCore's query DSL and the legacy Orama Cloud API.

Sources:
- [packages/plugin-docusaurus-v3/src/theme/SearchBar/index.tsx:33-45]()
- [packages/plugin-docusaurus-v3/src/theme/SearchBar/index.tsx:87-118]()

### Plugin Analytics Integration

The Docusaurus plugin conditionally includes the analytics plugin based on configuration:

```typescript
function getOramaPlugins(plugins: OramaPlugins | undefined): any[] {
  const pluginsArray = []
  
  if (plugins?.analytics) {
    pluginsArray.push(
      pluginAnalytics({
        apiKey: plugins.analytics.apiKey,
        indexId: plugins.analytics.indexId,
        enabled: plugins.analytics.enabled
      })
    )
  }
  
  return pluginsArray
}
```

This allows users to optionally track search analytics even in OSS mode by configuring the analytics plugin.

Sources:
- [packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts:14-28]()
- [packages/plugin-docusaurus-v3/src/types.ts:16-18]()

## Search Capabilities

### Full-text Search

Full-text search uses traditional keyword-based search techniques to find documents that match specific terms. It's optimized for exact and partial matching of keywords.

```javascript
const results = await client.search({
  term: "red shoes",
  mode: "fulltext",  // default mode
  properties: ["title", "description"],  // optional
  where: {
    price: {
      gt: 99.99,
    },
  },
  sortBy: {
    property: "rating",
    order: "desc"
  },
});
```

Sources:
- [packages/docs/src/content/docs/cloud/performing-search/full-text-search.mdx]()

### Vector Search

Vector search uses embedding vectors to find semantically similar documents, even if they don't share the same keywords. This enables more natural language understanding in search queries.

```javascript
const results = await client.search({
  term: "affordable footwear for hiking",
  mode: "vector",
  limit: 20,
  where: {
    category: "outdoor",
  },
});
```

Sources:
- [packages/docs/src/content/docs/cloud/performing-search/vector-search.mdx]()

### Hybrid Search

Hybrid search combines full-text and vector search to leverage the strengths of both approaches. It's particularly effective for queries that have both keyword specificity and semantic meaning.

```javascript
const results = await client.search({
  term: "lightweight waterproof trail shoes",
  mode: "hybrid",
  facets: {
    "brand": {
      limit: 5,
      order: "DESC",
    },
    "price": {
      ranges: [
        { from: 0, to: 50 },
        { from: 50, to: 100 },
        { from: 100, to: 200 },
      ],
    },
  },
});
```

Sources:
- [packages/docs/src/content/docs/cloud/performing-search/hybrid-search.mdx]()

## Advanced Features

### Facets

Facets allow you to categorize search results and provide filtering options to users. Orama Cloud supports string, number, boolean, and enum facets.

```javascript
const results = await client.search({
  term: "running shoes",
  facets: {
    "category": {
      limit: 10,
      order: "DESC",
    },
    "price": {
      ranges: [
        { from: 0, to: 50 },
        { from: 50, to: 100 },
        { from: 100, to: 200 },
      ],
    },
    "inStock": {
      true: true,
      false: true,
    },
  },
});
```

The result would include facet counts like:

```json
{
  "facets": {
    "category": {
      "count": 3,
      "values": {
        "Running": 15,
        "Sports": 8,
        "Casual": 4
      }
    },
    "price": {
      "count": 3,
      "values": {
        "0-50": 7,
        "50-100": 12,
        "100-200": 8
      }
    },
    "inStock": {
      "count": 2,
      "values": {
        "true": 22,
        "false": 5
      }
    }
  }
}
```

Sources:
- [packages/docs/src/content/docs/cloud/performing-search/full-text-search.mdx]()

### Filtering

Orama Cloud supports filtering on various property types including strings, numbers, booleans, and enums.

| Property Type | Operators | Example |
|---------------|-----------|---------|
| String | equals, in | `brand: "Nike"` or `brand: ["Nike", "Adidas"]` |
| Number | gt, gte, lt, lte, eq, between | `price: { gte: 50, lte: 200 }` |
| Boolean | equals | `inStock: true` |
| Enum | eq, in, nin | `genre: { in: ['drama', 'horror'] }` |
| Enum[] | containsAll, containsAny | `tags: { containsAny: ['sale', 'new'] }` |

Example query with filters:

```javascript
const results = await client.search({
  term: "shoes",
  where: {
    // String filter (exact match)
    brand: "Nike",
    
    // Number filters
    price: {
      gte: 50,
      lte: 200
    },
    
    // Boolean filter
    inStock: true,
    
    // Nested property filter
    "details.color": "red",
    
    // Array inclusion
    size: { in: [9, 10, 11] }
  }
});
```

Sources:
- [packages/docs/src/content/docs/cloud/performing-search/full-text-search.mdx]()

### Geosearch

Geosearch allows you to filter results based on geographic coordinates using either a radius or polygon.

```javascript
// Radius search
const results = await client.search({
  term: "coffee shop",
  where: {
    location: {
      radius: {
        coordinates: {
          lat: 45.4648,
          lon: 9.18998
        },
        unit: 'km',
        value: 2,
      }
    }
  }
});

// Polygon search
const polygonResults = await client.search({
  term: "coffee shop",
  where: {
    location: {
      polygon: {
        coordinates: [
          { lat: 45.46472, lon: 9.1886 },
          { lat: 45.46352, lon: 9.19177 },
          { lat: 45.46278, lon: 9.19176 },
          { lat: 45.4628, lon: 9.18857 },
          { lat: 45.46472, lon: 9.1886 },
        ]
      }
    }
  }
});
```

Sources:
- [packages/docs/src/content/docs/cloud/performing-search/full-text-search.mdx]()

## Official SDKs

Orama Cloud provides official SDKs for multiple programming languages:

| Language | Package | Description |
| -------- | ------- | ----------- |
| JavaScript | @oramacloud/client | JavaScript SDK for Node.js and browser environments |
| Swift | OramaCloudClient | Swift SDK for iOS, iPadOS, and macOS |
| Kotlin | com.orama.client | Kotlin SDK for Android applications |
| PHP | OramaCloud\\Client | PHP SDK for web applications |
| Python | oramacloud | Python SDK (coming soon) |

Example of JavaScript SDK initialization:

```javascript
import { OramaClient } from "@oramacloud/client";

const client = new OramaClient({
  endpoint: "YOUR_ENDPOINT_URL",
  api_key: "YOUR_PUBLIC_API_KEY",
});
```

Sources:
- [packages/docs/src/content/docs/cloud/performing-search/full-text-search.mdx]()
- [packages/docs/src/content/docs/cloud/answer-engine/creating-an-answer-session.mdx]()
- [packages/docs/src/content/docs/cloud/data-sources/custom-integrations/rest-apis.mdx]()

## Index Management

Orama Cloud provides an intuitive interface for creating and managing search indexes. The process generally involves:

1. Selecting a data source (Static files, Native integrations, Custom integrations, Web crawler)
2. Defining the searchable properties schema
3. Configuring embeddings generation for vector/hybrid search
4. Deploying the index globally

```mermaid
graph LR
    subgraph "Index Creation Process"
        DataSource["SelectDataSource"]
        Schema["DefineSchema"]
        Embeddings["ConfigureEmbeddings"]
        Deploy["DeployIndex"]
    end

    DataSource --> Schema
    Schema --> Embeddings
    Embeddings --> Deploy
```

When using the REST API data source, you can programmatically manage your indexes using the CloudManager:

```javascript
// Create or update data with a snapshot (replaces all data)
await myIndex.snapshot([
  { id: "1", name: "John Doe", age: 30 },
  { id: "2", name: "Jane Doe", age: 25 },
]);

// Make incremental changes
await myIndex.insert([{ id: "3", name: "Rick Sanchez", age: 80 }]);
await myIndex.update([{ id: "3", name: "Rick Doe", age: 75 }]);
await myIndex.delete(["2"]);

// Deploy changes to make them available
await myIndex.deploy();

// Check for pending operations
const hasPendingOps = await myIndex.hasPendingOperations();
```

Sources:
- [packages/docs/src/content/docs/cloud/working-with-indexes/create-a-new-index.mdx]()
- [packages/docs/src/content/docs/cloud/working-with-indexes/edit-an-index.mdx]()
- [packages/docs/src/content/docs/cloud/data-sources/custom-integrations/rest-apis.mdx]()

---

