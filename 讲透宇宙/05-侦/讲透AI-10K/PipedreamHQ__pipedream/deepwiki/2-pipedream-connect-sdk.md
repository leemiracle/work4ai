<!-- source: DeepWiki mcp.deepwiki.com · repo PipedreamHQ/pipedream · page 2 Pipedream Connect SDK · fetched 2026-11-19 -->

# Pipedream Connect SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/csvbox/common/constants.mjs](components/csvbox/common/constants.mjs)
- [components/csvbox/csvbox.app.mjs](components/csvbox/csvbox.app.mjs)
- [components/csvbox/package.json](components/csvbox/package.json)
- [components/csvbox/sources/new-row-instant/new-row-instant.mjs](components/csvbox/sources/new-row-instant/new-row-instant.mjs)
- [components/csvbox/sources/new-row-instant/test-event.mjs](components/csvbox/sources/new-row-instant/test-event.mjs)
- [eslint.config.mjs](eslint.config.mjs)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/sdk/CHANGELOG.md](packages/sdk/CHANGELOG.md)
- [packages/sdk/jest.config.js](packages/sdk/jest.config.js)
- [packages/sdk/package.json](packages/sdk/package.json)
- [packages/sdk/scripts/updateVersion.js](packages/sdk/scripts/updateVersion.js)
- [packages/sdk/src/browser/index.ts](packages/sdk/src/browser/index.ts)
- [packages/sdk/src/server/__tests__/server.test.ts](packages/sdk/src/server/__tests__/server.test.ts)
- [packages/sdk/src/server/cli.ts](packages/sdk/src/server/cli.ts)
- [packages/sdk/src/server/index.ts](packages/sdk/src/server/index.ts)
- [packages/sdk/src/shared/component.ts](packages/sdk/src/shared/component.ts)
- [packages/sdk/src/shared/index.ts](packages/sdk/src/shared/index.ts)
- [packages/sdk/tsconfig.browser.json](packages/sdk/tsconfig.browser.json)
- [packages/sdk/tsconfig.node.json](packages/sdk/tsconfig.node.json)
- [packages/sdk/tsup.browser.config.js](packages/sdk/tsup.browser.config.js)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



The Pipedream Connect SDK (`@pipedream/sdk`) is a TypeScript/JavaScript library that enables developers to programmatically interact with the Pipedream Connect API. It provides two distinct client implementations: `BackendClient` for server-side environments with OAuth credentials, and `BrowserClient` for client-side environments using token callbacks. The SDK abstracts API interactions for managing end-user connected accounts, configuring and executing components, deploying event triggers, and managing workflows.

This page provides an overview of the SDK's architecture, package structure, and core capabilities. For detailed information about specific topics, see:
- SDK architecture and build system: [SDK Architecture](#2.1)
- Server-side operations with OAuth: [BackendClient (Server-Side)](#2.2)
- Browser-side operations with token callbacks: [BrowserClient (Client-Side)](#2.3)
- Complete API method reference: [Connect API Reference](#2.4)
- Authentication patterns and security: [Authentication and Token Management](#2.5)

## Package Structure and Exports

The SDK is organized as a monorepo package with environment-specific entry points that enable optimal code delivery for each target platform.

**Package Entry Points**

```mermaid
graph TB
    PKG["@pipedream/sdk<br/>package.json"]
    
    subgraph "Main Exports"
        DEFAULT["default export<br/>./dist/server.js"]
        SERVER["./server<br/>server.js / server.cjs"]
        BROWSER["./browser<br/>browser.js / browser.cjs"]
    end
    
    subgraph "Source Structure"
        SHARED["src/shared/<br/>BaseClient + Types"]
        SERVER_SRC["src/server/<br/>BackendClient"]
        BROWSER_SRC["src/browser/<br/>BrowserClient"]
        VERSION["src/version.ts"]
    end
    
    subgraph "Build Outputs"
        SERVER_DIST["dist/server.js<br/>dist/server.cjs<br/>dist/server.d.ts"]
        BROWSER_DIST["dist/browser.js<br/>dist/browser.cjs<br/>dist/browser.d.ts"]
    end
    
    PKG --> DEFAULT
    PKG --> SERVER
    PKG --> BROWSER
    
    SHARED --> SERVER_SRC
    SHARED --> BROWSER_SRC
    VERSION --> SERVER_SRC
    VERSION --> BROWSER_SRC
    
    SERVER_SRC --> SERVER_DIST
    BROWSER_SRC --> BROWSER_DIST
    
    DEFAULT -.-> SERVER_DIST
    SERVER -.-> SERVER_DIST
    BROWSER -.-> BROWSER_DIST
```

Sources: [packages/sdk/package.json:1-68]()

The package exports three entry points defined in [packages/sdk/package.json:10-27]():
- Default export (`"."`) resolves to `./dist/server.js` for Node.js environments
- Named export (`"./server"`) explicitly targets server builds (ESM and CJS)
- Named export (`"./browser"`) explicitly targets browser builds with minified output

**Dual Build Strategy**

| Target | Format | Configuration | Output | Minified |
|--------|--------|---------------|--------|----------|
| Server | ESM + CJS | `tsconfig.node.json` | `dist/server.js`, `dist/server.cjs` | No |
| Browser | ESM + CJS | `tsconfig.browser.json` | `dist/browser.js`, `dist/browser.cjs` | Yes |

Sources: [packages/sdk/package.json:29-46](), [packages/sdk/tsconfig.node.json:1-31](), [packages/sdk/tsconfig.browser.json:1-23]()

The build process uses `tsup` with separate configurations for server and browser environments. The browser build targets `es2017` with DOM types and produces minified output optimized for client-side delivery [packages/sdk/tsup.browser.config.js:1-15](). The server build targets `NodeNext` module resolution with Node.js types [packages/sdk/tsconfig.node.json:3-17]().

## Client Architecture

The SDK implements a shared-core architecture where common functionality resides in `BaseClient`, and environment-specific behavior is implemented in `BackendClient` and `BrowserClient`.

**Class Hierarchy and Responsibilities**

```mermaid
graph TB
    subgraph "Shared Core"
        BASE["BaseClient<br/>src/shared/index.ts"]
        TYPES["Shared Types<br/>App, Account, Component<br/>ConfigurableProps"]
        COMPONENT["Component Types<br/>src/shared/component.ts<br/>V1Component, ConfiguredProps"]
    end
    
    subgraph "Server Environment"
        BACKEND["BackendClient<br/>src/server/index.ts<br/>extends BaseClient"]
        OAUTH["OAuth Client<br/>oauth4webapi"]
        BACKEND_TYPES["BackendClientOpts<br/>OAuthCredentials<br/>ProjectEnvironment"]
    end
    
    subgraph "Browser Environment"
        BROWSER["BrowserClient<br/>src/browser/index.ts<br/>extends BaseClient"]
        TOKEN_CB["TokenCallback<br/>Promise&lt;ConnectTokenResponse&gt;"]
        IFRAME["IFrame Management<br/>connectAccount()"]
    end
    
    subgraph "Factory Functions"
        CREATE_BACKEND["createBackendClient()<br/>src/server/index.ts:186"]
        CREATE_BROWSER["createFrontendClient()<br/>src/browser/index.ts:148"]
    end
    
    BASE --> BACKEND
    BASE --> BROWSER
    TYPES -.-> BASE
    COMPONENT -.-> TYPES
    
    BACKEND_TYPES -.-> BACKEND
    OAUTH -.-> BACKEND
    
    TOKEN_CB -.-> BROWSER
    IFRAME -.-> BROWSER
    
    CREATE_BACKEND --> BACKEND
    CREATE_BROWSER --> BROWSER
```

Sources: [packages/sdk/src/shared/index.ts:1-1126](), [packages/sdk/src/server/index.ts:1-492](), [packages/sdk/src/browser/index.ts:1-358]()

**BaseClient Core Methods**

The `BaseClient` class provides the foundation for both client implementations, implementing shared methods for API communication:

| Method Category | Key Methods | Purpose |
|----------------|-------------|---------|
| Apps API | `apps()`, `app()`, `getAppCategories()` | List and retrieve app metadata |
| Accounts API | `getAccounts()`, `deleteExternalUser()` | Manage connected accounts |
| Components API | `components()`, `component()`, `configureComponent()`, `reloadComponentProps()` | Discover and configure components |
| Actions API | `runAction()` | Execute action components synchronously |
| Triggers API | `getTriggers()`, `getTrigger()`, `deployTrigger()`, `updateTrigger()`, `deleteTrigger()` | Deploy and manage event sources |
| Workflows API | `getWorkflows()`, `createWorkflow()`, `updateWorkflow()`, `deleteWorkflow()` | Manage workflow definitions |
| Proxy API | `makeProxyRequest()` | Make authenticated requests to third-party APIs |

Sources: [packages/sdk/src/shared/index.ts:828-1126]()

## Authentication Patterns

The SDK implements different authentication strategies depending on the execution environment, ensuring security best practices for each context.

**Authentication Flow Comparison**

```mermaid
graph LR
    subgraph "Server-Side (BackendClient)"
        S_CREDS["OAuth Credentials<br/>clientId + clientSecret"]
        S_TOKEN["Access Token<br/>oauth4webapi"]
        S_REFRESH["Auto-refresh<br/>expires_in < 1s"]
        S_AUTH["Authorization: Bearer &lt;token&gt;"]
        
        S_CREDS --> S_TOKEN
        S_TOKEN --> S_REFRESH
        S_REFRESH --> S_AUTH
    end
    
    subgraph "Browser-Side (BrowserClient)"
        B_CALLBACK["TokenCallback<br/>() => Promise&lt;token&gt;"]
        B_BACKEND["Backend API Call<br/>createConnectToken()"]
        B_TOKEN["Connect Token<br/>expires_at"]
        B_AUTH["Authorization: Bearer &lt;token&gt;"]
        
        B_CALLBACK --> B_BACKEND
        B_BACKEND --> B_TOKEN
        B_TOKEN --> B_AUTH
    end
    
    subgraph "Pipedream Connect API"
        API["api.pipedream.com/v1/connect"]
    end
    
    S_AUTH --> API
    B_AUTH --> API
```

Sources: [packages/sdk/src/server/index.ts:260-330](), [packages/sdk/src/browser/index.ts:179-216]()

**BackendClient Authentication**

The `BackendClient` uses OAuth 2.0 client credentials flow with automatic token refresh:

1. Accepts `OAuthCredentials` containing `clientId` and `clientSecret` [packages/sdk/src/server/index.ts:15-18]()
2. Exchanges credentials for access token via `oauth4webapi` library [packages/sdk/src/server/index.ts:281-324]()
3. Caches token with `expiresAt` timestamp [packages/sdk/src/server/index.ts:312-315]()
4. Automatically refreshes when expiration within 1 second [packages/sdk/src/server/index.ts:294]()
5. Includes `project_id` and `environment` in token request [packages/sdk/src/server/index.ts:307-308]()

Alternatively, `BackendClient` can be initialized with a static access token [packages/sdk/src/server/index.ts:219-220]().

**BrowserClient Authentication**

The `BrowserClient` uses a token callback pattern to fetch short-lived tokens:

1. Accepts `TokenCallback` function that returns `ConnectTokenResponse` [packages/sdk/src/browser/index.ts:51-53]()
2. Callback invoked with `externalUserId` parameter [packages/sdk/src/browser/index.ts:204-211]()
3. Token cached until `expires_at` timestamp [packages/sdk/src/browser/index.ts:180-185]()
4. Single in-flight request prevents concurrent token fetches [packages/sdk/src/browser/index.ts:188-213]()
5. Token refreshed after account connection completes [packages/sdk/src/browser/index.ts:291]()

Sources: [packages/sdk/src/browser/index.ts:179-350]()

## Component Configuration System

The SDK provides a sophisticated system for dynamically configuring component properties based on user selections and external data sources.

**Component Configuration Flow**

```mermaid
sequenceDiagram
    participant Client
    participant SDK as "BaseClient"
    participant API as "Connect API"
    participant Component as "Component Runtime"
    
    Client->>SDK: components({ app: "github" })
    SDK->>API: GET /components?app=github
    API-->>SDK: { data: [V1Component[]] }
    SDK-->>Client: GetComponentsResponse
    
    Note over Client: User selects component
    
    Client->>SDK: configureComponent({<br/>componentId: "github-list-repos",<br/>propName: "owner",<br/>configuredProps: {} })
    SDK->>API: POST /components/configure
    API->>Component: Execute options() function
    Component-->>API: options: [{ label, value }]
    API-->>SDK: ConfigureComponentResponse
    SDK-->>Client: { options, stringOptions }
    
    Note over Client: User selects option
    
    Client->>SDK: reloadComponentProps({<br/>componentId, configuredProps })
    SDK->>API: POST /components/reload
    API->>Component: Execute component with new props
    Component-->>API: dynamicProps
    API-->>SDK: ReloadComponentPropsResponse
    SDK-->>Client: { dynamicProps: { id, configurableProps } }
```

Sources: [packages/sdk/src/shared/index.ts:162-256](), [packages/sdk/src/shared/index.ts:384-473]()

**ConfigurableProps Type System**

The SDK defines a comprehensive type system for component properties:

| Prop Type | TypeScript Type | Purpose | Example |
|-----------|----------------|---------|---------|
| `app` | `ConfigurablePropApp` | OAuth account selection | GitHub account |
| `string` | `ConfigurablePropString` | Text input with optional secret flag | API endpoint URL |
| `string[]` | `ConfigurablePropStringArray` | Array of strings | Email recipients |
| `integer` | `ConfigurablePropInteger` | Numeric input with min/max | Page size |
| `boolean` | `ConfigurablePropBoolean` | Checkbox | Include metadata |
| `object` | `ConfigurablePropObject` | Structured data | Filter criteria |
| `http_request` | `ConfigurablePropHttpRequest` | HTTP request builder | Webhook payload |
| `$.interface.timer` | `ConfigurablePropTimer` | Cron schedule | Every 15 minutes |
| `$.interface.http` | `ConfigurablePropHttp` | HTTP endpoint | Webhook receiver |

Sources: [packages/sdk/src/shared/component.ts:1-310]()

Each `ConfigurableProp` type includes metadata fields:
- `name`: Key for accessing value in `configuredProps` [packages/sdk/src/shared/component.ts:7]()
- `label`: Display label for UI [packages/sdk/src/shared/component.ts:16]()
- `description`: Help text [packages/sdk/src/shared/component.ts:18]()
- `optional`: Whether prop is required [packages/sdk/src/shared/component.ts:19]()
- `remoteOptions`: Enables dynamic option loading [packages/sdk/src/shared/component.ts:34]()
- `reloadProps`: Triggers prop reload after value change [packages/sdk/src/shared/component.ts:47]()
- `withLabel`: Requires label-value object format [packages/sdk/src/shared/component.ts:54]()

## Action Execution and Trigger Deployment

The SDK provides methods for executing actions synchronously and deploying event triggers that run continuously.

**Action Execution**

```mermaid
graph TB
    subgraph "Action Execution"
        RUN_OPTS["RunActionOpts<br/>actionId<br/>configuredProps<br/>dynamicPropsId<br/>stashId"]
        RUN_METHOD["runAction()<br/>POST /actions/run"]
        RESPONSE["RunActionResponse<br/>exports<br/>ret<br/>os[]<br/>stashId"]
        
        RUN_OPTS --> RUN_METHOD
        RUN_METHOD --> RESPONSE
    end
    
    subgraph "Component Runtime"
        PROPS["Configured Props<br/>Validation"]
        EXEC["Component.run()<br/>Synchronous Execution"]
        EXPORT["$.export()<br/>Step Exports"]
        RETURN["return value"]
        
        PROPS --> EXEC
        EXEC --> EXPORT
        EXEC --> RETURN
    end
    
    RUN_METHOD --> PROPS
    EXPORT --> RESPONSE
    RETURN --> RESPONSE
```

Sources: [packages/sdk/src/shared/index.ts:600-656]()

The `runAction()` method accepts `RunActionOpts` [packages/sdk/src/shared/index.ts:602-629]() and returns `RunActionResponse` [packages/sdk/src/shared/index.ts:632-656](). The response includes:
- `exports`: Key-value pairs from `$.export()` calls
- `ret`: The value returned by the component
- `os`: Array of console output logs
- `stashId`: Optional file stash identifier for persisting `/tmp` directory

**Trigger Deployment**

```mermaid
graph TB
    subgraph "Trigger Deployment"
        DEPLOY_OPTS["DeployTriggerOpts<br/>triggerId<br/>configuredProps<br/>workflowId/webhookUrl"]
        DEPLOY_METHOD["deployTrigger()<br/>POST /triggers/deploy"]
        DEPLOY_RESP["DeployTriggerResponse<br/>data: V1DeployedComponent"]
        
        DEPLOY_OPTS --> DEPLOY_METHOD
        DEPLOY_METHOD --> DEPLOY_RESP
    end
    
    subgraph "Deployed Trigger Runtime"
        INIT["Component Initialization<br/>hooks.activate()"]
        POLL["Polling Loop<br/>or<br/>Webhook Receiver"]
        EMIT["$emit()<br/>Event Emission"]
        TARGET["Workflow/Webhook<br/>Event Delivery"]
        
        INIT --> POLL
        POLL --> EMIT
        EMIT --> TARGET
    end
    
    subgraph "Trigger Management"
        GET["getTrigger(id)<br/>GET /triggers/:id"]
        UPDATE["updateTrigger(id, props)<br/>PUT /triggers/:id"]
        DELETE["deleteTrigger(id)<br/>DELETE /triggers/:id"]
    end
    
    DEPLOY_METHOD --> INIT
    DEPLOY_RESP --> GET
    GET --> UPDATE
    GET --> DELETE
```

Sources: [packages/sdk/src/shared/index.ts:660-770]()

Deployed triggers run continuously until deleted [packages/sdk/src/shared/index.ts:697-700](). The `V1DeployedComponent` type includes:
- `id`: Unique deployment identifier [packages/sdk/src/shared/component.ts:271]()
- `configured_props`: Final prop values [packages/sdk/src/shared/component.ts:275]()
- `endpoint_url`: HTTP interface URL if applicable [packages/sdk/src/shared/component.ts:286]()
- `active`: Deployment status [packages/sdk/src/shared/component.ts:276]()

## SDK Dependencies and Version Management

The SDK has minimal external dependencies to reduce bundle size and maintain compatibility across environments.

**Runtime Dependencies**

| Package | Version | Purpose | Used By |
|---------|---------|---------|---------|
| `oauth4webapi` | ^3.1.4 | OAuth 2.0 client implementation | BackendClient |
| `@rails/actioncable` | ^8.0.0 | WebSocket for async operations | BaseClient (async) |
| `ws` | ^8.18.0 | Node.js WebSocket fallback | Server async operations |
| `commander` | ^12.1.0 | CLI argument parsing | Server CLI tool |

Sources: [packages/sdk/package.json:62-67]()

The SDK version is automatically updated during build via [packages/sdk/scripts/updateVersion.js:1-13](), which reads `package.json` version and writes to [packages/sdk/src/version.ts](). The version is included in API requests via `x-pd-sdk-version` header.

**Development Dependencies**

| Package | Purpose |
|---------|---------|
| `typescript` | Type checking and compilation |
| `tsup` | Build tool for dual-format output |
| `jest` | Test runner |
| `ts-jest` | TypeScript support for Jest |
| `@types/node`, `@types/ws`, `@types/rails__actioncable` | Type definitions |

Sources: [packages/sdk/package.json:50-61]()

## CLI Tool

The SDK includes a command-line tool for interacting with the Connect API from the terminal. The CLI is built on the `BackendClient` and requires environment variables for authentication.

**CLI Initialization**

```mermaid
graph TB
    ENV["Environment Variables<br/>CLIENT_ID<br/>CLIENT_SECRET<br/>PROJECT_ID<br/>API_HOST<br/>ENVIRONMENT"]
    CLI["CLI Entry Point<br/>src/server/cli.ts"]
    BACKEND["BackendClient Instance<br/>createBackendClient()"]
    COMMANDER["Commander Program<br/>Command Definitions"]
    
    ENV --> CLI
    CLI --> BACKEND
    CLI --> COMMANDER
    
    subgraph "Available Commands"
        LIST_INFO["list-project-info"]
        CREATE_TOKEN["create-connect-token"]
        GET_ACCTS["get-accounts"]
        DEL_ACCT["delete-account"]
        LIST_APPS["list-apps"]
        GET_APP["get-app"]
        LIST_COMPS["list-components"]
        CONFIGURE["configure-component"]
    end
    
    COMMANDER --> LIST_INFO
    COMMANDER --> CREATE_TOKEN
    COMMANDER --> GET_ACCTS
    COMMANDER --> DEL_ACCT
    COMMANDER --> LIST_APPS
    COMMANDER --> GET_APP
    COMMANDER --> LIST_COMPS
    COMMANDER --> CONFIGURE
```

Sources: [packages/sdk/src/server/cli.ts:1-241]()

The CLI tool initializes a `BackendClient` instance using environment variables [packages/sdk/src/server/cli.ts:4-23]() and defines commands using `commander` [packages/sdk/src/server/cli.ts:25-28](). Example commands include:
- `list-project-info`: Retrieve project metadata and linked apps [packages/sdk/src/server/cli.ts:38-48]()
- `create-connect-token <externalUserId>`: Generate token for browser client [packages/sdk/src/server/cli.ts:86-108]()
- `get-accounts`: List all connected accounts [packages/sdk/src/server/cli.ts:110-126]()
- `configure-component`: Configure component prop with remote options [packages/sdk/src/server/cli.ts:200-222]()

## Testing Infrastructure

The SDK includes comprehensive test coverage using Jest with custom fetch mocking utilities.

**Test Organization**

```mermaid
graph TB
    subgraph "Test Files"
        SERVER_TEST["src/server/__tests__/server.test.ts<br/>BackendClient Tests"]
        MOCK["setupFetchMock()<br/>Custom Fetch Mock"]
    end
    
    subgraph "Test Categories"
        AUTH["OAuth Token Tests<br/>expectAccessTokenSuccess()"]
        REQUESTS["API Request Tests<br/>makeRequest()"]
        CONNECT["Connect API Tests<br/>createConnectToken()"]
        ACCOUNTS["Account Management<br/>getAccounts(), deleteAccount()"]
        COMPONENTS["Component API<br/>configureComponent()"]
        ACTIONS["Action Execution<br/>runAction()"]
        PROXY["Proxy Requests<br/>makeProxyRequest()"]
    end
    
    SERVER_TEST --> MOCK
    MOCK --> AUTH
    MOCK --> REQUESTS
    
    SERVER_TEST --> CONNECT
    SERVER_TEST --> ACCOUNTS
    SERVER_TEST --> COMPONENTS
    SERVER_TEST --> ACTIONS
    SERVER_TEST --> PROXY
```

Sources: [packages/sdk/src/server/__tests__/server.test.ts:1-697]()

The test suite uses a custom `fetchMock` utility [packages/sdk/src/server/__tests__/server.test.ts:10]() that provides:
- Request/response expectation matching [packages/sdk/src/server/__tests__/server.test.ts:49-66]()
- OAuth token success/failure simulation [packages/sdk/src/server/__tests__/server.test.ts:116-128]()
- Header verification including authorization [packages/sdk/src/server/__tests__/server.test.ts:146-158]()

Test execution is configured in [packages/sdk/jest.config.js:1-31]() with ESM support via `ts-jest` transform [packages/sdk/jest.config.js:23-29]().

## Usage in Connect React

The SDK serves as the foundation for the `@pipedream/connect-react` package, which provides React components for embedding Pipedream integrations in web applications.

**Integration Pattern**

```mermaid
graph TB
    subgraph "Developer's Backend"
        BACKEND_CLIENT["BackendClient<br/>OAuth Credentials"]
        TOKEN_ENDPOINT["Token API Endpoint<br/>POST /api/connect-token"]
        
        BACKEND_CLIENT --> TOKEN_ENDPOINT
    end
    
    subgraph "Developer's Frontend"
        REACT_APP["React Application"]
        PROVIDER["FrontendClientProvider<br/>tokenCallback prop"]
        COMPONENT_FORM["ComponentForm<br/>Dynamic UI"]
        
        REACT_APP --> PROVIDER
        PROVIDER --> COMPONENT_FORM
    end
    
    subgraph "@pipedream/sdk (Browser)"
        BROWSER_CLIENT["BrowserClient<br/>createFrontendClient()"]
        TOKEN_CALLBACK["TokenCallback<br/>fetch('/api/connect-token')"]
        
        TOKEN_CALLBACK -.-> TOKEN_ENDPOINT
        BROWSER_CLIENT --> TOKEN_CALLBACK
    end
    
    subgraph "Pipedream Connect API"
        API["api.pipedream.com/v1/connect"]
    end
    
    PROVIDER --> BROWSER_CLIENT
    BROWSER_CLIENT --> API
```

Sources: High-level diagram from "Diagram 5: Connect React and Component Configuration System"

The `BrowserClient` is instantiated by `FrontendClientProvider` with a `tokenCallback` that fetches tokens from the developer's backend. This pattern ensures OAuth credentials never reach the browser while enabling secure API access for component configuration and account management.

---

**Key SDK Capabilities Summary**

| Capability | BackendClient | BrowserClient | Notes |
|------------|---------------|---------------|-------|
| Apps API | ✓ | ✓ | List and retrieve app metadata |
| Accounts API | ✓ Full | ✓ Read-only | Backend can delete accounts |
| Components API | ✓ | ✓ | Configure and execute components |
| Actions API | ✓ | ✓ | Execute actions synchronously |
| Triggers API | ✓ | ✗ | Deploy continuous event sources |
| Workflows API | ✓ | ✗ | Manage workflow definitions |
| Proxy API | ✓ | ✗ | Make authenticated third-party requests |
| Connect Tokens | ✓ Create | ✗ | Backend creates tokens for browser |
| Account Connection | ✗ | ✓ | Browser handles OAuth via iframe |

Sources: [packages/sdk/src/shared/index.ts:828-1126](), [packages/sdk/src/server/index.ts:186-491](), [packages/sdk/src/browser/index.ts:148-357]()

---

