<!-- source: DeepWiki mcp.deepwiki.com · repo PipedreamHQ/pipedream · page 1 Pipedream Overview · fetched 2026-11-19 -->

# Pipedream Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitpod.Dockerfile](.gitpod.Dockerfile)
- [.gitpod.yml](.gitpod.yml)
- [.spellcheck.yml](.spellcheck.yml)
- [.wordlist.txt](.wordlist.txt)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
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
- [scripts/gitpod_api_wizard.sh](scripts/gitpod_api_wizard.sh)

</details>



## Purpose and Scope

This document provides a high-level introduction to the Pipedream repository and its major systems. It covers the platform's purpose as an integration platform for developers, the repository's structure and contents, and how the major systems (SDK, components, CI/CD, documentation) work together. For detailed information about specific subsystems, see:

- Core platform concepts and workflows: [Core Concepts](#1.1)
- Repository organization and build structure: [Repository Structure](#1.2)
- SDK architecture and programmatic API access: [Pipedream Connect SDK](#2)
- Component development patterns: [Component System](#3)
- CI/CD and publishing workflows: [CI/CD & Publishing](#4)

---

## What is Pipedream?

Pipedream is an integration platform for developers. The platform provides hosted infrastructure for event-driven automations with over 1,000 pre-built integration components and support for custom code in Node.js, Python, Golang, and Bash.

Key characteristics:
- **Component Registry**: 1,000+ pre-built actions and event sources located in [components/](https://github.com/PipedreamHQ/pipedream/tree/master/components)
- **Multi-language Support**: Node.js, Python, Go, Bash code steps in workflows
- **Free Tier**: Available for individual developers with documented [limits](https://docs.pipedream.com/limits/)
- **Open Source**: Component source code and SDK published on GitHub

The platform combines pre-built components with custom code execution, enabling workflows that use both approaches.

**Sources:** [README.md:10-18](), [package.json:1-136]()

---

## Repository Structure

This monorepo contains the open-source components of Pipedream:

```
pipedream/
├── packages/
│   ├── sdk/                    # @pipedream/sdk package
│   ├── platform/               # @pipedream/platform shared utilities
│   └── connect-react/          # @pipedream/connect-react UI components
├── components/                 # 1000+ integration components
│   ├── {app_name}/
│   │   ├── {app_name}.app.mjs
│   │   ├── actions/
│   │   ├── sources/
│   │   └── common/
├── docs/                       # VuePress documentation
├── docs-v2/                    # Next.js documentation (Connect API)
├── .github/workflows/          # GitHub Actions CI/CD
├── tsconfig.json               # Root TypeScript composite project
├── package.json                # pnpm workspace configuration
└── pnpm-lock.yaml              # Dependency lockfile
```

The repository uses **pnpm workspaces** [package.json:1-136]() to manage dependencies across packages. The root [tsconfig.json]() defines a TypeScript composite project with references to 60+ component packages for incremental compilation.

**Sources:** [package.json:1-136](), [pnpm-lock.yaml:1-50](), [README.md:20-26]()

---

## Repository Architecture

### Core Packages and Dependencies

```mermaid
graph TB
    subgraph "pnpm Workspace"
        RootPkg["package.json<br/>pnpm workspace root"]
        
        subgraph "Core Packages"
            SDK["packages/sdk/<br/>@pipedream/sdk"]
            Platform["packages/platform/<br/>@pipedream/platform"]
            ConnectReact["packages/connect-react/<br/>@pipedream/connect-react"]
        end
        
        subgraph "Component Packages"
            CSVBox["components/csvbox/<br/>csvbox.app.mjs"]
            Notion["components/notion/"]
            Gmail["components/gmail/"]
            Others["...1000+ components"]
        end
        
        subgraph "Build System"
            RootTS["tsconfig.json<br/>composite: true"]
            SDKTSNode["packages/sdk/tsconfig.node.json"]
            SDKTSBrowser["packages/sdk/tsconfig.browser.json"]
        end
    end
    
    SDK --> Platform
    ConnectReact --> SDK
    CSVBox --> Platform
    Notion --> Platform
    Gmail --> Platform
    Others --> Platform
    
    RootTS --> SDKTSNode
    RootTS --> SDKTSBrowser
    RootTS --> CSVBox
    RootTS --> Notion
    
    style SDK fill:#f9f9f9
    style Platform fill:#f9f9f9
    style RootTS fill:#f9f9f9
```

**Package Manager**: The repository uses pnpm workspaces configured in [package.json:90-134](). The `pnpm.overrides` section enforces specific versions of dependencies like `axios`, `form-data`, and security-critical packages.

**TypeScript Build**: The root [tsconfig.json]() uses TypeScript's composite project feature with references to enable incremental compilation across the monorepo.

**Sources:** [package.json:1-136](), [pnpm-lock.yaml:1-1000](), [packages/sdk/package.json:1-69]()

---

### SDK Package Structure

```mermaid
graph LR
    subgraph "packages/sdk/src/"
        subgraph "shared/"
            BaseClient["shared/index.ts<br/>BaseClient class"]
            ComponentTypes["shared/component.ts<br/>ConfigurableProp types"]
        end
        
        subgraph "server/"
            ServerIndex["server/index.ts<br/>BackendClient class"]
            ServerCLI["server/cli.ts<br/>CLI tool"]
        end
        
        subgraph "browser/"
            BrowserIndex["browser/index.ts<br/>BrowserClient class"]
        end
    end
    
    subgraph "Build Outputs"
        DistServer["dist/server/<br/>server.js, server.cjs"]
        DistBrowser["dist/browser/<br/>browser.js (minified)"]
    end
    
    ServerIndex --> BaseClient
    BrowserIndex --> BaseClient
    ServerIndex --> ComponentTypes
    BrowserIndex --> ComponentTypes
    
    ServerIndex --> DistServer
    BrowserIndex --> DistBrowser
    ServerCLI --> DistServer
```

The SDK exports multiple entry points defined in [packages/sdk/package.json:10-28]():
- **Main export** (`"."`) resolves to server build by default
- **Server export** (`"/server"`) for Node.js environments (CJS + ESM)
- **Browser export** (`"/browser"`) for browser environments (ESM minified)

**Sources:** [packages/sdk/src/server/index.ts:1-492](), [packages/sdk/src/browser/index.ts:1-280](), [packages/sdk/src/shared/index.ts:1-800](), [packages/sdk/package.json:1-69]()

---

## SDK: Programmatic API Access

The `@pipedream/sdk` package provides TypeScript/JavaScript clients for the Pipedream Connect API. It implements two client classes:

### Client Classes

| Class | File | Use Case | Auth Method |
|-------|------|----------|-------------|
| `BackendClient` | [packages/sdk/src/server/index.ts:193-491]() | Server-side API calls | OAuth 2.0 client credentials |
| `BrowserClient` | [packages/sdk/src/browser/index.ts:155-280]() | Browser-based API calls | Token callback function |
| `BaseClient` | [packages/sdk/src/shared/index.ts:1-800]() | Shared API methods | (abstract) |

Both `BackendClient` and `BrowserClient` extend `BaseClient`, which provides methods for:
- Account management: `getAccounts()`, `getAccountById()`, `deleteAccount()`
- App discovery: `getApps()`, `getApp()`, `getAppCategories()`
- Component operations: `getComponents()`, `getComponent()`, `configureComponent()`
- Action execution: `runAction()`
- Trigger deployment: `deployTrigger()`, `getTriggers()`, `updateTrigger()`
- Proxy requests: `makeProxyRequest()`

### Authentication Flow

```mermaid
sequenceDiagram
    participant Dev as "Developer Server"
    participant BC as "BackendClient"
    participant Auth as "OAuth Token Endpoint"
    participant API as "Connect API"
    
    Dev->>BC: createBackendClient(credentials)
    BC->>Auth: clientCredentialsGrantRequest()
    Auth-->>BC: access_token + expires_in
    BC->>API: API request with Bearer token
    API-->>BC: Response
    BC-->>Dev: Return data
    
    Note over BC: Token cached until expiration
```

The `BackendClient` uses the `oauth4webapi` library [packages/sdk/src/server/index.ts:5]() to implement OAuth 2.0 client credentials flow. Tokens are cached in memory with expiration tracking [packages/sdk/src/server/index.ts:199-202]().

**Sources:** [packages/sdk/src/server/index.ts:1-492](), [packages/sdk/src/browser/index.ts:1-280](), [packages/sdk/src/shared/index.ts:1-800](), [packages/sdk/package.json:1-69]()

---

## Component Structure

Components are organized in `components/{app_name}/` directories. Each component package follows a standard structure:

### Component File Organization

```
components/csvbox/
├── package.json                    # Package metadata and dependencies
├── csvbox.app.mjs                  # App definition with auth and methods
├── common/
│   └── constants.mjs               # Shared constants (API URLs, etc.)
├── actions/
│   └── *.mjs                       # Action components
└── sources/
    └── new-row-instant/
        ├── new-row-instant.mjs     # Source component definition
        └── test-event.mjs          # Sample event data
```

### App Definition Pattern

App definitions (`{app}.app.mjs`) provide:
1. **Authentication**: OAuth credentials or API keys via `this.$auth`
2. **propDefinitions**: Reusable property configurations with dynamic options
3. **methods**: API wrapper functions for common operations

Example from [components/csvbox/csvbox.app.mjs:4-86]():

```javascript
export default {
  type: "app",
  app: "csvbox",
  propDefinitions: {
    sheetId: {
      type: "string",
      label: "Sheet",
      async options() {
        const { data } = await this.listSheets();
        return data.map((sheet) => ({
          label: sheet.name,
          value: sheet.value,
        }));
      },
    },
  },
  methods: {
    _getUrl(path) {
      return `${constants.BASE_URL}${path}`;
    },
    _getHeaders(headers) {
      return {
        ...headers,
        "x-csvbox-api-key": this._getAuthKeys(),
      };
    },
    async _makeRequest({ $ = this, path, ...otherConfig } = {}) {
      const config = {
        url: this._getUrl(path),
        headers: this._getHeaders(),
        ...otherConfig,
      };
      return axios($, config);
    },
  },
};
```

### Component Types

| Type | Base Props | Key Methods | Example |
|------|-----------|-------------|---------|
| **Source** | `db`, `http`, `timer` | `activate()`, `deactivate()`, `run()` | [components/csvbox/sources/new-row-instant/new-row-instant.mjs:4-90]() |
| **Action** | `app` (from propDefinitions) | `run()` | `components/{app}/actions/*.mjs` |

Sources use special interface props:
- `$.interface.http`: Provides webhook endpoint via `this.http.endpoint`
- `$.interface.timer`: Provides timer configuration via `this.timer`
- `$.service.db`: Provides key-value state storage via `this.db`

**Sources:** [components/csvbox/csvbox.app.mjs:1-86](), [components/csvbox/sources/new-row-instant/new-row-instant.mjs:1-90](), [components/csvbox/package.json:1-19]()

---

## CI/CD Pipeline

The repository uses GitHub Actions workflows in `.github/workflows/` for validation and publishing.

### Pull Request Validation

Pull requests trigger validation checks that run:

1. **Spellcheck** [.spellcheck.yml:1-28](): Uses PySpelling with custom wordlist [.wordlist.txt:1-1080]()
2. **ESLint** [eslint.config.mjs:1-200](): Enforces component structure rules from `@pipedream/eslint-plugin-pipedream`
3. **TypeScript Build**: Compiles TypeScript components via `pnpm run build` [package.json:32]()
4. **SDK Tests**: Runs Jest tests in `packages/sdk/` [packages/sdk/jest.config.js:1-32]()
5. **Version Check**: Validates that changed components have incremented version numbers

### Publishing Workflow

```mermaid
flowchart TD
    Push["Push to master"]
    DetectChanges["Detect changed files"]
    
    subgraph "Component Publishing"
        JSComponents["Filter *.mjs, *.js files"]
        TSComponents["Filter *.ts files<br/>Map to dist/*.mjs"]
        PDPublish["pd publish command"]
        GraphQL["GraphQL setComponentRegistry mutation"]
    end
    
    subgraph "Package Publishing"
        PackageChanges["Detect package.json changes"]
        PNPMPublish["pnpm publish -r"]
        NPMRegistry["npm Registry"]
    end
    
    Push --> DetectChanges
    DetectChanges --> JSComponents
    DetectChanges --> TSComponents
    DetectChanges --> PackageChanges
    
    JSComponents --> PDPublish
    TSComponents --> PDPublish
    PDPublish --> GraphQL
    
    PackageChanges --> PNPMPublish
    PNPMPublish --> NPMRegistry
```

**Component Publishing**: Changed components are published to the Pipedream Registry using the `pd` CLI tool, which issues a GraphQL `setComponentRegistry` mutation. TypeScript components are compiled first, then the compiled `.mjs` files in `dist/` are published.

**Package Publishing**: Modified packages (e.g., `@pipedream/sdk`) are published to npm using `pnpm publish -r`, which publishes all changed packages in the workspace recursively.

**Sources:** [.spellcheck.yml:1-28](), [eslint.config.mjs:1-200](), [package.json:30-44](), [CONTRIBUTING.md:62-86]()

---

## Documentation Systems

The repository maintains two parallel documentation systems serving different audiences:

### docs-v2/ (Next.js + MDX)
Modern documentation for **Pipedream Connect**, focused on the SDK and programmatic API usage. Includes interactive demos like token generators and app search components. Targets developers embedding Pipedream into their own applications.

### docs/ (VuePress)
Legacy documentation for the **Pipedream platform**, covering workflows, event sources, actions, code steps, and data stores. Targets users building automations in the Pipedream UI.

### Developer Guidelines

| File | Purpose |
|------|---------|
| `COMPONENT-GUIDELINES.md` | Component development best practices (importance 131) |
| `COMPONENT-API.md` | Component structure and API reference |
| `CONTRIBUTING.md` | Pull request process and contribution guidelines |
| `QUICKSTART.md` | Getting started with component development |

The guidelines are enforced through custom ESLint rules in `@pipedream/eslint-plugin` that validate component properties, metadata, and TypeScript usage.

**Sources:** [README.md:24](), [CONTRIBUTING.md:1-86]()

---

## Development Environment

### Gitpod Configuration

The repository provides a Gitpod workspace configuration for browser-based development:

**Setup Tasks** [.gitpod.yml:7-19]():
1. `npm install --frozen-lockfile`: Installs dependencies
2. Starts `pd` CLI in a terminal pane
3. Runs API key setup wizard [scripts/gitpod_api_wizard.sh:1-41]()

**Docker Image** [.gitpod.Dockerfile:1-6](): Custom image based on `gitpod/workspace-full` with `pd` CLI pre-installed from `https://cli.pipedream.com/linux/amd64/latest/pd.zip`

To open a Gitpod workspace:
```
https://gitpod.io/#https://github.com/<username>/pipedream
```

The workspace automatically configures the `pd` CLI with your API key stored in Gitpod environment variables.

### Code Quality Configuration

**ESLint** [eslint.config.mjs:1-200](): Flat config format with plugins:
- `eslint-plugin-jsonc`: JSON/JSONC linting
- `@pipedream/eslint-plugin-pipedream`: Custom component structure rules
- `@typescript-eslint/eslint-plugin`: TypeScript linting
- `eslint-plugin-jest`: Test file linting

**Spellcheck** [.spellcheck.yml:1-28](): PySpelling configuration with:
- Language: English with case-insensitive matching
- Wordlist: [.wordlist.txt:1-1080]() containing 1,000+ technical terms
- Filters: Markdown parsing, HTML code/pre tag exclusion, frontmatter delimiters

**Husky** [package.json:77-79](): Git hooks trigger `lint-staged` on commit, running ESLint auto-fix on `*.js` and `*.mjs` files.

**Sources:** [.gitpod.yml:1-30](), [.gitpod.Dockerfile:1-6](), [scripts/gitpod_api_wizard.sh:1-41](), [eslint.config.mjs:1-200](), [.spellcheck.yml:1-28](), [package.json:77-79]()

---

## Component Execution Model

### Workflow Steps

Workflows execute as sequences of steps. Each step can be:
- **Pre-built action**: Imports a component from `components/{app}/actions/*.mjs`
- **Pre-built source**: Imports a component from `components/{app}/sources/*.mjs`
- **Code step**: Custom Node.js, Python, Go, or Bash code

Steps access previous step data via `steps.{step_name}` object.

### Event Sources

Sources watch for events and emit them via `this.$emit()`. Two patterns:

**Polling Source Pattern**:
```javascript
export default {
  props: {
    db: "$.service.db",           // Key-value state storage
    timer: {
      type: "$.interface.timer",  // Timer configuration
      default: {
        intervalSeconds: 60,
      },
    },
  },
  async run() {
    const lastId = this.db.get("lastId");
    const items = await this.app.listItems({ since: lastId });
    for (const item of items) {
      this.$emit(item, { id: item.id });
    }
    this.db.set("lastId", items[items.length - 1]?.id);
  },
};
```

**Webhook Source Pattern** [components/csvbox/sources/new-row-instant/new-row-instant.mjs:4-90]():
```javascript
export default {
  props: {
    http: "$.interface.http",     // Provides this.http.endpoint
  },
  hooks: {
    async activate() {
      await this.app.createHook({
        webhook_url: this.http.endpoint,
      });
    },
    async deactivate() {
      await this.app.deleteHook({
        webhook_url: this.http.endpoint,
      });
    },
  },
  async run(event) {
    this.$emit(event.body, { id: event.body.id });
  },
};
```

### Actions

Actions execute synchronously and return results:
```javascript
export default {
  type: "action",
  props: {
    app: {
      type: "app",
      app: "csvbox",
    },
    message: {
      type: "string",
      label: "Message",
    },
  },
  async run({ steps, $ }) {
    return await this.app.sendMessage({
      message: this.message,
    });
  },
};
```

**Sources:** [README.md:51-107](), [components/csvbox/sources/new-row-instant/new-row-instant.mjs:1-90]()

---

## System Relationships

The following diagram illustrates how developers interact with the major systems:

```mermaid
graph TB
    Developer["Developer"]
    
    subgraph "Development Flow"
        Fork["Fork Repository"]
        Gitpod["Open Gitpod Workspace<br/>.gitpod.yml"]
        PDCLI["pd CLI<br/>pd init, pd deploy"]
        Component["Develop Component<br/>components/{app}/"]
        PR["Submit Pull Request"]
    end
    
    subgraph "Validation"
        Checks["GitHub Actions<br/>pull-request-checks.yaml"]
        Spellcheck[".spellcheck.yml<br/>PySpelling"]
        ESLint["eslint.config.mjs"]
        Version["git-diff-on-components"]
    end
    
    subgraph "Publishing"
        Merge["Merge to master"]
        PublishCI["publish-components.yaml"]
        Registry["GraphQL setComponentRegistry<br/>Pipedream Registry"]
    end
    
    subgraph "Usage"
        SDKUser["SDK User"]
        BackendClient["BackendClient"]
        BrowserClient["BrowserClient"]
        ConnectAPI["Pipedream Connect API<br/>/connect/:projectId/*"]
        PlatformUser["Platform User<br/>Pipedream UI"]
        Workflow["Execute Workflows"]
    end
    
    Developer --> Fork
    Fork --> Gitpod
    Gitpod --> PDCLI
    PDCLI --> Component
    Component --> PR
    
    PR --> Checks
    Checks --> Spellcheck
    Checks --> ESLint
    Checks --> Version
    Checks -->|"Pass"| Merge
    
    Merge --> PublishCI
    PublishCI --> Registry
    
    SDKUser --> BackendClient
    SDKUser --> BrowserClient
    BackendClient --> ConnectAPI
    BrowserClient --> ConnectAPI
    ConnectAPI --> Registry
    
    PlatformUser --> Workflow
    Workflow --> Registry
```

**Sources:** [README.md:1-237](), [CONTRIBUTING.md:49-86](), [.gitpod.yml:1-30]()

---

## Key Files and Directories

| Path | Purpose | Description |
|------|---------|-------------|
| [package.json:1-136]() | Workspace root | pnpm workspace configuration, scripts, overrides |
| [pnpm-lock.yaml:1-50]() | Dependency lock | Frozen dependency tree for all packages |
| [packages/sdk/]() | SDK package | TypeScript clients for Connect API |
| [components/]() | Component registry | 1,000+ integration components |
| [.github/workflows/]() | CI/CD | GitHub Actions for validation and publishing |
| [eslint.config.mjs:1-200]() | Linting | ESLint flat config with custom rules |
| [.gitpod.yml:1-30]() | Dev environment | Gitpod workspace configuration |
| [CONTRIBUTING.md:1-86]() | Guidelines | Contribution process and requirements |

**Sources:** [package.json:1-136](), [pnpm-lock.yaml:1-50](), [eslint.config.mjs:1-200](), [.gitpod.yml:1-30](), [CONTRIBUTING.md:1-86]()

---

## Getting Started

To contribute to Pipedream:

1. **Fork the repository**: `https://github.com/PipedreamHQ/pipedream`
2. **Open in Gitpod**: `https://gitpod.io/#https://github.com/<your-username>/pipedream`
3. **Configure API key**: The workspace will prompt for your Pipedream API key [scripts/gitpod_api_wizard.sh:28-29]()
4. **Develop components**: Use `pd init app` to scaffold new integrations
5. **Submit PR**: Follow the pull request process [CONTRIBUTING.md:62-66]()

For local development setup and detailed contribution guidelines, see [Development Environment](#6) and `CONTRIBUTING.md`.

**Sources:** [CONTRIBUTING.md:49-86](), [.gitpod.yml:1-30](), [scripts/gitpod_api_wizard.sh:1-41]()

---

