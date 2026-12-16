<!-- source: DeepWiki mcp.deepwiki.com · repo upstash/context7 · page 6 TypeScript SDK · fetched 2026-11-19 -->

# TypeScript SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/sdk/README.md](packages/sdk/README.md)
- [packages/sdk/src/client.test.ts](packages/sdk/src/client.test.ts)
- [packages/sdk/src/client.ts](packages/sdk/src/client.ts)
- [packages/sdk/src/client.types.test.ts](packages/sdk/src/client.types.test.ts)
- [packages/sdk/src/commands/command.ts](packages/sdk/src/commands/command.ts)
- [packages/sdk/src/commands/index.ts](packages/sdk/src/commands/index.ts)
- [packages/sdk/src/commands/search/index.ts](packages/sdk/src/commands/search/index.ts)
- [packages/sdk/src/commands/types.ts](packages/sdk/src/commands/types.ts)
- [packages/sdk/src/http/index.ts](packages/sdk/src/http/index.ts)
- [packages/sdk/src/http/types.ts](packages/sdk/src/http/types.ts)

</details>



The TypeScript SDK (`@upstash/context7-sdk`) is an HTTP/REST client library that provides programmatic access to the Context7 API. It enables developers to search for libraries and retrieve documentation directly from TypeScript/JavaScript applications without using the MCP protocol.

This page covers the SDK's architecture, package structure, and core components. For installation instructions, see [SDK Installation and Setup](#6.1). For usage patterns and examples, see [SDK Usage Examples](#6.2). For complete API reference, see [SDK API Reference](#6.3).

Sources: [packages/sdk/package.json:2-4](), [packages/sdk/README.md:5-6]()

---

## Package Structure

The SDK is packaged as `@upstash/context7-sdk` and distributed via npm. It is built using `tsup` and targets modern environments with both ESM and CommonJS support [packages/sdk/package.json:30-38]().

### Technical Configuration

The package is configured with strict TypeScript settings and exports the main client as a named export `Context7`.

| File/Path | Purpose |
|-------|---------|
| `packages/sdk/src/commands/search-library/index.ts` | Implementation of the library search logic [packages/sdk/src/commands/search-library/index.ts:10]() |
| `packages/sdk/src/commands/get-context/index.ts` | Implementation of the documentation retrieval logic [packages/sdk/src/commands/get-context/index.ts:10]() |
| `packages/sdk/src/commands/search/index.ts` | Implementation of the general documentation search logic [packages/sdk/src/commands/search/index.ts:6]() |
| `packages/sdk/src/error/index.ts` | Custom `Context7Error` handling logic [packages/sdk/src/client.ts:10]() |

Sources: [packages/sdk/package.json:1-56](), [packages/sdk/src/commands/search-library/index.ts:1-43](), [packages/sdk/src/commands/get-context/index.ts:1-40](), [packages/sdk/src/commands/search/index.ts:1-19]()

---

## SDK Architecture

The SDK follows a command-based pattern where the `Context7` class orchestrates requests through specialized command objects like `SearchLibraryCommand`, `GetContextCommand`, and `SearchCommand`. The `HttpClient` class handles the underlying HTTP requests, including authentication, retries, and timeouts.

**Natural Language to Code Entity Space**

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQueryContext["'How do I use hooks in React?'"]
        UserQueryLibrary["'Find the UI library for React'"]
        UserQuerySearch["'How to cache a function in Next.js?'"]
    end

    subgraph "Code Entity Space (@upstash/context7-sdk)"
        Client["class Context7 [packages/sdk/src/client.ts:33]"]
        GetCmd["class GetContextCommand [packages/sdk/src/commands/get-context/index.ts:10]"]
        SearchLibCmd["class SearchLibraryCommand [packages/sdk/src/commands/search-library/index.ts:10]"]
        SearchDocCmd["class SearchCommand [packages/sdk/src/commands/search/index.ts:6]"]
        HttpClient["class HttpClient [packages/sdk/src/http/index.ts:34]"]
        Requester["interface Requester [packages/sdk/src/http/types.ts:65]"]
    end

    subgraph "Remote API (https://context7.com/api)"
        SearchLibEndpoint["v2/libs/search [packages/sdk/src/commands/command.ts:4]"]
        ContextEndpoint["v2/context [packages/sdk/src/commands/command.ts:4]"]
        SearchDocEndpoint["v3/search [packages/sdk/src/commands/command.ts:4]"]
    end

    UserQueryContext -->|"client.getContext()"| Client
    UserQueryLibrary -->|"client.searchLibrary()"| Client
    UserQuerySearch -->|"client.search()"| Client

    Client --> GetCmd
    Client --> SearchLibCmd
    Client --> SearchDocCmd

    GetCmd -->|"exec(httpClient)"| Requester
    SearchLibCmd -->|"exec(httpClient)"| Requester
    SearchDocCmd -->|"exec(httpClient)"| Requester

    Requester --implements--> HttpClient

    HttpClient -->|"/v2/context"| ContextEndpoint
    HttpClient -->|"/v2/libs/search"| SearchLibEndpoint
    HttpClient -->|"/v3/search"| SearchDocEndpoint
```

Sources: [packages/sdk/src/client.ts:33-171](), [packages/sdk/src/commands/get-context/index.ts:10-40](), [packages/sdk/src/commands/search-library/index.ts:10-43](), [packages/sdk/src/commands/search/index.ts:6-19](), [packages/sdk/src/http/index.ts:34-174](), [packages/sdk/src/http/types.ts:65-67](), [packages/sdk/src/commands/command.ts:4]()

---

## Core Components

### Context7 Client Class

The `Context7` class is the main entry point for the SDK. It handles authentication by resolving credentials from the constructor configuration or the `CONTEXT7_API_KEY` environment variable [packages/sdk/src/client.ts:33-57]().

**Authentication Logic**:
1. It prioritizes `config.apiKey` if provided in the constructor [packages/sdk/src/client.ts:174]().
2. If `apiKey` is not present, it checks `config.authToken` which can be a string or a provider function for OIDC tokens [packages/sdk/src/client.ts:175]().
3. It falls back to `process.env.CONTEXT7_API_KEY` if neither `apiKey` nor `authToken` are explicitly configured [packages/sdk/src/client.ts:177-178]().
4. It throws a `Context7Error` if no authentication method is found [packages/sdk/src/client.ts:180-182]().
5. API keys are validated to start with `ctx7sk-` [packages/sdk/src/client.ts:39-41]().

### SDK Methods

The SDK exposes three primary methods that map to the Context7 REST API:

**`searchLibrary` Method**
Retrieves a list of libraries matching a name, ranked by relevance to a specific user query [packages/sdk/src/client.ts:87-100]().
- **Input**: `query`, `libraryName`, and optional `options.type` ("json" | "txt").
- **Output**: `Promise<Library[] | string>`.

**`getContext` Method**
Retrieves documentation snippets for a specific library ID [packages/sdk/src/client.ts:136-143]().
- **Input**: `query`, `libraryId` (e.g., `/facebook/react`), and optional `options.type`.
- **Output**: `Promise<Documentation[] | string>`.

**`search` Method**
Searches documentation across all available libraries without requiring a pre-resolved library ID [packages/sdk/src/client.ts:167-170]().
- **Input**: `query`, and optional `options` including `libraries`, `version`, `language`, and `type`.
- **Output**: `Promise<SearchResponse | string>`.

Sources: [packages/sdk/src/client.ts:33-193](), [packages/sdk/src/client.test.ts:12-23](), [packages/sdk/src/client.test.ts:64-71]()

---

## Data Models

The SDK defines clear TypeScript interfaces for all data returned by the API.

**Natural Language to Code Entity Space**

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        LibInfo["'Library Metadata'"]
        DocSnippet["'Documentation Snippet'"]
        SearchRes["'Comprehensive Search Result'"]
    end

    subgraph "Code Entity Space (@upstash/context7-sdk)"
        LibType["interface Library [packages/sdk/src/commands/types.ts:49]"]
        DocType["interface Documentation [packages/sdk/src/commands/types.ts:69]"]
        SearchResponseType["interface SearchResponse [packages/sdk/src/commands/types.ts:88]"]
        SearchCodeSnippetType["interface SearchCodeSnippet [packages/sdk/src/commands/types.ts:78]"]
        SearchInfoSnippetType["interface SearchInfoSnippet [packages/sdk/src/commands/types.ts:83]"]
    end

    LibInfo --- LibType
    DocSnippet --- DocType
    SearchRes --- SearchResponseType

    LibType --> ID["id: string"]
    LibType --> Name["name: string"]
    LibType --> Description["description: string"]
    LibType --> TotalSnippets["totalSnippets: number"]
    LibType --> TrustScore["trustScore: number"]
    LibType --> BenchmarkScore["benchmarkScore: number"]
    LibType --> Versions["versions?: string[]"]
    
    DocType --> Title["title: string"]
    DocType --> Content["content: string (Markdown)"]
    DocType --> Source["source: string (URL/ID)"]

    SearchResponseType --> CodeSnippets["codeSnippets: SearchCodeSnippet[]"]
    SearchResponseType --> InfoSnippets["infoSnippets: SearchInfoSnippet[]"]
    SearchResponseType --> Rules["rules?: object"]

    SearchCodeSnippetType --> LibraryIdCode["libraryId: string"]
    SearchInfoSnippetType --> LibraryIdInfo["libraryId: string"]
```

### `Library` Interface
Defines metadata for a documentation source, including quality indicators like `trustScore` and `benchmarkScore` [packages/sdk/src/commands/types.ts:49-64]().

### `Documentation` Interface
Represents a single snippet with `title`, `content` (Markdown containing code blocks), and `source` identifier [packages/sdk/src/commands/types.ts:69-76]().

### `SearchResponse` Interface
Represents the result of a general search query, containing `codeSnippets`, `infoSnippets`, and optional `rules` [packages/sdk/src/commands/types.ts:88-99](). `SearchCodeSnippet` and `SearchInfoSnippet` extend the base API types with a `libraryId` field [packages/sdk/src/commands/types.ts:78-86]().

Sources: [packages/sdk/src/commands/types.ts:49-99]()

---

## Error Handling

The SDK uses a custom `Context7Error` class for all API-related failures [packages/sdk/src/client.ts:10]().

- **Authentication Errors**: Thrown if no API key or auth token is provided during client initialization [packages/sdk/src/client.ts:22-23](), or if an auth token provider returns an empty token [packages/sdk/src/http/index.ts:165-169]().
- **Network Errors**: The internal `HttpClient` handles network issues and transient HTTP responses (e.g., 408, 425, 429, 5xx) with retries and wraps them in a `Context7Error` [packages/sdk/src/http/index.ts:137-145]().
- **Invalid Response Errors**: Thrown if the API returns an undefined result when one is expected [packages/sdk/src/commands/command.ts:29-32]().

Sources: [packages/sdk/src/client.ts:10](), [packages/sdk/src/client.test.ts:18-23](), [packages/sdk/src/client.test.ts:52-62](), [packages/sdk/src/http/index.ts:137-145](), [packages/sdk/src/commands/command.ts:29-32]()

---

## Related Pages

For detailed usage instructions and examples:
- [SDK Installation and Setup](#6.1) - Installation via npm/yarn/pnpm and initialization patterns.
- [SDK Usage Examples](#6.2) - Common usage patterns for search and context retrieval.
- [SDK API Reference](#6.3) - Complete reference for classes, interfaces, and methods.

For alternative integration methods:
- [AI SDK Tools](#7) - Vercel AI SDK integration which uses this SDK internally [packages/pnpm-lock.yaml:194-196]().
- [Public API Reference](#5) - Direct REST API documentation for non-TypeScript environments.

---

