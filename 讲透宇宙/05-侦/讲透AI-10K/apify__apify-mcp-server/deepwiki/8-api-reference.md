<!-- source: DeepWiki mcp.deepwiki.com · repo apify/apify-mcp-server · page 8 API Reference · fetched 2026-11-19 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/utils/generic.ts](src/utils/generic.ts)
- [src/utils/tools.ts](src/utils/tools.ts)
- [tests/unit/utils.generic.test.ts](tests/unit/utils.generic.test.ts)

</details>



This document provides detailed API documentation for the Apify MCP Server's public and internal interfaces. It covers exported classes, utility functions, type definitions, and configuration constants that developers interact with when using, extending, or contributing to the codebase.

For architectural patterns and design decisions, see [Architecture](#3). For deployment configuration and environment setup, see [Deployment](#6). For development workflows and testing, see [Development](#7).

## API Architecture Overview

The API is structured in three layers:

```mermaid
graph TB
    subgraph "Public API Layer"
        ActorsMcpServer["ActorsMcpServer<br/>Main server class"]
        PublicTypes["Public Types<br/>ActorsMcpServerOptions<br/>ToolEntry, ServerMode"]
        EntryPoints["Entry Points<br/>main.ts, stdio.ts"]
    end
    
    subgraph "Internal API Layer"
        ToolUtils["Tool Utilities<br/>getToolPublicFieldOnly<br/>cloneToolEntry<br/>applySkyfireAugmentation"]
        GenericUtils["Generic Utilities<br/>parseCommaSeparatedList<br/>getValuesByDotKeys<br/>isValidHttpUrl"]
        AuthUtils["Authentication Utilities<br/>isApiTokenRequired<br/>validateToken"]
        ActorUtils["Actor Utilities<br/>ActorExecutor<br/>buildInputSchema"]
    end
    
    subgraph "Constants Layer"
        ToolNames["Tool Names<br/>HELPER_TOOLS<br/>SKYFIRE_ENABLED_TOOLS"]
        CacheConfig["Cache Configuration<br/>ACTOR_CACHE_TTL<br/>DOCS_CACHE_TTL"]
        EnvVars["Environment Variables<br/>APIFY_TOKEN<br/>TELEMETRY_ENABLED"]
    end
    
    ActorsMcpServer --> ToolUtils
    ActorsMcpServer --> GenericUtils
    ActorsMcpServer --> AuthUtils
    ActorsMcpServer --> ActorUtils
    
    ToolUtils --> ToolNames
    AuthUtils --> EnvVars
    ActorUtils --> CacheConfig
    
    EntryPoints --> ActorsMcpServer
    EntryPoints --> PublicTypes
```

**Sources**: [src/utils/tools.ts](), [src/utils/generic.ts]()

## Function Reference Map

This diagram maps the primary API functions to their file locations and purposes:

```mermaid
graph LR
    subgraph "Tool Processing"
        getToolPublicFieldOnly["getToolPublicFieldOnly()<br/>src/utils/tools.ts:34"]
        cloneToolEntry["cloneToolEntry()<br/>src/utils/tools.ts:57"]
        applySkyfireAugmentation["applySkyfireAugmentation()<br/>src/utils/tools.ts:92"]
    end
    
    subgraph "Input Parsing"
        parseCommaSeparatedList["parseCommaSeparatedList()<br/>src/utils/generic.ts:30"]
        parseQueryParamList["parseQueryParamList()<br/>src/utils/generic.ts:48"]
    end
    
    subgraph "Data Access"
        getValuesByDotKeys["getValuesByDotKeys()<br/>src/utils/generic.ts:68"]
        readJsonFile["readJsonFile()<br/>src/utils/generic.ts:15"]
    end
    
    subgraph "Validation"
        isValidHttpUrl["isValidHttpUrl()<br/>src/utils/generic.ts:96"]
    end
    
    getToolPublicFieldOnly -->|"filters"| cloneToolEntry
    cloneToolEntry -->|"used by"| applySkyfireAugmentation
    
    parseQueryParamList -->|"delegates to"| parseCommaSeparatedList
```

**Sources**: [src/utils/tools.ts](), [src/utils/generic.ts]()

## Public API

The public API consists of classes, types, and functions that are exported for external use by MCP clients and server configurations.

### ActorsMcpServer Class

The main server class that implements the MCP protocol and manages tool execution.

**Location**: [src/mcp/server.ts:87-519]()

**Constructor Options**:
```typescript
ActorsMcpServerOptions {
    mode?: ServerMode;
    tools?: ToolEntry[];
    telemetryEnabled?: boolean;
    payment?: 'skyfire';
    // ... additional options
}
```

**Key Methods**:

| Method | Return Type | Description |
|--------|-------------|-------------|
| `connect()` | `Promise<void>` | Establishes connection to transport layer |
| `close()` | `Promise<void>` | Gracefully shuts down server and cleans up resources |
| `getTool(name: string)` | `ToolEntry \| undefined` | Retrieves a tool by name from the registry |
| `listTools()` | `ToolBase[]` | Returns public-facing list of all available tools |

**Sources**: [src/mcp/server.ts:87-519](), [src/types.ts]()

### Entry Points

#### STDIO Entry Point

**Location**: [src/stdio.ts]()

Provides the CLI entry point for local MCP client connections (Claude Desktop, VS Code).

```typescript
// Usage: npx @apify/actors-mcp-server
// Reads configuration from CLI arguments and environment variables
```

**Sources**: [src/stdio.ts]()

#### HTTP Server Entry Point

**Location**: [src/main.ts]()

Provides HTTP/SSE server for hosted deployments and Actor standby mode.

```typescript
// Supports both legacy SSE and modern Streamable HTTP transports
// Reads configuration from URL query parameters and environment variables
```

**Sources**: [src/main.ts]()

### Public Types

**Location**: [src/types.ts]()

#### Core Types

| Type | Description | Usage |
|------|-------------|-------|
| `ServerMode` | `'default' \| 'openai' \| 'skyfire'` | Determines server behavior and response formatting |
| `ToolEntry` | Union of `ActorTool \| HelperTool \| ActorMcpTool` | Represents a registered tool in the tool registry |
| `ActorInfo` | Actor metadata and pricing information | Used for actor discovery and execution |
| `TaskState` | `'pending' \| 'running' \| 'completed' \| 'failed' \| 'cancelled'` | Tracks long-running task status |

#### ToolEntry Structure

```typescript
type ToolEntry = {
    name: string;
    title?: string;
    description: string;
    inputSchema: JSONSchema;
    outputSchema?: JSONSchema;
    type: 'actor' | 'internal' | 'actor-mcp';
    ajvValidate: ValidateFunction;
    // ... type-specific fields
}
```

**Sources**: [src/types.ts]()

## Internal APIs

Internal APIs are not exported but are documented for contributors and advanced customization.

### Tool Processing Utilities

**Location**: [src/utils/tools.ts]()

#### getToolPublicFieldOnly()

Strips internal metadata from tools before exposing them to MCP clients.

**Signature**: [src/utils/tools.ts:34-51]()
```typescript
function getToolPublicFieldOnly(
    tool: ToolBase, 
    options?: ToolPublicFieldOptions
): ToolBase
```

**Parameters**:
- `tool`: The complete tool entry including internal fields
- `options.mode`: Server mode (affects OpenAI metadata filtering)
- `options.filterOpenAiMeta`: Whether to strip OpenAI-specific metadata

**Returns**: Tool object with only public fields (`name`, `title`, `description`, `inputSchema`, `outputSchema`, `annotations`, `icons`, `execution`, `_meta`)

**Behavior**:
- When `filterOpenAiMeta=true` and `mode !== 'openai'`, removes all `_meta` properties starting with `openai/`
- Used by `listTools()` request handler to prepare tool list responses

**Sources**: [src/utils/tools.ts:34-51]()

#### cloneToolEntry()

Creates a deep copy of a tool entry while preserving function references.

**Signature**: [src/utils/tools.ts:57-75]()
```typescript
function cloneToolEntry(toolEntry: ToolEntry): ToolEntry
```

**Parameters**:
- `toolEntry`: The tool entry to clone

**Returns**: Deep clone with original function references restored

**Behavior**:
- Uses JSON serialization to clone all data properties
- Explicitly excludes `ajvValidate` and `call` functions from serialization
- Restores original function references after cloning
- Required because tool entries are mutated during Skyfire augmentation

**Usage Pattern**:
```typescript
const originalTool = registry.get('call-actor');
const clonedTool = cloneToolEntry(originalTool);
// Safe to modify clonedTool without affecting originalTool
```

**Sources**: [src/utils/tools.ts:57-75]()

#### applySkyfireAugmentation()

Augments eligible tools with Skyfire payment integration fields.

**Signature**: [src/utils/tools.ts:92-114]()
```typescript
function applySkyfireAugmentation(tool: ToolEntry): ToolEntry
```

**Parameters**:
- `tool`: Tool entry to potentially augment

**Returns**: 
- Original tool (by reference) if not eligible for Skyfire
- Frozen clone with augmentations if eligible

**Eligibility Criteria**:
- Tool type is `'actor'`, OR
- Tool type is `'internal'` and name is in `SKYFIRE_ENABLED_TOOLS`

**Augmentations Applied**:
1. Appends `SKYFIRE_TOOL_INSTRUCTIONS` to description
2. Adds `skyfire-pay-id` property to `inputSchema.properties`:
   ```json
   {
     "type": "string",
     "description": "Optional Skyfire PAY token ID..."
   }
   ```

**Idempotency**: Safe to call multiple times on the same tool—checks prevent duplicate augmentations.

**Sources**: [src/utils/tools.ts:77-114](), [src/const.ts]()

### Generic Utilities

**Location**: [src/utils/generic.ts]()

#### parseCommaSeparatedList()

Parses comma-separated strings into arrays, filtering empty values.

**Signature**: [src/utils/generic.ts:30-35]()
```typescript
function parseCommaSeparatedList(input?: string): string[]
```

**Parameters**:
- `input`: Comma-separated string (e.g., `"tool1, tool2, tool3"`)

**Returns**: Array of trimmed, non-empty strings

**Examples**:
| Input | Output |
|-------|--------|
| `"a, b, c"` | `["a", "b", "c"]` |
| `"a, , b"` | `["a", "b"]` |
| `" x , y "` | `["x", "y"]` |
| `undefined` | `[]` |
| `""` | `[]` |

**Sources**: [src/utils/generic.ts:30-35](), [tests/unit/utils.generic.test.ts:56-86]()

#### parseQueryParamList()

Parses query parameters that may be strings or arrays, handling comma-separated values.

**Signature**: [src/utils/generic.ts:48-56]()
```typescript
function parseQueryParamList(param?: string | string[]): string[]
```

**Parameters**:
- `param`: Query parameter value (string, array, or undefined)

**Returns**: Flattened array of trimmed, non-empty strings

**Examples**:
| Input | Output |
|-------|--------|
| `"a,b,c"` | `["a", "b", "c"]` |
| `["a", "b"]` | `["a", "b"]` |
| `["a,b", "c"]` | `["a", "b", "c"]` |
| `undefined` | `[]` |

**Usage**: Processing URL query parameters like `?tools=tool1,tool2&tools=tool3`

**Sources**: [src/utils/generic.ts:48-56](), [tests/unit/utils.generic.test.ts:88-143]()

#### getValuesByDotKeys()

Extracts values from nested objects using dot-notation paths.

**Signature**: [src/utils/generic.ts:68-89]()
```typescript
function getValuesByDotKeys(
    obj: Record<string, unknown>, 
    keys: string[]
): Record<string, unknown>
```

**Parameters**:
- `obj`: Source object to extract values from
- `keys`: Array of dot-separated paths (e.g., `["a.b.c", "x.y"]`)

**Returns**: Object mapping each key to its resolved value (or `undefined` if not found)

**Example**:
```typescript
const obj = { 
    a: { b: { c: 42 } }, 
    nested: { d: 100 } 
};
const values = getValuesByDotKeys(obj, ['a.b.c', 'a.b.d', 'nested']);
// Returns: { 'a.b.c': 42, 'a.b.d': undefined, 'nested': { d: 100 } }
```

**Sources**: [src/utils/generic.ts:68-89](), [tests/unit/utils.generic.test.ts:7-54]()

#### isValidHttpUrl()

Validates HTTP/HTTPS URLs.

**Signature**: [src/utils/generic.ts:96-107]()
```typescript
function isValidHttpUrl(urlString: string): boolean
```

**Parameters**:
- `urlString`: URL string to validate

**Returns**: `true` if valid HTTP/HTTPS URL, `false` otherwise

**Validation Rules**:
- Must start with `http://` or `https://`
- Must be parseable by `URL` constructor

**Examples**:
| Input | Valid |
|-------|-------|
| `"https://example.com"` | ✓ |
| `"http://localhost:3000"` | ✓ |
| `"ftp://example.com"` | ✗ |
| `"example.com"` | ✗ |

**Sources**: [src/utils/generic.ts:96-107](), [tests/unit/utils.generic.test.ts:145-163]()

#### readJsonFile()

Reads and parses JSON files relative to the calling module.

**Signature**: [src/utils/generic.ts:15-18]()
```typescript
function readJsonFile<T = unknown>(
    importMetaUrl: string, 
    relativePath: string
): T
```

**Parameters**:
- `importMetaUrl`: The `import.meta.url` of the calling module
- `relativePath`: Path relative to calling module

**Returns**: Parsed JSON content typed as `T`

**Usage**:
```typescript
const schema = readJsonFile<InputSchema>(
    import.meta.url, 
    '../../.actor/input_schema.json'
);
```

**Sources**: [src/utils/generic.ts:15-18]()

### Authentication Helpers

**Location**: [src/utils/auth.ts]()

#### isApiTokenRequired()

Determines if an API token is required based on requested tools.

**Signature**: [src/utils/auth.ts]()
```typescript
function isApiTokenRequired(toolNames: string[]): boolean
```

**Logic**:
- Returns `false` if all requested tools are public (e.g., `search-actors`, `search-docs`)
- Returns `true` if any tool requires authentication (e.g., `call-actor`, `get-actor-output`)

**Sources**: [src/utils/auth.ts](), [src/tools/index.ts]()

### Actor Execution Helpers

**Location**: [src/utils/actor.ts]()

Functions for executing actors and processing their schemas.

#### ActorExecutor Interface

Handles actor execution with support for synchronous, asynchronous, and long-running task modes.

**Location**: [src/utils/actor.ts]()

**Methods**:
- `executeSync()`: Waits for actor completion and returns results
- `executeAsync()`: Returns immediately with runId
- `executeWithProgress()`: Streams progress events for long-running tasks

**Sources**: [src/utils/actor.ts]()

## Constants and Configuration

**Location**: [src/const.ts]()

### Tool Categories

```typescript
// Helper tool names
export const HELPER_TOOLS = [
    'search-actors',
    'fetch-actor-details',
    'search-docs',
    'fetch-doc',
    'get-actor-run',
    'abort-actor-run',
    'get-actor-output',
    'list-dataset-items',
    'get-key-value-store-record',
    'experimental.add-actor',
    'experimental.tasks'
] as const;
```

**Sources**: [src/const.ts]()

### Skyfire Configuration

```typescript
// Tools eligible for Skyfire payment integration
export const SKYFIRE_ENABLED_TOOLS = new Set([
    'call-actor',
    'search-docs',
    'fetch-doc'
]);

// Instructions appended to tool descriptions in Skyfire mode
export const SKYFIRE_TOOL_INSTRUCTIONS = 
    "This tool supports Skyfire payments. Include skyfire-pay-id...";

// Property description for the skyfire-pay-id parameter
export const SKYFIRE_PAY_ID_PROPERTY_DESCRIPTION = 
    "Optional Skyfire PAY token ID for autonomous billing...";
```

**Sources**: [src/const.ts](), [src/utils/tools.ts:3-6]()

### Cache Configuration

```typescript
// Cache TTLs in milliseconds
export const ACTOR_CACHE_TTL = 5 * 60 * 1000;      // 5 minutes
export const DOCS_CACHE_TTL = 60 * 60 * 1000;      // 1 hour
export const HTML_SKELETON_CACHE_TTL = 24 * 60 * 60 * 1000;  // 24 hours
export const MCP_SERVER_CACHE_TTL = 5 * 60 * 1000; // 5 minutes

// Cache size limits
export const ACTOR_CACHE_MAX_SIZE = 1000;
export const USER_CACHE_MAX_SIZE = 100;
```

**Sources**: [src/const.ts]()

### Environment Variables

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `APIFY_TOKEN` | string | - | API token for Apify platform authentication |
| `TELEMETRY_ENABLED` | boolean | `true` | Enable/disable Segment analytics tracking |
| `TELEMETRY_ENV` | `'DEV' \| 'PROD'` | `'DEV'` | Telemetry environment for event segmentation |
| `SENTRY_DSN` | string | - | Sentry DSN for error tracking |
| `TOOLS` | string | - | Comma-separated list of tool categories or names |
| `ACTORS` | string | - | Comma-separated list of specific actor IDs |
| `PAYMENT` | `'skyfire'` | - | Enable Skyfire payment integration |
| `UI` | `'openai'` | - | Enable OpenAI widget mode |

**Sources**: [src/const.ts](), [.env.example]()

### Pricing Models

```typescript
export const ACTOR_PRICING = {
    // Compute units per hour by memory tier
    COMPUTE_UNIT_RATES: {
        '256MB': 0.25,
        '512MB': 0.5,
        '1024MB': 1.0,
        '2048MB': 2.0,
        '4096MB': 4.0,
        '8192MB': 8.0,
        '16384MB': 16.0,
    },
    // Price per compute unit
    COMPUTE_UNIT_PRICE: 0.0003,
    // Minimum charge for actor execution
    MIN_CHARGE: 0.01,
};
```

**Sources**: [src/const.ts]()

### Documentation Sources

```typescript
export const DOCUMENTATION_SOURCES = {
    ALGOLIA_APP_ID: 'TR64MKW9CX',
    ALGOLIA_API_KEY: '...',
    ALGOLIA_INDEX: 'apify_docs',
    DOCS_BASE_URL: 'https://docs.apify.com',
};
```

**Sources**: [src/const.ts]()

## Type Validation Flow

```mermaid
graph TB
    ClientRequest["Client Request<br/>with tool arguments"]
    SchemaValidation["ajvValidate()<br/>JSON Schema validation"]
    TypeTransform["Type Transformation<br/>inferActorInputTypes()"]
    ApifySchema["Apify Schema Properties<br/>buildApifySpecificProps()"]
    Execution["Tool Execution"]
    
    ClientRequest --> SchemaValidation
    SchemaValidation -->|"valid"| TypeTransform
    SchemaValidation -->|"invalid"| ValidationError["Validation Error<br/>with detailed message"]
    
    TypeTransform --> ApifySchema
    ApifySchema --> Execution
    
    subgraph "Schema Processing"
        direction LR
        InputSchema["inputSchema<br/>from Actor"]
        MarkRequired["markRequiredFields()"]
        ShortenDesc["shortenDescription()"]
        EncodeNames["encodePropertyNames()"]
        
        InputSchema --> MarkRequired
        MarkRequired --> ShortenDesc
        ShortenDesc --> EncodeNames
    end
    
    InputSchema -.configures.-> TypeTransform
    EncodeNames -.informs.-> ApifySchema
```

**Sources**: [src/utils/schema.ts](), [src/utils/actor.ts]()

---

