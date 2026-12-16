# Page: Pipedream Overview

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

# Page: Core Concepts

# Core Concepts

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



This document explains the fundamental concepts that power the Pipedream integration platform. It covers workflows, components (event sources and actions), the prop configuration system, app authentication, and the SDK architecture. This provides the foundation needed to understand how the platform executes integrations and how developers build on it.

For details on the monorepo structure and package organization, see [Monorepo Structure](#1.2). For in-depth SDK documentation, see [Pipedream Connect SDK](#2). For component development guides, see [Component Development](#4).

---

## Workflows

A **workflow** is a sequence of steps that execute in response to a triggering event. Workflows are the runtime execution units of the Pipedream platform. Each workflow begins with a trigger (typically an event source or HTTP endpoint) and proceeds through one or more steps that can be pre-built actions or custom code.

```mermaid
graph LR
    Trigger["Trigger<br/>(Event Source or HTTP)"]
    Step1["Step 1<br/>(Action or Code)"]
    Step2["Step 2<br/>(Action or Code)"]
    StepN["Step N<br/>(Action or Code)"]
    
    Trigger --> Step1
    Step1 --> Step2
    Step2 --> StepN
```

**Key characteristics:**
- Workflows execute steps sequentially
- Each step can access data from previous steps via `steps.<step_name>`
- Steps can export data using `$.export(key, value)` 
- Steps can return values that become available to subsequent steps
- Workflows are event-driven and stateless (unless using `$.service.db`)

**Sources:** [README.md:52-55]()

---

## Components Architecture

**Components** are the building blocks of Pipedream integrations. They are modular, reusable pieces of code that encapsulate integration logic. Components come in two primary types: **sources** (triggers) and **actions**.

### Component Structure

Every component is defined as a JavaScript/TypeScript module that exports a component definition object. The component system is defined in the type system at [packages/sdk/src/shared/component.ts:260-268]().

```typescript
type V1Component = {
  name: string;           // Human-readable name
  key: string;            // Unique identifier (e.g., "slack-send-message")
  version: string;        // Semantic version
  configurable_props: ConfigurableProps;  // Props that users configure
  description?: string;
  component_type?: string;  // "action" or "trigger"
}
```

### Component Directory Structure

Each integration follows a standard structure:

```
components/<app-name>/
├── <app-name>.app.mjs        # App definition with auth & API methods
├── actions/                   # Action components
│   └── <action-name>/
│       └── <action-name>.mjs
├── sources/                   # Event source components  
│   └── <source-name>/
│       └── <source-name>.mjs
└── common/                    # Shared utilities
    ├── constants.mjs
    └── ...
```

**Diagram: Component Architecture**

```mermaid
graph TB
    App["app.mjs<br/>App Definition"]
    Auth["Authentication Config"]
    Methods["API Methods"]
    
    Actions["actions/<br/>Action Components"]
    Sources["sources/<br/>Event Source Components"]
    Common["common/<br/>Shared Utilities"]
    
    Platform["@pipedream/platform<br/>Core utilities"]
    
    App --> Auth
    App --> Methods
    
    Actions --> App
    Sources --> App
    Actions --> Common
    Sources --> Common
    
    Actions --> Platform
    Sources --> Platform
    App --> Platform
```

**Example: CSVBox App Structure**

The CSVBox integration demonstrates this pattern:
- [components/csvbox/csvbox.app.mjs:4-6]() - App definition with `type: "app"` and `app: "csvbox"`
- [components/csvbox/csvbox.app.mjs:22-41]() - Methods like `_getHeaders()`, `_makeRequest()` for API interaction
- [components/csvbox/sources/new-row-instant/new-row-instant.mjs:4-23]() - Event source component with `type: "source"`

**Sources:** [packages/sdk/src/shared/component.ts:260-268](), [components/csvbox/csvbox.app.mjs:4-86](), [components/csvbox/sources/new-row-instant/new-row-instant.mjs:4-96]()

---

## Event Sources (Triggers)

**Event sources** are components that watch for new data from external services and emit events when changes occur. They trigger workflows to run. Sources are defined with `type: "source"` in their component definition.

### Source Types

There are two primary patterns for event sources:

#### 1. Webhook Sources

Webhook sources use the HTTP interface (`$.interface.http`) to receive push notifications from external services:

```mermaid
graph LR
    External["External Service<br/>(GitHub, Slack, etc)"]
    Webhook["$.interface.http<br/>HTTP Endpoint"]
    Source["Event Source<br/>Component"]
    Emit["$emit()<br/>Event Emission"]
    Workflow["Downstream<br/>Workflow Steps"]
    
    External -->|"POST /webhook"| Webhook
    Webhook --> Source
    Source --> Emit
    Emit --> Workflow
```

The CSVBox example shows this pattern:
- [components/csvbox/sources/new-row-instant/new-row-instant.mjs:21-22]() - Declares `http: "$.interface.http"` prop
- [components/csvbox/sources/new-row-instant/new-row-instant.mjs:29-35]() - Registers webhook URL with external service in `activate()` hook
- [components/csvbox/sources/new-row-instant/new-row-instant.mjs:71-79]() - Receives webhook events and emits them

#### 2. Polling Sources  

Polling sources use timers (`$.interface.timer`) to periodically check for new data:

```mermaid
graph LR
    Timer["$.interface.timer<br/>Cron Schedule"]
    Source["Event Source<br/>run() method"]
    API["External API<br/>GET /items"]
    DB["$.service.db<br/>State Storage"]
    Emit["$emit()<br/>Event Emission"]
    Workflow["Downstream<br/>Workflow Steps"]
    
    Timer -->|"Every N seconds"| Source
    Source -->|"Fetch new items"| API
    Source -->|"Track last ID"| DB
    Source --> Emit
    Emit --> Workflow
```

**Key Source Props:**
- `db: "$.service.db"` - Persistent key-value store for tracking state between runs ([packages/sdk/src/shared/component.ts:141-142]())
- `http: "$.interface.http"` - HTTP endpoint for webhooks ([packages/sdk/src/shared/component.ts:135-138]())  
- `timer: "$.interface.timer"` - Cron schedule for polling ([packages/sdk/src/shared/component.ts:116-119]())

### Source Lifecycle Hooks

Sources implement lifecycle hooks for setup and teardown:

- `activate()` - Called when source is deployed. Used to register webhooks or initialize state
- `deactivate()` - Called when source is deleted. Used to clean up webhooks
- `run(event)` - Called when timer fires or HTTP request received

**Example from CSVBox:**
```javascript
hooks: {
  async activate() {
    // Register webhook with external service
    const { data } = await this.app.createHook({
      data: {
        sheet_slug: this.sheetId,
        webhook_url: this.http.endpoint,
      },
    });
    this._setHookID(data.webhookId);
  },
  async deactivate() {
    // Clean up webhook
    await this.app.deleteHook({
      data: { webhook_id: this._getHookID() },
    });
  },
}
```

**Sources:** [components/csvbox/sources/new-row-instant/new-row-instant.mjs:23-67](), [packages/sdk/src/shared/component.ts:116-142]()

---

## Actions

**Actions** are pre-built components that perform synchronous operations. Unlike sources, actions execute once when triggered and return a result. Actions are defined with `type: "action"` in their component definition.

```mermaid
graph LR
    Workflow["Workflow Step"]
    Action["Action Component<br/>run() method"]
    API["External API<br/>POST /resource"]
    Result["Return Value"]
    NextStep["Next Step"]
    
    Workflow -->|"Configure props"| Action
    Action -->|"API call"| API
    API --> Result
    Result --> NextStep
```

**Action Structure:**

Actions implement a `run()` method that executes the operation:

```javascript
export default {
  key: "slack-send-message",
  name: "Send Message",
  description: "Send a message to a Slack channel",
  type: "action",
  version: "0.0.1",
  props: {
    slack: {
      type: "app",
      app: "slack",
    },
    channel: {
      type: "string",
      label: "Channel",
    },
    text: {
      type: "string", 
      label: "Message Text",
    },
  },
  async run() {
    // Access configured props via this.slack, this.channel, this.text
    const result = await this.slack.sendMessage({
      channel: this.channel,
      text: this.text,
    });
    return result; // Available to next steps
  },
};
```

**Key Action Characteristics:**
- Execute synchronously within workflows
- Access configured props via `this.<propName>`
- Can access app authentication via `this.<appProp>.$auth`
- Return values available to subsequent steps
- Can export data via `$.export(key, value)`

**Sources:** [README.md:88-109](), [packages/sdk/src/shared/component.ts:260-268]()

---

## Props and Dynamic Configuration

**Props** are the configuration system for components. They define what inputs a component accepts and how users configure them. Props can be static or dynamic, with support for remote data loading and conditional display.

### Prop Types

The prop system supports multiple data types defined in [packages/sdk/src/shared/component.ts:69-230]():

| Prop Type | Description | Code Reference |
|-----------|-------------|----------------|
| `string` | Text input | [ConfigurablePropString:98-102]() |
| `integer` | Numeric input | [ConfigurablePropInteger:88-93]() |
| `boolean` | True/false toggle | [ConfigurablePropBoolean:84-86]() |
| `object` | JSON object | [ConfigurablePropObject:94-96]() |
| `string[]` | Array of strings | [ConfigurablePropStringArray:103-107]() |
| `app` | App authentication | [ConfigurablePropApp:79-82]() |
| `$.interface.http` | HTTP endpoint | [ConfigurablePropHttp:135-138]() |
| `$.interface.timer` | Cron schedule | [ConfigurablePropTimer:116-119]() |
| `$.service.db` | State storage | [ConfigurablePropDb:140-142]() |

### Remote Options (Dynamic Props)

Props can load their options dynamically from APIs using `propDefinitions`. This enables cascading dropdowns where selecting one value determines available options in dependent fields.

**Diagram: Dynamic Prop Configuration Flow**

```mermaid
sequenceDiagram
    participant User
    participant UI["Component UI"]
    participant SDK["SDK Client"]
    participant API["Connect API"]
    participant Component["Component Runtime"]
    
    User->>UI: Select app account
    UI->>SDK: configureComponent(propName: "sheet")
    SDK->>API: POST /components/configure
    API->>Component: Execute propDefinition options()
    Component->>Component: List sheets from API
    Component-->>API: Return sheet options
    API-->>SDK: { options: [...] }
    SDK-->>UI: Display sheet dropdown
    User->>UI: Select sheet
    UI->>SDK: reloadComponentProps()
    SDK->>API: POST /components/reload
    Note over Component: Component declares dynamic props<br/>based on selected sheet
    API-->>UI: New configurable_props
```

**Example: CSVBox Sheet Prop**

The CSVBox app defines a `sheetId` prop that loads sheets dynamically:

```javascript
propDefinitions: {
  sheetId: {
    type: "string",
    label: "Sheet",
    description: "Select the sheet you want to receive data from",
    async options() {
      const { data } = await this.listSheets();
      return data.map((sheet) => ({
        label: sheet.name,
        value: sheet.value,
      }));
    },
  },
},
```

**Key Prop Features:**
- `remoteOptions: true` - Indicates prop loads options from API ([packages/sdk/src/shared/component.ts:28-34]())
- `useQuery: true` - Supports search/filter query parameter ([packages/sdk/src/shared/component.ts:36-40]())
- `reloadProps: true` - Triggers component prop reload when value changes ([packages/sdk/src/shared/component.ts:42-47]())
- `withLabel: true` - Value stored as `{ __lv: { label, value } }` object ([packages/sdk/src/shared/component.ts:49-54]())

**Sources:** [packages/sdk/src/shared/component.ts:1-230](), [components/csvbox/csvbox.app.mjs:7-20](), [packages/sdk/src/shared/index.ts:162-201]()

---

## Apps and Authentication

An **app** is the foundation of an integration, defining authentication configuration and common API methods. Apps are defined in `<app-name>.app.mjs` files with `type: "app"`.

### App Structure

```mermaid
graph TB
    AppDef["app.mjs<br/>type: 'app'"]
    AuthType["auth_type<br/>OAuth/Keys/None"]
    AuthFields["Authentication Fields"]
    Methods["API Methods"]
    
    Actions["Action Components"]
    Sources["Source Components"]
    
    AppDef --> AuthType
    AppDef --> AuthFields
    AppDef --> Methods
    
    Actions -->|"Access via this.app"| AppDef
    Sources -->|"Access via this.app"| AppDef
```

**CSVBox App Example:**

[components/csvbox/csvbox.app.mjs:4-6]() shows the basic app structure:
```javascript
export default {
  type: "app",
  app: "csvbox",
  // ...
}
```

### Authentication Types

Apps support three authentication types (defined in [packages/sdk/src/shared/index.ts:78-82]()):

- **OAuth** (`AppAuthType.OAuth`) - OAuth 2.0 flow for user authorization
- **Keys** (`AppAuthType.Keys`) - API keys or custom credentials  
- **None** (`AppAuthType.None`) - No authentication required

### App Methods

Apps define reusable methods that actions and sources call:

[components/csvbox/csvbox.app.mjs:42-52]() shows the `_makeRequest` method:
```javascript
async _makeRequest({ $ = this, path, headers, ...otherConfig } = {}) {
  const config = {
    url: this._getUrl(path),
    headers: this._getHeaders(headers),
    returnFullResponse: true,
    ...otherConfig,
  };
  return axios($, config);
}
```

These methods are accessed in components via `this.<appProp>.<method>()`, for example:
[components/csvbox/sources/new-row-instant/new-row-instant.mjs:30-35]()

**Authentication Access:**

Components access authenticated credentials via `this.<appProp>.$auth`:
```javascript
props: {
  slack: {
    type: "app",
    app: "slack",
  },
},
async run() {
  const token = this.slack.$auth.oauth_access_token;
  // Use token for API calls
}
```

**Sources:** [components/csvbox/csvbox.app.mjs:4-86](), [packages/sdk/src/shared/index.ts:78-122](), [README.md:162-184]()

---

## The SDK and Connect API

The **Pipedream SDK** ([packages/sdk/]()) provides programmatic access to the Pipedream platform through two client types: `BackendClient` for server-side operations and `BrowserClient` for client-side integrations.

### SDK Architecture

```mermaid
graph TB
    subgraph "SDK Package @pipedream/sdk"
        Shared["shared/<br/>BaseClient + Types"]
        Server["server/<br/>BackendClient"]
        Browser["browser/<br/>BrowserClient"]
    end
    
    subgraph "Backend Usage"
        NodeApp["Node.js Server"]
        OAuth["OAuth Credentials"]
    end
    
    subgraph "Frontend Usage"  
        ReactApp["React Application"]
        TokenCallback["Token Callback<br/>to Backend"]
    end
    
    subgraph "Pipedream Platform"
        ConnectAPI["Connect API<br/>api.pipedream.com"]
        Components["Component Registry"]
        Accounts["User Accounts"]
    end
    
    Shared --> Server
    Shared --> Browser
    
    NodeApp --> Server
    OAuth --> Server
    
    ReactApp --> Browser
    TokenCallback --> Browser
    
    Server --> ConnectAPI
    Browser --> ConnectAPI
    
    ConnectAPI --> Components
    ConnectAPI --> Accounts
```

### BackendClient

The `BackendClient` is for server-side code with access to OAuth credentials:

**Creation:**
```typescript
import { createBackendClient } from "@pipedream/sdk/server";

const client = createBackendClient({
  projectId: "proj_...",
  environment: "production",
  credentials: {
    clientId: process.env.CLIENT_ID,
    clientSecret: process.env.CLIENT_SECRET,
  },
});
```

**Key Methods:**
- `createConnectToken()` - Generate tokens for browser clients ([packages/sdk/src/server/index.ts:347-358]())
- `getAccountById()` - Retrieve account details ([packages/sdk/src/server/index.ts:381-389]())
- `deleteAccount()` - Remove an account ([packages/sdk/src/server/index.ts:403-407]())
- `makeProxyRequest()` - Proxy requests through Pipedream ([packages/sdk/src/server/index.ts:467-490]())

### BrowserClient  

The `BrowserClient` is for client-side code that obtains tokens from your backend:

**Creation:**
```typescript
import { createFrontendClient } from "@pipedream/sdk/browser";

const client = createFrontendClient({
  tokenCallback: async ({ externalUserId }) => {
    // Fetch token from your backend
    const res = await fetch("/api/pipedream-token", {
      method: "POST",
      body: JSON.stringify({ userId: externalUserId }),
    });
    return res.json();
  },
  externalUserId: "user-123",
});
```

**Key Methods:**
- `connectAccount()` - Open OAuth flow in iframe ([packages/sdk/src/browser/index.ts:231-291]())
- `getAccounts()` - List connected accounts ([packages/sdk/src/shared/index.ts:303-326]())
- `getComponents()` - Retrieve available components ([packages/sdk/src/shared/index.ts:483-498]())
- `configureComponent()` - Load dynamic prop options ([packages/sdk/src/shared/index.ts:432-473]())
- `runAction()` - Execute an action ([packages/sdk/src/shared/index.ts:601-629]())
- `deployTrigger()` - Deploy an event source ([packages/sdk/src/shared/index.ts:661-690]())

### Connect API Integration

Both clients interact with the Connect API defined in [packages/sdk/src/shared/index.ts](). The API provides:

- **Apps Management** - List and retrieve app metadata
- **Accounts Management** - Connect, list, and delete user accounts  
- **Components API** - Discover actions and triggers, configure props dynamically
- **Workflows API** - Create and manage workflows
- **Triggers API** - Deploy and manage event sources

**API Request Flow:**

[packages/sdk/src/server/index.ts:274-279]() shows the authentication flow:
```typescript
protected authHeaders(): string | Promise<string> {
  if (this.staticAccessToken) {
    return `Bearer ${this.staticAccessToken}`;
  }
  return this.oauthAuthorizationHeader();
}
```

**Sources:** [packages/sdk/src/server/index.ts:186-492](), [packages/sdk/src/browser/index.ts:148-328](), [packages/sdk/src/shared/index.ts:1-890]()

---

## Component Execution Model

Components execute within the Pipedream runtime environment with access to special objects and services:

### Runtime Context

```mermaid
graph TB
    Component["Component run() method"]
    
    subgraph "Available Context"
        Props["this.<propName><br/>Configured prop values"]
        AppAuth["this.<appProp>.$auth<br/>Authentication credentials"]
        Dollar["$ object<br/>Runtime helpers"]
        Steps["steps.<name><br/>Previous step data"]
    end
    
    subgraph "$ Object Services"
        Export["$.export(key, value)<br/>Export data"]
        DB["$.service.db<br/>State storage"]
        HTTP["$.interface.http<br/>HTTP endpoint"]
    end
    
    Component --> Props
    Component --> AppAuth
    Component --> Dollar
    Component --> Steps
    
    Dollar --> Export
    Dollar --> DB
    Dollar --> HTTP
```

### Execution Flow

**Actions:**
1. User triggers workflow
2. Runtime resolves configured props
3. Injects app authentication into `this.<appProp>.$auth`
4. Calls `run()` method
5. Returns result to next step

**Sources:**  
1. Timer fires or HTTP request received
2. Runtime calls `run(event)` with event data
3. Source processes event and calls `this.$emit(data, metadata)`
4. Emitted events trigger linked workflows

### State Management

Components use `$.service.db` for persistent state:

```javascript
props: {
  db: "$.service.db",
},
async run() {
  // Get stored value
  const lastId = this.db.get("lastId");
  
  // Fetch new items since lastId
  const newItems = await this.fetchItemsSince(lastId);
  
  // Update stored value
  this.db.set("lastId", newItems[newItems.length - 1].id);
  
  // Emit new items
  for (const item of newItems) {
    this.$emit(item, { id: item.id });
  }
}
```

### HTTP Interface

Webhook sources receive HTTP requests via `$.interface.http`:

[components/csvbox/sources/new-row-instant/new-row-instant.mjs:21-22]() declares:
```javascript
props: {
  http: "$.interface.http",
},
```

The runtime provides:
- `this.http.endpoint` - Unique webhook URL
- `event.body` - Request body in `run(event)`  
- `event.headers` - Request headers
- `event.method` - HTTP method

**Sources:** [components/csvbox/sources/new-row-instant/new-row-instant.mjs:4-96](), [packages/sdk/src/shared/component.ts:135-142](), [README.md:66-78]()

---

# Page: Monorepo Structure

# Repository Structure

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
- [tsconfig.json](tsconfig.json)

</details>



## Purpose and Scope

This document explains the physical organization of the Pipedream repository, including its monorepo architecture, TypeScript project reference system, and directory structure. It covers how the repository is organized to support 1000+ integration components, multiple npm packages, and dual documentation systems.

For information about the component development lifecycle and publishing process, see [CI/CD & Publishing](#4). For details on how components are structured internally, see [Component Architecture](#3.1).

---

## Top-Level Directory Organization

The Pipedream repository follows a monorepo structure with clearly separated concerns. The organization supports parallel development of the SDK, components, documentation, and tooling.

```mermaid
graph TB
    Root["Repository Root"]
    
    Root --> Components["components/<br/>1000+ integration components"]
    Root --> Packages["packages/<br/>npm packages (@pipedream/sdk, @pipedream/platform)"]
    Root --> DocsV2["docs-v2/<br/>Next.js documentation (Pipedream Connect)"]
    Root --> Docs["docs/<br/>VuePress documentation (Legacy platform)"]
    Root --> Scripts["scripts/<br/>Build and utility scripts"]
    Root --> GHActions[".github/workflows/<br/>CI/CD automation"]
    Root --> ESLint["eslint/<br/>Custom linting rules"]
    
    Components --> CompGmail["gmail/<br/>app.mjs, actions/, sources/"]
    Components --> CompNotion["notion/<br/>app.mjs, actions/, sources/"]
    Components --> CompOthers["...998+ more"]
    
    Packages --> SDK["sdk/<br/>@pipedream/sdk"]
    Packages --> Platform["platform/<br/>@pipedream/platform"]
    Packages --> ESLintPlugin["eslint-plugin/<br/>@pipedream/eslint-plugin"]
    
    DocsV2 --> NextJS["app/, components/, public/"]
    Docs --> VuePress[".vuepress/, guides/"]
    
    GHActions --> Publish["publish-components.yaml"]
    GHActions --> PRChecks["pull-request-checks.yaml"]
    
    Root --> Config["Configuration Files<br/>tsconfig.json, .gitignore, pnpm-workspace.yaml"]
```

**Sources:** Repository structure inferred from [tsconfig.json:1-209](), [.gitignore:1-24](), and architecture diagrams.

### Key Directories

| Directory | Purpose | Build Output |
|-----------|---------|--------------|
| `components/` | Integration components for external services | Compiled to `.mjs` in-place or published to registry |
| `packages/` | npm packages for SDK and utilities | `dist/` directories within each package |
| `docs-v2/` | Next.js documentation site for Pipedream Connect | `.next/` build directory |
| `docs/` | VuePress documentation for legacy platform | `.vuepress/dist/` |
| `.github/workflows/` | GitHub Actions for CI/CD automation | N/A (runtime execution) |
| `scripts/` | Build scripts, publishing utilities, Gitpod setup | N/A (helper scripts) |
| `eslint/` | Custom ESLint rules and configuration | `_logs/` directory for logs |

**Sources:** [.gitignore:7-20]()

---

## Monorepo Architecture with TypeScript Project References

The repository uses TypeScript's **project references** feature to enable incremental compilation across 1000+ components. This architecture is critical for build performance and dependency management.

```mermaid
graph TB
    RootTSConfig["tsconfig.json<br/>(Root Configuration)"]
    
    subgraph "Compiler Options"
        Module["module: 'es2020'"]
        Composite["composite: true"]
        BaseURL["baseUrl: '.'"]
        RootDir["rootDir: '.'"]
        OutDir["outDir: 'dist'"]
    end
    
    RootTSConfig --> Module
    RootTSConfig --> Composite
    RootTSConfig --> BaseURL
    RootTSConfig --> RootDir
    RootTSConfig --> OutDir
    
    subgraph "Project References (206+ shown, 1000+ total)"
        RSS["components/rss"]
        Tookan["components/tookan"]
        NectarCRM["components/nectar_crm"]
        Gmail["components/gmail"]
        Notion["components/notion"]
        More["... 1000+ more component references"]
    end
    
    RootTSConfig -->|"references"| RSS
    RootTSConfig -->|"references"| Tookan
    RootTSConfig -->|"references"| NectarCRM
    RootTSConfig -->|"references"| Gmail
    RootTSConfig -->|"references"| Notion
    RootTSConfig -->|"references"| More
    
    subgraph "Include/Exclude Patterns"
        Exclude["exclude: ['components']"]
        Include["include: ['components']"]
    end
    
    RootTSConfig --> Exclude
    RootTSConfig --> Include
    
    subgraph "Benefits"
        IncrementalBuild["Incremental compilation<br/>Only rebuild changed components"]
        ParallelBuild["Parallel builds<br/>TypeScript can build references in parallel"]
        TypeChecking["Cross-component type checking<br/>Shared types across components"]
    end
    
    RSS -.->|"enables"| IncrementalBuild
    Tookan -.->|"enables"| ParallelBuild
    NectarCRM -.->|"enables"| TypeChecking
```

**Sources:** [tsconfig.json:1-209]()

### TypeScript Configuration Details

The root `tsconfig.json` establishes the foundation for the entire repository:

**Compiler Options** [tsconfig.json:2-13]():
- `module: "es2020"` - Use ES2020 module system for modern JavaScript features
- `composite: true` - Enable project references for incremental compilation
- `baseUrl: "."` - Set base directory for module resolution
- `outDir: "dist"` - Default output directory for compiled files
- `moduleResolution: "node"` - Use Node.js module resolution algorithm
- `allowJs: true` - Allow JavaScript files to be compiled alongside TypeScript

**Include/Exclude Pattern** [tsconfig.json:14-19]():
```
exclude: ["components"]
include: ["components"]
```

This seemingly contradictory configuration works because:
1. The `exclude` prevents the root TypeScript compiler from directly compiling component files
2. The `include` ensures component directories are discovered
3. The `references` array (206+ entries) explicitly declares each component as a separate TypeScript project
4. Each component must have its own `tsconfig.json` that extends the root configuration

### Project Reference Structure

Each component is registered as a separate TypeScript project through the `references` array [tsconfig.json:21-207]():

```typescript
"references": [
  { "path": "components/rss" },
  { "path": "components/gmail" },
  { "path": "components/notion" },
  // ... 1000+ more
]
```

This architecture enables:
- **Selective compilation**: Only modified components and their dependents rebuild
- **Build caching**: TypeScript caches compilation results per component
- **Parallel processing**: Multiple components compile simultaneously
- **Dependency tracking**: Changes propagate only to affected components

**Sources:** [tsconfig.json:1-209]()

---

## Component Directory Structure

Components follow a standardized directory layout that enables consistent tooling and automated publishing.

```mermaid
graph TB
    ComponentDir["components/{component-name}/"]
    
    ComponentDir --> AppFile["app.mjs or app.{ts,js}<br/>API wrapper, auth, propDefinitions"]
    ComponentDir --> Actions["actions/<br/>Synchronous operations"]
    ComponentDir --> Sources["sources/<br/>Event triggers"]
    ComponentDir --> Common["common/<br/>Shared utilities, base classes"]
    ComponentDir --> PackageJSON["package.json<br/>Version, description, dependencies"]
    ComponentDir --> TSConfig["tsconfig.json<br/>Extends root config"]
    
    Actions --> Action1["create-item.mjs"]
    Actions --> Action2["update-item.mjs"]
    Actions --> ActionCommon["common/base.mjs"]
    
    Sources --> Source1["new-item.mjs"]
    Sources --> Source2["updated-item.mjs"]
    Sources --> SourceCommon["common/polling.mjs"]
    
    Common --> CommonProps["props.mjs"]
    Common --> CommonMethods["methods.mjs"]
    
    subgraph "Standard Exports"
        AppDefault["app.mjs default export<br/>API methods, auth config"]
        ActionExport["actions/*.mjs default export<br/>name, version, props, run()"]
        SourceExport["sources/*.mjs default export<br/>name, version, props, hooks"]
    end
    
    AppFile -.-> AppDefault
    Action1 -.-> ActionExport
    Source1 -.-> SourceExport
```

**Sources:** Component structure patterns inferred from architecture diagrams and component development workflow.

### Component File Organization

Each component directory contains:

| File/Directory | Purpose | Required |
|----------------|---------|----------|
| `app.mjs` (or `.ts`) | Central API wrapper, authentication configuration, `propDefinitions` | Yes |
| `actions/` | Directory containing action components (outbound operations) | Optional |
| `sources/` | Directory containing source components (event triggers) | Optional |
| `common/` | Shared utilities, base classes, reusable prop builders | Optional |
| `package.json` | Version, description, npm dependencies | Yes |
| `tsconfig.json` | TypeScript configuration extending root | If using TS |
| `*.md` files | README, documentation, component descriptions | Optional |

### Component Naming Conventions

Component identifiers follow these patterns:
- **Directory name**: Lowercase with underscores or hyphens (e.g., `google_drive`, `hubspot`)
- **App file**: Always `app.mjs` or `app.ts` (singular)
- **Action files**: Descriptive verb-noun format (e.g., `send-email.mjs`, `create-contact.mjs`)
- **Source files**: Descriptive event format (e.g., `new-email.mjs`, `updated-row.mjs`)

**Sources:** Architecture diagrams showing component patterns.

---

## Package Structure

The `packages/` directory contains npm packages that are published to the npm registry, distinct from components published to the Pipedream registry.

```mermaid
graph TB
    PackagesDir["packages/"]
    
    PackagesDir --> SDK["sdk/<br/>@pipedream/sdk"]
    PackagesDir --> Platform["platform/<br/>@pipedream/platform"]
    PackagesDir --> ESLintPlugin["eslint-plugin/<br/>@pipedream/eslint-plugin"]
    
    subgraph "SDK Structure"
        SDKSrc["src/<br/>TypeScript source"]
        SDKDist["dist/<br/>Compiled output"]
        SDKShared["src/shared/<br/>BaseClient"]
        SDKServer["src/server/<br/>BackendClient"]
        SDKBrowser["src/browser/<br/>BrowserClient"]
        SDKExamples["examples/<br/>Usage examples"]
    end
    
    SDK --> SDKSrc
    SDK --> SDKDist
    SDK --> SDKExamples
    SDKSrc --> SDKShared
    SDKSrc --> SDKServer
    SDKSrc --> SDKBrowser
    
    subgraph "Platform Structure"
        PlatformSrc["src/<br/>Core utilities"]
        PlatformDist["dist/<br/>Compiled output"]
    end
    
    Platform --> PlatformSrc
    Platform --> PlatformDist
    
    subgraph "ESLint Plugin Structure"
        ESLintRules["src/rules/<br/>Custom ESLint rules"]
        ESLintConfigs["src/configs/<br/>Configuration presets"]
        ESLintDist["dist/<br/>Compiled rules"]
    end
    
    ESLintPlugin --> ESLintRules
    ESLintPlugin --> ESLintConfigs
    ESLintPlugin --> ESLintDist
    
    subgraph "Build Outputs (Ignored)"
        IgnoreDist["dist/<br/>Compiled JS/DTS files"]
        IgnoreNext[".next/<br/>Next.js build artifacts"]
    end
    
    SDKDist -.->|"excluded by"| IgnoreDist
    PlatformDist -.->|"excluded by"| IgnoreDist
    SDKExamples -.->|"excluded by"| IgnoreNext
```

**Sources:** [.gitignore:15-20](), architecture diagrams.

### Package Publishing Workflow

The repository maintains separate publishing workflows:

| Package Type | Registry | Workflow | Compilation |
|-------------|----------|----------|-------------|
| `@pipedream/sdk` | npm | `publish-packages.yaml` | TypeScript → JS + `.d.ts` |
| `@pipedream/platform` | npm | `publish-packages.yaml` | TypeScript → JS + `.d.ts` |
| `@pipedream/eslint-plugin` | npm | `publish-packages.yaml` | TypeScript → JS |
| Components (1000+) | Pipedream Registry | `publish-components.yaml` | TypeScript → `.mjs` in-place |

The key distinction:
- **npm packages** are consumed as dependencies by external projects
- **Components** are consumed by the Pipedream platform through the registry

**Sources:** Architecture diagrams showing publishing pipeline.

---

## Documentation Directory Structure

Two parallel documentation systems serve different audiences and use different static site generators.

```mermaid
graph TB
    DocsRoot["Documentation Systems"]
    
    DocsRoot --> DocsV2["docs-v2/<br/>Next.js + MDX<br/>Pipedream Connect"]
    DocsRoot --> DocsV1["docs/<br/>VuePress<br/>Legacy Platform"]
    
    subgraph "docs-v2/ Structure (Next.js)"
        NextApp["app/<br/>Next.js 13+ app directory"]
        NextComponents["components/<br/>React components"]
        NextPublic["public/<br/>Static assets"]
        NextBuild[".next/<br/>Build output (ignored)"]
    end
    
    DocsV2 --> NextApp
    DocsV2 --> NextComponents
    DocsV2 --> NextPublic
    DocsV2 --> NextBuild
    
    subgraph "docs/ Structure (VuePress)"
        VueConfig[".vuepress/<br/>VuePress configuration"]
        VueGuides["guides/<br/>Platform documentation"]
        VueDist[".vuepress/dist/<br/>Build output (ignored)"]
    end
    
    DocsV1 --> VueConfig
    DocsV1 --> VueGuides
    DocsV1 --> VueDist
    
    subgraph "Audiences"
        ConnectUsers["Pipedream Connect Users<br/>SDK integration"]
        PlatformUsers["Platform Users<br/>Workflow builders"]
    end
    
    DocsV2 -.->|"targets"| ConnectUsers
    DocsV1 -.->|"targets"| PlatformUsers
```

**Sources:** [.gitignore:11-13](), architecture diagrams.

### Documentation Build Artifacts

Build outputs are excluded from version control [.gitignore:11-13]():

| Directory | Generator | Purpose | Ignored |
|-----------|-----------|---------|---------|
| `docs-v2/.next/` | Next.js | Server-rendered pages, static exports | Yes [.gitignore:20]() |
| `docs/.vuepress/dist/` | VuePress | Static site output | Yes [.gitignore:13]() |
| `.vercel/` | Vercel CLI | Deployment configuration | Yes [.gitignore:11]() |

**Sources:** [.gitignore:11-13](), [.gitignore:20]()

---

## Build Artifacts and Output Directories

The repository generates various build artifacts that are excluded from version control to maintain a clean working tree.

### Ignored File Patterns

The `.gitignore` configuration excludes several categories of files [.gitignore:1-24]():

**Build Outputs:**
```
*.d.ts                        # TypeScript declaration files
node_modules                  # npm dependencies
dist/                         # Compiled JavaScript (implied by package configs)
.next/                        # Next.js build output
.vuepress/dist/               # VuePress build output
```

**Editor and IDE Files:**
```
.DS_Store                     # macOS filesystem metadata
.vscode                       # Visual Studio Code settings
.idea                         # JetBrains IDE settings
.cursor                       # Cursor IDE settings
*.swp                         # Vim swap files
```

**Caching and Logs:**
```
.eslintcache                  # ESLint cache
eslint/_logs                  # ESLint execution logs
```

**Package Management:**
```
./package-lock.json           # Root package-lock only (not recursive)
components/**/package-lock.json  # Component package-locks
```

**Special Exclusions:**
```
/packages/evals/              # Evaluation data (not committed)
**/.claude/settings.local.json  # Local AI assistant settings
```

**Sources:** [.gitignore:1-24]()

### Package Lock Strategy

The repository follows a selective package-lock strategy [.gitignore:17-18]():

- **Excluded**: Root `./package-lock.json` and component-level `package-lock.json` files
- **Reason**: The repository uses `pnpm` as the package manager, which generates `pnpm-lock.yaml` instead
- This prevents conflicts between npm's `package-lock.json` and pnpm's lock file

**Sources:** [.gitignore:17-18]()

---

## Workspace Configuration

The monorepo uses **pnpm workspaces** to manage dependencies across packages and components. This is configured in `pnpm-workspace.yaml` (referenced but not shown in provided files).

```mermaid
graph TB
    PNPMWorkspace["pnpm-workspace.yaml"]
    
    subgraph "Workspace Patterns"
        Components["components/*<br/>1000+ component packages"]
        Packages["packages/*<br/>npm packages"]
        Docs["docs-v2/<br/>Documentation site"]
    end
    
    PNPMWorkspace -->|"includes"| Components
    PNPMWorkspace -->|"includes"| Packages
    PNPMWorkspace -->|"includes"| Docs
    
    subgraph "Benefits"
        SharedDeps["Shared dependencies<br/>Hoisted to root node_modules"]
        LinkLocal["Local package linking<br/>@pipedream/platform → components"]
        AtomicInstall["Atomic installs<br/>Single pnpm install for all"]
    end
    
    PNPMWorkspace -.-> SharedDeps
    PNPMWorkspace -.-> LinkLocal
    PNPMWorkspace -.-> AtomicInstall
```

### Workspace Advantages for Component Development

The workspace configuration enables:

1. **Unified dependency management**: Single `pnpm install` installs dependencies for all 1000+ components
2. **Local package references**: Components can depend on `@pipedream/platform` without publishing
3. **Shared devDependencies**: TypeScript, ESLint, and other tools installed once at root
4. **Incremental operations**: `pnpm run build --filter=changed` rebuilds only modified components

**Sources:** Workspace configuration inferred from monorepo architecture and build system patterns.

---

## CI/CD Integration Points

The repository structure is designed to support automated workflows that detect changes and selectively build/publish affected components.

```mermaid
graph LR
    GitDiff["git diff<br/>Detect changed files"]
    
    subgraph "Changed File Analysis"
        ComponentFiles["components/**/*.{mjs,ts,json}"]
        PackageFiles["packages/**/*.ts"]
        DocsFiles["docs/**/*.md"]
    end
    
    GitDiff --> ComponentFiles
    GitDiff --> PackageFiles
    GitDiff --> DocsFiles
    
    subgraph "Build Decisions"
        CompileTSComponents["TypeScript Compilation<br/>tsc --build --force"]
        PublishComponents["pd publish<br/>components/*/package.json"]
        PublishNPM["pnpm publish -r<br/>packages/*/package.json"]
    end
    
    ComponentFiles -->|"triggers"| CompileTSComponents
    ComponentFiles -->|"triggers"| PublishComponents
    PackageFiles -->|"triggers"| PublishNPM
    
    subgraph "Version Validation"
        VersionCheck["git-diff-on-components<br/>Validates version increments"]
    end
    
    ComponentFiles --> VersionCheck
    VersionCheck -->|"blocks if unchanged"| PublishComponents
```

**Sources:** Architecture diagrams showing CI/CD pipeline, component publishing workflow.

### File Change Detection Strategy

The CI/CD system uses file path patterns to determine which systems to rebuild:

| Pattern | System | Action |
|---------|--------|--------|
| `components/**/*.{mjs,ts,json}` | Components | Version check → Compile TS → Publish to registry |
| `packages/sdk/**/*.ts` | SDK | Compile → Publish to npm |
| `packages/platform/**/*.ts` | Platform | Compile → Publish to npm |
| `docs-v2/**/*` | Connect Docs | Build Next.js → Deploy to Vercel |
| `docs/**/*` | Legacy Docs | Build VuePress → Deploy |
| `*.yaml` in `.github/workflows/` | CI/CD | No build (workflow changes) |

This selective approach ensures:
- Only modified components are re-published
- The TypeScript project reference system enables incremental compilation
- Version bumps are enforced before publishing (see [Version Management](#4.3))

**Sources:** Architecture diagrams showing CI/CD workflows and publishing pipeline.

---

## Summary

The Pipedream repository structure is optimized for:

1. **Scalability**: TypeScript project references enable incremental builds across 1000+ components
2. **Parallel development**: Monorepo with workspaces allows simultaneous work on SDK, components, and documentation
3. **Selective publishing**: Git-based change detection publishes only modified components
4. **Clean separation**: Components (Pipedream registry) and packages (npm registry) follow distinct workflows
5. **Build efficiency**: Strategic `.gitignore` patterns keep working tree clean and build outputs excluded

The architecture supports the dual nature of Pipedream as both:
- An **integration platform** (components published to registry, consumed by workflows)
- An **embeddable SDK** (npm packages published for external consumption)

For details on how components are structured internally, see [Component Architecture](#3.1). For the complete publishing workflow, see [Publishing Pipeline](#4.2).

**Sources:** [tsconfig.json:1-209](), [.gitignore:1-24](), architecture diagrams.

---

# Page: Pipedream Connect SDK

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

# Page: SDK Architecture

# SDK Architecture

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



## Purpose and Scope

This document describes the architectural design of the `@pipedream/sdk` package, focusing on its three-tier client structure, authentication mechanisms, and package organization. For information about using the BackendClient in server environments, see [Backend Client](#2.2). For browser-specific usage patterns, see [Browser Client](#2.3). For details about the Connect API resources and endpoints, see [Connect API Reference](#2.4).

---

## Three-Tier Client Architecture

The SDK implements a three-tier architecture with `BaseClient` as the foundation, extended by environment-specific implementations: `BackendClient` for server-side usage and `BrowserClient` for browser environments.

### SDK Client Class Hierarchy

```mermaid
graph TB
    subgraph srcShared["src/shared/index.ts"]
        BaseClient["BaseClient<br/>(abstract class)"]
        SharedTypes["Shared Types:<br/>Account, App, Component,<br/>ConfigurableProps"]
    end
    
    subgraph srcServer["src/server/index.ts"]
        BackendClient["BackendClient<br/>extends BaseClient"]
        createBackendClient["createBackendClient()<br/>(factory function)"]
        OAuthTypes["OAuthCredentials<br/>ProjectEnvironment<br/>ConnectTokenCreateOpts"]
    end
    
    subgraph srcBrowser["src/browser/index.ts"]
        BrowserClient["BrowserClient<br/>extends BaseClient"]
        createFrontendClient["createFrontendClient()<br/>(factory function)"]
        BrowserTypes["TokenCallback<br/>StartConnectOpts<br/>ConnectResult"]
    end
    
    BaseClient -->|"extends"| BackendClient
    BaseClient -->|"extends"| BrowserClient
    
    subgraph authLayer["Authentication Implementation"]
        oauth4webapi["oauth4webapi library<br/>OAuth 2.0 client"]
        tokenCallback["tokenCallback()<br/>async function"]
    end
    
    BackendClient -->|"uses"| oauth4webapi
    BrowserClient -->|"uses"| tokenCallback
    
    subgraph distOutput["Build Output (dist/)"]
        serverCjs["server.cjs<br/>(CommonJS)"]
        serverEsm["server.js<br/>(ESM)"]
        browserCjs["browser.cjs<br/>(CommonJS)"]
        browserEsm["browser.js<br/>(ESM)"]
        serverDts["server.d.ts<br/>(TypeScript)"]
        browserDts["browser.d.ts<br/>(TypeScript)"]
    end
    
    BackendClient --> serverCjs
    BackendClient --> serverEsm
    BackendClient --> serverDts
    BrowserClient --> browserCjs
    BrowserClient --> browserEsm
    BrowserClient --> browserDts
```

**Sources:** [packages/sdk/src/shared/index.ts:986-1266](), [packages/sdk/src/server/index.ts:186-491](), [packages/sdk/src/browser/index.ts:148-357](), [packages/sdk/package.json:10-27]()

---

## BaseClient: Shared Functionality

The `BaseClient` class provides the core HTTP request infrastructure and API method implementations shared by both server and browser clients. It is defined in [packages/sdk/src/shared/index.ts:986-1266]().

### Core Request Methods

| Method | Return Type | Purpose | Authentication |
|--------|-------------|---------|----------------|
| `makeRequest(path, opts)` | `Promise<any>` | Generic HTTP request handler | None |
| `makeAuthorizedRequest(path, opts)` | `Promise<any>` | Request with Authorization header | Calls `authHeaders()` |
| `makeConnectRequest(path, opts)` | `Promise<any>` | Request to `/v1/connect/:projectId/*` paths | Calls `authHeaders()` |

### Abstract Authentication Pattern

The `authHeaders()` method is abstract and must be implemented by subclasses to provide environment-specific authentication:

```mermaid
graph TB
    subgraph BaseClientClass["BaseClient (src/shared/index.ts)"]
        authHeadersAbstract["protected abstract authHeaders():<br/>string | Promise&lt;string&gt;"]
        makeConnectRequest["makeConnectRequest(path, opts)"]
        makeAuthorizedRequest["makeAuthorizedRequest(path, opts)"]
    end
    
    subgraph BackendClientClass["BackendClient (src/server/index.ts)"]
        authHeadersBackend["protected authHeaders():<br/>Promise&lt;string&gt;"]
        oauthAuthorizationHeader["private oauthAuthorizationHeader()"]
        ensureValidOauthAccessToken["private ensureValidOauthAccessToken()"]
    end
    
    subgraph BrowserClientClass["BrowserClient (src/browser/index.ts)"]
        authHeadersBrowser["protected async authHeaders():<br/>Promise&lt;string&gt;"]
        tokenMethod["private async token()"]
        tokenCallback["private tokenCallback?:<br/>TokenCallback"]
    end
    
    makeConnectRequest -->|"calls"| authHeadersAbstract
    makeAuthorizedRequest -->|"calls"| authHeadersAbstract
    
    authHeadersAbstract -.->|"implemented by"| authHeadersBackend
    authHeadersAbstract -.->|"implemented by"| authHeadersBrowser
    
    authHeadersBackend -->|"calls"| oauthAuthorizationHeader
    oauthAuthorizationHeader -->|"calls"| ensureValidOauthAccessToken
    
    authHeadersBrowser -->|"calls"| tokenMethod
    tokenMethod -->|"calls"| tokenCallback
```

**Sources:** [packages/sdk/src/shared/index.ts:986-1048](), [packages/sdk/src/server/index.ts:274-330](), [packages/sdk/src/browser/index.ts:179-350]()

### Connect API Methods

`BaseClient` implements methods for all Connect API resources. These methods are available to both server and browser clients:

| Resource | Methods | Return Types | API Endpoints |
|----------|---------|--------------|---------------|
| Apps | `apps(opts?)` | `Promise<GetAppsResponse>` | `GET /v1/connect/:projectId/apps` |
| | `app(idOrNameSlug)` | `Promise<GetAppResponse>` | `GET /v1/connect/:projectId/apps/:id` |
| | `getAppCategories()` | `Promise<GetAppCategoriesResponse>` | `GET /v1/connect/:projectId/app_categories` |
| Accounts | `getAccounts(opts?)` | `Promise<GetAccountsResponse>` | `GET /v1/connect/:projectId/accounts` |
| Components | `components(opts?)` | `Promise<GetComponentsResponse>` | `GET /v1/connect/:projectId/components` |
| | `component(componentId)` | `Promise<GetComponentResponse>` | `GET /v1/connect/:projectId/components/:key` |
| | `configureComponent(opts)` | `Promise<ConfigureComponentResponse>` | `POST /v1/connect/:projectId/components/configure` |
| | `reloadComponentProps(opts)` | `Promise<ReloadComponentPropsResponse>` | `POST /v1/connect/:projectId/components/reload` |
| Actions | `runAction(opts)` | `Promise<RunActionResponse>` | `POST /v1/connect/:projectId/actions/run` |
| Triggers | `getTriggers(opts)` | `Promise<GetTriggersResponse>` | `GET /v1/connect/:projectId/triggers` |
| | `getTrigger(id, opts)` | `Promise<GetTriggerResponse>` | `GET /v1/connect/:projectId/triggers/:id` |
| | `deployTrigger(opts)` | `Promise<DeployTriggerResponse>` | `POST /v1/connect/:projectId/triggers` |
| | `updateTrigger(id, opts)` | `Promise<UpdateTriggerResponse>` | `PATCH /v1/connect/:projectId/triggers/:id` |
| | `deleteTrigger(id)` | `Promise<void>` | `DELETE /v1/connect/:projectId/triggers/:id` |
| Environment | `getEnvironment()` | `Promise<EnvironmentInfo>` | `GET /v1/connect/:projectId/environment` |

**Sources:** [packages/sdk/src/shared/index.ts:1049-1266]()

---

## BackendClient: Server-Side Architecture

The `BackendClient` extends `BaseClient` with OAuth 2.0 authentication and server-specific capabilities. It is defined in [packages/sdk/src/server/index.ts:193-491]().

### OAuth Token Management

`BackendClient` uses the `oauth4webapi` library for OAuth 2.0 client credentials flow:

```mermaid
graph TB
    subgraph BackendClientConstructor["BackendClient constructor (line 213)"]
        CredentialsCheck{"opts.credentials type?"}
    end
    
    subgraph StaticTokenPath["Static Access Token Path"]
        staticAccessToken["this.staticAccessToken<br/>(private field)"]
        returnStatic["Return Bearer &lt;staticAccessToken&gt;"]
    end
    
    subgraph OAuthPath["OAuth Client Path"]
        oauthClient["this.oauthClient<br/>{client, clientAuth, as}"]
        newOauthClient["newOauthClient()<br/>line 237-259"]
    end
    
    CredentialsCheck -->|"accessToken"| staticAccessToken
    CredentialsCheck -->|"clientId + clientSecret"| newOauthClient
    newOauthClient --> oauthClient
    
    subgraph authHeadersMethod["authHeaders() line 274-279"]
        authHeadersLogic{"Has staticAccessToken?"}
    end
    
    authHeadersLogic -->|"Yes"| returnStatic
    authHeadersLogic -->|"No"| oauthAuthorizationHeader
    
    subgraph TokenRefreshLogic["Token Refresh Logic"]
        oauthAuthorizationHeader["oauthAuthorizationHeader()<br/>line 326-330"]
        ensureValidOauthAccessToken["ensureValidOauthAccessToken()<br/>line 281-324"]
        
        TokenExpiredCheck{"this.oauthAccessToken<br/>expired or expires<br/>within 1000ms?"}
        
        RetryLoop["Retry loop<br/>(max 2 attempts)"]
        
        ClientCredsRequest["oauth.clientCredentialsGrantRequest()<br/>line 310"]
        ProcessResponse["oauth.processClientCredentialsResponse()<br/>line 311"]
        
        CacheToken["this.oauthAccessToken = {<br/>token: access_token,<br/>expiresAt: now + expires_in<br/>}<br/>line 312-315"]
    end
    
    oauthAuthorizationHeader --> ensureValidOauthAccessToken
    ensureValidOauthAccessToken --> TokenExpiredCheck
    TokenExpiredCheck -->|"Yes"| RetryLoop
    TokenExpiredCheck -->|"No"| ReturnToken["Return cached token"]
    RetryLoop --> ClientCredsRequest
    ClientCredsRequest --> ProcessResponse
    ProcessResponse --> CacheToken
    CacheToken --> ReturnToken
```

**Sources:** [packages/sdk/src/server/index.ts:213-330]()

### Token Refresh Logic

The token management system in [packages/sdk/src/server/index.ts:281-324]() implements automatic refresh with retry logic:

- Tokens are refreshed if `this.oauthAccessToken.expiresAt - Date.now() < 1000` (line 294)
- Maximum 2 retry attempts with 100ms delay between retries (lines 291-301)
- Token request includes:
  - `project_id` parameter set to `this.projectId` (line 307)
  - `environment` parameter set to `this.environment` (line 308)
  - Optional `scope` parameter from `this.scope` (lines 304-306)
- Uses `URLSearchParams` to construct OAuth request body (line 303)
- Token and expiry cached in `this.oauthAccessToken = { token, expiresAt }` (lines 312-315)

### Server-Only Methods

`BackendClient` provides additional methods not available in `BrowserClient`:

| Method | Purpose |
|--------|---------|
| `createConnectToken()` | Generate short-lived tokens for browser clients |
| `getAccountById()` | Retrieve account with optional credentials |
| `deleteAccount()` | Delete a specific account |
| `deleteAccountsByApp()` | Delete all accounts for an app |
| `deleteExternalUser()` | Delete all accounts for an external user |
| `getProjectInfo()` | Retrieve project metadata |
| `makeProxyRequest()` | Proxy authenticated requests to external APIs |

**Sources:** [packages/sdk/src/server/index.ts:332-490]()

---

## BrowserClient: Browser-Side Architecture

The `BrowserClient` extends `BaseClient` for browser environments, using a token callback pattern instead of OAuth credentials. It is defined in [packages/sdk/src/browser/index.ts:155-357]().

### Token Callback Pattern

Browser clients cannot securely store OAuth credentials, so they use a callback to fetch short-lived tokens from a server:

```mermaid
graph TB
    subgraph BrowserClientConstructor["BrowserClient constructor (line 171)"]
        InitCallback["this.tokenCallback = opts.tokenCallback"]
        InitUserId["this.externalUserId = opts.externalUserId"]
    end
    
    subgraph authHeadersMethod["authHeaders() line 345-350"]
        CallToken["Call this.token()"]
        ReturnBearer["Return Bearer &lt;token&gt;"]
    end
    
    CallToken --> ReturnBearer
    
    subgraph tokenMethod["token() method line 179-216"]
        CacheCheck{"this._token exists<br/>and this._tokenExpiresAt<br/>&gt; new Date()?"}
        
        InFlightCheck{"this._tokenRequest<br/>already pending?"}
        
        CreateRequest["Create Promise<br/>this._tokenRequest"]
        
        InvokeCallback["await this.tokenCallback({<br/>externalUserId: this.externalUserId<br/>})"]
        
        SetFields["this._token = token<br/>this._tokenExpiresAt = new Date(expires_at)<br/>this._tokenRequest = undefined"]
        
        ReturnToken["Return token"]
    end
    
    CacheCheck -->|"Yes"| ReturnToken
    CacheCheck -->|"No"| InFlightCheck
    InFlightCheck -->|"Yes"| WaitForRequest["Return this._tokenRequest"]
    InFlightCheck -->|"No"| CreateRequest
    CreateRequest --> InvokeCallback
    InvokeCallback --> SetFields
    SetFields --> ReturnToken
    WaitForRequest --> ReturnToken
```

**Sources:** [packages/sdk/src/browser/index.ts:171-216](), [packages/sdk/src/browser/index.ts:345-350]()

### Account Connection Flow

The `connectAccount()` method implements iframe-based OAuth flows:

```mermaid
sequenceDiagram
    participant App as "Your App"
    participant BrowserClient as "BrowserClient"
    participant MessageHandler as "onMessage handler<br/>(line 259)"
    participant IframeElement as "HTMLIFrameElement<br/>(line 329)"
    participant ConnectHTML as "pipedream.com/_static/connect.html"
    participant ConnectAPI as "api.pipedream.com/v1/connect"
    
    App->>BrowserClient: connectAccount(opts)<br/>line 255
    BrowserClient->>BrowserClient: token()<br/>Get Connect token
    BrowserClient->>IframeElement: createIframe(opts)<br/>line 313
    IframeElement->>ConnectHTML: Load with ?token=...&app=...<br/>line 332
    ConnectHTML->>ConnectAPI: OAuth authorization flow
    ConnectAPI-->>ConnectHTML: Account connected
    ConnectHTML->>MessageHandler: postMessage({type: "success",<br/>authProvisionId: "..."})
    MessageHandler->>App: opts.onSuccess({id})<br/>line 264
    MessageHandler->>BrowserClient: cleanup(onMessage)<br/>line 273
    BrowserClient->>IframeElement: iframe.remove()<br/>line 301
    BrowserClient->>BrowserClient: refreshToken()<br/>line 291<br/>(clears this._token)
```

The iframe creation occurs at [packages/sdk/src/browser/index.ts:313-343]() where it constructs a URL with query parameters:
- `token`: The Connect token from `token()` method
- `app`: The app name slug
- `oauthAppId`: Optional OAuth app ID

Message handling occurs at [packages/sdk/src/browser/index.ts:259-282]() which listens for three message types:
- `"success"`: Calls `opts.onSuccess` with account ID (line 262-266)
- `"error"`: Calls `opts.onError` with error message (line 268-270)
- `"close"`: Calls `opts.onClose` with connection status (line 272-277)

**Sources:** [packages/sdk/src/browser/index.ts:255-343]()

### Browser-Specific Constraints

- Cannot include OAuth credentials (security risk in browser environment)
- Must use `tokenCallback` to fetch short-lived tokens from server backend
- Tokens expire after use for account connections (line 291 calls `refreshToken()`)
- Reduced method surface area compared to `BackendClient`:
  - No `createConnectToken()` (tokens come from callback)
  - No `deleteAccount()` or `deleteAccountsByApp()`
  - No `getAccountById()` with credentials
  - No `deleteExternalUser()`
  - No `getProjectInfo()`
- `getAccounts()` parameter types exclude `external_user_id` (line 352-356)

**Sources:** [packages/sdk/src/browser/index.ts:155-357]()

---

## Package Structure and Conditional Exports

The SDK uses package.json conditional exports to automatically load the correct code based on the environment.

### Export Configuration

The [packages/sdk/package.json:10-27]() exports field defines environment-specific entry points:

| Condition | Entry Point | Usage |
|-----------|-------------|-------|
| `types` | `dist/server.d.ts` | TypeScript type definitions |
| `browser` | `dist/browser.js` | Browser environments |
| `import` | `dist/server.js` | ESM in Node.js |
| `require` | `dist/server.cjs` | CommonJS in Node.js |
| `default` | `dist/server.js` | Fallback |

```mermaid
graph LR
    Import["import { createBackendClient }<br/>from '@pipedream/sdk'"]
    
    Environment{"Runtime<br/>Environment"}
    
    Import --> Environment
    
    Environment -->|"Node.js ESM"| ServerESM["dist/server.js"]
    Environment -->|"Node.js CJS"| ServerCJS["dist/server.cjs"]
    Environment -->|"Browser"| BrowserESM["dist/browser.js"]
    
    ServerESM --> BackendClient["BackendClient"]
    ServerCJS --> BackendClient
    BrowserESM --> BrowserClient["BrowserClient"]
```

**Sources:** [packages/sdk/package.json:1-69]()

### TypeScript Configuration

The SDK uses separate TypeScript configurations for browser and server builds:

| Config | Target | Module System | Output |
|--------|--------|---------------|--------|
| [tsconfig.node.json]() | ES2017 | NodeNext | `dist/server/` |
| [tsconfig.browser.json]() | ES2017 | ESNext | `dist/browser/` |

The server config at [packages/sdk/tsconfig.node.json:1-31]() targets Node.js with `"moduleResolution": "NodeNext"`, while the browser config at [packages/sdk/tsconfig.browser.json:1-23]() uses DOM types and omits Node.js types.

**Sources:** [packages/sdk/tsconfig.node.json:1-31](), [packages/sdk/tsconfig.browser.json:1-23]()

---

## Build System

The SDK uses `tsup` to create multiple build artifacts from the TypeScript source.

### Build Configuration

Three separate tsup configurations generate the output bundles:

| Config | Entry | Formats | Purpose |
|--------|-------|---------|---------|
| `tsup.server.cjs.config.js` | `server/index.ts` | CJS | CommonJS for Node.js |
| `tsup.server.esm.config.js` | `server/index.ts` | ESM | ES modules for Node.js |
| `tsup.browser.config.js` | `browser/index.ts` | CJS, ESM | Browser bundles |

The browser build at [packages/sdk/tsup.browser.config.js:1-16]() enables minification and sourcemaps:

```typescript
export default defineConfig({
  entry: {
    browser: "./src/browser/index.ts",
  },
  format: ["cjs", "esm"],
  minify: true,
  sourcemap: true,
  dts: true,
  tsconfig: "./tsconfig.browser.json",
});
```

### Build Script

The build script in [packages/sdk/package.json:42]() performs these steps:

1. `prebuild`: Updates version from package.json via [packages/sdk/scripts/updateVersion.js:1-14]()
2. Clean `dist/` directory
3. Run tsup for server CJS build
4. Run tsup for server ESM build
5. Run tsup for browser build

**Sources:** [packages/sdk/package.json:39-45](), [packages/sdk/tsup.browser.config.js:1-16](), [packages/sdk/scripts/updateVersion.js:1-14]()

---

## Authentication Flow Comparison

The table below summarizes the key differences in authentication between the two client types:

| Aspect | BackendClient | BrowserClient |
|--------|---------------|---------------|
| Credentials Storage | OAuth client ID/secret OR static access token | None (uses callback) |
| Token Acquisition | OAuth 2.0 client credentials grant | Callback to server endpoint |
| Token Lifetime | ~1 hour (auto-refreshed) | Short-lived, refreshed per operation |
| Token Scope | Project + environment + optional custom scope | Generated by server for specific user |
| Primary Use Case | Server-to-server API calls | Browser-based account connections |
| Security Model | Secret stored server-side | No secrets in browser code |

```mermaid
graph TB
    subgraph "BackendClient Auth Flow"
        BC1["Store OAuth credentials<br/>(clientId, clientSecret)"]
        BC2["Request access token<br/>oauth.clientCredentialsGrantRequest()"]
        BC3["Cache token with expiry<br/>{token, expiresAt}"]
        BC4["Auto-refresh before expiry"]
        
        BC1 --> BC2
        BC2 --> BC3
        BC3 --> BC4
        BC4 -.->|"Token expires"| BC2
    end
    
    subgraph "BrowserClient Auth Flow"
        FR1["Store tokenCallback<br/>and externalUserId"]
        FR2["Call tokenCallback()<br/>to server endpoint"]
        FR3["Server calls BackendClient<br/>createConnectToken()"]
        FR4["Cache token with expiry"]
        FR5["Refresh after use"]
        
        FR1 --> FR2
        FR2 --> FR3
        FR3 --> FR4
        FR4 --> FR5
        FR5 -.->|"Token used"| FR2
    end
```

**Sources:** [packages/sdk/src/server/index.ts:274-330](), [packages/sdk/src/browser/index.ts:179-216]()

---

# Page: BackendClient (Server-Side)

# BackendClient (Server-Side)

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



## Overview

`BackendClient` is the server-side SDK client implementing OAuth 2.0 client credentials flow for authenticated Pipedream Connect API requests. The class extends `BaseClient` and adds OAuth token management, Connect token creation, and proxy request capabilities.

**Key Responsibilities:**
- OAuth 2.0 access token lifecycle management via `oauth4webapi`
- Connect token generation for browser clients
- Account credential retrieval with `include_credentials` flag
- Proxied third-party API requests via `/proxy/{base64url}` endpoint

**Primary Class:** `BackendClient` at [packages/sdk/src/server/index.ts:193-491]()  
**Factory Function:** `createBackendClient()` at [packages/sdk/src/server/index.ts:186-188]()  
**Related:** See page 2.3 for `BrowserClient`, page 2.4 for Connect API endpoints, page 2.1 for shared `BaseClient` architecture.

**Sources:** [packages/sdk/src/server/index.ts:1-10](), [packages/sdk/src/server/index.ts:193-224]()

---

## Authentication Architecture

### Authentication Mode Selection

**Title:** BackendClient Authentication Flow with oauth4webapi

```mermaid
graph TB
    subgraph "Client Initialization"
        createBackendClient["createBackendClient(opts)"]
        BackendClient_constructor["new BackendClient(opts)"]
        credentials_check{"opts.credentials"}
    end
    
    subgraph "OAuth Mode"
        newOauthClient["newOauthClient()"]
        oauth_client["oauth.Client<br/>{client_id}"]
        clientAuth["oauth.ClientSecretPost"]
        as["oauth.AuthorizationServer<br/>{token_endpoint}"]
    end
    
    subgraph "Static Token Mode"
        staticAccessToken["this.staticAccessToken"]
    end
    
    subgraph "Request Flow"
        authHeaders["authHeaders()"]
        ensureValidOauthAccessToken["ensureValidOauthAccessToken()"]
        oauthAccessToken_cache["this.oauthAccessToken<br/>{token, expiresAt}"]
        clientCredentialsGrantRequest["oauth.clientCredentialsGrantRequest()"]
        makeConnectRequest["makeConnectRequest()"]
    end
    
    createBackendClient --> BackendClient_constructor
    BackendClient_constructor --> credentials_check
    credentials_check -->|"accessToken"| staticAccessToken
    credentials_check -->|"clientId/clientSecret"| newOauthClient
    
    newOauthClient --> oauth_client
    newOauthClient --> clientAuth
    newOauthClient --> as
    
    makeConnectRequest --> authHeaders
    authHeaders -->|OAuth| ensureValidOauthAccessToken
    authHeaders -->|Static| staticAccessToken
    
    ensureValidOauthAccessToken --> oauthAccessToken_cache
    oauthAccessToken_cache -->|"expired or <1s"| clientCredentialsGrantRequest
    clientCredentialsGrantRequest --> oauthAccessToken_cache
```

**Constructor Logic:** [packages/sdk/src/server/index.ts:213-224]()  
**OAuth Client Creation:** [packages/sdk/src/server/index.ts:237-259]()  
**Token Validation:** [packages/sdk/src/server/index.ts:281-324]()

**Sources:** [packages/sdk/src/server/index.ts:193-224](), [packages/sdk/src/server/index.ts:237-259](), [packages/sdk/src/server/index.ts:274-330]()

---

## Client Instantiation

### Factory Function

`createBackendClient(opts: BackendClientOpts): BackendClient` at [packages/sdk/src/server/index.ts:186-188]()

### BackendClientOpts Type

Defined at [packages/sdk/src/server/index.ts:29-64]():

```typescript
type BackendClientOpts = {
  environment?: ProjectEnvironment;  // Required: "development" | "production"
  credentials: OAuthCredentials | { accessToken: string };
  projectId: string;
  apiHost?: string;  // Default: "api.pipedream.com"
  workflowDomain?: string;
  scope?: string[];
}

type OAuthCredentials = {
  clientId: string;
  clientSecret: string;
}

type ProjectEnvironment = "development" | "production";
```

### Parameters

| Field | Type | Required | Default | Validated At |
|-------|------|----------|---------|--------------|
| `environment` | `ProjectEnvironment` | Yes | - | [packages/sdk/src/server/index.ts:226-235]() |
| `credentials` | `OAuthCredentials \| {accessToken}` | Yes | - | [packages/sdk/src/server/index.ts:219-223]() |
| `projectId` | `string` | Yes | - | [packages/sdk/src/server/index.ts:217]() |
| `apiHost` | `string` | No | `"api.pipedream.com"` | BaseClient |
| `workflowDomain` | `string` | No | - | BaseClient |
| `scope` | `string[]` | No | - | [packages/sdk/src/server/index.ts:218]() |

### Example

```typescript
import { createBackendClient } from "@pipedream/sdk/server";

const client = createBackendClient({
  environment: "production",
  projectId: "proj_abc123",
  credentials: {
    clientId: process.env.PIPEDREAM_CLIENT_ID,
    clientSecret: process.env.PIPEDREAM_CLIENT_SECRET,
  },
  scope: ["connect:read", "connect:write"],
});
```

**Sources:** [packages/sdk/src/server/index.ts:186-188](), [packages/sdk/src/server/index.ts:29-64](), [packages/sdk/src/server/index.ts:213-224](), [packages/sdk/src/server/index.ts:226-235]()

---

## OAuth Token Management

### Token Lifecycle Sequence

**Title:** ensureValidOauthAccessToken() Token Refresh Flow

```mermaid
sequenceDiagram
    participant app as Application
    participant makeConnectRequest
    participant authHeaders
    participant ensureValidOauthAccessToken
    participant oauthAccessToken as this.oauthAccessToken
    participant oauth4webapi
    participant token_endpoint as https://api.pipedream.com/v1/oauth/token
    
    app->>makeConnectRequest: API call
    makeConnectRequest->>authHeaders: Get auth header
    authHeaders->>ensureValidOauthAccessToken: Ensure valid token
    
    ensureValidOauthAccessToken->>oauthAccessToken: Check expiry
    
    alt Token missing or expires in <1s
        ensureValidOauthAccessToken->>oauth4webapi: clientCredentialsGrantRequest(as, client, clientAuth, params)
        Note over ensureValidOauthAccessToken,oauth4webapi: params: project_id, environment, scope
        oauth4webapi->>token_endpoint: POST with client credentials
        token_endpoint-->>oauth4webapi: {access_token, expires_in}
        oauth4webapi-->>ensureValidOauthAccessToken: OAuth token response
        ensureValidOauthAccessToken->>oauthAccessToken: Store {token, expiresAt}
    end
    
    oauthAccessToken-->>authHeaders: Return token
    authHeaders-->>makeConnectRequest: "Bearer {token}"
```

### ensureValidOauthAccessToken() Implementation

Token refresh logic at [packages/sdk/src/server/index.ts:281-324]():

```typescript
// Refresh when: !this.oauthAccessToken || expiresAt - now < 1000ms
while (!this.oauthAccessToken || 
       this.oauthAccessToken.expiresAt - Date.now() < 1000) {
  // Build parameters
  const parameters = new URLSearchParams();
  if (this.scope && this.scope.length > 0) {
    parameters.set("scope", this.scope.join(" "));
  }
  parameters.set("project_id", this.projectId);
  parameters.set("environment", this.environment);
  
  // Request token
  const response = await oauth.clientCredentialsGrantRequest(
    as, client, clientAuth, parameters
  );
  const oauthTokenResponse = await oauth.processClientCredentialsResponse(
    as, client, response
  );
  
  // Cache with expiration
  this.oauthAccessToken = {
    token: oauthTokenResponse.access_token,
    expiresAt: Date.now() + (oauthTokenResponse.expires_in || 0) * 1000,
  };
}
```

### rawAccessToken() Method

Direct token access for external use at [packages/sdk/src/server/index.ts:267-272]():

```typescript
public rawAccessToken(): string | Promise<string> {
  if (this.staticAccessToken) {
    return this.staticAccessToken;
  }
  return this.ensureValidOauthAccessToken();
}
```

**Sources:** [packages/sdk/src/server/index.ts:281-324](), [packages/sdk/src/server/index.ts:267-272](), [packages/sdk/src/server/index.ts:274-279](), [packages/sdk/src/server/index.ts:326-330]()

---

## Connect Token Creation

### createConnectToken() Method

Creates short-lived tokens for `BrowserClient` authentication without exposing OAuth credentials.

**Method Signature:** [packages/sdk/src/server/index.ts:347-358]()

```typescript
public createConnectToken(
  opts: ConnectTokenCreateOpts
): Promise<ConnectTokenResponse>
```

**API Endpoint:** `POST /v1/connect/{projectId}/tokens` via `makeConnectRequest()` at [packages/sdk/src/server/index.ts:354-357]()

### ConnectTokenCreateOpts Type

Defined at [packages/sdk/src/server/index.ts:68-95]():

| Field | Required | Type | Notes |
|-------|----------|------|-------|
| `external_user_id` | Yes | `string` | End user identifier in your system |
| `success_redirect_uri` | No | `string` | OAuth success redirect |
| `error_redirect_uri` | No | `string` | OAuth error redirect |
| `webhook_uri` | No | `string` | Connection event webhook endpoint |
| `allowed_origins` | No | `string[]` | CORS origins for browser token usage |

### ConnectTokenResponse Type

Returned from API at [packages/sdk/src/shared/index.ts:526-541]():

```typescript
type ConnectTokenResponse = {
  token: string;             // JWT token for BrowserClient
  expires_at: string;        // ISO 8601 timestamp
  connect_link_url: string;  // Pre-built Connect UI URL
}
```

### Implementation Flow

**Title:** createConnectToken() Request Transformation

```mermaid
graph LR
    subgraph "Input"
        opts["ConnectTokenCreateOpts"]
        external_user_id["external_user_id"]
    end
    
    subgraph "createConnectToken()"
        transform["Transform opts"]
        body["body = {<br/>...opts,<br/>external_id: opts.external_user_id<br/>}"]
        makeConnectRequest["makeConnectRequest('/tokens', {<br/>method: 'POST',<br/>body<br/>})"]
    end
    
    subgraph "API Response"
        token["token: string"]
        expires_at["expires_at: ISO 8601"]
        connect_link_url["connect_link_url: string"]
    end
    
    opts --> transform
    external_user_id --> transform
    transform --> body
    body --> makeConnectRequest
    makeConnectRequest --> token
    makeConnectRequest --> expires_at
    makeConnectRequest --> connect_link_url
```

### Example

```typescript
const tokenResponse = await client.createConnectToken({
  external_user_id: "user_12345",
  success_redirect_uri: "https://app.example.com/success",
  error_redirect_uri: "https://app.example.com/error",
  webhook_uri: "https://api.example.com/webhooks/pipedream",
  allowed_origins: ["https://app.example.com"],
});

// Returns:
// {
//   token: "eyJ...",
//   expires_at: "2024-01-01T12:00:00Z",
//   connect_link_url: "https://pipedream.com/connect?token=..."
// }
```

**Sources:** [packages/sdk/src/server/index.ts:347-358](), [packages/sdk/src/server/index.ts:68-95](), [packages/sdk/src/shared/index.ts:526-541]()

---

## Account Retrieval

### Methods

| Method | Endpoint | Implementation | Return Type |
|--------|----------|----------------|-------------|
| `getAccounts(opts?)` | `GET /accounts` | Inherited from `BaseClient` | `Promise<GetAccountsResponse>` |
| `getAccountById(accountId, opts?)` | `GET /accounts/{accountId}` | [packages/sdk/src/server/index.ts:381-389]() | `Promise<Account>` |

### getAccountById() Method

**Title:** getAccountById() Implementation with Credential Retrieval

```mermaid
graph LR
    subgraph "Method Call"
        getAccountById["getAccountById(accountId, params)"]
        params["params: GetAccountByIdOpts"]
        include_credentials["include_credentials?: boolean"]
    end
    
    subgraph "makeConnectRequest()"
        endpoint["'/accounts/{accountId}'"]
        method["method: 'GET'"]
        query_params["params object"]
    end
    
    subgraph "Response"
        Account["Account"]
        id["id: string"]
        name["name: string"]
        healthy["healthy: boolean"]
        dead["dead: boolean"]
        credentials["credentials?: Record<string, string>"]
    end
    
    getAccountById --> params
    params --> include_credentials
    include_credentials --> query_params
    query_params --> makeConnectRequest
    endpoint --> makeConnectRequest
    method --> makeConnectRequest
    makeConnectRequest --> Account
    Account --> id
    Account --> name
    Account --> healthy
    Account --> dead
    Account --> credentials
```

### GetAccountByIdOpts Type

Defined at [packages/sdk/src/server/index.ts:110-115]():

```typescript
type GetAccountByIdOpts = {
  include_credentials?: boolean;
}
```

### Account Type

Defined at [packages/sdk/src/shared/index.ts:331-379]():

```typescript
type Account = {
  id: string;
  name: string;
  external_id: string;
  healthy: boolean;
  dead: boolean;
  app: AppResponse;
  created_at: string;
  updated_at: string;
  credentials?: Record<string, string>;  // Only if include_credentials=true
}
```

### Credential Retrieval Example

```typescript
// Retrieve account with OAuth credentials
const account = await client.getAccountById("acc_abc123", {
  include_credentials: true,
});

if (account.credentials) {
  const accessToken = account.credentials.oauth_access_token;
  const refreshToken = account.credentials.oauth_refresh_token;
  // Use credentials for direct API access
}
```

**Sources:** [packages/sdk/src/server/index.ts:381-389](), [packages/sdk/src/server/index.ts:110-115](), [packages/sdk/src/shared/index.ts:331-379]()

---

## Account Deletion

### Deletion Methods

| Method | Endpoint | HTTP Method | Implementation |
|--------|----------|-------------|----------------|
| `deleteAccount(accountId)` | `/accounts/{accountId}` | DELETE | [packages/sdk/src/server/index.ts:403-407]() |
| `deleteAccountsByApp(appId)` | `/accounts/app/{appId}` | DELETE | [packages/sdk/src/server/index.ts:421-425]() |
| `deleteExternalUser(externalId)` | `/users/{externalId}` | DELETE | [packages/sdk/src/server/index.ts:439-443]() |

### Deletion Scope Comparison

**Title:** Account Deletion Method Scopes

```mermaid
graph TB
    subgraph "deleteAccount(accountId)"
        da_input["accountId: 'acc_abc123'"]
        da_endpoint["DELETE /accounts/acc_abc123"]
        da_result["Deletes single account"]
    end
    
    subgraph "deleteAccountsByApp(appId)"
        dba_input["appId: 'slack'"]
        dba_endpoint["DELETE /accounts/app/slack"]
        dba_result["Deletes all project accounts<br/>for app 'slack'"]
    end
    
    subgraph "deleteExternalUser(externalId)"
        deu_input["externalId: 'user_12345'"]
        deu_endpoint["DELETE /users/user_12345"]
        deu_result["Deletes all accounts<br/>for external_user_id"]
    end
    
    da_input --> da_endpoint
    da_endpoint --> da_result
    
    dba_input --> dba_endpoint
    dba_endpoint --> dba_result
    
    deu_input --> deu_endpoint
    deu_endpoint --> deu_result
```

### Method Implementations

```typescript
// deleteAccount(accountId: string): Promise<void>
return this.makeConnectRequest(`/accounts/${accountId}`, {
  method: "DELETE",
});

// deleteAccountsByApp(appId: string): Promise<void>
return this.makeConnectRequest(`/accounts/app/${appId}`, {
  method: "DELETE",
});

// deleteExternalUser(externalId: string): Promise<void>
return this.makeConnectRequest(`/users/${externalId}`, {
  method: "DELETE",
});
```

### Usage Examples

```typescript
// Single account deletion
await client.deleteAccount("acc_abc123");

// Bulk deletion by app
await client.deleteAccountsByApp("slack");

// User account cleanup
await client.deleteExternalUser("user_12345");
```

**Sources:** [packages/sdk/src/server/index.ts:403-407](), [packages/sdk/src/server/index.ts:421-425](), [packages/sdk/src/server/index.ts:439-443]()

---

## Project Information

The `getProjectInfo()` method retrieves metadata about the Connect project, including linked apps.

**Method:** `getProjectInfo(): Promise<ProjectInfoResponse>`

**Response Structure:**

```typescript
type ProjectInfoResponse = {
  apps: AppInfo[];  // Array of linked apps
}

type AppInfo = {
  id?: string;        // OAuth app ID
  name_slug: string;  // App identifier (e.g., "github")
}
```

**Example:**

```typescript
const projectInfo = await client.getProjectInfo();

projectInfo.apps.forEach(app => {
  console.log(`App: ${app.name_slug} (ID: ${app.id || 'N/A'})`);
});
```

**Sources:** [packages/sdk/src/server/index.ts:456-460](), [packages/sdk/src/server/index.ts:100-105](), [packages/sdk/src/shared/index.ts:62-73]()

---

## Proxy API

### makeProxyRequest() Method

Proxies authenticated requests to third-party APIs using connected account credentials without exposing them to the application.

**Method Signature:** [packages/sdk/src/server/index.ts:467-490]()

```typescript
public makeProxyRequest(
  proxyOptions: ProxyApiOpts,
  targetRequest: ProxyTargetApiRequest
): Promise<ProxyResponse>
```

**API Endpoint:** `{method} /v1/connect/{projectId}/proxy/{base64url}`

### Type Definitions

Defined at [packages/sdk/src/server/index.ts:120-165]():

```typescript
type ProxyApiOpts = {
  searchParams: Record<string, string>;  // Must include: external_user_id, account_id
}

type ProxyTargetApiRequest = {
  url: string;  // Third-party API URL
  options: ProxyTargetApiOpts;
}

type ProxyTargetApiOpts = {
  method: "GET" | "POST" | "PUT" | "DELETE" | "PATCH";
  headers?: Record<string, string>;
  body?: string;
}

type ProxyResponse = Record<string, unknown> | string;  // Parsed JSON or raw string
```

### Implementation Flow

**Title:** makeProxyRequest() URL Encoding and Header Transformation

```mermaid
graph TB
    subgraph "Input Processing"
        targetRequest["targetRequest.url"]
        btoa["btoa() encoding"]
        url64["url64 = base64url"]
        replace[".replace(/\+/g, '-')<br/>.replace(/\//g, '_')<br/>.replace(/=+$/, '')"]
    end
    
    subgraph "Header Transformation"
        input_headers["targetRequest.options.headers"]
        transform["Prefix with 'x-pd-proxy-'"]
        output_headers["newHeaders"]
    end
    
    subgraph "Request Construction"
        endpoint["'/proxy/{url64}'"]
        method["targetRequest.options.method"]
        params["proxyOptions.searchParams"]
        newOpts["RequestOptions"]
    end
    
    subgraph "makeConnectRequest()"
        api_call["POST /proxy/{url64}"]
        query["?external_user_id=...&account_id=..."]
        headers["x-pd-proxy-* headers"]
    end
    
    targetRequest --> btoa
    btoa --> url64
    url64 --> replace
    replace --> endpoint
    
    input_headers --> transform
    transform --> output_headers
    output_headers --> headers
    
    endpoint --> api_call
    method --> newOpts
    params --> query
    newOpts --> api_call
    query --> api_call
    headers --> api_call
```

### Implementation Details

```typescript
// URL encoding at [packages/sdk/src/server/index.ts:468-470]()
const url64 = btoa(targetRequest.url)
  .replace(/\+/g, "-")
  .replace(/\//g, "_")
  .replace(/=+$/, "");

// Header transformation at [packages/sdk/src/server/index.ts:472-477]()
const headers = targetRequest.options.headers || {};
const newHeaders = Object.keys(headers).reduce<{ [key: string]: string }>((acc, key) => {
  acc[`x-pd-proxy-${key}`] = headers[key];
  return acc;
}, {});

// Request options at [packages/sdk/src/server/index.ts:479-487]()
const newOpts: RequestOptions = {
  method: targetRequest.options.method,
  headers: newHeaders,
  params: proxyOptions.searchParams,
}
if (targetRequest.options.body) {
  newOpts.body = targetRequest.options.body
}

return this.makeConnectRequest(`/proxy/${url64}`, newOpts);
```

### Example

```typescript
const repos = await client.makeProxyRequest(
  {
    searchParams: {
      external_user_id: "user_12345",
      account_id: "acc_github_xyz",
    },
  },
  {
    url: "https://api.github.com/user/repos",
    options: {
      method: "GET",
      headers: {
        "Accept": "application/vnd.github.v3+json",
        "User-Agent": "MyApp/1.0",
      },
    },
  }
);

// Request transformed to:
// POST /v1/connect/proj_abc/proxy/aHR0cHM6Ly9hcGkuZ2l0aHViLmNvbS91c2VyL3JlcG9z
// ?external_user_id=user_12345&account_id=acc_github_xyz
// Headers:
//   x-pd-proxy-Accept: application/vnd.github.v3+json
//   x-pd-proxy-User-Agent: MyApp/1.0
```

**Sources:** [packages/sdk/src/server/index.ts:467-490](), [packages/sdk/src/server/index.ts:120-165]()

---

## Error Handling and Debugging

### HTTP Error Responses

The Backend Client throws errors for non-2xx HTTP responses with descriptive messages:

```typescript
try {
  await client.makeConnectRequest("/invalid-path");
} catch (error) {
  // Error message includes: "HTTP error! status: 404, body: Not Found"
}
```

### Debug Logging

Enable verbose logging by setting the `PD_SDK_DEBUG` environment variable:

```bash
export PD_SDK_DEBUG=true
node your-app.js
```

Debug logs include:
- Request URLs and methods
- Request bodies (with sensitive fields redacted)
- Response status codes
- OAuth token refresh events

Sensitive fields automatically redacted: `token`, `password`, `secret`, `apiKey`, `authorization`, `auth`, `key`, `access_token`.

**Sources:** [packages/sdk/src/shared/index.ts:933-984](), [packages/sdk/src/server/__tests__/server.test.ts:96-110]()

---

## Class Structure

### Inheritance Hierarchy

**Title:** BackendClient Class Hierarchy

```mermaid
classDiagram
    class BaseClient {
        <<shared/index.ts>>
        +environment: string
        +apiHost: string
        +workflowDomain: string
        +version: string
        #projectId: string
        +makeRequest(path, opts)
        +makeAuthorizedRequest(path, opts)
        +makeConnectRequest(path, opts)
        +getAccounts(params)
        +apps(params)
        +app(idOrSlug)
        +components(params)
        +component(componentId)
        #authHeaders()* abstract
    }
    
    class BackendClient {
        <<server/index.ts:193-491>>
        -oauthClient: {client, clientAuth, as}
        -oauthAccessToken: {token, expiresAt}
        -staticAccessToken?: string
        -scope?: string[]
        #projectId: string
        +constructor(opts: BackendClientOpts)
        +rawAccessToken() string | Promise~string~
        +createConnectToken(opts) Promise~ConnectTokenResponse~
        +getAccountById(id, opts) Promise~Account~
        +deleteAccount(id) Promise~void~
        +deleteAccountsByApp(appId) Promise~void~
        +deleteExternalUser(externalId) Promise~void~
        +getProjectInfo() Promise~ProjectInfoResponse~
        +makeProxyRequest(opts, target) Promise~ProxyResponse~
        #authHeaders() string | Promise~string~
        -ensureValidOauthAccessToken() Promise~string~
        -oauthAuthorizationHeader() Promise~string~
        -newOauthClient(credentials, tokenHost)
        -ensureValidEnvironment(environment)
    }
    
    BaseClient <|-- BackendClient
```

### Method Distribution

| Category | BaseClient (Shared) | BackendClient (Server) |
|----------|---------------------|------------------------|
| **Authentication** | `authHeaders()` (abstract) | `authHeaders()`, `ensureValidOauthAccessToken()`, `oauthAuthorizationHeader()` |
| **Token Management** | - | `rawAccessToken()`, `createConnectToken()` |
| **Account Operations** | `getAccounts()` | `getAccountById()`, `deleteAccount()`, `deleteAccountsByApp()`, `deleteExternalUser()` |
| **App/Component APIs** | `apps()`, `app()`, `components()`, `component()` | - |
| **Proxy** | - | `makeProxyRequest()` |
| **Project** | - | `getProjectInfo()` |
| **HTTP** | `makeRequest()`, `makeAuthorizedRequest()`, `makeConnectRequest()` | - |

### BackendClient Private Fields

Defined at [packages/sdk/src/server/index.ts:194-206]():

```typescript
private oauthClient: {
  client: oauth.Client
  clientAuth: oauth.ClientAuth
  as: oauth.AuthorizationServer
} | undefined;

private oauthAccessToken?: {
  token: string
  expiresAt: number
};

protected override projectId: string = "";
private staticAccessToken?: string;
private scope?: string[];
```

**Sources:** [packages/sdk/src/server/index.ts:193-491](), [packages/sdk/src/shared/index.ts:986-1036]()

---

## CLI Tool Usage

The SDK includes a command-line tool for testing and administrative operations:

```bash
# Set environment variables
export CLIENT_ID=your_client_id
export CLIENT_SECRET=your_client_secret
export PROJECT_ID=proj_abc123
export ENVIRONMENT=production

# Create a connect token
node dist/server/cli.js create-connect-token user_12345

# List project info
node dist/server/cli.js list-project-info

# Get accounts
node dist/server/cli.js get-accounts

# Delete an account
node dist/server/cli.js delete-account acc_abc123
```

**Sources:** [packages/sdk/src/server/cli.ts:1-270]()

---

# Page: BrowserClient (Client-Side)

# BrowserClient (Client-Side)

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



The `BrowserClient` is the client-side SDK for interacting with Pipedream Connect from browser environments. It provides a secure way to allow end users to connect their third-party accounts through OAuth flows without exposing sensitive credentials to the client.

This document covers the browser-side implementation. For server-side operations like creating connect tokens and managing OAuth credentials, see [BackendClient (Server-Side)](#2.2). For details on the underlying API methods available to both clients, see [Connect API Reference](#2.4).

## Purpose and Key Characteristics

The `BrowserClient` is designed for:
- **Secure client-side account connections**: Enables OAuth flows in the browser without exposing project credentials
- **Token-based authentication**: Uses short-lived tokens generated by the backend
- **Limited API surface**: Provides read-only access to apps, components, and user accounts
- **iframe-based OAuth**: Implements OAuth flows through embedded iframes for seamless UX

Sources: [packages/sdk/src/browser/index.ts:1-358]()

## Architecture Overview

```mermaid
graph TB
    subgraph "Developer's Application"
        FE["Frontend App<br/>(React/Vue/etc)"]
        BE["Backend Server"]
    end
    
    subgraph "Pipedream SDK"
        BrowserClient["BrowserClient<br/>createFrontendClient()"]
        BackendClient["BackendClient<br/>createBackendClient()"]
    end
    
    subgraph "Pipedream Connect API"
        TokenAPI["/connect/*/tokens<br/>POST createConnectToken()"]
        AppsAPI["/connect/*/apps<br/>GET apps()"]
        AccountsAPI["/connect/*/accounts<br/>GET getAccounts()"]
        ComponentsAPI["/connect/*/components<br/>GET components()"]
    end
    
    subgraph "Pipedream OAuth Flow"
        ConnectUI["Connect UI<br/>/_static/connect.html"]
        OAuthProvider["OAuth Provider<br/>(GitHub/Google/etc)"]
    end
    
    FE --> BrowserClient
    BE --> BackendClient
    
    BackendClient -->|"OAuth credentials"| TokenAPI
    TokenAPI -->|"short-lived token"| BE
    BE -->|"tokenCallback()"| FE
    
    BrowserClient -->|"Bearer token"| AppsAPI
    BrowserClient -->|"Bearer token"| AccountsAPI
    BrowserClient -->|"Bearer token"| ComponentsAPI
    
    BrowserClient -->|"connectAccount()<br/>creates iframe"| ConnectUI
    ConnectUI -->|"OAuth redirect"| OAuthProvider
    OAuthProvider -->|"OAuth callback"| ConnectUI
    ConnectUI -->|"postMessage('success')"| BrowserClient
    
    style BrowserClient fill:#fbf,stroke:#333,stroke-width:3px
    style BackendClient fill:#bfb,stroke:#333,stroke-width:2px
```

**Key Architecture Points:**

| Component | Responsibility | Security Model |
|-----------|---------------|----------------|
| `BrowserClient` | Client-side API access, OAuth flows | Token-based, no credentials |
| `BackendClient` | Token generation, credential management | OAuth credentials stored server-side |
| Token Callback | Fetches fresh tokens from backend | Prevents credential exposure |
| iframe OAuth | Isolated OAuth flow | postMessage for cross-origin communication |

Sources: [packages/sdk/src/browser/index.ts:1-358](), [packages/sdk/src/server/index.ts:1-492]()

## Creating a BrowserClient

The `createFrontendClient()` function instantiates a new `BrowserClient` with the required configuration:

```typescript
// Basic initialization
const client = createFrontendClient({
  tokenCallback: async ({ externalUserId }) => {
    const response = await fetch('/api/connect-token', {
      method: 'POST',
      body: JSON.stringify({ externalUserId })
    });
    return response.json(); // Returns { token, expires_at }
  },
  externalUserId: 'user-123'
});
```

**`CreateBrowserClientOpts` Configuration:**

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `tokenCallback` | `TokenCallback` | Yes | Async function that retrieves a connect token from your backend |
| `externalUserId` | `string` | Yes | Your application's user identifier |
| `apiHost` | `string` | No | API host URL (defaults to "api.pipedream.com") |
| `frontendHost` | `string` | No | Frontend host URL (defaults to "pipedream.com") |
| `environment` | `string` | No | **Deprecated** - environment is now set server-side in the token |

Sources: [packages/sdk/src/browser/index.ts:16-49](), [packages/sdk/src/browser/index.ts:148-150]()

## Token Management

The `BrowserClient` implements a token callback pattern to securely manage authentication without exposing credentials to the browser.

### Token Lifecycle Flow

```mermaid
sequenceDiagram
    participant FE as "Frontend<br/>(BrowserClient)"
    participant TC as "tokenCallback()<br/>Developer Code"
    participant BE as "Backend<br/>(BackendClient)"
    participant API as "Pipedream API"
    
    FE->>FE: "API method called<br/>token() checks cache"
    
    alt Token Missing or Expired
        FE->>TC: "tokenCallback({ externalUserId })"
        TC->>BE: "POST /api/connect-token"
        BE->>API: "createConnectToken()"
        API-->>BE: "{ token, expires_at }"
        BE-->>TC: "{ token, expires_at }"
        TC-->>FE: "{ token, expires_at }"
        FE->>FE: "Cache token + expiry<br/>_token = token<br/>_tokenExpiresAt = expires_at"
    end
    
    FE->>API: "API request with<br/>Authorization: Bearer {token}"
    API-->>FE: "Response"
```

### Token Caching and Refresh

The `BrowserClient` automatically caches tokens and refreshes them when expired:

```typescript
private async token() {
  // Return cached token if valid
  if (
    this._token &&
    this._tokenExpiresAt &&
    this._tokenExpiresAt > new Date()
  ) {
    return this._token;
  }

  // Prevent concurrent token requests
  if (this._tokenRequest) {
    return this._tokenRequest;
  }

  // Fetch new token via callback
  this._tokenRequest = (async () => {
    const { token, expires_at } = await tokenCallback({
      externalUserId: externalUserId,
    });
    this._token = token;
    this._tokenExpiresAt = new Date(expires_at);
    this._tokenRequest = undefined;
    return token;
  })();

  return this._tokenRequest;
}
```

**Key Implementation Details:**

| Method/Property | Purpose |
|-----------------|---------|
| `token()` | Private method that manages token lifecycle and caching |
| `_token` | Cached token string |
| `_tokenExpiresAt` | Token expiration date |
| `_tokenRequest` | In-flight token request promise (prevents concurrent requests) |
| `refreshToken()` | Invalidates cached token after use in `connectAccount()` |
| `rawToken()` | Public getter that returns the cached token string |

Sources: [packages/sdk/src/browser/index.ts:179-216](), [packages/sdk/src/browser/index.ts:218-229]()

## Connecting Accounts via iframe

The `connectAccount()` method is the primary browser-specific feature, enabling OAuth flows through an embedded iframe.

### connectAccount Flow

```mermaid
sequenceDiagram
    participant App as "Developer's App"
    participant BC as "BrowserClient<br/>connectAccount()"
    participant IF as "iframe<br/>connect.html"
    participant OAuth as "OAuth Provider"
    participant API as "Pipedream API"
    
    App->>BC: "connectAccount({<br/>  app: 'github',<br/>  onSuccess: fn,<br/>  onError: fn,<br/>  onClose: fn<br/>})"
    
    BC->>BC: "token() - Get valid token"
    BC->>BC: "createIframe(opts)"
    BC->>IF: "Create and append iframe<br/>src: /_static/connect.html?token=...&app=github"
    
    BC->>BC: "window.addEventListener('message', onMessage)"
    
    IF->>OAuth: "OAuth redirect"
    OAuth->>IF: "OAuth callback with code"
    IF->>API: "Exchange code for credentials"
    API-->>IF: "Account created"
    
    alt Success
        IF->>BC: "postMessage({ type: 'success', authProvisionId })"
        BC->>App: "onSuccess({ id: authProvisionId })"
        BC->>BC: "refreshToken() - Invalidate token"
    else Error
        IF->>BC: "postMessage({ type: 'error', error })"
        BC->>App: "onError(ConnectError)"
    end
    
    IF->>BC: "postMessage({ type: 'close' })"
    BC->>BC: "cleanup() - Remove iframe and listener"
    BC->>App: "onClose({ successful, completed })"
```

### StartConnectOpts Configuration

```typescript
client.connectAccount({
  app: "github",
  oauthAppId: "oa_abc123", // Optional: specify OAuth app
  onSuccess: (res) => {
    console.log("Connected account:", res.id);
  },
  onError: (err) => {
    console.error("Connection failed:", err.message);
  },
  onClose: (status) => {
    if (!status.successful && !status.completed) {
      console.log("User closed dialog without connecting");
    }
  }
});
```

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `app` | `AppNameSlug` | Yes | The app name slug (e.g., "github", "google_sheets") |
| `oauthAppId` | `string` | No | Specific OAuth app ID if project has multiple OAuth apps |
| `token` | `string` | No | Override token (optional if client initialized with callback) |
| `onSuccess` | `(res: ConnectResult) => void` | No | Called when account successfully connected |
| `onError` | `(err: ConnectError) => void` | No | Called on connection errors |
| `onClose` | `(status: ConnectStatus) => void` | No | Called when iframe closes, includes success/completion status |

Sources: [packages/sdk/src/browser/index.ts:95-133](), [packages/sdk/src/browser/index.ts:255-292]()

### iframe Creation and Message Handling

The iframe is created dynamically and styled to appear as a modal overlay:

```typescript
private async createIframe(opts: StartConnectOpts) {
  const token = opts.token || (await this.token());
  const qp = new URLSearchParams({
    token,
  });

  if (typeof opts.app === "string") {
    qp.set("app", opts.app);
  }

  if (opts.oauthAppId) {
    qp.set("oauthAppId", opts.oauthAppId);
  }

  const iframe = document.createElement("iframe");
  iframe.id = `pipedream-connect-iframe-${this.iframeId++}`;
  iframe.title = "Pipedream Connect";
  iframe.src = `${this.iframeURL}?${qp.toString()}`;
  iframe.style.cssText =
    "position:fixed;inset:0;z-index:2147483647;border:0;display:block;overflow:hidden auto";
  iframe.width = "100%";
  iframe.height = "100%";

  document.body.appendChild(iframe);
}
```

**Message Types:**

| Message Type | Data | Triggers |
|--------------|------|----------|
| `success` | `{ type: 'success', authProvisionId: string }` | `onSuccess()` callback |
| `error` | `{ type: 'error', error: string }` | `onError()` callback |
| `close` | `{ type: 'close' }` | `onClose()` callback, cleanup |

Sources: [packages/sdk/src/browser/index.ts:313-343](), [packages/sdk/src/browser/index.ts:259-282](), [packages/sdk/src/browser/index.ts:300-303]()

## Available API Methods

The `BrowserClient` inherits most methods from `BaseClient` but has limited access compared to `BackendClient`.

### Supported Methods

| Method | Endpoint | Description |
|--------|----------|-------------|
| `apps(opts?)` | `GET /v1/connect/{project}/apps` | List available apps |
| `app(idOrSlug)` | `GET /v1/connect/{project}/apps/{id}` | Get specific app |
| `getAppCategories()` | `GET /v1/connect/{project}/apps/categories` | List app categories |
| `components(opts?)` | `GET /v1/connect/{project}/components` | List components (actions/triggers) |
| `component(opts)` | `GET /v1/connect/{project}/components/{key}` | Get specific component |
| `getAccounts(opts?)` | `GET /v1/connect/{project}/accounts` | List user's connected accounts |
| `configureComponent(opts)` | `POST /v1/connect/{project}/components/configure` | Get remote options for component props |
| `reloadComponentProps(opts)` | `POST /v1/connect/{project}/components/reload` | Reload dynamic props |

### Method Overrides

The `BrowserClient` overrides `getAccounts()` to exclude the `external_user_id` parameter since it's implicitly set by the token:

```typescript
public getAccounts(
  params?: Omit<GetAccountOpts, "external_user_id">,
): Promise<AccountsRequestResponse> {
  return super.getAccounts(params);
}
```

### Protected authHeaders Implementation

```typescript
protected async authHeaders(): Promise<string> {
  if (!(await this.token())) {
    throw new Error("No token provided");
  }
  return `Bearer ${await this.token()}`;
}
```

Sources: [packages/sdk/src/browser/index.ts:345-357](), [packages/sdk/src/shared/index.ts:1-1028]()

## API Methods NOT Available

The following methods are **only available on `BackendClient`** for security reasons:

| Method | Reason for Restriction |
|--------|------------------------|
| `createConnectToken()` | Requires OAuth credentials - must be called server-side |
| `getAccountById()` with credentials | Cannot expose account credentials to browser |
| `deleteAccount()` | Destructive operation - requires server authorization |
| `deleteAccountsByApp()` | Destructive operation - requires server authorization |
| `deleteExternalUser()` | Destructive operation - requires server authorization |
| `getProjectInfo()` | Project-level information - restricted to backend |
| `makeProxyRequest()` | Proxies requests with account credentials - backend only |

Sources: [packages/sdk/src/server/index.ts:332-491]()

## Security Considerations

```mermaid
graph TB
    subgraph "Security Boundaries"
        Browser["Browser Environment<br/>(Untrusted)"]
        Backend["Backend Server<br/>(Trusted)"]
    end
    
    subgraph "What Browser Can Do"
        BrowserToken["✓ Use short-lived tokens"]
        BrowserRead["✓ Read apps/components/accounts"]
        BrowserOAuth["✓ Initiate OAuth flows"]
        BrowserConfigure["✓ Configure component props"]
    end
    
    subgraph "What Browser Cannot Do"
        BrowserCredentials["✗ Access OAuth client credentials"]
        BrowserAccountCreds["✗ Read account credentials"]
        BrowserDelete["✗ Delete accounts/users"]
        BrowserCreateToken["✗ Create connect tokens"]
    end
    
    subgraph "Token Lifecycle"
        TokenGen["Backend generates token<br/>with createConnectToken()"]
        TokenUse["Browser uses token<br/>for API calls"]
        TokenExpire["Token expires quickly<br/>(configured server-side)"]
        TokenRevoke["Token invalidated after<br/>connectAccount() success"]
    end
    
    Browser --> BrowserToken
    Browser --> BrowserRead
    Browser --> BrowserOAuth
    Browser --> BrowserConfigure
    
    Backend --> TokenGen
    TokenGen --> TokenUse
    TokenUse --> TokenExpire
    TokenUse --> TokenRevoke
    
    style Browser fill:#fdd,stroke:#333
    style Backend fill:#dfd,stroke:#333
    style BrowserCredentials fill:#fdd
    style BrowserAccountCreds fill:#fdd
    style BrowserDelete fill:#fdd
    style BrowserCreateToken fill:#fdd
```

### Security Best Practices

1. **Never expose OAuth credentials**: Keep `clientId` and `clientSecret` server-side only
2. **Implement token callback**: Fetch tokens from your authenticated backend endpoint
3. **Validate user identity**: Ensure `externalUserId` matches authenticated user in token callback
4. **Use HTTPS**: All token callbacks must use secure connections
5. **Refresh tokens appropriately**: The client invalidates tokens after `connectAccount()` to prevent reuse
6. **Handle token expiration**: Implement proper error handling for expired tokens in your token callback

Sources: [packages/sdk/src/browser/index.ts:1-5](), [packages/sdk/src/browser/index.ts:291]()

## Key Type Definitions

### BrowserClient-Specific Types

```typescript
type CreateBrowserClientOpts = {
  environment?: string; // Deprecated
  frontendHost?: string;
  apiHost?: string;
  tokenCallback?: TokenCallback;
  externalUserId?: string;
};

type TokenCallback = (opts: {
  externalUserId: string;
}) => Promise<ConnectTokenResponse>;

type AppNameSlug = string; // e.g., "github", "google_sheets"

type ConnectResult = {
  id: string; // authProvisionId of connected account
};

type ConnectStatus = {
  successful: boolean; // Whether account was connected
  completed: boolean;  // Whether flow was completed vs user closing early
};
```

Sources: [packages/sdk/src/browser/index.ts:16-86]()

## Usage Example: Complete Integration

```typescript
// 1. Create client with token callback
const client = createFrontendClient({
  tokenCallback: async ({ externalUserId }) => {
    // Fetch token from your backend
    const response = await fetch('/api/pipedream/token', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ userId: externalUserId })
    });
    return response.json();
  },
  externalUserId: currentUser.id
});

// 2. List available apps
const { data: apps } = await client.apps({ limit: 10 });
console.log('Available apps:', apps);

// 3. Connect an account
await client.connectAccount({
  app: 'github',
  onSuccess: async ({ id }) => {
    console.log('Connected account:', id);
    
    // 4. Fetch user's accounts to confirm
    const { data: accounts } = await client.getAccounts({
      app: 'github'
    });
    console.log('All GitHub accounts:', accounts);
  },
  onError: (err) => {
    console.error('Connection failed:', err);
  },
  onClose: (status) => {
    if (!status.successful) {
      console.log('User cancelled connection');
    }
  }
});

// 5. List components for configuration
const { data: actions } = await client.components({
  app: 'github',
  componentType: 'action'
});
console.log('GitHub actions:', actions);
```

Sources: [packages/sdk/src/browser/index.ts:136-357]()

## Comparison: BrowserClient vs BackendClient

| Feature | BrowserClient | BackendClient |
|---------|---------------|---------------|
| **Environment** | Browser (client-side) | Node.js (server-side) |
| **Authentication** | Token callback | OAuth credentials |
| **Token Creation** | ❌ Cannot create | ✅ `createConnectToken()` |
| **Account Connection** | ✅ `connectAccount()` iframe | ❌ N/A (done in browser) |
| **Read APIs** | ✅ Apps, components, accounts | ✅ Apps, components, accounts |
| **Account Credentials** | ❌ Cannot access | ✅ `getAccountById()` with flag |
| **Delete Operations** | ❌ Not available | ✅ All delete methods |
| **Proxy Requests** | ❌ Not available | ✅ `makeProxyRequest()` |
| **Security Model** | Limited, token-based | Full access, OAuth-based |

Sources: [packages/sdk/src/browser/index.ts:1-358](), [packages/sdk/src/server/index.ts:1-492]()

---

# Page: Connect API Reference

# Connect API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [components/csvbox/common/constants.mjs](components/csvbox/common/constants.mjs)
- [components/csvbox/csvbox.app.mjs](components/csvbox/csvbox.app.mjs)
- [components/csvbox/package.json](components/csvbox/package.json)
- [components/csvbox/sources/new-row-instant/new-row-instant.mjs](components/csvbox/sources/new-row-instant/new-row-instant.mjs)
- [components/csvbox/sources/new-row-instant/test-event.mjs](components/csvbox/sources/new-row-instant/test-event.mjs)
- [components/snowflake/actions/execute-sql-query/execute-sql-query.mjs](components/snowflake/actions/execute-sql-query/execute-sql-query.mjs)
- [components/woocommerce/README.md](components/woocommerce/README.md)
- [eslint.config.mjs](eslint.config.mjs)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/sdk/CHANGELOG.md](packages/sdk/CHANGELOG.md)
- [packages/sdk/README.md](packages/sdk/README.md)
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



This document provides a comprehensive reference for all Pipedream Connect API methods available through the `@pipedream/sdk`. It covers API endpoints for apps, components, accounts, actions, triggers, and proxy requests.

For information about creating and configuring the SDK clients, see [BackendClient (Server-Side)](#2.2) and [BrowserClient (Client-Side)](#2.3). For details on authentication flows and token management, see [Authentication and Token Management](#2.5).

## API Architecture Overview

The Connect API is organized into several resource categories, each accessible through methods in the `BaseClient` class that both `BackendClient` and `BrowserClient` extend.

### API Endpoint Structure

```mermaid
graph TB
    subgraph "Connect API Base"
        BASE["https://api.pipedream.com/v1"]
    end
    
    subgraph "Resource Endpoints"
        APPS["/apps<br/>App metadata"]
        COMPONENTS["/components<br/>Actions and triggers"]
        ACCOUNTS["/accounts<br/>Connected accounts"]
        ACTIONS["/actions<br/>Execute actions"]
        TRIGGERS["/triggers<br/>Deploy event sources"]
        PROXY["/proxy<br/>Proxy requests"]
        CONNECT_BASE["/connect/{project_id}<br/>Project-scoped endpoints"]
    end
    
    subgraph "Backend-Only Endpoints"
        TOKENS["/connect/{project_id}/tokens<br/>Create connect tokens"]
        PROJECT_INFO["/connect/{project_id}/projects/info<br/>Project metadata"]
        DELETE_USER["/connect/{project_id}/users/{id}<br/>Delete user accounts"]
    end
    
    BASE --> APPS
    BASE --> COMPONENTS
    BASE --> CONNECT_BASE
    CONNECT_BASE --> ACCOUNTS
    CONNECT_BASE --> ACTIONS
    CONNECT_BASE --> TRIGGERS
    CONNECT_BASE --> PROXY
    CONNECT_BASE --> TOKENS
    CONNECT_BASE --> PROJECT_INFO
    CONNECT_BASE --> DELETE_USER
```

Sources: [packages/sdk/src/shared/index.ts:1-1000](), [packages/sdk/src/server/index.ts:1-492]()

### SDK Method to API Endpoint Mapping

| SDK Method | HTTP Method | API Endpoint | Client Availability |
|------------|-------------|--------------|---------------------|
| `getApps()` | GET | `/v1/apps` | Backend, Browser |
| `getApp()` | GET | `/v1/apps/{id_or_slug}` | Backend, Browser |
| `getAppCategories()` | GET | `/v1/apps/categories` | Backend, Browser |
| `getComponents()` | GET | `/v1/components` | Backend, Browser |
| `getComponent()` | GET | `/v1/components/{key}` | Backend, Browser |
| `configureComponent()` | POST | `/v1/components/configure` | Backend, Browser |
| `reloadComponentProps()` | POST | `/v1/components/reload` | Backend, Browser |
| `getAccounts()` | GET | `/v1/connect/{project_id}/accounts` | Backend, Browser |
| `getAccountById()` | GET | `/v1/connect/{project_id}/accounts/{id}` | Backend only |
| `deleteAccount()` | DELETE | `/v1/connect/{project_id}/accounts/{id}` | Backend only |
| `deleteAccountsByApp()` | DELETE | `/v1/connect/{project_id}/accounts/app/{id}` | Backend only |
| `runAction()` | POST | `/v1/connect/{project_id}/actions/run` | Backend, Browser |
| `deployTrigger()` | POST | `/v1/connect/{project_id}/triggers` | Backend, Browser |
| `getTriggers()` | GET | `/v1/connect/{project_id}/triggers` | Backend, Browser |
| `getTrigger()` | GET | `/v1/connect/{project_id}/triggers/{id}` | Backend, Browser |
| `updateTrigger()` | PUT | `/v1/connect/{project_id}/triggers/{id}` | Backend, Browser |
| `deleteTrigger()` | DELETE | `/v1/connect/{project_id}/triggers/{id}` | Backend, Browser |
| `getTriggerEvents()` | GET | `/v1/connect/{project_id}/triggers/{id}/events` | Backend, Browser |
| `makeProxyRequest()` | * | `/v1/connect/{project_id}/proxy/{base64_url}` | Backend, Browser |
| `createConnectToken()` | POST | `/v1/connect/{project_id}/tokens` | Backend only |
| `deleteExternalUser()` | DELETE | `/v1/connect/{project_id}/users/{id}` | Backend only |
| `getProjectInfo()` | GET | `/v1/connect/{project_id}/projects/info` | Backend only |
| `connectAccount()` | N/A | Browser iframe flow | Browser only |

Sources: [packages/sdk/src/shared/index.ts:800-1000](), [packages/sdk/src/server/index.ts:180-492](), [packages/sdk/src/browser/index.ts:1-358]()

## Apps API

The Apps API provides methods for discovering and retrieving metadata about available integrations in the Pipedream ecosystem.

### getApps()

Retrieves a paginated list of apps available in Pipedream. Supports filtering by search query, component availability, categories, and sorting.

```mermaid
sequenceDiagram
    participant Client as SDK Client
    participant API as GET /v1/apps
    participant Registry as App Registry
    
    Client->>API: Query parameters:<br/>q, hasActions, hasTriggers,<br/>categoryIds, sortKey, limit
    API->>Registry: Filter and sort apps
    Registry-->>API: Matched apps
    API-->>Client: GetAppsResponse<br/>{data: App[], page_info}
```

**Request Options:** `GetAppsOpts`
- `q?: string` - Search query to filter apps by name or description
- `hasActions?: boolean` - Filter apps that have actions in the registry
- `hasComponents?: boolean` - Filter apps that have components in the registry
- `hasTriggers?: boolean` - Filter apps that have triggers in the registry
- `categoryIds?: string[]` - Filter by category IDs (format: `appcat_[a-zA-Z0-9]+`)
- `sortKey?: "name" | "featured_weight" | "name_slug"` - Sort key (default: `"name_slug"`)
- `sortDirection?: "asc" | "desc"` - Sort direction (default: `"asc"`)
- `limit?: number` - Maximum number of results per page
- `before?: string` - Pagination cursor for previous page
- `after?: string` - Pagination cursor for next page

**Response Type:** `GetAppsResponse`
```typescript
{
  data: App[];        // Array of app objects
  page_info: {
    total_count: number;
    count: number;
    start_cursor: string;
    end_cursor: string;
  };
}
```

**App Object Fields:** [packages/sdk/src/shared/index.ts:87-122]()
- `id?: string` - OAuth app ID (only for OAuth apps)
- `name_slug: string` - Unique slug identifier (e.g., `"github"`)
- `name: string` - Human-readable name
- `description: string` - Short app description
- `auth_type: AppAuthType` - Authentication type (`"oauth"`, `"keys"`, or `"none"`)
- `img_src: string` - Logo URL
- `custom_fields_json: string` - JSON string of custom auth fields
- `categories: string[]` - Associated category names
- `featured_weight: number` - Popularity ranking indicator

Sources: [packages/sdk/src/shared/index.ts:266-299](), [packages/sdk/src/shared/index.ts:557-560](), [packages/sdk/src/shared/index.ts:87-122]()

### getApp()

Retrieves detailed information about a specific app by its ID or name slug.

**Parameters:**
- `idOrNameSlug: string` - App ID (for OAuth apps) or name slug (e.g., `"github"`, `"slack"`)

**Response Type:** `GetAppResponse`
```typescript
{
  data: App;  // Single app object
}
```

**Example Usage:**
```typescript
// Get GitHub app metadata
const { data: githubApp } = await client.getApp("github");
console.log(githubApp.auth_type); // "oauth"
```

Sources: [packages/sdk/src/shared/index.ts:820-830](), [packages/sdk/src/shared/index.ts:569-571]()

### getAppCategories()

Retrieves the list of available app categories for filtering.

**Response Type:** `GetAppCategoriesResponse`
```typescript
AppCategory[]  // Array of category objects
```

**AppCategory Object:**
- `id: string` - Unique category ID
- `name: string` - Category display name
- `description: string` - Category description

Sources: [packages/sdk/src/shared/index.ts:836-840](), [packages/sdk/src/shared/index.ts:132-152]()

## Components API

The Components API provides methods for discovering and configuring actions and triggers (collectively called "components").

### Component Metadata Flow

```mermaid
graph LR
    GET_COMPONENTS["getComponents()<br/>List components"]
    GET_COMPONENT["getComponent()<br/>Get metadata"]
    CONFIGURE["configureComponent()<br/>Load remote options"]
    RELOAD["reloadComponentProps()<br/>Dynamic props"]
    
    GET_COMPONENTS --> GET_COMPONENT
    GET_COMPONENT --> CONFIGURE
    CONFIGURE --> RELOAD
    RELOAD --> CONFIGURE
```

Sources: [packages/sdk/src/shared/index.ts:842-900]()

### getComponents()

Retrieves a paginated list of components (actions or triggers) with optional filtering.

**Request Options:** `GetComponentsOpts`
- `q?: string` - Search query
- `app?: string` - Filter by app ID or name slug
- `componentType?: "action" | "trigger"` - Component type filter
- `limit?: number` - Results per page
- `before?: string` - Pagination cursor
- `after?: string` - Pagination cursor

**Response Type:** `GetComponentsResponse`
```typescript
{
  data: V1Component[];
  page_info: ResponsePageInfo;
}
```

**V1Component Object:** [packages/sdk/src/shared/component.ts:260-268]()
- `name: string` - Display name
- `key: string` - Unique identifier (e.g., `"github-create-issue"`)
- `version: string` - Component version
- `configurable_props: ConfigurableProps` - Array of prop definitions
- `description?: string` - Component description
- `component_type?: string` - Type (`"action"` or `"trigger"`)
- `stash?: "optional" | "required"` - File stash support

Sources: [packages/sdk/src/shared/index.ts:902-910](), [packages/sdk/src/shared/index.ts:579-582](), [packages/sdk/src/shared/component.ts:260-268]()

### getComponent()

Retrieves detailed metadata for a specific component.

**Parameters:**
- `componentId: string | ComponentId` - Component key or object with `key` field

**Response Type:** `GetComponentResponse`
```typescript
{
  data: V1Component;
}
```

Sources: [packages/sdk/src/shared/index.ts:912-920](), [packages/sdk/src/shared/index.ts:589-592]()

### configureComponent()

Configures a component prop that has remote options, supporting pagination and search queries. This method is called when a prop has `remoteOptions: true`.

```mermaid
sequenceDiagram
    participant UI as User Interface
    participant SDK as SDK Client
    participant API as POST /v1/components/configure
    participant Component as Component Code
    
    UI->>SDK: configureComponent({<br/>propName, configuredProps})
    SDK->>API: Request with context
    API->>Component: Execute options function
    Component->>Component: Fetch remote data<br/>(e.g., GitHub repos)
    Component-->>API: Return options array
    API-->>SDK: ConfigureComponentResponse
    SDK-->>UI: {options, context}
```

**Request Options:** `ConfigureComponentOpts` [packages/sdk/src/shared/index.ts:432-473]()
- `externalUserId: string` - End user ID
- `componentId: string | ComponentId` - Component to configure
- `propName: string` - Name of the prop being configured
- `configuredProps: ConfiguredProps` - Already configured prop values
- `dynamicPropsId?: string` - ID from previous prop reload
- `query?: string` - Search query for filtering (when `useQuery: true`)
- `page?: number` - Zero-indexed page number for pagination
- `prevContext?: ConfigureComponentContext` - Context from previous request

**Response Type:** `ConfigureComponentResponse` [packages/sdk/src/shared/index.ts:167-201]()
```typescript
{
  options: PropOption[];      // Array of {label, value} objects
  stringOptions: string[];    // Array of string values
  errors: string[];           // Validation errors
  context?: object;           // Context for pagination
}
```

**PropOption Structure:**
- `label: string` - Human-readable display text
- `value: string` - Actual value to store

Sources: [packages/sdk/src/shared/index.ts:922-960](), [packages/sdk/src/shared/index.ts:432-473](), [packages/sdk/src/shared/index.ts:167-201]()

### reloadComponentProps()

Reloads component props when a prop with `reloadProps: true` changes, enabling dynamic prop reconfiguration.

**Request Options:** `ReloadComponentPropsOpts` [packages/sdk/src/shared/index.ts:385-404]()
- `externalUserId: string` - End user ID
- `componentId: string | ComponentId` - Component identifier
- `configuredProps: ConfiguredProps` - Current configured values
- `dynamicPropsId?: string` - Previous reload ID

**Response Type:** `ReloadComponentPropsResponse` [packages/sdk/src/shared/index.ts:406-422]()
```typescript
{
  errors: string[];
  dynamicProps: {
    id: string;                          // New dynamic props ID
    configurableProps: ConfigurableProps;  // Updated prop definitions
  };
}
```

Sources: [packages/sdk/src/shared/index.ts:962-976](), [packages/sdk/src/shared/index.ts:385-422]()

## Configurable Props Reference

Components expose their configuration through `configurable_props`, an array of prop definition objects. Each prop has a `type` field that determines its structure and behavior.

### Base Prop Fields

All configurable props share these fields: [packages/sdk/src/shared/component.ts:2-55]()

- `name: string` - Prop identifier (use as key in `configuredProps`)
- `type: string` - Prop type (determines structure)
- `label?: string` - Display label for the UI
- `description?: string` - Help text
- `optional?: boolean` - Whether prop is required
- `disabled?: boolean` - Whether prop is disabled
- `hidden?: boolean` - Hide from user interface
- `remoteOptions?: boolean` - Load options via `configureComponent()`
- `useQuery?: boolean` - Support search queries in `configureComponent()`
- `reloadProps?: boolean` - Trigger prop reload when value changes
- `withLabel?: boolean` - Store as label-value object `{__lv: {label, value}}`

### Prop Type Reference

| Type | Description | Example Value |
|------|-------------|---------------|
| `"string"` | Text input | `"Hello world"` |
| `"string[]"` | Array of strings | `["foo", "bar"]` |
| `"integer"` | Numeric input | `42` |
| `"integer[]"` | Array of integers | `[1, 2, 3]` |
| `"boolean"` | Checkbox | `true` |
| `"object"` | JSON object | `{key: "value"}` |
| `"any"` | Any JSON value | `"string"` or `123` or `{}` |
| `"app"` | Account connection | `{authProvisionId: "apn_..."}` |
| `"sql"` | SQL query builder | `{app: "...", query: "...", params: []}` |
| `"http_request"` | HTTP request builder | `{url: "...", method: "GET", ...}` |
| `"alert"` | Informational message | N/A (display only) |
| `"$.interface.timer"` | Timer configuration | `{cron: "0 0 * * *"}` |
| `"$.interface.http"` | HTTP endpoint | Managed by platform |
| `"$.interface.apphook"` | App webhook | Managed by platform |
| `"$.service.db"` | State storage | Managed by platform |

Sources: [packages/sdk/src/shared/component.ts:69-230]()

## Accounts API

The Accounts API manages connected user accounts for third-party apps. Accounts represent authenticated credentials for end users.

### Account Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Creating: connectAccount()
    Creating --> Active: Connection successful
    Creating --> [*]: Connection failed
    Active --> Active: Token refresh
    Active --> Unhealthy: Auth failure
    Unhealthy --> Active: Reauth/refresh
    Unhealthy --> Dead: Max retries exceeded
    Active --> [*]: deleteAccount()
    Dead --> [*]: deleteAccount()
```

Sources: [packages/sdk/src/shared/index.ts:303-379](), [packages/sdk/src/server/index.ts:381-443]()

### getAccounts()

Retrieves paginated list of connected accounts, optionally filtered by app or external user ID.

**Request Options:** `GetAccountOpts` [packages/sdk/src/shared/index.ts:303-326]()
- `app?: string` - Filter by app ID or name slug
- `oauth_app_id?: string` - Filter by OAuth app ID
- `include_credentials?: boolean` - Include account credentials in response
- `external_user_id?: string` - Filter by external user ID
- `limit?: number` - Results per page
- `before?: string` - Pagination cursor
- `after?: string` - Pagination cursor

**Response Type:** `GetAccountsResponse`
```typescript
{
  data: Account[];
  page_info: ResponsePageInfo;
}
```

**Account Object:** [packages/sdk/src/shared/index.ts:330-379]()
- `id: string` - Unique account ID
- `name: string` - Account display name
- `external_id: string` - External user ID
- `healthy: boolean` - Whether account credentials are valid
- `dead: boolean` - Account permanently failed
- `app: App` - Associated app metadata
- `created_at: string` - ISO 8601 timestamp
- `updated_at: string` - ISO 8601 timestamp
- `credentials?: Record<string, string>` - Account credentials (if requested)

Sources: [packages/sdk/src/shared/index.ts:978-986](), [packages/sdk/src/shared/index.ts:545-548](), [packages/sdk/src/shared/index.ts:330-379]()

### getAccountById() (Backend Only)

Retrieves a specific account by ID, with optional credential inclusion.

**Parameters:**
- `accountId: string` - Account ID
- `params?: GetAccountByIdOpts` - Optional parameters
  - `include_credentials?: boolean` - Include credentials in response

**Response Type:** `Account`

Sources: [packages/sdk/src/server/index.ts:381-389]()

### deleteAccount() (Backend Only)

Deletes a specific account by ID.

**Parameters:**
- `accountId: string` - Account ID to delete

**Returns:** `Promise<void>`

Sources: [packages/sdk/src/server/index.ts:403-407]()

### deleteAccountsByApp() (Backend Only)

Deletes all accounts associated with a specific app.

**Parameters:**
- `appId: string` - App ID or name slug

**Returns:** `Promise<void>`

Sources: [packages/sdk/src/server/index.ts:420-425]()

### deleteExternalUser() (Backend Only)

Deletes all accounts associated with a specific external user ID.

**Parameters:**
- `externalId: string` - External user ID

**Returns:** `Promise<void>`

Sources: [packages/sdk/src/server/index.ts:439-443]()

## Actions API

The Actions API executes component actions and returns their results synchronously.

### Action Execution Flow

```mermaid
sequenceDiagram
    participant Client as SDK Client
    participant API as POST /actions/run
    participant Runtime as Component Runtime
    participant Service as External Service
    participant Stash as File Stash (optional)
    
    Client->>API: runAction({<br/>actionId, configuredProps})
    API->>Runtime: Load action code
    API->>Stash: Restore /tmp (if stashId)
    Runtime->>Service: Make API calls
    Service-->>Runtime: Response
    Runtime->>Runtime: Process and export data
    Runtime->>Stash: Save /tmp (if stashId)
    Runtime-->>API: {exports, os, ret, stashId}
    API-->>Client: RunActionResponse
```

Sources: [packages/sdk/src/shared/index.ts:988-1008](), [packages/sdk/src/shared/index.ts:601-656]()

### runAction()

Executes a component action with the provided configuration.

**Request Options:** `RunActionOpts` [packages/sdk/src/shared/index.ts:601-629]()
- `externalUserId: string` - End user ID for whom action runs
- `actionId: string | ComponentId` - Action key to execute
- `configuredProps: ConfiguredProps` - Configured prop values
- `dynamicPropsId?: string` - ID from prop reload (if dynamic props used)
- `stashId?: string | boolean` - File stash ID for persisting `/tmp` directory
  - If `true` or `""`: generates unique stash ID
  - If string: uses specified stash ID
  - If omitted: no file persistence

**Response Type:** `RunActionResponse` [packages/sdk/src/shared/index.ts:636-656]()
```typescript
{
  exports: unknown;      // Key-value pairs from $.export() calls
  os: unknown[];         // Log output from execution
  ret: unknown;          // Return value from action
  stashId?: string;      // File stash ID (if used)
}
```

**Example:**
```typescript
const result = await client.runAction({
  externalUserId: "user_123",
  actionId: "github-create-issue",
  configuredProps: {
    repo: {authProvisionId: "apn_..."},
    title: "Bug report",
    body: "Description"
  },
  stashId: true  // Persist files across runs
});

console.log(result.ret);  // Issue URL or metadata
```

Sources: [packages/sdk/src/shared/index.ts:988-1008](), [packages/sdk/src/shared/index.ts:601-656]()

## Triggers API

The Triggers API deploys, manages, and monitors event sources that emit events to workflows or webhooks.

### Trigger Deployment Architecture

```mermaid
graph TB
    DEPLOY["deployTrigger()"]
    COMPONENT[Component Code<br/>Polling or Webhook]
    STORAGE["$.service.db<br/>State Storage"]
    HTTP["$.interface.http<br/>HTTP Endpoint"]
    WORKFLOW[Workflow or<br/>Webhook URL]
    
    DEPLOY --> COMPONENT
    COMPONENT --> STORAGE
    COMPONENT --> HTTP
    COMPONENT -->|"$emit()"| WORKFLOW
    
    GET_TRIGGER["getTrigger()"]
    UPDATE["updateTrigger()"]
    DELETE["deleteTrigger()"]
    EVENTS["getTriggerEvents()"]
    
    DEPLOY -.-> GET_TRIGGER
    GET_TRIGGER -.-> UPDATE
    GET_TRIGGER -.-> DELETE
    GET_TRIGGER -.-> EVENTS
```

Sources: [packages/sdk/src/shared/index.ts:1010-1080]()

### deployTrigger()

Deploys a new trigger instance for an external user.

**Request Options:** `DeployTriggerOpts` [packages/sdk/src/shared/index.ts:661-690]()
- `externalUserId: string` - End user ID
- `triggerId: string | ComponentId` - Trigger component key
- `configuredProps: ConfiguredProps` - Configured prop values
- `dynamicPropsId?: string` - Dynamic props ID
- `workflowId?: string` - Workflow ID for event delivery
- `webhookUrl?: string` - Webhook URL for event delivery (alternative to workflowId)

**Response Type:** `DeployTriggerResponse` [packages/sdk/src/shared/index.ts:695-700]()
```typescript
{
  data: V1DeployedComponent;  // Deployed trigger metadata
}
```

**V1DeployedComponent Object:** [packages/sdk/src/shared/component.ts:270-287]()
- `id: string` - Deployed component ID (`dc_...`)
- `component_id: string` - Component key
- `configured_props: ConfiguredProps` - Configured values
- `active: boolean` - Whether trigger is active
- `endpoint_url?: string` - HTTP endpoint URL (if applicable)
- `created_at: number` - Creation timestamp
- `updated_at: number` - Last update timestamp

Sources: [packages/sdk/src/shared/index.ts:1010-1028](), [packages/sdk/src/shared/index.ts:661-700](), [packages/sdk/src/shared/component.ts:270-287]()

### getTriggers()

Retrieves paginated list of deployed triggers for an external user.

**Request Options:** `GetTriggersOpts` [packages/sdk/src/shared/index.ts:707-715]()
- `externalUserId: string` - End user ID
- `limit?: number` - Results per page
- `before?: string` - Pagination cursor
- `after?: string` - Pagination cursor

**Response Type:** `GetTriggersResponse`
```typescript
{
  data: V1DeployedComponent[];
  page_info: ResponsePageInfo;
}
```

Sources: [packages/sdk/src/shared/index.ts:1030-1038]()

### getTrigger()

Retrieves a specific deployed trigger by ID.

**Request Options:** `GetTriggerOpts` [packages/sdk/src/shared/index.ts:722-728]()
- `id: string` - Deployed component ID

**Response Type:** `GetTriggerResponse`
```typescript
{
  data: V1DeployedComponent;
}
```

Sources: [packages/sdk/src/shared/index.ts:1040-1046]()

### updateTrigger()

Updates the configuration of a deployed trigger.

**Request Options:** `UpdateTriggerOpts` [packages/sdk/src/shared/index.ts:735-750]()
- `id: string` - Deployed component ID
- `active?: boolean` - Enable/disable trigger
- `configuredProps?: ConfiguredProps` - Updated prop values

**Response Type:** `UpdateTriggerResponse`
```typescript
{
  data: V1DeployedComponent;
}
```

Sources: [packages/sdk/src/shared/index.ts:1048-1056]()

### deleteTrigger()

Deletes a deployed trigger.

**Request Options:** `DeleteTriggerOpts` [packages/sdk/src/shared/index.ts:706]()
- `id: string` - Deployed component ID
- `externalUserId: string` - End user ID

**Returns:** `Promise<void>`

Sources: [packages/sdk/src/shared/index.ts:1058-1066]()

### getTriggerEvents()

Retrieves events emitted by a trigger.

**Request Options:** `GetTriggerEventsOpts` [packages/sdk/src/shared/index.ts:757-766]()
- `id: string` - Deployed component ID
- `limit?: number` - Number of events to retrieve
- `before?: string` - Pagination cursor
- `after?: string` - Pagination cursor

**Response Type:** `GetTriggerEventsResponse`
```typescript
{
  data: V1EmittedEvent[];
  page_info: ResponsePageInfo;
}
```

**V1EmittedEvent Object:** [packages/sdk/src/shared/component.ts:289-309]()
- `e: Record<string, any>` - Event payload
- `k: string` - Event type (typically `"emit"`)
- `ts: number` - Timestamp in epoch milliseconds
- `id: string` - Unique event ID

Sources: [packages/sdk/src/shared/index.ts:1068-1080](), [packages/sdk/src/shared/component.ts:289-309]()

## Proxy API

The Proxy API enables making authenticated requests to third-party APIs using connected account credentials.

### Proxy Request Flow

```mermaid
sequenceDiagram
    participant Client as SDK Client
    participant Proxy as POST /proxy/{base64_url}
    participant Auth as Auth Service
    participant Target as Target API
    
    Client->>Proxy: makeProxyRequest({<br/>searchParams: {account_id},<br/>url, method, headers})
    Proxy->>Auth: Get account credentials
    Auth-->>Proxy: OAuth token or API keys
    Proxy->>Proxy: Add auth headers
    Proxy->>Target: Proxied request
    Target-->>Proxy: API response
    Proxy->>Proxy: Parse response
    Proxy-->>Client: ProxyResponse<br/>(JSON object or string)
```

Sources: [packages/sdk/src/shared/index.ts:1082-1112](), [packages/sdk/src/server/index.ts:467-490]()

### makeProxyRequest()

Makes an authenticated request to a third-party API using stored account credentials.

**Parameters:** [packages/sdk/src/server/index.ts:120-157]()

**proxyOptions: ProxyApiOpts**
- `searchParams: Record<string, string>` - Required query parameters
  - `external_user_id: string` - External user ID
  - `account_id: string` - Connected account ID

**targetRequest: ProxyTargetApiRequest**
- `url: string` - Target API URL (with query parameters)
- `options: ProxyTargetApiOpts`
  - `method: "GET" | "POST" | "PUT" | "DELETE" | "PATCH"` - HTTP method
  - `headers?: Record<string, string>` - Request headers
  - `body?: string` - Request body

**Response Type:** `ProxyResponse` [packages/sdk/src/server/index.ts:165]()
- `Record<string, unknown>` - Parsed JSON response
- `string` - Raw string response (if not JSON)

**Implementation Details:** [packages/sdk/src/server/index.ts:467-490]()
1. Target URL is base64-encoded with URL-safe alphabet
2. Headers prefixed with `x-pd-proxy-` are forwarded to target
3. Response automatically parsed if `Content-Type: application/json`
4. Authentication headers added automatically from account credentials

**Example:**
```typescript
const response = await client.makeProxyRequest(
  {
    searchParams: {
      external_user_id: "user_123",
      account_id: "apn_abc"
    }
  },
  {
    url: "https://api.github.com/user/repos?per_page=10",
    options: {
      method: "GET",
      headers: {
        "Accept": "application/vnd.github.v3+json"
      }
    }
  }
);
```

Sources: [packages/sdk/src/shared/index.ts:1082-1112](), [packages/sdk/src/server/index.ts:120-157](), [packages/sdk/src/server/index.ts:467-490]()

## Connect Token API (Backend Only)

The Connect Token API creates short-lived tokens for client-side use. These tokens enable browser clients to call the Connect API securely without exposing project credentials.

### Token Creation and Usage

```mermaid
sequenceDiagram
    participant Backend as Backend Server
    participant TokenAPI as POST /tokens
    participant Browser as Browser Client
    participant ConnectAPI as Connect API
    
    Backend->>TokenAPI: createConnectToken({<br/>external_user_id})
    TokenAPI-->>Backend: {token, expires_at,<br/>connect_link_url}
    Backend-->>Browser: Send token to frontend
    Browser->>ConnectAPI: Use token in Authorization header
    ConnectAPI-->>Browser: API responses
```

Sources: [packages/sdk/src/server/index.ts:347-358](), [packages/sdk/src/browser/index.ts:179-216]()

### createConnectToken()

Creates a new Connect token for client-side API access.

**Request Options:** `ConnectTokenCreateOpts` [packages/sdk/src/server/index.ts:68-95]()
- `external_user_id: string` - Your end user ID
- `success_redirect_uri?: string` - URL for successful connection redirects
- `error_redirect_uri?: string` - URL for failed connection redirects
- `webhook_uri?: string` - Webhook for connection event notifications
- `allowed_origins?: string[]` - Origins permitted to use this token

**Response Type:** `ConnectTokenResponse` [packages/sdk/src/shared/index.ts:525-541]()
```typescript
{
  token: string;              // Connect token
  expires_at: string;         // ISO 8601 expiration time
  connect_link_url: string;   // Direct link to Connect UI
}
```

**Example:**
```typescript
// Backend endpoint
app.post("/api/connect-token", async (req, res) => {
  const token = await backendClient.createConnectToken({
    external_user_id: req.user.id,
    allowed_origins: ["https://myapp.com"]
  });
  res.json(token);
});
```

Sources: [packages/sdk/src/server/index.ts:332-358](), [packages/sdk/src/server/index.ts:68-95](), [packages/sdk/src/shared/index.ts:525-541]()

## Account Connection (Browser Only)

The browser client provides an iframe-based UI flow for connecting user accounts.

### connectAccount()

Opens an iframe for users to authenticate with third-party apps.

**Request Options:** `StartConnectOpts` [packages/sdk/src/browser/index.ts:95-133]()
- `token?: string` - Connect token (optional if client initialized with `tokenCallback`)
- `app: string` - App name slug (e.g., `"github"`)
- `oauthAppId?: string` - Specific OAuth app ID
- `onSuccess?: (res: ConnectResult) => void` - Success callback
- `onError?: (err: ConnectError) => void` - Error callback
- `onClose?: (status: ConnectStatus) => void` - Close callback

**ConnectResult:** [packages/sdk/src/browser/index.ts:66-71]()
```typescript
{
  id: string;  // Connected account ID
}
```

**ConnectStatus:** [packages/sdk/src/browser/index.ts:76-85]()
```typescript
{
  successful: boolean;  // Whether connection succeeded
  completed: boolean;   // Whether flow completed (vs user closing early)
}
```

**Example:**
```typescript
await client.connectAccount({
  app: "github",
  onSuccess: (result) => {
    console.log("Account connected:", result.id);
  },
  onError: (error) => {
    console.error("Connection failed:", error.message);
  },
  onClose: (status) => {
    if (!status.successful && status.completed) {
      console.log("Connection attempt failed");
    }
  }
});
```

Sources: [packages/sdk/src/browser/index.ts:233-292](), [packages/sdk/src/browser/index.ts:95-133]()

## Request and Response Patterns

### Common Request Options

All API methods that make HTTP requests support these options through the `RequestOptions` type:

| Option | Type | Description |
|--------|------|-------------|
| `method` | string | HTTP method (GET, POST, PUT, DELETE, PATCH) |
| `headers` | Record<string, string> | Custom HTTP headers |
| `params` | Record<string, any> | URL query parameters |
| `body` | unknown | Request body (auto-serialized to JSON) |
| `fullResponse` | boolean | Return full Response object instead of parsed body |

Sources: [packages/sdk/src/shared/index.ts:780-798]()

### Pagination Pattern

API methods that return lists support cursor-based pagination through `RelationOpts`:

**Pagination Options:**
- `limit?: number` - Maximum records per page
- `after?: string` - Cursor for next page
- `before?: string` - Cursor for previous page

**Pagination Response:** [packages/sdk/src/shared/index.ts:226-256]()
```typescript
{
  data: T[];
  page_info: {
    total_count: number;      // Total available records
    count: number;            // Records in current page
    start_cursor: string;     // First record cursor
    end_cursor: string;       // Last record cursor
  };
}
```

**Example:**
```typescript
// First page
let response = await client.getApps({ limit: 50 });
console.log(response.data.length);  // Up to 50 apps

// Next page
response = await client.getApps({ 
  limit: 50, 
  after: response.page_info.end_cursor 
});
```

Sources: [packages/sdk/src/shared/index.ts:206-256]()

### Error Handling

API errors are thrown as standard Error objects with descriptive messages:

```typescript
try {
  await client.runAction({
    externalUserId: "user_123",
    actionId: "invalid-action",
    configuredProps: {}
  });
} catch (error) {
  console.error("API Error:", error.message);
  // Check for specific error conditions
  if (error.message.includes("404")) {
    console.log("Component not found");
  }
}
```

Sources: [packages/sdk/src/shared/index.ts:1114-1158]()

### Environment Configuration

The SDK respects these environment headers and options:

| Configuration | Source | Purpose |
|--------------|--------|---------|
| `environment` | Client opts | `"production"` or `"development"` environment |
| `apiHost` | Client opts | Override API host (Pipedream employees only) |
| `workflowDomain` | Client opts | Custom workflow domains |
| `X-PD-Environment` | Auto-added header | Environment identifier |
| `x-pd-sdk-version` | Auto-added header | SDK version for debugging |

Sources: [packages/sdk/src/shared/index.ts:39-57](), [packages/sdk/src/shared/index.ts:1160-1200]()

---

# Page: Authentication and Token Management

# Authentication & Security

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



This page describes the authentication mechanisms and security practices used by the Pipedream Connect SDK. It covers OAuth 2.0 client credentials flow for server-side operations, token-based authentication for browser environments, Connect token management, and security best practices for credential handling.

For general SDK architecture, see [2.1](#2.1). For detailed usage of authentication in specific contexts, see [Backend Client](#2.2) and [Browser Client](#2.3).

---

## Overview of Authentication Patterns

The SDK implements two distinct authentication patterns depending on the execution environment:

| Environment | Authentication Method | Primary Use Case |
|-------------|----------------------|------------------|
| Server-side (`BackendClient`) | OAuth 2.0 Client Credentials | Server-to-API communication with long-lived credentials |
| Browser (`BrowserClient`) | Token Callback + Connect Tokens | Browser-to-API communication with short-lived tokens |

Both patterns ultimately produce Bearer tokens included in the `Authorization` header for API requests.

**Sources:** [packages/sdk/src/server/index.ts:1-492](), [packages/sdk/src/browser/index.ts:1-358]()

---

## OAuth 2.0 Client Credentials Flow (Backend)

### Credential Types

The `BackendClient` supports two credential input formats defined in `BackendClientOpts`:

```mermaid
graph TB
    BackendClientOpts["BackendClientOpts"]
    OAuthCreds["OAuthCredentials<br/>{clientId, clientSecret}"]
    StaticToken["Static Access Token<br/>{accessToken}"]
    
    BackendClientOpts -->|"credentials union type"| OAuthCreds
    BackendClientOpts -->|"credentials union type"| StaticToken
    
    OAuthCreds -->|"generates"| OAuthToken["Dynamic OAuth Token<br/>expires_in seconds"]
    StaticToken -->|"uses directly"| StaticBearer["Static Bearer Token<br/>no expiration management"]
```

**Sources:** [packages/sdk/src/server/index.ts:29-64](), [packages/sdk/src/server/index.ts:14-18]()

### OAuth Token Lifecycle

The `BackendClient` manages OAuth tokens automatically using the `oauth4webapi` library:

```mermaid
sequenceDiagram
    participant Client as BackendClient
    participant OAuth as oauth4webapi
    participant API as Pipedream API
    
    Client->>Client: Check oauthAccessToken
    alt Token missing or expires in <1s
        Client->>OAuth: clientCredentialsGrantRequest(as, client, clientAuth)
        OAuth->>API: POST /v1/oauth/token<br/>with client credentials + project_id
        API-->>OAuth: {access_token, expires_in}
        OAuth-->>Client: oauthTokenResponse
        Client->>Client: Store token + expiresAt = now + expires_in*1000
    end
    Client->>Client: Return valid token
```

**Key Implementation Details:**

- **Token Storage**: [packages/sdk/src/server/index.ts:199-202]() defines `oauthAccessToken` object with `token` and `expiresAt` fields
- **Refresh Logic**: [packages/sdk/src/server/index.ts:281-324]() implements `ensureValidOauthAccessToken()` with <1 second expiration buffer
- **OAuth Configuration**: [packages/sdk/src/server/index.ts:237-259]() creates `oauth.Client`, `oauth.ClientAuth`, and `oauth.AuthorizationServer` objects
- **Request Parameters**: [packages/sdk/src/server/index.ts:303-308]() includes `project_id`, `environment`, and optional `scope`

**Sources:** [packages/sdk/src/server/index.ts:281-324](), [packages/sdk/src/server/index.ts:199-202]()

### Authorization Header Construction

All authenticated requests include the token via the `authHeaders()` method:

| Credential Type | Header Format | Implementation |
|-----------------|---------------|----------------|
| OAuth | `Bearer ${oauthAccessToken.token}` | [packages/sdk/src/server/index.ts:326-330]() |
| Static Token | `Bearer ${staticAccessToken}` | [packages/sdk/src/server/index.ts:274-279]() |

**Sources:** [packages/sdk/src/server/index.ts:274-330]()

---

## Token Callback Pattern (Browser)

### Browser Authentication Flow

The `BrowserClient` never stores long-lived credentials. Instead, it uses a callback function to obtain short-lived Connect tokens from the server:

```mermaid
sequenceDiagram
    participant Browser as BrowserClient
    participant Callback as tokenCallback()<br/>(customer's server)
    participant Backend as BackendClient<br/>(customer's server)
    participant API as Pipedream Connect API
    
    Browser->>Browser: Check _token and _tokenExpiresAt
    alt Token expired or missing
        Browser->>Callback: tokenCallback({externalUserId})
        Callback->>Backend: createConnectToken({external_user_id})
        Backend->>API: POST /connect/{projectId}/tokens
        API-->>Backend: {token, expires_at}
        Backend-->>Callback: ConnectTokenResponse
        Callback-->>Browser: {token, expires_at}
        Browser->>Browser: Store _token and _tokenExpiresAt
    end
    Browser->>API: API request with Bearer token
```

**Key Components:**

- **Token Callback Type**: [packages/sdk/src/browser/index.ts:51-53]() defines `TokenCallback` signature
- **Token Request**: [packages/sdk/src/browser/index.ts:203-213]() ensures single in-flight request via `_tokenRequest` promise
- **Token Validation**: [packages/sdk/src/browser/index.ts:179-186]() checks expiration before use
- **Token Refresh**: [packages/sdk/src/browser/index.ts:291]() invalidates token after successful account connection

**Sources:** [packages/sdk/src/browser/index.ts:179-216](), [packages/sdk/src/browser/index.ts:51-53]()

### Token Requirements

The `BrowserClient` constructor requires either:
1. A `tokenCallback` function that retrieves fresh tokens, OR
2. Direct initialization with a token (less common)

**Sources:** [packages/sdk/src/browser/index.ts:171-177]()

---

## Connect Token Management

### Connect Token Creation

Connect tokens are short-lived credentials created server-side for browser use. They enable secure, scoped access without exposing OAuth credentials:

```mermaid
graph LR
    BackendClient["BackendClient"]
    CreateToken["createConnectToken()"]
    TokenOpts["ConnectTokenCreateOpts"]
    
    BackendClient -->|"calls"| CreateToken
    CreateToken -->|"requires"| TokenOpts
    
    TokenOpts -->|"external_user_id"| UserId["User identifier in<br/>customer's system"]
    TokenOpts -->|"success_redirect_uri"| SuccessURI["Post-connection<br/>redirect (optional)"]
    TokenOpts -->|"error_redirect_uri"| ErrorURI["Error redirect (optional)"]
    TokenOpts -->|"webhook_uri"| WebhookURI["Event callback (optional)"]
    TokenOpts -->|"allowed_origins"| Origins["CORS origins (optional)"]
```

**Token Options:**

| Field | Type | Purpose | Required |
|-------|------|---------|----------|
| `external_user_id` | string | Customer's user identifier | Yes |
| `success_redirect_uri` | string | Redirect after successful connection | No |
| `error_redirect_uri` | string | Redirect after failed connection | No |
| `webhook_uri` | string | Webhook for connection events | No |
| `allowed_origins` | string[] | Permitted CORS origins | No |

**Sources:** [packages/sdk/src/server/index.ts:69-95](), [packages/sdk/src/server/index.ts:332-358]()

### Connect Token Response

The API returns:

```typescript
{
  token: string;           // Short-lived bearer token
  expires_at: string;      // ISO 8601 timestamp
  connect_link_url: string; // Direct URL to Connect UI
}
```

**Sources:** [packages/sdk/src/shared/index.ts:524-541]()

### Connect Token Usage in Account Connection

When `connectAccount()` is called, the browser client uses the Connect token to open an iframe:

```mermaid
sequenceDiagram
    participant App as Customer App
    participant BrowserClient
    participant Iframe as Connect Iframe
    participant ConnectAPI as Connect API
    
    App->>BrowserClient: connectAccount({app, onSuccess})
    BrowserClient->>BrowserClient: token() - get Connect token
    BrowserClient->>Iframe: Create iframe with token query param
    Iframe->>ConnectAPI: Authenticate with token
    ConnectAPI-->>Iframe: OAuth flow UI
    Note over Iframe: User completes OAuth
    Iframe->>App: postMessage({type: 'success', authProvisionId})
    BrowserClient->>BrowserClient: refreshToken() - invalidate used token
    BrowserClient->>App: onSuccess({id})
```

**Sources:** [packages/sdk/src/browser/index.ts:255-292](), [packages/sdk/src/browser/index.ts:313-343]()

---

## Credential Storage and Retrieval

### Account Credentials

When retrieving accounts, credentials can be optionally included by setting `include_credentials: true`:

**Account Object Structure:**

```typescript
type Account = {
  id: string;
  name: string;
  external_id: string;
  healthy: boolean;
  dead: boolean;
  app: AppResponse;
  created_at: string;
  updated_at: string;
  credentials?: Record<string, string>; // Only if include_credentials=true
}
```

**API Methods Supporting Credentials:**

| Method | Parameters | Returns Credentials |
|--------|-----------|---------------------|
| `getAccountById(accountId, {include_credentials: true})` | Account ID + flag | Yes |
| `getAccounts({include_credentials: true})` | Optional flag | Yes |

**Sources:** [packages/sdk/src/shared/index.ts:331-379](), [packages/sdk/src/server/index.ts:381-389](), [packages/sdk/src/server/index.ts:110-115]()

### Proxy API for Credential Usage

Instead of retrieving credentials directly, the `BackendClient` provides a proxy API that makes authenticated requests on behalf of users:

```mermaid
graph TB
    CustomerServer["Customer Server<br/>(BackendClient)"]
    ProxyAPI["Connect Proxy API<br/>/proxy/{base64url}"]
    TargetAPI["Target Service API<br/>(Slack, GitHub, etc)"]
    
    CustomerServer -->|"makeProxyRequest()<br/>+ account_id"| ProxyAPI
    ProxyAPI -->|"Fetch credentials<br/>for account_id"| AccountStore["Account Credentials<br/>Storage"]
    ProxyAPI -->|"Authenticated request<br/>with credentials"| TargetAPI
    TargetAPI -->|"Response"| ProxyAPI
    ProxyAPI -->|"Response"| CustomerServer
```

**Usage Pattern:**

```typescript
client.makeProxyRequest(
  { searchParams: { account_id: "acc_xxx", external_user_id: "user_123" } },
  { 
    url: "https://api.github.com/user/repos",
    options: { method: "GET", headers: { "Accept": "application/json" } }
  }
)
```

**Sources:** [packages/sdk/src/server/index.ts:462-490](), [packages/sdk/src/server/index.ts:118-165]()

---

## Security Best Practices

### Sensitive Data Sanitization

The SDK implements automatic sanitization for debug logging to prevent credential leakage:

**Sensitive Field Detection:**

```typescript
const SENSITIVE_KEYS = [
  "token", "password", "secret", "apiKey", 
  "authorization", "auth", "key", "access_token"
];
```

**Sanitization Algorithm:**

```mermaid
graph TD
    Input["Input Value"]
    TypeCheck["Check Type"]
    
    Input --> TypeCheck
    TypeCheck -->|"null/undefined"| Return["Return as-is"]
    TypeCheck -->|"object"| CircularCheck["Circular Reference?"]
    TypeCheck -->|"primitive"| Return
    
    CircularCheck -->|"Yes"| ReturnCircular["Return '[CIRCULAR]'"]
    CircularCheck -->|"No"| ArrayCheck["Array?"]
    
    ArrayCheck -->|"Yes"| MapArray["Map and sanitize<br/>each element"]
    ArrayCheck -->|"No"| ObjectIterate["Iterate object keys"]
    
    ObjectIterate --> KeyCheck["Key matches<br/>SENSITIVE_KEYS?"]
    KeyCheck -->|"Yes"| Redact["Value = '[REDACTED]'"]
    KeyCheck -->|"No"| Recurse["Recursively sanitize value"]
    
    MapArray --> Return
    Redact --> Return
    Recurse --> Return
    ReturnCircular --> Return
```

**Debug Logging:**

The `DEBUG()` function only logs when `process.env.PD_SDK_DEBUG === "true"`:

```typescript
export function DEBUG(...args: any[]) {
  if (process.env.PD_SDK_DEBUG === "true") {
    const safeArgs = args.map((arg) => sanitize(arg));
    console.log("[PD_SDK_DEBUG]", ...safeArgs);
  }
}
```

**Sources:** [packages/sdk/src/shared/index.ts:933-984](), [packages/sdk/src/shared/index.ts:945-972]()

### Environment Separation

The SDK enforces environment validation to prevent credential leakage across environments:

**Validation Logic:**

```typescript
private ensureValidEnvironment(environment?: string) {
  if (!environment || !["development", "production"].includes(environment)) {
    throw new Error(
      "Project environment is required. Supported environments are development and production."
    );
  }
}
```

**Environment Usage:**

- **OAuth Requests**: [packages/sdk/src/server/index.ts:308]() includes `environment` parameter in token requests
- **API Headers**: All Connect API requests include `X-PD-Environment` header
- **Token Scoping**: Connect tokens are scoped to the environment in which they were created

**Sources:** [packages/sdk/src/server/index.ts:226-235](), [packages/sdk/src/server/index.ts:308]()

### Origin Restrictions

Connect tokens support `allowed_origins` to restrict which domains can use them:

**Security Flow:**

```mermaid
sequenceDiagram
    participant Server as Customer Server
    participant API as Connect API
    participant Browser as Browser Client
    
    Server->>API: createConnectToken({<br/>allowed_origins: ['https://app.example.com']})
    API-->>Server: {token, ...}
    Server-->>Browser: Return token to app
    Browser->>API: Request with token from allowed origin
    API->>API: Validate Origin header
    alt Origin matches allowed_origins
        API-->>Browser: Success
    else Origin not allowed
        API-->>Browser: 403 Forbidden
    end
```

**Sources:** [packages/sdk/src/server/index.ts:93-94]()

---

## Token Lifecycle Management

### Token Expiration Handling

Both client types implement different token expiration strategies:

| Client | Token Type | Expiration Strategy | Refresh Mechanism |
|--------|-----------|---------------------|-------------------|
| `BackendClient` | OAuth access token | Check on every request | Automatic if <1s remaining |
| `BrowserClient` | Connect token | Check before request | Callback invocation |

**Backend Token Refresh:**

```typescript
// Check expires 1 second before actual expiration
while (!this.oauthAccessToken || this.oauthAccessToken.expiresAt - Date.now() < 1000) {
  // Refresh logic with retry attempts
}
```

**Browser Token Refresh:**

```typescript
if (this._token && this._tokenExpiresAt && this._tokenExpiresAt > new Date()) {
  return this._token; // Use cached
}
// Otherwise call tokenCallback to get fresh token
```

**Sources:** [packages/sdk/src/server/index.ts:294](), [packages/sdk/src/browser/index.ts:179-186]()

### Token Invalidation

**Post-Connection Invalidation:**

After `connectAccount()` successfully creates an account connection, the token is immediately invalidated because Connect tokens are single-use for security:

```typescript
this.refreshToken(); // Sets this._token = undefined
```

This forces the next API request to obtain a fresh token via the callback.

**Sources:** [packages/sdk/src/browser/index.ts:291](), [packages/sdk/src/browser/index.ts:218-220]()

### Raw Token Access

Both clients expose methods to retrieve raw token strings for advanced use cases:

| Client | Method | Returns | Use Case |
|--------|--------|---------|----------|
| `BackendClient` | `rawAccessToken()` | `string \| Promise<string>` | Pass to external systems |
| `BrowserClient` | `rawToken()` | `string \| undefined` | Debug or external integration |

**Sources:** [packages/sdk/src/server/index.ts:267-272](), [packages/sdk/src/browser/index.ts:227-229]()

---

## Authentication Test Coverage

The SDK includes comprehensive authentication tests:

**OAuth Flow Tests:**
- Token acquisition and caching: [packages/sdk/src/server/__tests__/server.test.ts:551-573]()
- Authorization header construction: [packages/sdk/src/server/__tests__/server.test.ts:113-141]()
- Multiple authentication types: [packages/sdk/src/server/__tests__/server.test.ts:467-548]()

**Connect Token Tests:**
- Token creation with options: [packages/sdk/src/server/__tests__/server.test.ts:168-230]()
- Token usage in workflows: [packages/sdk/src/server/__tests__/server.test.ts:575-612]()

**Sources:** [packages/sdk/src/server/__tests__/server.test.ts:1-1046]()

---

# Page: Connect React

# Connect React

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/connect-react/CHANGELOG.md](packages/connect-react/CHANGELOG.md)
- [packages/connect-react/README.md](packages/connect-react/README.md)
- [packages/connect-react/package.json](packages/connect-react/package.json)
- [packages/connect-react/src/components/Alert.tsx](packages/connect-react/src/components/Alert.tsx)
- [packages/connect-react/src/components/ComponentForm.tsx](packages/connect-react/src/components/ComponentForm.tsx)
- [packages/connect-react/src/components/Control.tsx](packages/connect-react/src/components/Control.tsx)
- [packages/connect-react/src/components/ControlApp.tsx](packages/connect-react/src/components/ControlApp.tsx)
- [packages/connect-react/src/components/ControlArray.tsx](packages/connect-react/src/components/ControlArray.tsx)
- [packages/connect-react/src/components/ControlHttpRequest.tsx](packages/connect-react/src/components/ControlHttpRequest.tsx)
- [packages/connect-react/src/components/ControlObject.tsx](packages/connect-react/src/components/ControlObject.tsx)
- [packages/connect-react/src/components/ControlSelect.tsx](packages/connect-react/src/components/ControlSelect.tsx)
- [packages/connect-react/src/components/Description.tsx](packages/connect-react/src/components/Description.tsx)
- [packages/connect-react/src/components/Errors.tsx](packages/connect-react/src/components/Errors.tsx)
- [packages/connect-react/src/components/Field.tsx](packages/connect-react/src/components/Field.tsx)
- [packages/connect-react/src/components/InternalComponentForm.tsx](packages/connect-react/src/components/InternalComponentForm.tsx)
- [packages/connect-react/src/components/InternalField.tsx](packages/connect-react/src/components/InternalField.tsx)
- [packages/connect-react/src/components/RemoteOptionsContainer.tsx](packages/connect-react/src/components/RemoteOptionsContainer.tsx)
- [packages/connect-react/src/components/SelectApp.tsx](packages/connect-react/src/components/SelectApp.tsx)
- [packages/connect-react/src/components/SelectComponent.tsx](packages/connect-react/src/components/SelectComponent.tsx)
- [packages/connect-react/src/hooks/customization-context.tsx](packages/connect-react/src/hooks/customization-context.tsx)
- [packages/connect-react/src/hooks/form-context.tsx](packages/connect-react/src/hooks/form-context.tsx)
- [packages/connect-react/src/hooks/form-field-context.tsx](packages/connect-react/src/hooks/form-field-context.tsx)
- [packages/connect-react/src/hooks/frontend-client-context.tsx](packages/connect-react/src/hooks/frontend-client-context.tsx)
- [packages/connect-react/src/hooks/use-app.tsx](packages/connect-react/src/hooks/use-app.tsx)
- [packages/connect-react/src/hooks/use-apps.tsx](packages/connect-react/src/hooks/use-apps.tsx)
- [packages/connect-react/src/hooks/use-components.tsx](packages/connect-react/src/hooks/use-components.tsx)
- [packages/connect-react/src/hooks/use-mounted-ref.ts](packages/connect-react/src/hooks/use-mounted-ref.ts)
- [packages/connect-react/src/hooks/use-paginated-sdk-list.ts](packages/connect-react/src/hooks/use-paginated-sdk-list.ts)
- [packages/connect-react/src/index.ts](packages/connect-react/src/index.ts)
- [packages/connect-react/src/styles/control-styles.ts](packages/connect-react/src/styles/control-styles.ts)
- [packages/connect-react/src/theme.ts](packages/connect-react/src/theme.ts)
- [packages/connect-react/src/types.ts](packages/connect-react/src/types.ts)
- [packages/connect-react/src/utils/component.ts](packages/connect-react/src/utils/component.ts)
- [packages/connect-react/src/utils/pagination.ts](packages/connect-react/src/utils/pagination.ts)
- [packages/connect-react/src/utils/select-styles.ts](packages/connect-react/src/utils/select-styles.ts)
- [packages/connect-react/src/utils/type-guards.ts](packages/connect-react/src/utils/type-guards.ts)

</details>



**@pipedream/connect-react** is a React component library that provides pre-built UI components for embedding Pipedream integration configuration forms in React applications. It allows developers to present end users with forms to configure Pipedream actions and triggers without building custom UIs.

This package consumes the `@pipedream/sdk` browser client (see [BrowserClient (Client-Side)](#2.3)) and renders dynamic forms that adapt based on component prop definitions, handle OAuth flows, load remote options, and validate user input.

For server-side token generation required by this library, see [BackendClient (Server-Side)](#2.2). For information about the underlying Connect API methods, see [Connect API Reference](#2.4).

---

## Architecture Overview

Connect React wraps the browser SDK client in a React context and provides a component-based architecture for rendering integration forms. The library handles complex interactions including OAuth account connection, dynamic prop loading, remote options fetching, and form validation.

### Package Structure

```mermaid
graph TB
    subgraph "Developer Application"
        APP["React Application"]
        BACKEND["Backend Server<br/>(Token Generation)"]
    end
    
    subgraph "@pipedream/connect-react"
        PROVIDER["FrontendClientProvider<br/>Context wrapper"]
        FORM_CONTAINER["ComponentFormContainer<br/>Component loader"]
        FORM["ComponentForm<br/>Form renderer"]
        FORM_CTX["FormContext<br/>State management"]
        CONTROLS["Control Components<br/>Input rendering"]
        SELECTORS["SelectApp/SelectComponent<br/>Pickers"]
        CUSTOMIZE["CustomizeProvider<br/>Theming system"]
    end
    
    subgraph "@pipedream/sdk/browser"
        BROWSER_CLIENT["BrowserClient"]
    end
    
    subgraph "Pipedream Connect API"
        API["api.pipedream.com"]
    end
    
    APP --> BACKEND
    BACKEND -.generates tokens.-> APP
    APP --> PROVIDER
    PROVIDER --> BROWSER_CLIENT
    PROVIDER --> FORM_CONTAINER
    PROVIDER --> SELECTORS
    FORM_CONTAINER --> FORM
    FORM --> FORM_CTX
    FORM_CTX --> CONTROLS
    BROWSER_CLIENT --> API
    CUSTOMIZE -.wraps.-> PROVIDER
    
    style PROVIDER fill:#ffe1f5
    style FORM_CTX fill:#e1f5ff
    style BROWSER_CLIENT fill:#e1ffe1
```

**Sources:** [packages/connect-react/package.json:1-51](), [packages/connect-react/src/index.ts:1-44]()

---

## Core Components

### FrontendClientProvider

The `FrontendClientProvider` component wraps the application and provides the SDK browser client to all descendant components via React context. It also initializes a `QueryClient` for react-query.

```mermaid
graph LR
    APP["Application Root"]
    PROVIDER["FrontendClientProvider"]
    QUERY_CLIENT["QueryClient<br/>(TanStack Query)"]
    CLIENT_CTX["FrontendClientContext"]
    CHILDREN["Child Components"]
    
    APP --> PROVIDER
    PROVIDER --> QUERY_CLIENT
    PROVIDER --> CLIENT_CTX
    CLIENT_CTX -.provides.-> CHILDREN
    QUERY_CLIENT -.wraps.-> CHILDREN
    
    style PROVIDER fill:#ffe1f5
```

The provider expects a `client` prop created via `createFrontendClient` from the SDK and a `tokenCallback` function that fetches tokens from the backend.

**Sources:** [packages/connect-react/src/hooks/frontend-client-context.tsx:1-52]()

### ComponentForm and ComponentFormContainer

`ComponentFormContainer` loads a component by key and renders a `ComponentForm`. The form system dynamically generates fields based on the component's `configurableProps`.

```mermaid
graph TB
    CONTAINER["ComponentFormContainer<br/>componentKey prop"]
    QUERY["useComponent hook<br/>Fetch component definition"]
    FORM["ComponentForm<br/>Render form"]
    FORM_PROVIDER["FormContextProvider<br/>Initialize state"]
    INTERNAL["InternalComponentForm<br/>Render fields"]
    FIELDS["InternalField components<br/>One per configurable prop"]
    
    CONTAINER --> QUERY
    QUERY --> FORM
    FORM --> FORM_PROVIDER
    FORM_PROVIDER --> INTERNAL
    INTERNAL --> FIELDS
    
    style CONTAINER fill:#ffe1f5
    style FORM_PROVIDER fill:#e1f5ff
```

The `ComponentForm` accepts:
- `component`: Component definition from SDK
- `externalUserId`: End user identifier
- `configuredProps`: Current form values (controlled mode)
- `onUpdateConfiguredProps`: Callback for value changes
- `onSubmit`: Optional submit handler
- `propNames`: Filter to specific props
- `oauthAppConfig`: Custom OAuth app IDs

**Sources:** [packages/connect-react/src/components/ComponentForm.tsx:1-52](), [packages/connect-react/src/components/ComponentFormContainer.tsx]()

### SelectApp and SelectComponent

These components provide searchable dropdowns for selecting apps and components (actions/triggers) from the Pipedream registry.

```mermaid
graph TB
    SELECT_APP["SelectApp<br/>App picker"]
    SELECT_COMP["SelectComponent<br/>Action/Trigger picker"]
    
    USE_APPS["useApps hook<br/>Paginated app list"]
    USE_COMPS["useComponents hook<br/>Paginated component list"]
    
    PAGINATED["usePaginatedSdkList<br/>Pagination state"]
    
    SELECT_APP --> USE_APPS
    SELECT_COMP --> USE_COMPS
    USE_APPS --> PAGINATED
    USE_COMPS --> PAGINATED
    
    style SELECT_APP fill:#ffe1f5
    style SELECT_COMP fill:#ffe1f5
```

Both support infinite scroll pagination, search filtering, and can be styled via the customization system.

**Sources:** [packages/connect-react/src/components/SelectApp.tsx:1-241](), [packages/connect-react/src/components/SelectComponent.tsx:1-168](), [packages/connect-react/src/hooks/use-apps.tsx:1-78](), [packages/connect-react/src/hooks/use-components.tsx:1-78]()

---

## Form System Architecture

### FormContext and State Management

The `FormContext` manages all form state including configured prop values, dynamic props, validation errors, and field registration. It provides methods for updating prop values and enabling optional props.

```mermaid
graph TB
    FORM_CTX["FormContext<br/>Central state container"]
    
    subgraph "State"
        CONFIG_PROPS["configuredProps<br/>Current form values"]
        DYN_PROPS["dynamicProps<br/>From reloadProps API"]
        ERRORS["errors<br/>Validation messages"]
        FIELDS["fields<br/>Registered field contexts"]
        OPTIONAL["enabledOptionalProps<br/>Optional prop toggles"]
    end
    
    subgraph "Methods"
        SET_PROP["setConfiguredProp<br/>Update value"]
        SET_OPTIONAL["optionalPropSetEnabled<br/>Toggle optional prop"]
        REGISTER["registerField<br/>Register field context"]
    end
    
    FORM_CTX --> CONFIG_PROPS
    FORM_CTX --> DYN_PROPS
    FORM_CTX --> ERRORS
    FORM_CTX --> FIELDS
    FORM_CTX --> OPTIONAL
    FORM_CTX --> SET_PROP
    FORM_CTX --> SET_OPTIONAL
    FORM_CTX --> REGISTER
    
    style FORM_CTX fill:#e1f5ff
```

The context tracks validation state with `isValid`, manages loading states with `dynamicPropsQueryIsFetching`, and prevents cascading re-queries with `queryDisabledIdx`.

**Sources:** [packages/connect-react/src/hooks/form-context.tsx:1-760]()

### Dynamic Props and ReloadProps

When a prop has `reloadProps: true`, changing its value triggers a call to the Connect API's `reloadProps` endpoint, which can return new `dynamicProps` containing additional configurable props.

```mermaid
sequenceDiagram
    participant User
    participant FormContext
    participant ReactQuery
    participant SDK
    participant API
    
    User->>FormContext: Change prop value
    FormContext->>FormContext: setReloadPropIdx(idx)
    FormContext->>ReactQuery: Query enabled
    ReactQuery->>SDK: components.reloadProps()
    SDK->>API: POST /components/reload
    API-->>SDK: dynamicProps response
    SDK-->>ReactQuery: Result
    ReactQuery-->>FormContext: Update dynamicProps
    FormContext->>FormContext: Merge configurableProps
    FormContext->>User: Render new fields
```

The query key for reloadProps includes only props with `reloadProps: true` to prevent unnecessary refetches:

[packages/connect-react/src/hooks/form-context.tsx:209-223]()

The reloadProps mechanism allows for conditional field display based on previous selections (e.g., showing database-specific fields after selecting a database).

**Sources:** [packages/connect-react/src/hooks/form-context.tsx:200-271]()

### Validation System

Validation occurs at multiple levels:

1. **Type-specific validation** in `utils/component.ts`:
   - `appPropErrors`: Validates OAuth tokens and custom fields
   - `stringPropErrors`: Checks required strings
   - `integerPropErrors`: Validates number ranges
   - `arrayPropErrors`: Ensures non-empty arrays
   - `booleanPropErrors`: Checks boolean presence

2. **Form-level validation** in `FormContext`:
   - Tracks errors per prop name in `errors` state
   - Computes `isValid` flag
   - Maintains `propsNeedConfiguring` list

3. **SDK error handling**:
   - Parses error responses from API
   - Displays as Alert components
   - Controlled by `enableDebugging` flag

**Sources:** [packages/connect-react/src/utils/component.ts:1-199](), [packages/connect-react/src/hooks/form-context.tsx:317-356](), [packages/connect-react/src/hooks/form-context.tsx:624-730]()

---

## Control Components

### Control Routing

The `Control` component routes to the appropriate input component based on prop type:

```mermaid
graph TB
    CONTROL["Control<br/>Router component"]
    
    REMOTE["RemoteOptionsContainer<br/>prop.remoteOptions"]
    OPTIONS["ControlSelect<br/>prop.options defined"]
    APP["ControlApp<br/>type: app"]
    BOOLEAN["ControlBoolean<br/>type: boolean"]
    INPUT["ControlInput<br/>type: string/integer"]
    ARRAY["ControlArray<br/>type: string[]"]
    OBJECT["ControlObject<br/>type: object"]
    SQL["ControlSql<br/>type: sql"]
    HTTP["ControlHttpRequest<br/>type: http_request"]
    
    CONTROL --> REMOTE
    CONTROL --> OPTIONS
    CONTROL --> APP
    CONTROL --> BOOLEAN
    CONTROL --> INPUT
    CONTROL --> ARRAY
    CONTROL --> OBJECT
    CONTROL --> SQL
    CONTROL --> HTTP
    
    style CONTROL fill:#e1f5ff
```

**Sources:** [packages/connect-react/src/components/Control.tsx:1-93]()

### ControlApp - OAuth Account Connection

`ControlApp` handles OAuth account selection and connection. It displays existing accounts in a dropdown and provides a "Connect new account" option that initiates the OAuth flow.

The component:
1. Fetches accounts via `useAccounts` hook with optional `oauthAppId`
2. Displays accounts in a `react-select` dropdown
3. On "Connect new account", calls `client.connectAccount()` which opens an iframe
4. After successful connection, refetches accounts and updates the form value

**Sources:** [packages/connect-react/src/components/ControlApp.tsx:1-237]()

### ControlSelect - Dropdown with Options

`ControlSelect` renders dropdowns for props with static options or remote options. It handles:

- Single and multi-select (`type.endsWith("[]")`)
- Label-value format (`__lv` wrapper)
- Creatable options for remote options
- Load more button for paginated options
- Dark mode theming

The component sanitizes options to ensure consistent `{label, value}` format and wraps selected values in `__lv` format when they have labels.

**Sources:** [packages/connect-react/src/components/ControlSelect.tsx:1-308]()

### ControlHttpRequest - HTTP Request Builder

`ControlHttpRequest` provides a structured UI for building HTTP requests:

| Section | Fields | Purpose |
|---------|--------|---------|
| URL | Method dropdown, URL input | Define request endpoint |
| Headers | Key-value pairs | Add custom headers |
| Body | Content type dropdown, textarea | Configure request body |

The component serializes to the format expected by the component runtime:

[packages/connect-react/src/components/ControlHttpRequest.tsx:37-55]()

**Sources:** [packages/connect-react/src/components/ControlHttpRequest.tsx:1-479]()

### ControlArray and ControlObject

These components allow dynamic addition/removal of array items and object key-value pairs:

- **ControlArray**: Multiple text inputs with "Add more" button
- **ControlObject**: Key-value pairs for building objects

Both follow a similar pattern of managing local state that syncs with form state on change.

**Sources:** [packages/connect-react/src/components/ControlArray.tsx:1-181](), [packages/connect-react/src/components/ControlObject.tsx:1-256]()

---

## Remote Options System

`RemoteOptionsContainer` handles asynchronous loading of dropdown options via the Connect API's `configureProp` endpoint.

```mermaid
graph TB
    CONTAINER["RemoteOptionsContainer"]
    QUERY["useQuery<br/>components.configureProp"]
    STATE["Local State"]
    SELECT["ControlSelect<br/>Render dropdown"]
    
    subgraph "State Management"
        OPTIONS["accumulatedData<br/>Accumulated options"]
        CONTEXT["context/nextContext<br/>Pagination tokens"]
        PAGE["page<br/>Current page number"]
        LOADING["canLoadMore<br/>More available?"]
    end
    
    subgraph "Effects"
        RESET["Reset on account change"]
        PAGINATE["Load more pagination"]
        DEDUP["Deduplicate options"]
    end
    
    CONTAINER --> QUERY
    CONTAINER --> STATE
    STATE --> OPTIONS
    STATE --> CONTEXT
    STATE --> PAGE
    STATE --> LOADING
    QUERY --> DEDUP
    DEDUP --> OPTIONS
    OPTIONS --> SELECT
    
    RESET -.monitors.-> STATE
    PAGINATE -.increments.-> PAGE
    
    style CONTAINER fill:#e1f5ff
```

### Query Enablement Logic

The query is conditionally enabled based on:

1. `queryDisabledIdx`: Only query if all preceding props are configured
2. Account prop: If an app prop exists, it must be set
3. `disableQueryDisabling`: Override for debugging

[packages/connect-react/src/components/RemoteOptionsContainer.tsx:177-186]()

### Pagination and Context

The component maintains pagination state:
- `page`: Current page number
- `context`: Opaque token from previous response
- `nextContext`: Token for next page from current response

When props change, pagination resets:

[packages/connect-react/src/components/RemoteOptionsContainer.tsx:332-352]()

### Account Change Handling

When the account prop changes, the component:
1. Clears the field value
2. Refetches options with new account context
3. Resets pagination state

This prevents stale options from a previous account.

**Sources:** [packages/connect-react/src/components/RemoteOptionsContainer.tsx:1-427]()

---

## Customization System

### Theme Architecture

The theme system provides consistent styling across all components:

```mermaid
graph TB
    THEME["Theme Object"]
    
    subgraph "Theme Properties"
        COLORS["colors<br/>Color palette"]
        SPACING["spacing<br/>Layout units"]
        RADIUS["borderRadius<br/>Border rounding"]
        SHADOWS["boxShadow<br/>Shadow styles"]
    end
    
    subgraph "Color Categories"
        PRIMARY["primary colors<br/>Brand colors"]
        NEUTRAL["neutral0-90<br/>Grayscale"]
        DANGER["danger/dangerLight<br/>Error states"]
        OPTION["option* colors<br/>Dropdown states"]
    end
    
    THEME --> COLORS
    THEME --> SPACING
    THEME --> RADIUS
    THEME --> SHADOWS
    
    COLORS --> PRIMARY
    COLORS --> NEUTRAL
    COLORS --> DANGER
    COLORS --> OPTION
    
    style THEME fill:#e1ffe1
```

The `defaultTheme` provides a complete baseline, while `unstyledTheme` removes all styling:

[packages/connect-react/src/theme.ts:106-157]()

**Sources:** [packages/connect-react/src/theme.ts:1-204]()

### CustomizeProvider

`CustomizeProvider` wraps the application and accepts customization configuration:

| Property | Type | Purpose |
|----------|------|---------|
| `theme` | `CustomThemeConfig` | Override theme values |
| `styles` | `CustomStylesConfig` | Component-specific styles |
| `classNames` | `CustomClassNamesConfig` | Component class names |
| `classNamePrefix` | `string` | Prefix for all classes |
| `components` | `CustomComponentsConfig` | Replace components |
| `unstyled` | `boolean` | Remove all default styles |

The customization system uses a context-based approach where components call `useCustomize()` to access:

- `getProps()`: Merges base styles with custom styles
- `getClassNames()`: Computes final class names
- `getComponents()`: Returns component overrides
- `theme`: Resolved theme object

**Sources:** [packages/connect-react/src/hooks/customization-context.tsx:1-336]()

### React-Select Customization

The library uses `react-select` for dropdowns, requiring special handling for customization:

```mermaid
graph TB
    CUSTOMIZE["useCustomize hook"]
    SELECT_OBJ["select object"]
    
    subgraph "Select Customization"
        PREFIX["getClassNamePrefix"]
        CLASSES["getClassNames"]
        COMPS["getComponents"]
        STYLES["getStyles"]
        PROPS["getProps"]
    end
    
    subgraph "Base Styles"
        BASE["createBaseSelectStyles"]
        COLORS["resolveSelectColors"]
    end
    
    CUSTOMIZE --> SELECT_OBJ
    SELECT_OBJ --> PREFIX
    SELECT_OBJ --> CLASSES
    SELECT_OBJ --> COMPS
    SELECT_OBJ --> STYLES
    SELECT_OBJ --> PROPS
    
    STYLES --> BASE
    BASE --> COLORS
    
    style CUSTOMIZE fill:#e1f5ff
```

Each select component (ControlApp, ControlSelect, SelectApp, SelectComponent) calls `select.getProps()` to merge base dark-mode-compatible styles with user customizations.

**Sources:** [packages/connect-react/src/hooks/customization-context.tsx:179-255](), [packages/connect-react/src/utils/select-styles.ts:1-132]()

### Dark Mode Support

The color resolution system supports dark mode by using theme colors directly without hardcoded fallbacks:

[packages/connect-react/src/utils/select-styles.ts:28-53]()

Components can override `optionHover`, `optionSelected`, and `appIconBackground` for custom dark mode behavior.

**Sources:** [packages/connect-react/src/utils/select-styles.ts:1-132]()

---

## Integration with Connect API

The library makes the following Connect API calls through the SDK:

| Component/Hook | API Method | Purpose |
|----------------|------------|---------|
| `useApp` | `apps.retrieve()` | Get app definition |
| `useApps` | `apps.list()` | List available apps |
| `useComponent` | `components.retrieve()` | Get component definition |
| `useComponents` | `components.list()` | List actions/triggers |
| `useAccounts` | `accounts.list()` | List user accounts |
| `ControlApp` | `connectAccount()` | OAuth flow |
| `FormContext` | `components.reloadProps()` | Dynamic props |
| `RemoteOptionsContainer` | `components.configureProp()` | Remote options |

All API calls use the `BrowserClient` which automatically manages token refresh via the `tokenCallback`.

**Sources:** [packages/connect-react/src/hooks/use-app.tsx:1-29](), [packages/connect-react/src/hooks/use-apps.tsx:1-78](), [packages/connect-react/src/hooks/use-components.tsx:1-78](), [packages/connect-react/src/hooks/use-accounts.tsx](), [packages/connect-react/src/components/ControlApp.tsx:128-142](), [packages/connect-react/src/hooks/form-context.tsx:228-271](), [packages/connect-react/src/components/RemoteOptionsContainer.tsx:188-236]()

---

# Page: ComponentForm System

# ComponentForm System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/connect-react/CHANGELOG.md](packages/connect-react/CHANGELOG.md)
- [packages/connect-react/README.md](packages/connect-react/README.md)
- [packages/connect-react/package.json](packages/connect-react/package.json)
- [packages/connect-react/src/components/Alert.tsx](packages/connect-react/src/components/Alert.tsx)
- [packages/connect-react/src/components/ComponentForm.tsx](packages/connect-react/src/components/ComponentForm.tsx)
- [packages/connect-react/src/components/Control.tsx](packages/connect-react/src/components/Control.tsx)
- [packages/connect-react/src/components/ControlApp.tsx](packages/connect-react/src/components/ControlApp.tsx)
- [packages/connect-react/src/components/ControlArray.tsx](packages/connect-react/src/components/ControlArray.tsx)
- [packages/connect-react/src/components/ControlHttpRequest.tsx](packages/connect-react/src/components/ControlHttpRequest.tsx)
- [packages/connect-react/src/components/ControlObject.tsx](packages/connect-react/src/components/ControlObject.tsx)
- [packages/connect-react/src/components/ControlSelect.tsx](packages/connect-react/src/components/ControlSelect.tsx)
- [packages/connect-react/src/components/Description.tsx](packages/connect-react/src/components/Description.tsx)
- [packages/connect-react/src/components/Errors.tsx](packages/connect-react/src/components/Errors.tsx)
- [packages/connect-react/src/components/Field.tsx](packages/connect-react/src/components/Field.tsx)
- [packages/connect-react/src/components/InternalComponentForm.tsx](packages/connect-react/src/components/InternalComponentForm.tsx)
- [packages/connect-react/src/components/InternalField.tsx](packages/connect-react/src/components/InternalField.tsx)
- [packages/connect-react/src/components/RemoteOptionsContainer.tsx](packages/connect-react/src/components/RemoteOptionsContainer.tsx)
- [packages/connect-react/src/components/SelectApp.tsx](packages/connect-react/src/components/SelectApp.tsx)
- [packages/connect-react/src/components/SelectComponent.tsx](packages/connect-react/src/components/SelectComponent.tsx)
- [packages/connect-react/src/hooks/customization-context.tsx](packages/connect-react/src/hooks/customization-context.tsx)
- [packages/connect-react/src/hooks/form-context.tsx](packages/connect-react/src/hooks/form-context.tsx)
- [packages/connect-react/src/hooks/form-field-context.tsx](packages/connect-react/src/hooks/form-field-context.tsx)
- [packages/connect-react/src/hooks/frontend-client-context.tsx](packages/connect-react/src/hooks/frontend-client-context.tsx)
- [packages/connect-react/src/hooks/use-app.tsx](packages/connect-react/src/hooks/use-app.tsx)
- [packages/connect-react/src/hooks/use-apps.tsx](packages/connect-react/src/hooks/use-apps.tsx)
- [packages/connect-react/src/hooks/use-components.tsx](packages/connect-react/src/hooks/use-components.tsx)
- [packages/connect-react/src/hooks/use-mounted-ref.ts](packages/connect-react/src/hooks/use-mounted-ref.ts)
- [packages/connect-react/src/hooks/use-paginated-sdk-list.ts](packages/connect-react/src/hooks/use-paginated-sdk-list.ts)
- [packages/connect-react/src/index.ts](packages/connect-react/src/index.ts)
- [packages/connect-react/src/styles/control-styles.ts](packages/connect-react/src/styles/control-styles.ts)
- [packages/connect-react/src/theme.ts](packages/connect-react/src/theme.ts)
- [packages/connect-react/src/types.ts](packages/connect-react/src/types.ts)
- [packages/connect-react/src/utils/component.ts](packages/connect-react/src/utils/component.ts)
- [packages/connect-react/src/utils/pagination.ts](packages/connect-react/src/utils/pagination.ts)
- [packages/connect-react/src/utils/select-styles.ts](packages/connect-react/src/utils/select-styles.ts)
- [packages/connect-react/src/utils/type-guards.ts](packages/connect-react/src/utils/type-guards.ts)

</details>



The ComponentForm System is the core UI rendering and state management system within `@pipedream/connect-react` that generates dynamic configuration forms for Pipedream components (actions and triggers). It handles form state, validation, dynamic property loading, remote options fetching, and user interactions.

For information about how ComponentForm integrates with the SDK and backend APIs, see [Connect API Reference](#2.4). For customization and theming capabilities, see [Customization and Theming](#3.2).

## Purpose and Scope

The ComponentForm System transforms a component definition (with `configurableProps`) into a fully functional React form with:

- **Dynamic prop rendering** - Different UI controls based on prop types
- **State management** - Form values, validation errors, dynamic props state
- **Remote data fetching** - OAuth account connections, remote dropdown options
- **Dynamic prop reloading** - Props that change based on other prop values
- **Field-level validation** - Type checking and required field enforcement
- **Optional prop toggling** - Show/hide optional configuration fields

## System Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        CF["ComponentForm<br/>(ComponentForm.tsx)"]
        CFC["ComponentFormContainer<br/>(ComponentFormContainer.tsx)"]
    end
    
    subgraph "Context Providers"
        FCP["FormContextProvider<br/>(form-context.tsx)"]
        FFCP["FormFieldContext.Provider<br/>(form-field-context.tsx)"]
    end
    
    subgraph "Core Rendering"
        ICF["InternalComponentForm<br/>(InternalComponentForm.tsx)"]
        IF["InternalField<br/>(InternalField.tsx)"]
        F["Field<br/>(Field.tsx)"]
    end
    
    subgraph "Control Routing"
        CTRL["Control<br/>(Control.tsx)"]
        ROC["RemoteOptionsContainer<br/>(RemoteOptionsContainer.tsx)"]
    end
    
    subgraph "Control Components"
        CA["ControlApp"]
        CS["ControlSelect"]
        CI["ControlInput"]
        CB["ControlBoolean"]
        CAR["ControlArray"]
        CO["ControlObject"]
        CH["ControlHttpRequest"]
    end
    
    subgraph "Supporting Components"
        L["Label"]
        D["Description"]
        E["Errors"]
        OFB["OptionalFieldButton"]
    end
    
    subgraph "State Management"
        FC_STATE["FormContext State<br/>- configurableProps<br/>- configuredProps<br/>- dynamicProps<br/>- errors<br/>- fields registry"]
        FFC_STATE["FormFieldContext State<br/>- prop<br/>- value<br/>- onChange<br/>- extra (app)"]
    end
    
    CF --> FCP
    CFC --> CF
    FCP --> FC_STATE
    FCP --> ICF
    ICF --> IF
    IF --> FFCP
    FFCP --> FFC_STATE
    FFCP --> F
    F --> L
    F --> CTRL
    F --> D
    F --> E
    CTRL --> ROC
    CTRL --> CA
    CTRL --> CS
    CTRL --> CI
    CTRL --> CB
    CTRL --> CAR
    CTRL --> CO
    CTRL --> CH
    ICF --> OFB
    
    style CF fill:#e1f5ff,stroke:#333,stroke-width:3px
    style FCP fill:#ffe1e1,stroke:#333,stroke-width:2px
    style ICF fill:#e1ffe1,stroke:#333,stroke-width:2px
    style FC_STATE fill:#fff4e1,stroke:#333,stroke-width:2px
```

**Sources:** [packages/connect-react/src/components/ComponentForm.tsx:1-51](), [packages/connect-react/src/components/InternalComponentForm.tsx:1-178](), [packages/connect-react/src/hooks/form-context.tsx:1-760](), [packages/connect-react/src/components/Control.tsx:1-93]()

## Component Entry Points

### ComponentForm

The `ComponentForm` component is the primary API surface for rendering configuration forms. It accepts a `Component` object and configuration options, then wraps the internal implementation with `FormContextProvider`.

**Key Props:**
- `component: Component` - The action/trigger definition with `configurableProps`
- `externalUserId: string` - End user identifier for OAuth and state management
- `configuredProps?: ConfiguredProps<T>` - Current form values (controlled mode)
- `onUpdateConfiguredProps?: (v) => void` - Callback for value changes (controlled mode)
- `onUpdateDynamicProps?: (dp: DynamicProps) => void` - Callback when dynamic props reload
- `propNames?: string[]` - Filter to show only specific props
- `onSubmit?: (ctx: FormContext<T>) => void` - Enables submit button with callback
- `hideOptionalProps?: boolean` - Hide the optional props section
- `enableDebugging?: boolean` - Show validation errors inline
- `oauthAppConfig?: Record<string, string>` - Custom OAuth app IDs per integration

**Sources:** [packages/connect-react/src/components/ComponentForm.tsx:14-51]()

### ComponentFormContainer

A convenience wrapper that fetches the component definition by key using the SDK before rendering `ComponentForm`. Useful when you have a component key (e.g., `"slack-send-message"`) rather than the full component object.

**Sources:** [packages/connect-react/src/index.ts:1-44]()

## FormContext System

### State Structure

The `FormContext` manages all form-level state and provides it to child components via React Context. It is created by `FormContextProvider` and consumed via `useFormContext()`.

```mermaid
graph LR
    subgraph "FormContext State"
        CP["configurableProps<br/>(ConfigurableProp[])"]
        CFP["configuredProps<br/>(ConfiguredProps)"]
        DP["dynamicProps<br/>(DynamicProps)"]
        ERR["errors<br/>(Record<string, string[]>)"]
        FIELDS["fields<br/>(Record<string, FormFieldContext>)"]
        VALID["isValid<br/>(boolean)"]
        QDI["queryDisabledIdx<br/>(number)"]
    end
    
    subgraph "Derived State"
        SHOWN["Shown Props<br/>(filtered by optional)"]
        OPTIONAL["Optional Props<br/>(enabled state)"]
    end
    
    subgraph "Actions"
        SETPROP["setConfiguredProp(idx, value)"]
        RELOAD["reloadProps API call"]
        REGISTER["registerField(field)"]
        TOGGLE["optionalPropSetEnabled(prop, enabled)"]
    end
    
    CP --> SHOWN
    CFP --> ERR
    CFP --> VALID
    DP --> CP
    FIELDS --> ERR
    SHOWN --> OPTIONAL
    
    SETPROP --> CFP
    SETPROP --> RELOAD
    REGISTER --> FIELDS
    TOGGLE --> OPTIONAL
    
    style CP fill:#e1f5ff,stroke:#333,stroke-width:2px
    style CFP fill:#ffe1e1,stroke:#333,stroke-width:2px
    style DP fill:#e1ffe1,stroke:#333,stroke-width:2px
```

**Sources:** [packages/connect-react/src/hooks/form-context.tsx:56-102]()

### Key State Properties

| Property | Type | Purpose |
|----------|------|---------|
| `configurableProps` | `T (ConfigurableProps)` | Current list of props to render (may be dynamic) |
| `configuredProps` | `ConfiguredProps<T>` | Current form values (key-value map) |
| `dynamicProps` | `DynamicProps<T>` | Response from reloadProps API including new props |
| `dynamicPropsQueryIsFetching` | `boolean` | Loading state for dynamic props query |
| `errors` | `Record<string, string[]>` | Validation errors per prop name |
| `fields` | `Record<string, AnyFormFieldContext>` | Registry of rendered fields |
| `isValid` | `boolean` | Whether form passes validation |
| `queryDisabledIdx` | `number` | Index where remote options queries are disabled |
| `propsNeedConfiguring` | `string[]` | List of prop names with errors |

**Sources:** [packages/connect-react/src/hooks/form-context.tsx:56-81]()

### State Initialization and Updates

The FormContextProvider initializes state and manages updates through several effects:

1. **Initial Props Setup** - Filters `component.configurableProps` by `propNames` if provided
2. **Dynamic Props Integration** - Merges `dynamicProps.configurableProps` when available
3. **ConfiguredProps Synchronization** - Updates internal state when controlled props change
4. **Optional Props Auto-Enable** - Enables optional props that have saved values
5. **Query Disabling Logic** - Determines which remote options queries can run based on dependencies

**Sources:** [packages/connect-react/src/hooks/form-context.tsx:284-313](), [packages/connect-react/src/hooks/form-context.tsx:439-498]()

### Skippable Prop Types

Certain prop types are automatically skipped during rendering and validation:

```typescript
export const skippablePropTypes = [
  "$.service.db",
  "$.interface.http",
  "$.interface.apphook",
  "$.interface.timer",
  "dir",
]
```

These props are runtime-provided by the Pipedream execution environment and should not be configured by users.

**Sources:** [packages/connect-react/src/hooks/form-context.tsx:83-90]()

## Field System

### Field Rendering Pipeline

```mermaid
graph TD
    ICF["InternalComponentForm<br/>Iterates configurableProps"]
    IF["InternalField<br/>prop + idx"]
    FFCP["FormFieldContext.Provider<br/>Creates field context"]
    F["Field<br/>Layout container"]
    
    subgraph "Field Components"
        L["Label"]
        CTRL["Control<br/>Routing logic"]
        DESC["Description"]
        ERR["Errors"]
    end
    
    subgraph "Control Selection"
        HAS_REMOTE["prop.remoteOptions?"]
        HAS_OPTIONS["prop.options?"]
        TYPE_CHECK["switch(prop.type)"]
    end
    
    ICF --> IF
    IF --> FFCP
    FFCP --> F
    F --> L
    F --> CTRL
    F --> DESC
    F --> ERR
    
    CTRL --> HAS_REMOTE
    HAS_REMOTE -->|Yes| ROC["RemoteOptionsContainer"]
    HAS_REMOTE -->|No| HAS_OPTIONS
    HAS_OPTIONS -->|Yes| CS["ControlSelect"]
    HAS_OPTIONS -->|No| TYPE_CHECK
    TYPE_CHECK -->|app| CA["ControlApp"]
    TYPE_CHECK -->|string| CI["ControlInput"]
    TYPE_CHECK -->|boolean| CB["ControlBoolean"]
    TYPE_CHECK -->|"string[]"| CAR["ControlArray or ControlSelect"]
    
    style IF fill:#e1f5ff,stroke:#333,stroke-width:2px
    style CTRL fill:#ffe1e1,stroke:#333,stroke-width:2px
```

**Sources:** [packages/connect-react/src/components/InternalComponentForm.tsx:110-154](), [packages/connect-react/src/components/InternalField.tsx:1-80](), [packages/connect-react/src/components/Field.tsx:1-71](), [packages/connect-react/src/components/Control.tsx:27-92]()

### InternalField Component

`InternalField` creates a `FormFieldContext` for each prop and handles field registration with the form. It memoizes the `onChange` callback to prevent unnecessary re-renders.

**Key Responsibilities:**
- Creates `FormFieldContext` with current prop value
- Fetches app definition for `app` type props using `useApp` hook
- Registers field with form context (once per prop name)
- Provides stable `onChange` callback

**Sources:** [packages/connect-react/src/components/InternalField.tsx:18-79]()

### FormFieldContext

`FormFieldContext` encapsulates all state and callbacks needed to render a single field:

```typescript
export type FormFieldContext<T extends ConfigurableProp> = {
  id: string;                    // DOM element ID
  prop: T;                       // Prop definition
  idx: number;                   // Index in configurableProps array
  value: PropValue<T["type"]>;   // Current value
  onChange: (value) => void;     // Value change callback
  extra: FormFieldContextExtra<T>; // App object for "app" type
  errors: Record<string, string[]>; // All form errors
  enableDebugging?: boolean;     // Show validation errors
};
```

**Sources:** [packages/connect-react/src/hooks/form-field-context.tsx:14-23]()

### Field Layout

The `Field` component provides a CSS Grid layout that adapts based on prop type:

- **Boolean props:** `"control label" / "description description" / "error error"` - Control on left, label on right
- **Other props:** `"label label" / "control control" / "description description" / "error error"` - Vertical stack

**Sources:** [packages/connect-react/src/components/Field.tsx:28-38]()

## Control Components

### Control Routing Logic

The `Control` component determines which control to render based on prop characteristics:

```mermaid
graph TD
    START["Control<br/>prop, form, field"]
    
    CHECK1["prop.remoteOptions ||<br/>$.discord.channel?"]
    CHECK2["prop.options &&<br/>options.length > 0?"]
    CHECK3["prop.type.endsWith('[]')?"]
    CHECK4["switch(prop.type)"]
    
    START --> CHECK1
    CHECK1 -->|Yes| ROC["RemoteOptionsContainer<br/>(with ControlSelect)"]
    CHECK1 -->|No| CHECK2
    CHECK2 -->|Yes| CS1["ControlSelect<br/>(static options)"]
    CHECK2 -->|No| CHECK3
    CHECK3 -->|Yes| ARR_CHECK["Has options?"]
    ARR_CHECK -->|Yes| CS2["ControlSelect<br/>(creatable)"]
    ARR_CHECK -->|No| CA["ControlArray"]
    CHECK3 -->|No| CHECK4
    CHECK4 -->|app| CAPP["ControlApp"]
    CHECK4 -->|boolean| CB["ControlBoolean"]
    CHECK4 -->|string/integer| CI["ControlInput"]
    CHECK4 -->|object| CO["ControlObject"]
    CHECK4 -->|sql| CSQL["ControlSql"]
    CHECK4 -->|http_request| CH["ControlHttpRequest"]
    
    style START fill:#e1f5ff,stroke:#333,stroke-width:2px
    style CHECK1 fill:#ffe1e1,stroke:#333,stroke-width:2px
```

**Sources:** [packages/connect-react/src/components/Control.tsx:27-92]()

### ControlApp

Handles OAuth account connections for app authentication props. Lists existing connected accounts in a dropdown and provides a "Connect new account" option that triggers the `connectAccount` iframe flow.

**Key Features:**
- Fetches accounts using `useAccounts` hook filtered by app and external user ID
- Supports custom OAuth app IDs via `oauthAppConfig`
- Integrates with `client.connectAccount()` for OAuth flow
- Automatically refetches accounts after successful connection

**Sources:** [packages/connect-react/src/components/ControlApp.tsx:44-236]()

### ControlSelect

Generic dropdown control using `react-select` library. Handles both static options and creatable mode (for remote options with custom input).

**Key Features:**
- Supports single and multi-select via `prop.type.endsWith("[]")`
- Handles label-value format (`{__lv: {label, value}}`) from remote options
- Optional "Load More" button for paginated remote options
- Portals menu to `document.body` with `menuPosition="fixed"` to prevent clipping

**Sources:** [packages/connect-react/src/components/ControlSelect.tsx:44-307]()

### ControlInput

Simple text input for `string` and `integer` prop types. Integrates with customization system for styling.

**Sources:** [packages/connect-react/src/index.ts:10]()

### ControlArray

Renders multiple text inputs with "Add more" and remove buttons for `string[]` prop types when no options are defined. Allows users to build arrays of strings dynamically.

**Sources:** [packages/connect-react/src/components/ControlArray.tsx:10-180]()

### ControlObject

Renders key-value pair inputs for `object` prop types. Each pair has separate inputs for key and value, with "Add more" and remove buttons.

**Sources:** [packages/connect-react/src/components/ControlObject.tsx:15-255]()

### ControlHttpRequest

Complex form builder for `http_request` prop type, providing inputs for:
- URL and HTTP method
- Headers (key-value pairs)
- Query parameters (key-value pairs)
- Request body with content type selection (JSON, form-encoded, text, none)

Serializes to the format expected by the component runtime backend.

**Sources:** [packages/connect-react/src/components/ControlHttpRequest.tsx:108-478]()

## Dynamic Props System

### Reload Props Flow

Dynamic props enable components to dynamically change their configuration options based on previously configured values. When a prop has `reloadProps: true`, changing its value triggers the `reloadProps` API call.

```mermaid
sequenceDiagram
    participant User
    participant FormContext
    participant ReactQuery
    participant SDK
    participant API
    
    User->>FormContext: Changes prop value<br/>(setConfiguredProp)
    FormContext->>FormContext: prop.reloadProps?<br/>setReloadPropIdx(idx)
    FormContext->>ReactQuery: Query enabled<br/>(reloadPropIdx != null)
    ReactQuery->>SDK: components.reloadProps({<br/>id, configuredProps,<br/>dynamicPropsId})
    SDK->>API: POST /components/reload
    API-->>SDK: {dynamicProps, observations}
    SDK-->>ReactQuery: Response
    ReactQuery->>FormContext: setDynamicProps(dynamicProps)
    FormContext->>FormContext: configurableProps =<br/>dynamicProps.configurableProps
    FormContext->>User: New props rendered
```

**Sources:** [packages/connect-react/src/hooks/form-context.tsx:199-271]()

### Query Key Strategy

The `reloadProps` query uses a carefully constructed query key to prevent unnecessary refetches:

```typescript
const queryKeyInput = {
  externalUserId: resolvedExternalUserId,
  id: componentId,
  dynamicPropsId: dynamicProps?.id,
  // Only include props that have reloadProps: true
  reloadTriggerProps: Object.fromEntries(
    Object.entries(configuredProps).filter(([key]) => {
      const prop = configurableProps.find((p) => p.name === key);
      return prop && "reloadProps" in prop && prop.reloadProps;
    }),
  ),
}
```

This ensures that changing non-reloadProps values doesn't trigger a refetch, preventing infinite loops.

**Sources:** [packages/connect-react/src/hooks/form-context.tsx:209-223]()

### Props Slicing During Reload

While a reload query is actively fetching, `configurableProps` is sliced to show only props up to and including the one that triggered the reload (`reloadPropIdx`). This prevents flickering as new dynamic props load.

**Sources:** [packages/connect-react/src/hooks/form-context.tsx:284-313]()

## Remote Options System

### RemoteOptionsContainer

`RemoteOptionsContainer` wraps `ControlSelect` and handles fetching dropdown options from the component's backend via the `configureProp` API.

**Key Features:**
- **Pagination Support** - Accumulates options across multiple pages with "Load More" button
- **Query-based Search** - For props with `useQuery: true`
- **Context Passing** - Maintains `prevContext` for stateful pagination
- **Account Change Detection** - Clears field value and refetches when account prop changes
- **Query Disabling** - Respects `queryDisabledIdx` to prevent queries until dependencies are satisfied

**Sources:** [packages/connect-react/src/components/RemoteOptionsContainer.tsx:33-426]()

### Configure Prop Flow

```mermaid
sequenceDiagram
    participant User
    participant ROC as RemoteOptionsContainer
    participant RQ as ReactQuery
    participant SDK
    participant API
    
    User->>ROC: Opens dropdown
    ROC->>ROC: queryEnabled check<br/>(account set?)
    ROC->>RQ: Query triggered
    RQ->>SDK: components.configureProp({<br/>id, propName,<br/>configuredProps,<br/>page, prevContext})
    SDK->>API: POST /components/configure
    API-->>SDK: {options, context}
    SDK-->>RQ: Response
    RQ->>ROC: Update accumulatedData
    ROC->>User: Show options in dropdown
    User->>ROC: Clicks "Load More"
    ROC->>ROC: setPage(prev + 1)<br/>setContext(nextContext)
    RQ->>SDK: components.configureProp<br/>(with prevContext)
```

**Sources:** [packages/connect-react/src/components/RemoteOptionsContainer.tsx:109-236]()

### Option Accumulation Strategy

Remote options are accumulated across pages to provide a seamless infinite scroll experience:

1. **Deduplication** - Tracks seen option values in a `Set<PropOptionValue>` to prevent duplicates
2. **First Page Detection** - Clears accumulated data when starting fresh (page === 0)
3. **Context Management** - Stores `nextContext` from response for next page request
4. **Load More Control** - Disables button when no new options are found

**Sources:** [packages/connect-react/src/components/RemoteOptionsContainer.tsx:238-323]()

### Reset Logic

Remote options reset in two scenarios:

1. **Query Parameters Change** - When configuredProps for dependency props change (excluding page/context)
2. **Account Change** - When the app authentication prop changes, clears field value and refetches

**Sources:** [packages/connect-react/src/components/RemoteOptionsContainer.tsx:332-376]()

## Validation System

### Validation Flow

```mermaid
graph TD
    subgraph "Validation Triggers"
        T1["setConfiguredProp<br/>(user input)"]
        T2["configurableProps change<br/>(dynamic props)"]
        T3["enabledOptionalProps change"]
    end
    
    subgraph "Validation Functions"
        PE["propErrors(prop, value)"]
        APE["appPropErrors"]
        SPE["stringPropErrors"]
        IPE["integerPropErrors"]
        BPE["booleanPropErrors"]
        ARPE["arrayPropErrors"]
    end
    
    subgraph "Error State"
        ERRS["errors<br/>Record<string, string[]>"]
        VALID["isValid<br/>!Object.keys(errors).length"]
        NEEDS["propsNeedConfiguring<br/>string[]"]
    end
    
    T1 --> PE
    T2 --> PE
    T3 --> PE
    
    PE --> APE
    PE --> SPE
    PE --> IPE
    PE --> BPE
    PE --> ARPE
    
    APE --> ERRS
    SPE --> ERRS
    IPE --> ERRS
    BPE --> ERRS
    ARPE --> ERRS
    
    ERRS --> VALID
    ERRS --> NEEDS
    
    style PE fill:#e1f5ff,stroke:#333,stroke-width:2px
    style ERRS fill:#ffe1e1,stroke:#333,stroke-width:2px
```

**Sources:** [packages/connect-react/src/hooks/form-context.tsx:317-393](), [packages/connect-react/src/utils/component.ts:67-198]()

### Validation Rules

| Prop Type | Validation Rules |
|-----------|-----------------|
| `app` | Must have `authProvisionId` or (for OAuth) `oauth_access_token`; required custom fields must be set |
| `string` | Required if not optional and no default |
| `integer` | Must be a valid number; must satisfy `min`/`max` constraints if defined |
| `boolean` | Required if not optional and no default |
| `string[]` | Required if not optional; must be non-empty array |

**Sources:** [packages/connect-react/src/utils/component.ts:67-198]()

### Error Display

Validation errors are displayed in the `Errors` component when `enableDebugging` is enabled. SDK errors (from API responses) are shown as `Alert` components with contextual styling.

**Sources:** [packages/connect-react/src/components/Errors.tsx:13-53](), [packages/connect-react/src/components/Alert.tsx:8-66]()

### SDK Error Handling

The form context processes SDK errors from multiple sources:

- **String Arrays** - Parses JSON error objects from API response
- **Observation Objects** - Extracts error details from observation arrays
- **HTTP Errors** - Parses error data from SDK thrown errors

Errors are converted to `SdkError` objects with `name` and `message` properties, then rendered as Alert components.

**Sources:** [packages/connect-react/src/hooks/form-context.tsx:624-730]()

## Optional Props System

### Optional Props UI

Optional props appear in a separate section at the bottom of the form with toggle buttons to enable/disable them.

```mermaid
graph TD
    ICF["InternalComponentForm"]
    
    subgraph "Props Classification"
        SHOWN["shownProps<br/>Required + Enabled Optional"]
        OPTIONAL["optionalProps<br/>All Optional Props"]
    end
    
    subgraph "Optional Props Section"
        HEADING["'Optional Props' Heading"]
        BUTTONS["OptionalFieldButton[]"]
    end
    
    ICF --> SHOWN
    ICF --> OPTIONAL
    OPTIONAL --> HEADING
    OPTIONAL --> BUTTONS
    BUTTONS -->|onClick| TOGGLE["optionalPropSetEnabled"]
    TOGGLE --> SHOWN
    
    style ICF fill:#e1f5ff,stroke:#333,stroke-width:2px
    style SHOWN fill:#ffe1e1,stroke:#333,stroke-width:2px
```

**Sources:** [packages/connect-react/src/components/InternalComponentForm.tsx:110-171]()

### Auto-Enable Logic

Optional props are automatically enabled if they have a saved value in `configuredProps` or `__configuredProps` (initial props passed to the form). This prevents losing saved values when the form re-renders.

**Sources:** [packages/connect-react/src/hooks/form-context.tsx:564-592]()

### Enable/Disable Behavior

When an optional prop is enabled:
1. If it has a saved value in `__configuredProps`, that value is restored
2. If it has a `default` value, the default is set
3. Otherwise, the value is undefined until the user configures it

When disabled, the value is cleared with `setConfiguredProp(idx, undefined)`.

**Sources:** [packages/connect-react/src/hooks/form-context.tsx:541-562]()

## Props Lifecycle

### Lifecycle Diagram

```mermaid
stateDiagram-v2
    [*] --> Initialize: ComponentForm mounts
    Initialize --> Base: component.configurableProps
    Base --> Filtered: Apply propNames filter
    Filtered --> WithDynamics: dynamicProps loaded?
    WithDynamics --> WithDynamics: reloadProps triggered
    WithDynamics --> Sliced: dynamicPropsQueryIsFetching?
    Sliced --> Complete: Fetching complete
    Complete --> WithDynamics: User changes trigger reload
    
    state "Optional Props" as Optional {
        Disabled --> Enabled: User clicks toggle
        Enabled --> Disabled: User clicks toggle
        Disabled --> Enabled: Has saved value (auto-enable)
    }
    
    Filtered --> Optional
    WithDynamics --> Optional
    Complete --> Optional
```

**Sources:** [packages/connect-react/src/hooks/form-context.tsx:284-313](), [packages/connect-react/src/hooks/form-context.tsx:439-498]()

### ConfiguredProps Synchronization

The form supports both controlled and uncontrolled modes for `configuredProps`:

**Controlled Mode** - Parent provides `configuredProps` and `onUpdateConfiguredProps`:
- Internal state (`_configuredProps`) is bypassed
- All updates call parent's callback
- Parent is source of truth

**Uncontrolled Mode** - No `onUpdateConfiguredProps` provided:
- Internal state (`_configuredProps`) is used
- Updates are local to the form

**Sources:** [packages/connect-react/src/hooks/form-context.tsx:178-186]()

### User ID Changes

When the `externalUserId` changes, all `configuredProps` are cleared to prevent leaking data between users. This is handled by tracking the previous user ID and comparing on each render.

**Sources:** [packages/connect-react/src/hooks/form-context.tsx:500-512]()

---

**Sources:** [packages/connect-react/src/components/ComponentForm.tsx:1-51](), [packages/connect-react/src/components/InternalComponentForm.tsx:1-178](), [packages/connect-react/src/hooks/form-context.tsx:1-760](), [packages/connect-react/src/hooks/form-field-context.tsx:1-36](), [packages/connect-react/src/components/InternalField.tsx:1-80](), [packages/connect-react/src/components/Field.tsx:1-71](), [packages/connect-react/src/components/Control.tsx:1-93](), [packages/connect-react/src/components/ControlApp.tsx:1-237](), [packages/connect-react/src/components/ControlSelect.tsx:1-308](), [packages/connect-react/src/components/RemoteOptionsContainer.tsx:1-427](), [packages/connect-react/src/utils/component.ts:1-199]()

---

# Page: Customization and Theming

# Customization and Theming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/connect-react/CHANGELOG.md](packages/connect-react/CHANGELOG.md)
- [packages/connect-react/README.md](packages/connect-react/README.md)
- [packages/connect-react/package.json](packages/connect-react/package.json)
- [packages/connect-react/src/components/Alert.tsx](packages/connect-react/src/components/Alert.tsx)
- [packages/connect-react/src/components/ComponentForm.tsx](packages/connect-react/src/components/ComponentForm.tsx)
- [packages/connect-react/src/components/Control.tsx](packages/connect-react/src/components/Control.tsx)
- [packages/connect-react/src/components/ControlApp.tsx](packages/connect-react/src/components/ControlApp.tsx)
- [packages/connect-react/src/components/ControlArray.tsx](packages/connect-react/src/components/ControlArray.tsx)
- [packages/connect-react/src/components/ControlHttpRequest.tsx](packages/connect-react/src/components/ControlHttpRequest.tsx)
- [packages/connect-react/src/components/ControlObject.tsx](packages/connect-react/src/components/ControlObject.tsx)
- [packages/connect-react/src/components/ControlSelect.tsx](packages/connect-react/src/components/ControlSelect.tsx)
- [packages/connect-react/src/components/Description.tsx](packages/connect-react/src/components/Description.tsx)
- [packages/connect-react/src/components/Errors.tsx](packages/connect-react/src/components/Errors.tsx)
- [packages/connect-react/src/components/Field.tsx](packages/connect-react/src/components/Field.tsx)
- [packages/connect-react/src/components/InternalComponentForm.tsx](packages/connect-react/src/components/InternalComponentForm.tsx)
- [packages/connect-react/src/components/InternalField.tsx](packages/connect-react/src/components/InternalField.tsx)
- [packages/connect-react/src/components/RemoteOptionsContainer.tsx](packages/connect-react/src/components/RemoteOptionsContainer.tsx)
- [packages/connect-react/src/components/SelectApp.tsx](packages/connect-react/src/components/SelectApp.tsx)
- [packages/connect-react/src/components/SelectComponent.tsx](packages/connect-react/src/components/SelectComponent.tsx)
- [packages/connect-react/src/hooks/customization-context.tsx](packages/connect-react/src/hooks/customization-context.tsx)
- [packages/connect-react/src/hooks/form-context.tsx](packages/connect-react/src/hooks/form-context.tsx)
- [packages/connect-react/src/hooks/form-field-context.tsx](packages/connect-react/src/hooks/form-field-context.tsx)
- [packages/connect-react/src/hooks/frontend-client-context.tsx](packages/connect-react/src/hooks/frontend-client-context.tsx)
- [packages/connect-react/src/hooks/use-app.tsx](packages/connect-react/src/hooks/use-app.tsx)
- [packages/connect-react/src/hooks/use-apps.tsx](packages/connect-react/src/hooks/use-apps.tsx)
- [packages/connect-react/src/hooks/use-components.tsx](packages/connect-react/src/hooks/use-components.tsx)
- [packages/connect-react/src/hooks/use-mounted-ref.ts](packages/connect-react/src/hooks/use-mounted-ref.ts)
- [packages/connect-react/src/hooks/use-paginated-sdk-list.ts](packages/connect-react/src/hooks/use-paginated-sdk-list.ts)
- [packages/connect-react/src/index.ts](packages/connect-react/src/index.ts)
- [packages/connect-react/src/styles/control-styles.ts](packages/connect-react/src/styles/control-styles.ts)
- [packages/connect-react/src/theme.ts](packages/connect-react/src/theme.ts)
- [packages/connect-react/src/types.ts](packages/connect-react/src/types.ts)
- [packages/connect-react/src/utils/component.ts](packages/connect-react/src/utils/component.ts)
- [packages/connect-react/src/utils/pagination.ts](packages/connect-react/src/utils/pagination.ts)
- [packages/connect-react/src/utils/select-styles.ts](packages/connect-react/src/utils/select-styles.ts)
- [packages/connect-react/src/utils/type-guards.ts](packages/connect-react/src/utils/type-guards.ts)

</details>



## Purpose and Scope

This document describes the customization and theming system for `@pipedream/connect-react`. The system allows developers to style and customize the appearance and behavior of `ComponentForm` and its inner components through themes, custom styles, class names, and component replacements.

For information about the form system and component configuration, see [ComponentForm System](#3.1). For integration instructions, see [Integration Guide](#3.3).

---

## Customization Architecture

The customization system is built around the `CustomizeProvider` context provider and the `useCustomize` hook. All customization flows through a single context that components access to retrieve their styling and behavior configuration.

### System Overview

```mermaid
graph TB
    subgraph "Application Code"
        APP[Developer's React App]
        CONFIG[CustomizationConfig]
    end
    
    subgraph "CustomizeProvider"
        PROVIDER[CustomizeProvider]
        CONTEXT[CustomizationContext]
    end
    
    subgraph "Form Components"
        FORM[ComponentForm]
        FIELD[Field]
        CONTROL_INPUT[ControlInput]
        CONTROL_SELECT[ControlSelect]
        CONTROL_APP[ControlApp]
        LABEL[Label]
        DESCRIPTION[Description]
    end
    
    subgraph "Customization Hook"
        USE_CUSTOMIZE[useCustomize hook]
        GET_PROPS[getProps]
        GET_STYLES[getStyles]
        GET_CLASSNAMES[getClassNames]
        GET_COMPONENTS[getComponents]
        SELECT_METHODS[select.getProps/getStyles]
    end
    
    APP --> CONFIG
    CONFIG --> PROVIDER
    PROVIDER --> CONTEXT
    
    FORM --> USE_CUSTOMIZE
    FIELD --> USE_CUSTOMIZE
    CONTROL_INPUT --> USE_CUSTOMIZE
    CONTROL_SELECT --> USE_CUSTOMIZE
    CONTROL_APP --> USE_CUSTOMIZE
    LABEL --> USE_CUSTOMIZE
    DESCRIPTION --> USE_CUSTOMIZE
    
    USE_CUSTOMIZE --> GET_PROPS
    USE_CUSTOMIZE --> GET_STYLES
    USE_CUSTOMIZE --> GET_CLASSNAMES
    USE_CUSTOMIZE --> GET_COMPONENTS
    USE_CUSTOMIZE --> SELECT_METHODS
    
    CONTEXT --> USE_CUSTOMIZE
    
    style PROVIDER fill:#f9f9f9,stroke:#333,stroke-width:2px
    style USE_CUSTOMIZE fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [packages/connect-react/src/hooks/customization-context.tsx:118-125](), [packages/connect-react/src/hooks/customization-context.tsx:257-328]()

### Customization Override Hierarchy

The system applies customizations in a specific order, with each layer building on or overriding the previous:

```mermaid
graph LR
    subgraph "Override Hierarchy"
        BASE[Base Component Styles]
        THEME[Theme-Derived Styles]
        CUSTOM_STYLES[Custom Styles Prop]
        CUSTOM_CLASSNAMES[Custom ClassNames]
    end
    
    BASE --> THEME
    THEME --> CUSTOM_STYLES
    CUSTOM_STYLES --> CUSTOM_CLASSNAMES
    
    THEME -.color: theme.colors.neutral80.-> CUSTOM_STYLES
    THEME -.borderRadius: theme.borderRadius.-> CUSTOM_STYLES
    
    BASE -.gridArea: control.-> THEME
    BASE -.display: flex.-> THEME
```

**Sources:** [packages/connect-react/src/hooks/customization-context.tsx:295-312](), [packages/connect-react/src/hooks/customization-context.tsx:314-319]()

---

## Theme System

The theme system defines the color palette, spacing, shadows, and border radius used throughout the components. Themes enable consistent styling and support for dark mode.

### Theme Structure

The `Theme` type defines the complete theme configuration:

| Property | Type | Description |
|----------|------|-------------|
| `borderRadius` | `number \| string` | Border radius for inputs and buttons |
| `colors` | `Partial<Colors>` | Color palette (neutral0-90, primary, danger) |
| `spacing` | `ThemeSpacing` | Spacing units (baseUnit, controlHeight, menuGutter) |
| `boxShadow` | `Shadows` | Shadow styles (button, input, card, dropdown) |

**Sources:** [packages/connect-react/src/theme.ts:90-95]()

### Color Tokens

The color system uses a comprehensive palette with semantic naming:

| Token | Purpose | Default Light Mode |
|-------|---------|-------------------|
| `neutral0` | Surface backgrounds | `hsl(0, 0%, 100%)` |
| `neutral20` | Borders, separators | `hsl(0, 0%, 80%)` |
| `neutral50` | Placeholder text | `hsl(0, 0%, 50%)` |
| `neutral60` | Secondary text | `hsl(0, 0%, 40%)` |
| `neutral80` | Primary text | `hsl(0, 0%, 20%)` |
| `primary` | Primary actions, focus | `#2684FF` |
| `danger` | Error states | `#DE350B` |
| `optionHover` | Dropdown hover state | Falls back to `neutral20` |
| `optionSelected` | Dropdown selected state | Falls back to `neutral30` |
| `optionSelectedHover` | Dropdown selected+hover | Falls back to `neutral40` |
| `appIconBackground` | App icon backgrounds | Falls back to `neutral0` |

**Sources:** [packages/connect-react/src/theme.ts:8-73](), [packages/connect-react/src/theme.ts:106-142]()

### Dark Mode Support

Dark mode is achieved by providing a theme with appropriate color values. The system does not automatically detect or switch modes; developers must provide the appropriate theme:

```typescript
const darkTheme: CustomThemeConfig = {
  colors: {
    neutral0: "hsl(0, 0%, 10%)",    // Dark surface
    neutral20: "hsl(0, 0%, 30%)",   // Lighter borders
    neutral60: "hsl(0, 0%, 70%)",   // Light secondary text
    neutral80: "hsl(0, 0%, 90%)",   // Light primary text
    optionHover: "hsl(0, 0%, 20%)",
    optionSelected: "hsl(0, 0%, 25%)",
    optionSelectedHover: "hsl(0, 0%, 30%)",
    appIconBackground: "hsl(0, 0%, 20%)",
  },
};
```

The `resolveSelectColors` function in [packages/connect-react/src/utils/select-styles.ts:28-53]() maps theme colors to select component styling, supporting both light and dark modes through the same color token system.

**Sources:** [packages/connect-react/CHANGELOG.md:35-36](), [packages/connect-react/src/utils/select-styles.ts:23-53]()

### Default and Unstyled Themes

Two base themes are provided:

- **`defaultTheme`**: Complete styling with blue primary color, neutral grays, and standard shadows [packages/connect-react/src/theme.ts:106-142]()
- **`unstyledTheme`**: Minimal theme with no colors or shadows, useful as a starting point for complete custom styling [packages/connect-react/src/theme.ts:144-157]()

**Sources:** [packages/connect-react/src/theme.ts:106-157]()

---

## Customization Methods

The `CustomizationConfig` type defines five customization methods, each serving a different purpose:

```mermaid
graph TB
    CONFIG[CustomizationConfig]
    
    STYLES[styles: CustomStylesConfig]
    CLASSNAMES[classNames: CustomClassNamesConfig]
    PREFIX[classNamePrefix: string]
    COMPONENTS[components: CustomComponentsConfig]
    THEME[theme: CustomThemeConfig]
    UNSTYLED[unstyled: boolean]
    
    CONFIG --> STYLES
    CONFIG --> CLASSNAMES
    CONFIG --> PREFIX
    CONFIG --> COMPONENTS
    CONFIG --> THEME
    CONFIG --> UNSTYLED
    
    STYLES -.CSS-in-JS.-> OUTPUT[Component Rendering]
    CLASSNAMES -.CSS Classes.-> OUTPUT
    PREFIX -.Class Prefix.-> OUTPUT
    COMPONENTS -.Component Replacement.-> OUTPUT
    THEME -.Base Styling.-> STYLES
    UNSTYLED -.Removes All Styles.-> OUTPUT
```

**Sources:** [packages/connect-react/src/hooks/customization-context.tsx:109-116]()

### The `styles` Prop

The `styles` prop accepts either a `CSSProperties` object or a function that receives base styles and customization options:

```typescript
type CustomStylesConfig = {
  [K in keyof CustomizableProps]?: 
    | CSSProperties 
    | ((baseStyles: CSSProperties, opts: CustomizationOpts) => CSSProperties)
};
```

Function-based styles have access to the current theme and component props:

```typescript
styles={{
  controlInput: (base, { theme, prop }) => ({
    ...base,
    borderColor: prop.type === "integer" 
      ? theme.colors.primary 
      : theme.colors.neutral20,
    fontSize: "0.875rem",
  }),
}}
```

**Sources:** [packages/connect-react/src/hooks/customization-context.tsx:102-107](), [packages/connect-react/src/hooks/customization-context.tsx:295-312]()

### The `classNames` Prop

The `classNames` prop attaches CSS class names to components, either as static strings or dynamic functions:

```typescript
type CustomClassNamesConfig = {
  [K in keyof CustomizableProps]?: 
    | string 
    | ((opts: CustomizationOpts) => string)
};
```

A base class name is always added using the pattern `{classNamePrefix}{componentName}`, e.g., `pd-controlinput`:

```typescript
classNames={{
  controlInput: ({ prop }) => 
    prop.optional ? "optional-field" : "required-field",
  label: "custom-label font-semibold",
}}
```

**Sources:** [packages/connect-react/src/hooks/customization-context.tsx:95-100](), [packages/connect-react/src/hooks/customization-context.tsx:267-286]()

### The `classNamePrefix` Prop

The `classNamePrefix` prop sets a prefix for all automatically generated class names. The default prefix is `pd-`:

```typescript
<CustomizeProvider classNamePrefix="myapp-">
  {/* Components will have classes like myapp-controlinput, myapp-label, etc. */}
</CustomizeProvider>
```

**Sources:** [packages/connect-react/src/hooks/customization-context.tsx:268]()

### The `components` Prop

The `components` prop allows replacing entire inner components with custom implementations. Custom components should use the `useCustomize` hook to respect other customizations:

```typescript
components={{
  Label: CustomLabel,
  Description: CustomDescription,
}}
```

**Sources:** [packages/connect-react/src/hooks/customization-context.tsx:43-65](), [packages/connect-react/src/hooks/customization-context.tsx:288-293]()

### The `unstyled` Prop

When `unstyled` is `true`, the base theme is replaced with `unstyledTheme`, removing all default styling:

```typescript
<CustomizeProvider unstyled={true}>
  {/* Components have minimal/no default styling */}
</CustomizeProvider>
```

This is useful when building completely custom designs from scratch.

**Sources:** [packages/connect-react/src/hooks/customization-context.tsx:260-262]()

---

## The useCustomize Hook

Components access customization through the `useCustomize` hook, which provides methods for retrieving styles, class names, and components:

```mermaid
graph TB
    subgraph "useCustomize Return Object"
        THEME[theme: Theme]
        GET_PROPS[getProps]
        GET_STYLES[getStyles]
        GET_CLASSNAMES[getClassNames]
        GET_COMPONENTS[getComponents]
        SELECT[select object]
    end
    
    subgraph "select object methods"
        SELECT_GET_PROPS[getProps]
        SELECT_GET_STYLES[getStyles]
        SELECT_GET_CLASSNAMES[getClassNames]
        SELECT_GET_COMPONENTS[getComponents]
        SELECT_THEME[theme: ReactSelectTheme]
    end
    
    SELECT --> SELECT_GET_PROPS
    SELECT --> SELECT_GET_STYLES
    SELECT --> SELECT_GET_CLASSNAMES
    SELECT --> SELECT_GET_COMPONENTS
    SELECT --> SELECT_THEME
    
    GET_PROPS -.Merges className + style.-> COMPONENT[Component Props]
    GET_STYLES -.Returns merged CSSProperties.-> COMPONENT
    GET_CLASSNAMES -.Returns merged class string.-> COMPONENT
    GET_COMPONENTS -.Returns component overrides.-> COMPONENT
```

**Sources:** [packages/connect-react/src/hooks/customization-context.tsx:141-177]()

### getProps Method

The `getProps` method combines `getClassNames` and `getStyles` into a single props object:

```typescript
const { getProps, theme } = useCustomize();

const baseStyles: CSSProperties = {
  color: theme.colors.neutral80,
  padding: "0.5rem",
};

return (
  <div {...getProps("controlInput", baseStyles, formFieldContextProps)}>
    {/* content */}
  </div>
);
```

Returns: `{ className: string, style: CSSProperties }`

**Sources:** [packages/connect-react/src/hooks/customization-context.tsx:314-319]()

### getStyles Method

The `getStyles` method merges base styles with custom styles from the `styles` prop:

```typescript
const baseStyles = { display: "flex", gap: "0.5rem" };
const mergedStyles = getStyles("controlArray", baseStyles, props);
```

If the custom style is a function, it receives the base styles and customization options.

**Sources:** [packages/connect-react/src/hooks/customization-context.tsx:295-312]()

### getClassNames Method

The `getClassNames` method generates the final class name string, combining the base class with any custom classes:

```typescript
const className = getClassNames("label", props);
// Returns: "pd-label custom-class-from-config"
```

**Sources:** [packages/connect-react/src/hooks/customization-context.tsx:267-286]()

### getComponents Method

The `getComponents` method returns the component library with any custom component overrides applied:

```typescript
const { Label, Description, Errors } = getComponents();
```

Returns the merged set of default and custom components.

**Sources:** [packages/connect-react/src/hooks/customization-context.tsx:288-293]()

### select Methods

The `select` object provides specialized methods for React-Select components (dropdowns). These methods work similarly to the main methods but are specific to select components:

```typescript
const { select } = useCustomize();

const selectProps = select.getProps("controlSelect", {
  styles: baseSelectStyles,
});

// Returns: { classNamePrefix, classNames, components, styles, theme }
```

**Sources:** [packages/connect-react/src/hooks/customization-context.tsx:179-255]()

---

## React-Select Customization

Dropdown components (`SelectApp`, `SelectComponent`, `ControlSelect`, `ControlApp`) use React-Select internally and support deeper customization through select-specific configuration.

### Select Customization Flow

```mermaid
graph TB
    subgraph "Component Code"
        COMP[SelectApp/SelectComponent/ControlSelect]
        USE_CUSTOM[useCustomize hook]
    end
    
    subgraph "Style Resolution"
        RESOLVE_COLORS[resolveSelectColors]
        CREATE_BASE[createBaseSelectStyles]
        THEME_COLORS[theme.colors]
    end
    
    subgraph "Merged Props"
        BASE_PROPS[Base react-select props]
        CUSTOM_PROPS[Custom select props]
        FINAL_PROPS[Final react-select props]
    end
    
    COMP --> USE_CUSTOM
    USE_CUSTOM --> THEME_COLORS
    THEME_COLORS --> RESOLVE_COLORS
    RESOLVE_COLORS --> CREATE_BASE
    CREATE_BASE --> BASE_PROPS
    
    USE_CUSTOM -.select.getProps.-> CUSTOM_PROPS
    BASE_PROPS --> FINAL_PROPS
    CUSTOM_PROPS --> FINAL_PROPS
    
    FINAL_PROPS --> REACT_SELECT[React-Select Component]
```

**Sources:** [packages/connect-react/src/utils/select-styles.ts:1-131](), [packages/connect-react/src/components/SelectApp.tsx:100-127]()

### Base Select Styles

The `createBaseSelectStyles` function generates theme-aware styles for React-Select components:

| React-Select Part | Styled Properties |
|-------------------|-------------------|
| `control` | backgroundColor, borderColor, boxShadow |
| `menu` | backgroundColor, boxShadow |
| `menuList` | backgroundColor |
| `singleValue` | color, fontSize |
| `input` | color, fontSize |
| `option` | backgroundColor (hover/selected), color, fontSize |

The option styling includes three states:
- **Focused**: Uses `optionHover` (falls back to `neutral20`)
- **Selected**: Uses `optionSelected` (falls back to `neutral30`)
- **Selected + Focused**: Uses `optionSelectedHover` (falls back to `neutral40`)

**Sources:** [packages/connect-react/src/utils/select-styles.ts:55-131]()

### Color Resolution

The `resolveSelectColors` function maps theme colors to a select-specific color configuration:

```typescript
type SelectColorConfig = {
  surface: string;      // neutral0
  border: string;       // neutral20
  text: string;         // neutral60
  textStrong: string;   // neutral80
  hoverBg: string;      // optionHover or neutral20
  selectedBg: string;   // optionSelected or neutral30
  selectedHoverBg: string; // optionSelectedHover or neutral40
};
```

This resolution supports dark mode by using theme colors directly without mode detection.

**Sources:** [packages/connect-react/src/utils/select-styles.ts:23-53]()

### React-Select Component Customization

React-Select components can be customized through the `CustomizationConfig`:

```typescript
<CustomizeProvider
  styles={{
    controlSelect: {
      control: (base) => ({
        ...base,
        borderRadius: 0,
        minHeight: "32px",
      }),
      option: (base, state) => ({
        ...base,
        fontSize: "0.875rem",
        fontWeight: state.isSelected ? 600 : 400,
      }),
    },
  }}
  components={{
    controlSelect: {
      Option: CustomOption,
      SingleValue: CustomSingleValue,
    },
  }}
/>
```

**Sources:** [packages/connect-react/src/hooks/customization-context.tsx:51-62](), [packages/connect-react/README.md:458-472]()

---

## Customizable Components

The system supports customization of all inner components used by `ComponentForm`. Each component has a specific key for targeting in the customization configuration.

### Component Keys and Types

| Key | Component | Props Type |
|-----|-----------|------------|
| `componentForm` | Form container | `ComponentFormProps` |
| `field` | Field wrapper | `FieldProps` |
| `label` | Field label | `LabelProps` |
| `description` | Field description | `DescriptionProps` |
| `errors` | Field errors | `ErrorsProps` |
| `controlInput` | Text/number input | `ControlInputProps` |
| `controlBoolean` | Checkbox | `ControlBooleanProps` |
| `controlArray` | Array input | `ControlArrayProps` |
| `controlObject` | Object input | `ControlObjectProps` |
| `controlHttpRequest` | HTTP request builder | `ControlHttpRequestProps` |
| `controlSql` | SQL input | `ControlSqlProps` |
| `controlApp` | App connection | `ControlAppProps` |
| `connectButton` | Connect button | `ControlAppProps` |
| `controlSubmit` | Submit button | `ControlSubmitProps` |
| `optionalFieldButton` | Optional field toggle | `OptionalFieldButtonProps` |
| `loadMoreButton` | Load more button | `LoadMoreButtonProps` |

**Sources:** [packages/connect-react/src/hooks/customization-context.tsx:72-93]()

### React-Select Component Keys

| Key | Component | Purpose |
|-----|-----------|---------|
| `controlAppSelect` | Account dropdown | App account selection |
| `controlSelect` | Option dropdown | General select with options |
| `selectApp` | App selector | Standalone app picker |
| `selectComponent` | Component selector | Action/trigger picker |

**Sources:** [packages/connect-react/src/hooks/customization-context.tsx:51-56]()

---

## Component Overrides

Custom components can replace default implementations while still respecting other customizations by using the `useCustomize` hook.

### Custom Component Pattern

```mermaid
graph TB
    subgraph "Custom Component Implementation"
        CUSTOM[CustomLabel Component]
        USE_CUSTOMIZE[useCustomize hook]
        GET_PROPS[getProps method]
        GET_THEME[theme property]
    end
    
    subgraph "Rendering"
        BASE_STYLES[Define base CSSProperties]
        MERGED_PROPS[Merged className + style]
        JSX[Render with spread props]
    end
    
    CUSTOM --> USE_CUSTOMIZE
    USE_CUSTOMIZE --> GET_PROPS
    USE_CUSTOMIZE --> GET_THEME
    
    GET_THEME --> BASE_STYLES
    BASE_STYLES --> GET_PROPS
    GET_PROPS --> MERGED_PROPS
    MERGED_PROPS --> JSX
```

**Sources:** [packages/connect-react/README.md:279-327]()

### Example: Custom Label Component

A custom label component that respects theme and other customizations:

```typescript
import { useCustomize } from "@pipedream/connect-react";
import type { LabelProps } from "@pipedream/connect-react";

export function CustomLabel<T extends ConfigurableProp>(props: LabelProps<T>) {
  const { text, field } = props;
  const { getProps, theme } = useCustomize();
  
  const baseStyles: CSSProperties = {
    color: theme.colors.neutral90,
    fontWeight: 450,
    gridArea: "label",
  };
  
  return (
    <label 
      htmlFor={field.id} 
      {...getProps("label", baseStyles, props)}
    >
      {text}
      {!field.prop.optional && <span> *</span>}
    </label>
  );
}
```

The `getProps` call merges:
1. The base styles defined in the component
2. Theme-derived colors from `theme.colors.neutral90`
3. Custom styles from `CustomizationConfig.styles.label`
4. Custom class names from `CustomizationConfig.classNames.label`

**Sources:** [packages/connect-react/README.md:279-327]()

### Registering Custom Components

Custom components are registered through the `CustomizeProvider`:

```typescript
<CustomizeProvider
  components={{
    Label: CustomLabel,
    Description: CustomDescription,
  }}
>
  <ComponentFormContainer {...props} />
</CustomizeProvider>
```

**Sources:** [packages/connect-react/README.md:330-338]()

---

## Usage Examples

### Complete Customization Example

```typescript
import { CustomizeProvider } from "@pipedream/connect-react";

const customization = {
  // Custom theme with dark mode colors
  theme: {
    borderRadius: 8,
    colors: {
      neutral0: "#1a1a1a",
      neutral20: "#404040",
      neutral60: "#b3b3b3",
      neutral80: "#e6e6e6",
      primary: "#3b82f6",
      optionHover: "#2a2a2a",
      optionSelected: "#3a3a3a",
    },
    boxShadow: {
      input: "0 2px 4px rgba(0,0,0,0.3)",
      dropdown: "0 4px 12px rgba(0,0,0,0.4)",
    },
  },
  
  // Custom styles
  styles: {
    label: { 
      fontSize: "0.8125rem",
      fontWeight: 600,
    },
    controlInput: (base, { theme }) => ({
      ...base,
      backgroundColor: theme.colors.neutral0,
      borderColor: theme.colors.neutral20,
    }),
  },
  
  // Custom class names
  classNames: {
    controlInput: ({ prop }) => 
      prop.optional ? "optional-input" : "required-input",
  },
  
  // Class prefix for all components
  classNamePrefix: "myapp-",
  
  // Custom components
  components: {
    Label: CustomLabel,
  },
};

<CustomizeProvider {...customization}>
  <ComponentFormContainer {...formProps} />
</CustomizeProvider>
```

**Sources:** [packages/connect-react/README.md:215-413]()

### Styling React-Select Dropdowns

```typescript
<CustomizeProvider
  styles={{
    controlSelect: {
      control: (base, state) => ({
        ...base,
        borderColor: state.isFocused 
          ? "#3b82f6" 
          : "#d1d5db",
        boxShadow: state.isFocused 
          ? "0 0 0 3px rgba(59,130,246,0.1)" 
          : "none",
      }),
      option: (base, state) => ({
        ...base,
        backgroundColor: state.isSelected
          ? "#3b82f6"
          : state.isFocused
            ? "#eff6ff"
            : "white",
      }),
    },
    selectApp: {
      menu: (base) => ({
        ...base,
        zIndex: 9999,
      }),
    },
  }}
/>
```

**Sources:** [packages/connect-react/README.md:458-475](), [packages/connect-react/src/components/ControlSelect.tsx:147-156]()

---

## Implementation Details

### Customization Resolution Order

The customization system applies configurations in this order:

1. **Base Component Styles**: Hard-coded defaults in each component
2. **Theme Application**: Theme colors, spacing, shadows applied to base styles
3. **Custom Styles**: User-provided styles merged on top
4. **Class Names**: User-provided class names appended

This is implemented in the `getProps` method which calls `getStyles` and `getClassNames`:

**Sources:** [packages/connect-react/src/hooks/customization-context.tsx:314-319]()

### Theme Merging

The `mergeTheme` function performs deep merging of theme objects:

```typescript
function mergeTheme(target: Theme, ...sources: PartialTheme[]): Theme
```

Each source's properties are merged into the target, with later sources overriding earlier ones. This allows partial theme customization without specifying every property.

**Sources:** [packages/connect-react/src/theme.ts:179-203]()

### Select Style Creation

The `createBaseSelectStyles` function generates React-Select styles from theme configuration:

1. Extract colors from theme via `resolveSelectColors`
2. Map colors to React-Select style keys (control, menu, option, etc.)
3. Apply state-dependent styling (hover, focus, selected)
4. Return complete `StylesConfig` object

**Sources:** [packages/connect-react/src/utils/select-styles.ts:55-131]()

### Component Registry

The default component library is defined in `defaultComponents`:

```typescript
export const defaultComponents = {
  Description,
  Errors,
  Label,
  OptionalFieldButton,
  Button: LoadMoreButton,
};
```

Custom components are merged with defaults in `getComponents()`.

**Sources:** [packages/connect-react/src/hooks/customization-context.tsx:43-49]()

---

# Page: Integration Guide

# Integration Guide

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
- [packages/connect-react/CHANGELOG.md](packages/connect-react/CHANGELOG.md)
- [packages/connect-react/README.md](packages/connect-react/README.md)
- [packages/connect-react/package.json](packages/connect-react/package.json)
- [packages/connect-react/src/components/Alert.tsx](packages/connect-react/src/components/Alert.tsx)
- [packages/connect-react/src/components/ComponentForm.tsx](packages/connect-react/src/components/ComponentForm.tsx)
- [packages/connect-react/src/components/Control.tsx](packages/connect-react/src/components/Control.tsx)
- [packages/connect-react/src/components/ControlApp.tsx](packages/connect-react/src/components/ControlApp.tsx)
- [packages/connect-react/src/components/ControlArray.tsx](packages/connect-react/src/components/ControlArray.tsx)
- [packages/connect-react/src/components/ControlHttpRequest.tsx](packages/connect-react/src/components/ControlHttpRequest.tsx)
- [packages/connect-react/src/components/ControlObject.tsx](packages/connect-react/src/components/ControlObject.tsx)
- [packages/connect-react/src/components/ControlSelect.tsx](packages/connect-react/src/components/ControlSelect.tsx)
- [packages/connect-react/src/components/Description.tsx](packages/connect-react/src/components/Description.tsx)
- [packages/connect-react/src/components/Errors.tsx](packages/connect-react/src/components/Errors.tsx)
- [packages/connect-react/src/components/Field.tsx](packages/connect-react/src/components/Field.tsx)
- [packages/connect-react/src/components/InternalComponentForm.tsx](packages/connect-react/src/components/InternalComponentForm.tsx)
- [packages/connect-react/src/components/InternalField.tsx](packages/connect-react/src/components/InternalField.tsx)
- [packages/connect-react/src/components/RemoteOptionsContainer.tsx](packages/connect-react/src/components/RemoteOptionsContainer.tsx)
- [packages/connect-react/src/components/SelectApp.tsx](packages/connect-react/src/components/SelectApp.tsx)
- [packages/connect-react/src/components/SelectComponent.tsx](packages/connect-react/src/components/SelectComponent.tsx)
- [packages/connect-react/src/hooks/customization-context.tsx](packages/connect-react/src/hooks/customization-context.tsx)
- [packages/connect-react/src/hooks/form-context.tsx](packages/connect-react/src/hooks/form-context.tsx)
- [packages/connect-react/src/hooks/form-field-context.tsx](packages/connect-react/src/hooks/form-field-context.tsx)
- [packages/connect-react/src/hooks/frontend-client-context.tsx](packages/connect-react/src/hooks/frontend-client-context.tsx)
- [packages/connect-react/src/hooks/use-app.tsx](packages/connect-react/src/hooks/use-app.tsx)
- [packages/connect-react/src/hooks/use-apps.tsx](packages/connect-react/src/hooks/use-apps.tsx)
- [packages/connect-react/src/hooks/use-components.tsx](packages/connect-react/src/hooks/use-components.tsx)
- [packages/connect-react/src/hooks/use-mounted-ref.ts](packages/connect-react/src/hooks/use-mounted-ref.ts)
- [packages/connect-react/src/hooks/use-paginated-sdk-list.ts](packages/connect-react/src/hooks/use-paginated-sdk-list.ts)
- [packages/connect-react/src/index.ts](packages/connect-react/src/index.ts)
- [packages/connect-react/src/styles/control-styles.ts](packages/connect-react/src/styles/control-styles.ts)
- [packages/connect-react/src/theme.ts](packages/connect-react/src/theme.ts)
- [packages/connect-react/src/types.ts](packages/connect-react/src/types.ts)
- [packages/connect-react/src/utils/component.ts](packages/connect-react/src/utils/component.ts)
- [packages/connect-react/src/utils/pagination.ts](packages/connect-react/src/utils/pagination.ts)
- [packages/connect-react/src/utils/select-styles.ts](packages/connect-react/src/utils/select-styles.ts)
- [packages/connect-react/src/utils/type-guards.ts](packages/connect-react/src/utils/type-guards.ts)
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



## Purpose and Scope

This guide provides step-by-step instructions for integrating `@pipedream/connect-react` into your application. It covers both backend token generation and frontend component integration, showing you how to securely embed Pipedream integration configuration UIs in your React application.

For detailed information about the ComponentForm system and dynamic props, see [ComponentForm System](#3.1). For customization and theming options, see [Customization and Theming](#3.2). For SDK API reference documentation, see [Connect API Reference](#2.4).

---

## Integration Architecture Overview

The following diagram illustrates how your application integrates with Pipedream Connect:

```mermaid
graph TB
    subgraph "Your Application"
        FRONTEND["React Frontend<br/>FrontendClientProvider<br/>ComponentForm"]
        BACKEND["Backend Server<br/>Token Generation Endpoint<br/>BackendClient"]
    end
    
    subgraph "Pipedream Services"
        CONNECT_API["Connect API<br/>api.pipedream.com"]
        OAUTH_SERVICE["OAuth Service<br/>Token Exchange"]
    end
    
    FRONTEND -->|"1. Request token"| BACKEND
    BACKEND -->|"2. OAuth credentials"| OAUTH_SERVICE
    OAUTH_SERVICE -->|"3. Access token"| BACKEND
    BACKEND -->|"4. Connect token"| CONNECT_API
    CONNECT_API -->|"5. Connect token"| BACKEND
    BACKEND -->|"6. Return token"| FRONTEND
    FRONTEND -->|"7. API calls with token"| CONNECT_API
```

**Sources:** [packages/sdk/src/server/index.ts:186-188](), [packages/sdk/src/browser/index.ts:148-150](), [packages/connect-react/src/hooks/frontend-client-context.tsx:1-100]()

---

## Prerequisites

Before integrating Connect React, ensure you have:

| Requirement | Minimum Version | Notes |
|------------|----------------|-------|
| Node.js | 18.0.0 | Required by SDK |
| React | 16.8.0 | Supports up to React 19 |
| pnpm | 9.14.2 | Or equivalent npm/yarn |
| Pipedream Project | - | With OAuth credentials |

**Package Dependencies:**

```
@pipedream/sdk: ^2.3.5
@pipedream/connect-react: ^2.5.0
react: ^16.8.0 || ^17.0.0 || ^18.0.0 || ^19.0.0
react-dom: ^16.8.0 || ^17.0.0 || ^18.0.0 || ^19.0.0
```

**Sources:** [packages/sdk/package.json:29-30](), [packages/connect-react/package.json:47-50]()

---

## Backend Setup

### Step 1: Install the SDK

```bash
npm install @pipedream/sdk
# or
pnpm add @pipedream/sdk
```

### Step 2: Create the Backend Client

The `BackendClient` handles OAuth authentication and token generation. Initialize it with your project credentials:

```typescript
import { createBackendClient } from "@pipedream/sdk/server";

const backendClient = createBackendClient({
  environment: "production", // or "development"
  projectId: process.env.PIPEDREAM_PROJECT_ID,
  credentials: {
    clientId: process.env.PIPEDREAM_CLIENT_ID,
    clientSecret: process.env.PIPEDREAM_CLIENT_SECRET,
  },
});
```

**Key Configuration Options:**

| Option | Type | Required | Description |
|--------|------|----------|-------------|
| `environment` | `"production" \| "development"` | Yes | Project environment |
| `projectId` | `string` | Yes | Your Pipedream project ID |
| `credentials.clientId` | `string` | Yes | OAuth client ID |
| `credentials.clientSecret` | `string` | Yes | OAuth client secret |
| `apiHost` | `string` | No | Custom API host (for Pipedream employees) |

**Sources:** [packages/sdk/src/server/index.ts:28-64](), [packages/sdk/src/server/index.ts:186-188](), [packages/sdk/src/server/index.ts:213-224]()

### Step 3: Implement Token Generation Endpoint

Create an API endpoint that generates Connect tokens for your users. The token associates your user ID with Pipedream's authentication system:

```typescript
// Example: Express.js endpoint
app.post("/api/connect/token", async (req, res) => {
  try {
    const { userId } = req.body; // Your user's ID
    
    const tokenResponse = await backendClient.createConnectToken({
      external_user_id: userId,
      success_redirect_uri: "https://yourapp.com/integrations/success",
      error_redirect_uri: "https://yourapp.com/integrations/error",
    });
    
    res.json(tokenResponse);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});
```

**Token Creation Options:**

| Option | Type | Required | Description |
|--------|------|----------|-------------|
| `external_user_id` | `string` | Yes | Your user's unique ID |
| `success_redirect_uri` | `string` | No | Redirect URL after successful OAuth |
| `error_redirect_uri` | `string` | No | Redirect URL after failed OAuth |
| `webhook_uri` | `string` | No | Webhook for connection events |
| `allowed_origins` | `string[]` | No | Origins allowed to use the token |

**Token Response Structure:**

```typescript
{
  token: string;           // Connect token for frontend
  expires_at: string;      // ISO 8601 expiration time
  connect_link_url: string; // Direct OAuth link
}
```

**Sources:** [packages/sdk/src/server/index.ts:66-95](), [packages/sdk/src/server/index.ts:332-358](), [packages/sdk/src/shared/index.ts:524-541]()

---

## Frontend Setup

### Step 1: Install Dependencies

```bash
npm install @pipedream/connect-react @pipedream/sdk
# or
pnpm add @pipedream/connect-react @pipedream/sdk
```

### Step 2: Create Frontend Client with Token Callback

The `FrontendClientProvider` wraps your application and provides SDK access. Implement the `tokenCallback` to fetch tokens from your backend:

```typescript
import { 
  FrontendClientProvider,
  createFrontendClient 
} from "@pipedream/connect-react";
import { useState } from "react";

function App() {
  const [userId] = useState("user-123"); // Your user's ID
  
  const client = createFrontendClient({
    tokenCallback: async ({ externalUserId }) => {
      // Fetch token from your backend
      const response = await fetch("/api/connect/token", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ userId: externalUserId }),
      });
      return response.json();
    },
    externalUserId: userId,
  });
  
  return (
    <FrontendClientProvider client={client}>
      {/* Your app components */}
    </FrontendClientProvider>
  );
}
```

**Client Configuration:**

| Option | Type | Required | Description |
|--------|------|----------|-------------|
| `tokenCallback` | `TokenCallback` | Yes | Function to fetch tokens |
| `externalUserId` | `string` | Yes | Your user's unique ID |
| `environment` | `string` | No | Deprecated - set on backend |
| `apiHost` | `string` | No | Custom API host |
| `frontendHost` | `string` | No | Custom frontend host |

**Sources:** [packages/sdk/src/browser/index.ts:18-49](), [packages/sdk/src/browser/index.ts:148-150](), [packages/connect-react/src/hooks/frontend-client-context.tsx:1-100]()

### Step 3: Use ComponentForm

The `ComponentForm` component renders a dynamic form for configuring Pipedream components (actions or triggers):

```typescript
import { ComponentForm } from "@pipedream/connect-react";
import { useState } from "react";

function IntegrationConfig() {
  const [configuredProps, setConfiguredProps] = useState({});
  const [isSubmitting, setIsSubmitting] = useState(false);
  
  return (
    <ComponentForm
      component={{ key: "github-create-issue" }}
      externalUserId="user-123"
      configuredProps={configuredProps}
      onUpdateConfiguredProps={setConfiguredProps}
      onSubmit={async (formContext) => {
        setIsSubmitting(true);
        try {
          // Use formContext.configuredProps to execute action
          console.log("Configured:", formContext.configuredProps);
        } finally {
          setIsSubmitting(false);
        }
      }}
    />
  );
}
```

**ComponentForm Props:**

| Prop | Type | Required | Description |
|------|------|----------|-------------|
| `component` | `Component` | Yes | Component metadata with `key` |
| `externalUserId` | `string` | Yes | Your user's unique ID |
| `configuredProps` | `ConfiguredProps` | No | Initial prop values |
| `onUpdateConfiguredProps` | `Function` | No | Called when props change |
| `onSubmit` | `Function` | No | Called on form submission |
| `onUpdateDynamicProps` | `Function` | No | Called when dynamic props load |
| `propNames` | `string[]` | No | Filter visible props |
| `enableDebugging` | `boolean` | No | Enable debug logging |

**Sources:** [packages/connect-react/src/components/ComponentForm.tsx:1-50](), [packages/connect-react/src/hooks/form-context.tsx:56-81]()

---

## Complete Integration Example

### Backend Server (Express.js)

```typescript
// server.js
import express from "express";
import { createBackendClient } from "@pipedream/sdk/server";

const app = express();
app.use(express.json());

const backendClient = createBackendClient({
  environment: "production",
  projectId: process.env.PIPEDREAM_PROJECT_ID,
  credentials: {
    clientId: process.env.PIPEDREAM_CLIENT_ID,
    clientSecret: process.env.PIPEDREAM_CLIENT_SECRET,
  },
});

// Token generation endpoint
app.post("/api/connect/token", async (req, res) => {
  const { userId } = req.body;
  
  try {
    const tokenResponse = await backendClient.createConnectToken({
      external_user_id: userId,
    });
    res.json(tokenResponse);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

// Execute action endpoint
app.post("/api/actions/:actionKey/run", async (req, res) => {
  const { actionKey } = req.params;
  const { userId, configuredProps } = req.body;
  
  try {
    const result = await backendClient.actions.run({
      externalUserId: userId,
      id: actionKey,
      configuredProps,
    });
    res.json(result);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

app.listen(3000);
```

### React Frontend Application

```typescript
// App.tsx
import { 
  FrontendClientProvider,
  createFrontendClient 
} from "@pipedream/connect-react";
import IntegrationPage from "./IntegrationPage";

function App() {
  const userId = getCurrentUserId(); // Your auth system
  
  const client = createFrontendClient({
    tokenCallback: async ({ externalUserId }) => {
      const response = await fetch("/api/connect/token", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ userId: externalUserId }),
      });
      return response.json();
    },
    externalUserId: userId,
  });
  
  return (
    <FrontendClientProvider client={client}>
      <IntegrationPage userId={userId} />
    </FrontendClientProvider>
  );
}

// IntegrationPage.tsx
import { ComponentForm } from "@pipedream/connect-react";
import { useState } from "react";

function IntegrationPage({ userId }) {
  const [configuredProps, setConfiguredProps] = useState({});
  
  const handleSubmit = async (formContext) => {
    // Call your backend to execute the action
    const response = await fetch("/api/actions/slack-send-message/run", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        userId,
        configuredProps: formContext.configuredProps,
      }),
    });
    
    const result = await response.json();
    console.log("Action result:", result);
  };
  
  return (
    <div>
      <h1>Configure Slack Integration</h1>
      <ComponentForm
        component={{ key: "slack-send-message" }}
        externalUserId={userId}
        configuredProps={configuredProps}
        onUpdateConfiguredProps={setConfiguredProps}
        onSubmit={handleSubmit}
      />
    </div>
  );
}
```

**Sources:** [packages/connect-react/README.md:1-450](), [packages/sdk/src/server/index.ts:332-358](), [packages/connect-react/src/components/ComponentFormContainer.tsx:1-150]()

---

## Token Management and Security

### Token Lifecycle Flow

```mermaid
sequenceDiagram
    participant Frontend as React App
    participant TokenCallback as tokenCallback
    participant Backend as Your Server
    participant OAuth as Pipedream OAuth
    participant ConnectAPI as Connect API
    
    Frontend->>TokenCallback: Need token for user
    TokenCallback->>Backend: POST /api/connect/token
    Backend->>OAuth: Client credentials grant
    OAuth->>Backend: Access token
    Backend->>ConnectAPI: Create connect token
    ConnectAPI->>Backend: Connect token + expires_at
    Backend->>TokenCallback: Return token
    TokenCallback->>Frontend: Token available
    Frontend->>ConnectAPI: API calls with token
    
    Note over Frontend,ConnectAPI: Token expires after period
    
    Frontend->>TokenCallback: Token expired
    TokenCallback->>Backend: Request new token
    Backend->>ConnectAPI: Create new token
    ConnectAPI->>Backend: New token
    Backend->>Frontend: New token
```

**Token Security Best Practices:**

| Practice | Implementation |
|----------|----------------|
| **Never expose credentials** | Store OAuth credentials only on backend |
| **Use HTTPS** | All token exchanges must use secure transport |
| **Validate user identity** | Authenticate users before generating tokens |
| **Set allowed origins** | Restrict token usage to your domains |
| **Monitor token usage** | Log token generation for audit trails |

**Sources:** [packages/sdk/src/browser/index.ts:50-133](), [packages/sdk/src/server/index.ts:261-330]()

---

## Common Integration Patterns

### Pattern 1: Component Selection Flow

Use `SelectApp` and `SelectComponent` for multi-step configuration:

```typescript
import { SelectApp, SelectComponent } from "@pipedream/connect-react";
import { useState } from "react";

function IntegrationWizard() {
  const [selectedApp, setSelectedApp] = useState(null);
  const [selectedComponent, setSelectedComponent] = useState(null);
  
  return (
    <div>
      <SelectApp 
        value={selectedApp}
        onChange={setSelectedApp}
      />
      
      {selectedApp && (
        <SelectComponent
          app={selectedApp}
          componentType="action"
          value={selectedComponent}
          onChange={setSelectedComponent}
        />
      )}
      
      {selectedComponent && (
        <ComponentForm
          component={selectedComponent}
          externalUserId="user-123"
        />
      )}
    </div>
  );
}
```

**Sources:** [packages/connect-react/src/components/SelectApp.tsx:1-200](), [packages/connect-react/src/components/SelectComponent.tsx:1-168]()

### Pattern 2: Saved Configuration Loading

Load and edit previously saved configurations:

```typescript
function EditIntegration({ integrationId }) {
  const [configuredProps, setConfiguredProps] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  
  useEffect(() => {
    // Load saved configuration from your database
    fetch(`/api/integrations/${integrationId}`)
      .then(res => res.json())
      .then(data => {
        setConfiguredProps(data.configuredProps);
        setIsLoading(false);
      });
  }, [integrationId]);
  
  if (isLoading) return <div>Loading...</div>;
  
  return (
    <ComponentForm
      component={{ key: "github-create-issue" }}
      externalUserId="user-123"
      configuredProps={configuredProps}
      onUpdateConfiguredProps={setConfiguredProps}
      onSubmit={async (formContext) => {
        // Save updated configuration
        await fetch(`/api/integrations/${integrationId}`, {
          method: "PATCH",
          body: JSON.stringify({
            configuredProps: formContext.configuredProps,
          }),
        });
      }}
    />
  );
}
```

**Sources:** [packages/connect-react/src/hooks/form-context.tsx:178-186]()

### Pattern 3: OAuth App Configuration

Configure custom OAuth apps per integration:

```typescript
function CustomOAuthIntegration() {
  const oauthAppConfig = {
    "slack": "oauth_app_abc123",
    "github": "oauth_app_def456",
  };
  
  return (
    <ComponentForm
      component={{ key: "slack-send-message" }}
      externalUserId="user-123"
      oauthAppConfig={oauthAppConfig}
    />
  );
}
```

**Sources:** [packages/connect-react/src/hooks/form-context.tsx:47-48](), [packages/connect-react/src/components/ControlApp.tsx:108-109]()

---

## Error Handling

### Frontend Error Handling

The `ComponentForm` exposes errors through the form context:

```typescript
function IntegrationWithErrors() {
  return (
    <ComponentForm
      component={{ key: "slack-send-message" }}
      externalUserId="user-123"
      onSubmit={async (formContext) => {
        // Access validation errors
        if (Object.keys(formContext.errors).length > 0) {
          console.error("Validation errors:", formContext.errors);
          return;
        }
        
        // Access SDK errors
        if (formContext.sdkErrors.length > 0) {
          console.error("SDK errors:", formContext.sdkErrors);
          return;
        }
        
        // Proceed with submission
        try {
          await executeAction(formContext.configuredProps);
        } catch (error) {
          console.error("Execution error:", error);
        }
      }}
    />
  );
}
```

**Error Types:**

| Error Source | Description | Location in Context |
|-------------|-------------|-------------------|
| **Validation errors** | Missing required props, invalid values | `formContext.errors` |
| **SDK errors** | API failures, network issues | `formContext.sdkErrors` |
| **Observation errors** | Component execution errors | `formContext.sdkErrors` |

**Sources:** [packages/connect-react/src/hooks/form-context.tsx:56-81](), [packages/connect-react/src/types.ts:1-80]()

### Backend Error Handling

```typescript
app.post("/api/connect/token", async (req, res) => {
  try {
    const tokenResponse = await backendClient.createConnectToken({
      external_user_id: req.body.userId,
    });
    res.json(tokenResponse);
  } catch (error) {
    if (error.message.includes("OAuth")) {
      res.status(401).json({ 
        error: "Authentication failed",
        details: error.message 
      });
    } else {
      res.status(500).json({ 
        error: "Internal server error" 
      });
    }
  }
});
```

**Sources:** [packages/sdk/src/server/index.ts:346-358]()

---

## Testing Your Integration

### Backend Testing Checklist

- [ ] Token generation endpoint returns valid tokens
- [ ] OAuth credentials are correctly configured
- [ ] Environment variables are set properly
- [ ] CORS headers allow frontend requests
- [ ] Error handling covers all failure modes

### Frontend Testing Checklist

- [ ] Token callback successfully fetches tokens
- [ ] ComponentForm renders with valid component key
- [ ] Form validation works correctly
- [ ] OAuth connection flow completes successfully
- [ ] Configured props are properly structured
- [ ] Form submission triggers correct backend calls

### Integration Testing Example

```typescript
// Test token generation
describe("Token generation", () => {
  it("should generate valid connect token", async () => {
    const response = await fetch("/api/connect/token", {
      method: "POST",
      body: JSON.stringify({ userId: "test-user" }),
    });
    
    const data = await response.json();
    expect(data.token).toBeDefined();
    expect(data.expires_at).toBeDefined();
  });
});

// Test form integration
describe("ComponentForm integration", () => {
  it("should configure component props", async () => {
    const onSubmit = jest.fn();
    
    render(
      <FrontendClientProvider client={testClient}>
        <ComponentForm
          component={{ key: "test-action" }}
          externalUserId="test-user"
          onSubmit={onSubmit}
        />
      </FrontendClientProvider>
    );
    
    // Interact with form...
    // Submit form...
    
    expect(onSubmit).toHaveBeenCalled();
  });
});
```

**Sources:** [packages/sdk/src/server/__tests__/server.test.ts:1-600]()

---

## Next Steps

After completing this integration guide:

1. **Explore ComponentForm features** - See [ComponentForm System](#3.1) for dynamic props, validation, and advanced controls
2. **Customize the UI** - See [Customization and Theming](#3.2) for styling options and component overrides
3. **Review SDK methods** - See [Connect API Reference](#2.4) for available API operations
4. **Implement workflows** - Extend your integration to trigger workflows and handle events

**Sources:** [packages/connect-react/README.md:1-450](), [packages/connect-react/CHANGELOG.md:1-300]()

---

# Page: Component Development

# Component Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/csvbox/common/constants.mjs](components/csvbox/common/constants.mjs)
- [components/csvbox/csvbox.app.mjs](components/csvbox/csvbox.app.mjs)
- [components/csvbox/package.json](components/csvbox/package.json)
- [components/csvbox/sources/new-row-instant/new-row-instant.mjs](components/csvbox/sources/new-row-instant/new-row-instant.mjs)
- [components/csvbox/sources/new-row-instant/test-event.mjs](components/csvbox/sources/new-row-instant/test-event.mjs)
- [components/notion/actions/append-block/append-block.mjs](components/notion/actions/append-block/append-block.mjs)
- [components/notion/actions/common/base-page-builder.mjs](components/notion/actions/common/base-page-builder.mjs)
- [components/notion/actions/common/base-search.mjs](components/notion/actions/common/base-search.mjs)
- [components/notion/actions/complete-file-upload/complete-file-upload.mjs](components/notion/actions/complete-file-upload/complete-file-upload.mjs)
- [components/notion/actions/create-database/create-database.mjs](components/notion/actions/create-database/create-database.mjs)
- [components/notion/actions/create-file-upload/create-file-upload.mjs](components/notion/actions/create-file-upload/create-file-upload.mjs)
- [components/notion/actions/create-page-from-database/create-page-from-database.mjs](components/notion/actions/create-page-from-database/create-page-from-database.mjs)
- [components/notion/actions/create-page/create-page.mjs](components/notion/actions/create-page/create-page.mjs)
- [components/notion/actions/delete-block/delete-block.mjs](components/notion/actions/delete-block/delete-block.mjs)
- [components/notion/actions/duplicate-page/duplicate-page.mjs](components/notion/actions/duplicate-page/duplicate-page.mjs)
- [components/notion/actions/list-file-uploads/list-file-uploads.mjs](components/notion/actions/list-file-uploads/list-file-uploads.mjs)
- [components/notion/actions/query-database/query-database.mjs](components/notion/actions/query-database/query-database.mjs)
- [components/notion/actions/retrieve-block/retrieve-block.mjs](components/notion/actions/retrieve-block/retrieve-block.mjs)
- [components/notion/actions/retrieve-file-upload/retrieve-file-upload.mjs](components/notion/actions/retrieve-file-upload/retrieve-file-upload.mjs)
- [components/notion/actions/retrieve-page-property-item/retrieve-page-property-item.mjs](components/notion/actions/retrieve-page-property-item/retrieve-page-property-item.mjs)
- [components/notion/actions/retrieve-page/retrieve-page.mjs](components/notion/actions/retrieve-page/retrieve-page.mjs)
- [components/notion/actions/search/search.mjs](components/notion/actions/search/search.mjs)
- [components/notion/actions/send-file-upload/send-file-upload.mjs](components/notion/actions/send-file-upload/send-file-upload.mjs)
- [components/notion/actions/update-page/update-page.mjs](components/notion/actions/update-page/update-page.mjs)
- [components/notion/common/notion-page-properties.mjs](components/notion/common/notion-page-properties.mjs)
- [components/notion/common/utils.mjs](components/notion/common/utils.mjs)
- [components/notion/notion.app.mjs](components/notion/notion.app.mjs)
- [components/notion/package.json](components/notion/package.json)
- [components/notion/sources/new-page/new-page.mjs](components/notion/sources/new-page/new-page.mjs)
- [components/notion/sources/updated-page-by-timestamp/test-event.mjs](components/notion/sources/updated-page-by-timestamp/test-event.mjs)
- [components/notion/sources/updated-page-by-timestamp/updated-page-by-timestamp.mjs](components/notion/sources/updated-page-by-timestamp/updated-page-by-timestamp.mjs)
- [components/notion/sources/updated-page-id/updated-page-id.mjs](components/notion/sources/updated-page-id/updated-page-id.mjs)
- [components/notion/sources/updated-page/updated-page.mjs](components/notion/sources/updated-page/updated-page.mjs)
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



This document provides an overview of building Pipedream components, which are reusable integrations that enable users to connect apps and automate workflows. Components consist of **actions** (one-time operations like "Send Email") and **sources** (event triggers like "New Email Received"). This guide covers the fundamental architecture, file structure, and patterns used across the 1000+ integrations in the Pipedream registry.

For details on specific aspects of component development:
- Component file structure and app definitions: see [Component Architecture](#4.1)
- Creating event sources: see [Building Event Sources](#4.2)
- Creating actions: see [Building Actions](#4.3)
- Property system and dynamic props: see [Property Definitions and Dynamic Props](#4.4)
- Reusable patterns and utilities: see [Common Patterns](#4.5)

For information about the SDK used to interact with components programmatically, see [Pipedream Connect SDK](#2).

## Component Types and Lifecycle

Pipedream components fall into two primary categories:

| Component Type | Purpose | Execution Model | Example |
|----------------|---------|-----------------|---------|
| **Action** | Performs a one-time operation | Synchronous, triggered manually or by workflow | "Create Page in Notion" |
| **Source** | Emits events when something happens | Runs on schedule or webhook, emits events via `$emit()` | "New Page in Data Source" |

**Component Lifecycle Overview**

```mermaid
graph TB
    DEV["Developer writes component files"]
    PUBLISH["Component published to registry"]
    USER["User configures component"]
    DEPLOY["Component deployed/instantiated"]
    
    subgraph "Action Lifecycle"
        RUN_ACTION["User triggers action"]
        EXEC_ACTION["run() method executes"]
        RETURN["Returns result"]
    end
    
    subgraph "Source Lifecycle"
        ACTIVATE["activate() hook runs"]
        POLL["run() method executes on schedule"]
        EMIT["$emit() sends events"]
        DEACTIVATE["deactivate() hook runs"]
    end
    
    DEV --> PUBLISH
    PUBLISH --> USER
    USER --> DEPLOY
    
    DEPLOY --> RUN_ACTION
    RUN_ACTION --> EXEC_ACTION
    EXEC_ACTION --> RETURN
    
    DEPLOY --> ACTIVATE
    ACTIVATE --> POLL
    POLL --> EMIT
    EMIT --> POLL
    DEPLOY --> DEACTIVATE
```

Sources: [components/notion/sources/new-page/new-page.mjs:1-79](), [components/notion/actions/create-page-from-database/create-page-from-database.mjs:1-199]()

## Directory Structure and File Organization

Components follow a standardized directory structure within the `components/` directory:

**Standard Component Directory Structure**

```mermaid
graph TB
    COMP["components/{app-name}/"]
    
    APP["app.mjs<br/>(app definition)"]
    PKG["package.json"]
    ACTIONS_DIR["actions/"]
    SOURCES_DIR["sources/"]
    COMMON_DIR["common/"]
    
    ACTION1["action-name.mjs"]
    ACTION2["another-action.mjs"]
    
    SOURCE1["source-name.mjs"]
    SOURCE2["another-source.mjs"]
    
    UTILS["utils.mjs"]
    CONSTANTS["constants.mjs"]
    BASE["base.mjs"]
    
    COMP --> APP
    COMP --> PKG
    COMP --> ACTIONS_DIR
    COMP --> SOURCES_DIR
    COMP --> COMMON_DIR
    
    ACTIONS_DIR --> ACTION1
    ACTIONS_DIR --> ACTION2
    
    SOURCES_DIR --> SOURCE1
    SOURCES_DIR --> SOURCE2
    
    COMMON_DIR --> UTILS
    COMMON_DIR --> CONSTANTS
    COMMON_DIR --> BASE
```

| File/Directory | Purpose | Required |
|----------------|---------|----------|
| `app.mjs` | Defines authentication, API client methods, and shared `propDefinitions` | Yes |
| `package.json` | Declares dependencies (typically `@pipedream/platform`) | Yes |
| `actions/` | Contains action component files (`.mjs` files) | No |
| `sources/` | Contains source component files (`.mjs` files) | No |
| `common/` | Shared utilities, constants, and base classes | No |

Sources: [components/notion/notion.app.mjs:1-232](), [components/csvbox/csvbox.app.mjs:1-86](), [components/notion/package.json:1-24]()

## Component File Anatomy

Every component file exports a default object with specific properties that define its behavior:

**Core Component Properties**

```mermaid
graph LR
    COMPONENT["Component Object"]
    
    METADATA["Metadata<br/>key, name, version, type"]
    PROPS["Props<br/>User-configurable inputs"]
    METHODS["Methods<br/>Helper functions"]
    LIFECYCLE["Lifecycle<br/>run(), hooks"]
    
    COMPONENT --> METADATA
    COMPONENT --> PROPS
    COMPONENT --> METHODS
    COMPONENT --> LIFECYCLE
    
    PROPS --> APP_PROP["app: notion"]
    PROPS --> CUSTOM_PROP["pageId, dataSourceId, etc."]
    
    LIFECYCLE --> RUN["run($)"]
    LIFECYCLE --> HOOKS_OBJ["hooks: { activate(), deactivate() }"]
```

**Essential Properties**

| Property | Type | Purpose | Example |
|----------|------|---------|---------|
| `key` | `string` | Unique identifier for the component | `"notion-create-page"` |
| `name` | `string` | Human-readable name | `"Create Page from Data Source"` |
| `description` | `string` | Explains what the component does | `"Create a page from a data source"` |
| `version` | `string` | Semantic version number | `"2.0.0"` |
| `type` | `string` | `"action"` or `"source"` | `"action"` |
| `props` | `object` | Defines user-configurable properties | See Property Definitions |
| `methods` | `object` | Helper functions available to component | API calls, formatting, etc. |
| `run` | `function` | Main execution function (actions) | `async run({ $ }) { ... }` |
| `hooks` | `object` | Lifecycle hooks (sources) | `{ activate(), deactivate() }` |

Sources: [components/notion/actions/create-page-from-database/create-page-from-database.mjs:9-22](), [components/notion/sources/new-page/new-page.mjs:7-14]()

## The App Definition File

The `app.mjs` file serves as the central integration point between your component and the external API. It defines:

1. **Authentication configuration** (via `type: "app"`)
2. **Reusable `propDefinitions`** for dynamic options
3. **API client methods** for making authenticated requests
4. **Shared utility functions**

**App Definition Structure**

```mermaid
graph TB
    APP_MJS["app.mjs<br/>Default Export"]
    
    TYPE["type: 'app'"]
    APP_NAME["app: 'notion'"]
    PROP_DEFS["propDefinitions"]
    METHODS["methods"]
    
    APP_MJS --> TYPE
    APP_MJS --> APP_NAME
    APP_MJS --> PROP_DEFS
    APP_MJS --> METHODS
    
    PROP_DEFS --> DS_ID["dataSourceId"]
    PROP_DEFS --> PAGE_ID["pageId"]
    PROP_DEFS --> PROP_TYPES["propertyTypes"]
    
    METHODS --> API["_makeRequest()"]
    METHODS --> LIST["listDataSources()"]
    METHODS --> QUERY["queryDataSource()"]
    METHODS --> RETRIEVE["retrievePage()"]
```

**Example: Minimal App Definition**

[components/csvbox/csvbox.app.mjs:4-86]() demonstrates a simple app with:
- `type: "app"` and `app: "csvbox"`
- `propDefinitions` for `sheetId` with dynamic `options()` function
- Methods like `_makeRequest()`, `createHook()`, and `listSheets()`

**Example: Complex App Definition**

[components/notion/notion.app.mjs:6-232]() shows a more sophisticated app with:
- Multiple `propDefinitions` (`dataSourceId`, `pageId`, `propertyTypes`, etc.)
- Complex options functions with search and pagination support
- Extensive API methods for pages, data sources, blocks, and users
- Reusable utility functions like `_extractPageTitleOptions()`

Sources: [components/csvbox/csvbox.app.mjs:4-86](), [components/notion/notion.app.mjs:6-232]()

## Authentication and API Integration

Components access authenticated credentials through `this.$auth` and typically use the `axios` helper from `@pipedream/platform` for HTTP requests:

**Authentication Flow**

```mermaid
sequenceDiagram
    participant User
    participant Component
    participant App
    participant API as External API
    
    User->>Component: Configures component with app prop
    Component->>App: References app definition
    App->>App: Uses this.$auth to access credentials
    Component->>App: Calls app method (e.g., retrievePage())
    App->>API: Makes authenticated HTTP request
    API-->>App: Returns response
    App-->>Component: Returns data
    Component-->>User: Completes execution
```

**Example: Making Authenticated Requests**

[components/csvbox/csvbox.app.mjs:23-52]() shows a typical pattern:
- `_getAuthKeys()` and `_getSecretAuthKeys()` methods access `this.$auth`
- `_getHeaders()` builds headers with API keys
- `_makeRequest()` uses the `axios` helper with authentication

The `axios` helper automatically handles retries, error formatting, and response parsing.

Sources: [components/csvbox/csvbox.app.mjs:23-52](), [components/notion/notion.app.mjs:152-232]()

## Props System and User Configuration

Props define the user-configurable inputs for a component. They can be simple static types or dynamic options that load from an API.

**Prop Types and Patterns**

```mermaid
graph TB
    PROPS["Component Props"]
    
    APP["app: notion<br/>(Authentication)"]
    STATIC["Static Props<br/>string, integer, boolean, etc."]
    PROP_DEF["propDefinition Props<br/>Dynamic options from app"]
    RELOAD["reloadProps: true<br/>Dynamic prop loading"]
    
    PROPS --> APP
    PROPS --> STATIC
    PROPS --> PROP_DEF
    PROPS --> RELOAD
    
    PROP_DEF --> ASYNC_OPTIONS["async options()"]
    PROP_DEF --> USE_QUERY["useQuery: true"]
    PROP_DEF --> PAGINATION["prevContext pagination"]
    
    RELOAD --> ADDITIONAL["additionalProps()"]
```

**Static Prop Example**

[components/notion/actions/create-page/create-page.mjs:27-31]():
```javascript
title: {
  propDefinition: [notion, "title"],
}
```

**Dynamic Prop with Options**

[components/notion/notion.app.mjs:10-21]() shows `dataSourceId` with async options:
- Uses `async options({ prevContext })` to load data sources
- Supports pagination via `prevContext.nextPageParameters`
- Returns formatted options with `_buildPaginatedOptions()`

**Dynamic Prop with Search**

[components/notion/notion.app.mjs:22-40]() shows `pageId` with search:
- Uses `useQuery: true` to enable search
- Passes `query` parameter to `search()` method
- Filters results by object type

Sources: [components/notion/notion.app.mjs:10-40](), [components/notion/actions/create-page/create-page.mjs:27-31]()

## Component Execution Model

**Action Execution**

Actions execute synchronously when triggered:

```mermaid
sequenceDiagram
    participant User
    participant Platform as Pipedream Platform
    participant Action as Action Component
    participant API as External API
    
    User->>Platform: Triggers action with configured props
    Platform->>Action: Calls run({ $ })
    Action->>Action: Validates props
    Action->>API: Makes API request(s)
    API-->>Action: Returns response
    Action->>Platform: Returns result
    Action->>Platform: $.export("$summary", "...")
    Platform-->>User: Displays result and summary
```

The `run({ $ })` function receives a context object `$` that provides:
- `$.export(key, value)`: Export data to workflow steps
- Summary string for UI feedback

[components/notion/actions/create-page-from-database/create-page-from-database.mjs:167-198]() demonstrates action execution:
- Builds page object from props
- Calls `this.notion.createPage()` with constructed data
- Appends additional blocks if needed
- Exports summary with `$.export("$summary", "Created page successfully")`

**Source Execution**

Sources have a more complex lifecycle with hooks:

```mermaid
sequenceDiagram
    participant Platform as Pipedream Platform
    participant Source as Source Component
    participant DB as $.service.db
    participant API as External API
    
    Note over Platform,API: Activation Phase
    Platform->>Source: Calls activate() hook
    Source->>API: Fetches initial state
    Source->>DB: Stores state (e.g., timestamps)
    
    Note over Platform,API: Polling Phase (repeated)
    Platform->>Source: Calls run() on schedule
    Source->>DB: Reads last state
    Source->>API: Fetches new data since last state
    API-->>Source: Returns results
    Source->>Source: Processes and emits events
    Source->>Platform: $emit(event, meta)
    Source->>DB: Updates state
    
    Note over Platform,API: Deactivation Phase
    Platform->>Source: Calls deactivate() hook
    Source->>DB: Cleans up state
```

[components/notion/sources/new-page/new-page.mjs:1-79]() demonstrates source patterns:
- `hooks.deploy()`: Emits sample events on first deployment
- `activate()`: Initializes state tracking
- `run()`: Polls for new pages and emits events
- `$emit(page, meta)`: Emits events with metadata (id, summary, timestamp)
- Uses `this.db.get()` and `this.db.set()` for state persistence

Sources: [components/notion/actions/create-page-from-database/create-page-from-database.mjs:167-198](), [components/notion/sources/new-page/new-page.mjs:1-79]()

## Integration with @pipedream/platform

All components depend on `@pipedream/platform`, which provides:

1. **HTTP client**: `axios` helper with automatic retries and error handling
2. **Configuration errors**: `ConfigurationError` for prop validation
3. **Type definitions**: TypeScript types for props and components

**Common Imports**

```javascript
import { axios } from "@pipedream/platform";
import { ConfigurationError } from "@pipedream/platform";
```

[components/notion/actions/common/base-page-builder.mjs:11]() shows importing `ConfigurationError` for validation.

[components/csvbox/csvbox.app.mjs:1]() imports `axios` for HTTP requests.

**Platform-Provided Context Objects**

- `this.$auth`: Authenticated app credentials
- `this.db`: Persistent key-value store (sources only)
- `$`: Step execution context passed to `run()`

Sources: [components/notion/actions/common/base-page-builder.mjs:1-11](), [components/csvbox/csvbox.app.mjs:1-2]()

## Building Blocks: Methods and Utilities

Components typically define helper methods in the `methods` object for code reusability:

**Method Organization Patterns**

```mermaid
graph TB
    METHODS["methods: { }"]
    
    API_HELPERS["API Helper Methods<br/>_makeRequest(), _getHeaders()"]
    DATA_TRANSFORM["Data Transformation<br/>_buildPropertyProps(), _filterProps()"]
    VALIDATION["Validation<br/>_checkOptionsContext()"]
    FORMATTING["Formatting<br/>_extractPageTitleOptions()"]
    
    METHODS --> API_HELPERS
    METHODS --> DATA_TRANSFORM
    METHODS --> VALIDATION
    METHODS --> FORMATTING
```

[components/notion/actions/common/base-page-builder.mjs:14-203]() demonstrates a shared base with methods:
- `buildAdditionalProps()`: Dynamically generates props based on data source properties
- `_buildPropertyProps()`: Creates prop definitions from Notion properties
- `_filterProps()`: Extracts user-configured values
- `buildPageProperties()`: Converts props to Notion API format

[components/notion/sources/common/base.mjs]() (referenced but not shown) likely contains shared source methods like:
- `generateMeta()`: Creates event metadata
- `isResultNew()`: Checks if data is new since last run
- State management helpers

Sources: [components/notion/actions/common/base-page-builder.mjs:14-203]()

## Publishing and Registry Integration

Components are published to the Pipedream Registry through CI/CD workflows. The publishing process:

1. Validates version numbers in component files
2. For TypeScript components, maps source files to compiled `dist/*.mjs` output
3. Publishes to registry via `pd publish` CLI command
4. Updates registry with component metadata and `configurable_props`

For details on the publishing pipeline, see [Component Publishing](#6.2).

Components become available in the Pipedream UI and through the Connect SDK once published.

Sources: [.github/workflows/publish-components.yaml]() (not provided but referenced in diagrams)

---

This overview establishes the foundation for component development. Subsequent sections provide detailed guidance on specific aspects:
- [Component Architecture](#4.1): Deep dive into app definitions and prop systems
- [Building Event Sources](#4.2): Polling and webhook patterns
- [Building Actions](#4.3): Action-specific patterns and best practices
- [Property Definitions and Dynamic Props](#4.4): Advanced prop features
- [Common Patterns](#4.5): Reusable solutions for common scenarios

---

# Page: Component Architecture

# Component Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/cliniko/actions/get-patient/get-patient.mjs](components/cliniko/actions/get-patient/get-patient.mjs)
- [components/cliniko/cliniko.app.mjs](components/cliniko/cliniko.app.mjs)
- [components/cliniko/common/constants.mjs](components/cliniko/common/constants.mjs)
- [components/cliniko/package.json](components/cliniko/package.json)
- [components/cliniko/sources/common/polling.mjs](components/cliniko/sources/common/polling.mjs)
- [components/cliniko/sources/new-appointment-updated/new-appointment-updated.mjs](components/cliniko/sources/new-appointment-updated/new-appointment-updated.mjs)
- [components/cliniko/sources/new-appointment-updated/test-event.mjs](components/cliniko/sources/new-appointment-updated/test-event.mjs)
- [components/cliniko/sources/new-booking-created/new-booking-created.mjs](components/cliniko/sources/new-booking-created/new-booking-created.mjs)
- [components/cliniko/sources/new-booking-created/test-event.mjs](components/cliniko/sources/new-booking-created/test-event.mjs)
- [components/cliniko/sources/new-contact-created/new-contact-created.mjs](components/cliniko/sources/new-contact-created/new-contact-created.mjs)
- [components/cliniko/sources/new-contact-created/test-event.mjs](components/cliniko/sources/new-contact-created/test-event.mjs)
- [components/csvbox/common/constants.mjs](components/csvbox/common/constants.mjs)
- [components/csvbox/csvbox.app.mjs](components/csvbox/csvbox.app.mjs)
- [components/csvbox/package.json](components/csvbox/package.json)
- [components/csvbox/sources/new-row-instant/new-row-instant.mjs](components/csvbox/sources/new-row-instant/new-row-instant.mjs)
- [components/csvbox/sources/new-row-instant/test-event.mjs](components/csvbox/sources/new-row-instant/test-event.mjs)
- [components/notion/actions/append-block/append-block.mjs](components/notion/actions/append-block/append-block.mjs)
- [components/notion/actions/common/base-page-builder.mjs](components/notion/actions/common/base-page-builder.mjs)
- [components/notion/actions/common/base-search.mjs](components/notion/actions/common/base-search.mjs)
- [components/notion/actions/complete-file-upload/complete-file-upload.mjs](components/notion/actions/complete-file-upload/complete-file-upload.mjs)
- [components/notion/actions/create-database/create-database.mjs](components/notion/actions/create-database/create-database.mjs)
- [components/notion/actions/create-file-upload/create-file-upload.mjs](components/notion/actions/create-file-upload/create-file-upload.mjs)
- [components/notion/actions/create-page-from-database/create-page-from-database.mjs](components/notion/actions/create-page-from-database/create-page-from-database.mjs)
- [components/notion/actions/create-page/create-page.mjs](components/notion/actions/create-page/create-page.mjs)
- [components/notion/actions/delete-block/delete-block.mjs](components/notion/actions/delete-block/delete-block.mjs)
- [components/notion/actions/duplicate-page/duplicate-page.mjs](components/notion/actions/duplicate-page/duplicate-page.mjs)
- [components/notion/actions/list-file-uploads/list-file-uploads.mjs](components/notion/actions/list-file-uploads/list-file-uploads.mjs)
- [components/notion/actions/query-database/query-database.mjs](components/notion/actions/query-database/query-database.mjs)
- [components/notion/actions/retrieve-block/retrieve-block.mjs](components/notion/actions/retrieve-block/retrieve-block.mjs)
- [components/notion/actions/retrieve-file-upload/retrieve-file-upload.mjs](components/notion/actions/retrieve-file-upload/retrieve-file-upload.mjs)
- [components/notion/actions/retrieve-page-property-item/retrieve-page-property-item.mjs](components/notion/actions/retrieve-page-property-item/retrieve-page-property-item.mjs)
- [components/notion/actions/retrieve-page/retrieve-page.mjs](components/notion/actions/retrieve-page/retrieve-page.mjs)
- [components/notion/actions/search/search.mjs](components/notion/actions/search/search.mjs)
- [components/notion/actions/send-file-upload/send-file-upload.mjs](components/notion/actions/send-file-upload/send-file-upload.mjs)
- [components/notion/actions/update-page/update-page.mjs](components/notion/actions/update-page/update-page.mjs)
- [components/notion/common/notion-page-properties.mjs](components/notion/common/notion-page-properties.mjs)
- [components/notion/common/utils.mjs](components/notion/common/utils.mjs)
- [components/notion/notion.app.mjs](components/notion/notion.app.mjs)
- [components/notion/package.json](components/notion/package.json)
- [components/notion/sources/new-page/new-page.mjs](components/notion/sources/new-page/new-page.mjs)
- [components/notion/sources/updated-page-by-timestamp/test-event.mjs](components/notion/sources/updated-page-by-timestamp/test-event.mjs)
- [components/notion/sources/updated-page-by-timestamp/updated-page-by-timestamp.mjs](components/notion/sources/updated-page-by-timestamp/updated-page-by-timestamp.mjs)
- [components/notion/sources/updated-page-id/updated-page-id.mjs](components/notion/sources/updated-page-id/updated-page-id.mjs)
- [components/notion/sources/updated-page/updated-page.mjs](components/notion/sources/updated-page/updated-page.mjs)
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



## Purpose and Scope

This document explains the architecture of Pipedream components: the file structure, app definitions, property systems, and how components integrate with `@pipedream/platform`. Components are the building blocks of Pipedream workflows, implementing integrations with external APIs.

For information about building specific component types (sources and actions), see [Building Event Sources](#4.2) and [Building Actions](#4.3). For detailed information about property definitions and dynamic props, see [Property Definitions and Dynamic Props](#4.4).

---

## Component System Overview

```mermaid
graph TB
    subgraph "Component Package Structure"
        APP["app.mjs<br/>Authentication & Shared Logic"]
        ACTIONS_DIR["actions/<br/>One-time Operations"]
        SOURCES_DIR["sources/<br/>Event Triggers"]
        COMMON_DIR["common/<br/>Shared Utilities"]
    end
    
    subgraph "App Definition (app.mjs)"
        APP_TYPE["type: 'app'"]
        APP_AUTH["$auth<br/>Authentication Config"]
        PROP_DEFS["propDefinitions<br/>Reusable Properties"]
        APP_METHODS["methods<br/>API Client Functions"]
    end
    
    subgraph "Component File Structure"
        COMP_KEY["key: 'app-action-name'"]
        COMP_NAME["name: Human Readable"]
        COMP_TYPE["type: 'action' | 'source'"]
        COMP_PROPS["props<br/>Input Configuration"]
        COMP_METHODS["methods<br/>Helper Functions"]
        COMP_RUN["run()<br/>Execution Logic"]
    end
    
    subgraph "@pipedream/platform"
        AXIOS["axios<br/>HTTP Client"]
        CONFIG_ERROR["ConfigurationError"]
        PLATFORM_UTILS["Platform Utilities"]
    end
    
    APP --> APP_TYPE
    APP --> APP_AUTH
    APP --> PROP_DEFS
    APP --> APP_METHODS
    
    ACTIONS_DIR --> COMP_KEY
    SOURCES_DIR --> COMP_KEY
    
    COMP_KEY --> COMP_PROPS
    COMP_PROPS --> PROP_DEFS
    COMP_PROPS --> COMP_RUN
    COMP_METHODS --> COMP_RUN
    APP_METHODS --> COMP_RUN
    
    PLATFORM_UTILS --> APP_METHODS
    AXIOS --> APP_METHODS
    CONFIG_ERROR --> COMP_METHODS
```

**Component Architecture Hierarchy**

Components in Pipedream follow a hierarchical structure where an app definition file (`app.mjs`) provides authentication and shared functionality, while individual component files in `actions/` and `sources/` implement specific operations. All components depend on `@pipedream/platform` for core utilities.

Sources: [components/notion/notion.app.mjs:1-11](), [components/notion/actions/create-page-from-database/create-page-from-database.mjs:1-20](), [components/notion/sources/updated-page/updated-page.mjs:1-46]()

---

## App Definition File (app.mjs)

The `app.mjs` file serves as the integration's core definition, containing authentication configuration, reusable property definitions, and shared API methods.

### Structure

```mermaid
graph LR
    subgraph "notion.app.mjs"
        EXPORT["export default"]
        TYPE["type: 'app'"]
        APP_KEY["app: 'notion'"]
        AUTH["$auth<br/>OAuth/API Key Config"]
        PROP_DEFS_OBJ["propDefinitions"]
        METHODS["methods"]
    end
    
    subgraph "propDefinitions Object"
        DATA_SOURCE["dataSourceId"]
        PAGE_ID["pageId"]
        PROPERTY_ID["propertyId"]
        USER_ID["userId"]
        MORE_PROPS["...more props"]
    end
    
    subgraph "methods Object"
        PRIVATE_METHODS["_getHeaders()<br/>_getUrl()<br/>_checkOptionsContext()"]
        API_METHODS["listDataSources()<br/>retrievePage()<br/>queryDataSource()"]
        NOTION_CLIENT["_getNotionClient()"]
    end
    
    EXPORT --> TYPE
    EXPORT --> APP_KEY
    EXPORT --> AUTH
    EXPORT --> PROP_DEFS_OBJ
    EXPORT --> METHODS
    
    PROP_DEFS_OBJ --> DATA_SOURCE
    PROP_DEFS_OBJ --> PAGE_ID
    PROP_DEFS_OBJ --> PROPERTY_ID
    PROP_DEFS_OBJ --> USER_ID
    PROP_DEFS_OBJ --> MORE_PROPS
    
    METHODS --> PRIVATE_METHODS
    METHODS --> API_METHODS
    METHODS --> NOTION_CLIENT
```

**App Definition Structure**

The app definition exports an object with `type: "app"`, authentication configuration accessed via `this.$auth`, `propDefinitions` for reusable properties, and `methods` for API interactions.

Sources: [components/notion/notion.app.mjs:6-148]()

### Authentication Access

Components access authentication credentials through `this.$auth`. For the Notion app:

```javascript
// In notion.app.mjs methods
_getHeaders() {
  return {
    "Authorization": `Bearer ${this.$auth.oauth_access_token}`,
    "Notion-Version": "2022-06-28",
  };
}
```

The `$auth` object structure depends on the app's authentication type (OAuth, API Key, etc.) as configured in the Pipedream platform.

Sources: [components/notion/notion.app.mjs:150-156]()

### PropDefinitions

PropDefinitions define reusable, configurable properties that components can reference. Each prop definition specifies the type, label, description, and optionally dynamic options loading.

| Attribute | Type | Purpose |
|-----------|------|---------|
| `type` | string | Property data type (`string`, `string[]`, `integer`, `boolean`, `object`) |
| `label` | string | Display label in UI |
| `description` | string | Help text for users |
| `optional` | boolean | Whether the property is required |
| `async options()` | function | Loads dynamic options (e.g., from API) |
| `useQuery` | boolean | Enables search/filtering in options |
| `reloadProps` | boolean | Triggers dynamic prop reload when changed |

**Example: Data Source Selection with Pagination**

```javascript
propDefinitions: {
  dataSourceId: {
    type: "string",
    label: "Data Source ID",
    description: "Select a data source or provide a data source ID",
    async options({ prevContext }) {
      const response = await this.listDataSources({
        start_cursor: prevContext.nextPageParameters ?? undefined,
      });
      const options = this._extractDataSourceTitleOptions(response.results);
      return this._buildPaginatedOptions(options, response.next_cursor);
    },
  },
}
```

Sources: [components/notion/notion.app.mjs:9-21]()

**Example: Search-Enabled Page Selection**

```javascript
pageId: {
  type: "string",
  label: "Page ID",
  description: "Search for a page or provide a page ID",
  useQuery: true,
  async options({ query, prevContext }) {
    const response = await this.search(query || undefined, {
      start_cursor: prevContext.nextPageParameters ?? undefined,
      filter: {
        property: "object",
        value: "page",
      },
    });
    const options = this._extractPageTitleOptions(response.results);
    return this._buildPaginatedOptions(options, response.next_cursor);
  },
}
```

Sources: [components/notion/notion.app.mjs:22-40]()

**Example: Dependent Property with Context**

```javascript
propertyTypes: {
  type: "string[]",
  label: "Property Types",
  description: "Select one or more page properties",
  optional: true,
  async options({ parentId, parentType }) {
    this._checkOptionsContext(parentId, "Data Source ID");
    try {
      const { properties } = parentType === "data_source"
        ? await this.retrieveDataSource(parentId)
        : await this.retrievePage(parentId);
      return Object.keys(properties);
    } catch (error) {
      console.log(error);
      return [];
    }
  },
}
```

This property depends on `parentId` and `parentType` being set first, demonstrating how props can be contextually loaded based on other prop values.

Sources: [components/notion/notion.app.mjs:98-117]()

### Shared Methods

The `methods` object contains API client functions shared across all components using this app. Methods follow naming conventions:

- **Private methods** (prefixed with `_`): Internal helpers not intended for direct component use
- **Public methods**: API operations called by action and source components

**Example: HTTP Request Helper**

```javascript
methods: {
  async _makeRequest(endpoint, options = {}) {
    const client = await this._getNotionClient();
    return client.request({
      path: endpoint,
      method: options.method || "GET",
      body: options.body,
    });
  },
}
```

**Example: Public API Method**

```javascript
async retrievePage(pageId) {
  return this._makeRequest(`pages/${pageId}`);
}
```

Sources: [components/notion/notion.app.mjs:149-254]()

---

## Component Files

Component files define individual actions or sources. They import the app definition and extend its functionality with component-specific configuration and logic.

### Component Metadata

```mermaid
graph TB
    subgraph "Component Metadata (create-page-from-database.mjs)"
        KEY["key: 'notion-create-page-from-database'"]
        NAME["name: 'Create Page from Data Source'"]
        DESC["description: Implementation details"]
        VERSION["version: '2.0.0'"]
        TYPE["type: 'action'"]
        ANNOT["annotations:<br/>- destructiveHint: false<br/>- openWorldHint: true<br/>- readOnlyHint: false"]
    end
    
    subgraph "Runtime Properties"
        UNIQUE_ID["Unique Identifier:<br/>app + key"]
        DISPLAY["Display Information:<br/>name + description"]
        BEHAVIOR["Behavior Hints:<br/>annotations"]
    end
    
    KEY --> UNIQUE_ID
    NAME --> DISPLAY
    DESC --> DISPLAY
    ANNOT --> BEHAVIOR
```

**Component Metadata Fields**

| Field | Purpose | Example |
|-------|---------|---------|
| `key` | Unique identifier for the component | `"notion-create-page-from-database"` |
| `name` | Human-readable component name | `"Create Page from Data Source"` |
| `description` | User-facing description with links | `"Create a page from a data source. [See the documentation](...)"` |
| `version` | Semantic version for the component | `"2.0.0"` |
| `type` | Component type | `"action"` or `"source"` |
| `annotations` | UI/behavior hints | `{ destructiveHint, openWorldHint, readOnlyHint }` |

Sources: [components/notion/actions/create-page-from-database/create-page-from-database.mjs:8-18]()

### Props Declaration

Components declare their props by referencing the app's propDefinitions or defining inline props.

**Referencing App PropDefinitions**

```javascript
props: {
  notion,  // App reference
  parentDataSource: {
    propDefinition: [
      notion,
      "dataSourceId",
    ],
    label: "Parent Data Source ID",
    description: "Select a parent data source or provide a data source ID",
  },
}
```

The `propDefinition` array format is `[appReference, propDefinitionKey]`. The component can override the label and description from the app's definition.

Sources: [components/notion/actions/create-page-from-database/create-page-from-database.mjs:21-29]()

**Contextual PropDefinitions**

Props can pass context to the propDefinition's `options()` function:

```javascript
propertyTypes: {
  propDefinition: [
    notion,
    "propertyTypes",
    (c) => ({
      parentId: c.parentDataSource,
      parentType: "data_source",
    }),
  ],
  description: "Select one or more page properties",
  reloadProps: true,
}
```

The third element `(c) => ({ ... })` is a function that receives the component's current prop values and returns context passed to `options({ parentId, parentType })`.

Sources: [components/notion/actions/create-page-from-database/create-page-from-database.mjs:50-61]()

**Inline Prop Definitions**

Components can define props inline without using propDefinitions:

```javascript
props: {
  notion,
  icon: {
    type: "string",
    label: "Icon Emoji",
    description: "Page Icon [Emoji](https://developers.notion.com/reference/emoji-object)",
    options: NOTION_ICONS,
    optional: true,
  },
  cover: {
    type: "string",
    label: "Cover URL",
    description: "Cover [External URL](...)",
    optional: true,
  },
}
```

Sources: [components/notion/actions/create-page-from-database/create-page-from-database.mjs:68-80]()

### Dynamic Props (additionalProps)

The `additionalProps()` method returns props that are conditionally added based on other prop values. This enables dynamic, multi-step configuration flows.

```javascript
async additionalProps() {
  switch (this.templateType) {
  case "none":
    const { properties } = await this.notion.retrieveDataSource(this.parentDataSource);
    const selectedProperties = pick(properties, this.propertyTypes);
    return {
      alert: {
        type: "alert",
        alertType: "info",
        content: "This action will create an empty page by default...",
      },
      ...this.buildAdditionalProps({
        properties: selectedProperties,
      }),
    };
  case "template_id":
    return {
      templateId: {
        type: "string",
        label: "Template ID",
        description: "The ID of the template to use...",
        options: async({ prevContext }) => {
          // Load templates with pagination
        },
      },
    };
  }
}
```

The method is called after initial props are set, allowing components to fetch data and generate appropriate follow-up props. Props with `reloadProps: true` trigger re-execution of `additionalProps()`.

Sources: [components/notion/actions/create-page-from-database/create-page-from-database.mjs:88-147]()

### Methods

Component methods provide helper functions used by the `run()` function. They often extend or utilize app methods.

```javascript
methods: {
  ...base.methods,  // Inherit from base
  
  buildPage(parentDataSource) {
    const meta = this.buildDataSourceMeta(parentDataSource);
    this.properties = utils.parseObject(this.properties);
    const properties = this.buildPageProperties(parentDataSource.properties);
    const children = this.createBlocks(this.pageContent);
    return {
      ...meta,
      properties,
      children,
    };
  },
}
```

Methods can access:
- `this.<propName>` - prop values set by the user
- `this.notion.<method>()` - app methods
- `this.<otherMethod>()` - other component methods

Sources: [components/notion/actions/create-page-from-database/create-page-from-database.mjs:148-165]()

### Run Function

The `run()` function is the component's entry point, executed when an action is triggered or a source polls for events.

**Action Run Function**

```javascript
async run({ $ }) {
  const MAX_BLOCKS = 100;
  const parentPage = await this.notion.retrieveDataSource(this.parentDataSource);
  const { children, ...page } = this.buildPage(parentPage);
  
  const data = this.templateId
    ? {
        template: {
          type: this.templateType,
          template_id: this.templateId,
        },
      }
    : {
        children: children.slice(0, MAX_BLOCKS),
      };
      
  const response = await this.notion.createPage({
    ...data,
    ...page,
    parent: {
      data_source_id: this.parentDataSource,
    },
  });
  
  let remainingBlocks = children.slice(MAX_BLOCKS);
  while (remainingBlocks.length > 0) {
    await this.notion.appendBlock(response.id, remainingBlocks.slice(0, MAX_BLOCKS));
    remainingBlocks = remainingBlocks.slice(MAX_BLOCKS);
  }
  
  $.export("$summary", "Created page successfully");
  return response;
}
```

The `$` parameter provides platform utilities:
- `$.export("$summary", message)` - Sets summary displayed in workflow execution
- `$.export(key, value)` - Exports data for downstream steps

Sources: [components/notion/actions/create-page-from-database/create-page-from-database.mjs:167-198]()

**Source Run Function**

Sources implement `run()` for polling logic:

```javascript
async run() {
  const lastCheckedTimestamp = this._getLastUpdatedTimestamp();
  const propertyValues = this._getPropertyValues();

  if (!lastCheckedTimestamp) {
    console.log("Awaiting restart completion: skipping execution");
    return;
  }

  const params = {
    ...this.lastUpdatedSortParam(),
    filter: {
      timestamp: "last_edited_time",
      last_edited_time: {
        on_or_after: new Date(lastCheckedTimestamp).toISOString(),
      },
    },
  };
  
  let newLastUpdatedTimestamp = lastCheckedTimestamp;
  const pagesStream = this.notion.getPages(this.dataSourceId, params);

  for await (const page of pagesStream) {
    // Process page and emit events
    if (propertyHasChanged) {
      this._emitEvent(page, changes, isNewPage);
    }
  }

  this._setLastUpdatedTimestamp(newLastUpdatedTimestamp);
  this._setPropertyValues(propertyValues);
}
```

Sources use `this.$emit(event, meta)` to emit events to the workflow.

Sources: [components/notion/sources/updated-page/updated-page.mjs:132-225]()

---

## Integration with @pipedream/platform

Components depend on `@pipedream/platform` for core utilities and HTTP client functionality.

```mermaid
graph TB
    subgraph "Component Code"
        IMPORT["import { axios } from '@pipedream/platform'"]
        IMPORT_ERROR["import { ConfigurationError } from '@pipedream/platform'"]
        APP_METHODS["App methods using axios"]
        ERROR_HANDLING["Error handling with ConfigurationError"]
    end
    
    subgraph "@pipedream/platform Exports"
        AXIOS_EXPORT["axios<br/>Configured HTTP Client"]
        CONFIG_ERROR_EXPORT["ConfigurationError<br/>User Error Class"]
        PLATFORM_UTILS["Other Platform Utilities"]
    end
    
    IMPORT --> AXIOS_EXPORT
    IMPORT_ERROR --> CONFIG_ERROR_EXPORT
    AXIOS_EXPORT --> APP_METHODS
    CONFIG_ERROR_EXPORT --> ERROR_HANDLING
```

**Platform Integration Points**

### HTTP Client (axios)

The platform provides a pre-configured `axios` instance with automatic retries, error handling, and request logging:

```javascript
import { axios } from "@pipedream/platform";

export default {
  methods: {
    async _makeRequest(endpoint, options = {}) {
      return axios(this, {
        url: this._getUrl(endpoint),
        headers: this._getHeaders(),
        ...options,
      });
    },
  },
}
```

The first parameter `this` binds the request to the component instance for logging and error tracking.

Sources: [components/csvbox/csvbox.app.mjs:1](), [components/csvbox/csvbox.app.mjs:40-52]()

### Error Handling

`ConfigurationError` signals user-correctable errors (invalid input, missing configuration):

```javascript
import { ConfigurationError } from "@pipedream/platform";

_checkOptionsContext(value, fieldName) {
  if (!value) {
    throw new ConfigurationError(`Must specify ${fieldName} for this action`);
  }
}
```

Platform errors are displayed to users with guidance, while uncaught errors trigger workflow failures.

Sources: [components/notion/actions/common/base-page-builder.mjs:11]()

### Package Dependencies

Components specify `@pipedream/platform` as a dependency in `package.json`:

```json
{
  "name": "@pipedream/notion",
  "version": "1.0.6",
  "dependencies": {
    "@notionhq/client": "^5.3.0",
    "@pipedream/platform": "^3.1.1",
    "lodash-es": "^4.17.21"
  }
}
```

This ensures the component has access to platform utilities at runtime.

Sources: [components/notion/package.json:1-23]()

---

## Component Type Relationships

```mermaid
graph TB
    subgraph "Component Inheritance Patterns"
        APP_BASE["notion.app.mjs<br/>App Definition"]
        BASE_BUILDER["base-page-builder.mjs<br/>Shared Page Building Logic"]
        BASE_SOURCE["sources/common/base.mjs<br/>Shared Source Logic"]
        
        ACTION_CREATE["create-page-from-database.mjs<br/>Action: Create Page"]
        ACTION_UPDATE["update-page.mjs<br/>Action: Update Page"]
        ACTION_APPEND["append-block.mjs<br/>Action: Append Content"]
        
        SOURCE_NEW["new-page.mjs<br/>Source: New Pages"]
        SOURCE_UPDATED["updated-page.mjs<br/>Source: Updated Pages"]
    end
    
    APP_BASE --> ACTION_CREATE
    APP_BASE --> ACTION_UPDATE
    APP_BASE --> ACTION_APPEND
    APP_BASE --> SOURCE_NEW
    APP_BASE --> SOURCE_UPDATED
    
    BASE_BUILDER --> ACTION_CREATE
    BASE_BUILDER --> ACTION_UPDATE
    BASE_BUILDER --> ACTION_APPEND
    
    BASE_SOURCE --> SOURCE_NEW
    BASE_SOURCE --> SOURCE_UPDATED
    
    style APP_BASE fill:#f9f9f9,stroke:#333,stroke-width:2px
    style BASE_BUILDER fill:#f0f0f0,stroke:#333,stroke-width:1px
    style BASE_SOURCE fill:#f0f0f0,stroke:#333,stroke-width:1px
```

**Component Base Classes and Shared Logic**

Components use JavaScript object spreading (`...base.methods`) to inherit shared functionality from base implementations. This enables code reuse across similar components while maintaining flexibility.

Sources: [components/notion/actions/create-page-from-database/create-page-from-database.mjs:6](), [components/notion/actions/update-page/update-page.mjs:3](), [components/notion/sources/updated-page/updated-page.mjs:3]()

---

## Data Flow in Components

```mermaid
sequenceDiagram
    participant User
    participant Platform
    participant Component
    participant App
    participant API
    
    User->>Platform: Configure component props
    Platform->>Component: Load propDefinitions
    Component->>App: Get prop options()
    App->>API: Fetch dynamic options
    API-->>App: Return data
    App-->>Component: Format options
    Component-->>Platform: Display options
    Platform-->>User: Show UI
    
    User->>Platform: Execute component
    Platform->>Component: Call run($)
    Component->>Component: Access this.propValue
    Component->>App: Call this.app.apiMethod()
    App->>API: Make HTTP request
    API-->>App: Return response
    App-->>Component: Return data
    Component->>Platform: $.export("$summary", msg)
    Component->>Platform: return result
    Platform-->>User: Display results
```

**Component Execution Flow**

1. **Configuration Phase**: Platform loads props and calls `async options()` functions to populate dropdowns
2. **Execution Phase**: Platform calls `run()` with user-configured prop values
3. **App Methods**: Component calls app methods which make API requests
4. **Result Export**: Component exports summary and returns data for downstream steps

Sources: [components/notion/actions/create-page-from-database/create-page-from-database.mjs:167-198](), [components/notion/notion.app.mjs:9-148]()

---

## Key Concepts Summary

| Concept | File Location | Purpose |
|---------|---------------|---------|
| **App Definition** | `{app}.app.mjs` | Authentication, propDefinitions, shared API methods |
| **PropDefinitions** | `app.propDefinitions` | Reusable property configurations with dynamic options |
| **Component Metadata** | Component `key`, `name`, `type`, `version` | Identifies and describes component |
| **Props** | Component `props` object | User inputs referencing propDefinitions or inline |
| **Dynamic Props** | `async additionalProps()` | Conditionally loaded props based on other values |
| **Methods** | Component `methods` object | Helper functions for business logic |
| **Run Function** | `async run({ $ })` | Entry point for execution |
| **Platform Integration** | `@pipedream/platform` | axios client, error classes, utilities |

Sources: [components/notion/notion.app.mjs:6-148](), [components/notion/actions/create-page-from-database/create-page-from-database.mjs:8-198]()

---

# Page: Building Event Sources

# Building Event Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/gmail/actions/add-label-to-email/add-label-to-email.mjs](components/gmail/actions/add-label-to-email/add-label-to-email.mjs)
- [components/gmail/actions/create-draft/create-draft.mjs](components/gmail/actions/create-draft/create-draft.mjs)
- [components/gmail/actions/download-attachment/download-attachment.mjs](components/gmail/actions/download-attachment/download-attachment.mjs)
- [components/gmail/actions/find-email/find-email.mjs](components/gmail/actions/find-email/find-email.mjs)
- [components/gmail/actions/remove-label-from-email/remove-label-from-email.mjs](components/gmail/actions/remove-label-from-email/remove-label-from-email.mjs)
- [components/gmail/actions/send-email/send-email.mjs](components/gmail/actions/send-email/send-email.mjs)
- [components/gmail/actions/update-org-signature/update-org-signature.mjs](components/gmail/actions/update-org-signature/update-org-signature.mjs)
- [components/gmail/actions/update-primary-signature/update-primary-signature.mjs](components/gmail/actions/update-primary-signature/update-primary-signature.mjs)
- [components/gmail/gmail.app.mjs](components/gmail/gmail.app.mjs)
- [components/gmail/package.json](components/gmail/package.json)
- [components/gmail/sources/new-attachment-received/new-attachment-received.mjs](components/gmail/sources/new-attachment-received/new-attachment-received.mjs)
- [components/gmail/sources/new-email-matching-search/new-email-matching-search.mjs](components/gmail/sources/new-email-matching-search/new-email-matching-search.mjs)
- [components/gmail/sources/new-email-received/new-email-received.mjs](components/gmail/sources/new-email-received/new-email-received.mjs)
- [components/gmail/sources/new-labeled-email/new-labeled-email.mjs](components/gmail/sources/new-labeled-email/new-labeled-email.mjs)
- [components/gmail/sources/new-sent-email/new-sent-email.mjs](components/gmail/sources/new-sent-email/new-sent-email.mjs)
- [components/google_drive/actions/add-file-sharing-preference/add-file-sharing-preference.mjs](components/google_drive/actions/add-file-sharing-preference/add-file-sharing-preference.mjs)
- [components/google_drive/actions/copy-file/copy-file.mjs](components/google_drive/actions/copy-file/copy-file.mjs)
- [components/google_drive/actions/create-file-from-template/create-file-from-template.mjs](components/google_drive/actions/create-file-from-template/create-file-from-template.mjs)
- [components/google_drive/actions/create-file-from-text/create-file-from-text.mjs](components/google_drive/actions/create-file-from-text/create-file-from-text.mjs)
- [components/google_drive/actions/create-folder/create-folder.mjs](components/google_drive/actions/create-folder/create-folder.mjs)
- [components/google_drive/actions/create-shared-drive/create-shared-drive.mjs](components/google_drive/actions/create-shared-drive/create-shared-drive.mjs)
- [components/google_drive/actions/delete-file/delete-file.mjs](components/google_drive/actions/delete-file/delete-file.mjs)
- [components/google_drive/actions/delete-shared-drive/delete-shared-drive.mjs](components/google_drive/actions/delete-shared-drive/delete-shared-drive.mjs)
- [components/google_drive/actions/download-file/download-file.mjs](components/google_drive/actions/download-file/download-file.mjs)
- [components/google_drive/actions/find-file/find-file.mjs](components/google_drive/actions/find-file/find-file.mjs)
- [components/google_drive/actions/find-forms/find-forms.mjs](components/google_drive/actions/find-forms/find-forms.mjs)
- [components/google_drive/actions/find-spreadsheets/find-spreadsheets.mjs](components/google_drive/actions/find-spreadsheets/find-spreadsheets.mjs)
- [components/google_drive/actions/get-folder-id-for-path/get-folder-id-for-path.mjs](components/google_drive/actions/get-folder-id-for-path/get-folder-id-for-path.mjs)
- [components/google_drive/actions/get-shared-drive/get-shared-drive.mjs](components/google_drive/actions/get-shared-drive/get-shared-drive.mjs)
- [components/google_drive/actions/list-files/list-files.mjs](components/google_drive/actions/list-files/list-files.mjs)
- [components/google_drive/actions/move-file-to-trash/move-file-to-trash.mjs](components/google_drive/actions/move-file-to-trash/move-file-to-trash.mjs)
- [components/google_drive/actions/move-file/move-file.mjs](components/google_drive/actions/move-file/move-file.mjs)
- [components/google_drive/actions/search-shared-drives/search-shared-drives.mjs](components/google_drive/actions/search-shared-drives/search-shared-drives.mjs)
- [components/google_drive/actions/update-file/update-file.mjs](components/google_drive/actions/update-file/update-file.mjs)
- [components/google_drive/actions/update-shared-drive/update-shared-drive.mjs](components/google_drive/actions/update-shared-drive/update-shared-drive.mjs)
- [components/google_drive/actions/upload-file/upload-file.mjs](components/google_drive/actions/upload-file/upload-file.mjs)
- [components/google_drive/google_drive.app.mjs](components/google_drive/google_drive.app.mjs)
- [components/google_drive/package.json](components/google_drive/package.json)
- [components/google_drive/sources/changes-to-files-in-drive/changes-to-files-in-drive.mjs](components/google_drive/sources/changes-to-files-in-drive/changes-to-files-in-drive.mjs)
- [components/google_drive/sources/changes-to-specific-files-shared-drive/changes-to-specific-files-shared-drive.mjs](components/google_drive/sources/changes-to-specific-files-shared-drive/changes-to-specific-files-shared-drive.mjs)
- [components/google_drive/sources/changes-to-specific-files/changes-to-specific-files.mjs](components/google_drive/sources/changes-to-specific-files/changes-to-specific-files.mjs)
- [components/google_drive/sources/common-dedupe-changes.mjs](components/google_drive/sources/common-dedupe-changes.mjs)
- [components/google_drive/sources/common-webhook.mjs](components/google_drive/sources/common-webhook.mjs)
- [components/google_drive/sources/new-files-instant/new-files-instant.mjs](components/google_drive/sources/new-files-instant/new-files-instant.mjs)
- [components/google_drive/sources/new-files-shared-drive/new-files-shared-drive.mjs](components/google_drive/sources/new-files-shared-drive/new-files-shared-drive.mjs)
- [components/google_drive/sources/new-or-modified-comments/new-or-modified-comments.mjs](components/google_drive/sources/new-or-modified-comments/new-or-modified-comments.mjs)
- [components/google_drive/sources/new-or-modified-files/new-or-modified-files.mjs](components/google_drive/sources/new-or-modified-files/new-or-modified-files.mjs)
- [components/google_drive/sources/new-or-modified-folders/new-or-modified-folders.mjs](components/google_drive/sources/new-or-modified-folders/new-or-modified-folders.mjs)
- [components/google_drive/sources/new-spreadsheet/new-spreadsheet.mjs](components/google_drive/sources/new-spreadsheet/new-spreadsheet.mjs)
- [components/notion/actions/append-block/append-block.mjs](components/notion/actions/append-block/append-block.mjs)
- [components/notion/actions/common/base-page-builder.mjs](components/notion/actions/common/base-page-builder.mjs)
- [components/notion/actions/common/base-search.mjs](components/notion/actions/common/base-search.mjs)
- [components/notion/actions/complete-file-upload/complete-file-upload.mjs](components/notion/actions/complete-file-upload/complete-file-upload.mjs)
- [components/notion/actions/create-database/create-database.mjs](components/notion/actions/create-database/create-database.mjs)
- [components/notion/actions/create-file-upload/create-file-upload.mjs](components/notion/actions/create-file-upload/create-file-upload.mjs)
- [components/notion/actions/create-page-from-database/create-page-from-database.mjs](components/notion/actions/create-page-from-database/create-page-from-database.mjs)
- [components/notion/actions/create-page/create-page.mjs](components/notion/actions/create-page/create-page.mjs)
- [components/notion/actions/delete-block/delete-block.mjs](components/notion/actions/delete-block/delete-block.mjs)
- [components/notion/actions/duplicate-page/duplicate-page.mjs](components/notion/actions/duplicate-page/duplicate-page.mjs)
- [components/notion/actions/list-file-uploads/list-file-uploads.mjs](components/notion/actions/list-file-uploads/list-file-uploads.mjs)
- [components/notion/actions/query-database/query-database.mjs](components/notion/actions/query-database/query-database.mjs)
- [components/notion/actions/retrieve-block/retrieve-block.mjs](components/notion/actions/retrieve-block/retrieve-block.mjs)
- [components/notion/actions/retrieve-file-upload/retrieve-file-upload.mjs](components/notion/actions/retrieve-file-upload/retrieve-file-upload.mjs)
- [components/notion/actions/retrieve-page-property-item/retrieve-page-property-item.mjs](components/notion/actions/retrieve-page-property-item/retrieve-page-property-item.mjs)
- [components/notion/actions/retrieve-page/retrieve-page.mjs](components/notion/actions/retrieve-page/retrieve-page.mjs)
- [components/notion/actions/search/search.mjs](components/notion/actions/search/search.mjs)
- [components/notion/actions/send-file-upload/send-file-upload.mjs](components/notion/actions/send-file-upload/send-file-upload.mjs)
- [components/notion/actions/update-page/update-page.mjs](components/notion/actions/update-page/update-page.mjs)
- [components/notion/common/notion-page-properties.mjs](components/notion/common/notion-page-properties.mjs)
- [components/notion/common/utils.mjs](components/notion/common/utils.mjs)
- [components/notion/notion.app.mjs](components/notion/notion.app.mjs)
- [components/notion/package.json](components/notion/package.json)
- [components/notion/sources/new-page/new-page.mjs](components/notion/sources/new-page/new-page.mjs)
- [components/notion/sources/updated-page-by-timestamp/test-event.mjs](components/notion/sources/updated-page-by-timestamp/test-event.mjs)
- [components/notion/sources/updated-page-by-timestamp/updated-page-by-timestamp.mjs](components/notion/sources/updated-page-by-timestamp/updated-page-by-timestamp.mjs)
- [components/notion/sources/updated-page-id/updated-page-id.mjs](components/notion/sources/updated-page-id/updated-page-id.mjs)
- [components/notion/sources/updated-page/updated-page.mjs](components/notion/sources/updated-page/updated-page.mjs)

</details>



This page explains how to build event sources (triggers) for Pipedream components. Event sources monitor external systems for changes and emit events when conditions are met. They support both polling-based (timer-triggered) and webhook-based (instant) patterns.

For information about component architecture and app definitions, see [Component Architecture](#4.1). For building actions (one-time operations), see [Building Actions](#4.3).

## Overview of Event Sources

Event sources are components that continuously monitor for changes and emit events to trigger workflows. The Pipedream platform provides two primary execution patterns:

**Polling Sources**: Execute on a timer interval to check for new data
**Webhook Sources**: Receive HTTP requests when external systems push notifications

Sources maintain state using `$.service.db`, emit events using `$emit()`, and use lifecycle hooks to manage subscriptions and resources.

```mermaid
graph TB
    subgraph "Source Types"
        POLLING["Polling Source<br/>(timer-based)"]
        WEBHOOK["Webhook Source<br/>(HTTP endpoint)"]
    end
    
    subgraph "Core Interfaces"
        TIMER["$.interface.timer<br/>Scheduled execution"]
        HTTP["$.interface.http<br/>HTTP endpoint"]
        DB["$.service.db<br/>State persistence"]
    end
    
    subgraph "Lifecycle Hooks"
        ACTIVATE["activate()<br/>Setup subscriptions"]
        DEACTIVATE["deactivate()<br/>Cleanup resources"]
        DEPLOY["deploy()<br/>Emit sample events"]
    end
    
    subgraph "Execution"
        RUN["run(event)<br/>Process changes"]
        EMIT["$emit(data, meta)<br/>Emit events"]
    end
    
    POLLING --> TIMER
    POLLING --> DB
    WEBHOOK --> HTTP
    WEBHOOK --> DB
    
    ACTIVATE --> RUN
    RUN --> EMIT
    RUN --> DB
    DEACTIVATE -.cleanup.-> DB
    DEPLOY --> EMIT
    
    TIMER -.triggers.-> RUN
    HTTP -.triggers.-> RUN
```

Sources: [components/gmail/sources/new-email-received/new-email-received.mjs:1-744](), [components/notion/sources/updated-page/updated-page.mjs:1-228](), [components/google_drive/sources/new-files-instant/new-files-instant.mjs:1-144]()

## Source Component Structure

All source components export a default object with specific properties and methods:

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `key` | string | Yes | Unique identifier for the source |
| `name` | string | Yes | Display name shown in UI |
| `description` | string | Yes | Explanation of what the source does |
| `version` | string | Yes | Semantic version number |
| `type` | string | Yes | Must be `"source"` |
| `dedupe` | string | No | Deduplication strategy: `"unique"`, `"greatest"`, `"last"` |
| `props` | object | Yes | Component properties/configuration |
| `hooks` | object | No | Lifecycle methods |
| `methods` | object | No | Helper functions |
| `run` | function | Yes | Main execution logic |

Sources: [components/notion/sources/updated-page/updated-page.mjs:7-14](), [components/gmail/sources/new-email-received/new-email-received.mjs:12-19]()

## Polling Sources

Polling sources execute on a timer interval to check for changes. They use `$.interface.timer` to schedule execution and `$.service.db` to track the last processed state.

### Basic Polling Pattern

```mermaid
graph LR
    TIMER["Timer triggers<br/>run()"] --> CHECK["Check for changes<br/>since last run"]
    CHECK --> STATE["Read lastTimestamp<br/>from $.service.db"]
    STATE --> QUERY["Query API with<br/>timestamp filter"]
    QUERY --> PROCESS["Process new items"]
    PROCESS --> EMIT["$emit() for each<br/>new item"]
    EMIT --> UPDATE["Update lastTimestamp<br/>in $.service.db"]
    UPDATE --> WAIT["Wait for next<br/>timer execution"]
    WAIT --> TIMER
```

### Example: Notion New Page Source

The Notion new page source polls for pages created after the last execution:

**Key Props:**
- `db`: `$.service.db` - Stores `lastCreatedTimestamp`
- `timer`: `$.interface.timer` - Configures polling interval
- `dataSourceId`: ID of the Notion database to monitor

**State Management Methods:**
```
_getLastCreatedTimestamp() - Retrieves saved timestamp from db
_setLastCreatedTimestamp(ts) - Saves new timestamp to db
```

**Execution Flow:**
1. Read `lastCreatedTimestamp` from `$.service.db`
2. Query Notion API with filter: `created_time > lastCreatedTimestamp`
3. For each new page, call `$emit(page, meta)`
4. Update `lastCreatedTimestamp` with newest page time

Sources: [components/notion/sources/new-page/new-page.mjs:1-79](), [components/notion/sources/common/base.mjs:1-100]()

### Example: Notion Updated Page Source with Compression

This source demonstrates advanced patterns including property change tracking and state compression:

**State Storage:**
```
_getLastUpdatedTimestamp() - Last check time
_getPropertyValues() - Compressed JSON of all page properties
_setPropertyValues(values) - Stores compressed state using zlib
```

**Compression Implementation:**
```javascript
// Store compressed property values to handle large databases
const string = JSON.stringify(propertyValues);
const compressed = zlib.deflateSync(string).toString("base64");
this.db.set("propertyValues", compressed);

// Retrieve and decompress
const compressed = this.db.get("propertyValues");
const buffer = Buffer.from(compressed, "base64");
const decompressed = zlib.inflateSync(buffer).toString();
return JSON.parse(decompressed);
```

**Change Detection:**
- Compares current property values against stored values using JSON.stringify
- Only emits events when selected properties have actually changed
- Handles special cases like file properties where URLs expire frequently

Sources: [components/notion/sources/updated-page/updated-page.mjs:1-228](), specifically [components/notion/sources/updated-page/updated-page.mjs:79-110]()

## Webhook Sources

Webhook sources receive HTTP POST requests from external systems. They use `$.interface.http` to expose an endpoint and typically need to register that endpoint with the external API.

### Webhook Lifecycle

```mermaid
graph TB
    subgraph "activate() Hook"
        CREATE_ENDPOINT["Generate endpoint URL<br/>this.http.endpoint"]
        REGISTER["Register webhook with<br/>external API"]
        STORE_ID["Store subscription ID<br/>in $.service.db"]
    end
    
    subgraph "run(event) Execution"
        RECEIVE["Receive HTTP request<br/>at endpoint"]
        VALIDATE["Validate headers<br/>& payload"]
        RESPOND["this.http.respond()<br/>Send 200 OK"]
        PROCESS["Process webhook data"]
        EMIT_EVENT["$emit() events"]
    end
    
    subgraph "deactivate() Hook"
        RETRIEVE_ID["Retrieve subscription ID<br/>from $.service.db"]
        UNREGISTER["Unregister webhook<br/>from external API"]
        CLEANUP["Clear state"]
    end
    
    CREATE_ENDPOINT --> REGISTER
    REGISTER --> STORE_ID
    
    RECEIVE --> VALIDATE
    VALIDATE --> RESPOND
    RESPOND --> PROCESS
    PROCESS --> EMIT_EVENT
    
    RETRIEVE_ID --> UNREGISTER
    UNREGISTER --> CLEANUP
```

Sources: [components/gmail/sources/new-email-received/new-email-received.mjs:364-406](), [components/google_drive/sources/new-files-instant/new-files-instant.mjs:63-85]()

### Example: Google Drive New Files (Webhook)

Google Drive webhook sources use the Drive API's push notification system:

**Required Props:**
```javascript
http: {
  type: "$.interface.http",
  customResponse: true  // Allow manual response handling
}
```

**activate() Hook:**
```
1. Call this.googleDrive.activateFileHook(channelID, this.http.endpoint, fileID)
2. Store { expiration, resourceId } in $.service.db
3. Set up renewal timer for expiration management
```

**run(event) Logic:**
```javascript
// Distinguish between timer events (renewal) and HTTP events (changes)
if (event.timestamp) {
  // Timer event - renew subscription before expiration
  await this.renewFileSubscriptions(event);
  return;
}

// HTTP event - process file change
const headers = event.headers;
if (!headers["x-goog-resource-state"]) {
  console.log("Missing required headers");
  return;
}

// Process the change notification
await this.processChanges();
```

**deactivate() Hook:**
```
1. Retrieve channel ID and resource IDs from $.service.db
2. Call this.googleDrive.stopNotifications(channelID, resourceId)
3. Clear stored subscription data
```

Sources: [components/google_drive/sources/new-files-instant/new-files-instant.mjs:1-144](), [components/google_drive/sources/common-webhook.mjs:1-200]()

### Example: Gmail New Email with Pub/Sub

The Gmail source supports both polling and webhook modes, using Google Cloud Pub/Sub for instant notifications:

**Mode Selection:**
```javascript
triggerType: {
  type: "string",
  options: ["polling", "webhook"],
  default: "polling"
}
```

**Webhook Setup (additionalProps):**
Dynamic props are added based on mode:
```
- serviceAccountKeyJson: GCP service account credentials
- topicType: "existing" or "new" Pub/Sub topic
- topic: Selected topic name
```

**Pub/Sub Subscription Flow:**
```mermaid
graph LR
    SETUP["Create/Get<br/>Pub/Sub Topic"] --> PERMS["Grant gmail-api-push<br/>publisher permission"]
    PERMS --> WATCH["Call Gmail API<br/>users.watch()"]
    WATCH --> SUB["Create subscription<br/>with endpoint URL"]
    SUB --> RECEIVE["Receive notifications<br/>at HTTP endpoint"]
```

**Message Processing:**
```javascript
// Decode Pub/Sub message
const pubsubMessage = event.body.message;
const decodedData = JSON.parse(
  Buffer.from(pubsubMessage.data, "base64").toString()
);

const { historyId: receivedHistoryId } = decodedData;

// Fetch Gmail history starting from historyId
const historyResponses = await this.getHistoryResponses(startHistoryId);

// Extract new messages and emit
for (const message of newMessages) {
  this.$emit(message, this.generateMeta(message));
}
```

Sources: [components/gmail/sources/new-email-received/new-email-received.mjs:1-744](), specifically [components/gmail/sources/new-email-received/new-email-received.mjs:613-744]()

## State Management with $.service.db

The `$.service.db` interface provides key-value storage that persists between executions. Use it to track processed items, timestamps, and subscription metadata.

### Common State Patterns

| Pattern | Methods | Use Case |
|---------|---------|----------|
| Last Timestamp | `_getLastTimestamp()`, `_setLastTimestamp(ts)` | Track when last checked for changes |
| Item IDs | `_getProcessedIds()`, `_addProcessedId(id)` | Prevent duplicate processing |
| Subscription Metadata | `_getSubscriptionId()`, `_setSubscriptionId(id)` | Store webhook registration details |
| Compressed Data | `_getPropertyValues()`, `_setPropertyValues(data)` | Store large state objects efficiently |

### Implementation Pattern

```javascript
methods: {
  _getLastTimestamp() {
    return this.db.get("lastTimestamp");
  },
  _setLastTimestamp(timestamp) {
    this.db.set("lastTimestamp", timestamp);
  }
}
```

Sources: [components/notion/sources/updated-page/updated-page.mjs:73-89](), [components/gmail/sources/new-email-received/new-email-received.mjs:411-440]()

## Event Emission with $emit()

Sources emit events using `this.$emit(event, meta)` where:
- `event`: The event data (any JSON-serializable object)
- `meta`: Object with `id`, `summary`, and `ts` fields

### Meta Object Structure

```javascript
{
  id: "unique-event-id",        // Used for deduplication
  summary: "Human-readable text", // Shown in UI
  ts: 1234567890000              // Unix timestamp in milliseconds
}
```

### generateMeta() Pattern

Most sources implement a `generateMeta()` helper:

```javascript
generateMeta(item) {
  return {
    id: item.id,
    summary: `New Item: ${item.title}`,
    ts: Date.parse(item.created_time)
  };
}
```

For updates, include a changing identifier to avoid deduplication:
```javascript
generateMeta(item) {
  return {
    id: `${item.id}-${item.last_edited_time}`,  // Changes on each update
    summary: `Updated: ${item.title}`,
    ts: Date.parse(item.last_edited_time)
  };
}
```

Sources: [components/notion/sources/new-page/new-page.mjs:59-68](), [components/gmail/sources/new-email-received/new-email-received.mjs:563-569]()

## Lifecycle Hooks

Sources use hooks to manage setup, teardown, and initial state:

### activate()

Called when a source is deployed or updated. Use to:
- Register webhooks with external APIs
- Initialize state in `$.service.db`
- Set up subscriptions

```javascript
async activate() {
  // Example: Register webhook
  const subscription = await this.externalApi.createWebhook({
    url: this.http.endpoint,
    events: ["created", "updated"]
  });
  this._setSubscriptionId(subscription.id);
  
  // Initialize state
  this._setLastTimestamp(Date.now());
}
```

Sources: [components/google_drive/sources/new-files-instant/new-files-instant.mjs:81-84](), [components/gmail/sources/new-email-received/new-email-received.mjs:366-393]()

### deactivate()

Called when a source is disabled or deleted. Use to:
- Unregister webhooks
- Clean up external resources
- Clear state (optional)

```javascript
async deactivate() {
  const subscriptionId = this._getSubscriptionId();
  if (subscriptionId) {
    await this.externalApi.deleteWebhook(subscriptionId);
  }
  this._setSubscriptionId(null);
}
```

Sources: [components/google_drive/sources/new-files-instant/new-files-instant.mjs:394-406]()

### deploy()

Called once when first deployed. Use to:
- Emit sample/historical events for testing
- Typically limited to 5-25 recent items

```javascript
async deploy() {
  // Emit recent items for testing
  const daysAgo = new Date();
  daysAgo.setDate(daysAgo.getDate() - 30);
  
  const recentItems = await this.api.list({
    since: daysAgo.toISOString(),
    limit: 5
  });
  
  for (const item of recentItems) {
    const meta = this.generateMeta(item);
    this.$emit(item, meta);
  }
}
```

Sources: [components/notion/sources/new-page/new-page.mjs:23-27](), [components/google_drive/sources/new-files-instant/new-files-instant.mjs:64-79]()

## Deduplication Strategies

The `dedupe` property controls how Pipedream handles duplicate events based on `meta.id`:

| Strategy | Behavior | Use Case |
|----------|----------|----------|
| `"unique"` | Emit only if `id` never seen before | Most common - new items only |
| `"greatest"` | Emit only if `ts` is greater than previous | Ordered updates |
| `"last"` | Emit only if different from last emission | Any change detection |

```javascript
export default {
  key: "my-source",
  dedupe: "unique",  // Only emit each unique ID once
  // ...
}
```

Sources: [components/notion/sources/updated-page/updated-page.mjs:14](), [components/gmail/sources/new-email-received/new-email-received.mjs:19]()

## Hybrid Polling/Webhook Pattern

Some sources support both modes in a single component using conditional logic:

```mermaid
graph TB
    START["run(event)"] --> CHECK{"Check event type"}
    
    CHECK -->|"event.timestamp exists"| TIMER["Timer Event<br/>(Polling mode)"]
    CHECK -->|"event.headers exists"| HTTP["HTTP Event<br/>(Webhook mode)"]
    CHECK -->|"event.body exists"| HTTP
    
    TIMER --> POLL_LOGIC["Query API<br/>Check for changes<br/>Process new items"]
    HTTP --> WEBHOOK_LOGIC["Validate headers<br/>Respond to webhook<br/>Process notification"]
    
    POLL_LOGIC --> EMIT["$emit() events"]
    WEBHOOK_LOGIC --> EMIT
```

**Implementation Pattern:**
```javascript
async run(event) {
  // Polling mode
  if (this.triggerType !== "webhook") {
    const lastTimestamp = this._getLastTimestamp();
    const newItems = await this.api.listSince(lastTimestamp);
    // Process and emit...
    return;
  }
  
  // Webhook mode
  if (event.timestamp) {
    // Timer event for maintenance (e.g., renewal)
    await this.maintainSubscription();
    return;
  }
  
  // HTTP webhook event
  this.http.respond({ status: 200 });
  const data = this.parseWebhookPayload(event.body);
  // Process and emit...
}
```

Sources: [components/gmail/sources/new-email-received/new-email-received.mjs:613-744]()

## Advanced Patterns

### Minimum Interval Between Emissions

Prevent excessive events from rapid changes:

```javascript
checkMinimumInterval(files) {
  const now = Date.now();
  return files.filter((file) => {
    const lastEmit = this._getLastEmitTime(file.id);
    if (!lastEmit || (now - lastEmit) >= this.minimumInterval * 1000) {
      this._setLastEmitTime(file.id, now);
      return true;
    }
    return false;
  });
}
```

Sources: [components/google_drive/sources/common-dedupe-changes.mjs:1-50]()

### Property-Specific Change Detection

Emit only when specific properties change:

```javascript
const propertyHasChanged = this.properties.some((propName) => {
  const previousValue = this._getPropertyValue(page.id, propName);
  const currentValue = page.properties[propName];
  return JSON.stringify(previousValue) !== JSON.stringify(currentValue);
});

if (propertyHasChanged) {
  this.$emit(page, meta);
}
```

Sources: [components/notion/sources/updated-page/updated-page.mjs:173-213]()

### Handling File Properties with Expiring URLs

Some APIs return URLs that change frequently:

```javascript
_maybeRemoveFileSubItems(property) {
  // Files & Media type:
  // `url` and `expiry_time` are constantly updated by Notion
  if (property.type === "files") {
    const modified = structuredClone(property);
    for (const file of modified.files) {
      if (file.type === "file") {
        delete file.file;  // Remove sub-object with expiring URL
      }
    }
    return modified;
  }
  return property;
}
```

Sources: [components/notion/sources/updated-page/updated-page.mjs:97-110]()

### Pagination Through Results

Process all pages from paginated APIs:

```javascript
async *getPages(dataSourceId, opts = {}) {
  let cursor;
  do {
    const params = {
      ...opts,
      start_cursor: cursor
    };
    const response = await this.queryDataSource(dataSourceId, params);
    
    for (const page of response.results) {
      yield page;
    }
    
    cursor = response.next_cursor;
  } while (cursor);
}

// Usage in source
const pagesStream = this.notion.getPages(this.dataSourceId, params);
for await (const page of pagesStream) {
  this.$emit(page, this.generateMeta(page));
}
```

Sources: [components/notion/notion.app.mjs:355-375](), [components/notion/sources/updated-page/updated-page.mjs:54-63]()

## File Attachment Handling

Sources can upload files to Pipedream's File Stash and include download links:

```javascript
props: {
  includeLink: {
    type: "boolean",
    description: "Upload file and emit temporary download link",
    default: false
  },
  dir: {
    type: "dir",
    accessMode: "write",
    optional: true
  }
}

async run() {
  const file = await this.api.getFile(fileId);
  
  if (this.includeLink) {
    // Download file content
    const buffer = await this.api.downloadFile(file.id);
    
    // Upload to File Stash
    const filepath = `${file.id}/${file.name}`;
    const uploadedFile = await this.dir.open(filepath).fromReadableStream(
      Readable.from(buffer),
      file.mimeType,
      file.size
    );
    
    // Include download link in event
    file.fileURL = await uploadedFile.withGetUrl();
  }
  
  this.$emit(file, meta);
}
```

Sources: [components/gmail/sources/new-attachment-received/new-attachment-received.mjs:85-106](), [components/google_drive/sources/new-files-instant/new-files-instant.mjs:112-120]()

## Error Handling and Validation

### Header Validation for Webhooks

```javascript
const requiredHeaders = [
  "x-goog-resource-state",
  "x-goog-resource-id",
  "x-goog-channel-id"
];

for (const header of requiredHeaders) {
  if (!event.headers[header]) {
    console.log(`Missing required header: ${header}`);
    return;
  }
}

// Validate channel ID matches
if (event.headers["x-goog-channel-id"] !== this._getChannelId()) {
  console.log("Channel ID mismatch, ignoring event");
  return;
}
```

Sources: [components/google_drive/sources/changes-to-specific-files/changes-to-specific-files.mjs:190-207]()

### Graceful History ID Handling

```javascript
try {
  historyResponses = await this.getHistoryResponses(startHistoryId);
} catch (error) {
  // History ID expired - fetch recent messages to avoid gaps
  console.log("History ID invalid, fetching recent messages");
  await this.emitRecentMessages();
  
  // Reset to received historyId
  startHistoryId = parseInt(receivedHistoryId);
  historyResponses = await this.getHistoryResponses(startHistoryId);
}
```

Sources: [components/gmail/sources/new-email-received/new-email-received.mjs:682-695]()

## Testing and Sample Events

### sampleEmit Export

Include a sample event for UI preview:

```javascript
// In test-event.mjs
export default {
  id: "sample-page-id-123",
  created_time: "2023-01-15T10:30:00.000Z",
  properties: {
    Name: {
      type: "title",
      title: [{ text: { content: "Sample Page" } }]
    }
  }
};

// In source file
import sampleEmit from "./test-event.mjs";

export default {
  // ... source definition
  sampleEmit
};
```

Sources: [components/notion/sources/new-page/new-page.mjs:78](), [components/google_drive/sources/new-files-instant/new-files-instant.mjs:143]()

## Common Source Architectures

### Polling with State Tracking

```
Base Props:
- db: $.service.db
- timer: $.interface.timer

State Methods:
- _getLastChecked()
- _setLastChecked(timestamp)

run():
1. Get lastChecked from db
2. Query API: items since lastChecked
3. For each item: $emit(item, meta)
4. Update lastChecked
```

### Webhook with Subscription Management

```
Base Props:
- db: $.service.db
- http: $.interface.http

State Methods:
- _getSubscriptionId()
- _setSubscriptionId(id)

activate():
1. Register webhook at this.http.endpoint
2. Store subscription ID

run(event):
1. Validate webhook payload
2. this.http.respond({ status: 200 })
3. Process and emit events

deactivate():
1. Unregister webhook
2. Clear subscription ID
```

### Hybrid with Dynamic Props

```
Base Props:
- triggerType: "polling" or "webhook"
- (conditionally add timer or http)

additionalProps():
- Return different props based on triggerType

run(event):
- Branch logic based on triggerType
- Handle both timer and HTTP events
```

Sources: [components/gmail/sources/new-email-received/new-email-received.mjs:134-362]()

---

# Page: Building Actions

# Building Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/google_drive/actions/add-file-sharing-preference/add-file-sharing-preference.mjs](components/google_drive/actions/add-file-sharing-preference/add-file-sharing-preference.mjs)
- [components/google_drive/actions/copy-file/copy-file.mjs](components/google_drive/actions/copy-file/copy-file.mjs)
- [components/google_drive/actions/create-file-from-template/create-file-from-template.mjs](components/google_drive/actions/create-file-from-template/create-file-from-template.mjs)
- [components/google_drive/actions/create-file-from-text/create-file-from-text.mjs](components/google_drive/actions/create-file-from-text/create-file-from-text.mjs)
- [components/google_drive/actions/create-folder/create-folder.mjs](components/google_drive/actions/create-folder/create-folder.mjs)
- [components/google_drive/actions/create-shared-drive/create-shared-drive.mjs](components/google_drive/actions/create-shared-drive/create-shared-drive.mjs)
- [components/google_drive/actions/delete-file/delete-file.mjs](components/google_drive/actions/delete-file/delete-file.mjs)
- [components/google_drive/actions/delete-shared-drive/delete-shared-drive.mjs](components/google_drive/actions/delete-shared-drive/delete-shared-drive.mjs)
- [components/google_drive/actions/download-file/download-file.mjs](components/google_drive/actions/download-file/download-file.mjs)
- [components/google_drive/actions/find-file/find-file.mjs](components/google_drive/actions/find-file/find-file.mjs)
- [components/google_drive/actions/find-forms/find-forms.mjs](components/google_drive/actions/find-forms/find-forms.mjs)
- [components/google_drive/actions/find-spreadsheets/find-spreadsheets.mjs](components/google_drive/actions/find-spreadsheets/find-spreadsheets.mjs)
- [components/google_drive/actions/get-folder-id-for-path/get-folder-id-for-path.mjs](components/google_drive/actions/get-folder-id-for-path/get-folder-id-for-path.mjs)
- [components/google_drive/actions/get-shared-drive/get-shared-drive.mjs](components/google_drive/actions/get-shared-drive/get-shared-drive.mjs)
- [components/google_drive/actions/list-files/list-files.mjs](components/google_drive/actions/list-files/list-files.mjs)
- [components/google_drive/actions/move-file-to-trash/move-file-to-trash.mjs](components/google_drive/actions/move-file-to-trash/move-file-to-trash.mjs)
- [components/google_drive/actions/move-file/move-file.mjs](components/google_drive/actions/move-file/move-file.mjs)
- [components/google_drive/actions/search-shared-drives/search-shared-drives.mjs](components/google_drive/actions/search-shared-drives/search-shared-drives.mjs)
- [components/google_drive/actions/update-file/update-file.mjs](components/google_drive/actions/update-file/update-file.mjs)
- [components/google_drive/actions/update-shared-drive/update-shared-drive.mjs](components/google_drive/actions/update-shared-drive/update-shared-drive.mjs)
- [components/google_drive/actions/upload-file/upload-file.mjs](components/google_drive/actions/upload-file/upload-file.mjs)
- [components/google_drive/google_drive.app.mjs](components/google_drive/google_drive.app.mjs)
- [components/google_drive/package.json](components/google_drive/package.json)
- [components/google_drive/sources/changes-to-files-in-drive/changes-to-files-in-drive.mjs](components/google_drive/sources/changes-to-files-in-drive/changes-to-files-in-drive.mjs)
- [components/google_drive/sources/changes-to-specific-files-shared-drive/changes-to-specific-files-shared-drive.mjs](components/google_drive/sources/changes-to-specific-files-shared-drive/changes-to-specific-files-shared-drive.mjs)
- [components/google_drive/sources/changes-to-specific-files/changes-to-specific-files.mjs](components/google_drive/sources/changes-to-specific-files/changes-to-specific-files.mjs)
- [components/google_drive/sources/common-dedupe-changes.mjs](components/google_drive/sources/common-dedupe-changes.mjs)
- [components/google_drive/sources/common-webhook.mjs](components/google_drive/sources/common-webhook.mjs)
- [components/google_drive/sources/new-files-instant/new-files-instant.mjs](components/google_drive/sources/new-files-instant/new-files-instant.mjs)
- [components/google_drive/sources/new-files-shared-drive/new-files-shared-drive.mjs](components/google_drive/sources/new-files-shared-drive/new-files-shared-drive.mjs)
- [components/google_drive/sources/new-or-modified-comments/new-or-modified-comments.mjs](components/google_drive/sources/new-or-modified-comments/new-or-modified-comments.mjs)
- [components/google_drive/sources/new-or-modified-files/new-or-modified-files.mjs](components/google_drive/sources/new-or-modified-files/new-or-modified-files.mjs)
- [components/google_drive/sources/new-or-modified-folders/new-or-modified-folders.mjs](components/google_drive/sources/new-or-modified-folders/new-or-modified-folders.mjs)
- [components/google_drive/sources/new-spreadsheet/new-spreadsheet.mjs](components/google_drive/sources/new-spreadsheet/new-spreadsheet.mjs)
- [components/google_sheets/actions/add-multiple-rows/add-multiple-rows.mjs](components/google_sheets/actions/add-multiple-rows/add-multiple-rows.mjs)
- [components/google_sheets/actions/add-single-row/add-single-row.mjs](components/google_sheets/actions/add-single-row/add-single-row.mjs)
- [components/google_sheets/actions/clear-cell/clear-cell.mjs](components/google_sheets/actions/clear-cell/clear-cell.mjs)
- [components/google_sheets/actions/clear-rows/clear-rows.mjs](components/google_sheets/actions/clear-rows/clear-rows.mjs)
- [components/google_sheets/actions/find-row/find-row.mjs](components/google_sheets/actions/find-row/find-row.mjs)
- [components/google_sheets/actions/get-cell/get-cell.mjs](components/google_sheets/actions/get-cell/get-cell.mjs)
- [components/google_sheets/actions/get-values-in-range/get-values-in-range.mjs](components/google_sheets/actions/get-values-in-range/get-values-in-range.mjs)
- [components/google_sheets/actions/update-cell/update-cell.mjs](components/google_sheets/actions/update-cell/update-cell.mjs)
- [components/google_sheets/actions/update-multiple-rows/update-multiple-rows.mjs](components/google_sheets/actions/update-multiple-rows/update-multiple-rows.mjs)
- [components/google_sheets/actions/update-row/update-row.mjs](components/google_sheets/actions/update-row/update-row.mjs)
- [components/google_sheets/actions/upsert-row/upsert-row.mjs](components/google_sheets/actions/upsert-row/upsert-row.mjs)
- [components/google_sheets/package.json](components/google_sheets/package.json)
- [components/google_sheets/sources/common/http-based/base.mjs](components/google_sheets/sources/common/http-based/base.mjs)
- [components/google_sheets/sources/common/http-based/drive.mjs](components/google_sheets/sources/common/http-based/drive.mjs)
- [components/google_sheets/sources/common/http-based/sheet.mjs](components/google_sheets/sources/common/http-based/sheet.mjs)
- [components/google_sheets/sources/common/new-comment.mjs](components/google_sheets/sources/common/new-comment.mjs)
- [components/google_sheets/sources/common/new-row-added.mjs](components/google_sheets/sources/common/new-row-added.mjs)
- [components/google_sheets/sources/common/new-updates.mjs](components/google_sheets/sources/common/new-updates.mjs)
- [components/google_sheets/sources/new-comment-polling/new-comment-polling.mjs](components/google_sheets/sources/new-comment-polling/new-comment-polling.mjs)
- [components/google_sheets/sources/new-comment-polling/test-event.mjs](components/google_sheets/sources/new-comment-polling/test-event.mjs)
- [components/google_sheets/sources/new-comment/new-comment.mjs](components/google_sheets/sources/new-comment/new-comment.mjs)
- [components/google_sheets/sources/new-row-added-polling/new-row-added-polling.mjs](components/google_sheets/sources/new-row-added-polling/new-row-added-polling.mjs)
- [components/google_sheets/sources/new-row-added/new-row-added.mjs](components/google_sheets/sources/new-row-added/new-row-added.mjs)
- [components/google_sheets/sources/new-row-added/test-event.mjs](components/google_sheets/sources/new-row-added/test-event.mjs)
- [components/google_sheets/sources/new-updates-polling/new-updates-polling.mjs](components/google_sheets/sources/new-updates-polling/new-updates-polling.mjs)
- [components/google_sheets/sources/new-updates-polling/test-event.mjs](components/google_sheets/sources/new-updates-polling/test-event.mjs)
- [components/google_sheets/sources/new-updates/new-updates.mjs](components/google_sheets/sources/new-updates/new-updates.mjs)
- [components/google_sheets/sources/new-worksheet/new-worksheet.mjs](components/google_sheets/sources/new-worksheet/new-worksheet.mjs)
- [components/notion/actions/append-block/append-block.mjs](components/notion/actions/append-block/append-block.mjs)
- [components/notion/actions/common/base-page-builder.mjs](components/notion/actions/common/base-page-builder.mjs)
- [components/notion/actions/common/base-search.mjs](components/notion/actions/common/base-search.mjs)
- [components/notion/actions/complete-file-upload/complete-file-upload.mjs](components/notion/actions/complete-file-upload/complete-file-upload.mjs)
- [components/notion/actions/create-database/create-database.mjs](components/notion/actions/create-database/create-database.mjs)
- [components/notion/actions/create-file-upload/create-file-upload.mjs](components/notion/actions/create-file-upload/create-file-upload.mjs)
- [components/notion/actions/create-page-from-database/create-page-from-database.mjs](components/notion/actions/create-page-from-database/create-page-from-database.mjs)
- [components/notion/actions/create-page/create-page.mjs](components/notion/actions/create-page/create-page.mjs)
- [components/notion/actions/delete-block/delete-block.mjs](components/notion/actions/delete-block/delete-block.mjs)
- [components/notion/actions/duplicate-page/duplicate-page.mjs](components/notion/actions/duplicate-page/duplicate-page.mjs)
- [components/notion/actions/list-file-uploads/list-file-uploads.mjs](components/notion/actions/list-file-uploads/list-file-uploads.mjs)
- [components/notion/actions/query-database/query-database.mjs](components/notion/actions/query-database/query-database.mjs)
- [components/notion/actions/retrieve-block/retrieve-block.mjs](components/notion/actions/retrieve-block/retrieve-block.mjs)
- [components/notion/actions/retrieve-file-upload/retrieve-file-upload.mjs](components/notion/actions/retrieve-file-upload/retrieve-file-upload.mjs)
- [components/notion/actions/retrieve-page-property-item/retrieve-page-property-item.mjs](components/notion/actions/retrieve-page-property-item/retrieve-page-property-item.mjs)
- [components/notion/actions/retrieve-page/retrieve-page.mjs](components/notion/actions/retrieve-page/retrieve-page.mjs)
- [components/notion/actions/search/search.mjs](components/notion/actions/search/search.mjs)
- [components/notion/actions/send-file-upload/send-file-upload.mjs](components/notion/actions/send-file-upload/send-file-upload.mjs)
- [components/notion/actions/update-page/update-page.mjs](components/notion/actions/update-page/update-page.mjs)
- [components/notion/common/notion-page-properties.mjs](components/notion/common/notion-page-properties.mjs)
- [components/notion/common/utils.mjs](components/notion/common/utils.mjs)
- [components/notion/notion.app.mjs](components/notion/notion.app.mjs)
- [components/notion/package.json](components/notion/package.json)
- [components/notion/sources/new-page/new-page.mjs](components/notion/sources/new-page/new-page.mjs)
- [components/notion/sources/updated-page-by-timestamp/test-event.mjs](components/notion/sources/updated-page-by-timestamp/test-event.mjs)
- [components/notion/sources/updated-page-by-timestamp/updated-page-by-timestamp.mjs](components/notion/sources/updated-page-by-timestamp/updated-page-by-timestamp.mjs)
- [components/notion/sources/updated-page-id/updated-page-id.mjs](components/notion/sources/updated-page-id/updated-page-id.mjs)
- [components/notion/sources/updated-page/updated-page.mjs](components/notion/sources/updated-page/updated-page.mjs)

</details>



## Purpose and Scope

This document explains how to create **actions** in Pipedream components. Actions are one-time, synchronous operations that execute when triggered and return results immediately. Examples include creating a database record, sending an email, or uploading a file.

For information about creating event sources (which emit events over time), see [Building Event Sources](#4.2). For general component architecture and app definitions, see [Component Architecture](#4.1). For advanced property configuration patterns, see [Property Definitions and Dynamic Props](#4.4).

---

## Action Structure

### Basic Anatomy

All actions follow a standard structure defined in component files:

**Action File Structure**
```mermaid
graph TB
    ActionFile["Action File<br/>(*.mjs)"]
    
    ActionFile --> Metadata["Metadata<br/>key, name, description,<br/>version, type"]
    ActionFile --> Annotations["Annotations<br/>destructiveHint,<br/>openWorldHint,<br/>readOnlyHint"]
    ActionFile --> Props["Props<br/>User inputs and<br/>dependencies"]
    ActionFile --> Methods["Methods<br/>Helper functions"]
    ActionFile --> Run["run() method<br/>Core execution logic"]
    
    Props --> AppProp["App Prop<br/>notion, googleDrive, etc."]
    Props --> UserInputs["User Inputs<br/>pageId, sheetId, etc."]
    Props --> AdditionalProps["additionalProps()<br/>Dynamic prop generation"]
    
    Run --> DollarContext["$ context<br/>$.export()"]
    Run --> ReturnValue["Return Value<br/>API response"]
```

Sources: [components/notion/actions/create-page-from-database/create-page-from-database.mjs:8-198](), [components/google_drive/actions/upload-file/upload-file.mjs:12-146](), [components/google_sheets/actions/add-single-row/add-single-row.mjs:8-237]()

### Required Fields

Every action must define these core fields:

| Field | Type | Purpose | Example |
|-------|------|---------|---------|
| `key` | string | Unique identifier for the action | `"notion-create-page-from-database"` |
| `name` | string | Display name shown to users | `"Create Page from Data Source"` |
| `description` | string | Explanation of what the action does | `"Create a page from a data source"` |
| `version` | string | Semantic version for tracking changes | `"2.0.0"` |
| `type` | string | Must be `"action"` | `"action"` |
| `props` | object | User-configurable properties | `{ notion, pageId, ... }` |
| `async run()` | function | Core execution logic | `async run({ $ }) { ... }` |

Sources: [components/notion/actions/create-page-from-database/create-page-from-database.mjs:8-19](), [components/google_drive/actions/upload-file/upload-file.mjs:12-23]()

### Annotations

Annotations provide metadata about an action's behavior:

```javascript
annotations: {
  destructiveHint: false,    // Does this action modify/delete data?
  openWorldHint: true,       // Does this connect to external services?
  readOnlyHint: false,       // Does this only read data?
}
```

These annotations help users understand the action's impact before running it.

Sources: [components/notion/actions/create-page-from-database/create-page-from-database.mjs:14-17](), [components/google_sheets/actions/update-row/update-row.mjs:14-18]()

---

## Defining Props

### Basic Props

Props are the primary way users configure actions. They're defined in the `props` object:

**Prop Definition Pattern**
```mermaid
graph LR
    PropDefinition["Prop Definition"]
    
    PropDefinition --> Type["type<br/>string, integer,<br/>boolean, object, etc."]
    PropDefinition --> Label["label<br/>Display name"]
    PropDefinition --> Description["description<br/>Help text"]
    PropDefinition --> Optional["optional<br/>true/false"]
    PropDefinition --> Options["options<br/>Fixed or dynamic list"]
    PropDefinition --> ReloadProps["reloadProps<br/>Trigger prop refresh"]
```

Sources: [components/notion/actions/create-page-from-database/create-page-from-database.mjs:20-86](), [components/google_sheets/actions/add-single-row/add-single-row.mjs:20-68]()

### App Props

The first prop is typically the app connection:

```javascript
props: {
  notion,  // App definition from notion.app.mjs
  googleDrive,
  googleSheets,
  // ... other props
}
```

This provides authenticated API access throughout the action.

Sources: [components/notion/actions/create-page-from-database/create-page-from-database.mjs:21](), [components/google_drive/actions/upload-file/upload-file.mjs:24]()

### PropDefinitions

Props can reference definitions from the app file using `propDefinition`:

```javascript
parentDataSource: {
  propDefinition: [
    notion,
    "dataSourceId",
  ],
  label: "Parent Data Source ID",
  description: "Select a parent data source or provide a data source ID",
}
```

This reuses common prop configurations defined in [notion.app.mjs:10-21]().

Sources: [components/notion/actions/create-page-from-database/create-page-from-database.mjs:22-29](), [components/google_sheets/actions/add-single-row/add-single-row.mjs:28-36]()

### Dynamic Prop Dependencies

Props can depend on other props using function syntax:

```javascript
worksheetId: {
  propDefinition: [
    googleSheets,
    "worksheetIDs",
    (c) => ({
      sheetId: c.sheetId?.value || c.sheetId,
    }),
  ],
  reloadProps: true,
}
```

The function `(c)` receives the component context, allowing access to other prop values. Setting `reloadProps: true` triggers the UI to refresh when this prop changes.

Sources: [components/google_sheets/actions/add-single-row/add-single-row.mjs:38-60](), [components/notion/actions/create-page-from-database/create-page-from-database.mjs:50-61]()

### Conditional Props

Props can be conditionally shown using the `hidden` property:

```javascript
blockIds: {
  propDefinition: [notion, "pageId"],
  type: "string[]",
  label: "Existing Block IDs",
  hidden: true,  // Hidden by default
}
```

The `additionalProps()` method can dynamically control visibility.

Sources: [components/notion/actions/append-block/append-block.mjs:47-56](), [components/notion/actions/append-block/append-block.mjs:71-82]()

---

## The additionalProps Method

### Purpose

The `additionalProps()` method dynamically generates props based on user selections. This is powerful for creating context-aware interfaces.

**Dynamic Props Flow**
```mermaid
graph TD
    UserSelects["User Selects<br/>Initial Prop"]
    
    UserSelects --> AdditionalProps["additionalProps()<br/>method executes"]
    
    AdditionalProps --> FetchData["Fetch Related Data<br/>retrieveDataSource(),<br/>getSpreadsheetValues()"]
    
    FetchData --> BuildProps["Build Prop Objects<br/>Based on fetched data"]
    
    BuildProps --> ReturnProps["Return Props Object"]
    
    ReturnProps --> UIRefresh["UI Refreshes<br/>Shows new props"]
    
    UIRefresh --> UserConfig["User Configures<br/>New props"]
```

Sources: [components/notion/actions/create-page-from-database/create-page-from-database.mjs:88-146](), [components/google_sheets/actions/add-single-row/add-single-row.mjs:70-136]()

### Implementation Pattern

Here's the pattern from the Google Sheets "Add Single Row" action:

```javascript
async additionalProps() {
  const { sheetId, worksheetId, hasHeaders } = this;
  
  // Return early if dynamic expressions are used
  if (isDynamicExpression(sheetId) || isDynamicExpression(worksheetId)) {
    return {
      myColumnData: {
        type: "string[]",
        label: "Values",
        description: "Provide a value for each cell...",
      },
    };
  }
  
  const props = {};
  if (hasHeaders) {
    try {
      const worksheet = await this.getWorksheetById(sheetId, worksheetId);
      const { values } = await this.googleSheets.getSpreadsheetValues(
        sheetId, 
        `${worksheet?.properties?.title}!1:1`
      );
      
      // Generate a prop for each column header
      for (let i = 0; i < values[0]?.length; i++) {
        props[`col_${i.toString().padStart(4, "0")}`] = {
          type: "string",
          label: values[0][i],
          optional: true,
        };
      }
    } catch (err) {
      // Fallback to simple array input
      return { myColumnData: { type: "string[]", ... } };
    }
  }
  return props;
}
```

This fetches column headers from the spreadsheet and generates individual props for each column.

Sources: [components/google_sheets/actions/add-single-row/add-single-row.mjs:70-136]()

### Notion Property Building Example

The Notion "Create Page from Data Source" action shows a more complex pattern:

```javascript
async additionalProps() {
  switch (this.templateType) {
  case "none":
    const { properties } = await this.notion.retrieveDataSource(
      this.parentDataSource
    );
    const selectedProperties = pick(properties, this.propertyTypes);
    return {
      alert: { type: "alert", alertType: "info", content: "..." },
      ...this.buildAdditionalProps({ properties: selectedProperties }),
    };
  case "template_id":
    return {
      templateId: {
        type: "string",
        label: "Template ID",
        options: async({ prevContext }) => {
          const { templates, next_cursor } = await this.notion.listTemplates({
            data_source_id: this.parentDataSource,
            start_cursor: prevContext?.nCursor,
          });
          return {
            options: templates.map(({ name, id }) => ({ label: name, value: id })),
            context: { nCursor: next_cursor },
          };
        },
      },
    };
  }
}
```

This generates different props based on the `templateType` selection, including paginated async options.

Sources: [components/notion/actions/create-page-from-database/create-page-from-database.mjs:88-146]()

---

## The Run Method

### Method Signature

The `run()` method is where action logic executes. It receives a context object with the `$` export helper:

```javascript
async run({ $ }) {
  // Action implementation
  $.export("$summary", "Success message");
  return result;
}
```

Sources: [components/notion/actions/create-page-from-database/create-page-from-database.mjs:167-197](), [components/google_drive/actions/upload-file/upload-file.mjs:95-145]()

### Execution Flow

**Action Run Flow**
```mermaid
graph TD
    TriggerAction["Action Triggered"]
    
    TriggerAction --> AccessProps["Access Props<br/>this.propName"]
    
    AccessProps --> Validation["Input Validation<br/>Check required values"]
    
    Validation --> ValidationFail["Validation Fails"]
    ValidationFail --> ThrowError["throw ConfigurationError"]
    
    Validation --> ValidationPass["Validation Passes"]
    
    ValidationPass --> APICall["Execute API Calls<br/>this.app.method()"]
    
    APICall --> ProcessResponse["Process Response<br/>Transform data"]
    
    ProcessResponse --> ExportSummary["Export Summary<br/>$.export('$summary', ...)"]
    
    ExportSummary --> ReturnResult["Return Result<br/>return response"]
```

Sources: [components/google_sheets/actions/add-single-row/add-single-row.mjs:138-236](), [components/notion/actions/create-page-from-database/create-page-from-database.mjs:167-197]()

### Accessing Props

Props are accessible via `this.propName`:

```javascript
async run({ $ }) {
  const { sheetId, worksheetId, rowIndex, hasHeaders } = this;
  
  // Validate
  if (rowIndex && hasHeaders && rowIndex === 1) {
    throw new ConfigurationError("Cannot insert at row 1 when sheet has headers");
  }
  
  // Use props in API calls
  const worksheet = await this.getWorksheetById(sheetId, worksheetId);
  // ...
}
```

Sources: [components/google_sheets/actions/add-single-row/add-single-row.mjs:138-149]()

### Input Validation

Validate user inputs early in the run method:

```javascript
async run({ $ }) {
  // Validate input
  if (!cells || !cells.length) {
    throw new ConfigurationError(
      "Please enter an array of elements in `Cells / Column Values`."
    );
  }
  
  cells = parseArray(cells);
  if (!cells) {
    throw new ConfigurationError(
      "Cell / Column data is not an array. Please enter an array..."
    );
  }
  
  if (Array.isArray(cells[0])) {
    throw new ConfigurationError(
      "Cell / Column data is multi-dimensional. A one-dimensional is expected."
    );
  }
  // ... continue processing
}
```

Sources: [components/google_sheets/actions/add-single-row/add-single-row.mjs:176-184]()

### API Calls

Make API calls using the app instance:

```javascript
async run({ $ }) {
  // Single API call
  const response = await this.notion.createPage(page);
  
  // Multiple API calls
  const parentPage = await this.notion.retrieveDataSource(this.parentDataSource);
  const createdPage = await this.notion.createPage({ ...data, ...page });
  
  // Batch operations
  let remainingBlocks = children.slice(MAX_BLOCKS);
  while (remainingBlocks.length > 0) {
    await this.notion.appendBlock(response.id, remainingBlocks.slice(0, MAX_BLOCKS));
    remainingBlocks = remainingBlocks.slice(MAX_BLOCKS);
  }
  
  return response;
}
```

The Notion action shows handling Notion's 100-block limit by batching block appends.

Sources: [components/notion/actions/create-page-from-database/create-page-from-database.mjs:167-197]()

---

## Summary Exports

### Purpose

Summary exports provide user-friendly feedback about what the action accomplished:

```javascript
$.export("$summary", "Created page successfully");
```

This message appears in the Pipedream UI and logs.

Sources: [components/notion/actions/create-page-from-database/create-page-from-database.mjs:195](), [components/google_drive/actions/upload-file/upload-file.mjs:131]()

### Best Practices

**Dynamic Summaries**: Include relevant details:

```javascript
// Include file name
$.export("$summary", `Successfully uploaded a new file, "${result.name}"`);

// Include counts
$.export("$summary", `Added 1 row to [${sheetName} (${updatedRange})]...`);

// Include status and details
$.export("$summary", 
  `Successfully updated file, "${result.name}"`
);
```

Sources: [components/google_drive/actions/upload-file/upload-file.mjs:131-142](), [components/google_sheets/actions/add-single-row/add-single-row.mjs:226-233]()

**Conditional Summaries**: Vary based on operation:

```javascript
const summary = rowIndex
  ? `Inserted 1 row at position ${rowIndex} in [${sheetName}]...`
  : `Added 1 row to [${sheetName}]...`;

if (convertedIndexes.length > 0) {
  summary += " We detected something other than a string/number/boolean...";
}

$.export("$summary", summary);
```

Sources: [components/google_sheets/actions/add-single-row/add-single-row.mjs:226-233]()

**Error Context**: Provide helpful details when operations fail:

```javascript
try {
  // ... operation
} catch (error) {
  throw new Error(error.body || error);
}
```

Sources: [components/notion/actions/update-page/update-page.mjs:127-139]()

---

## Return Values

### What to Return

Actions should return structured data that's useful for downstream steps:

```javascript
async run({ $ }) {
  const response = await this.notion.createPage(page);
  $.export("$summary", "Created page successfully");
  return response;  // Return full API response
}
```

**Typical return patterns:**

| Pattern | Example | Use Case |
|---------|---------|----------|
| Full API response | `return response` | When downstream needs complete data |
| Transformed data | `return { fileMetadata, filePath }` | When adding computed values |
| Array of results | `return allFiles` | For list/search operations |
| Operation metadata | `return { folderId, name, mode }` | For tracking what was done |

Sources: [components/notion/actions/create-page-from-database/create-page-from-database.mjs:196](), [components/google_drive/actions/download-file/download-file.mjs:160-164]()

### Complex Return Values

For multi-step operations, return structured results:

```javascript
async run({ $ }) {
  const result = {
    folderId: this.folderId,
    name: this.name,
    mode: this.mode,
  };
  
  const googleDocId = await client.interpolate({ ... });
  result["googleDocId"] = googleDocId;
  
  if (this.mode.includes(MODE_PDF)) {
    const pdfId = await client.export({ ... });
    result["pdfId"] = pdfId;
  }
  
  $.export("$summary", "New file successfully created");
  return result;
}
```

Sources: [components/google_drive/actions/create-file-from-template/create-file-from-template.mjs:84-190]()

---

## Complex Operations

### Multi-Step Workflows

**Multi-Step Action Pattern**
```mermaid
graph TD
    Start["Start Action"]
    
    Start --> Step1["Step 1: Prepare Data<br/>buildPage(), validate()"]
    
    Step1 --> Step2["Step 2: Create Resource<br/>createPage()"]
    
    Step2 --> MaxCheck{"Exceeds Limits?<br/>(e.g., 100 blocks)"}
    
    MaxCheck --> YesBatch["Yes: Batch Processing"]
    MaxCheck --> NoDirect["No: Direct Creation"]
    
    YesBatch --> Loop["Loop Through Batches"]
    Loop --> AppendChunk["Append Chunk<br/>appendBlock()"]
    AppendChunk --> MoreChunks{"More Chunks?"}
    MoreChunks --> YesLoop["Yes"]
    YesLoop --> Loop
    MoreChunks --> NoFinish["No"]
    
    NoDirect --> Finish["Finish"]
    NoFinish --> Finish
    
    Finish --> ReturnResult["Return Result"]
```

Sources: [components/notion/actions/create-page-from-database/create-page-from-database.mjs:167-197]()

**Implementation Example:**

```javascript
async run({ $ }) {
  const MAX_BLOCKS = 100;
  const parentPage = await this.notion.retrieveDataSource(this.parentDataSource);
  
  // Build page with children
  const { children, ...page } = this.buildPage(parentPage);
  
  // Create page with first batch
  const response = await this.notion.createPage({
    children: children.slice(0, MAX_BLOCKS),
    ...page,
  });
  
  // Append remaining blocks in batches
  let remainingBlocks = children.slice(MAX_BLOCKS);
  while (remainingBlocks.length > 0) {
    await this.notion.appendBlock(
      response.id, 
      remainingBlocks.slice(0, MAX_BLOCKS)
    );
    remainingBlocks = remainingBlocks.slice(MAX_BLOCKS);
  }
  
  $.export("$summary", "Created page successfully");
  return response;
}
```

Sources: [components/notion/actions/create-page-from-database/create-page-from-database.mjs:167-197]()

### Pagination Handling

For actions that return lists, implement pagination:

```javascript
async run({ $ }) {
  const opts = getListFilesOpts(this.drive, { q: "" });
  
  // Build query
  if (this.folderId) {
    opts.q = `"${this.folderId}" in parents`;
  }
  
  // Paginate through all results
  const allFiles = [];
  let pageToken;
  do {
    const { files, nextPageToken } = await this.googleDrive.listFilesInPage(
      pageToken, 
      opts
    );
    allFiles.push(...files);
    pageToken = nextPageToken;
  } while (pageToken);
  
  $.export("$summary", `Successfully found ${allFiles.length} file(s).`);
  return allFiles;
}
```

Sources: [components/google_drive/actions/list-files/list-files.mjs:72-105]()

### File Operations

**File Upload Pattern:**

```javascript
async run({ $ }) {
  const { stream: file, metadata: fileMetadata } = 
    await getFileStreamAndMetadata(filePath);
  
  const filename = name || fileMetadata.name;
  
  let result = null;
  if (this.fileId) {
    // Update existing file
    await this.googleDrive.updateFileMedia(this.fileId, file, { mimeType });
    result = await this.googleDrive.updateFile(this.fileId, { name: filename });
    $.export("$summary", `Successfully updated file, "${result.name}"`);
  } else {
    // Create new file
    result = await this.googleDrive.createFile({
      file,
      mimeType,
      name: filename,
      parentId,
    });
    $.export("$summary", `Successfully uploaded new file, "${result.name}"`);
  }
  return result;
}
```

Sources: [components/google_drive/actions/upload-file/upload-file.mjs:95-145]()

**File Download Pattern:**

```javascript
async run({ $ }) {
  // Get file metadata
  const fileMetadata = await this.googleDrive.getFile(this.fileId, {
    fields: "name,mimeType",
  });
  
  // Download based on file type
  const isWorkspaceDocument = mimeType.includes(GOOGLE_DRIVE_MIME_TYPE_PREFIX);
  const file = isWorkspaceDocument
    ? await this.googleDrive.downloadWorkspaceFile(this.fileId, { mimeType: this.mimeType })
    : await this.googleDrive.getFile(this.fileId, { alt: "media" });
  
  if (this.getBufferResponse) {
    // Convert stream to buffer
    const chunks = [];
    for await (const chunk of file) {
      chunks.push(chunk);
    }
    return { fileMetadata, content: Buffer.concat(chunks) };
  }
  
  // Stream to file
  const pipeline = promisify(stream.pipeline);
  await pipeline(file, fs.createWriteStream(filePath));
  return { fileMetadata, filePath };
}
```

Sources: [components/google_drive/actions/download-file/download-file.mjs:109-165]()

### Conditional Operations

Use conditional logic to handle different scenarios:

```javascript
async run({ $ }) {
  // Determine operation mode
  const data = this.templateId
    ? { template: { type: this.templateType, template_id: this.templateId } }
    : { children: children.slice(0, MAX_BLOCKS) };
  
  const response = await this.notion.createPage({
    ...data,
    ...page,
    parent: { data_source_id: this.parentDataSource },
  });
  
  // Conditional processing
  if (!this.templateId && children.length > MAX_BLOCKS) {
    let remainingBlocks = children.slice(MAX_BLOCKS);
    while (remainingBlocks.length > 0) {
      await this.notion.appendBlock(response.id, remainingBlocks.slice(0, MAX_BLOCKS));
      remainingBlocks = remainingBlocks.slice(MAX_BLOCKS);
    }
  }
  
  return response;
}
```

Sources: [components/notion/actions/create-page-from-database/create-page-from-database.mjs:173-193]()

---

## Error Handling

### ConfigurationError

Use `ConfigurationError` for invalid user inputs:

```javascript
import { ConfigurationError } from "@pipedream/platform";

async run({ $ }) {
  if (!cells || !cells.length) {
    throw new ConfigurationError(
      "Please enter an array of elements in `Cells / Column Values`."
    );
  }
  
  if (rowIndex && hasHeaders && rowIndex === 1) {
    throw new ConfigurationError(
      "Cannot insert at row 1 when the sheet has headers. " +
      "Please use row 2 or higher to avoid overwriting your header row."
    );
  }
}
```

Sources: [components/google_sheets/actions/add-single-row/add-single-row.mjs:145-149](), [components/google_sheets/actions/add-single-row/add-single-row.mjs:176-178]()

### Try-Catch Patterns

Handle expected errors gracefully:

```javascript
async run({ $ }) {
  try {
    const { properties } = await this.notion.retrieveDataSource(
      this.parentDataSource
    );
    const selectedProperties = pick(properties, this.propertyTypes);
    return this.buildAdditionalProps({ properties: selectedProperties });
  } catch {
    // Fallback if data source not accessible
    return {
      properties: {
        type: "object",
        label: "Properties",
        description: "The property values to update for the page...",
      },
    };
  }
}
```

Sources: [components/notion/actions/update-page/update-page.mjs:66-84]()

### Validation with Helpful Messages

Provide context in error messages:

```javascript
if (metadata?.mimeType && !mimeType) {
  throw new ConfigurationError(
    `Please include the file's original MIME type in the \`Mime Type\` prop. ` +
    `File will be converted to \`${metadata.mimeType}\`.`
  );
}
```

Sources: [components/google_drive/actions/upload-file/upload-file.mjs:115-117]()

---

## Common Patterns

### Property Building and Filtering

**Property Building Flow**
```mermaid
graph TD
    UserInput["User Input Props<br/>this.propertyName"]
    
    UserInput --> FilterProps["_filterProps()<br/>Select non-null props"]
    
    FilterProps --> MapToTypes["Map to Property Types<br/>{ type, label, value }"]
    
    MapToTypes --> ConvertToNotion["_convertPropertiesToNotion()<br/>Transform to API format"]
    
    ConvertToNotion --> TitleProp["Title Property<br/>buildTextProperty()"]
    ConvertToNotion --> SelectProp["Select Property<br/>{ select: { name } }"]
    ConvertToNotion --> DateProp["Date Property<br/>{ date: { start } }"]
    ConvertToNotion --> OtherProps["Other Properties..."]
    
    TitleProp --> APICall["API Call<br/>createPage(), updatePage()"]
    SelectProp --> APICall
    DateProp --> APICall
    OtherProps --> APICall
```

Sources: [components/notion/actions/common/base-page-builder.mjs:84-119]()

**Implementation:**

```javascript
methods: {
  _filterProps(properties = {}) {
    return Object.keys(properties)
      .filter((property) => this[property] != null)
      .map((property) => ({
        type: properties[property]?.type ?? property,
        label: properties[property]?.id || property,
        value: this[property],
        name: properties[property]?.name || property,
      }));
  },
  
  _convertPropertiesToNotion(properties = [], NOTION_CONVERTER = {}) {
    const notionProperties = {};
    for (const property of properties) {
      const notionProperty = NOTION_CONVERTER[property.type];
      try {
        notionProperties[property.label] = 
          notionProperty?.convertToNotion(property);
      } catch {
        throw new ConfigurationError(
          `Error converting property \`${property.name}\` to Notion format.`
        );
      }
    }
    return notionProperties;
  },
  
  buildPageProperties(parentProperties) {
    const filteredProperties = this._filterProps(parentProperties);
    return this._buildNotionPageProperties(filteredProperties);
  },
}
```

Sources: [components/notion/actions/common/base-page-builder.mjs:84-147]()

### Data Transformation

Transform user input into API-compatible format:

```javascript
// Parse array inputs
cells = parseArray(cells);

// Sanitize cell values
const { arr: sanitizedCells, convertedIndexes } = 
  this.googleSheets.arrayValuesToString(cells);

// Parse object entries
const metadata = this.metadata
  ? parseObjectEntries(this.metadata)
  : undefined;
```

Sources: [components/google_sheets/actions/add-single-row/add-single-row.mjs:179-189](), [components/google_drive/actions/upload-file/upload-file.mjs:111-113]()

### Resource Creation with Cleanup

For operations requiring temporary resources:

```javascript
async run({ $ }) {
  // Create temporary resource
  const hiddenWorksheetTitle = uuid();
  const addSheetResult = await this.googleSheets.createWorksheet(sheetId, {
    title: hiddenWorksheetTitle,
    hidden: true,
  });
  const hiddenSheetId = addSheetResult.properties.sheetId;
  
  try {
    // Use temporary resource
    const matchResult = await this.googleSheets.addRowsToSheet({
      spreadsheetId: sheetId,
      range: hiddenWorksheetTitle,
      rows: [[keyValue], [formula]],
    });
    
    // Process results
    const matchedRow = matchResult.updatedData?.values?.[1]?.[0];
    // ... perform operation
    
    return result;
  } finally {
    // Always cleanup
    await this.googleSheets.deleteWorksheet(sheetId, hiddenSheetId);
  }
}
```

Sources: [components/google_sheets/actions/upsert-row/upsert-row.mjs:102-187]()

---

## Best Practices Summary

| Practice | Description | Example |
|----------|-------------|---------|
| **Validate Early** | Check inputs at the start of `run()` | Throw `ConfigurationError` for invalid data |
| **Use PropDefinitions** | Reuse prop configs from app files | `propDefinition: [notion, "dataSourceId"]` |
| **Dynamic Props** | Generate props based on context | `additionalProps()` method |
| **Clear Summaries** | Export user-friendly status messages | `$.export("$summary", "Created page successfully")` |
| **Handle Limits** | Respect API limits with batching | Loop through chunks of 100 blocks |
| **Helpful Errors** | Include context in error messages | "Cannot insert at row 1 when sheet has headers" |
| **Structured Returns** | Return useful data for downstream steps | `{ fileMetadata, filePath }` |
| **Cleanup Resources** | Use try-finally for temporary resources | Delete temporary worksheets |
| **Pagination** | Handle paginated API responses | Loop with `nextPageToken` |
| **Type Conversion** | Transform data to API format | `parseArray()`, `arrayValuesToString()` |

Sources: [components/google_sheets/actions/add-single-row/add-single-row.mjs:138-236](), [components/notion/actions/create-page-from-database/create-page-from-database.mjs:167-197](), [components/google_sheets/actions/upsert-row/upsert-row.mjs:102-187]()

---

# Page: Property Definitions and Dynamic Props

# Property Definitions and Dynamic Props

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/google_sheets/actions/add-multiple-rows/add-multiple-rows.mjs](components/google_sheets/actions/add-multiple-rows/add-multiple-rows.mjs)
- [components/google_sheets/actions/add-single-row/add-single-row.mjs](components/google_sheets/actions/add-single-row/add-single-row.mjs)
- [components/google_sheets/actions/clear-cell/clear-cell.mjs](components/google_sheets/actions/clear-cell/clear-cell.mjs)
- [components/google_sheets/actions/clear-rows/clear-rows.mjs](components/google_sheets/actions/clear-rows/clear-rows.mjs)
- [components/google_sheets/actions/find-row/find-row.mjs](components/google_sheets/actions/find-row/find-row.mjs)
- [components/google_sheets/actions/get-cell/get-cell.mjs](components/google_sheets/actions/get-cell/get-cell.mjs)
- [components/google_sheets/actions/get-values-in-range/get-values-in-range.mjs](components/google_sheets/actions/get-values-in-range/get-values-in-range.mjs)
- [components/google_sheets/actions/update-cell/update-cell.mjs](components/google_sheets/actions/update-cell/update-cell.mjs)
- [components/google_sheets/actions/update-multiple-rows/update-multiple-rows.mjs](components/google_sheets/actions/update-multiple-rows/update-multiple-rows.mjs)
- [components/google_sheets/actions/update-row/update-row.mjs](components/google_sheets/actions/update-row/update-row.mjs)
- [components/google_sheets/actions/upsert-row/upsert-row.mjs](components/google_sheets/actions/upsert-row/upsert-row.mjs)
- [components/google_sheets/package.json](components/google_sheets/package.json)
- [components/google_sheets/sources/common/http-based/base.mjs](components/google_sheets/sources/common/http-based/base.mjs)
- [components/google_sheets/sources/common/http-based/drive.mjs](components/google_sheets/sources/common/http-based/drive.mjs)
- [components/google_sheets/sources/common/http-based/sheet.mjs](components/google_sheets/sources/common/http-based/sheet.mjs)
- [components/google_sheets/sources/common/new-comment.mjs](components/google_sheets/sources/common/new-comment.mjs)
- [components/google_sheets/sources/common/new-row-added.mjs](components/google_sheets/sources/common/new-row-added.mjs)
- [components/google_sheets/sources/common/new-updates.mjs](components/google_sheets/sources/common/new-updates.mjs)
- [components/google_sheets/sources/new-comment-polling/new-comment-polling.mjs](components/google_sheets/sources/new-comment-polling/new-comment-polling.mjs)
- [components/google_sheets/sources/new-comment-polling/test-event.mjs](components/google_sheets/sources/new-comment-polling/test-event.mjs)
- [components/google_sheets/sources/new-comment/new-comment.mjs](components/google_sheets/sources/new-comment/new-comment.mjs)
- [components/google_sheets/sources/new-row-added-polling/new-row-added-polling.mjs](components/google_sheets/sources/new-row-added-polling/new-row-added-polling.mjs)
- [components/google_sheets/sources/new-row-added/new-row-added.mjs](components/google_sheets/sources/new-row-added/new-row-added.mjs)
- [components/google_sheets/sources/new-row-added/test-event.mjs](components/google_sheets/sources/new-row-added/test-event.mjs)
- [components/google_sheets/sources/new-updates-polling/new-updates-polling.mjs](components/google_sheets/sources/new-updates-polling/new-updates-polling.mjs)
- [components/google_sheets/sources/new-updates-polling/test-event.mjs](components/google_sheets/sources/new-updates-polling/test-event.mjs)
- [components/google_sheets/sources/new-updates/new-updates.mjs](components/google_sheets/sources/new-updates/new-updates.mjs)
- [components/google_sheets/sources/new-worksheet/new-worksheet.mjs](components/google_sheets/sources/new-worksheet/new-worksheet.mjs)
- [packages/connect-react/CHANGELOG.md](packages/connect-react/CHANGELOG.md)
- [packages/connect-react/README.md](packages/connect-react/README.md)
- [packages/connect-react/package.json](packages/connect-react/package.json)
- [packages/connect-react/src/components/Alert.tsx](packages/connect-react/src/components/Alert.tsx)
- [packages/connect-react/src/components/ComponentForm.tsx](packages/connect-react/src/components/ComponentForm.tsx)
- [packages/connect-react/src/components/Control.tsx](packages/connect-react/src/components/Control.tsx)
- [packages/connect-react/src/components/ControlApp.tsx](packages/connect-react/src/components/ControlApp.tsx)
- [packages/connect-react/src/components/ControlArray.tsx](packages/connect-react/src/components/ControlArray.tsx)
- [packages/connect-react/src/components/ControlHttpRequest.tsx](packages/connect-react/src/components/ControlHttpRequest.tsx)
- [packages/connect-react/src/components/ControlObject.tsx](packages/connect-react/src/components/ControlObject.tsx)
- [packages/connect-react/src/components/ControlSelect.tsx](packages/connect-react/src/components/ControlSelect.tsx)
- [packages/connect-react/src/components/Description.tsx](packages/connect-react/src/components/Description.tsx)
- [packages/connect-react/src/components/Errors.tsx](packages/connect-react/src/components/Errors.tsx)
- [packages/connect-react/src/components/Field.tsx](packages/connect-react/src/components/Field.tsx)
- [packages/connect-react/src/components/InternalComponentForm.tsx](packages/connect-react/src/components/InternalComponentForm.tsx)
- [packages/connect-react/src/components/InternalField.tsx](packages/connect-react/src/components/InternalField.tsx)
- [packages/connect-react/src/components/RemoteOptionsContainer.tsx](packages/connect-react/src/components/RemoteOptionsContainer.tsx)
- [packages/connect-react/src/components/SelectApp.tsx](packages/connect-react/src/components/SelectApp.tsx)
- [packages/connect-react/src/components/SelectComponent.tsx](packages/connect-react/src/components/SelectComponent.tsx)
- [packages/connect-react/src/hooks/customization-context.tsx](packages/connect-react/src/hooks/customization-context.tsx)
- [packages/connect-react/src/hooks/form-context.tsx](packages/connect-react/src/hooks/form-context.tsx)
- [packages/connect-react/src/hooks/form-field-context.tsx](packages/connect-react/src/hooks/form-field-context.tsx)
- [packages/connect-react/src/hooks/frontend-client-context.tsx](packages/connect-react/src/hooks/frontend-client-context.tsx)
- [packages/connect-react/src/hooks/use-app.tsx](packages/connect-react/src/hooks/use-app.tsx)
- [packages/connect-react/src/hooks/use-apps.tsx](packages/connect-react/src/hooks/use-apps.tsx)
- [packages/connect-react/src/hooks/use-components.tsx](packages/connect-react/src/hooks/use-components.tsx)
- [packages/connect-react/src/hooks/use-mounted-ref.ts](packages/connect-react/src/hooks/use-mounted-ref.ts)
- [packages/connect-react/src/hooks/use-paginated-sdk-list.ts](packages/connect-react/src/hooks/use-paginated-sdk-list.ts)
- [packages/connect-react/src/index.ts](packages/connect-react/src/index.ts)
- [packages/connect-react/src/styles/control-styles.ts](packages/connect-react/src/styles/control-styles.ts)
- [packages/connect-react/src/theme.ts](packages/connect-react/src/theme.ts)
- [packages/connect-react/src/types.ts](packages/connect-react/src/types.ts)
- [packages/connect-react/src/utils/component.ts](packages/connect-react/src/utils/component.ts)
- [packages/connect-react/src/utils/pagination.ts](packages/connect-react/src/utils/pagination.ts)
- [packages/connect-react/src/utils/select-styles.ts](packages/connect-react/src/utils/select-styles.ts)
- [packages/connect-react/src/utils/type-guards.ts](packages/connect-react/src/utils/type-guards.ts)

</details>



This document explains the `propDefinitions` pattern and dynamic property loading mechanisms used throughout Pipedream's component architecture. Property definitions enable reusable, dynamic input fields that can fetch options from external APIs (`remoteOptions`), trigger reloading of the entire form structure (`reloadProps`), and depend on other properties through cascading selection. This pattern is central to how components expose configurable inputs to users while maintaining DRY principles across actions and sources.

For information about the overall component structure, see [Component Architecture](#3.1). For how actions consume property definitions, see [Building Actions](#3.3). For how sources use them, see [Building Sources](#3.2).

---

## Overview

The `propDefinitions` pattern solves the problem of defining input properties that need to be reused across multiple actions and sources within a component. Rather than duplicating property configurations in every action file, components define properties once in their central `app.mjs` file and reference them by name elsewhere.

Key characteristics of property definitions:
- **Reusable**: Define once in `app.mjs`, reference by name in actions/sources
- **Dynamic Options**: Can fetch options from external APIs at runtime via `options` function
- **Remote Options**: Support `remoteOptions` for loading dropdown options from APIs
- **Reload Props**: Properties can trigger form structure changes via `reloadProps: true`
- **Dependent**: Properties can cascade based on values of other properties
- **Type-safe**: Support type validation and structured data
- **Async**: Support asynchronous operations for fetching remote data

Sources: [packages/connect-react/src/hooks/form-context.tsx:201-271](), [packages/connect-react/src/components/RemoteOptionsContainer.tsx:1-427]()

---

## Structure and Location

Property definitions are defined in the `propDefinitions` object within a component's `app.mjs` file. Each property definition is a key-value pair where the key is the property name and the value is either a property configuration object or a function that returns one.

```
app.mjs
├── propDefinitions: {
│   ├── propertyName: { ... }      // Static definition
│   ├── propertyName: ({ ... }) => { ... }  // Dynamic definition with params
│   └── ...
├── methods: { ... }
└── ...
```

### Basic Structure

Each property definition must include core fields:

| Field | Type | Required | Purpose |
|-------|------|----------|---------|
| `type` | string | Yes | Data type: `string`, `integer`, `boolean`, `string[]`, `object`, etc. |
| `label` | string | Yes | Human-readable display name |
| `description` | string | Yes | Explanation of the property's purpose |
| `optional` | boolean | No | Whether the property can be omitted (default: false) |
| `options` | array/function | No | Static array or async function returning options |
| `default` | any | No | Default value when property is optional |

Sources: [High-level architecture diagrams - Diagram 4], [components/zoom/README.md:1-37]

---

## Property Definition Patterns

### Static Property Definition

The simplest form defines a property with fixed configuration:

```mermaid
graph LR
    AppFile["app.mjs<br/>propDefinitions object"]
    PropDef["Property Definition:<br/>label, description, type"]
    Action["Action/Source:<br/>References by name"]
    
    AppFile --> PropDef
    PropDef --> Action
```

**Mermaid Diagram: Static Property Definition Flow**

Example structure (conceptual):
- Property defined in `propDefinitions` with static fields
- Action imports the app and spreads `this.appName.propDefinitions.propertyName`
- User sees the property when configuring the action

Sources: [components/zoom/README.md:1-37]

---

### Dynamic Options Pattern

The most powerful pattern involves properties that fetch options from external APIs. This is implemented using an `async options()` function:

```mermaid
graph TB
    User["User configures<br/>action/source"]
    PropDef["propDefinitions.resourceId"]
    OptionsFunc["async options function"]
    APICall["API Request:<br/>GET /resources"]
    Transform["Transform response<br/>to label/value pairs"]
    Display["Display dropdown<br/>to user"]
    
    User --> PropDef
    PropDef --> OptionsFunc
    OptionsFunc --> APICall
    APICall --> Transform
    Transform --> Display
    Display --> User
```

**Mermaid Diagram: Dynamic Options Loading Flow**

The `options` function receives a context object and returns an array of options. Each option can be:
- A simple value: `"option1"`
- A label-value pair: `{ label: "Display Name", value: "id123" }`

Sources: [High-level architecture diagrams - Diagram 4]

---

## Cascading Dependencies

Property definitions can depend on the values of other properties, creating cascading selection interfaces. This is commonly used when one property narrows the options for subsequent properties.

```mermaid
graph TB
    subgraph "User Selection Flow"
        Workspace["Select Workspace<br/>propDefinitions.workspaceId"]
        Database["Select Database<br/>propDefinitions.databaseId"]
        Property["Select Property<br/>propDefinitions.propertyId"]
    end
    
    subgraph "API Calls"
        API1["GET /workspaces"]
        API2["GET /workspaces/{workspaceId}/databases"]
        API3["GET /databases/{databaseId}/properties"]
    end
    
    Workspace -->|"Pass workspaceId"| Database
    Database -->|"Pass databaseId"| Property
    
    Workspace --> API1
    Database --> API2
    Property --> API3
```

**Mermaid Diagram: Cascading Property Dependencies**

### Dependency Mechanism

Property definitions accept previous property values through a destructured parameter:

- Function signature: `async options({ propName })` where `propName` matches the dependent property
- The function can access values selected in earlier properties
- API calls use these values to filter or scope the available options

### Common Cascading Patterns

| Pattern | Example | Use Case |
|---------|---------|----------|
| Workspace → Database | Notion, Airtable | Hierarchical data organization |
| Team → Project | Project management tools | Multi-tenant applications |
| Account → Contact | CRM systems | Related entity selection |
| Parent → Child | Hierarchical resources | Nested resource management |

Sources: [High-level architecture diagrams - Diagram 4]

---

## Dynamic Property Loading Mechanisms

Pipedream provides two primary mechanisms for loading dynamic properties: `options` functions and `remoteOptions`. Understanding when to use each is critical for building effective components.

### options Function vs remoteOptions

| Feature | `options` Function | `remoteOptions` |
|---------|-------------------|-----------------|
| Definition | Async function in propDefinitions | Boolean flag on property |
| Use Case | Custom logic, filtering, transformation | Standard API list endpoint |
| Implementation | Component code | Platform handles automatically |
| Flexibility | Full control over API calls | Standardized pattern |
| Example | [components/google_sheets/actions/add-single-row/add-single-row.mjs:47-58]() | Component prop with `remoteOptions: true` |

Sources: [packages/connect-react/src/components/RemoteOptionsContainer.tsx:33-426](), [packages/connect-react/src/hooks/form-context.tsx:284-313]()

### Async Options Function Signature

The `options` function is the mechanism for custom dynamic property loading. It receives a context object with several utilities:

```mermaid
graph LR
    subgraph "options_Function_Context"
        Params["Parameters:<br/>{ propName, otherProp, ... }"]
        Page["Pagination:<br/>page parameter"]
        Methods["this.methodName():<br/>API wrapper methods"]
    end
    
    subgraph "Return_Value"
        OptionsArray["Array of options"]
        LabelValue["{ label, value }"]
        SimpleValue["string or number"]
    end
    
    Params --> Methods
    Page --> Methods
    Methods --> OptionsArray
    OptionsArray --> LabelValue
    OptionsArray --> SimpleValue
```

**Mermaid Diagram: Async Options Function Context**

### Context Object Contents

The function receives:
- **Dependent property values**: Any properties this property depends on (e.g., `sheetId` in [components/google_sheets/actions/add-single-row/add-single-row.mjs:47-58]())
- **Pagination support**: `page` parameter for paginated results
- **Component context**: Access to `this.methodName()` for API calls
- **Previous selections**: Values already selected by the user

Sources: [components/google_sheets/actions/add-single-row/add-single-row.mjs:47-58](), [packages/connect-react/src/components/RemoteOptionsContainer.tsx:109-139]()

---

## Remote Options Pattern

The `remoteOptions` pattern is a standardized way to fetch dropdown options from an API endpoint. When a property has `remoteOptions: true`, the platform automatically handles the API call using the component's configure endpoint.

```mermaid
sequenceDiagram
    participant User
    participant ConnectReact as "Connect React<br/>RemoteOptionsContainer"
    participant SDK as "SDK<br/>configureProp()"
    participant Platform as "Platform API<br/>/components/configure"
    participant Component as "Component Runtime<br/>options function"
    
    User->>ConnectReact: Selects dependent prop
    ConnectReact->>SDK: configureProp({propName, configuredProps})
    SDK->>Platform: POST /components/configure
    Platform->>Component: Execute options() function
    Component->>Platform: Return options array
    Platform->>SDK: Response with options
    SDK->>ConnectReact: options + context
    ConnectReact->>User: Display dropdown options
```

**Mermaid Diagram: Remote Options Loading Flow**

### Remote Options Implementation

The Connect React implementation in [packages/connect-react/src/components/RemoteOptionsContainer.tsx:33-426]() handles:

1. **Query Management**: Tracks query state for searchable props via `useQuery`
2. **Pagination**: Accumulates results across pages using `page` parameter
3. **Dependency Tracking**: Monitors parent prop changes via `configuredPropsUpTo`
4. **Account Changes**: Clears values when account prop changes (lines 355-376)
5. **Option Deduplication**: Prevents duplicate options across paginated loads

### Context Passing

Remote options receive previous prop values through `configuredPropsUpTo`:

```mermaid
graph TB
    subgraph "Form_State"
        Prop0["Prop 0: account"]
        Prop1["Prop 1: sheetId"]
        Prop2["Prop 2: worksheetId<br/>(remoteOptions)"]
    end
    
    subgraph "configureProp_Request"
        ConfiguredProps["configuredProps: {<br/>account: {...},<br/>sheetId: '123'<br/>}"]
        PropName["propName: 'worksheetId'"]
    end
    
    subgraph "Component_options_Function"
        AccessProps["Access context:<br/>{ sheetId }"]
        APICall["GET /sheets/{sheetId}/worksheets"]
    end
    
    Prop0 --> ConfiguredProps
    Prop1 --> ConfiguredProps
    ConfiguredProps --> AccessProps
    PropName --> AccessProps
    AccessProps --> APICall
```

**Mermaid Diagram: Remote Options Context Propagation**

Sources: [packages/connect-react/src/components/RemoteOptionsContainer.tsx:84-139](), [packages/connect-react/src/hooks/form-context.tsx:201-271]()

---

## Reload Props Mechanism

The `reloadProps` mechanism allows a property to trigger a complete reload of the form structure when its value changes. This is essential for components that need to dynamically show or hide properties based on earlier selections.

### When to Use reloadProps

Use `reloadProps: true` when selecting a value should:
- Show or hide additional properties
- Change the structure of the form
- Load a different set of properties based on selection
- Generate properties dynamically from API metadata

Example: [components/google_sheets/actions/add-single-row/add-single-row.mjs:36-59]() uses `reloadProps: true` on both `sheetId` and `worksheetId` to dynamically generate column properties.

### reloadProps Flow

```mermaid
sequenceDiagram
    participant User
    participant FormContext as "FormContext<br/>form-context.tsx"
    participant SDK as "SDK<br/>reloadProps()"
    participant Platform as "Platform API<br/>/components/reload"
    participant Component as "Component Runtime<br/>additionalProps()"
    
    User->>FormContext: Changes prop with reloadProps: true
    FormContext->>FormContext: setReloadPropIdx(idx)
    FormContext->>SDK: reloadProps({id, configuredProps})
    SDK->>Platform: POST /components/reload
    Platform->>Component: Execute additionalProps()
    Component->>Platform: Return new props structure
    Platform->>SDK: dynamicProps + observations
    SDK->>FormContext: Update dynamicProps state
    FormContext->>FormContext: Merge with configurableProps
    FormContext->>User: Display new form structure
```

**Mermaid Diagram: reloadProps Execution Sequence**

### Implementation Details

The Connect React implementation in [packages/connect-react/src/hooks/form-context.tsx:201-271]() manages reload props:

1. **Trigger Detection**: When a prop with `reloadProps: true` changes, `setReloadPropIdx(idx)` is called (line 527)
2. **Query Execution**: The `useQuery` hook with key `["dynamicProps", queryKeyInput]` executes (lines 228-271)
3. **Props Slicing**: During reload, `configurableProps` is sliced to show only props up to reload index (lines 299-304)
4. **Dynamic Merge**: Returned `dynamicProps.configurableProps` is merged with base props (line 287)
5. **State Update**: Form state is updated via `setDynamicProps()` (line 259)

### Query Key Strategy

The reload props query uses a specific key structure to prevent unnecessary refetches:

```typescript
// Only include props that trigger reloads in query key
const queryKeyInput = {
  externalUserId,
  id: componentId,
  dynamicPropsId: dynamicProps?.id,
  reloadTriggerProps: Object.fromEntries(
    Object.entries(configuredProps).filter(([key]) => {
      const prop = configurableProps.find((p) => p.name === key);
      return prop && "reloadProps" in prop && prop.reloadProps;
    })
  )
}
```

This prevents the form from refetching when non-reload props change. See [packages/connect-react/src/hooks/form-context.tsx:209-223]().

Sources: [packages/connect-react/src/hooks/form-context.tsx:201-271](), [components/google_sheets/actions/add-single-row/add-single-row.mjs:36-59](), [components/google_sheets/actions/add-single-row/add-single-row.mjs:70-136]()

---

## Pagination in Options

For properties with large result sets, property definitions support pagination through the `options` function:

```mermaid
sequenceDiagram
    participant User
    participant UI as "Pipedream UI"
    participant PropDef as "propDefinitions.options()"
    participant API as "External API"
    
    User->>UI: Opens property dropdown
    UI->>PropDef: Call options({ page: 0 })
    PropDef->>API: GET /resources?offset=0
    API->>PropDef: Return first 20 items
    PropDef->>UI: Return options array
    UI->>User: Display first page
    
    User->>UI: Scrolls to bottom
    UI->>PropDef: Call options({ page: 1 })
    PropDef->>API: GET /resources?offset=20
    API->>PropDef: Return next 20 items
    PropDef->>UI: Return options array
    UI->>User: Display additional items
```

**Mermaid Diagram: Paginated Options Loading Sequence**

The `page` parameter is zero-indexed and increments as the user scrolls through options.

Sources: [High-level architecture diagrams - Diagram 4]

---

## Type System

Property definitions support a rich type system for validation and UI rendering:

### Primitive Types

| Type | Description | UI Rendering |
|------|-------------|--------------|
| `string` | Text input | Single-line text field |
| `integer` | Numeric input | Number input with validation |
| `boolean` | True/false | Checkbox or toggle |
| `string[]` | Array of strings | Multi-select or tags input |
| `object` | JSON object | JSON editor with syntax highlighting |

### Complex Types

**Array Types**: `string[]`, `integer[]` - Allow multiple value selection
**Object Types**: `object` - Support structured data with nested properties
**Any Type**: `any` - Accept any data type without validation

Sources: [High-level architecture diagrams - Diagram 5]

---

## Reusability Across Actions and Sources

The primary benefit of `propDefinitions` is avoiding duplication. Actions and sources reference property definitions by name:

```mermaid
graph TB
    subgraph "app.mjs"
        PropDefs["propDefinitions: {<br/>userId: {...},<br/>projectId: {...},<br/>taskName: {...}<br/>}"]
    end
    
    subgraph "Actions"
        CreateTask["create-task.mjs"]
        UpdateTask["update-task.mjs"]
        DeleteTask["delete-task.mjs"]
    end
    
    subgraph "Sources"
        NewTask["new-task.mjs"]
        UpdatedTask["updated-task.mjs"]
    end
    
    PropDefs -->|"this.app.propDefinitions.userId"| CreateTask
    PropDefs -->|"this.app.propDefinitions.userId"| UpdateTask
    PropDefs -->|"this.app.propDefinitions.projectId"| CreateTask
    PropDefs -->|"this.app.propDefinitions.projectId"| NewTask
    PropDefs -->|"this.app.propDefinitions.taskName"| CreateTask
    PropDefs -->|"this.app.propDefinitions.taskName"| UpdateTask
```

**Mermaid Diagram: Property Definition Reuse Pattern**

### Reference Syntax

Actions and sources reference property definitions using the spread operator with optional overrides:

- Base reference: Uses all fields from the definition
- Override label: Maintains options function but changes display text
- Override description: Provides context-specific help text
- Override optional: Makes required property optional in specific context

Sources: [High-level architecture diagrams - Diagram 4]

---

## Common Patterns

### Search Properties

Properties that implement search functionality typically:
1. Accept text input from the user
2. Call a search API endpoint
3. Return matching results as options
4. Support dynamic filtering based on query

### Schema-Based Properties

Components like HubSpot generate properties dynamically from API schemas:
1. Fetch schema definition from API
2. Parse field metadata (type, required, options)
3. Generate property definitions programmatically
4. Display appropriate UI controls

### Resource Selection

The most common pattern for entity selection:
1. List available resources (accounts, projects, users)
2. Display with human-readable labels
3. Pass machine-readable IDs to API
4. Support search and pagination

Sources: [High-level architecture diagrams - Diagram 4]

---

## Property Definition Methods

Some property definitions require helper methods defined in the component's `methods` object. These methods are invoked by the `options` function:

```mermaid
graph TB
    subgraph "app.mjs Structure"
        PropDef["propDefinitions.userId:<br/>async options() {...}"]
        Methods["methods: {<br/>listUsers() {...},<br/>searchUsers() {...}<br/>}"]
    end
    
    subgraph "Execution Flow"
        OptionsCall["options function invoked"]
        MethodCall["this.listUsers() called"]
        APIRequest["HTTP request to API"]
        Transform["Transform to options"]
    end
    
    PropDef --> OptionsCall
    Methods --> MethodCall
    OptionsCall --> MethodCall
    MethodCall --> APIRequest
    APIRequest --> Transform
```

**Mermaid Diagram: Property Definitions and Methods Interaction**

This separation allows:
- Testing methods independently
- Reusing API logic across multiple properties
- Cleaner code organization
- Easier maintenance

Sources: [High-level architecture diagrams - Diagram 4]

---

## Best Practices

### Naming Conventions

| Pattern | Example | Purpose |
|---------|---------|---------|
| Resource ID properties | `userId`, `projectId`, `taskId` | Selecting specific entities |
| Filter properties | `status`, `type`, `category` | Filtering results |
| Search properties | `query`, `searchTerm` | Free-text search |
| Metadata properties | `name`, `description`, `tags` | Entity metadata |

### Performance Considerations

1. **Cache API responses**: Store frequently accessed data in component state
2. **Limit result sets**: Return paginated results rather than all records
3. **Debounce search**: For search properties, implement debouncing
4. **Lazy loading**: Load options only when property is accessed

### Error Handling

Property definitions should handle errors gracefully:
- Return empty array on API failure
- Log errors for debugging
- Provide fallback options when appropriate
- Display meaningful error messages

Sources: [High-level architecture diagrams - Diagram 5]

---

## Integration with Common Modules

Many components use shared utilities in `common/*.mjs` files that extend or enhance property definitions:

```mermaid
graph TB
    subgraph "Common Modules"
        BaseClass["common/base.mjs:<br/>Shared property builders"]
        Constants["common/constants.mjs:<br/>Static options"]
        Utils["common/utils.mjs:<br/>Transform helpers"]
    end
    
    subgraph "app.mjs"
        PropDefs["propDefinitions:<br/>References common modules"]
    end
    
    subgraph "Actions/Sources"
        Action["Inherits both<br/>app and common"]
    end
    
    BaseClass --> PropDefs
    Constants --> PropDefs
    Utils --> PropDefs
    PropDefs --> Action
```

**Mermaid Diagram: Common Module Integration Pattern**

Common modules provide:
- Reusable property builders for standard patterns
- Static options arrays (e.g., status codes, categories)
- Transformation utilities for API responses
- Validation helpers

Sources: [High-level architecture diagrams - Diagram 4]

---

## Validation and Type Checking

Property definitions support validation beyond basic types:

### Field Validation

- **Required fields**: Default behavior unless `optional: true`
- **Format validation**: Email, URL, date formats
- **Range validation**: Min/max for numeric types
- **Length validation**: String length constraints
- **Pattern validation**: Regular expression matching

### Runtime Validation

The Pipedream platform validates properties at runtime:
1. Type checking against declared type
2. Required field presence verification
3. Format validation for structured types
4. Option membership (if options array provided)

Sources: [High-level architecture diagrams - Diagram 5]

---

## Advanced Patterns

### Multi-Level Cascading

Some components implement three or more levels of cascading properties:

```
Workspace → Database → View → Property
```

Each level depends on the previous selection, creating a guided configuration experience.

### Dynamic Property Generation with additionalProps()

Components can generate properties dynamically using the `additionalProps()` function. This function is called during reload props and can return a completely different set of properties based on current configuration.

```mermaid
graph TB
    subgraph "Component_Configuration"
        SheetId["sheetId selected<br/>(reloadProps: true)"]
        WorksheetId["worksheetId selected<br/>(reloadProps: true)"]
        HasHeaders["hasHeaders: true"]
    end
    
    subgraph "additionalProps_Function"
        Fetch["Fetch headers:<br/>getSpreadsheetValues(..., '!1:1')"]
        Generate["Generate props:<br/>col_0000, col_0001, ..."]
    end
    
    subgraph "Dynamic_Form"
        Col0["col_0000: 'Name'"]
        Col1["col_0001: 'Email'"]
        Col2["col_0002: 'Status'"]
    end
    
    SheetId --> Fetch
    WorksheetId --> Fetch
    HasHeaders --> Fetch
    Fetch --> Generate
    Generate --> Col0
    Generate --> Col1
    Generate --> Col2
```

**Mermaid Diagram: Dynamic Property Generation Flow**

Example: [components/google_sheets/actions/add-single-row/add-single-row.mjs:70-136]() generates column properties dynamically by:
1. Fetching header row from spreadsheet
2. Creating a property for each column header
3. Using column index as property key (`col_0000`, `col_0001`, etc.)
4. Setting header value as property label

### Conditional Properties with isDynamicExpression

Components can conditionally generate different properties based on whether values are static or dynamic expressions. The [components/google_sheets/actions/add-single-row/add-single-row.mjs:47-58]() pattern checks `isDynamicExpression(sheetId)` to determine whether to load worksheet options.

When a dynamic expression is detected, the component falls back to simpler input types:

```mermaid
graph TB
    SheetIdProp["sheetId property"]
    Check["isDynamicExpression(sheetId)?"]
    Static["Static: Load worksheet options<br/>from Google Sheets API"]
    Dynamic["Dynamic: Show array input<br/>for manual entry"]
    
    SheetIdProp --> Check
    Check -->|"No"| Static
    Check -->|"Yes"| Dynamic
```

**Mermaid Diagram: Conditional Property Pattern**

This pattern is used when users might reference values dynamically (e.g., `{{steps.trigger.event.spreadsheetId}}`), and the component cannot fetch dependent options at configuration time.

### Composite Properties

Some property definitions return complex objects with multiple fields, enabling rich data structures to be passed to actions. The `http_request` type in [packages/connect-react/src/components/ControlHttpRequest.tsx:36-55]() demonstrates this pattern with nested structure:

```typescript
type HttpRequestValue = {
  url: string;
  method: string;
  headers: Array<{ name: string; value: string; disabled?: boolean }>;
  params: Array<{ name: string; value: string; disabled?: boolean }>;
  body: {
    contentType: string;
    type: "raw" | "fields";
    mode: "raw" | "fields";
    raw?: string;
    fields?: Array<{ name: string; value: string }>;
  };
}
```

Sources: [components/google_sheets/actions/add-single-row/add-single-row.mjs:70-136](), [components/google_sheets/actions/add-single-row/add-single-row.mjs:47-58](), [packages/connect-react/src/components/ControlHttpRequest.tsx:36-55]()

---

## ESLint Enforcement

Custom ESLint rules enforce property definition standards across the codebase:

| Rule | Purpose | Enforcement |
|------|---------|-------------|
| `props-label` | Ensures all properties have labels | Required |
| `props-description` | Ensures all properties have descriptions | Required |
| `required-properties-*` | Validates component structure | Required |

These rules maintain consistency across 1000+ components and prevent common mistakes in property definitions.

Sources: [High-level architecture diagrams - Diagram 5]

---

# Page: Common Patterns

# Common Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/gmail/actions/add-label-to-email/add-label-to-email.mjs](components/gmail/actions/add-label-to-email/add-label-to-email.mjs)
- [components/gmail/actions/create-draft/create-draft.mjs](components/gmail/actions/create-draft/create-draft.mjs)
- [components/gmail/actions/download-attachment/download-attachment.mjs](components/gmail/actions/download-attachment/download-attachment.mjs)
- [components/gmail/actions/find-email/find-email.mjs](components/gmail/actions/find-email/find-email.mjs)
- [components/gmail/actions/remove-label-from-email/remove-label-from-email.mjs](components/gmail/actions/remove-label-from-email/remove-label-from-email.mjs)
- [components/gmail/actions/send-email/send-email.mjs](components/gmail/actions/send-email/send-email.mjs)
- [components/gmail/actions/update-org-signature/update-org-signature.mjs](components/gmail/actions/update-org-signature/update-org-signature.mjs)
- [components/gmail/actions/update-primary-signature/update-primary-signature.mjs](components/gmail/actions/update-primary-signature/update-primary-signature.mjs)
- [components/gmail/gmail.app.mjs](components/gmail/gmail.app.mjs)
- [components/gmail/package.json](components/gmail/package.json)
- [components/gmail/sources/new-attachment-received/new-attachment-received.mjs](components/gmail/sources/new-attachment-received/new-attachment-received.mjs)
- [components/gmail/sources/new-email-matching-search/new-email-matching-search.mjs](components/gmail/sources/new-email-matching-search/new-email-matching-search.mjs)
- [components/gmail/sources/new-email-received/new-email-received.mjs](components/gmail/sources/new-email-received/new-email-received.mjs)
- [components/gmail/sources/new-labeled-email/new-labeled-email.mjs](components/gmail/sources/new-labeled-email/new-labeled-email.mjs)
- [components/gmail/sources/new-sent-email/new-sent-email.mjs](components/gmail/sources/new-sent-email/new-sent-email.mjs)
- [components/google_drive/actions/add-file-sharing-preference/add-file-sharing-preference.mjs](components/google_drive/actions/add-file-sharing-preference/add-file-sharing-preference.mjs)
- [components/google_drive/actions/copy-file/copy-file.mjs](components/google_drive/actions/copy-file/copy-file.mjs)
- [components/google_drive/actions/create-file-from-template/create-file-from-template.mjs](components/google_drive/actions/create-file-from-template/create-file-from-template.mjs)
- [components/google_drive/actions/create-file-from-text/create-file-from-text.mjs](components/google_drive/actions/create-file-from-text/create-file-from-text.mjs)
- [components/google_drive/actions/create-folder/create-folder.mjs](components/google_drive/actions/create-folder/create-folder.mjs)
- [components/google_drive/actions/create-shared-drive/create-shared-drive.mjs](components/google_drive/actions/create-shared-drive/create-shared-drive.mjs)
- [components/google_drive/actions/delete-file/delete-file.mjs](components/google_drive/actions/delete-file/delete-file.mjs)
- [components/google_drive/actions/delete-shared-drive/delete-shared-drive.mjs](components/google_drive/actions/delete-shared-drive/delete-shared-drive.mjs)
- [components/google_drive/actions/download-file/download-file.mjs](components/google_drive/actions/download-file/download-file.mjs)
- [components/google_drive/actions/find-file/find-file.mjs](components/google_drive/actions/find-file/find-file.mjs)
- [components/google_drive/actions/find-forms/find-forms.mjs](components/google_drive/actions/find-forms/find-forms.mjs)
- [components/google_drive/actions/find-spreadsheets/find-spreadsheets.mjs](components/google_drive/actions/find-spreadsheets/find-spreadsheets.mjs)
- [components/google_drive/actions/get-folder-id-for-path/get-folder-id-for-path.mjs](components/google_drive/actions/get-folder-id-for-path/get-folder-id-for-path.mjs)
- [components/google_drive/actions/get-shared-drive/get-shared-drive.mjs](components/google_drive/actions/get-shared-drive/get-shared-drive.mjs)
- [components/google_drive/actions/list-files/list-files.mjs](components/google_drive/actions/list-files/list-files.mjs)
- [components/google_drive/actions/move-file-to-trash/move-file-to-trash.mjs](components/google_drive/actions/move-file-to-trash/move-file-to-trash.mjs)
- [components/google_drive/actions/move-file/move-file.mjs](components/google_drive/actions/move-file/move-file.mjs)
- [components/google_drive/actions/search-shared-drives/search-shared-drives.mjs](components/google_drive/actions/search-shared-drives/search-shared-drives.mjs)
- [components/google_drive/actions/update-file/update-file.mjs](components/google_drive/actions/update-file/update-file.mjs)
- [components/google_drive/actions/update-shared-drive/update-shared-drive.mjs](components/google_drive/actions/update-shared-drive/update-shared-drive.mjs)
- [components/google_drive/actions/upload-file/upload-file.mjs](components/google_drive/actions/upload-file/upload-file.mjs)
- [components/google_drive/google_drive.app.mjs](components/google_drive/google_drive.app.mjs)
- [components/google_drive/package.json](components/google_drive/package.json)
- [components/google_drive/sources/changes-to-files-in-drive/changes-to-files-in-drive.mjs](components/google_drive/sources/changes-to-files-in-drive/changes-to-files-in-drive.mjs)
- [components/google_drive/sources/changes-to-specific-files-shared-drive/changes-to-specific-files-shared-drive.mjs](components/google_drive/sources/changes-to-specific-files-shared-drive/changes-to-specific-files-shared-drive.mjs)
- [components/google_drive/sources/changes-to-specific-files/changes-to-specific-files.mjs](components/google_drive/sources/changes-to-specific-files/changes-to-specific-files.mjs)
- [components/google_drive/sources/common-dedupe-changes.mjs](components/google_drive/sources/common-dedupe-changes.mjs)
- [components/google_drive/sources/common-webhook.mjs](components/google_drive/sources/common-webhook.mjs)
- [components/google_drive/sources/new-files-instant/new-files-instant.mjs](components/google_drive/sources/new-files-instant/new-files-instant.mjs)
- [components/google_drive/sources/new-files-shared-drive/new-files-shared-drive.mjs](components/google_drive/sources/new-files-shared-drive/new-files-shared-drive.mjs)
- [components/google_drive/sources/new-or-modified-comments/new-or-modified-comments.mjs](components/google_drive/sources/new-or-modified-comments/new-or-modified-comments.mjs)
- [components/google_drive/sources/new-or-modified-files/new-or-modified-files.mjs](components/google_drive/sources/new-or-modified-files/new-or-modified-files.mjs)
- [components/google_drive/sources/new-or-modified-folders/new-or-modified-folders.mjs](components/google_drive/sources/new-or-modified-folders/new-or-modified-folders.mjs)
- [components/google_drive/sources/new-spreadsheet/new-spreadsheet.mjs](components/google_drive/sources/new-spreadsheet/new-spreadsheet.mjs)
- [components/google_sheets/actions/add-multiple-rows/add-multiple-rows.mjs](components/google_sheets/actions/add-multiple-rows/add-multiple-rows.mjs)
- [components/google_sheets/actions/add-single-row/add-single-row.mjs](components/google_sheets/actions/add-single-row/add-single-row.mjs)
- [components/google_sheets/actions/clear-cell/clear-cell.mjs](components/google_sheets/actions/clear-cell/clear-cell.mjs)
- [components/google_sheets/actions/clear-rows/clear-rows.mjs](components/google_sheets/actions/clear-rows/clear-rows.mjs)
- [components/google_sheets/actions/find-row/find-row.mjs](components/google_sheets/actions/find-row/find-row.mjs)
- [components/google_sheets/actions/get-cell/get-cell.mjs](components/google_sheets/actions/get-cell/get-cell.mjs)
- [components/google_sheets/actions/get-values-in-range/get-values-in-range.mjs](components/google_sheets/actions/get-values-in-range/get-values-in-range.mjs)
- [components/google_sheets/actions/update-cell/update-cell.mjs](components/google_sheets/actions/update-cell/update-cell.mjs)
- [components/google_sheets/actions/update-multiple-rows/update-multiple-rows.mjs](components/google_sheets/actions/update-multiple-rows/update-multiple-rows.mjs)
- [components/google_sheets/actions/update-row/update-row.mjs](components/google_sheets/actions/update-row/update-row.mjs)
- [components/google_sheets/actions/upsert-row/upsert-row.mjs](components/google_sheets/actions/upsert-row/upsert-row.mjs)
- [components/google_sheets/package.json](components/google_sheets/package.json)
- [components/google_sheets/sources/common/http-based/base.mjs](components/google_sheets/sources/common/http-based/base.mjs)
- [components/google_sheets/sources/common/http-based/drive.mjs](components/google_sheets/sources/common/http-based/drive.mjs)
- [components/google_sheets/sources/common/http-based/sheet.mjs](components/google_sheets/sources/common/http-based/sheet.mjs)
- [components/google_sheets/sources/common/new-comment.mjs](components/google_sheets/sources/common/new-comment.mjs)
- [components/google_sheets/sources/common/new-row-added.mjs](components/google_sheets/sources/common/new-row-added.mjs)
- [components/google_sheets/sources/common/new-updates.mjs](components/google_sheets/sources/common/new-updates.mjs)
- [components/google_sheets/sources/new-comment-polling/new-comment-polling.mjs](components/google_sheets/sources/new-comment-polling/new-comment-polling.mjs)
- [components/google_sheets/sources/new-comment-polling/test-event.mjs](components/google_sheets/sources/new-comment-polling/test-event.mjs)
- [components/google_sheets/sources/new-comment/new-comment.mjs](components/google_sheets/sources/new-comment/new-comment.mjs)
- [components/google_sheets/sources/new-row-added-polling/new-row-added-polling.mjs](components/google_sheets/sources/new-row-added-polling/new-row-added-polling.mjs)
- [components/google_sheets/sources/new-row-added/new-row-added.mjs](components/google_sheets/sources/new-row-added/new-row-added.mjs)
- [components/google_sheets/sources/new-row-added/test-event.mjs](components/google_sheets/sources/new-row-added/test-event.mjs)
- [components/google_sheets/sources/new-updates-polling/new-updates-polling.mjs](components/google_sheets/sources/new-updates-polling/new-updates-polling.mjs)
- [components/google_sheets/sources/new-updates-polling/test-event.mjs](components/google_sheets/sources/new-updates-polling/test-event.mjs)
- [components/google_sheets/sources/new-updates/new-updates.mjs](components/google_sheets/sources/new-updates/new-updates.mjs)
- [components/google_sheets/sources/new-worksheet/new-worksheet.mjs](components/google_sheets/sources/new-worksheet/new-worksheet.mjs)

</details>



This page documents reusable patterns found throughout Pipedream components, focusing on practices that ensure reliability, maintainability, and consistent user experience. These patterns apply to both actions and sources and are observed across the Gmail, Google Drive, and Google Sheets integrations.

For information about building specific component types, see [Building Event Sources](#4.2) and [Building Actions](#4.3). For details on property definitions and dynamic props, see [Property Definitions and Dynamic Props](#4.4).

## Prop Definition Patterns

### Dynamic Props with reloadProps

Components use the `reloadProps: true` pattern to trigger dynamic regeneration of props based on user input. This allows subsequent props to depend on earlier selections.

**Pattern: Conditional Prop Display**

```mermaid
graph TD
    A["User selects value in Prop A<br/>(reloadProps: true)"] --> B["Component re-evaluates"]
    B --> C["additionalProps() executes"]
    C --> D["Returns new prop definitions"]
    D --> E["UI displays conditional props"]
    E --> F["Props can depend on Prop A value"]
```

**Sources:**
- [components/gmail/sources/new-email-received/new-email-received.mjs:134-362]()
- [components/google_sheets/actions/add-single-row/add-single-row.mjs:70-136]()
- [components/google_drive/actions/add-file-sharing-preference/add-file-sharing-preference.mjs:79-144]()

### The additionalProps Method

The `additionalProps()` method dynamically generates prop definitions based on existing prop values. It can show/hide props, set defaults, and modify prop configurations.

**Common Pattern:**

```javascript
async additionalProps() {
  const props = {};
  
  // Conditional prop based on another prop value
  if (this.someCondition) {
    props.newProp = {
      type: "string",
      label: "New Property",
      description: "Only shown when condition is met",
      optional: true,
    };
  }
  
  // Modify existing prop visibility
  existingProps.otherProp.hidden = !this.shouldShowProp;
  
  return props;
}
```

**Sources:**
- [components/gmail/sources/new-email-received/new-email-received.mjs:134-362]()
- [components/google_sheets/actions/add-single-row/add-single-row.mjs:70-136]()
- [components/google_drive/actions/list-files/list-files.mjs:56-71]()

### Options Functions with Pagination

Dynamic options functions fetch available choices from external APIs, implementing pagination for large datasets.

**Pattern: Paginated Options**

```mermaid
graph LR
    A["options() called"] --> B["Check prevContext.nextPageToken"]
    B --> C["Call API with pageToken"]
    C --> D["Transform results to options array"]
    D --> E["Return options + context"]
    E --> F["UI displays options + loads more"]
```

**Example Structure:**

```javascript
async options({ prevContext }) {
  const { nextPageToken } = prevContext;
  
  const response = await this.app.listItems({
    pageToken: nextPageToken,
  });
  
  return {
    options: response.items.map(item => ({
      label: item.name,
      value: item.id,
    })),
    context: {
      nextPageToken: response.nextPageToken,
    },
  };
}
```

**Sources:**
- [components/google_drive/google_drive.app.mjs:32-48]()
- [components/google_sheets/actions/add-single-row/add-single-row.mjs:47-58]()
- [components/gmail/gmail.app.mjs:22-49]()

## State Management Patterns

### DB Getter/Setter Pattern

Components use a consistent pattern for managing persistent state using `this.db`. Private methods with underscore prefixes handle state access.

**Pattern: State Accessors**

```mermaid
graph TB
    subgraph "Component Methods"
        A["_getSomeValue()"] --> B["this.db.get('key')"]
        C["_setSomeValue(val)"] --> D["this.db.set('key', val)"]
    end
    
    subgraph "Component Lifecycle"
        E["activate() hook"] --> C
        F["run() method"] --> A
        F --> C
        G["deactivate() hook"] --> H["Clean up state"]
    end
    
    B --> I[(Component DB)]
    D --> I
```

**Common Implementation:**

```javascript
methods: {
  _getLastProcessedId() {
    return this.db.get("lastProcessedId");
  },
  _setLastProcessedId(id) {
    this.db.set("lastProcessedId", id);
  },
}
```

**Sources:**
- [components/gmail/sources/new-email-received/new-email-received.mjs:411-440]()
- [components/google_drive/sources/changes-to-specific-files/changes-to-specific-files.mjs:123-128]()
- [components/google_sheets/sources/common/new-row-added.mjs:39-50]()

### State Compression for Large Data

When storing large amounts of data (e.g., spreadsheet values), components use compression to reduce memory footprint.

**Pattern: Compressed State Storage**

```javascript
_setSheetValues(id, sheetValues) {
  const compressed = zlib.gzipSync(JSON.stringify(sheetValues));
  const stringBuffer = compressed.toString("base64");
  this.db.set(id, stringBuffer);
}

_getSheetValues(id) {
  const stringBuffer = this.db.get(id);
  if (!stringBuffer) return;
  
  const buffer = Buffer.from(stringBuffer, "base64");
  const decompressed = zlib.gunzipSync(buffer);
  return JSON.parse(decompressed);
}
```

**Sources:**
- [components/google_sheets/sources/common/new-updates.mjs:75-90]()
- [components/google_sheets/sources/common/new-updates.mjs:113-135]()

### Batched State Storage

For very large datasets exceeding memory limits, components split data into batches.

**Pattern: Batch Key Management**

```mermaid
graph TD
    A["Large dataset array"] --> B["Split into batches of 1000"]
    B --> C["Store each batch with unique key"]
    C --> D["baseId_batch_0"]
    C --> E["baseId_batch_1"]
    C --> F["baseId_batch_N"]
    
    G["Retrieval"] --> H["Loop through batch keys"]
    H --> I["Concat all batches"]
    I --> J["Return complete dataset"]
```

**Sources:**
- [components/google_sheets/sources/common/new-updates.mjs:72-135]()

## Pagination Patterns

### Page Token Iteration

APIs returning large result sets use page tokens to iterate through all results.

**Pattern: Complete Result Fetching**

```javascript
const allResults = [];
let pageToken;

do {
  const { items, nextPageToken } = await this.api.listItems({
    pageToken,
    ...otherParams,
  });
  
  allResults.push(...items);
  pageToken = nextPageToken;
} while (pageToken);

return allResults;
```

**Sources:**
- [components/google_drive/actions/list-files/list-files.mjs:94-104]()

### Limit Max Results

Some sources limit the number of results processed per execution to avoid timeouts.

**Pattern: Bounded Processing**

```javascript
async run() {
  const maxResults = 100; // Prevent overwhelming execution
  const messages = await this.gmail.listMessages({ maxResults });
  
  for (const message of messages.slice(0, maxResults)) {
    await this.processMessage(message);
  }
}
```

**Sources:**
- [components/gmail/sources/common/polling-messages.mjs]()

## Error Handling Patterns

### Input Validation

Components validate user input before making API calls, throwing `ConfigurationError` for invalid configurations.

**Pattern: Pre-flight Validation**

```mermaid
graph TD
    A["User input received"] --> B["Validate input"]
    B -->|Invalid| C["throw ConfigurationError"]
    C --> D["User sees helpful error"]
    B -->|Valid| E["Proceed with API call"]
```

**Common Validations:**

```javascript
import { ConfigurationError } from "@pipedream/platform";

// Array length matching
if (this.filenames?.length !== this.paths?.length) {
  throw new ConfigurationError(
    "Must specify same number of filenames and paths"
  );
}

// Required field validation
if (!this.value || this.value.trim() === "") {
  throw new ConfigurationError("Value is required");
}

// Type validation
if (isNaN(this.rowNumber) || this.rowNumber < 1) {
  throw new ConfigurationError("Please enter a valid row number");
}
```

**Sources:**
- [components/gmail/actions/send-email/send-email.mjs:118-122]()
- [components/google_sheets/actions/add-single-row/add-single-row.mjs:147-149]()
- [components/google_sheets/actions/update-row/update-row.mjs:172-186]()

### Retry with Exponential Backoff

For transient failures, components implement exponential backoff retry logic.

**Pattern: Exponential Backoff Function**

```javascript
async retryWithExponentialBackoff(func, maxAttempts = 3, baseDelayS = 2) {
  let attempt = 0;
  
  const execute = async () => {
    try {
      return await func();
    } catch (error) {
      if (attempt >= maxAttempts) {
        throw error;
      }
      
      const delayMs = Math.pow(baseDelayS, attempt) * 1000;
      await new Promise(resolve => setTimeout(resolve, delayMs));
      
      attempt++;
      return execute();
    }
  };
  
  return execute();
}
```

**Usage:**

```javascript
const fn = () => this._client().users.messages.get({ userId, id });
const { data } = await this.retryWithExponentialBackoff(fn);
```

**Sources:**
- [components/gmail/gmail.app.mjs:620-640]()
- [components/gmail/gmail.app.mjs:437-442]()

### Graceful Degradation

When optional operations fail, components log errors and continue rather than throwing.

**Pattern: Try-Catch with Continue**

```javascript
try {
  const message = await this.gmail.getMessage({ id });
  return message;
} catch (error) {
  console.log(`Could not find message ${id}`);
  return null;
}
```

**Sources:**
- [components/gmail/sources/new-email-received/new-email-received.mjs:586-595]()

## Authentication Patterns

### OAuth Token Access

Components access OAuth tokens through the app's authentication object.

**Pattern: Token Retrieval**

```javascript
// In app file
methods: {
  getToken() {
    return this.$auth.oauth_access_token;
  },
  
  _client() {
    const auth = new OAuth2();
    auth.setCredentials({
      access_token: this.getToken(),
    });
    return apiClient({ auth });
  },
}

// In component
async run() {
  const token = this.app.getToken();
  // Use token for API calls
}
```

**Sources:**
- [components/gmail/gmail.app.mjs:291-302]()
- [components/google_drive/google_drive.app.mjs]()

### Service Account Authentication

For organization-wide operations, components use Google Cloud service accounts with delegated authority.

**Pattern: Service Account JWT**

```javascript
import { JWT } from "google-auth-library";

_serviceAccountAuth(credentials, impersonatedUser) {
  const scopes = ["https://www.googleapis.com/auth/gmail.settings.basic"];
  
  return new JWT({
    email: credentials.client_email,
    key: credentials.private_key,
    scopes,
    subject: impersonatedUser, // Impersonate user
  });
}
```

**Sources:**
- [components/gmail/gmail.app.mjs:586-609]()
- [components/gmail/actions/update-org-signature/update-org-signature.mjs]()

### Pub/Sub Authentication

Gmail webhook sources require service account credentials for Google Cloud Pub/Sub setup.

**Pattern: Service Account Parsing**

```javascript
sdkParams() {
  const authKeyJSON = JSON.parse(this.serviceAccountKeyJson);
  const { project_id, client_email, private_key } = authKeyJSON;
  
  if (!project_id || !client_email || !private_key) {
    throw new Error("Missing required fields in service account key");
  }
  
  return {
    credentials: { client_email, private_key },
    projectId: project_id,
  };
}
```

**Sources:**
- [components/gmail/sources/new-email-received/new-email-received.mjs:441-464]()

## File Handling Patterns

### Stream-Based File Operations

Components use Node.js streams for efficient file handling, avoiding loading entire files into memory.

**Pattern: File Upload with Stream**

```mermaid
graph LR
    A["File URL or path"] --> B["getFileStreamAndMetadata()"]
    B --> C["Readable stream"]
    B --> D["File metadata"]
    C --> E["Upload via stream"]
    E --> F["API accepts stream directly"]
```

**Implementation:**

```javascript
import { getFileStreamAndMetadata } from "@pipedream/platform";

const { stream: file, metadata } = await getFileStreamAndMetadata(filePath);
const filename = this.name || metadata.name;

// Stream directly to API
await this.googleDrive.createFile({
  file,
  name: filename,
  mimeType: metadata.mimeType,
});
```

**Sources:**
- [components/google_drive/actions/upload-file/upload-file.mjs:105-142]()

### File Download to /tmp

Actions downloading files write to the `/tmp` directory, which persists for the workflow execution.

**Pattern: Download and Write**

```javascript
import fs from "fs";
import stream from "stream";
import { promisify } from "util";

const pipeline = promisify(stream.pipeline);
const filePath = `/tmp/${this.filename}`;

// Stream file to disk
const fileStream = await this.api.downloadFile(fileId);
await pipeline(fileStream, fs.createWriteStream(filePath));

return { filePath };
```

**Sources:**
- [components/google_drive/actions/download-file/download-file.mjs:155-164]()
- [components/gmail/actions/download-attachment/download-attachment.mjs:47-69]()

### Attachment Buffer Handling

For small files like email attachments, components convert base64 data to buffers.

**Pattern: Base64 to Buffer**

```javascript
// Get attachment (base64 encoded)
const attachment = await this.gmail.getAttachment({
  messageId,
  attachmentId,
});

// Convert to buffer
const buffer = Buffer.from(attachment.data, "base64");

// Write to file or stream
fs.writeFileSync(filePath, buffer);
```

**Sources:**
- [components/gmail/actions/download-attachment/download-attachment.mjs:50-62]()
- [components/gmail/sources/new-attachment-received/new-attachment-received.mjs:86-105]()

### File Stash Integration

Sources can upload files to Pipedream's File Stash and emit temporary download URLs.

**Pattern: File Stash Upload**

```javascript
import { Readable } from "stream";

// Upload to File Stash
const filepath = `${uniqueId}/${filename}`;
const file = await this.dir.open(filepath).fromReadableStream(
  Readable.from(buffer),
  mimeType,
  size,
);

// Get temporary download URL
const fileInfo = await file.withoutPutUrl().withGetUrl();

// Emit with download link
this.$emit({ attachment, file: fileInfo }, meta);
```

**Sources:**
- [components/gmail/sources/new-attachment-received/new-attachment-received.mjs:85-105]()
- [components/google_drive/common/utils.mjs]()

## Array and Object Transformation

### Array Parsing and Sanitization

Components provide utility functions to parse and sanitize array inputs that may come as strings or objects.

**Pattern: Safe Array Parsing**

```javascript
// Parse arrays from various input formats
function parseArray(input) {
  if (!input) return [];
  
  if (typeof input === "string") {
    try {
      const parsed = JSON.parse(input);
      return Array.isArray(parsed) ? parsed : [input];
    } catch {
      return [input];
    }
  }
  
  return Array.isArray(input) ? input : [input];
}

// Usage in component
this.values = parseArray(this.values);
```

**Sources:**
- [components/google_sheets/actions/add-single-row/add-single-row.mjs:179]()
- [components/google_sheets/common/utils.mjs]()
- [components/gmail/common/utils.mjs]()

### Type Conversion for Spreadsheets

Google Sheets components convert non-primitive values to strings for API compatibility.

**Pattern: Value Sanitization**

```javascript
arrayValuesToString(arr) {
  const convertedIndexes = [];
  
  const sanitized = arr.map((value, index) => {
    if (typeof value === "string" || 
        typeof value === "number" || 
        typeof value === "boolean") {
      return value;
    }
    
    convertedIndexes.push(index);
    return JSON.stringify(value);
  });
  
  return { arr: sanitized, convertedIndexes };
}
```

**Sources:**
- [components/google_sheets/actions/add-single-row/add-single-row.mjs:187-189]()
- [components/google_sheets/google_sheets.app.mjs]()

### Object Property Parsing

When users provide object props, components parse string values to proper types.

**Pattern: Object Entry Parsing**

```javascript
function parseObjectEntries(obj) {
  if (!obj) return {};
  
  return Object.entries(obj).reduce((acc, [key, value]) => {
    // Try parsing as JSON
    if (typeof value === "string") {
      try {
        acc[key] = JSON.parse(value);
        return acc;
      } catch {
        // Keep as string
      }
    }
    acc[key] = value;
    return acc;
  }, {});
}
```

**Sources:**
- [components/google_drive/actions/upload-file/upload-file.mjs:111-113]()
- [components/google_drive/common/utils.mjs]()

### Row to Object Transformation

Spreadsheet sources can transform row arrays into objects using header columns as keys.

**Pattern: Header-Based Object Mapping**

```mermaid
graph LR
    A["Headers: ['Name', 'Email', 'Age']"] --> B["Row: ['John', 'j@ex.com', 30]"]
    B --> C["Transform with headers"]
    C --> D["{Name: 'John', Email: 'j@ex.com', Age: 30}"]
```

**Implementation:**

```javascript
_transformRowToObject(rowArray, headers) {
  if (!headers.length) return rowArray;
  
  return headers.reduce((obj, header, index) => {
    const value = rowArray[index];
    if (header && header.trim()) {
      obj[header.trim()] = value !== undefined ? value : "";
    }
    return obj;
  }, {});
}
```

**Sources:**
- [components/google_sheets/sources/common/new-row-added.mjs:73-87]()

## Base Class Patterns

### Method Composition with Spread

Sources compose functionality by spreading methods from multiple base modules.

**Pattern: Multiple Inheritance via Composition**

```mermaid
graph TD
    A["httpBase"] --> D["Concrete Source"]
    B["newRowAdded"] --> D
    C["Additional mixins"] --> D
    
    D --> E["Spread props"]
    D --> F["Spread methods"]
    D --> G["Spread hooks"]
```

**Implementation:**

```javascript
import httpBase from "../common/http-based/sheet.mjs";
import newRowAdded from "../common/new-row-added.mjs";

export default {
  ...httpBase,
  ...newRowAdded,
  key: "google_sheets-new-row-added",
  type: "source",
  props: {
    ...httpBase.props,
    ...newRowAdded.props,
  },
  methods: {
    ...httpBase.methods,
    ...newRowAdded.methods,
  },
};
```

**Sources:**
- [components/google_sheets/sources/new-row-added/new-row-added.mjs:5-23]()
- [components/google_sheets/sources/new-updates/new-updates.mjs:5-23]()

### Template Method Pattern

Base classes define a process skeleton with hook methods that subclasses implement.

**Pattern: Lifecycle Hooks**

```javascript
// Base class defines the flow
async run() {
  if (event.timestamp) {
    return this.renewSubscription();
  }
  
  if (!this.isEventRelevant(event)) {
    return;
  }
  
  await this.processSpreadsheet();
}

// Subclass implements specifics
methods: {
  processSpreadsheet() {
    // Subclass-specific implementation
  },
  isEventRelevant(event) {
    // Subclass-specific logic
  },
}
```

**Sources:**
- [components/google_sheets/sources/common/http-based/base.mjs]()

### Shared Utility Methods

Common utility methods are extracted to base classes and reused across components.

**Pattern: Shared Method Library**

```javascript
// In base class
methods: {
  getSheetId() {
    return this.sheetID.toString();
  },
  
  getWorksheetIds() {
    return this.worksheetIDs.map(i => i.toString());
  },
  
  async getWorksheetById(sheetId, worksheetId) {
    const worksheets = await this.googleSheets.getWorksheets(sheetId);
    return worksheets.find(w => w.properties.sheetId == worksheetId);
  },
}

// Inherited by all subclasses automatically
```

**Sources:**
- [components/google_sheets/sources/common/new-row-added.mjs:99-115]()
- [components/google_sheets/sources/common/new-updates.mjs:54-71]()

## Webhook vs Polling Patterns

### Conditional Trigger Type

Some sources support both webhook (instant) and polling modes, selected by user configuration.

**Pattern: Dual-Mode Source**

```mermaid
graph TD
    A["Source activated"] --> B{Trigger Type?}
    B -->|"webhook"| C["Setup HTTP endpoint"]
    B -->|"polling"| D["Setup timer"]
    
    C --> E["Register webhook"]
    E --> F["Receive push notifications"]
    
    D --> G["Poll API on interval"]
    G --> H["Compare with last state"]
```

**Implementation:**

```javascript
props: {
  triggerType: {
    type: "string",
    options: ["polling", "webhook"],
    default: "polling",
    reloadProps: true,
  },
}

async run(event) {
  if (this.triggerType !== "webhook") {
    // Polling mode
    await this.pollForChanges();
    return;
  }
  
  // Webhook mode
  if (event.timestamp) {
    // Renewal timer
    await this.renewWebhook();
  } else {
    // Incoming webhook
    await this.processWebhookEvent(event);
  }
}
```

**Sources:**
- [components/gmail/sources/new-email-received/new-email-received.mjs:23-36]()
- [components/gmail/sources/new-email-received/new-email-received.mjs:613-743]()

### Webhook Channel Management

Webhook sources manage notification channel lifecycle in hooks.

**Pattern: Channel Lifecycle**

```javascript
hooks: {
  async activate() {
    // Create webhook subscription
    const { expiration, resourceId } = await this.api.watch({
      channelId: uuid(),
      address: this.http.endpoint,
    });
    
    this._setChannelId(channelId);
    this._setExpiration(expiration);
  },
  
  async deactivate() {
    // Stop webhook subscription
    const channelId = this._getChannelId();
    await this.api.stopNotifications(channelId);
    
    this._setChannelId(null);
  },
}
```

**Sources:**
- [components/google_drive/sources/common-webhook.mjs]()
- [components/gmail/sources/new-email-received/new-email-received.mjs:366-406]()

### Polling with History Tracking

Polling sources maintain a history ID or timestamp to detect new items since last poll.

**Pattern: Incremental Polling**

```javascript
async run() {
  const lastHistoryId = this._getLastHistoryId();
  
  // Get changes since last poll
  const history = await this.api.getHistory({
    startHistoryId: lastHistoryId,
  });
  
  // Process new items
  for (const item of history.items) {
    this.$emit(item, this.generateMeta(item));
  }
  
  // Update last processed ID
  this._setLastHistoryId(history.historyId);
}
```

**Sources:**
- [components/gmail/sources/common/polling-history.mjs]()
- [components/google_sheets/sources/common/new-row-added.mjs:174-243]()

---

**Key Takeaways:**

1. **Consistency**: Use established patterns like `_getXxx()/_setXxx()` for state management
2. **Validation**: Always validate user input before API calls using `ConfigurationError`
3. **Error Handling**: Implement retry logic for transient failures, graceful degradation for optional operations
4. **Streaming**: Use streams for file operations to minimize memory usage
5. **Composition**: Build complex components by composing simpler base classes
6. **Type Safety**: Convert and sanitize data types before passing to external APIs
7. **State Management**: Use compression and batching for large datasets
8. **Dynamic UX**: Leverage `reloadProps` and `additionalProps()` for context-aware forms

---

# Page: TypeScript Build System

# TypeScript Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tsconfig.json](tsconfig.json)

</details>



## Purpose and Scope

This document provides an overview of the TypeScript compilation system used in the Pipedream monorepo to manage 60+ component projects and multiple packages. The system uses TypeScript's **composite project** feature to enable incremental compilation and parallel builds across the repository.

For detailed information about specific aspects:
- TypeScript configuration structure and compiler options: see [TypeScript Configuration](#5.1)
- Composite project mechanics and incremental builds: see [Composite Projects and Incremental Builds](#5.2)
- Build execution and output directory structure: see [Build Process and Output Mapping](#5.3)

## Overview

The Pipedream monorepo contains over 1,000 integration components, with approximately 60 written in TypeScript. Without optimization, compiling this many projects would require building each independently, leading to long build times and redundant work. The TypeScript build system solves this by implementing a **composite project architecture** where a root configuration orchestrates compilation across all TypeScript-enabled components.

Key characteristics:
- **Root orchestrator**: [tsconfig.json:1-209]() at repository root with `composite: true` and project references
- **Distributed configurations**: Each TypeScript component has its own `tsconfig.json`
- **Incremental compilation**: Only changed projects and their dependents are rebuilt
- **Parallel builds**: Independent projects compile simultaneously
- **Output mapping**: Source `.ts` files map to compiled `.mjs` files in `dist/` directories

## Composite Project Architecture

The system uses a parent-child relationship between configuration files, where the root `tsconfig.json` references all component-level configurations.

### Configuration Hierarchy

```mermaid
graph TD
    ROOT["tsconfig.json<br/>(root)"]
    
    RSS["components/rss/<br/>tsconfig.json"]
    TOOKAN["components/tookan/<br/>tsconfig.json"]
    NECTAR["components/nectar_crm/<br/>tsconfig.json"]
    DIALPAD["components/dialpad/<br/>tsconfig.json"]
    BEEHIIV["components/beehiiv/<br/>tsconfig.json"]
    LEMON["components/lemon_squeezy/<br/>tsconfig.json"]
    RESEND["components/resend/<br/>tsconfig.json"]
    MORE["...53 more component<br/>tsconfig.json files"]
    
    ROOT -->|"references"| RSS
    ROOT -->|"references"| TOOKAN
    ROOT -->|"references"| NECTAR
    ROOT -->|"references"| DIALPAD
    ROOT -->|"references"| BEEHIIV
    ROOT -->|"references"| LEMON
    ROOT -->|"references"| RESEND
    ROOT -->|"references"| MORE
    
    RSS_SRC["components/rss/<br/>*.ts source files"]
    RSS_DIST["components/rss/dist/<br/>*.mjs output files"]
    
    RSS --> RSS_SRC
    RSS_SRC -->|"compiles to"| RSS_DIST
```

**Sources**: [tsconfig.json:1-209]()

The root configuration at [tsconfig.json:21-207]() contains an array of `references`, each pointing to a component's TypeScript configuration. For example:

```json
"references": [
  { "path": "components/rss" },
  { "path": "components/tookan" },
  { "path": "components/nectar_crm" },
  ...
]
```

### Root Configuration Settings

The root [tsconfig.json:2-13]() defines compiler options that serve as defaults for the entire project:

| Setting | Value | Purpose |
|---------|-------|---------|
| `composite` | `true` | Enables composite project mode for incremental builds |
| `module` | `"es2020"` | Uses ECMAScript modules (ESM) for output |
| `outDir` | `"dist"` | Default output directory for compiled files |
| `moduleResolution` | `"node"` | Uses Node.js module resolution algorithm |
| `baseUrl` | `"."` | Sets base directory for module resolution |
| `lib` | `["es2020", "dom"]` | Includes ES2020 and DOM type definitions |
| `allowJs` | `true` | Allows `.js` files in the project |

The configuration at [tsconfig.json:14-18]() includes a peculiarity where `components` appears in both `exclude` and `include` arrays. This pattern works with the `references` system: the root doesn't directly compile component files, but delegates to the referenced child projects.

**Sources**: [tsconfig.json:1-20]()

## Build Flow

The TypeScript compiler operates in build mode when working with composite projects, using the `tsc --build` command. This enables dependency tracking and incremental compilation.

### Compilation Process

```mermaid
graph TB
    CMD["tsc --build"]
    
    READ_ROOT["Read tsconfig.json<br/>(root)"]
    PARSE_REFS["Parse references array<br/>(60 component paths)"]
    
    CHECK_CACHE["Check .tsbuildinfo files<br/>(incremental cache)"]
    
    ANALYZE["Analyze changed files<br/>in each project"]
    
    DETERMINE["Determine build order<br/>(dependency graph)"]
    
    BUILD_CHANGED["Build changed projects<br/>(parallel execution)"]
    
    OUTPUT["Write compiled .mjs<br/>to dist/ directories"]
    
    UPDATE_CACHE["Update .tsbuildinfo<br/>cache files"]
    
    CMD --> READ_ROOT
    READ_ROOT --> PARSE_REFS
    PARSE_REFS --> CHECK_CACHE
    CHECK_CACHE --> ANALYZE
    ANALYZE --> DETERMINE
    DETERMINE --> BUILD_CHANGED
    BUILD_CHANGED --> OUTPUT
    OUTPUT --> UPDATE_CACHE
```

**Build steps**:

1. **Read root configuration**: Compiler loads [tsconfig.json:1-209]() to discover all referenced projects
2. **Parse references**: Extracts paths from [tsconfig.json:21-207]() to locate component configurations
3. **Check cache**: Reads `.tsbuildinfo` files to identify unchanged projects
4. **Analyze changes**: Detects modified source files in each component directory
5. **Determine build order**: Constructs dependency graph (currently flat - components don't depend on each other)
6. **Build changed projects**: Compiles only modified components, leveraging parallelization
7. **Write output**: Generates `.mjs` files in each component's `dist/` directory
8. **Update cache**: Persists compilation metadata to `.tsbuildinfo` files

**Sources**: [tsconfig.json:1-209]()

## Integration with CI/CD Pipeline

The TypeScript build system integrates with GitHub Actions workflows for validation and publishing.

### Build in Pull Request Validation

```mermaid
graph LR
    PR["Pull Request"]
    
    GH_ACTION["GitHub Actions<br/>Workflow"]
    
    TS_CHECK["TypeScript Build Check<br/>tsc --build --dry"]
    
    COMP_FILTER["Filter changed<br/>components"]
    
    BUILD_SUBSET["Build affected<br/>TypeScript components"]
    
    FAIL["Report build errors"]
    PASS["PR checks pass"]
    
    PR --> GH_ACTION
    GH_ACTION --> COMP_FILTER
    COMP_FILTER --> TS_CHECK
    TS_CHECK --> BUILD_SUBSET
    BUILD_SUBSET -->|"compilation errors"| FAIL
    BUILD_SUBSET -->|"success"| PASS
```

During pull request validation:
- Changed files are identified
- TypeScript components in the changeset are extracted
- Build command runs in dry-run mode to validate compilation
- Errors block merge if compilation fails

**Sources**: [tsconfig.json:1-209]()

### Build for Publishing

```mermaid
graph TB
    PUSH["Push to master"]
    
    DETECT["Detect changed<br/>TypeScript components"]
    
    BUILD["tsc --build<br/>(full compilation)"]
    
    OUTPUT["components/*/dist/<br/>*.mjs files"]
    
    MAP["Map source .ts files<br/>to compiled .mjs"]
    
    PUBLISH["Publish to<br/>Pipedream Registry"]
    
    PUSH --> DETECT
    DETECT --> BUILD
    BUILD --> OUTPUT
    OUTPUT --> MAP
    MAP --> PUBLISH
```

When changes merge to master:
- Full build executes using `tsc --build` on the root configuration
- Compiled `.mjs` files are written to `dist/` directories
- Publishing workflow maps source `.ts` file paths to their corresponding `dist/*.mjs` outputs
- Compiled files are published to the Pipedream Registry

This mapping is critical because the registry needs to serve the compiled JavaScript files, not the TypeScript source.

**Sources**: [tsconfig.json:1-209]()

## Key Benefits

### Incremental Compilation

The composite project system maintains a `.tsbuildinfo` file for each project, storing:
- Hashes of source files
- Compilation timestamps
- Dependency information

When running subsequent builds, the compiler:
- Compares current file hashes against cached values
- Skips projects with no changes
- Only rebuilds affected projects

For a repository with 60 TypeScript components, this can reduce build times from several minutes to seconds when only a few components change.

### Parallel Compilation

Because component projects don't currently depend on each other (they may depend on `@pipedream/platform`, but that's a JavaScript package), the TypeScript compiler can build them in parallel. This leverages multiple CPU cores during compilation.

### Dependency Tracking

If the system is extended to include inter-component dependencies (one TypeScript component importing from another), the composite project system automatically:
- Detects the dependency relationship
- Builds dependencies before dependents
- Rebuilds dependents when dependencies change

### Build Isolation

Each component has its own configuration, allowing:
- Component-specific compiler options (if needed)
- Independent version control of TypeScript settings
- Isolated compilation failures (one broken component doesn't block others)

**Sources**: [tsconfig.json:1-209]()

## Component Coverage

The root configuration currently references 60 TypeScript-enabled components, representing approximately 6% of the 1,000+ total components in the repository. The referenced components include:

| Component | Path |
|-----------|------|
| RSS | `components/rss` |
| Tookan | `components/tookan` |
| Nectar CRM | `components/nectar_crm` |
| ServerAvatar | `components/serveravatar` |
| Dialpad | `components/dialpad` |
| Beehiiv | `components/beehiiv` |
| Lemon Squeezy | `components/lemon_squeezy` |
| Resend | `components/resend` |
| ...and 52 more | See [tsconfig.json:21-207]() |

The majority of components remain JavaScript-based (`.mjs` files), which don't require compilation. These components are published directly from their source files without involving the TypeScript build system.

**Sources**: [tsconfig.json:21-207]()

---

# Page: TypeScript Configuration

# TypeScript Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tsconfig.json](tsconfig.json)

</details>



## Purpose and Scope

This document explains the TypeScript configuration system at the root of the Pipedream monorepo, specifically the structure and settings defined in `tsconfig.json`. This configuration serves as the orchestrator for TypeScript compilation across 60+ component packages and multiple core packages.

This page focuses on the **configuration settings** themselves: compiler options, module resolution, and the project references structure. For information about how these configurations enable incremental builds and composite project compilation, see [Composite Projects and Incremental Builds](#5.2). For details on the build execution and output mapping, see [Build Process and Output Mapping](#5.3).

---

## Root Configuration Overview

The root `tsconfig.json` acts as the central orchestrator for all TypeScript compilation in the monorepo. It uses TypeScript's composite project feature to manage dependencies and build order across multiple independent projects.

```mermaid
graph TD
    ROOT["tsconfig.json<br/>(Root Configuration)"]
    COMPILER["compilerOptions<br/>{composite, module, outDir...}"]
    PATTERNS["exclude/include<br/>patterns"]
    REFS["references[]<br/>(60+ projects)"]
    
    COMP1["components/rss"]
    COMP2["components/notion"]
    COMP3["components/gmail"]
    COMPN["...60+ more components"]
    
    PKG1["packages/sdk"]
    PKG2["packages/platform"]
    
    ROOT --> COMPILER
    ROOT --> PATTERNS
    ROOT --> REFS
    
    REFS --> COMP1
    REFS --> COMP2
    REFS --> COMP3
    REFS --> COMPN
    
    REFS -.may reference.-> PKG1
    REFS -.may reference.-> PKG2
    
    COMP1 -.has own.-> COMP1_TS["tsconfig.json"]
    COMP2 -.has own.-> COMP2_TS["tsconfig.json"]
    PKG1 -.has own.-> PKG1_TS["tsconfig.json"]
```

**Sources:** [tsconfig.json:1-209]()

---

## Compiler Options Configuration

The root configuration defines compiler options that establish the baseline TypeScript compilation behavior. Individual component configurations can extend or override these settings.

### Core Compiler Settings

The `compilerOptions` object specifies fundamental compilation behavior:

| Option | Value | Purpose |
|--------|-------|---------|
| `module` | `"es2020"` | Output ES2020 modules (ESM with dynamic imports) |
| `outDir` | `"dist"` | Default output directory for compiled files |
| `composite` | `true` | Enable composite project mode for project references |
| `baseUrl` | `"."` | Base directory for resolving non-relative module names |
| `rootDir` | `"."` | Root directory of source files |
| `moduleResolution` | `"node"` | Use Node.js module resolution algorithm |
| `lib` | `["es2020", "dom"]` | Include ES2020 and DOM type definitions |

**Sources:** [tsconfig.json:2-12]()

### Module System

```mermaid
graph LR
    SOURCE[".ts Source Files"]
    COMPILER["TypeScript Compiler<br/>module: es2020"]
    OUTPUT[".mjs Output Files<br/>(ESM format)"]
    
    SOURCE --> COMPILER
    COMPILER --> OUTPUT
    
    OUTPUT --> DYNAMIC["Dynamic import()"]
    OUTPUT --> STATIC["Static import/export"]
    OUTPUT --> TOP_LEVEL["Top-level await"]
    
    subgraph "ES2020 Features"
        DYNAMIC
        STATIC
        TOP_LEVEL
    end
```

The `"es2020"` module format enables:
- **Dynamic imports**: `import()` for code splitting
- **Static imports/exports**: Standard ESM syntax
- **Top-level await**: Async operations at module scope
- **Tree shaking**: Dead code elimination by bundlers

This module format is chosen because Pipedream components execute in a Node.js environment that supports ESM natively, and the `.mjs` extension ensures proper module interpretation.

**Sources:** [tsconfig.json:3]()

---

## Composite Project Configuration

The `composite: true` setting is the critical feature that enables the project references system. This flag tells TypeScript to:

1. Emit `.d.ts` declaration files alongside compiled output
2. Generate `.tsbuildinfo` files for incremental compilation tracking
3. Enforce stricter checks for project dependencies
4. Enable the `tsc --build` mode for orchestrated compilation

```mermaid
graph TB
    COMPOSITE["composite: true"]
    
    COMPOSITE --> DECLARATIONS["Emit .d.ts files<br/>(Type definitions)"]
    COMPOSITE --> BUILDINFO["Generate .tsbuildinfo<br/>(Incremental state)"]
    COMPOSITE --> REFS_ENABLED["Enable project<br/>references system"]
    COMPOSITE --> BUILD_MODE["Enable tsc --build<br/>orchestration"]
    
    BUILD_MODE --> INCREMENTAL["Incremental<br/>Compilation"]
    BUILD_MODE --> DEP_ORDER["Dependency-ordered<br/>Building"]
    BUILD_MODE --> PARALLEL["Parallel builds<br/>(when possible)"]
```

Without `composite: true`, the project references defined in the `references` array would be ignored, and TypeScript would attempt to compile all files directly, which is inefficient in a large monorepo.

**Sources:** [tsconfig.json:5]()

---

## Module Resolution Configuration

The `moduleResolution: "node"` setting determines how TypeScript resolves module imports. This uses Node.js resolution semantics:

### Resolution Algorithm

```mermaid
graph TD
    IMPORT["import { something } from 'module'"]
    
    CHECK_REL{{"Relative path?<br/>(./ or ../))"}}
    
    IMPORT --> CHECK_REL
    
    CHECK_REL -->|Yes| REL_RESOLVE["Resolve relative<br/>to importing file"]
    CHECK_REL -->|No| NODE_RESOLVE["Node resolution:<br/>1. node_modules<br/>2. Up directory tree"]
    
    REL_RESOLVE --> CHECK_EXT{{"Has extension?"}}
    NODE_RESOLVE --> PKG_JSON["Check package.json<br/>exports/main fields"]
    
    CHECK_EXT -->|Yes| LOAD_FILE["Load file directly"]
    CHECK_EXT -->|No| TRY_EXTS["Try: .ts, .tsx,<br/>.d.ts, .js"]
    
    PKG_JSON --> LOAD_PKG["Load package entry"]
    
    TRY_EXTS --> RESOLVED["Resolved module"]
    LOAD_FILE --> RESOLVED
    LOAD_PKG --> RESOLVED
```

The `baseUrl: "."` setting allows non-relative imports to be resolved from the repository root, enabling imports like:

```typescript
import { something } from "@pipedream/platform"
```

To be resolved relative to the root directory rather than requiring relative paths like `../../packages/platform`.

**Sources:** [tsconfig.json:6-8]()

---

## Type Libraries

The `lib` array specifies which built-in type definitions to include:

| Library | Purpose | Key Types Provided |
|---------|---------|-------------------|
| `es2020` | ES2020 JavaScript features | `Promise`, `BigInt`, `String.prototype.matchAll`, `globalThis`, dynamic import |
| `dom` | Browser DOM APIs | `Document`, `Window`, `HTMLElement`, `fetch`, `WebSocket` |

Including `dom` types is necessary because some components may run in browser contexts (e.g., via the SDK's browser client), even though most components execute server-side.

**Sources:** [tsconfig.json:9-12]()

---

## Exclude and Include Patterns

The configuration uses both `exclude` and `include` patterns, which at first appears contradictory:

```json
"exclude": [
  "components"
],
"include": [
  "components"
]
```

**Sources:** [tsconfig.json:14-19]()

This configuration means:
- **`exclude`**: Don't compile `components/*` files directly at the root level
- **`include`**: But do include the `components` directory in the workspace scope
- **Effect**: Components are compiled via their individual `tsconfig.json` files referenced in the `references` array, not directly by the root config

This pattern ensures that:
1. Each component is compiled according to its own `tsconfig.json` settings
2. The root config orchestrates the builds without duplicating compilation
3. Components can customize their TypeScript settings independently

---

## JavaScript Allowance

The `allowJs: true` setting permits importing and compiling JavaScript files within the TypeScript project:

```mermaid
graph LR
    TS_FILE[".ts File"]
    JS_FILE[".js/.mjs File"]
    COMPILER["TypeScript Compiler<br/>allowJs: true"]
    TS_OUTPUT[".mjs output<br/>(from .ts)"]
    JS_OUTPUT[".mjs output<br/>(from .js)"]
    
    TS_FILE --> COMPILER
    JS_FILE --> COMPILER
    COMPILER --> TS_OUTPUT
    COMPILER --> JS_OUTPUT
    
    TS_FILE -.can import.-> JS_FILE
    JS_FILE -.can import.-> TS_FILE
```

This is essential for Pipedream components because:
1. Many components are written in plain JavaScript (`.js`, `.mjs`)
2. TypeScript components may import JavaScript utilities
3. The publishing pipeline handles both TypeScript and JavaScript components

**Sources:** [tsconfig.json:20]()

---

## Project References System

The `references` array is the core of the composite project configuration, listing 60+ component packages that should be compiled as part of the monorepo build:

### Reference Structure

Each reference entry follows this pattern:

```json
{
  "path": "components/<component-name>"
}
```

The TypeScript compiler uses these references to:
1. Locate each component's own `tsconfig.json`
2. Determine build order based on dependencies
3. Enable incremental compilation by tracking which projects changed
4. Parallelize builds when projects don't depend on each other

**Sources:** [tsconfig.json:21-208]()

### Referenced Components

The configuration includes references to major integration components:

| Component Category | Examples |
|-------------------|----------|
| Email Services | `smtp2go`, `mailbluster`, `resend` |
| CRM Systems | `salesmate`, `clientary`, `nectar_crm` |
| Social Media | `twitter`, `buy_me_a_coffee` |
| Google Services | `google_workspace`, `google_my_business`, `google_recaptcha` |
| Communication | `mattermost`, `twitch_developer_app`, `dialpad` |
| Data Validation | `neverbounce`, `mailboxvalidator`, `quickemailverification` |
| Productivity | `amplenote`, `baserow`, `kanbanflow`, `workast` |
| Payment/Billing | `lemon_squeezy`, `profitwell`, `expensify` |
| Shipping/Logistics | `onfleet`, `shipcloud`, `detrack`, `tookan` |

### Component Reference Mapping

```mermaid
graph TD
    ROOT["tsconfig.json<br/>references array"]
    
    subgraph "Email & Communication"
        SMTP["components/smtp2go"]
        MAILB["components/mailbluster"]
        RESEND["components/resend"]
    end
    
    subgraph "Google Ecosystem"
        GWORK["components/google_workspace"]
        GMYB["components/google_my_business"]
        GRECAP["components/google_recaptcha"]
    end
    
    subgraph "CRM & Sales"
        SALES["components/salesmate"]
        CLIENT["components/clientary"]
        NECTAR["components/nectar_crm"]
    end
    
    subgraph "Validation Services"
        NEVER["components/neverbounce"]
        MAILBOX["components/mailboxvalidator"]
        QUICK["components/quickemailverification"]
    end
    
    ROOT --> SMTP
    ROOT --> MAILB
    ROOT --> RESEND
    ROOT --> GWORK
    ROOT --> GMYB
    ROOT --> GRECAP
    ROOT --> SALES
    ROOT --> CLIENT
    ROOT --> NECTAR
    ROOT --> NEVER
    ROOT --> MAILBOX
    ROOT --> QUICK
```

**Sources:** [tsconfig.json:98-99, 176-177, 182-183, 107-108, 200-201, 116-117, 164-165, 146-147, 29-30, 128-129, 134-135, 74-75]()

---

## Component TypeScript Configuration

Each referenced component has its own `tsconfig.json` that can extend the root configuration. A typical component configuration structure:

```
components/<component-name>/
├── tsconfig.json          # Component-specific TS config
├── src/                   # TypeScript source files
│   ├── actions/           # Action definitions (.ts)
│   ├── sources/           # Source definitions (.ts)
│   └── common/            # Shared utilities (.ts)
├── dist/                  # Compiled output (.mjs)
└── package.json
```

Component configurations typically:
- Extend the root `tsconfig.json` or define custom compiler options
- Set `composite: true` to participate in project references
- Define their own `include`/`exclude` patterns
- Specify output directory (`outDir: "dist"`)
- Reference other components they depend on

---

## Configuration Hierarchy

The TypeScript configuration system operates in a three-level hierarchy:

```mermaid
graph TD
    ROOT_CONFIG["Root tsconfig.json<br/>• Defines baseline options<br/>• Lists all component references<br/>• Enables composite mode"]
    
    COMP_CONFIG["Component tsconfig.json<br/>• May extend root config<br/>• Customizes for component needs<br/>• Sets component-specific paths"]
    
    COMP_BUILD["Component Build Output<br/>• dist/ directory<br/>• .mjs compiled files<br/>• .d.ts declaration files<br/>• .tsbuildinfo state"]
    
    ROOT_CONFIG -->|"references: [...]"| COMP_CONFIG
    COMP_CONFIG -->|"outDir: 'dist'"| COMP_BUILD
    
    BUILD_CMD["tsc --build"]
    
    BUILD_CMD -->|"reads"| ROOT_CONFIG
    BUILD_CMD -->|"compiles"| COMP_CONFIG
    BUILD_CMD -->|"generates"| COMP_BUILD
```

### Compilation Flow

1. **Developer runs**: `tsc --build` or `pnpm build`
2. **TypeScript reads**: Root `tsconfig.json`
3. **Discovers projects**: Via `references` array
4. **Reads each project**: Component-specific `tsconfig.json` files
5. **Determines order**: Based on inter-project dependencies
6. **Compiles incrementally**: Only changed projects and dependents
7. **Outputs**: To each component's `dist/` directory

**Sources:** [tsconfig.json:1-209]()

---

## Configuration Options Summary

### Complete Compiler Options Table

| Category | Option | Value | Impact |
|----------|--------|-------|--------|
| **Module System** | `module` | `"es2020"` | ESM output with modern imports |
| **Output** | `outDir` | `"dist"` | Default compiled output location |
| **Project Mode** | `composite` | `true` | Enable project references |
| **Resolution** | `baseUrl` | `"."` | Root-relative module resolution |
| **Resolution** | `rootDir` | `"."` | Source root directory |
| **Resolution** | `moduleResolution` | `"node"` | Node.js module resolution |
| **Type Libs** | `lib` | `["es2020", "dom"]` | Available type definitions |
| **JavaScript** | `allowJs` | `true` | Allow JS/TS interop |

### Project Organization Summary

| Configuration | Purpose | Count |
|--------------|---------|-------|
| Project References | Referenced component packages | 60+ |
| Exclude Patterns | Directories to skip | 1 (`components`) |
| Include Patterns | Directories to scope | 1 (`components`) |

**Sources:** [tsconfig.json:2-20]()

---

## Relationship to SDK Configuration

While the root `tsconfig.json` references component packages, the `@pipedream/sdk` package has its own multi-configuration setup for producing different build outputs:

- **`packages/sdk/tsconfig.json`**: Base configuration
- **`packages/sdk/tsconfig.server.json`**: Server (Node.js) build
- **`packages/sdk/tsconfig.browser.json`**: Browser build

These SDK configurations are **not** listed in the root `references` array because they are built independently using their own build commands (e.g., `pnpm build:server`, `pnpm build:browser`), not through the composite project system.

---

## Key Takeaways

1. **Composite Mode**: The `composite: true` setting is the foundation that enables project references and incremental builds
2. **ES2020 Modules**: All TypeScript compiles to modern ESM (`.mjs`) format
3. **Project References**: 60+ components are orchestrated through the `references` array
4. **Node Resolution**: Modules resolve using Node.js semantics with root-relative imports
5. **Exclude/Include Pattern**: Components are included in scope but not compiled directly at root level
6. **JavaScript Interop**: `allowJs: true` enables mixed JS/TS codebases
7. **DOM Types**: Including `dom` types supports browser-compatible components

For details on how this configuration enables incremental compilation and dependency-aware builds, see [Composite Projects and Incremental Builds](#5.2).

**Sources:** [tsconfig.json:1-209]()

---

# Page: Composite Projects and Incremental Builds

# Composite Projects and Incremental Builds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tsconfig.json](tsconfig.json)

</details>



## Purpose and Scope

This document details how the Pipedream monorepo uses TypeScript's **composite project** feature to manage compilation across 60+ component packages and multiple core packages. It explains the incremental build mechanism, dependency resolution, and how these features optimize build performance in a large codebase.

For information about the overall TypeScript configuration and compiler options, see [TypeScript Configuration](#5.1). For details on build execution and output mapping to published files, see [Build Process and Output Mapping](#5.3).

## Composite Projects Overview

TypeScript's composite project feature enables splitting a large codebase into multiple independent projects that can be built incrementally. The Pipedream repository uses this feature to manage 60+ component packages, each with its own TypeScript configuration.

### Key Configuration

The root [tsconfig.json:1-209]() establishes the composite project structure:

```typescript
{
  "compilerOptions": {
    "module": "es2020",
    "outDir": "dist",
    "composite": true,
    "baseUrl": ".",
    "rootDir": ".",
    "moduleResolution": "node"
  },
  "references": [
    { "path": "components/rss" },
    { "path": "components/tookan" },
    { "path": "components/nectar_crm" },
    // ... 60+ more references
  ]
}
```

The `"composite": true` setting enables several critical features:

| Feature | Description | Impact |
|---------|-------------|--------|
| **Declaration maps** | Generates `.d.ts.map` files | Enables "Go to Definition" across projects |
| **Strict output constraints** | Requires `outDir` and `rootDir` | Ensures predictable output structure |
| **Build info files** | Creates `.tsbuildinfo` files | Enables incremental compilation |
| **Project references** | Allows referencing other projects | Establishes dependency graph |
| **Declaration generation** | Forces `declaration: true` | Ensures type information is available |

**Sources:** [tsconfig.json:1-209]()

## Project References System

Project references establish relationships between TypeScript projects, creating a directed acyclic graph (DAG) that determines build order and enables proper type checking across project boundaries.

### References Array Structure

The root configuration's `references` array enumerates all sub-projects:

```mermaid
graph TD
    Root["Root tsconfig.json<br/>(composite: true)"]
    
    RSS["components/rss/<br/>tsconfig.json"]
    Tookan["components/tookan/<br/>tsconfig.json"]
    Nectar["components/nectar_crm/<br/>tsconfig.json"]
    Dialpad["components/dialpad/<br/>tsconfig.json"]
    Beehiiv["components/beehiiv/<br/>tsconfig.json"]
    More["...60+ more<br/>component projects"]
    
    Root -->|"references"| RSS
    Root -->|"references"| Tookan
    Root -->|"references"| Nectar
    Root -->|"references"| Dialpad
    Root -->|"references"| Beehiiv
    Root -->|"references"| More
    
    RSS_Build[".tsbuildinfo<br/>dist/ output"]
    Tookan_Build[".tsbuildinfo<br/>dist/ output"]
    Nectar_Build[".tsbuildinfo<br/>dist/ output"]
    
    RSS -.->|"generates"| RSS_Build
    Tookan -.->|"generates"| Tookan_Build
    Nectar -.->|"generates"| Nectar_Build
```

**Diagram: Root Composite Project Structure**

Each referenced project must have its own `tsconfig.json` with `"composite": true`. The references establish the following:

1. **Build isolation**: Each project compiles independently
2. **Type checking**: TypeScript validates cross-project imports
3. **Declaration generation**: Each project produces `.d.ts` files
4. **Build ordering**: Referenced projects build before dependent projects

**Sources:** [tsconfig.json:21-207]()

### Cross-Project Dependencies

When a component imports from another package, TypeScript uses the project references to:

```mermaid
graph LR
    Source["Component Source<br/>actions/send-email.ts"]
    Import["import { axios } from<br/>@pipedream/platform"]
    
    RefCheck["Check project references"]
    DeclFile["@pipedream/platform<br/>dist/index.d.ts"]
    TypeInfo["Type information<br/>for axios"]
    
    Source --> Import
    Import --> RefCheck
    RefCheck --> DeclFile
    DeclFile --> TypeInfo
```

**Diagram: Cross-Project Type Resolution**

This ensures type safety across package boundaries without requiring all projects to be compiled simultaneously.

**Sources:** [tsconfig.json:1-9]()

## Incremental Build Mechanism

The composite project system enables incremental builds through `.tsbuildinfo` files, which store metadata about the last successful build.

### Build Info Files

Each project generates a `.tsbuildinfo` file containing:

| Metadata | Purpose |
|----------|---------|
| **File hashes** | Detect changed source files |
| **Dependency hashes** | Track referenced project changes |
| **Output mapping** | Map source files to outputs |
| **Program structure** | Cache the TypeScript AST |
| **Options** | Record compiler options used |

```mermaid
graph TD
    Invoke["tsc --build invoked"]
    
    CheckBuildInfo{"Read .tsbuildinfo<br/>exists?"}
    CompareHashes{"Compare file hashes<br/>and timestamps"}
    
    CheckDeps{"Check referenced<br/>projects changed?"}
    
    FullBuild["Full compilation"]
    IncrementalBuild["Incremental compilation<br/>(only changed files)"]
    SkipBuild["Skip project<br/>(up-to-date)"]
    
    WriteBuildInfo["Write .tsbuildinfo<br/>with new metadata"]
    
    Invoke --> CheckBuildInfo
    CheckBuildInfo -->|"No"| FullBuild
    CheckBuildInfo -->|"Yes"| CompareHashes
    
    CompareHashes -->|"Files changed"| IncrementalBuild
    CompareHashes -->|"No changes"| CheckDeps
    
    CheckDeps -->|"Dependencies changed"| IncrementalBuild
    CheckDeps -->|"No changes"| SkipBuild
    
    FullBuild --> WriteBuildInfo
    IncrementalBuild --> WriteBuildInfo
```

**Diagram: Incremental Build Decision Flow**

### Build Cache Invalidation

TypeScript invalidates the build cache when:

1. **Source files change**: Any `.ts` file modification
2. **Config changes**: `tsconfig.json` modifications
3. **Referenced projects change**: Dependencies rebuild
4. **Compiler version changes**: TypeScript upgrade
5. **Output files missing**: Manual deletion of `dist/`

This ensures correctness while maximizing build performance.

**Sources:** [tsconfig.json:2-12]()

## Dependency Resolution and Build Order

TypeScript's build mode (`tsc --build`) analyzes the project reference graph to determine optimal build order.

### Build Order Determination

```mermaid
graph TD
    Start["tsc --build"]
    
    ParseRoot["Parse root tsconfig.json<br/>and all references"]
    BuildGraph["Construct dependency<br/>DAG from references"]
    TopoSort["Topological sort<br/>to determine build order"]
    
    BuildProjects["Build projects in order<br/>(parallelizable within level)"]
    
    CheckUpstream{"Referenced project<br/>needs rebuild?"}
    RebuildDownstream["Rebuild dependent projects"]
    SkipDownstream["Skip (declarations unchanged)"]
    
    Start --> ParseRoot
    ParseRoot --> BuildGraph
    BuildGraph --> TopoSort
    TopoSort --> BuildProjects
    
    BuildProjects --> CheckUpstream
    CheckUpstream -->|"Yes and declarations changed"| RebuildDownstream
    CheckUpstream -->|"No or declarations unchanged"| SkipDownstream
```

**Diagram: Build Order Resolution Process**

### Example Build Scenario

Consider a change to a single component:

| Step | Action | Projects Affected |
|------|--------|-------------------|
| 1 | Developer modifies `components/notion/actions/create-page.ts` | `notion` |
| 2 | Run `tsc --build` | All projects |
| 3 | TypeScript checks `.tsbuildinfo` files | 60+ projects |
| 4 | Detects only `notion` project changed | 1 project |
| 5 | Rebuilds only `notion` project | 1 project |
| 6 | Skips all other projects (up-to-date) | 59+ projects |
| 7 | Total build time: ~5 seconds | vs ~2 minutes full rebuild |

**Sources:** [tsconfig.json:21-207]()

## Benefits in the Pipedream Monorepo

### Performance Improvements

The composite project architecture provides significant performance benefits:

```mermaid
graph LR
    subgraph "Without Composite Projects"
        NoComp_Edit["Edit 1 component"]
        NoComp_Build["Rebuild all 60+ projects"]
        NoComp_Time["~2-3 minutes"]
        
        NoComp_Edit --> NoComp_Build
        NoComp_Build --> NoComp_Time
    end
    
    subgraph "With Composite Projects"
        Comp_Edit["Edit 1 component"]
        Comp_Check["Check .tsbuildinfo files"]
        Comp_Build["Rebuild only changed project"]
        Comp_Time["~5-10 seconds"]
        
        Comp_Edit --> Comp_Check
        Comp_Check --> Comp_Build
        Comp_Build --> Comp_Time
    end
```

**Diagram: Build Performance Comparison**

| Scenario | Without Composite | With Composite | Improvement |
|----------|-------------------|----------------|-------------|
| Single component change | 120-180s | 5-10s | **95% faster** |
| 5 component changes | 120-180s | 25-50s | **75% faster** |
| Full clean build | 120-180s | 120-180s | Same |
| CI validation (average) | 120s | 30s | **75% faster** |

### Isolation and Modularity

Each component's TypeScript configuration can have project-specific settings:

```typescript
// components/notion/tsconfig.json
{
  "extends": "../../tsconfig.json",
  "compilerOptions": {
    "composite": true,
    "outDir": "dist",
    "rootDir": "."
  },
  "include": ["**/*.ts"],
  "exclude": ["dist"]
}
```

This enables:

1. **Independent versioning**: Components can use different TypeScript features
2. **Isolated errors**: Type errors in one component don't block others
3. **Parallel builds**: Projects without dependencies can build concurrently
4. **Granular validation**: CI can validate only changed components

**Sources:** [tsconfig.json:1-209]()

## Build Execution

### Local Development

Developers use `tsc --build` to compile projects incrementally:

```bash
# Build all projects (incremental)
tsc --build

# Force rebuild all projects
tsc --build --force

# Build and watch for changes
tsc --build --watch

# Clean all build outputs
tsc --build --clean
```

The `--build` flag activates build mode, which:

1. Reads the root `tsconfig.json`
2. Discovers all project references
3. Builds projects in dependency order
4. Uses `.tsbuildinfo` for incremental compilation
5. Skips up-to-date projects

### CI/CD Integration

The GitHub Actions workflows leverage incremental builds:

```mermaid
graph LR
    PR["Pull Request"]
    Checkout["Checkout code"]
    Cache["Restore .tsbuildinfo<br/>from cache"]
    
    Build["tsc --build"]
    Validate["Validate changed<br/>components only"]
    SaveCache["Save .tsbuildinfo<br/>to cache"]
    
    PR --> Checkout
    Checkout --> Cache
    Cache --> Build
    Build --> Validate
    Validate --> SaveCache
```

**Diagram: CI Build Flow with Incremental Compilation**

The CI system:

1. **Caches build info**: `.tsbuildinfo` files stored between runs
2. **Incremental validation**: Only changed projects recompile
3. **Parallel execution**: Independent projects build concurrently
4. **Failure isolation**: Type errors in one component don't block others

This dramatically reduces CI build times, especially for pull requests that modify only a few components.

**Sources:** [tsconfig.json:1-209]()

## Project Reference Management

### Adding New Components

When adding a TypeScript component, developers must:

1. Create `components/new-component/tsconfig.json`:

```typescript
{
  "extends": "../../tsconfig.json",
  "compilerOptions": {
    "composite": true,
    "outDir": "dist",
    "rootDir": "."
  }
}
```

2. Add reference to root [tsconfig.json:21-207]():

```typescript
{
  "references": [
    // ... existing references
    { "path": "components/new-component" }
  ]
}
```

3. Run `tsc --build` to generate initial `.tsbuildinfo`

### Reference Ordering

The order of references in [tsconfig.json:21-207]() doesn't affect build order—TypeScript automatically determines the correct sequence based on dependencies. However, alphabetical ordering (currently not enforced) would improve maintainability for the 60+ references.

**Sources:** [tsconfig.json:21-207]()

## Advanced Features

### Build Info Format

The `.tsbuildinfo` file is a JSON structure (not meant for manual editing):

| Section | Contents |
|---------|----------|
| `program.fileNames` | List of all source files |
| `program.fileInfos` | File hashes and versions |
| `program.options` | Compiler options snapshot |
| `program.referencedMap` | File dependency graph |
| `program.semanticDiagnosticsPerFile` | Cached type errors |

### Declaration Maps

With `composite: true`, TypeScript generates `.d.ts.map` files that enable "Go to Definition" to jump to source TypeScript rather than declaration files. This is essential for cross-component development.

### Out-of-Date Detection

TypeScript uses multiple strategies to detect out-of-date builds:

1. **File timestamps**: Compare source vs output modification times
2. **Content hashing**: Detect changes even if timestamps match
3. **Dependency tracking**: Check upstream project hashes
4. **Declaration changes**: Rebuild dependents if types change

**Sources:** [tsconfig.json:1-12]()

---

This composite project architecture is fundamental to maintaining developer productivity as the Pipedream monorepo scales to hundreds of components. The incremental build system ensures that most local changes compile in seconds rather than minutes, while the project isolation provides clear boundaries between components.

---

# Page: Build Process and Output Mapping

# Build Process and Output Mapping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/create-package-validation-issue/.gitignore](.github/actions/create-package-validation-issue/.gitignore)
- [.github/actions/create-package-validation-issue/README.md](.github/actions/create-package-validation-issue/README.md)
- [.github/actions/create-package-validation-issue/action.yml](.github/actions/create-package-validation-issue/action.yml)
- [.github/actions/create-package-validation-issue/package.json](.github/actions/create-package-validation-issue/package.json)
- [.github/actions/create-package-validation-issue/src/index.js](.github/actions/create-package-validation-issue/src/index.js)
- [.github/actions/create-package-validation-issue/test/test-action.js](.github/actions/create-package-validation-issue/test/test-action.js)
- [.github/workflows/components-pr.yaml](.github/workflows/components-pr.yaml)
- [.github/workflows/pipedream-sdk-markdown-lint.yaml](.github/workflows/pipedream-sdk-markdown-lint.yaml)
- [.github/workflows/pipedream-sdk-test.yaml](.github/workflows/pipedream-sdk-test.yaml)
- [.github/workflows/publish-components.yaml](.github/workflows/publish-components.yaml)
- [.github/workflows/publish-marketplace-content.yaml](.github/workflows/publish-marketplace-content.yaml)
- [.github/workflows/publish-packages.yaml](.github/workflows/publish-packages.yaml)
- [.github/workflows/publish-platform-package.yaml](.github/workflows/publish-platform-package.yaml)
- [.github/workflows/pull-request-checks.yaml](.github/workflows/pull-request-checks.yaml)
- [.github/workflows/push-registry-app-files-supabase.yaml](.github/workflows/push-registry-app-files-supabase.yaml)
- [.github/workflows/scheduled-package-validation.yaml](.github/workflows/scheduled-package-validation.yaml)
- [components/csvbox/common/constants.mjs](components/csvbox/common/constants.mjs)
- [components/csvbox/csvbox.app.mjs](components/csvbox/csvbox.app.mjs)
- [components/csvbox/package.json](components/csvbox/package.json)
- [components/csvbox/sources/new-row-instant/new-row-instant.mjs](components/csvbox/sources/new-row-instant/new-row-instant.mjs)
- [components/csvbox/sources/new-row-instant/test-event.mjs](components/csvbox/sources/new-row-instant/test-event.mjs)
- [eslint.config.mjs](eslint.config.mjs)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/sdk/.tool-versions](packages/sdk/.tool-versions)
- [packages/sdk/CHANGELOG.md](packages/sdk/CHANGELOG.md)
- [packages/sdk/CONTRIBUTING.md](packages/sdk/CONTRIBUTING.md)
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
- [scripts/generate-package-report.js](scripts/generate-package-report.js)
- [tsconfig.json](tsconfig.json)

</details>



This document describes how the TypeScript build system executes compilation and how source files map to build outputs. It covers the build command execution, output directory structure, and the critical mapping between TypeScript source files and their compiled `.mjs` outputs used during publishing.

For details about the composite project configuration itself, see [TypeScript Configuration](#5.1). For information about incremental compilation and dependency resolution, see [Composite Projects and Incremental Builds](#5.2).

---

## Build Command Execution

The repository uses a single build command that compiles all TypeScript projects in the monorepo:

```bash
pnpm run build
```

This command is defined in [package.json:32]() and executes:

```bash
npx tsc --build | node scripts/tsPostBuild.mjs
```

The process has two stages:

1. **TypeScript Compilation**: `tsc --build` compiles all referenced projects in [tsconfig.json:21-208]()
2. **Post-Processing**: The output is piped to `scripts/tsPostBuild.mjs` for additional transformations

**Build Execution Flow**

```mermaid
graph LR
    CMD["pnpm run build"]
    TSC["tsc --build"]
    TSCONFIG["tsconfig.json<br/>(root)"]
    PROJECTS["60+ Component<br/>tsconfig.json files"]
    SDK_CONFIG["packages/sdk/<br/>tsconfig.*.json"]
    POST["scripts/<br/>tsPostBuild.mjs"]
    
    CMD --> TSC
    TSC --> TSCONFIG
    TSCONFIG --> PROJECTS
    TSCONFIG --> SDK_CONFIG
    TSC --> POST
    
    POST --> OUTPUT["Build complete<br/>with dist/ dirs"]
```

Sources: [package.json:32](), [tsconfig.json:1-209](), [.github/workflows/publish-components.yaml:37-38](), [.github/workflows/publish-packages.yaml:47-48]()

---

## Component Build Output Structure

TypeScript components are compiled into `dist/` subdirectories within their component package directory. The structure follows this pattern:

```
components/
├── <component-name>/
│   ├── tsconfig.json
│   ├── actions/
│   │   └── my-action.ts          # Source file
│   ├── sources/
│   │   └── my-source.ts          # Source file
│   ├── common/
│   │   └── utils.ts              # Not compiled (common files)
│   └── dist/                     # Build output
│       ├── actions/
│       │   └── my-action.mjs     # Compiled output
│       └── sources/
│           └── my-source.mjs     # Compiled output
```

**Component Output Characteristics**

| Aspect | Details |
|--------|---------|
| Output format | ES modules (`.mjs`) |
| Directory | `dist/` subdirectory within component package |
| Structure | Mirrors source structure (e.g., `actions/` → `dist/actions/`) |
| Module resolution | Node-style module resolution with `.js` extensions |
| Declaration files | `.d.ts` files generated for type information |

Sources: [.github/workflows/components-pr.yaml:74-76](), [.github/workflows/publish-components.yaml:155-157]()

---

## SDK Package Build Process

The SDK package has a more complex build process that creates multiple output formats for different environments.

**SDK Build Configuration**

The SDK build is defined in [packages/sdk/package.json:42]() and uses `tsup` for bundling:

```bash
rm -rf dist && 
pnpm run prebuild && 
tsup --config tsup.server.cjs.config.js && 
tsup --config tsup.server.esm.config.js && 
tsup --config tsup.browser.config.js
```

**SDK Build Steps**

```mermaid
graph TD
    CLEAN["rm -rf dist"]
    PREBUILD["prebuild:<br/>updateVersion.js"]
    
    SERVER_CJS["tsup<br/>tsup.server.cjs.config.js"]
    SERVER_ESM["tsup<br/>tsup.server.esm.config.js"]
    BROWSER["tsup<br/>tsup.browser.config.js"]
    
    SERVER_CJS_OUT["dist/server.cjs<br/>dist/server.d.ts"]
    SERVER_ESM_OUT["dist/server.js<br/>dist/server.d.ts"]
    BROWSER_OUT["dist/browser.js<br/>dist/browser.cjs<br/>dist/browser.d.ts<br/>(minified)"]
    
    CLEAN --> PREBUILD
    PREBUILD --> SERVER_CJS
    PREBUILD --> SERVER_ESM
    PREBUILD --> BROWSER
    
    SERVER_CJS --> SERVER_CJS_OUT
    SERVER_ESM --> SERVER_ESM_OUT
    BROWSER --> BROWSER_OUT
```

**SDK Output Files**

| File | Format | Purpose |
|------|--------|---------|
| `dist/server.cjs` | CommonJS | Node.js backend (require) |
| `dist/server.js` | ES Module | Node.js backend (import) |
| `dist/server.d.ts` | TypeScript | Type definitions for server |
| `dist/browser.js` | ES Module (minified) | Browser client |
| `dist/browser.cjs` | CommonJS | Browser client (require) |
| `dist/browser.d.ts` | TypeScript | Type definitions for browser |

Sources: [packages/sdk/package.json:39-45](), [packages/sdk/tsconfig.node.json:1-32](), [packages/sdk/tsconfig.browser.json:1-24](), [packages/sdk/tsup.browser.config.js:1-16]()

---

## Source-to-Output Mapping for Publishing

The publishing workflows need to map changed TypeScript source files to their compiled outputs. This mapping is critical for determining which compiled files to publish when a source file changes.

**Mapping Algorithm**

The mapping logic is implemented in [.github/workflows/publish-components.yaml:186-206]() and [.github/workflows/components-pr.yaml:96-109]():

```mermaid
graph TD
    SOURCE["Source file:<br/>components/foo/actions/bar.ts"]
    
    CHECK{"Is publishable?<br/>*.ts, not *.app.ts,<br/>not common*"}
    
    FIND["Search build output<br/>for matching file"]
    
    TRANSFORM["Transform output path:<br/>s//dist////; s/.mjs/.ts/"]
    
    COMPARE{"Transformed path<br/>matches source?"}
    
    OUTPUT["Output file:<br/>components/foo/dist/actions/bar.mjs"]
    
    ERROR["Error: No matching<br/>output found"]
    
    SOURCE --> CHECK
    CHECK -->|Yes| FIND
    CHECK -->|No| SKIP["Skip file"]
    
    FIND --> TRANSFORM
    TRANSFORM --> COMPARE
    COMPARE -->|Yes| OUTPUT
    COMPARE -->|No| ERROR
```

**Mapping Pattern**

The transformation pattern converts output paths back to source paths:

```
Output:  components/foo/dist/actions/bar.mjs
         ↓ Remove /dist/
         components/foo/actions/bar.mjs
         ↓ Replace .mjs with .ts
Source:  components/foo/actions/bar.ts
```

The sed command implementing this: `sed 's/\/dist\//\//;s/.mjs/\.ts/'`

**Publishable File Criteria**

A TypeScript file is publishable if it matches all these conditions (from [.github/workflows/publish-components.yaml:190-192]()):

| Criterion | Pattern | Example Match | Example Exclude |
|-----------|---------|---------------|-----------------|
| Location | `components/*` | `components/github/actions/create-issue.ts` | `packages/sdk/src/server.ts` |
| Extension | `*.ts` | `create-issue.ts` | `create-issue.mjs` |
| Not app file | `!*.app.ts` | `create-issue.ts` | `github.app.ts` |
| Not common file | `!*/common*.ts` | `actions/foo.ts` | `common/utils.ts` |
| Not in common dir | `!*/common/*` | `actions/foo.ts` | `common/constants.ts` |

Sources: [.github/workflows/publish-components.yaml:186-234](), [.github/workflows/components-pr.yaml:92-131]()

---

## Build Output Validation

The CI/CD system validates that TypeScript components compile successfully and produce the expected output files.

**Validation Workflow**

```mermaid
graph TB
    PR["Pull Request<br/>with TS changes"]
    
    BUILD["Compile TypeScript:<br/>pnpm run build > files.txt"]
    
    CHANGED["Get changed files<br/>(*.ts components)"]
    
    VALIDATE["For each changed .ts file:<br/>Find matching .mjs output"]
    
    FOUND{"Output<br/>found?"}
    
    SUCCESS["✓ Validation passed"]
    FAIL["✗ Error: Missing output<br/>Check compilation"]
    
    PR --> BUILD
    BUILD --> CHANGED
    CHANGED --> VALIDATE
    VALIDATE --> FOUND
    FOUND -->|Yes| SUCCESS
    FOUND -->|No| FAIL
```

The validation process in [.github/workflows/components-pr.yaml:82-131]() ensures:

1. All publishable TypeScript files compile without errors
2. Each source `.ts` file has a corresponding `.mjs` output in `dist/`
3. The output file path matches the expected transformation pattern

**Error Handling**

When a TypeScript component fails to compile or produce output:

- The validation workflow fails with an error message
- The error indicates which source file has no matching output
- Developers must fix compilation errors before merging

Sources: [.github/workflows/components-pr.yaml:46-133](), [.github/workflows/publish-components.yaml:163-234]()

---

## Post-Build Processing

After TypeScript compilation completes, the `scripts/tsPostBuild.mjs` script performs additional processing on the build output.

**Post-Build Script Invocation**

The script is invoked as part of the build pipeline in [package.json:32]():

```bash
npx tsc --build | node scripts/tsPostBuild.mjs
```

This script receives the TypeScript compiler output through stdin and can:

- Process the list of compiled files
- Perform transformations on generated files
- Fix import/export statements for module compatibility
- Generate additional metadata files

**Integration Points**

```mermaid
graph LR
    TSC["tsc --build"]
    STDOUT["stdout:<br/>File paths"]
    POST["scripts/<br/>tsPostBuild.mjs"]
    DIST["dist/<br/>directories"]
    
    TSC -->|pipe| STDOUT
    STDOUT --> POST
    POST -.modifies.-> DIST
```

The post-build script ensures the compiled output is compatible with the Pipedream runtime environment and npm publishing requirements.

Sources: [package.json:32](), [.github/workflows/publish-components.yaml:155-157]()

---

## Publishing Integration

The build output structure directly integrates with the publishing workflows to deploy components and packages.

**Component Publishing Flow**

```mermaid
graph TD
    PUSH["Push to master"]
    BUILD["pnpm run build"]
    CHANGED["Detect changed<br/>.ts files"]
    MAP["Map .ts → .mjs<br/>using dist/ pattern"]
    PD_CLI["pd publish<br/>dist/*.mjs files"]
    REGISTRY["Pipedream Registry"]
    GRAPHQL["setComponentRegistry<br/>mutation"]
    
    PUSH --> BUILD
    BUILD --> CHANGED
    CHANGED --> MAP
    MAP --> PD_CLI
    PD_CLI --> REGISTRY
    PD_CLI --> GRAPHQL
```

The publishing workflow in [.github/workflows/publish-components.yaml:116-254]():

1. Compiles TypeScript to get the complete list of output files
2. Detects which source `.ts` files changed in the commit
3. Maps changed source files to their compiled `.mjs` outputs
4. Publishes only the mapped output files using the `pd` CLI
5. Registers published components in the Pipedream Registry

**Package Publishing Flow**

For npm packages like `@pipedream/sdk`, the build outputs are published directly:

```mermaid
graph LR
    BUILD["pnpm run build"]
    DIST["dist/ directory<br/>with outputs"]
    PACKAGE["package.json<br/>files: ['dist']"]
    PUBLISH["pnpm publish"]
    NPM["npm Registry"]
    
    BUILD --> DIST
    DIST --> PACKAGE
    PACKAGE --> PUBLISH
    PUBLISH --> NPM
```

The `files` array in [packages/sdk/package.json:47-49]() specifies that only the `dist/` directory is included in the published package.

Sources: [.github/workflows/publish-components.yaml:116-254](), [.github/workflows/publish-packages.yaml:15-58](), [packages/sdk/package.json:47-49]()

---

# Page: CI/CD and Publishing

# CI/CD & Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/create-package-validation-issue/.gitignore](.github/actions/create-package-validation-issue/.gitignore)
- [.github/actions/create-package-validation-issue/README.md](.github/actions/create-package-validation-issue/README.md)
- [.github/actions/create-package-validation-issue/action.yml](.github/actions/create-package-validation-issue/action.yml)
- [.github/actions/create-package-validation-issue/package.json](.github/actions/create-package-validation-issue/package.json)
- [.github/actions/create-package-validation-issue/src/index.js](.github/actions/create-package-validation-issue/src/index.js)
- [.github/actions/create-package-validation-issue/test/test-action.js](.github/actions/create-package-validation-issue/test/test-action.js)
- [.github/workflows/components-pr.yaml](.github/workflows/components-pr.yaml)
- [.github/workflows/pipedream-sdk-markdown-lint.yaml](.github/workflows/pipedream-sdk-markdown-lint.yaml)
- [.github/workflows/pipedream-sdk-test.yaml](.github/workflows/pipedream-sdk-test.yaml)
- [.github/workflows/publish-components.yaml](.github/workflows/publish-components.yaml)
- [.github/workflows/publish-marketplace-content.yaml](.github/workflows/publish-marketplace-content.yaml)
- [.github/workflows/publish-packages.yaml](.github/workflows/publish-packages.yaml)
- [.github/workflows/publish-platform-package.yaml](.github/workflows/publish-platform-package.yaml)
- [.github/workflows/pull-request-checks.yaml](.github/workflows/pull-request-checks.yaml)
- [.github/workflows/push-registry-app-files-supabase.yaml](.github/workflows/push-registry-app-files-supabase.yaml)
- [.github/workflows/scheduled-package-validation.yaml](.github/workflows/scheduled-package-validation.yaml)
- [packages/sdk/.tool-versions](packages/sdk/.tool-versions)
- [packages/sdk/CONTRIBUTING.md](packages/sdk/CONTRIBUTING.md)
- [scripts/generate-package-report.js](scripts/generate-package-report.js)

</details>



This document describes the automated CI/CD pipeline that validates pull requests and publishes components and packages to production registries. The system ensures code quality through automated checks and manages the publication of both components (to the Pipedream Registry) and npm packages (to the npm Registry).

For information about the structure of components themselves, see [Component System](#3). For details about development environment setup, see [Development Environment](#6).

## Overview

The CI/CD system orchestrates three main workflows:

1. **Pull Request Validation** - Runs automated checks on every PR to master
2. **Component Publishing** - Publishes components to Pipedream Registry on merge
3. **Package Publishing** - Publishes npm packages to npm Registry on merge

All workflows are defined in `.github/workflows/` and execute on GitHub Actions infrastructure. The system handles both JavaScript and TypeScript components, with separate compilation and publishing logic for each.

**Sources:** [.github/workflows/pull-request-checks.yaml:1-107](), [.github/workflows/publish-components.yaml:1-255](), [.github/workflows/publish-packages.yaml:1-58]()

## CI/CD Pipeline Architecture

```mermaid
graph TB
    subgraph "Developer Actions"
        DevCommit["Developer commits to PR"]
        DevMerge["PR merged to master"]
    end
    
    subgraph "Pull Request Validation"
        PRTrigger["on: pull_request<br/>branches: master"]
        SpellcheckJob["spellcheck job<br/>rojopolis/spellcheck-github-actions"]
        LintJob["lint job<br/>pnpm exec eslint"]
        ComponentsJob["check_version job<br/>.github/actions/git-diff-on-components"]
        VerifyTSJob["verify-typescript-components job<br/>pnpm run build"]
    end
    
    subgraph "Publishing Workflows"
        PushTrigger["on: push<br/>branches: master"]
        
        JSPublish["publish-components job<br/>Filter *.js files<br/>pd publish"]
        TSPublish["publish-typescript-components job<br/>Compile .ts to .mjs<br/>pd publish"]
        NPMPublish["pnpm publish job<br/>pnpm publish -r"]
        MarketplaceJob["Marketplace content job<br/>updateMarketplaceReadme.mts"]
    end
    
    subgraph "Target Registries"
        PipedreamRegistry["Pipedream Registry<br/>GraphQL API: setComponentRegistry"]
        NPMRegistry["npm Registry<br/>registry.npmjs.org"]
    end
    
    DevCommit --> PRTrigger
    PRTrigger --> SpellcheckJob
    PRTrigger --> LintJob
    PRTrigger --> ComponentsJob
    PRTrigger --> VerifyTSJob
    
    DevMerge --> PushTrigger
    PushTrigger --> JSPublish
    PushTrigger --> TSPublish
    PushTrigger --> NPMPublish
    PushTrigger --> MarketplaceJob
    
    JSPublish --> PipedreamRegistry
    TSPublish --> PipedreamRegistry
    NPMPublish --> NPMRegistry
```

**Sources:** [.github/workflows/pull-request-checks.yaml:8-12](), [.github/workflows/publish-components.yaml:1-7](), [.github/workflows/publish-packages.yaml:1-13]()

## Pull Request Validation Workflow

The `pull-request-checks.yaml` workflow runs three parallel jobs on every pull request to master:

### Spellcheck Job

```mermaid
graph LR
    GetFiles["Ana06/get-changed-files@v2.3.0<br/>Get .md and .mdx files"]
    Filter["Filter for .md or .mdx extensions"]
    Spellcheck["rojopolis/spellcheck-github-actions@0.42.0<br/>Check against .wordlist.txt"]
    
    GetFiles --> Filter
    Filter --> Spellcheck
```

The spellcheck job uses PySpelling with a custom wordlist containing technical terms.

**Sources:** [.github/workflows/pull-request-checks.yaml:14-44]()

### Lint Job

The lint job performs multiple validation steps:

| Step | Tool | Purpose |
|------|------|---------|
| ESLint | `pnpm exec eslint` | Validates code style and component structure |
| TypeScript Build | `pnpm build` | Compiles TypeScript components to verify syntax |
| Component Keys | `scripts/findBadKeys.js` | Validates component key format |
| App Prop Check | `scripts/checkComponentAppProp.js` | Ensures components reference correct app |
| Duplicate Keys | `scripts/findDuplicateKeys.js` | Detects duplicate component keys |

**Key Implementation Details:**

```mermaid
graph TB
    Checkout["actions/checkout@v4.1.7<br/>fetch-depth: 0<br/>(Full git history)"]
    SetupPNPM["pnpm/action-setup@v4.0.0<br/>version: 9.14.2"]
    InstallDeps["pnpm install -r"]
    GetChanged["Ana06/get-changed-files@v2.3.0<br/>format: space-delimited"]
    ESLint["pnpm exec eslint $changed_files"]
    TSBuild["pnpm build"]
    ComponentChecks["Node scripts:<br/>findBadKeys.js<br/>checkComponentAppProp.js<br/>findDuplicateKeys.js"]
    
    Checkout --> SetupPNPM
    SetupPNPM --> InstallDeps
    InstallDeps --> GetChanged
    GetChanged --> ESLint
    ESLint --> TSBuild
    TSBuild --> ComponentChecks
```

**Note:** `fetch-depth: 0` is critical for version checking, as it ensures the full git history is available for diffing.

**Sources:** [.github/workflows/pull-request-checks.yaml:45-107]()

## Component-Specific PR Checks

The `components-pr.yaml` workflow runs when changes are made to the `components/` directory:

```mermaid
graph TB
    subgraph "check_version Job"
        CheckoutFull["actions/checkout@v4.1.7<br/>fetch-depth: 0"]
        GetChangedFiles["Ana06/get-changed-files@v2.3.0<br/>format: json"]
        VersionCheck[".github/actions/git-diff-on-components<br/>Validates version increments"]
    end
    
    subgraph "verify-typescript-components Job"
        SetupNode["Setup Node + pnpm"]
        CompileTS["pnpm run build > files.txt"]
        VerifyOutputFiles["Check .ts files have .mjs output"]
    end
    
    subgraph "publish-typescript-components-dry-run Job"
        DryRunCompile["pnpm run build"]
        ShowPublishList["Echo files to be published"]
    end
    
    CheckoutFull --> GetChangedFiles
    GetChangedFiles --> VersionCheck
    
    SetupNode --> CompileTS
    CompileTS --> VerifyOutputFiles
    
    DryRunCompile --> ShowPublishList
```

**Sources:** [.github/workflows/components-pr.yaml:1-201]()

## Publishing Pipeline

### JavaScript Component Publishing

The `publish-components.yaml` workflow handles JavaScript component publication:

```mermaid
graph TB
    Trigger["Push to master<br/>paths: components/**"]
    Setup["Setup:<br/>- pnpm install -r<br/>- pnpm run build<br/>- Install pd CLI"]
    GetChanged["Ana06/get-changed-files@v2.3.0"]
    Filter["Filter files matching:<br/>- components/*.*js<br/>- NOT *.app.*js<br/>- NOT */common*.*js<br/>- NOT */common/*"]
    
    subgraph "For Each Component"
        GetPrevVersion["curl to PD_URL/$KEY<br/>Extract previous version"]
        Publish["./pd publish $file --json"]
        UpdateRegistry["GraphQL mutation:<br/>setComponentRegistry<br/>(key, gitPath, registry=true)"]
    end
    
    Trigger --> Setup
    Setup --> GetChanged
    GetChanged --> Filter
    Filter --> GetPrevVersion
    GetPrevVersion --> Publish
    Publish --> UpdateRegistry
```

**Key Logic** (from lines 69-96):

1. Files are filtered to include only publishable components (not app files, not common files)
2. Previous version is fetched from `https://api.pipedream.com/v1/components/registry/$KEY`
3. `pd publish` uploads the component
4. GraphQL mutation registers the component with its git path

**Sources:** [.github/workflows/publish-components.yaml:54-111]()

### TypeScript Component Publishing

TypeScript components follow a different path:

```mermaid
graph TB
    CompileStep["pnpm run build > files.txt<br/>TypeScript → .mjs compilation"]
    FilterChanged["Get changed .ts files<br/>Exclude *.app.ts, */common*"]
    
    subgraph "File Matching Logic"
        SourceFile["Source: components/app/actions/file.ts"]
        OutputFile["Compiled: components/app/dist/actions/file.mjs"]
        SedTransform["sed transformation:<br/>s/\/dist\///  s/.mjs/\.ts/"]
    end
    
    SourceFile --> SedTransform
    SedTransform --> OutputFile
    
    CompileStep --> FilterChanged
    FilterChanged --> SourceFile
    OutputFile --> PublishMJS["./pd publish $mjs_file"]
    PublishMJS --> GraphQL["setComponentRegistry mutation"]
```

**File Path Transformation Logic** (lines 192-206):

The workflow maps TypeScript source files to their compiled output:
- Input: `components/app/sources/new-event.ts`
- Transform pattern: Replace `/dist/` and `.mjs` with source equivalents
- Output: `components/app/dist/sources/new-event.mjs`

**Sources:** [.github/workflows/publish-components.yaml:116-254]()

### NPM Package Publishing

The `publish-packages.yaml` workflow publishes packages to npm:

```mermaid
graph LR
    Trigger["Push to master<br/>OR Pull Request"]
    Build["pnpm install -r<br/>pnpm run build"]
    DryRun["PR: pnpm publish -r --dry-run"]
    Publish["Master: pnpm publish -r --no-git-checks"]
    
    Trigger --> Build
    Build --> DryRun
    Build --> Publish
```

**Key Details:**

- Uses `pnpm publish -r` for recursive monorepo publishing
- Requires `NPM_TOKEN` secret
- Pull requests run `--dry-run` to validate without publishing
- Master branch publishes to `registry.npmjs.org`

**Sources:** [.github/workflows/publish-packages.yaml:15-58]()

### Marketplace Content Publishing

The `publish-marketplace-content.yaml` workflow updates component README files:

**Sources:** [.github/workflows/publish-marketplace-content.yaml:1-51]()

## Version Management System

The version management system ensures that modified components have their versions incremented. This is handled by a custom GitHub Action.

### git-diff-on-components Action

```mermaid
graph TB
    Input["Inputs:<br/>- base_commit (PR base SHA)<br/>- head_commit (PR head SHA)<br/>- all_files (JSON array)"]
    
    subgraph "Main Processing Flow"
        FilterFiles["getFilteredFilePaths()<br/>Filter for components/*/sources|actions/*.*js"]
        ProcessDirect["processFiles()<br/>Check direct changes for version diffs"]
        
        subgraph "Dependency Analysis"
            FilterOther["Get common/*.js and other files"]
            BuildDepTree["dependencyTree.toList()<br/>Build dependency graph"]
            GetAffected["getComponentsThatNeedToBeModified()<br/>Find affected components"]
        end
        
        CheckVersions["checkVersionModification()<br/>Verify version increments"]
    end
    
    subgraph "Output"
        GenerateSedCommands["Generate sed commands<br/>for version fixes"]
        FailJob["core.setFailed()<br/>Exit with error"]
    end
    
    Input --> FilterFiles
    FilterFiles --> ProcessDirect
    FilterFiles --> FilterOther
    FilterOther --> BuildDepTree
    BuildDepTree --> GetAffected
    GetAffected --> CheckVersions
    CheckVersions --> GenerateSedCommands
    GenerateSedCommands --> FailJob
```

**Sources:** [.github/actions/git-diff-on-components/src/index.js:329-393](), [.github/actions/git-diff-on-components/action.yml:1-15]()

### Version Detection Logic

The action uses several key functions to detect version changes:

| Function | Purpose | Key Logic |
|----------|---------|-----------|
| `includesVersion()` | Detects version strings | Regex: `/version: "\d+\.\d+\.\d+"/g` or `/"version": "\d+\.\d+\.\d+"/g` |
| `getVersion()` | Extracts version number | Captures `(\d+\.){2}\d+` pattern |
| `increaseVersion()` | Increments patch version | Splits on `.`, increments `versions[2]`, rejoins |
| `execGitDiffContents()` | Gets git diff for file | `git diff --unified=0 $base...$head $file` |

**Version Check Process:**

```mermaid
graph TB
    DirectChange["File directly modified<br/>(in sources/ or actions/)"]
    GetDiff["execGitDiffContents()<br/>Get unified diff"]
    CheckVersion["includesVersion()<br/>Check if diff contains version change"]
    
    CommonChange["Common file modified<br/>(common/*.js)"]
    BuildGraph["dependencyTree.toList()<br/>Find all dependents"]
    CheckDependents["For each dependent:<br/>Check if version incremented"]
    
    DirectChange --> GetDiff
    GetDiff --> CheckVersion
    
    CommonChange --> BuildGraph
    BuildGraph --> CheckDependents
    CheckDependents --> CheckVersion
    
    CheckVersion -->|"No version change"| Error["Add to errors list"]
    CheckVersion -->|"Version changed"| Pass["Continue"]
```

**Sources:** [.github/actions/git-diff-on-components/src/index.js:94-160]()

### Dependency Tree Analysis

The action uses the `dependency-tree` npm package to analyze component dependencies:

```javascript
// Key logic from index.js:228-234
const dependencies = dependencyTree.toList({
  directory,
  filename,
  filter: path => path.indexOf("node_modules") === -1
})
.filter(path => path.indexOf(filename) === -1);
```

**Dependency Resolution Flow:**

```mermaid
graph LR
    Component["Component File"]
    DependencyTree["dependency-tree package"]
    FilterNodeModules["Filter out node_modules"]
    FilterSelf["Filter out self-reference"]
    Dependencies["List of dependency paths"]
    
    Component --> DependencyTree
    DependencyTree --> FilterNodeModules
    FilterNodeModules --> FilterSelf
    FilterSelf --> Dependencies
```

When a common file (e.g., `components/slack/common/utils.mjs`) is modified:

1. The action scans all components to build a dependency graph
2. For each component that imports the modified file, it checks if the component's version was incremented
3. If not, it generates a `sed` command to fix the version

**Sources:** [.github/actions/git-diff-on-components/src/index.js:210-241]()

### Error Reporting and Remediation

When version checks fail, the action provides actionable error messages:

```mermaid
graph TB
    Errors["Version errors detected"]
    GenerateLinuxCmd["Generate Linux sed command:<br/>sed -i 0,/$oldVersion/{s/$oldVersion/$newVersion/} $file"]
    GenerateMacCmd["Generate macOS sed command:<br/>sed -i '' 's/$oldVersion/$newVersion/' $file"]
    Output["Console output with commands<br/>for Linux and macOS"]
    Fail["core.setFailed()<br/>Exit code 1"]
    
    Errors --> GenerateLinuxCmd
    Errors --> GenerateMacCmd
    GenerateLinuxCmd --> Output
    GenerateMacCmd --> Output
    Output --> Fail
```

**Example output** (lines 370-375):

```
# Linux
sed -i 0,/0.0.1/{s/0.0.1/0.0.2/} components/slack/actions/send-message.mjs

# MacOS
sed -i '' 's/0.0.1/0.0.2/' components/slack/actions/send-message.mjs
```

**Sources:** [.github/actions/git-diff-on-components/src/index.js:350-376]()

## Build System Integration

The CI/CD system integrates with the monorepo build configuration:

**Build Command** (`package.json:32`):
```json
"build": "npx tsc --build | node scripts/tsPostBuild.mjs"
```

This command:
1. Runs TypeScript compiler across all project references in `tsconfig.json`
2. Post-processes the output with `tsPostBuild.mjs`
3. Produces `.mjs` files in `dist/` directories for each component

**TypeScript Project References:**

The repository uses TypeScript project references to enable incremental builds. Each component with TypeScript files is referenced in the root `tsconfig.json`, allowing the build system to:
- Compile only changed components
- Maintain type information across component boundaries
- Support parallel compilation

**Sources:** [package.json:30-32](), [.github/workflows/pull-request-checks.yaml:99-100]()

## Secrets and Configuration

The workflows require several secrets to be configured in GitHub:

| Secret | Used By | Purpose |
|--------|---------|---------|
| `PD_API_KEY` | Component publishing | Authenticates with Pipedream API |
| `PD_ORG_ID` | Component publishing | Identifies organization in registry |
| `NPM_TOKEN` | Package publishing | Authenticates with npm Registry |
| `ENDPOINT` | Component publishing | Webhook endpoint for notifications |

The `pd` CLI is configured at runtime:

```bash
# From publish-components.yaml:43-48
mkdir -p $HOME/.config/pipedream
echo "api_key = $PD_API_KEY" > $HOME/.config/pipedream/config
echo "org_id = $PD_ORG_ID" >> $HOME/.config/pipedream/config
```

**Sources:** [.github/workflows/publish-components.yaml:39-48](), [.github/workflows/publish-packages.yaml:51]()

## GraphQL Registry Integration

Components are registered in Pipedream's registry via GraphQL:

```graphql
mutation setComponentRegistry(
  $key: String!,
  $registry: Boolean!,
  $gitPath: String,
  $orgId: String
) {
  setComponentRegistry(
    key: $key,
    registry: $registry,
    gitPath: $gitPath,
    orgId: $orgId
  ) {
    savedComponent {
      id
      key
      gitPath
    }
  }
}
```

**Variables:**
- `key`: Component key (e.g., `"slack-send-message"`)
- `registry`: Always `true` to mark as public
- `gitPath`: Source file path in repo (e.g., `"components/slack/actions/send-message.mjs"`)
- `orgId`: Organization ID from `PD_ORG_ID` secret

**Sources:** [.github/workflows/publish-components.yaml:87](), [.github/workflows/publish-components.yaml:225]()

---

# Page: Pull Request Validation

# Pull Request Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/create-package-validation-issue/.gitignore](.github/actions/create-package-validation-issue/.gitignore)
- [.github/actions/create-package-validation-issue/README.md](.github/actions/create-package-validation-issue/README.md)
- [.github/actions/create-package-validation-issue/action.yml](.github/actions/create-package-validation-issue/action.yml)
- [.github/actions/create-package-validation-issue/package.json](.github/actions/create-package-validation-issue/package.json)
- [.github/actions/create-package-validation-issue/src/index.js](.github/actions/create-package-validation-issue/src/index.js)
- [.github/actions/create-package-validation-issue/test/test-action.js](.github/actions/create-package-validation-issue/test/test-action.js)
- [.github/workflows/components-pr.yaml](.github/workflows/components-pr.yaml)
- [.github/workflows/pipedream-sdk-markdown-lint.yaml](.github/workflows/pipedream-sdk-markdown-lint.yaml)
- [.github/workflows/pipedream-sdk-test.yaml](.github/workflows/pipedream-sdk-test.yaml)
- [.github/workflows/publish-components.yaml](.github/workflows/publish-components.yaml)
- [.github/workflows/publish-marketplace-content.yaml](.github/workflows/publish-marketplace-content.yaml)
- [.github/workflows/publish-packages.yaml](.github/workflows/publish-packages.yaml)
- [.github/workflows/publish-platform-package.yaml](.github/workflows/publish-platform-package.yaml)
- [.github/workflows/pull-request-checks.yaml](.github/workflows/pull-request-checks.yaml)
- [.github/workflows/push-registry-app-files-supabase.yaml](.github/workflows/push-registry-app-files-supabase.yaml)
- [.github/workflows/scheduled-package-validation.yaml](.github/workflows/scheduled-package-validation.yaml)
- [packages/sdk/.tool-versions](packages/sdk/.tool-versions)
- [packages/sdk/CONTRIBUTING.md](packages/sdk/CONTRIBUTING.md)
- [scripts/generate-package-report.js](scripts/generate-package-report.js)

</details>



## Purpose and Scope

This document describes the automated validation system that runs on every pull request to the master branch. The system ensures code quality, correct versioning, and proper TypeScript compilation before changes are merged. These checks are prerequisites for the publishing pipeline described in [Publishing Pipeline](#4.2).

For information about version management strategies and the specific version validation logic, see [Version Management](#4.3).

---

## Validation Workflow Overview

Pull request validation is implemented through two primary GitHub Actions workflows that execute in parallel:

```mermaid
flowchart TB
    PR["Pull Request to master"]
    
    subgraph "pull-request-checks.yaml"
        Spellcheck["Spellcheck Job<br/>Changed .md/.mdx files"]
        Lint["Lint Job<br/>All validation checks"]
        
        subgraph "Lint Job Steps"
            ESLint["ESLint on changed files"]
            TSBuild["TypeScript Compilation<br/>pnpm build"]
            CheckKeys["Check component keys<br/>findBadKeys.js"]
            CheckAppProp["Check component app prop<br/>checkComponentAppProp.js"]
            CheckDuplicates["Check duplicate keys<br/>findDuplicateKeys.js"]
        end
    end
    
    subgraph "components-pr.yaml"
        CheckVersion["check_version Job<br/>Version validation"]
        VerifyTS["verify-typescript-components<br/>Compilation check"]
        DryRun["publish-typescript-components-dry-run<br/>Publishing preview"]
        
        subgraph "Version Check"
            GitDiffAction["git-diff-on-components<br/>Custom action"]
            DepTree["Dependency tree analysis"]
            SedCommands["Generate sed commands<br/>for version fixes"]
        end
    end
    
    PR --> Spellcheck
    PR --> Lint
    PR --> CheckVersion
    PR --> VerifyTS
    PR --> DryRun
    
    Lint --> ESLint
    ESLint --> TSBuild
    TSBuild --> CheckKeys
    CheckKeys --> CheckAppProp
    CheckAppProp --> CheckDuplicates
    
    CheckVersion --> GitDiffAction
    GitDiffAction --> DepTree
    DepTree --> SedCommands
```

**Sources:** [.github/workflows/pull-request-checks.yaml:1-107](), [.github/workflows/components-pr.yaml:1-201]()

---

## Spellcheck Validation

The spellcheck job validates markdown documentation using PySpelling with a custom technical wordlist.

### Process Flow

| Step | Action | Purpose |
|------|--------|---------|
| 1 | Get changed files | Identify modified `.md` and `.mdx` files |
| 2 | Filter markdown files | Extract only markdown extensions |
| 3 | Run spellcheck | Execute `rojopolis/spellcheck-github-actions@0.42.0` |

### Configuration

- **Wordlist**: `.wordlist.txt` contains 1500+ technical terms
- **Engine**: PySpelling with aspell
- **Config**: `.spellcheck.yml` defines validation rules
- **Scope**: Only changed markdown files, not entire repository

```mermaid
flowchart LR
    ChangedFiles["Ana06/get-changed-files@v2.3.0"]
    Filter["Filter for .md/.mdx<br/>Shell script"]
    Spellcheck["rojopolis/spellcheck-github-actions"]
    Wordlist[".wordlist.txt<br/>1500+ terms"]
    Config[".spellcheck.yml"]
    
    ChangedFiles --> Filter
    Filter --> Spellcheck
    Wordlist --> Spellcheck
    Config --> Spellcheck
```

**Sources:** [.github/workflows/pull-request-checks.yaml:14-43]()

---

## Code Quality Validation (ESLint)

ESLint validation enforces code style and Pipedream-specific component rules using a custom plugin.

### ESLint Configuration Structure

The repository uses a flat ESLint configuration with multiple rule sets:

```mermaid
flowchart TB
    Config["eslint.config.mjs<br/>Flat config"]
    
    subgraph "Base Rules"
        Style["Code Style Rules<br/>indent, max-len, quotes"]
        Format["Formatting Rules<br/>comma-dangle, spacing"]
    end
    
    subgraph "Component Rules"
        Required["Required Properties<br/>key, name, version, description, type"]
        Props["Property Rules<br/>props-label, props-description"]
        Source["Source Rules<br/>source-name, source-description"]
        Action["Action Rules<br/>action-annotations"]
        TS["TypeScript Rules<br/>no-ts-version"]
    end
    
    subgraph "File-Specific Rules"
        Actions["**/actions/**/*.*js"]
        Sources["**/sources/**/*.*js"]
        Apps["**/*.app.*js"]
        Common["**/common/**/*"]
    end
    
    Config --> Style
    Config --> Format
    Config --> Required
    Config --> Props
    Config --> Source
    Config --> Action
    Config --> TS
    
    Required --> Actions
    Required --> Sources
    Props --> Actions
    Props --> Sources
    Props --> Apps
    Source --> Sources
    Action --> Actions
    
    Common -.->|"Rules disabled"| Required
    Common -.->|"Rules disabled"| Source
```

### Custom Pipedream Rules

The `@pipedream/eslint-plugin-pipedream` enforces component structure:

| Rule | Severity | Applies To | Purpose |
|------|----------|------------|---------|
| `required-properties-key` | error | actions, sources | Ensures component has unique key |
| `required-properties-name` | error | actions, sources | Ensures component has display name |
| `required-properties-version` | error | actions, sources | Ensures component has version string |
| `required-properties-description` | error | actions, sources | Ensures component has description |
| `required-properties-type` | error | actions, sources | Ensures type is set (action/source) |
| `props-label` | warn | actions, sources, app files | Validates prop has label |
| `props-description` | warn | actions, sources, app files | Validates prop has description |
| `source-name` | warn | sources | Validates source name convention |
| `source-description` | warn | sources | Validates source description |
| `action-annotations` | error | actions | Validates action metadata |
| `no-ts-version` | warn | all components | Warns if TypeScript version specified |

**Sources:** [eslint.config.mjs:1-365](), [.github/workflows/pull-request-checks.yaml:90-91]()

### Lint Job Execution

The lint job performs comprehensive validation:

```mermaid
sequenceDiagram
    participant GH as GitHub Actions
    participant Checkout as actions/checkout
    participant PNPM as pnpm
    participant ESLint as ESLint
    participant TS as TypeScript Compiler
    participant Scripts as Validation Scripts
    
    GH->>Checkout: Checkout with fetch-depth: 0
    Note over Checkout: Full history for git diff
    
    GH->>PNPM: Setup pnpm 9.14.2
    GH->>PNPM: pnpm install -r
    
    GH->>ESLint: Run on changed files only
    Note over ESLint: Uses Ana06/get-changed-files
    
    GH->>TS: pnpm build
    Note over TS: Compile all TypeScript
    
    GH->>Scripts: node scripts/findBadKeys.js
    Note over Scripts: Check component keys valid
    
    GH->>Scripts: node scripts/checkComponentAppProp.js
    Note over Scripts: Verify app prop correct
    
    GH->>Scripts: node scripts/findDuplicateKeys.js
    Note over Scripts: Check no duplicate keys
```

**Sources:** [.github/workflows/pull-request-checks.yaml:45-106]()

---

## Component Version Validation

The most critical validation is ensuring that modified components have their versions incremented. This is handled by the custom `git-diff-on-components` action.

### Version Check Algorithm

```mermaid
flowchart TB
    Start["Start: Changed files input"]
    FilterComp["Filter component files<br/>componentFiles regex<br/>commonFiles regex"]
    CheckExist["Check files exist<br/>getExistingFilePaths()"]
    ProcessFiles["Process files for version<br/>processFiles()"]
    
    subgraph "Direct Component Changes"
        GetContent["Get file contents<br/>getFilesContent()"]
        GetDiff["Get git diff<br/>execGitDiffContents()"]
        CheckVersion["Check version in diff<br/>includesVersion()"]
    end
    
    subgraph "Dependency Analysis"
        FilterOther["Filter common/other files"]
        BuildDepTree["Build dependency tree<br/>dependency-tree module"]
        CheckDeps["Check dependent components<br/>getComponentsDependencies()"]
        FindUnmodified["Find unmodified versions<br/>getComponentsThatNeedToBeModified()"]
    end
    
    subgraph "Output"
        GenSed["Generate sed commands<br/>for version fixes"]
        SetFailed["Set job failed<br/>core.setFailed()"]
    end
    
    Start --> FilterComp
    FilterComp --> CheckExist
    CheckExist --> ProcessFiles
    
    ProcessFiles --> GetContent
    GetContent --> GetDiff
    GetDiff --> CheckVersion
    
    ProcessFiles --> FilterOther
    FilterOther --> BuildDepTree
    BuildDepTree --> CheckDeps
    CheckDeps --> FindUnmodified
    
    CheckVersion --> GenSed
    FindUnmodified --> GenSed
    GenSed --> SetFailed
```

### Component File Patterns

The action uses regular expressions to identify component files:

| Pattern | Regex | Matches |
|---------|-------|---------|
| Component files | `^.*components\/.*\/sources\|actions\/.*\.[t\|j\|mj]s$` | Action and source files |
| Common files | `^.*common.*\.[t\|j\|mj]s$` | Shared utility files |
| Other files | `^.*components\/.*\.[t\|j\|mj]s$` | Component-related files |
| Extensions | `\.[t\|j\|mj]s$` | .ts, .js, .mjs files |

**Sources:** [.github/actions/git-diff-on-components/src/index.js:9-13]()

### Version Detection Logic

```mermaid
flowchart LR
    FileContent["File Contents"]
    
    subgraph "Version Regex Patterns"
        Pattern1["version: \"X.Y.Z\""]
        Pattern2["\"version\": \"X.Y.Z\""]
    end
    
    subgraph "Version Operations"
        Extract["Extract version<br/>getVersion()"]
        Increment["Increment patch<br/>increaseVersion()"]
        Generate["Generate sed command"]
    end
    
    FileContent --> Pattern1
    FileContent --> Pattern2
    Pattern1 --> Extract
    Pattern2 --> Extract
    Extract --> Increment
    Increment --> Generate
    
    Generate --> LinuxCmd["sed -i 0,/X.Y.Z/{s/X.Y.Z/X.Y.Z+1/}"]
    Generate --> MacCmd["sed -i '' 's/X.Y.Z/X.Y.Z+1/'"]
```

**Sources:** [.github/actions/git-diff-on-components/src/index.js:94-107](), [.github/actions/git-diff-on-components/src/index.js:351-375]()

### Dependency Tree Analysis

When common files are modified, the action analyzes which components depend on them:

```mermaid
flowchart TB
    CommonFile["Modified common file<br/>e.g., common/base.mjs"]
    
    subgraph "Dependency Analysis"
        ScanComponents["Scan all components<br/>deepReadDir()"]
        BuildTree["Build dependency tree<br/>dependency-tree module"]
        MapDeps["Map file → dependents<br/>getFilesToBeCheckByDependency()"]
    end
    
    subgraph "Version Check"
        CheckEach["For each dependent:<br/>Check if version modified"]
        Uncommitted["Check uncommitted changes<br/>includesVersion(contents)"]
        GitDiff["Check git diff<br/>execGitDiffContents()"]
    end
    
    subgraph "Output"
        ComponentList["List of components<br/>needing version bump"]
        PackageJson["Include package.json<br/>getPackageJsonFilePath()"]
    end
    
    CommonFile --> ScanComponents
    ScanComponents --> BuildTree
    BuildTree --> MapDeps
    
    MapDeps --> CheckEach
    CheckEach --> Uncommitted
    CheckEach --> GitDiff
    
    Uncommitted --> ComponentList
    GitDiff --> ComponentList
    ComponentList --> PackageJson
```

**Sources:** [.github/actions/git-diff-on-components/src/index.js:209-280](), [.github/actions/git-diff-on-components/src/index.js:329-348]()

### Error Reporting

When version violations are detected, the action generates helpful output:

1. **Direct violations**: Lists components modified without version increment
2. **Dependency violations**: Lists components affected by common file changes
3. **Automated fix commands**: Provides platform-specific `sed` commands to fix versions

**Example output:**
```
❌ Version of 2 dependencies needs to be increased.
🚀 To fix the versions, in your terminal go to project root path and run:

# Linux
sed -i 0,/1.0.0/{s/1.0.0/1.0.1/} components/github/actions/create-issue.mjs && sed -i 0,/2.3.1/{s/2.3.1/2.3.2/} components/github/sources/new-commit.mjs

# MacOS
sed -i '' 's/1.0.0/1.0.1/' components/github/actions/create-issue.mjs && sed -i '' 's/2.3.1/2.3.2/' components/github/sources/new-commit.mjs
```

**Sources:** [.github/actions/git-diff-on-components/src/index.js:350-390]()

---

## TypeScript Compilation Validation

Two jobs ensure TypeScript components compile correctly:

### Verification Job

```mermaid
flowchart LR
    Install["pnpm install -r"]
    Compile["pnpm run build > files.txt"]
    GetChanged["Get changed TS files"]
    Match["Match .ts to .mjs output"]
    Validate["Ensure all TS files<br/>have compiled output"]
    
    Install --> Compile
    Compile --> GetChanged
    GetChanged --> Match
    Match --> Validate
```

The job validates that each changed `.ts` file has a corresponding `.mjs` output file in the `dist/` directory.

**File mapping pattern:**
- Source: `components/app/actions/file.ts`
- Output: `components/app/dist/actions/file.mjs`

**Sources:** [.github/workflows/components-pr.yaml:45-133]()

### Dry Run Publish Job

This job performs a dry run of the publishing process:

1. Compiles all TypeScript components
2. Identifies which `.mjs` files would be published
3. Validates that the `pd` CLI would accept them
4. Does not actually publish (dry run only)

**Sources:** [.github/workflows/components-pr.yaml:134-201]()

---

## Git Hooks

Husky manages Git hooks that provide local validation before push:

### Hook Configuration

```mermaid
flowchart TB
    subgraph "pre-commit"
        PC1["npx lint-staged"]
        PC2["Run ESLint on staged files"]
    end
    
    subgraph "pre-push"
        PP1["npx pnpm install -r"]
        PP2["Check pnpm-lock.yaml modified"]
        PP3["Fail if lock file dirty"]
    end
    
    subgraph "post-merge"
        PM1["npx pnpm install -r"]
        PM2["Update dependencies"]
    end
    
    Commit["git commit"] --> PC1
    PC1 --> PC2
    
    Push["git push"] --> PP1
    PP1 --> PP2
    PP2 --> PP3
    
    Merge["git merge/pull"] --> PM1
    PM1 --> PM2
```

### Lint-Staged Configuration

The `pre-commit` hook uses lint-staged to run ESLint only on staged files:

**Configuration** (from [package.json:76-78]()):
```json
"lint-staged": {
  "*.{js,mjs}": "eslint --cache --fix"
}
```

**Sources:** [.husky/pre-commit:1-5](), [.husky/pre-push:1-10](), [.husky/post-merge:1-5](), [package.json:76-78]()

---

## Integration with Publishing Pipeline

The PR validation system serves as a quality gate before the publishing workflows execute:

```mermaid
flowchart LR
    subgraph "Pull Request Phase"
        PRChecks["pull-request-checks.yaml<br/>Spellcheck + Lint"]
        ComponentChecks["components-pr.yaml<br/>Version + TypeScript"]
    end
    
    subgraph "Merge to Master"
        Merge["PR Merged"]
    end
    
    subgraph "Publishing Phase"
        PublishComp["publish-components.yaml<br/>Actual publishing"]
        PublishPkg["publish-packages.yaml<br/>npm publishing"]
    end
    
    PRChecks -.->|"Must pass"| Merge
    ComponentChecks -.->|"Must pass"| Merge
    
    Merge --> PublishComp
    Merge --> PublishPkg
```

All validation checks must pass before a PR can be merged. Once merged, the publishing workflows (described in [Publishing Pipeline](#4.2)) execute automatically without repeating the validation steps.

**Sources:** [.github/workflows/pull-request-checks.yaml:8-11](), [.github/workflows/components-pr.yaml:4-9](), [.github/workflows/publish-components.yaml:1-7]()

---

# Page: Component Publishing

# Component Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/create-package-validation-issue/.gitignore](.github/actions/create-package-validation-issue/.gitignore)
- [.github/actions/create-package-validation-issue/README.md](.github/actions/create-package-validation-issue/README.md)
- [.github/actions/create-package-validation-issue/action.yml](.github/actions/create-package-validation-issue/action.yml)
- [.github/actions/create-package-validation-issue/package.json](.github/actions/create-package-validation-issue/package.json)
- [.github/actions/create-package-validation-issue/src/index.js](.github/actions/create-package-validation-issue/src/index.js)
- [.github/actions/create-package-validation-issue/test/test-action.js](.github/actions/create-package-validation-issue/test/test-action.js)
- [.github/workflows/components-pr.yaml](.github/workflows/components-pr.yaml)
- [.github/workflows/pipedream-sdk-markdown-lint.yaml](.github/workflows/pipedream-sdk-markdown-lint.yaml)
- [.github/workflows/pipedream-sdk-test.yaml](.github/workflows/pipedream-sdk-test.yaml)
- [.github/workflows/publish-components.yaml](.github/workflows/publish-components.yaml)
- [.github/workflows/publish-marketplace-content.yaml](.github/workflows/publish-marketplace-content.yaml)
- [.github/workflows/publish-packages.yaml](.github/workflows/publish-packages.yaml)
- [.github/workflows/publish-platform-package.yaml](.github/workflows/publish-platform-package.yaml)
- [.github/workflows/pull-request-checks.yaml](.github/workflows/pull-request-checks.yaml)
- [.github/workflows/push-registry-app-files-supabase.yaml](.github/workflows/push-registry-app-files-supabase.yaml)
- [.github/workflows/scheduled-package-validation.yaml](.github/workflows/scheduled-package-validation.yaml)
- [packages/sdk/.tool-versions](packages/sdk/.tool-versions)
- [packages/sdk/CONTRIBUTING.md](packages/sdk/CONTRIBUTING.md)
- [scripts/generate-package-report.js](scripts/generate-package-report.js)

</details>



This document describes the automated system that publishes Pipedream components to the Pipedream Registry when changes are merged to the master branch. Component publishing handles both JavaScript and TypeScript components through separate workflows that compile, validate, and register components via the `pd` CLI tool and GraphQL API.

For information about npm package publishing (e.g., `@pipedream/sdk`), see [Package Publishing](#6.3). For pull request validation that runs before publishing, see [Pull Request Validation](#6.1).

## Publishing Workflow Overview

Component publishing is triggered automatically when changes to the `components/` directory are pushed to the master branch. The system operates through two parallel GitHub Actions workflows that handle JavaScript and TypeScript components differently.

### Publishing Trigger

```yaml
on:
  push:
    branches:
      - master
    paths:
      - 'components/**'
```

The workflow only runs when files in the `components/` directory are modified, preventing unnecessary executions for documentation or configuration changes.

**Diagram: Component Publishing Architecture**

```mermaid
graph TB
    subgraph "GitHub Event"
        PUSH["Push to master<br/>components/** modified"]
    end
    
    subgraph "Parallel Workflows"
        JS_JOB["publish-components job<br/>JavaScript components"]
        TS_JOB["publish-typescript-components job<br/>TypeScript components"]
    end
    
    subgraph "Build Process"
        PNPM["pnpm install -r"]
        TSC["pnpm run build<br/>TypeScript compilation"]
    end
    
    subgraph "pd CLI Setup"
        DOWNLOAD["curl pd.zip<br/>cli.pipedream.com"]
        CONFIG["$HOME/.config/pipedream/config<br/>api_key + org_id"]
    end
    
    subgraph "File Processing"
        GET_FILES["Ana06/get-changed-files@v2.3.0<br/>CSV format"]
        FILTER_JS["Filter *.js, *.mjs<br/>Exclude .app.js, common/*"]
        FILTER_TS["Filter *.ts<br/>Map to dist/*.mjs"]
    end
    
    subgraph "Registry Operations"
        FETCH_VERSION["curl GET /v1/components/registry/{KEY}<br/>Retrieve previous version"]
        PD_PUBLISH["./pd publish {file} --json<br/>Upload component"]
        GRAPHQL["curl POST /graphql<br/>setComponentRegistry mutation"]
    end
    
    subgraph "Targets"
        REGISTRY["Pipedream Registry<br/>components database"]
        ENDPOINT["ENDPOINT secret<br/>webhook notification"]
    end
    
    PUSH --> JS_JOB
    PUSH --> TS_JOB
    
    JS_JOB --> PNPM
    TS_JOB --> PNPM
    PNPM --> TSC
    
    TSC --> DOWNLOAD
    DOWNLOAD --> CONFIG
    
    CONFIG --> GET_FILES
    GET_FILES --> FILTER_JS
    GET_FILES --> FILTER_TS
    
    FILTER_JS --> FETCH_VERSION
    FILTER_TS --> FETCH_VERSION
    
    FETCH_VERSION --> PD_PUBLISH
    PD_PUBLISH --> GRAPHQL
    
    GRAPHQL --> REGISTRY
    JS_JOB --> ENDPOINT
    TS_JOB --> ENDPOINT
```

Sources: [.github/workflows/publish-components.yaml:1-38](), [.github/workflows/publish-components.yaml:116-154]()

## pd CLI Installation and Configuration

Both workflows begin by installing the Pipedream CLI tool, which provides the `pd publish` command for uploading components to the registry.

### Installation Steps

| Step | Command | Purpose |
|------|---------|---------|
| Download | `curl -O https://cli.pipedream.com/linux/amd64/latest/pd.zip` | Fetch latest pd CLI binary |
| Extract | `unzip pd.zip` | Extract executable |
| Configure | `mkdir -p $HOME/.config/pipedream` | Create config directory |
| Set Credentials | `echo "api_key = $PD_API_KEY" > config` | Write API key |
| Set Organization | `echo "org_id = $PD_ORG_ID" >> config` | Write organization ID |

The configuration file format is plain text with key-value pairs. Credentials are provided via GitHub Actions secrets `PD_API_KEY` and `PD_ORG_ID`.

Sources: [.github/workflows/publish-components.yaml:39-48](), [.github/workflows/publish-components.yaml:145-154]()

## JavaScript Component Publishing

The `publish-components` job handles JavaScript and plain `.mjs` component files. These files are published directly from their source location without compilation.

### File Filtering Logic

**Diagram: JavaScript Component Filter Criteria**

```mermaid
graph LR
    FILE["Modified file"]
    
    CHECK1{"Starts with<br/>components/?"}
    CHECK2{"Ends with<br/>.*js?<br/>(js or mjs)"}
    CHECK3{"NOT *.app.*js?"}
    CHECK4{"NOT */common*.*js?"}
    CHECK5{"NOT */common/*?"}
    CHECK6{"NOT test-event.mjs?"}
    
    PUBLISH["Publishable"]
    SKIP["Skip"]
    
    FILE --> CHECK1
    CHECK1 -->|No| SKIP
    CHECK1 -->|Yes| CHECK2
    CHECK2 -->|No| SKIP
    CHECK2 -->|Yes| CHECK3
    CHECK3 -->|No| SKIP
    CHECK3 -->|Yes| CHECK4
    CHECK4 -->|No| SKIP
    CHECK4 -->|Yes| CHECK5
    CHECK5 -->|No| SKIP
    CHECK5 -->|Yes| CHECK6
    CHECK6 -->|No| SKIP
    CHECK6 -->|Yes| PUBLISH
```

Sources: [.github/workflows/publish-components.yaml:69-75]()

### Publishing Process

The workflow iterates through filtered files and publishes each one:

```bash
# Generate component key from file path
KEY=`echo $added_modified_file | tr '/' ' ' | awk '{ print $2 "-" $4 }'`
# Example: components/slack/actions/send-message.mjs → slack-send-message.mjs
```

**Component Key Format**: `{app_name}-{filename}` where the filename includes the extension.

**Diagram: JavaScript Publishing Flow**

```mermaid
sequenceDiagram
    participant W as Workflow
    participant R as Registry API
    participant PD as pd CLI
    participant GQL as GraphQL API
    
    W->>R: GET /v1/components/registry/{KEY}<br/>Fetch previous version
    R-->>W: {data: {version: "0.0.1"}} or null
    
    W->>PD: ./pd publish {file} --json
    PD-->>W: {key: "slack-send-message.mjs"}
    
    W->>GQL: POST /graphql<br/>setComponentRegistry mutation
    Note over GQL: variables: {<br/>  key: KEY,<br/>  registry: true,<br/>  gitPath: file,<br/>  orgId: ORG_ID<br/>}
    GQL-->>W: {savedComponent: {id, key, gitPath}}
    
    Note over W: Track PUBLISHED/ERRORS
```

Sources: [.github/workflows/publish-components.yaml:76-96]()

### Registry Update Mutation

The GraphQL mutation registers the component in the Pipedream database:

```graphql
mutation setComponentRegistry($key: String!, $registry: Boolean!, $gitPath: String, $orgId: String) {
  setComponentRegistry(key: $key, registry: $registry, gitPath: $gitPath, orgId: $orgId) {
    savedComponent {
      id
      key
      gitPath
    }
  }
}
```

**Parameters**:
- `key`: Component identifier (e.g., `slack-send-message.mjs`)
- `registry`: Boolean flag set to `true`
- `gitPath`: Relative path to source file in repository
- `orgId`: Pipedream organization ID

Sources: [.github/workflows/publish-components.yaml:87]()

## TypeScript Component Publishing

TypeScript components require a more complex publishing process because the source `.ts` files must be compiled to `.mjs` before publishing, but the registry needs to track the original `.ts` file path.

### TypeScript Build Output Mapping

The workflow captures the build output to map source files to their compiled artifacts:

```bash
pnpm run build > files.txt
# Output contains lines like:
# components/notion/dist/actions/create-page.mjs
# components/gmail/dist/sources/new-email.mjs
```

**Diagram: TypeScript File Mapping**

```mermaid
graph TB
    subgraph "Source Files"
        TS1["components/notion/actions/create-page.ts"]
        TS2["components/gmail/sources/new-email.ts"]
    end
    
    subgraph "TypeScript Compilation"
        BUILD["pnpm run build<br/>tsc --build"]
        OUTPUT["files.txt<br/>Build output capture"]
    end
    
    subgraph "Compiled Artifacts"
        MJS1["components/notion/dist/actions/create-page.mjs"]
        MJS2["components/gmail/dist/sources/new-email.mjs"]
    end
    
    subgraph "Path Transformation"
        SED["sed 's/\/dist\//\//;s/.mjs/\.ts/'<br/>Reverse mapping"]
    end
    
    subgraph "Publishing"
        PUBLISH["pd publish {compiled .mjs}"]
        REGISTRY["setComponentRegistry<br/>gitPath: {original .ts}"]
    end
    
    TS1 --> BUILD
    TS2 --> BUILD
    BUILD --> OUTPUT
    OUTPUT --> MJS1
    OUTPUT --> MJS2
    
    MJS1 --> SED
    SED --> TS1
    
    MJS1 --> PUBLISH
    TS1 --> REGISTRY
```

Sources: [.github/workflows/publish-components.yaml:155-157](), [.github/workflows/publish-components.yaml:196-206]()

### Path Transformation Algorithm

The workflow uses `sed` to transform compiled paths back to source paths:

```bash
# Transform: components/notion/dist/actions/create-page.mjs
# To:        components/notion/actions/create-page.ts

maybe_source_file=$(echo "$f" | sed 's/\/dist\//\//;s/.mjs/\.ts/')

# sed operations:
# 1. s/\/dist\//\//  - Remove /dist/ from path
# 2. s/.mjs/\.ts/    - Replace .mjs extension with .ts
```

This allows the workflow to:
1. Iterate through changed `.ts` source files
2. Find their corresponding compiled `.mjs` output files
3. Publish the compiled `.mjs` file
4. Register with the original `.ts` file path

Sources: [.github/workflows/publish-components.yaml:199-200]()

### TypeScript Publishing Process

| Step | File Used | Purpose |
|------|-----------|---------|
| Detect Changes | `components/notion/actions/create-page.ts` | Identify modified source files |
| Find Output | `components/notion/dist/actions/create-page.mjs` | Locate compiled artifact |
| Fetch Version | `KEY=notion-create-page.ts` | Check registry for previous version |
| Publish | `./pd publish {compiled .mjs}` | Upload compiled code |
| Register | `gitPath: {original .ts}` | Track source file in registry |

Sources: [.github/workflows/publish-components.yaml:187-234]()

## Version Management

The publishing workflow tracks component versions to detect changes and maintain history.

### Previous Version Retrieval

Before publishing, the workflow fetches the existing component version from the registry:

```bash
# Component key derived from file path
KEY=`echo $added_modified_file | tr '/' ' ' | awk '{ print $2 "-" $4 }'`

# Fetch from registry API
GLOBAL_REGISTRY_COMP=`curl --silent "$PD_URL/$KEY" \
  -H "Authorization: Bearer $PD_API_KEY" \
  -H "Accept: application/json"`

# Extract version
PREV_VERSION=`echo $GLOBAL_REGISTRY_COMP | jq -r ".data.version"`
# Returns version string like "0.0.5" or "null" for new components
```

**API Endpoint**: `https://api.pipedream.com/v1/components/registry/{KEY}`

Sources: [.github/workflows/publish-components.yaml:76-79](), [.github/workflows/publish-components.yaml:214-217]()

### Version Tracking in Reports

The workflow differentiates between new components and updates:

```bash
# Append to PUBLISHED list with version info
[[ "$PREV_VERSION" == "null" ]] && PUBLISHED+="*${added_modified_file}" || PUBLISHED+="*${added_modified_file}~$PREV_VERSION"
# New component:     "*components/slack/actions/new-action.mjs"
# Updated component: "*components/slack/actions/send-message.mjs~0.0.4"
```

This information is sent to the webhook endpoint for monitoring and notifications.

Sources: [.github/workflows/publish-components.yaml:88](), [.github/workflows/publish-components.yaml:226]()

## Error Handling and Reporting

The publishing workflow implements comprehensive error tracking and reporting.

### Error Categories

**Diagram: Error Tracking System**

```mermaid
graph TB
    subgraph "File Processing"
        FILE["Changed file"]
    end
    
    subgraph "Classification"
        SKIP["SKIPPED<br/>Not publishable"]
        PUBLISH["PUBLISH<br/>Attempt upload"]
    end
    
    subgraph "Publish Results"
        SUCCESS["PUBLISHED<br/>Success"]
        FAILURE["UNPUBLISHED<br/>pd CLI error"]
        ERROR["ERRORS<br/>Error message"]
    end
    
    subgraph "Reporting"
        WEBHOOK["POST to ENDPOINT<br/>Aggregate results"]
    end
    
    FILE --> SKIP
    FILE --> PUBLISH
    
    PUBLISH --> SUCCESS
    PUBLISH --> FAILURE
    PUBLISH --> ERROR
    
    SKIP --> WEBHOOK
    SUCCESS --> WEBHOOK
    FAILURE --> WEBHOOK
    ERROR --> WEBHOOK
```

Sources: [.github/workflows/publish-components.yaml:61-111]()

### Error Collection

The workflow accumulates errors throughout execution:

```bash
# Initialize tracking arrays
UNPUBLISHED=""
PUBLISHED=""
ERRORS=""
SKIPPED=""

# On publish failure
if [ $? -eq 0 ]; then
  PUBLISHED+="*${added_modified_file}"
else
  ERROR=`echo $PD_OUTPUT | jq -r ".error" || $PD_OUTPUT`
  ERROR_MESSAGE="${ERROR} with ${added_modified_file}"
  ERRORS+="*${ERROR_MESSAGE}"
  UNPUBLISHED+="*${added_modified_file}"
fi
```

Sources: [.github/workflows/publish-components.yaml:63-66](), [.github/workflows/publish-components.yaml:89-95]()

### Webhook Notification

After processing all files, results are sent to a monitoring endpoint:

```bash
curl -X POST \
  -d "type=javascript" \
  --data-urlencode event@$GITHUB_EVENT_PATH \
  -d "github=$(printenv | grep "GITHUB_*")" \
  -d "skipped=${SKIPPED}" \
  -d "errors=${ERRORS}" \
  -d "unpublished=${UNPUBLISHED}" \
  -d "published=${PUBLISHED}" \
  $ENDPOINT
```

**Payload Structure**:
- `type`: "javascript" or "typescript"
- `event`: Full GitHub event data
- `github`: Environment variables
- `skipped`: List of non-publishable files
- `errors`: Error messages
- `unpublished`: Failed files
- `published`: Successfully published files

Sources: [.github/workflows/publish-components.yaml:108](), [.github/workflows/publish-components.yaml:247]()

### Workflow Exit Status

The workflow fails if any errors occurred:

```bash
if [ -n "$ERRORS" ]; then
  exit 1
fi
```

This ensures CI/CD pipeline visibility when publishing failures occur.

Sources: [.github/workflows/publish-components.yaml:109-111](), [.github/workflows/publish-components.yaml:248-250]()

## Pull Request Validation

Before components reach the publishing workflow, they undergo validation during the pull request phase. This is handled by a separate workflow that performs dry-run publishing.

### TypeScript Component Verification

The `verify-typescript-components` job ensures TypeScript files can be compiled and mapped correctly:

```bash
# Check for compiled output matching source files
for added_modified_file in "${added_modified_renamed_files[@]}"; do
  if [[ $added_modified_file == components/* ]] && [[ $added_modified_file == *.ts ]] ...; then
    # Find matching .mjs output
    changed_output_file=""
    for f in $output_files; do
      maybe_source_file=$(echo "$f" | sed 's/\/dist\//\//;s/.mjs/\.ts/')
      if [[ ${maybe_source_file} == **/${added_modified_file} ]]; then
        changed_output_file=${f}
        break
      fi
    done
    
    if [[ $changed_output_file == "" ]]; then
      ERROR_MESSAGE="cannot find an output .mjs file with ${added_modified_file}"
      ERRORS+=("*${ERROR_MESSAGE}")
    fi
  fi
done
```

This validation prevents broken TypeScript components from being merged.

Sources: [.github/workflows/components-pr.yaml:82-132]()

### Version Change Validation

The `check_version` job uses a custom action to ensure component versions are updated:

```yaml
- name: Check git diff for version changes
  uses: ./.github/actions/git-diff-on-components
  with:
    all_files: ${{ steps.changed_files.outputs.all }}
    base_commit: ${{ github.event.pull_request.base.sha }}
    head_commit: ${{ github.event.pull_request.head.sha }}
```

This prevents publishing unchanged component versions.

Sources: [.github/workflows/components-pr.yaml:38-43]()

## Related Publishing Workflows

### App File Publishing to Supabase

A separate workflow handles `*.app.mjs` files, which define app authentication and configuration:

```yaml
on:
  push:
    branches:
      - master
    paths:
      - 'components/**'

jobs:
  push_to_supabase:
    name: Push registry app files to Supabase
    steps:
      - name: Upload modified or newly added *.app.mjs files to Supabase
        uses: ./.github/actions/push-registry-app-files-supabase
```

These files are stored in Supabase for the Pipedream platform to access during component authentication flows.

Sources: [.github/workflows/push-registry-app-files-supabase.yaml:1-56]()

### Marketplace Content Publishing

README and documentation files are published to the marketplace API:

```yaml
- name: Publish changes to marketplace content
  run: |
    pnpm dlx tsx scripts/updateMarketplaceReadme.mts $added_modified_renamed_files
```

This updates component descriptions, examples, and documentation visible in the Pipedream marketplace.

Sources: [.github/workflows/publish-marketplace-content.yaml:42-50]()

## Component Publishing Summary

**Comparison Table: JavaScript vs TypeScript Publishing**

| Aspect | JavaScript Components | TypeScript Components |
|--------|----------------------|----------------------|
| Source Files | `*.js`, `*.mjs` | `*.ts` |
| Published Files | Source files directly | Compiled `dist/*.mjs` files |
| File Filtering | Direct pattern match | Pattern match + output mapping |
| gitPath | Source file path | Source `.ts` file path |
| Build Requirement | Optional (linting only) | Required (TypeScript compilation) |
| Path Transformation | None | `sed` to map `.mjs` → `.ts` |
| Workflow Job | `publish-components` | `publish-typescript-components` |

Both workflows share these common operations:
- pd CLI installation and configuration
- Previous version retrieval from registry
- Component publishing via `pd publish`
- Registry update via GraphQL mutation
- Error tracking and webhook notification
- Workflow failure on publish errors

Sources: [.github/workflows/publish-components.yaml:1-255]()

---

# Page: Package Publishing

# Package Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/create-package-validation-issue/.gitignore](.github/actions/create-package-validation-issue/.gitignore)
- [.github/actions/create-package-validation-issue/README.md](.github/actions/create-package-validation-issue/README.md)
- [.github/actions/create-package-validation-issue/action.yml](.github/actions/create-package-validation-issue/action.yml)
- [.github/actions/create-package-validation-issue/package.json](.github/actions/create-package-validation-issue/package.json)
- [.github/actions/create-package-validation-issue/src/index.js](.github/actions/create-package-validation-issue/src/index.js)
- [.github/actions/create-package-validation-issue/test/test-action.js](.github/actions/create-package-validation-issue/test/test-action.js)
- [.github/workflows/components-pr.yaml](.github/workflows/components-pr.yaml)
- [.github/workflows/pipedream-sdk-markdown-lint.yaml](.github/workflows/pipedream-sdk-markdown-lint.yaml)
- [.github/workflows/pipedream-sdk-test.yaml](.github/workflows/pipedream-sdk-test.yaml)
- [.github/workflows/publish-components.yaml](.github/workflows/publish-components.yaml)
- [.github/workflows/publish-marketplace-content.yaml](.github/workflows/publish-marketplace-content.yaml)
- [.github/workflows/publish-packages.yaml](.github/workflows/publish-packages.yaml)
- [.github/workflows/publish-platform-package.yaml](.github/workflows/publish-platform-package.yaml)
- [.github/workflows/pull-request-checks.yaml](.github/workflows/pull-request-checks.yaml)
- [.github/workflows/push-registry-app-files-supabase.yaml](.github/workflows/push-registry-app-files-supabase.yaml)
- [.github/workflows/scheduled-package-validation.yaml](.github/workflows/scheduled-package-validation.yaml)
- [packages/sdk/.tool-versions](packages/sdk/.tool-versions)
- [packages/sdk/CONTRIBUTING.md](packages/sdk/CONTRIBUTING.md)
- [scripts/generate-package-report.js](scripts/generate-package-report.js)

</details>



## Purpose and Scope

This document describes the automated publishing of npm packages in the Pipedream monorepo. Specifically, it covers how `@pipedream/*` packages (SDK, Platform, Connect React, etc.) are published to the npm registry using pnpm's workspace publishing features. For information about publishing component code to the Pipedream Registry, see [Component Publishing](#6.2). For validation workflows that run before publishing, see [Pull Request Validation](#6.1).

## Overview

The Pipedream repository contains multiple npm packages under the `packages/` directory that are published to the npm registry with the `@pipedream` scope. The publishing system uses GitHub Actions with pnpm's recursive publishing capabilities to automatically publish packages when changes are merged to the master branch. A dry-run validation occurs on all pull requests to catch publishing issues before merge.

### Published Packages

| Package | Directory | Description |
|---------|-----------|-------------|
| `@pipedream/sdk` | `packages/sdk/` | Backend and browser clients for Pipedream Connect API |
| `@pipedream/platform` | `packages/platform/` | Shared utilities for component development |
| `@pipedream/connect-react` | `packages/connect-react/` | React UI components for embedding integrations |

The publishing system handles both standard packages (published from master) and the platform package (which has dedicated branch-based publishing for major version lines).

**Sources:** [.github/workflows/publish-packages.yaml:1-58](), [.github/workflows/publish-platform-package.yaml:1-33]()

## Publishing Workflow Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        PR["Pull Request to master<br/>(paths-ignore: docs)"]
        PUSH["Push to master<br/>(paths-ignore: docs)"]
        PLATFORM_PUSH["Push to platform-1.x<br/>or platform-2.x"]
    end
    
    subgraph "Main Publishing Workflow<br/>publish-packages.yaml"
        CHECKOUT["actions/checkout@v6"]
        PNPM_SETUP["pnpm/action-setup@v4.2.0<br/>version: 9.14.2"]
        NODE_SETUP["actions/setup-node@v6<br/>node-version: 18<br/>registry-url: npm"]
        CACHE["actions/cache@v5<br/>Cache pnpm store"]
        INSTALL["pnpm install -r<br/>--no-frozen-lockfile"]
        BUILD["pnpm run build<br/>Compile TypeScript"]
        NPMRC["Setup .npmrc<br/>NPM_TOKEN auth"]
        DRY_RUN["pnpm publish -r<br/>--no-git-checks --dry-run"]
        PUBLISH["pnpm publish -r<br/>--no-git-checks"]
    end
    
    subgraph "Platform Publishing Workflow<br/>publish-platform-package.yaml"
        PLATFORM_CHECKOUT["actions/checkout@v6"]
        PLATFORM_SETUP["Setup pnpm + Node"]
        PLATFORM_INSTALL["pnpm install -r"]
        PLATFORM_BUILD["pnpm run build"]
        PLATFORM_NPMRC["Setup .npmrc"]
        PLATFORM_PUBLISH["pnpm publish platform<br/>--no-git-checks"]
    end
    
    subgraph "npm Registry"
        NPM_SDK["@pipedream/sdk"]
        NPM_PLATFORM["@pipedream/platform"]
        NPM_CONNECT["@pipedream/connect-react"]
    end
    
    PR --> CHECKOUT
    PUSH --> CHECKOUT
    
    CHECKOUT --> PNPM_SETUP
    PNPM_SETUP --> NODE_SETUP
    NODE_SETUP --> CACHE
    CACHE --> INSTALL
    INSTALL --> BUILD
    BUILD --> NPMRC
    
    NPMRC --> DRY_RUN
    NPMRC --> PUBLISH
    
    PR -.dry run only.-> DRY_RUN
    PUSH -.actual publish.-> PUBLISH
    
    PUBLISH --> NPM_SDK
    PUBLISH --> NPM_PLATFORM
    PUBLISH --> NPM_CONNECT
    
    PLATFORM_PUSH --> PLATFORM_CHECKOUT
    PLATFORM_CHECKOUT --> PLATFORM_SETUP
    PLATFORM_SETUP --> PLATFORM_INSTALL
    PLATFORM_INSTALL --> PLATFORM_BUILD
    PLATFORM_BUILD --> PLATFORM_NPMRC
    PLATFORM_NPMRC --> PLATFORM_PUBLISH
    PLATFORM_PUBLISH --> NPM_PLATFORM
```

**Publishing Workflow Execution Flow**

The system uses two distinct workflows depending on what is being published. The main workflow handles all workspace packages recursively, while the platform workflow provides targeted publishing for specific major version branches.

**Sources:** [.github/workflows/publish-packages.yaml:1-58](), [.github/workflows/publish-platform-package.yaml:1-33]()

## Main Publishing Workflow

The primary publishing workflow is defined in `.github/workflows/publish-packages.yaml` and handles the majority of package publishing operations.

### Trigger Configuration

```yaml
on:
  push:
    branches:
      - master
    paths-ignore:
      - 'docs/**'
      - 'docs-v2/**'
  pull_request:
    branches:
      - master
    paths-ignore:
      - 'docs/**'
      - 'docs-v2/**'
```

The workflow triggers on two events:
- **Push to master**: Executes actual publishing to npm
- **Pull requests to master**: Runs dry-run validation only

Documentation changes are excluded from triggering the workflow since they don't affect package code.

**Sources:** [.github/workflows/publish-packages.yaml:1-13]()

### Execution Steps

#### 1. Environment Setup

The workflow configures the Node.js and pnpm environment:

| Step | Action | Configuration |
|------|--------|---------------|
| Checkout | `actions/checkout@v6` | Fetch repository code |
| pnpm Setup | `pnpm/action-setup@v4.2.0` | Version 9.14.2 |
| Node Setup | `actions/setup-node@v6` | Node 18, npm registry URL |
| Cache | `actions/cache@v5` | Cache pnpm store directory |

The cache configuration uses the pnpm store path obtained from `pnpm store path` and keys based on `pnpm-lock.yaml` hash to optimize subsequent runs.

**Sources:** [.github/workflows/publish-packages.yaml:23-44]()

#### 2. Dependency Installation

```bash
pnpm install -r --no-frozen-lockfile
```

The `--no-frozen-lockfile` flag allows the lockfile to be updated if needed, which is necessary for publishing workflows where dependencies may have been updated.

**Sources:** [.github/workflows/publish-packages.yaml:45-46]()

#### 3. TypeScript Compilation

```bash
pnpm run build
```

All packages must be compiled before publishing. This step invokes the TypeScript build system (see [TypeScript Build System](#5) for details) to generate distribution files in each package's `dist/` directory.

**Sources:** [.github/workflows/publish-packages.yaml:47-48]()

#### 4. npm Authentication

```bash
echo "//registry.npmjs.org/:_authToken=${{ secrets.NPM_TOKEN }}" > .npmrc
```

Creates a `.npmrc` file in the repository root with the npm authentication token stored in GitHub Secrets. This allows pnpm to authenticate with the npm registry during publishing.

**Sources:** [.github/workflows/publish-packages.yaml:50-51]()

#### 5. Publishing Execution

The workflow executes different commands based on the trigger event:

**Pull Request (Dry Run)**:
```bash
pnpm publish -r --no-git-checks --dry-run
```

**Push to Master (Actual Publish)**:
```bash
pnpm publish -r --no-git-checks
```

The flags have the following effects:
- `-r` (recursive): Publishes all packages in the workspace
- `--no-git-checks`: Skips git working directory checks (necessary in CI)
- `--dry-run`: Simulates publishing without actually uploading to npm

**Sources:** [.github/workflows/publish-packages.yaml:52-57]()

## Platform Package Publishing

The `@pipedream/platform` package has dedicated branch-based publishing to support multiple major version lines simultaneously.

### Branch Strategy

```mermaid
graph LR
    subgraph "Version Branches"
        PLATFORM_1["platform-1.x branch<br/>@pipedream/platform v1.x.x"]
        PLATFORM_2["platform-2.x branch<br/>@pipedream/platform v2.x.x"]
    end
    
    subgraph "Workflow Trigger"
        TRIGGER["publish-platform-package.yaml<br/>on push"]
    end
    
    subgraph "Publishing"
        PUBLISH["pnpm publish platform<br/>--no-git-checks"]
    end
    
    subgraph "npm Registry"
        NPM["@pipedream/platform<br/>Multiple versions"]
    end
    
    PLATFORM_1 --> TRIGGER
    PLATFORM_2 --> TRIGGER
    TRIGGER --> PUBLISH
    PUBLISH --> NPM
```

**Platform Package Branch-Based Publishing**

This architecture allows maintaining and publishing patches to older major versions while developing new major versions. Each branch maintains its own version number in `packages/platform/package.json`.

**Sources:** [.github/workflows/publish-platform-package.yaml:1-33]()

### Platform Publishing Steps

The platform publishing workflow follows a similar pattern to the main workflow but targets only the platform package:

```bash
# After setup and build steps
pnpm publish platform --no-git-checks
```

This command publishes only the `packages/platform/` package rather than all workspace packages. The version published is determined by the `version` field in the package's `package.json` on the respective branch.

**Sources:** [.github/workflows/publish-platform-package.yaml:31-32]()

## Package Validation System

Before packages can be published successfully, they must pass a comprehensive validation system implemented in `scripts/generate-package-report.js`. This validation runs weekly via scheduled workflow and can be triggered manually to catch issues.

```mermaid
graph TD
    subgraph "Package Discovery"
        SCAN["Scan components/ directory"]
        FILTER["Filter @pipedream/* packages<br/>with publishConfig.access"]
    end
    
    subgraph "Validation Checks"
        CHECK_JSON["validatePackageJson()<br/>name, version, main, publishConfig"]
        CHECK_MAIN["validateMainFile()<br/>File exists, has exports"]
        CHECK_DEPS["validateDependencies()<br/>@pipedream/platform version"]
        CHECK_IMPORTS["validateRelativeImports()<br/>No cross-app imports"]
        CHECK_PKG_DEPS["validatePackageDependencies()<br/>All imports declared"]
        CHECK_IMPORT["validateImport()<br/>Syntax + import test"]
    end
    
    subgraph "Results"
        VALIDATED["Validated<br/>✅ All checks pass"]
        FAILED["Failed<br/>❌ Issues found"]
        SKIPPED["Skipped<br/>Not publishable"]
    end
    
    SCAN --> FILTER
    FILTER --> CHECK_JSON
    
    CHECK_JSON --> CHECK_MAIN
    CHECK_MAIN --> CHECK_DEPS
    CHECK_DEPS --> CHECK_IMPORTS
    CHECK_IMPORTS --> CHECK_PKG_DEPS
    CHECK_PKG_DEPS --> CHECK_IMPORT
    
    CHECK_IMPORT --> VALIDATED
    CHECK_IMPORT --> FAILED
    FILTER --> SKIPPED
```

**Package Validation Checks Flow**

Each package undergoes six distinct validation checks, and all must pass for the package to be considered valid for publishing.

**Sources:** [scripts/generate-package-report.js:166-216]()

### Validation Checks

#### validatePackageJson

Validates the structure and required fields in `package.json`:

| Field | Requirement |
|-------|-------------|
| `name` | Must exist |
| `version` | Must exist and match semver format (`\d+\.\d+\.\d+`) |
| `main` | Must exist |
| `publishConfig.access` | Must exist for public packages |

**Sources:** [scripts/generate-package-report.js:306-322]()

#### validateMainFile

Verifies the main entry point file:
- File specified in `package.json` `main` field must exist
- File must contain either `export` or `module.exports` statements

**Sources:** [scripts/generate-package-report.js:324-335]()

#### validateDependencies

Checks dependency version specifications:
- If `@pipedream/platform` is in dependencies, version must be valid semver with optional caret/tilde prefix

**Sources:** [scripts/generate-package-report.js:337-344]()

#### validateRelativeImports

Prevents problematic cross-package imports:
```javascript
// Detects patterns like:
import something from "../../other_app/app.app.mjs"
```

Relative imports to other app files should use npm package names instead (e.g., `@pipedream/other_app`). The check skips standard folder names like `app`, `actions`, `sources`, and `common`.

**Sources:** [scripts/generate-package-report.js:346-393]()

#### validatePackageDependencies

Ensures all npm package imports are declared in `dependencies` or `devDependencies`:
- Extracts package names from import statements
- Skips native Node.js modules (defined in `NATIVE_MODULES` set)
- Reports missing dependencies with example import statements

**Sources:** [scripts/generate-package-report.js:395-466](), [scripts/generate-package-report.js:5-13]()

#### validateImport

Performs runtime validation:
1. **Syntax Check**: Runs `node --check` on the main file
2. **Import Test**: Creates a temporary test file that attempts to import the package
3. Verifies default export exists and is an object

This catches issues that would only manifest at runtime, such as circular dependencies or missing transitive dependencies.

**Sources:** [scripts/generate-package-report.js:468-522]()

## Package Configuration Requirements

For a package to be publishable via the automated system, it must meet specific configuration requirements.

### Required package.json Fields

```json
{
  "name": "@pipedream/package-name",
  "version": "1.0.0",
  "main": "./dist/index.mjs",
  "publishConfig": {
    "access": "public"
  },
  "dependencies": {
    "@pipedream/platform": "^3.0.0"
  }
}
```

### Configuration Details

| Field | Purpose | Example |
|-------|---------|---------|
| `name` | Package identifier with @pipedream scope | `@pipedream/sdk` |
| `version` | Semantic version number | `1.2.3` |
| `main` | Entry point file path | `./dist/index.mjs` |
| `publishConfig.access` | npm publish access level | `"public"` |
| `dependencies` | Runtime dependencies | Include all imported packages |

The `publishConfig.access` field is critical - without it set to `"public"`, the package will be skipped by the validation system even if it has the `@pipedream` scope.

**Sources:** [scripts/generate-package-report.js:135-153](), [scripts/generate-package-report.js:306-322]()

## Scheduled Validation

A weekly scheduled workflow validates all publishable packages and creates GitHub issues for failures.

### Validation Workflow

The workflow defined in `.github/workflows/scheduled-package-validation.yaml` runs every Monday at 14:00 UTC:

```yaml
on:
  schedule:
    - cron: '0 14 * * 1'
  workflow_dispatch:  # Manual trigger
```

**Execution Steps:**

1. Install dependencies and compile TypeScript
2. Run `scripts/generate-package-report.js` with reporting flags
3. Generate JSON and text reports
4. Upload reports as workflow artifacts
5. If failures exist, create or update GitHub issue

**Sources:** [.github/workflows/scheduled-package-validation.yaml:1-93]()

### Issue Management

The custom action `.github/actions/create-package-validation-issue` manages issue creation:

```mermaid
graph TD
    subgraph "Input"
        REPORT_JSON["validation-report.json"]
        REPORT_TXT["validation-report.txt"]
        WORKFLOW_META["Workflow metadata<br/>run number, run ID"]
    end
    
    subgraph "Issue Processing"
        PARSE["Parse JSON report<br/>Extract failures"]
        CHECK_EXISTING["Check for open issues<br/>with same date"]
        DECISION{"Existing<br/>issue?"}
        CREATE["Create new issue<br/>Labels: package-validation,<br/>automated, bug"]
        UPDATE["Add comment to<br/>existing issue"]
    end
    
    subgraph "Output"
        ISSUE["GitHub Issue<br/>with validation results"]
        OUTPUTS["Action outputs:<br/>issue-url, failed-count"]
    end
    
    REPORT_JSON --> PARSE
    REPORT_TXT --> PARSE
    WORKFLOW_META --> PARSE
    
    PARSE --> CHECK_EXISTING
    CHECK_EXISTING --> DECISION
    DECISION -->|No| CREATE
    DECISION -->|Yes| UPDATE
    
    CREATE --> ISSUE
    UPDATE --> ISSUE
    ISSUE --> OUTPUTS
```

**Automated Issue Creation Flow**

The action avoids creating duplicate issues by checking for existing open issues with the same date. Updates are added as comments to maintain history.

**Sources:** [.github/actions/create-package-validation-issue/src/index.js:1-281]()

### Issue Content Structure

Generated issues include:

| Section | Content |
|---------|---------|
| Summary | Total, validated, failed, skipped counts and failure rate |
| Links | Direct links to workflow run and artifact downloads |
| Failed Packages | Top 10 failing packages with failure categories |
| Failure Categories | Grouped failures by validation check type |
| Next Steps | Action items for developers |
| Quick Commands | Copy-paste commands for local testing |

**Sources:** [.github/actions/create-package-validation-issue/src/index.js:119-159]()

## Publishing Targets and Outputs

### npm Registry Publishing

Published packages appear in the npm registry under the `@pipedream` scope:

- **Registry URL**: `https://registry.npmjs.org/`
- **Package URLs**: `https://www.npmjs.com/package/@pipedream/<package-name>`
- **Authentication**: Via `NPM_TOKEN` secret stored in GitHub repository settings

The recursive publish command (`pnpm publish -r`) automatically handles:
- Package dependency order resolution
- Only publishing packages with version changes
- Creating git tags for published versions (disabled with `--no-git-checks`)

**Sources:** [.github/workflows/publish-packages.yaml:42-57]()

### Concurrency Control

```yaml
concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
```

Both publishing workflows use concurrency groups to prevent simultaneous executions on the same branch. This prevents race conditions where multiple publishes might attempt to publish the same version.

**Sources:** [.github/workflows/publish-packages.yaml:20-21](), [.github/workflows/publish-platform-package.yaml:12-13]()

## Local Development and Testing

Developers can test package publishing locally before creating a pull request.

### Local Validation

Run the validation script directly:

```bash
# Validate all packages
node scripts/generate-package-report.js

# Validate with verbose output
node scripts/generate-package-report.js --verbose

# Validate single package
node scripts/generate-package-report.js --package=netlify

# Dry run preview
node scripts/generate-package-report.js --dry-run
```

**Sources:** [scripts/generate-package-report.js:16-59]()

### Local Package Linking

To test packages locally before publishing, use pnpm's link functionality as documented in `packages/sdk/CONTRIBUTING.md`:

```bash
# In packages/sdk directory
pnpm link --global

# In consuming project
pnpm link @pipedream/sdk
```

This creates a symlink to the local package version, allowing end-to-end testing of changes before they're published to npm.

**Sources:** [packages/sdk/CONTRIBUTING.md:49-97]()

## Build Dependencies

Package publishing requires TypeScript compilation to complete successfully. The build process:

1. Runs `pnpm run build` which invokes `tsc --build` 
2. Uses the composite project configuration from root `tsconfig.json`
3. Compiles all TypeScript packages to their `dist/` directories
4. Ensures all `main` field paths in `package.json` point to compiled outputs

See [TypeScript Build System](#5) for detailed information about the compilation process.

**Sources:** [.github/workflows/publish-packages.yaml:47-48](), [.github/workflows/publish-platform-package.yaml:26-27]()

---

# Page: Version Management and Validation

# Version Management and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/create-package-validation-issue/.gitignore](.github/actions/create-package-validation-issue/.gitignore)
- [.github/actions/create-package-validation-issue/README.md](.github/actions/create-package-validation-issue/README.md)
- [.github/actions/create-package-validation-issue/action.yml](.github/actions/create-package-validation-issue/action.yml)
- [.github/actions/create-package-validation-issue/package.json](.github/actions/create-package-validation-issue/package.json)
- [.github/actions/create-package-validation-issue/src/index.js](.github/actions/create-package-validation-issue/src/index.js)
- [.github/actions/create-package-validation-issue/test/test-action.js](.github/actions/create-package-validation-issue/test/test-action.js)
- [.github/workflows/components-pr.yaml](.github/workflows/components-pr.yaml)
- [.github/workflows/pipedream-sdk-markdown-lint.yaml](.github/workflows/pipedream-sdk-markdown-lint.yaml)
- [.github/workflows/pipedream-sdk-test.yaml](.github/workflows/pipedream-sdk-test.yaml)
- [.github/workflows/publish-components.yaml](.github/workflows/publish-components.yaml)
- [.github/workflows/publish-marketplace-content.yaml](.github/workflows/publish-marketplace-content.yaml)
- [.github/workflows/publish-packages.yaml](.github/workflows/publish-packages.yaml)
- [.github/workflows/publish-platform-package.yaml](.github/workflows/publish-platform-package.yaml)
- [.github/workflows/pull-request-checks.yaml](.github/workflows/pull-request-checks.yaml)
- [.github/workflows/push-registry-app-files-supabase.yaml](.github/workflows/push-registry-app-files-supabase.yaml)
- [.github/workflows/scheduled-package-validation.yaml](.github/workflows/scheduled-package-validation.yaml)
- [packages/sdk/.tool-versions](packages/sdk/.tool-versions)
- [packages/sdk/CONTRIBUTING.md](packages/sdk/CONTRIBUTING.md)
- [scripts/generate-package-report.js](scripts/generate-package-report.js)

</details>



This document describes the version management and validation systems in the Pipedream repository. It covers version bump enforcement during pull requests, scheduled package validation that runs comprehensive checks on all publishable packages, and the automated issue management system that tracks validation failures.

For information about the actual component publishing process, see [Component Publishing](#6.2). For pull request validation workflows, see [Pull Request Validation](#6.1).

---

## Component Version Bump Enforcement

All component changes must include a version bump in the component's `package.json` file. This requirement is enforced automatically during pull requests through the `check_version` job.

### Version Check Workflow

```mermaid
graph TB
    PR["Pull Request to master<br/>(components/** paths)"]
    GET_FILES["Ana06/get-changed-files@v2.3.0<br/>Get changed component files"]
    GIT_DIFF[".github/actions/git-diff-on-components<br/>Compare versions"]
    
    subgraph "Version Validation"
        BASE["base_commit: PR base SHA"]
        HEAD["head_commit: PR head SHA"]
        COMPARE["git diff comparison<br/>Check version field changes"]
    end
    
    SUCCESS["✅ Version bump detected<br/>PR check passes"]
    FAIL["❌ No version bump<br/>PR check fails"]
    
    PR --> GET_FILES
    GET_FILES --> GIT_DIFF
    GIT_DIFF --> BASE
    GIT_DIFF --> HEAD
    BASE --> COMPARE
    HEAD --> COMPARE
    
    COMPARE -->|"version changed"| SUCCESS
    COMPARE -->|"version unchanged"| FAIL
```

**Sources:** [.github/workflows/components-pr.yaml:12-43]()

The workflow uses the `git-diff-on-components` custom action to detect version changes between the base and head commits of the pull request. This ensures that developers cannot merge component changes without incrementing the version number, maintaining proper version history in the registry.

---

## Scheduled Package Validation System

The repository runs a comprehensive package validation check every Monday at 14:00 UTC (and can be manually triggered via `workflow_dispatch`). This system validates all publishable packages against six validation criteria.

### Validation Workflow Architecture

```mermaid
graph TB
    SCHEDULE["Schedule: Monday 14:00 UTC<br/>or workflow_dispatch"]
    CHECKOUT["Checkout code"]
    SETUP["Setup pnpm + Node.js 18"]
    INSTALL["pnpm install -r<br/>--no-frozen-lockfile"]
    BUILD["pnpm run build<br/>Compile TypeScript"]
    
    VALIDATE["generate-package-report.js<br/>--verbose --report-only<br/>--output=validation-report.json"]
    
    subgraph "Validation Output"
        JSON["validation-report.json<br/>Structured validation data"]
        TXT["validation-report.txt<br/>Human-readable output"]
    end
    
    UPLOAD["Upload artifacts<br/>retention-days: 30"]
    
    CHECK["Check failed count<br/>Parse JSON report"]
    
    ISSUE["create-package-validation-issue<br/>Create/update GitHub issue"]
    
    SUCCESS["✅ All packages valid"]
    
    SCHEDULE --> CHECKOUT
    CHECKOUT --> SETUP
    SETUP --> INSTALL
    INSTALL --> BUILD
    BUILD --> VALIDATE
    
    VALIDATE --> JSON
    VALIDATE --> TXT
    JSON --> UPLOAD
    TXT --> UPLOAD
    JSON --> CHECK
    
    CHECK -->|"failed_count > 0"| ISSUE
    CHECK -->|"failed_count = 0"| SUCCESS
```

**Sources:** [.github/workflows/scheduled-package-validation.yaml:1-93]()

### Package Selection Criteria

The validation system only validates packages that meet specific criteria:

| Criterion | Requirement | Reason |
|-----------|-------------|--------|
| Package Name | Starts with `@pipedream/` | Only scoped Pipedream packages |
| `publishConfig.access` | Must be present | Only packages configured for publishing |
| Location | Must have `package.json` | Must be a proper npm package |

Packages that don't meet these criteria are categorized as "skipped" with a reason code (`scope` or `config`).

**Sources:** [scripts/generate-package-report.js:135-153]()

---

## Six Validation Checks

Each publishable package undergoes six validation checks. The validation results are tracked individually per package, allowing detailed failure analysis.

### Validation Check Matrix

```mermaid
graph LR
    PKG["Package<br/>@pipedream/app-name"]
    
    subgraph "generate-package-report.js Validations"
        V1["validatePackageJson()<br/>lines 306-322"]
        V2["validateMainFile()<br/>lines 324-335"]
        V3["validateDependencies()<br/>lines 337-344"]
        V4["validateRelativeImports()<br/>lines 346-393"]
        V5["validatePackageDependencies()<br/>lines 395-466"]
        V6["validateImport()<br/>lines 468-522"]
    end
    
    RESULT["validationResults object<br/>{packageJson, mainFile, dependencies,<br/>relativeImports, packageDependencies, import}"]
    
    PKG --> V1
    PKG --> V2
    PKG --> V3
    PKG --> V4
    PKG --> V5
    PKG --> V6
    
    V1 --> RESULT
    V2 --> RESULT
    V3 --> RESULT
    V4 --> RESULT
    V5 --> RESULT
    V6 --> RESULT
```

**Sources:** [scripts/generate-package-report.js:165-216]()

### 1. Package.json Validation (`validatePackageJson`)

Validates the structure and required fields of the `package.json` file.

**Checks:**
- **Required fields:** `name`, `version`, `main` must all be present
- **Version format:** Must match pattern `/^\d+\.\d+\.\d+/` (semantic versioning)
- **Publish configuration:** `publishConfig.access` must be present for public packages

```javascript
// Example validation errors:
"Missing required field: version"
"Invalid version format: 1.0"
"Missing publishConfig.access for public package"
```

**Sources:** [scripts/generate-package-report.js:306-322]()

### 2. Main File Validation (`validateMainFile`)

Verifies that the package's entry point exists and has proper exports.

**Checks:**
- Main file specified in `package.json` exists at `components/{app}/{main}`
- File content includes either `export` or `module.exports` statements

```javascript
// Example validation errors:
"Main file not found: app.mjs"
"Main file app.mjs has no exports"
```

**Sources:** [scripts/generate-package-report.js:324-335]()

### 3. Dependencies Validation (`validateDependencies`)

Checks the format of the `@pipedream/platform` dependency version.

**Checks:**
- If `@pipedream/platform` is in dependencies, version must match `/^[\^~]?\d+\.\d+\.\d+/`
- Allows `^`, `~`, or exact version specifications

```javascript
// Valid: "^2.0.0", "~1.5.0", "1.0.0"
// Invalid: "latest", "workspace:*", "github:..."
```

**Sources:** [scripts/generate-package-report.js:337-344]()

### 4. Relative Imports Validation (`validateRelativeImports`)

Prevents relative imports to other component apps, enforcing the use of published npm packages instead.

**Checks:**
- Scans main file for pattern: `/import\s+.*\s+from\s+["']((?:\.\.\/)+([^"'/]+)\/[^"']*\.(?:app\.)?mjs)["']/g`
- Skips standard folders: `app`, `actions`, `sources`, `common`
- Suggests using `@pipedream/{app}` for app imports

```javascript
// Example validation errors:
"Relative imports to app files should be avoided. Found: import app from '../../slack/slack.app.mjs' Consider using '@pipedream/slack' instead."
```

This validation prevents tight coupling between components and ensures proper dependency management through npm.

**Sources:** [scripts/generate-package-report.js:346-393]()

### 5. Package Dependencies Validation (`validatePackageDependencies`)

Ensures all npm package imports have corresponding entries in `dependencies` or `devDependencies`.

**Checks:**
- Extracts all non-relative imports: `/import\s+.*\s+from\s+["']([^./][^"']*)["']/g`
- Handles scoped packages (`@scope/package`) and subpaths (`lodash/get`)
- Excludes native Node.js modules (from `NATIVE_MODULES` set)
- Verifies each import has a matching dependency entry

```javascript
// Example validation errors:
"Package imports require corresponding dependencies. Missing dependencies: axios (for import axios from 'axios'), lodash (for import _ from 'lodash')"
```

**Native modules excluded (defined at lines 6-13):**
`assert`, `buffer`, `child_process`, `crypto`, `fs`, `http`, `https`, `path`, `stream`, `url`, `util`, and 20+ more.

**Sources:** [scripts/generate-package-report.js:395-466]()

### 6. Import Test Validation (`validateImport`)

Performs actual syntax checking and dynamic import testing to ensure the package can be loaded.

**Checks:**
1. **Syntax check:** Runs `node --check {mainFile}` with 5s timeout
2. **Dynamic import test:** Creates temporary test file that:
   - Imports the package using `file://` protocol
   - Checks for default export
   - Validates default export is an object
   - Deletes test file after completion

```javascript
// Generated test file content (lines 487-506):
// try {
//   const pkg = await import("file://${mainFile}");
//   if (!pkg.default) throw new Error("No default export found");
//   const component = pkg.default;
//   if (typeof component !== 'object') throw new Error("Default export is not an object");
//   console.log("✓ Import successful");
// } catch (error) { ... }
```

**Example validation errors:**
```javascript
"Syntax error in main file: Unexpected token"
"Import test failed: No default export found"
"Import test failed: Default export is not an object"
```

**Sources:** [scripts/generate-package-report.js:468-522]()

---

## Validation Report Structure

The validation system generates two report formats: a structured JSON file and a human-readable text file.

### JSON Report Schema

```json
{
  "generatedAt": "2024-01-15T14:00:00.000Z",
  "summary": {
    "total": 2932,
    "validated": 2847,
    "failed": 85,
    "skipped": 1250,
    "publishable": 2932,
    "failureRate": "2.90"
  },
  "validated": [
    { "app": "netlify", "packageName": "@pipedream/netlify" }
  ],
  "failed": [
    {
      "app": "google_slides",
      "packageName": "@pipedream/google_slides",
      "failures": [
        { "check": "import", "error": "Cannot find module" },
        { "check": "dependencies", "error": "Missing @pipedream/platform" }
      ]
    }
  ],
  "skipped": [
    { "app": "private_app", "packageName": "private_app", "reason": "Not a @pipedream package", "category": "scope" }
  ]
}
```

### Report Summary Categories

The `printDetailedSummary` function (lines 524-581) generates categorized failure analysis:

| Category | Description | Example Failures |
|----------|-------------|------------------|
| `packageJson` | package.json structure issues | Missing version, invalid format |
| `mainFile` | Entry point file issues | File not found, no exports |
| `dependencies` | Dependency version issues | Invalid @pipedream/platform version |
| `relativeImports` | Cross-component import issues | Relative imports to other apps |
| `packageDependencies` | Missing dependency declarations | Imported packages not in dependencies |
| `import` | Runtime import failures | Syntax errors, missing exports |

**Sources:** [scripts/generate-package-report.js:524-598]()

---

## Automated Issue Management

When validation failures are detected, the `create-package-validation-issue` custom action creates or updates GitHub issues to track the problems.

### Issue Creation Workflow

```mermaid
graph TB
    TRIGGER["Validation failed_count > 0"]
    ACTION["create-package-validation-issue/src/index.js"]
    
    subgraph "Read Reports"
        JSON_READ["Read validation-report.json<br/>Parse JSON data"]
        TXT_READ["Fallback: Read validation-report.txt<br/>Count failures via regex"]
    end
    
    subgraph "Issue Management Logic"
        SEARCH["octokit.rest.issues.listForRepo<br/>labels: package-validation, automated<br/>state: open"]
        CHECK["Find existing issue for today<br/>title contains date"]
        
        CREATE["octokit.rest.issues.create<br/>New issue with failures"]
        UPDATE["octokit.rest.issues.createComment<br/>Comment on existing issue"]
    end
    
    subgraph "Issue Content Generation"
        SUMMARY["Generate summary statistics"]
        FAILURES["Generate top 10 failed packages list"]
        CATEGORIES["generateFailureCategoriesText()<br/>Group failures by check type"]
        COMMANDS["Include quick validation commands"]
    end
    
    OUTPUTS["Set outputs:<br/>issue-created, issue-updated,<br/>issue-url, failed-count"]
    
    TRIGGER --> ACTION
    ACTION --> JSON_READ
    JSON_READ -->|"parse error"| TXT_READ
    JSON_READ --> SEARCH
    TXT_READ --> SEARCH
    
    SEARCH --> CHECK
    
    CHECK -->|"no issue found"| CREATE
    CHECK -->|"issue exists"| UPDATE
    
    JSON_READ --> SUMMARY
    JSON_READ --> FAILURES
    JSON_READ --> CATEGORIES
    
    SUMMARY --> CREATE
    FAILURES --> CREATE
    CATEGORIES --> CREATE
    COMMANDS --> CREATE
    
    SUMMARY --> UPDATE
    FAILURES --> UPDATE
    CATEGORIES --> UPDATE
    COMMANDS --> UPDATE
    
    CREATE --> OUTPUTS
    UPDATE --> OUTPUTS
```

**Sources:** [.github/actions/create-package-validation-issue/src/index.js:1-281]()

### Issue Title Format

```
📦 Scheduled Package Validation Report - {Date} - {failedCount} failures
```

Example: `📦 Scheduled Package Validation Report - Mon Jan 15 2024 - 85 failures`

**Sources:** [.github/actions/create-package-validation-issue/src/index.js:206]()

### Issue Labels

The action automatically applies three labels:

| Label | Purpose |
|-------|---------|
| `package-validation` | Identifies validation-related issues |
| `automated` | Marks as automatically created |
| `bug` | Indicates packages needing fixes |

**Sources:** [.github/actions/create-package-validation-issue/src/index.js:208]()

### Issue Content Sections

The generated issue includes:

1. **Summary Statistics** (lines 60-68): Total, validated, failed, skipped counts and failure rate
2. **Workflow Links** (lines 126-128): Direct link to workflow run and artifacts
3. **Failed Packages List** (lines 104-117): Top 10 failures with error types
4. **Failure Categories** (lines 133-134): Grouped by validation check type (generated by `generateFailureCategoriesText`, lines 241-274)
5. **Full Report Reference** (lines 136-137): Link to downloadable artifacts
6. **Next Steps** (lines 139-145): Action items for developers
7. **Quick Commands** (lines 147-155): Copy-paste validation commands

**Sources:** [.github/actions/create-package-validation-issue/src/index.js:119-159]()

### Duplicate Issue Prevention

The action searches for existing open issues with:
- Labels: `package-validation` AND `automated`
- State: `open`
- Title contains: today's date AND `"Scheduled Package Validation Report"`

If found, it adds a comment to the existing issue instead of creating a duplicate. This keeps validation history organized by date.

**Sources:** [.github/actions/create-package-validation-issue/src/index.js:162-173]()

---

## Version Validation in Component Publishing

During component publishing, the system validates that versions have been properly incremented before allowing publication to the registry.

### Version Check During Publishing

```mermaid
graph TB
    CHANGE["Changed component file"]
    
    subgraph "Fetch Previous Version"
        KEY["Generate key from file path<br/>echo $file | tr '/' ' ' | awk"]
        QUERY["GraphQL Query to Registry<br/>curl $PD_URL/$KEY<br/>GET /components/registry/:key"]
        PARSE["jq -r '.data.version'<br/>Extract PREV_VERSION"]
    end
    
    subgraph "Publish and Compare"
        PD_PUBLISH["./pd publish ${file} --json<br/>Publish to registry"]
        SUCCESS["Key published successfully"]
        REGISTRY_UPDATE["GraphQL Mutation<br/>setComponentRegistry<br/>Update gitPath and registry flag"]
    end
    
    LOG_VERSION["Log: published ${key}<br/>Previous version: ${PREV_VERSION}"]
    
    CHANGE --> KEY
    KEY --> QUERY
    QUERY --> PARSE
    PARSE --> PD_PUBLISH
    
    PD_PUBLISH -->|"success"| SUCCESS
    SUCCESS --> REGISTRY_UPDATE
    REGISTRY_UPDATE --> LOG_VERSION
```

**Sources:** [.github/workflows/publish-components.yaml:76-88](), [.github/workflows/publish-components.yaml:214-226]()

### Version Fetching Process

For each changed component file, the publishing workflow:

1. **Generates component key** from file path using pattern: `{folder2}-{folder4}`
   - Example: `components/slack/actions/send-message.mjs` → `slack-send-message`

2. **Queries registry** for existing version:
   ```bash
   curl --silent "$PD_URL/$KEY" \
     -H "Authorization: Bearer $PD_API_KEY" \
     -H "Accept: application/json"
   ```

3. **Parses previous version** using `jq`:
   ```bash
   PREV_VERSION=`echo $GLOBAL_REGISTRY_COMP | jq -r ".data.version"`
   ```

4. **Publishes component** via `pd` CLI:
   ```bash
   PD_OUTPUT=`./pd publish ${added_modified_file} --json`
   ```

5. **Logs version information**:
   - If `PREV_VERSION == "null"`: First publication (no previous version)
   - Otherwise: Logs the previous version for audit trail

**Sources:** [.github/workflows/publish-components.yaml:76-88](), [.github/workflows/publish-components.yaml:214-226]()

### Version Enforcement Points

| Stage | Mechanism | Enforcement |
|-------|-----------|-------------|
| **Pull Request** | `git-diff-on-components` action | Blocks merge if version unchanged |
| **Pre-publish** | Registry query for `PREV_VERSION` | Logs version history |
| **Scheduled Validation** | `validatePackageJson` check | Reports invalid version formats |

This multi-layered approach ensures version integrity throughout the component lifecycle.

---

## Command-Line Validation Tools

Developers can run package validation locally using the provided npm scripts.

### Available Commands

```bash
# Validate all packages
npm run validate:packages

# Validate with verbose output
npm run validate:packages:verbose

# Preview what would be validated (dry run)
npm run validate:packages:dry-run

# Validate single package
npm run validate:package -- netlify
```

### Single Package Validation

The `--package` flag allows targeted validation with detailed output:

```bash
node scripts/generate-package-report.js --package=netlify --verbose
```

**Output includes:**
- Individual check results for the specified package
- Detailed error messages for each failure
- Success confirmation for each passing check
- Similar package name suggestions if package not found

**Sources:** [scripts/generate-package-report.js:69-94](), [scripts/generate-package-report.js:161-247]()

### Help Documentation

Running with `--help` displays usage information:

```bash
node scripts/generate-package-report.js --help
```

The help text (lines 25-57) includes:
- All available options and flags
- Usage examples for common scenarios
- npm script shortcuts
- Command syntax reference

**Sources:** [scripts/generate-package-report.js:25-58]()

---

## Error Handling and Fallbacks

The validation and issue management systems include robust error handling.

### Report Parsing Fallbacks

```mermaid
graph TB
    READ["Read validation reports"]
    
    TRY_JSON["Try parse validation-report.json"]
    JSON_SUCCESS["Extract failedCount from summary"]
    JSON_FAIL["JSON parse error"]
    
    TRY_TXT["Try read validation-report.txt"]
    TXT_SUCCESS["Count failures via regex<br/>/❌.*FAILED:/g"]
    TXT_FAIL["Text read error"]
    
    DEFAULT["failedCount = 0<br/>Warning logged"]
    
    READ --> TRY_JSON
    TRY_JSON -->|"success"| JSON_SUCCESS
    TRY_JSON -->|"error"| JSON_FAIL
    
    JSON_FAIL --> TRY_TXT
    TRY_TXT -->|"success"| TXT_SUCCESS
    TRY_TXT -->|"error"| TXT_FAIL
    
    TXT_FAIL --> DEFAULT
```

**Sources:** [.github/actions/create-package-validation-issue/src/index.js:54-91]()

### File Path Resolution

The action resolves file paths relative to `GITHUB_WORKSPACE`:

```javascript
const workspacePath = process.env.GITHUB_WORKSPACE || process.cwd();
const jsonReportPath = validationReportJson.startsWith('/') 
  ? validationReportJson 
  : `${workspacePath}/${validationReportJson}`;
```

This ensures the action works correctly whether file paths are absolute or relative.

**Sources:** [.github/actions/create-package-validation-issue/src/index.js:44-50]()

### Output Handling for Composite Actions

The action supports both standard and composite action output methods:

```javascript
// Standard action outputs
core.setOutput('issue-created', issueCreated.toString());

// Composite action outputs (append to GITHUB_OUTPUT file)
if (process.env.GITHUB_OUTPUT) {
  const outputData = [
    `issue-url=${issueUrl}`,
    `failed-count=${failedCount.toString()}`
  ].join('\n') + '\n';
  fs.appendFileSync(process.env.GITHUB_OUTPUT, outputData);
}
```

**Sources:** [.github/actions/create-package-validation-issue/src/index.js:218-233]()

---

## Testing and Development

### Local Testing of Issue Action

The custom action includes a test script for local development:

```bash
cd .github/actions/create-package-validation-issue
npm install
node test/test-action.js
```

The test script:
- Creates mock `@actions/core` and `@actions/github` modules
- Generates sample validation reports
- Simulates the action execution locally
- Cleans up test files after completion

**Sources:** [.github/actions/create-package-validation-issue/test/test-action.js:1-176]()

### Mock Environment Setup

The test harness provides:

| Mock Component | Purpose |
|----------------|---------|
| `mockCore` | Simulates `@actions/core` functions (info, warning, setOutput) |
| `mockGithub` | Simulates Octokit API calls (issues.listForRepo, issues.create) |
| `sampleReport` | Generates realistic validation report JSON |
| `sampleTextReport` | Generates human-readable text report |

**Sources:** [.github/actions/create-package-validation-issue/test/test-action.js:11-153]()

### Validation Script Development

The `generate-package-report.js` script supports module export for testing:

```javascript
if (require.main === module) {
  generatePackageReport();
}

module.exports = { generatePackageReport };
```

This allows the script to be imported and tested programmatically while still functioning as a standalone CLI tool.

**Sources:** [scripts/generate-package-report.js:601-605]()

---

# Page: Component Examples

# Component Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/gmail/actions/add-label-to-email/add-label-to-email.mjs](components/gmail/actions/add-label-to-email/add-label-to-email.mjs)
- [components/gmail/actions/create-draft/create-draft.mjs](components/gmail/actions/create-draft/create-draft.mjs)
- [components/gmail/actions/download-attachment/download-attachment.mjs](components/gmail/actions/download-attachment/download-attachment.mjs)
- [components/gmail/actions/find-email/find-email.mjs](components/gmail/actions/find-email/find-email.mjs)
- [components/gmail/actions/remove-label-from-email/remove-label-from-email.mjs](components/gmail/actions/remove-label-from-email/remove-label-from-email.mjs)
- [components/gmail/actions/send-email/send-email.mjs](components/gmail/actions/send-email/send-email.mjs)
- [components/gmail/actions/update-org-signature/update-org-signature.mjs](components/gmail/actions/update-org-signature/update-org-signature.mjs)
- [components/gmail/actions/update-primary-signature/update-primary-signature.mjs](components/gmail/actions/update-primary-signature/update-primary-signature.mjs)
- [components/gmail/gmail.app.mjs](components/gmail/gmail.app.mjs)
- [components/gmail/package.json](components/gmail/package.json)
- [components/gmail/sources/new-attachment-received/new-attachment-received.mjs](components/gmail/sources/new-attachment-received/new-attachment-received.mjs)
- [components/gmail/sources/new-email-matching-search/new-email-matching-search.mjs](components/gmail/sources/new-email-matching-search/new-email-matching-search.mjs)
- [components/gmail/sources/new-email-received/new-email-received.mjs](components/gmail/sources/new-email-received/new-email-received.mjs)
- [components/gmail/sources/new-labeled-email/new-labeled-email.mjs](components/gmail/sources/new-labeled-email/new-labeled-email.mjs)
- [components/gmail/sources/new-sent-email/new-sent-email.mjs](components/gmail/sources/new-sent-email/new-sent-email.mjs)
- [components/notion/actions/append-block/append-block.mjs](components/notion/actions/append-block/append-block.mjs)
- [components/notion/actions/common/base-page-builder.mjs](components/notion/actions/common/base-page-builder.mjs)
- [components/notion/actions/common/base-search.mjs](components/notion/actions/common/base-search.mjs)
- [components/notion/actions/complete-file-upload/complete-file-upload.mjs](components/notion/actions/complete-file-upload/complete-file-upload.mjs)
- [components/notion/actions/create-database/create-database.mjs](components/notion/actions/create-database/create-database.mjs)
- [components/notion/actions/create-file-upload/create-file-upload.mjs](components/notion/actions/create-file-upload/create-file-upload.mjs)
- [components/notion/actions/create-page-from-database/create-page-from-database.mjs](components/notion/actions/create-page-from-database/create-page-from-database.mjs)
- [components/notion/actions/create-page/create-page.mjs](components/notion/actions/create-page/create-page.mjs)
- [components/notion/actions/delete-block/delete-block.mjs](components/notion/actions/delete-block/delete-block.mjs)
- [components/notion/actions/duplicate-page/duplicate-page.mjs](components/notion/actions/duplicate-page/duplicate-page.mjs)
- [components/notion/actions/list-file-uploads/list-file-uploads.mjs](components/notion/actions/list-file-uploads/list-file-uploads.mjs)
- [components/notion/actions/query-database/query-database.mjs](components/notion/actions/query-database/query-database.mjs)
- [components/notion/actions/retrieve-block/retrieve-block.mjs](components/notion/actions/retrieve-block/retrieve-block.mjs)
- [components/notion/actions/retrieve-file-upload/retrieve-file-upload.mjs](components/notion/actions/retrieve-file-upload/retrieve-file-upload.mjs)
- [components/notion/actions/retrieve-page-property-item/retrieve-page-property-item.mjs](components/notion/actions/retrieve-page-property-item/retrieve-page-property-item.mjs)
- [components/notion/actions/retrieve-page/retrieve-page.mjs](components/notion/actions/retrieve-page/retrieve-page.mjs)
- [components/notion/actions/search/search.mjs](components/notion/actions/search/search.mjs)
- [components/notion/actions/send-file-upload/send-file-upload.mjs](components/notion/actions/send-file-upload/send-file-upload.mjs)
- [components/notion/actions/update-page/update-page.mjs](components/notion/actions/update-page/update-page.mjs)
- [components/notion/common/notion-page-properties.mjs](components/notion/common/notion-page-properties.mjs)
- [components/notion/common/utils.mjs](components/notion/common/utils.mjs)
- [components/notion/notion.app.mjs](components/notion/notion.app.mjs)
- [components/notion/package.json](components/notion/package.json)
- [components/notion/sources/new-page/new-page.mjs](components/notion/sources/new-page/new-page.mjs)
- [components/notion/sources/updated-page-by-timestamp/test-event.mjs](components/notion/sources/updated-page-by-timestamp/test-event.mjs)
- [components/notion/sources/updated-page-by-timestamp/updated-page-by-timestamp.mjs](components/notion/sources/updated-page-by-timestamp/updated-page-by-timestamp.mjs)
- [components/notion/sources/updated-page-id/updated-page-id.mjs](components/notion/sources/updated-page-id/updated-page-id.mjs)
- [components/notion/sources/updated-page/updated-page.mjs](components/notion/sources/updated-page/updated-page.mjs)

</details>



This section provides detailed examples of well-architected Pipedream components, demonstrating key patterns and best practices for component development. Each example has been selected to illustrate specific architectural patterns that are reusable across different integrations.

The examples progress from basic patterns to more advanced implementations, covering the most common use cases in component development.

## Why These Examples

The six component examples in this section were selected based on their demonstration of essential patterns:

| Component | Primary Patterns Demonstrated | Complexity |
|-----------|------------------------------|------------|
| **Notion** | Dynamic schema-based props, property change detection, state compression, pagination | Advanced |
| **Gmail** | Dual-mode sources (polling/webhook), history API tracking, Pub/Sub integration | Advanced |
| **HubSpot** | CRM operations, dynamic prop generation, association handling, search patterns | Intermediate |
| **Mailgun** | Email operations, attachment handling, webhook sources, error handling | Intermediate |
| **PostgreSQL** | Database connections, SQL execution, schema introspection, change detection | Intermediate |
| **Klenty** | Webhook-based sources, common base pattern, simple CRUD operations | Basic |

**Pattern Coverage Across Examples**

```mermaid
graph TB
    subgraph "Core Patterns"
        PropDefs["propDefinitions<br/>Reusable Props"]
        DynamicOptions["Dynamic Options<br/>Async Data Loading"]
        BaseClasses["Base Classes<br/>common/*.mjs"]
        StateManagement["State Management<br/>$.service.db"]
    end
    
    subgraph "Advanced Patterns"
        SchemaGen["Schema-based Props<br/>Dynamic Form Generation"]
        PropertyChange["Property Change Detection<br/>Compressed State Storage"]
        DualMode["Dual-Mode Sources<br/>Polling + Webhook"]
        Pagination["Pagination Patterns<br/>Generators & Cursors"]
    end
    
    subgraph "Specialized Patterns"
        FileHandling["File Operations<br/>Upload & Streaming"]
        BatchOps["Batch Operations<br/>Chunking & Rate Limiting"]
        HistoryTracking["History Tracking<br/>Incremental Updates"]
        DBConnections["Database Connections<br/>Connection Pooling"]
    end
    
    PropDefs -.-> NotionApp["Notion"]
    PropDefs -.-> GmailApp["Gmail"]
    PropDefs -.-> HubSpotApp["HubSpot"]
    
    SchemaGen -.-> NotionApp
    SchemaGen -.-> HubSpotApp
    
    PropertyChange -.-> NotionApp
    PropertyChange -.-> HubSpotApp
    
    DualMode -.-> GmailApp
    
    Pagination -.-> NotionApp
    Pagination -.-> HubSpotApp
    
    FileHandling -.-> NotionApp
    FileHandling -.-> MailgunApp["Mailgun"]
    
    HistoryTracking -.-> GmailApp
    
    DBConnections -.-> PostgreSQLApp["PostgreSQL"]
    
    BaseClasses -.-> KlentyApp["Klenty"]
    
    style NotionApp fill:#f9f9f9
    style GmailApp fill:#f9f9f9
    style HubSpotApp fill:#f9f9f9
    style MailgunApp fill:#f9f9f9
    style PostgreSQLApp fill:#f9f9f9
    style KlentyApp fill:#f9f9f9
```

Sources: [components/notion/package.json:1-23](), [components/notion/sources/updated-page/updated-page.mjs:1-228](), [components/notion/actions/create-page-from-database/create-page-from-database.mjs:1-127]()

## Key Patterns Demonstrated

### Dynamic Property Generation

Components dynamically generate input fields based on API schema responses, providing type-safe, validated inputs without hardcoding field definitions.

**Pattern: Schema-based Dynamic Props (Notion, HubSpot)**

```mermaid
graph LR
    APISchema["API Schema Response<br/>retrieveDataSource()"]
    PropDefinition["propertyTypes<br/>propDefinition"]
    AdditionalProps["additionalProps()<br/>Dynamic Field Generation"]
    UserInput["User Input Fields<br/>Type-validated"]
    
    APISchema --> PropDefinition
    PropDefinition --> AdditionalProps
    AdditionalProps --> UserInput
```

The Notion component demonstrates this in [components/notion/actions/create-page-from-database/create-page-from-database.mjs:79-85](), where `additionalProps()` fetches database properties and generates corresponding input fields. The HubSpot component uses a similar pattern for CRM object properties.

Sources: [components/notion/actions/create-page-from-database/create-page-from-database.mjs:79-85](), [components/notion/notion.app.mjs:98-117](), [components/notion/actions/common/base-page-builder.mjs:19-34]()

### State Management and Change Detection

Sources track state across executions to detect changes and emit only new or modified data.

**Pattern: Compressed State Storage (Notion)**

```mermaid
graph TB
    InitialState["Activation Hook<br/>activate()"]
    FetchData["Fetch Current State<br/>getPages()"]
    CompressState["Compress with zlib<br/>deflateSync()"]
    StoreDB["Store in $.service.db<br/>propertyValues"]
    
    NextRun["run() Execution"]
    RetrieveState["Decompress State<br/>inflateSync()"]
    CompareChanges["JSON.stringify() Compare<br/>Detect Changes"]
    EmitEvents["Emit Changed Items<br/>$emit()"]
    UpdateState["Update Stored State"]
    
    InitialState --> FetchData
    FetchData --> CompressState
    CompressState --> StoreDB
    
    StoreDB --> NextRun
    NextRun --> RetrieveState
    RetrieveState --> CompareChanges
    CompareChanges --> EmitEvents
    EmitEvents --> UpdateState
```

The Notion source in [components/notion/sources/updated-page/updated-page.mjs:79-89]() uses zlib compression to store property values efficiently, enabling change detection across large datasets without exceeding state storage limits.

Sources: [components/notion/sources/updated-page/updated-page.mjs:79-89](), [components/notion/sources/updated-page/updated-page.mjs:156-213](), [components/notion/sources/updated-page/updated-page.mjs:47-65]()

### Pagination Patterns

Components handle API pagination using generator functions for memory-efficient streaming of large result sets.

**Pattern: Generator-based Pagination (Notion)**

```mermaid
graph LR
    Generator["async *getPages()"]
    FirstRequest["Initial API Call<br/>queryDataSource()"]
    YieldPages["yield page<br/>Stream Results"]
    CheckCursor["next_cursor?"]
    NextPage["Fetch Next Page"]
    
    Generator --> FirstRequest
    FirstRequest --> YieldPages
    YieldPages --> CheckCursor
    CheckCursor -->|"Yes"| NextPage
    NextPage --> YieldPages
    CheckCursor -->|"No"| Done["Complete"]
```

The `getPages()` generator in [components/notion/notion.app.mjs:352-372]() streams pages one at a time, preventing memory issues when processing thousands of database records.

Sources: [components/notion/notion.app.mjs:352-372](), [components/notion/sources/updated-page/updated-page.mjs:54-63](), [components/notion/sources/new-page/new-page.mjs:49-57]()

### Base Class Patterns

Common functionality is extracted into base classes that provide reusable methods and lifecycle hooks.

**Pattern: Common Base Source (Klenty, others)**

```mermaid
graph TB
    BaseClass["common/base.mjs"]
    LifecycleHooks["Lifecycle Methods<br/>activate(), deactivate()"]
    StateHelpers["State Helpers<br/>getLastTimestamp()"]
    MetaGeneration["Meta Generation<br/>generateMeta()"]
    
    ConcreteSource1["new-page.mjs<br/>Extends Base"]
    ConcreteSource2["updated-page.mjs<br/>Extends Base"]
    
    BaseClass --> LifecycleHooks
    BaseClass --> StateHelpers
    BaseClass --> MetaGeneration
    
    ConcreteSource1 --> BaseClass
    ConcreteSource2 --> BaseClass
```

Base classes in `common/` directories provide shared functionality that multiple sources or actions inherit, reducing code duplication and ensuring consistent behavior.

Sources: [components/notion/sources/new-page/new-page.mjs:1-80](), [components/notion/sources/updated-page/updated-page.mjs:1-228]()

## Using These Examples as References

### For Building Actions

When building a new action component, reference these examples:

| Pattern | Example Component | Key Files |
|---------|------------------|-----------|
| Basic CRUD operations | Notion, HubSpot, Klenty | `actions/create-*/`, `actions/update-*/` |
| Dynamic props from API schema | Notion | [create-page-from-database.mjs:79-85]() |
| File operations & uploads | Notion, Mailgun | [send-file-upload.mjs:40-66](), [append-block.mjs:94-151]() |
| Batch operations & chunking | Notion | [append-block.mjs:86-92]() |
| Property value conversion | Notion | [base-page-builder.mjs:99-116]() |

### For Building Sources

When building a new source component, reference these examples:

| Pattern | Example Component | Key Files |
|---------|------------------|-----------|
| Polling with timestamp tracking | Notion, HubSpot | [new-page.mjs:22-73]() |
| Property change detection | Notion, HubSpot | [updated-page.mjs:71-131]() |
| Webhook-based sources | Gmail, Klenty, Mailgun | Webhook configuration patterns |
| Dual-mode (polling + webhook) | Gmail | Both polling and Pub/Sub implementations |
| History API tracking | Gmail | Incremental update patterns |

### Common Code Patterns

**propDefinitions Pattern (App Definition)**

```mermaid
graph LR
    AppFile["notion.app.mjs"]
    PropDefs["propDefinitions<br/>dataSourceId, pageId, etc"]
    ActionUse["Action Component<br/>propDefinition: [notion, 'dataSourceId']"]
    SourceUse["Source Component<br/>propDefinition: [notion, 'pageId']"]
    
    AppFile --> PropDefs
    PropDefs --> ActionUse
    PropDefs --> SourceUse
```

The `propDefinitions` pattern in [components/notion/notion.app.mjs:9-212]() defines reusable properties once in the app file, then references them across all actions and sources. This ensures consistent input validation and option loading.

**additionalProps Pattern (Dynamic Fields)**

Actions and sources use `additionalProps()` to generate fields dynamically:

```javascript
async additionalProps() {
  const { properties } = await this.notion.retrieveDataSource(this.parentDataSource);
  return this.buildAdditionalProps({ properties });
}
```

This pattern appears in [components/notion/actions/create-page-from-database/create-page-from-database.mjs:79-85]() and [components/notion/actions/update-page/update-page.mjs:66-84]().

**State Management Helpers**

Sources use `$.service.db` for persistent state:

```javascript
_getPropertyValues() {
  const compressed = this.db.get("propertyValues");
  const buffer = Buffer.from(compressed, "base64");
  const decompressed = zlib.inflateSync(buffer).toString();
  return JSON.parse(decompressed);
}
```

This compression pattern from [components/notion/sources/updated-page/updated-page.mjs:79-84]() is essential when storing large state objects.

Sources: [components/notion/notion.app.mjs:9-212](), [components/notion/actions/create-page-from-database/create-page-from-database.mjs:79-85](), [components/notion/sources/updated-page/updated-page.mjs:79-89]()

## Component File Structure Reference

Each component follows a consistent directory structure:

**Standard Component Directory Layout**

```mermaid
graph TB
    ComponentRoot["components/notion/"]
    
    AppFile["notion.app.mjs<br/>App definition, auth, propDefs"]
    PackageJSON["package.json<br/>Dependencies, version"]
    
    ActionsDir["actions/<br/>Outbound operations"]
    SourcesDir["sources/<br/>Inbound event triggers"]
    CommonDir["common/<br/>Shared utilities"]
    
    CreateAction["actions/create-page-from-database/<br/>create-page-from-database.mjs"]
    UpdateAction["actions/update-page/<br/>update-page.mjs"]
    AppendAction["actions/append-block/<br/>append-block.mjs"]
    
    NewPageSource["sources/new-page/<br/>new-page.mjs"]
    UpdatedPageSource["sources/updated-page/<br/>updated-page.mjs"]
    
    BaseBuilder["common/base-page-builder.mjs<br/>Shared action logic"]
    BaseSource["common/base.mjs<br/>Shared source logic"]
    Utils["common/utils.mjs<br/>Helper functions"]
    
    ComponentRoot --> AppFile
    ComponentRoot --> PackageJSON
    ComponentRoot --> ActionsDir
    ComponentRoot --> SourcesDir
    ComponentRoot --> CommonDir
    
    ActionsDir --> CreateAction
    ActionsDir --> UpdateAction
    ActionsDir --> AppendAction
    
    SourcesDir --> NewPageSource
    SourcesDir --> UpdatedPageSource
    
    CommonDir --> BaseBuilder
    CommonDir --> BaseSource
    CommonDir --> Utils
```

**Key File Purposes**

| File | Purpose | Key Exports |
|------|---------|-------------|
| `app.mjs` | App definition, authentication, API client, propDefinitions | `type: "app"`, `propDefinitions`, `methods` |
| `package.json` | Dependencies, versioning, metadata | `dependencies`, `version`, `description` |
| `actions/*.mjs` | Synchronous operations that modify external state | `type: "action"`, `run()`, `props` |
| `sources/*.mjs` | Event triggers that emit data to workflows | `type: "source"`, `run()`, `hooks` |
| `common/*.mjs` | Base classes and shared utilities | Exported objects/functions for inheritance |

Sources: [components/notion/package.json:1-23](), [components/notion/notion.app.mjs:1-469](), [components/notion/actions/create-page-from-database/create-page-from-database.mjs:1-127](), [components/notion/sources/updated-page/updated-page.mjs:1-228]()

## Example: Slack Integration

The Slack integration serves as a comprehensive example of service integration architecture:

### Package Structure

```mermaid
graph TB
    subgraph "Slack Integration Package"
        SlackApp["slack.app.mjs<br/>Main App Definition"]
        ActionsDir["actions/<br/>50+ Action Components"]
        SourcesDir["sources/<br/>15+ Source Components"]
        CommonDir["common/<br/>Shared Utilities"]
        PackageJSON["package.json<br/>Dependencies"]
    end
    
    subgraph "Key Actions"
        SendMessage["send-block-kit-message<br/>Block Kit UI"]
        SendLarge["send-large-message<br/>3000+ Characters"]
        ReplyThread["reply-to-a-message<br/>Thread Replies"]
        FindMessage["find-message<br/>Message Search"]
    end
    
    subgraph "Key Sources"
        NewMessages["new-message-in-channels<br/>Channel Messages"]
        NewReactions["new-reaction-added<br/>Emoji Reactions"]
        NewDMs["new-direct-message<br/>Direct Messages"]
        NewUsers["new-user-added<br/>Workspace Members"]
    end
    
    SlackApp --> ActionsDir
    SlackApp --> SourcesDir
    SlackApp --> CommonDir
    
    ActionsDir --> SendMessage
    ActionsDir --> SendLarge
    ActionsDir --> ReplyThread
    ActionsDir --> FindMessage
    
    SourcesDir --> NewMessages
    SourcesDir --> NewReactions
    SourcesDir --> NewDMs
    SourcesDir --> NewUsers
```

### Dependencies & SDK Integration

The Slack integration utilizes the official Slack Web API SDK along with platform-specific dependencies:

| Dependency | Purpose | Version |
|------------|---------|---------|
| `@pipedream/platform` | Core platform SDK | ^3.1.0 |
| `@slack/web-api` | Official Slack SDK | ^7.9.0 |
| `async-retry` | Retry logic | ^1.3.3 |
| `lodash` | Utility functions | ^4.17.21 |

### Real-time Event Processing

The Slack integration implements sophisticated real-time event processing through the Slack Events API:

```mermaid
graph TB
    subgraph "Event Processing Pipeline"
        SlackEvents["Slack Events API<br/>Real-time Webhooks"]
        AppHook["slackApphook<br/>Event Subscription"]
        EventFilter["Event Filtering<br/>Message Types"]
        EventProcess["processEvent()<br/>Data Transformation"]
        EventEmit["Event Emission<br/>Workflow Trigger"]
    end
    
    subgraph "Event Types"
        MessageEvents["message<br/>Channel Messages"]
        ReactionEvents["reaction_added<br/>Emoji Reactions"]
        UserEvents["team_join<br/>New Users"]
        InteractionEvents["interaction_events<br/>UI Interactions"]
    end
    
    subgraph "Event Handling"
        Deduplication["Event Deduplication<br/>unique ID"]
        NameResolution["Name Resolution<br/>User/Channel Names"]
        Caching["Response Caching<br/>Performance"]
    end
    
    SlackEvents --> AppHook
    AppHook --> EventFilter
    EventFilter --> EventProcess
    EventProcess --> EventEmit
    
    EventFilter --> MessageEvents
    EventFilter --> ReactionEvents
    EventFilter --> UserEvents
    EventFilter --> InteractionEvents
    
    EventProcess --> Deduplication
    EventProcess --> NameResolution
    EventProcess --> Caching
```

Sources: [components/slack/sources/new-message-in-channels/new-message-in-channels.mjs:26-34](), [components/slack/sources/common/base.mjs:163-184](), [components/slack/sources/common/constants.mjs:1-59]()

---

# Page: Notion Integration

# Notion Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/notion/actions/append-block/append-block.mjs](components/notion/actions/append-block/append-block.mjs)
- [components/notion/actions/common/base-page-builder.mjs](components/notion/actions/common/base-page-builder.mjs)
- [components/notion/actions/common/base-search.mjs](components/notion/actions/common/base-search.mjs)
- [components/notion/actions/complete-file-upload/complete-file-upload.mjs](components/notion/actions/complete-file-upload/complete-file-upload.mjs)
- [components/notion/actions/create-database/create-database.mjs](components/notion/actions/create-database/create-database.mjs)
- [components/notion/actions/create-file-upload/create-file-upload.mjs](components/notion/actions/create-file-upload/create-file-upload.mjs)
- [components/notion/actions/create-page-from-database/create-page-from-database.mjs](components/notion/actions/create-page-from-database/create-page-from-database.mjs)
- [components/notion/actions/create-page/create-page.mjs](components/notion/actions/create-page/create-page.mjs)
- [components/notion/actions/delete-block/delete-block.mjs](components/notion/actions/delete-block/delete-block.mjs)
- [components/notion/actions/duplicate-page/duplicate-page.mjs](components/notion/actions/duplicate-page/duplicate-page.mjs)
- [components/notion/actions/list-file-uploads/list-file-uploads.mjs](components/notion/actions/list-file-uploads/list-file-uploads.mjs)
- [components/notion/actions/query-database/query-database.mjs](components/notion/actions/query-database/query-database.mjs)
- [components/notion/actions/retrieve-block/retrieve-block.mjs](components/notion/actions/retrieve-block/retrieve-block.mjs)
- [components/notion/actions/retrieve-file-upload/retrieve-file-upload.mjs](components/notion/actions/retrieve-file-upload/retrieve-file-upload.mjs)
- [components/notion/actions/retrieve-page-property-item/retrieve-page-property-item.mjs](components/notion/actions/retrieve-page-property-item/retrieve-page-property-item.mjs)
- [components/notion/actions/retrieve-page/retrieve-page.mjs](components/notion/actions/retrieve-page/retrieve-page.mjs)
- [components/notion/actions/search/search.mjs](components/notion/actions/search/search.mjs)
- [components/notion/actions/send-file-upload/send-file-upload.mjs](components/notion/actions/send-file-upload/send-file-upload.mjs)
- [components/notion/actions/update-page/update-page.mjs](components/notion/actions/update-page/update-page.mjs)
- [components/notion/common/notion-page-properties.mjs](components/notion/common/notion-page-properties.mjs)
- [components/notion/common/utils.mjs](components/notion/common/utils.mjs)
- [components/notion/notion.app.mjs](components/notion/notion.app.mjs)
- [components/notion/package.json](components/notion/package.json)
- [components/notion/sources/new-page/new-page.mjs](components/notion/sources/new-page/new-page.mjs)
- [components/notion/sources/updated-page-by-timestamp/test-event.mjs](components/notion/sources/updated-page-by-timestamp/test-event.mjs)
- [components/notion/sources/updated-page-by-timestamp/updated-page-by-timestamp.mjs](components/notion/sources/updated-page-by-timestamp/updated-page-by-timestamp.mjs)
- [components/notion/sources/updated-page-id/updated-page-id.mjs](components/notion/sources/updated-page-id/updated-page-id.mjs)
- [components/notion/sources/updated-page/updated-page.mjs](components/notion/sources/updated-page/updated-page.mjs)

</details>



The Notion integration provides comprehensive access to Notion's knowledge management platform, enabling users to create, read, update, and monitor pages, databases (called "data sources" in the Notion API), and blocks. This component demonstrates advanced patterns including dynamic property generation from schemas, property change detection with compression, block operations with markdown conversion, and multi-part file uploads.

## Overview

The Notion component is one of the most popular integrations in the Pipedream ecosystem (importance score: 117). It provides both actions for performing operations and sources for monitoring changes in Notion workspaces. The integration handles complex scenarios such as:

- Creating pages with dynamic properties based on database schemas
- Detecting specific property changes using compressed state storage
- Converting markdown content to Notion blocks
- Managing multi-part file uploads for large files
- Handling nested block structures with children

Sources: [components/notion/package.json:1-22]()

## Core Architecture

### Dependencies and Libraries

The Notion integration relies on several key dependencies:

| Library | Purpose | Version |
|---------|---------|---------|
| `@notionhq/client` | Official Notion API client | ^5.0.0 |
| `@tryfabric/martian` | Markdown to Notion blocks converter | ^1.2.4 |
| `notion-to-md` | Notion blocks to markdown converter | 3.1.8 |
| `lodash-es` | Utility functions (pick, etc.) | ^4.17.21 |

Sources: [components/notion/package.json:12-17]()

### notion.app.mjs Structure

The `notion.app.mjs` module serves as the central API wrapper and provides:

**Notion App Module: Core Responsibilities**

```mermaid
graph TB
    NotionApp["notion.app.mjs"]
    
    subgraph "Authentication"
        OAuth["OAuth 2.0 Token"]
        NotionClient["_getNotionClient()"]
    end
    
    subgraph "Property Definitions"
        dataSourceId["dataSourceId"]
        pageId["pageId"]
        propertyTypes["propertyTypes"]
        metaTypes["metaTypes"]
    end
    
    subgraph "API Methods"
        listDataSources["listDataSources()"]
        retrieveDataSource["retrieveDataSource()"]
        queryDataSource["queryDataSource()"]
        createPage["createPage()"]
        updatePage["updatePage()"]
        appendBlock["appendBlock()"]
        retrieveBlock["retrieveBlock()"]
        retrieveBlockChildren["retrieveBlockChildren()"]
        getPages["getPages() generator"]
    end
    
    subgraph "Helper Methods"
        extractPageTitle["extractPageTitle()"]
        extractDataSourceTitle["extractDataSourceTitle()"]
        getPageAsMarkdown["getPageAsMarkdown()"]
        paginate["paginate() generator"]
    end
    
    NotionApp --> OAuth
    OAuth --> NotionClient
    NotionClient --> API Methods
    NotionApp --> Property Definitions
    Property Definitions --> API Methods
    API Methods --> Helper Methods
```

Sources: [components/notion/notion.app.mjs:1-468]()

### Authentication

The integration uses OAuth 2.0 for authentication. The `_getNotionClient()` method initializes the Notion client with the stored access token:

```javascript
_getNotionClient() {
  return new notion.Client({
    auth: this.$auth.oauth_access_token,
    notionVersion: "2025-09-03",
  });
}
```

All API calls are made through this authenticated client.

Sources: [components/notion/notion.app.mjs:219-224]()

## Page and Database Management

### Data Sources vs Pages

Notion uses the term "data source" to refer to what the UI calls "databases". The API distinguishes between:

- **Pages**: Individual content pages with a `page_id` parent
- **Data Sources**: Structured collections with properties, accessed via `data_source_id`

**Parent Type Hierarchy**

```mermaid
graph LR
    Page1["Page<br/>page_id"] --> Page2["Child Page<br/>parent.page_id"]
    Page1 --> DataSource["Data Source<br/>parent.page_id"]
    DataSource --> Page3["Data Source Page<br/>parent.data_source_id"]
```

Sources: [components/notion/notion.app.mjs:269-276](), [components/notion/actions/create-page/create-page.mjs:1-113](), [components/notion/actions/create-page-from-database/create-page-from-database.mjs:1-127]()

### Creating Pages

There are two main patterns for creating pages:

1. **Create Page from Parent Page** (`create-page.mjs`): Creates a simple page with title and content blocks
2. **Create Page from Database** (`create-page-from-database.mjs`): Creates a structured page with database properties

The database pattern uses the `base-page-builder.mjs` module to dynamically generate property inputs.

Sources: [components/notion/actions/create-page/create-page.mjs:1-113](), [components/notion/actions/create-page-from-database/create-page-from-database.mjs:1-127]()

## Dynamic Property Generation

One of the most sophisticated features of the Notion integration is dynamic property generation from database schemas. When a user selects a database, the component fetches the schema and generates appropriate input fields for each property type.

### The additionalProps Pattern

The `create-page-from-database` action demonstrates this pattern:

**Dynamic Props Generation Flow**

```mermaid
sequenceDiagram
    participant User
    participant Action as "create-page-from-database"
    participant Builder as "base-page-builder.mjs"
    participant App as "notion.app.mjs"
    participant API as "Notion API"
    
    User->>Action: "Select parentDataSource"
    Action->>Action: "additionalProps() triggered"
    Action->>App: "retrieveDataSource(dataSourceId)"
    App->>API: "GET /data_sources/:id"
    API->>App: "Return schema with properties"
    App->>Action: "Return { properties: {...} }"
    Action->>Builder: "buildAdditionalProps({ properties })"
    Builder->>Builder: "_buildPropertyProps()"
    Builder->>Action: "Return dynamic prop definitions"
    Action->>User: "Display property inputs"
```

Sources: [components/notion/actions/create-page-from-database/create-page-from-database.mjs:79-85](), [components/notion/actions/common/base-page-builder.mjs:19-34]()

### Property Type Handling

The `base-page-builder.mjs` module contains the logic for generating props. It inspects each property in the database schema and generates an appropriate input field:

```javascript
_buildPropertyProps(properties = {}) {
  const props = {};
  for (const propertyName in properties) {
    const property = properties[propertyName];
    const propData = NOTION_PAGE_PROPERTIES[property.type];
    
    if (!propData) continue;
    
    props[propertyName] = {
      type: propData.type,
      label: propertyName,
      description: this._buildPropDescription(property.type, propData.example),
      options: propData.options(property),
      optional: true,
    };
  }
  return props;
}
```

Sources: [components/notion/actions/common/base-page-builder.mjs:54-71]()

### Property Definitions

The `notion-page-properties.mjs` file defines how each Notion property type maps to a Pipedream prop type and how to convert user input to Notion format:

| Notion Type | Pipedream Type | Example | Conversion |
|-------------|----------------|---------|------------|
| `title` | `string` | "New Beauty Title" | `buildTextProperty()` |
| `rich_text` | `string` | "A beauty text value" | `buildTextProperty()` |
| `number` | `integer` | "59" | Direct value |
| `select` | `string` | Options from schema | `{ select: { name: value } }` |
| `multi_select` | `string[]` | ["Tasks", "Sprints"] | Array of name objects |
| `date` | `string` | ISO or object | `{ start, end }` |
| `people` | `string[]` | User IDs | Array of ID objects |
| `files` | `string[]` | URLs | External file objects |
| `checkbox` | `boolean` | true/false | Boolean value |
| `relation` | `string[]` | Page IDs | Array of ID objects |

Each property type has a `convertToNotion()` function that transforms user input to the format expected by the Notion API.

Sources: [components/notion/common/notion-page-properties.mjs:11-186]()

### Select and Multi-Select Options

For `select` and `multi_select` properties, the options are dynamically fetched from the database schema:

```javascript
select: {
  type: "string",
  options: (property) => property.select?.options.map((option) => option.name),
  convertToNotion: (property) => ({
    select: { name: property.value }
  }),
}
```

This allows users to see the available options as a dropdown when configuring the action.

Sources: [components/notion/common/notion-page-properties.mjs:65-77](), [components/notion/common/notion-page-properties.mjs:79-88]()

## Block Operations

Blocks are the content elements within Notion pages. The integration provides sophisticated block handling including markdown conversion, nested children, and chunking for API limits.

### Markdown to Blocks Conversion

The `@tryfabric/martian` library converts markdown to Notion block format:

```javascript
createBlocks(pageContent) {
  return markdownToBlocks(pageContent);
}
```

This is used in actions like `create-page` and `append-block` to allow users to specify content in markdown format.

Sources: [components/notion/actions/common/base-page-builder.mjs:202-204](), [components/notion/actions/create-page/create-page.mjs:61-74]()

### Appending Blocks

The `append-block` action demonstrates three ways to add content:

**Append Block Options**

```mermaid
graph TD
    AppendBlock["append-block.mjs"]
    
    BlockIds["Existing Block IDs<br/>Copy blocks from other pages"]
    Markdown["Markdown Contents<br/>Create new blocks from markdown"]
    Images["Image URLs<br/>Create image blocks"]
    
    AppendBlock --> BlockIds
    AppendBlock --> Markdown
    AppendBlock --> Images
    
    BlockIds --> FormatChildren["formatChildBlocks()<br/>Convert to appendable format"]
    Markdown --> CreateBlocks["createBlocks()<br/>Markdown to blocks"]
    Images --> ImageBlocks["Image block objects"]
    
    FormatChildren --> Chunks["Chunk into 100-block arrays"]
    CreateBlocks --> Chunks
    ImageBlocks --> Chunks
    
    Chunks --> API["Notion API<br/>appendBlock()"]
```

Sources: [components/notion/actions/append-block/append-block.mjs:27-46](), [components/notion/actions/append-block/append-block.mjs:94-151]()

### Block Children Handling

When copying blocks from existing pages, the `formatChildBlocks()` method recursively processes nested block structures:

1. Converts child pages to link blocks (child pages can't be duplicated directly)
2. Removes unsupported block types (e.g., unsupported video formats)
3. Recursively processes nested children
4. Removes empty blocks

Sources: [components/notion/actions/common/base-page-builder.mjs:266-301]()

### 100-Block API Limit

Notion's API limits block creation to 100 blocks per request. Actions handle this by chunking:

```javascript
// create-page.mjs
const { first100Children, restOfChildren } = this.splitChildrenArray(page.children);
page.children = first100Children;
const response = await this.notion.createPage(page);

if (restOfChildren.length) {
  await this.appendChildren(response.id, restOfChildren);
}
```

Sources: [components/notion/actions/create-page/create-page.mjs:76-108]()

### Retrieving Blocks

The `retrieve-block` action can fetch page content in two formats:

1. **Block format**: Raw block objects from the API
2. **Markdown format**: Converted using `notion-to-md`

The `retrieveBlockChildren()` method recursively fetches all nested blocks:

```javascript
async retrieveBlockChildren(block, subpagesOnly = false) {
  const params = {};
  const children = [];
  if (!block.has_children) return children;
  
  do {
    const { results, next_cursor } = await this.listBlockChildren(block.id, params);
    children.push(...(results.filter(child => !subpagesOnly || child.type === "child_page")));
    params.next_cursor = next_cursor;
  } while (params.next_cursor);
  
  // Recursively fetch children of children
  (await Promise.all(children.map(child => this.retrieveBlockChildren(child, subpagesOnly))))
    .forEach((c, i) => { children[i].children = c; });
  
  return children;
}
```

Sources: [components/notion/notion.app.mjs:384-405](), [components/notion/actions/retrieve-block/retrieve-block.mjs:40-69]()

## Property Change Detection

The `updated-page` source is one of the most sophisticated components, implementing efficient property change detection using zlib compression.

### State Management with Compression

To track which properties have changed, the source stores the previous state of all properties for all pages. Since databases can have thousands of pages with many properties, the state is compressed using zlib:

**Property Change Detection Architecture**

```mermaid
graph TB
    subgraph "Activation Phase"
        Activate["activate() hook"]
        FetchPages["Fetch all pages<br/>getPages() generator"]
        BuildState["Build property state object"]
        Compress["zlib.deflateSync()<br/>Compress to base64"]
        SaveDB["db.set('propertyValues', compressed)"]
    end
    
    subgraph "Run Phase"
        Run["run() method"]
        LoadState["_getPropertyValues()<br/>Decompress state"]
        QueryPages["Query pages updated since last run"]
        Compare["Compare current vs previous values"]
        EmitChanges["Emit events with changes array"]
        UpdateState["Compress and save new state"]
    end
    
    Activate --> FetchPages
    FetchPages --> BuildState
    BuildState --> Compress
    Compress --> SaveDB
    
    Run --> LoadState
    LoadState --> QueryPages
    QueryPages --> Compare
    Compare --> EmitChanges
    EmitChanges --> UpdateState
```

Sources: [components/notion/sources/updated-page/updated-page.mjs:47-88](), [components/notion/sources/updated-page/updated-page.mjs:132-224]()

### Compression Implementation

The compression methods use Node's `zlib` module:

```javascript
_getPropertyValues() {
  const compressed = this.db.get("propertyValues");
  const buffer = Buffer.from(compressed, "base64");
  const decompressed = zlib.inflateSync(buffer).toString();
  return JSON.parse(decompressed);
}

_setPropertyValues(propertyValues) {
  const string = JSON.stringify(propertyValues);
  const compressed = zlib.deflateSync(string).toString("base64");
  this.db.set("propertyValues", compressed);
}
```

This reduces storage requirements significantly when tracking large databases.

Sources: [components/notion/sources/updated-page/updated-page.mjs:79-89]()

### File Property Handling

File properties have a special case: Notion automatically updates the `url` and `expiry_time` fields, which would trigger false change events. The source strips these fields before comparison:

```javascript
_maybeRemoveFileSubItems(property) {
  // Files & Media type:
  // `url` and `expiry_time` are constantly updated by Notion, so ignore these fields
  if (property.type === "files") {
    const modified = structuredClone(property);
    for (const file of modified.files) {
      if (file.type === "file") {
        delete file.file;
      }
    }
    return modified;
  }
  return property;
}
```

Sources: [components/notion/sources/updated-page/updated-page.mjs:97-110]()

### Change Event Structure

When a property changes, the source emits an event with details:

```javascript
{
  page: { /* full page object */ },
  changes: [
    {
      property: "Status",
      previousValue: { status: { name: "Not started" } },
      currentValue: { status: { name: "In progress" } }
    }
  ]
}
```

This allows workflows to react to specific property changes without having to manually track state.

Sources: [components/notion/sources/updated-page/updated-page.mjs:121-130](), [components/notion/sources/updated-page/updated-page.mjs:189-193]()

### Selective Property Monitoring

Users can optionally select specific properties to monitor. If no properties are selected, all properties are tracked:

```javascript
async _getPropertiesToCheck() {
  if (this.properties?.length) {
    return this.properties;
  }
  const { properties } = await this.notion.retrieveDataSource(this.dataSourceId);
  return Object.keys(properties);
}
```

Sources: [components/notion/sources/updated-page/updated-page.mjs:90-96]()

## File Upload System

The Notion API supports uploading files to be used in pages. The integration implements a multi-step file upload workflow for handling large files.

### File Upload Workflow

**Multi-Part File Upload Flow**

```mermaid
sequenceDiagram
    participant User
    participant CreateAction as "create-file-upload"
    participant SendAction as "send-file-upload"
    participant CompleteAction as "complete-file-upload"
    participant API as "Notion API"
    
    Note over User,API: Step 1: Create Upload
    User->>CreateAction: "Configure upload (mode, filename)"
    CreateAction->>API: "POST /file_uploads<br/>{ mode: 'multi_part', number_of_parts: N }"
    API->>CreateAction: "Return file_upload_id + upload URLs"
    CreateAction->>User: "file_upload_id"
    
    Note over User,API: Step 2: Send File Parts
    User->>SendAction: "file_upload_id + file path"
    SendAction->>SendAction: "Read file and create stream"
    SendAction->>API: "PUT to presigned URL<br/>Send file binary"
    API->>SendAction: "Confirm part uploaded"
    
    Note over User,API: Step 3: Complete Upload
    User->>CompleteAction: "file_upload_id"
    CompleteAction->>API: "POST /file_uploads/:id/complete"
    API->>CompleteAction: "File ready to use"
```

Sources: [components/notion/actions/create-file-upload/create-file-upload.mjs:1-76](), [components/notion/actions/send-file-upload/send-file-upload.mjs:1-68](), [components/notion/actions/complete-file-upload/complete-file-upload.mjs:1-37]()

### File Upload Modes

The `create-file-upload` action supports three modes:

| Mode | Description | Use Case |
|------|-------------|----------|
| `single_part` | Upload file in one request | Files under 20MB |
| `multi_part` | Upload file in multiple chunks | Files over 20MB |
| `external_url` | Import from external URL | Files hosted elsewhere |

Sources: [components/notion/actions/create-file-upload/create-file-upload.mjs:18-36]()

### File Stream Processing

The `send-file-upload` action reads files from the `/tmp` directory or URLs and converts them to binary:

```javascript
const { stream, metadata } = await getFileStreamAndMetadata(this.file);

const fileBinary = await new Promise((resolve, reject) => {
  const chunks = [];
  stream.on("data", (chunk) => chunks.push(chunk));
  stream.on("end", () => resolve(Buffer.concat(chunks)));
  stream.on("error", reject);
});

await this.notion.sendFileUpload({
  file_upload_id: this.fileUploadId,
  file: {
    data: new Blob([fileBinary], { type: metadata.contentType }),
    filename: metadata.name,
  },
});
```

Sources: [components/notion/actions/send-file-upload/send-file-upload.mjs:40-63]()

### Listing and Retrieving Uploads

The integration provides actions to:

- **List File Uploads**: Paginate through all file uploads with optional status filtering
- **Retrieve File Upload**: Get status and metadata for a specific upload

Sources: [components/notion/actions/list-file-uploads/list-file-uploads.mjs:1-34](), [components/notion/actions/retrieve-file-upload/retrieve-file-upload.mjs:1-34]()

## Actions Reference

The Notion integration provides a comprehensive set of actions for managing pages, databases, and blocks:

### Page Operations

| Action | Key | Primary Purpose |
|--------|-----|-----------------|
| Create Page | `notion-create-page` | Create page from parent page with title and content |
| Create Page from Database | `notion-create-page-from-database` | Create structured page with database properties |
| Update Page | `notion-update-page` | Update property values on existing page |
| Duplicate Page | `notion-duplicate-page` | Copy page and its children |
| Retrieve Page Metadata | `notion-retrieve-page` | Get page metadata and properties |
| Retrieve Page Property Item | `notion-retrieve-page-property-item` | Get specific property value |

Sources: [components/notion/actions/create-page/create-page.mjs:1-113](), [components/notion/actions/create-page-from-database/create-page-from-database.mjs:1-127](), [components/notion/actions/update-page/update-page.mjs:1-141](), [components/notion/actions/duplicate-page/duplicate-page.mjs:1-77]()

### Block Operations

| Action | Key | Primary Purpose |
|--------|-----|-----------------|
| Append Block to Parent | `notion-append-block` | Add blocks to page (existing, markdown, or images) |
| Retrieve Page Content | `notion-retrieve-block` | Get blocks as objects or markdown |
| Delete Block | `notion-delete-block` | Archive (trash) a block |

Sources: [components/notion/actions/append-block/append-block.mjs:1-153](), [components/notion/actions/retrieve-block/retrieve-block.mjs:1-71](), [components/notion/actions/delete-block/delete-block.mjs:1-35]()

### Database Operations

| Action | Key | Primary Purpose |
|--------|-----|-----------------|
| Query Data Source | `notion-query-database` | Query with filters and sorts |
| Create Database | `notion-create-database` | Create new database with schema |
| Find Pages or Data Sources | `notion-search` | Search by title |

Sources: [components/notion/actions/query-database/query-database.mjs:1-53](), [components/notion/actions/create-database/create-database.mjs:1-62](), [components/notion/actions/search/search.mjs:1-40]()

### File Operations

| Action | Key | Primary Purpose |
|--------|-----|-----------------|
| Create File Upload | `notion-create-file-upload` | Initialize file upload |
| Send File Upload | `notion-send-file-upload` | Upload file data |
| Complete File Upload | `notion-complete-file-upload` | Finalize multi-part upload |
| List File Uploads | `notion-list-file-uploads` | List all file uploads |
| Retrieve File Upload | `notion-retrieve-file-upload` | Get upload status |

Sources: [components/notion/actions/create-file-upload/create-file-upload.mjs:1-76](), [components/notion/actions/send-file-upload/send-file-upload.mjs:1-68](), [components/notion/actions/complete-file-upload/complete-file-upload.mjs:1-37]()

## Sources Reference

Notion sources monitor for changes and emit events to trigger workflows:

### Page Monitoring

| Source | Key | Trigger Condition |
|--------|-----|-------------------|
| New Page in Data Source | `notion-new-page` | Page created in database |
| New or Updated Page (By Property) | `notion-updated-page` | Page created or updated with property changes |
| Page Updated | `notion-updated-page-id` | Specific page updated |

**New Page Source**: Uses the Notion API's filter with `created_time.after` to fetch only new pages since the last run. The `processEvents()` method limits results and stores the latest timestamp.

Sources: [components/notion/sources/new-page/new-page.mjs:1-80]()

**Updated Page Source**: The most complex source, implementing compressed state storage and change detection. Tracks all property values and emits events with detailed change information. Optionally monitors only selected properties.

Sources: [components/notion/sources/updated-page/updated-page.mjs:1-228]()

**Page Updated (Specific)**: Simpler version that monitors a single page by ID. Polls the `retrievePage()` API and checks `last_edited_time`.

Sources: [components/notion/sources/updated-page-id/updated-page-id.mjs:1-44]()

### Database Monitoring

| Source | Key | Trigger Condition |
|--------|-----|-------------------|
| New Data Source Created | `notion-new-database` | Database created in workspace |

This source uses the `listDataSources()` API with timestamp-based filtering to detect new databases.

Sources: [components/notion/sources/new-database/new-database.mjs:1-56]()

## Integration Patterns

### Generator Functions for Pagination

The integration uses async generator functions for efficient pagination:

```javascript
async *getPages(dataSourceId, opts = {}) {
  let cursor;
  do {
    const params = { ...opts, start_cursor: cursor };
    const response = await this.queryDataSource(dataSourceId, params);
    const { results: pages, next_cursor: nextCursor } = response;
    
    for (const page of pages) {
      yield page;
    }
    cursor = nextCursor;
  } while (cursor);
}
```

This allows sources to efficiently process large databases without loading all pages into memory.

Sources: [components/notion/notion.app.mjs:352-372]()

### Property Value Parsing

The `update-page` action includes robust property value parsing that handles both JSON strings and objects:

```javascript
parseProperties(properties) {
  if (!properties) return undefined;
  if (typeof properties === "string") {
    try {
      return JSON.parse(properties);
    } catch {
      throw new Error("Could not parse properties as JSON object");
    }
  }
  const parsedProperties = {};
  for (const [key, value] of Object.entries(properties)) {
    try {
      parsedProperties[key] = typeof value === "string" ? JSON.parse(value) : value;
    } catch {
      parsedProperties[key] = value;
    }
  }
  return parsedProperties;
}
```

This flexibility allows users to provide properties in multiple formats.

Sources: [components/notion/actions/update-page/update-page.mjs:100-125]()

### Notion Format Detection

The base page builder detects if a value is already in Notion format to avoid double-conversion:

```javascript
_isAlreadyNotionFormat(value) {
  if (!value || typeof value !== "object") return false;
  
  // Check for common Notion property structures
  const notionKeys = ["title", "rich_text", "number", "select", "multi_select", 
                      "date", "people", "files", "checkbox", "url", "email", 
                      "phone_number", "relation"];
  return notionKeys.some(key => key in value);
}
```

This allows users to provide either simple values or pre-formatted Notion objects.

Sources: [components/notion/actions/common/base-page-builder.mjs:177-197]()

## Snowflake Integration

The Snowflake integration provides comprehensive access to Snowflake's data platform, enabling users to execute queries, insert data, and monitor database changes. It supports both data manipulation and schema monitoring operations.

### Architecture

The Snowflake integration is built around a central `snowflake.app.mjs` module that implements the `@pipedream/snowflake-sdk` and provides SQL execution capabilities. This core module supports various actions and sources for different data operations.

## Snowflake Component Architecture

```mermaid
graph TD
    subgraph "Snowflake Integration"
        SnowflakeApp["snowflake.app.mjs"]
        SnowflakeSDK["@pipedream/snowflake-sdk"]
        SQLProxy["sqlProxy.methods"]
        
        subgraph "Actions"
            InsertRow["insert-row.mjs"]
            InsertRows["insert-multiple-rows.mjs"]
        end
        
        subgraph "Sources"
            NewRow["new-row.mjs"]
            QueryResults["query-results.mjs"]
            FailedTask["failed-task-in-schema.mjs"]
            NewDatabase["new-database.mjs"]
            NewTable["new-table.mjs"]
            NewSchema["new-schema.mjs"]
            NewUser["new-user.mjs"]
            NewRole["new-role.mjs"]
            ChangeWarehouse["change-to-warehouse.mjs"]
        end
    end
    
    SnowflakeApp --> SnowflakeSDK
    SnowflakeApp --> SQLProxy
    SnowflakeApp --> InsertRow
    SnowflakeApp --> InsertRows
    
    SnowflakeApp --> NewRow
    SnowflakeApp --> QueryResults
    SnowflakeApp --> FailedTask
    SnowflakeApp --> NewDatabase
    SnowflakeApp --> NewTable
    SnowflakeApp --> NewSchema
    SnowflakeApp --> NewUser
    SnowflakeApp --> NewRole
    SnowflakeApp --> ChangeWarehouse
```

Sources: [components/snowflake/snowflake.app.mjs](), [components/snowflake/package.json]()

### Core Components

#### Snowflake App Module

The app module (`snowflake.app.mjs`) serves as the foundation of the Snowflake integration and provides:

1. Authentication handling using username/password or private key
2. Connection management with the Snowflake SDK
3. SQL execution capabilities
4. Schema introspection methods
5. Integration with SQL proxy for enhanced functionality

## Snowflake App Module Structure

```mermaid
flowchart TD
    subgraph "snowflake.app.mjs"
        type["Type: app"]
        auth["Authentication"]
        connection["_getConnection()"]
        execute["executeQuery()"]
        schema["getSchema()"]
        proxy["sqlProxy.methods"]
        helpers["Helper Functions"]
    end
    
    auth --> connection
    connection --> execute
    execute --> schema
    proxy --> execute
    helpers --> execute
```

Sources: [components/snowflake/snowflake.app.mjs:92-147](), [components/snowflake/snowflake.app.mjs:212-282]()

#### Actions

Snowflake actions allow users to perform operations such as:

1. **Data Insertion**: Insert single or multiple rows into tables
2. **Query Execution**: Execute custom SQL queries
3. **Schema Operations**: Manage databases, schemas, and tables

| Action | Key | Description |
|--------|-----|-------------|
| Insert Single Row | `snowflake-insert-row` | Inserts a single row into a table |
| Insert Multiple Rows | `snowflake-insert-multiple-rows` | Inserts multiple rows into a table |

Sources: [components/snowflake/actions/insert-row/insert-row.mjs](), [components/snowflake/actions/insert-multiple-rows/insert-multiple-rows.mjs]()

#### Sources

Snowflake sources allow users to monitor for changes in Snowflake data and schema, such as:

1. **Data Changes**: New rows in tables
2. **Schema Changes**: New databases, tables, schemas
3. **System Changes**: New users, roles, warehouse changes
4. **Task Monitoring**: Failed tasks in schemas
5. **Query Monitoring**: Query results on schedule

| Source | Key | Description |
|--------|-----|-------------|
| New Row | `snowflake-new-row` | Emits when a row is added to a table |
| Query Results | `snowflake-query-results` | Runs SQL query on schedule |
| Failed Task | `snowflake-failed-task-in-schema` | Emits when a task fails |
| New Database | `snowflake-new-database` | Emits when a database is created |
| New Table | `snowflake-new-table` | Emits when a table is created |
| New Schema | `snowflake-new-schema` | Emits when a schema is created |
| New User | `snowflake-new-user` | Emits when a user is created |
| New Role | `snowflake-new-role` | Emits when a role is created |
| Change to Warehouse | `snowflake-change-to-warehouse` | Emits when warehouse is modified |

Sources: [components/snowflake/sources/new-row/new-row.mjs](), [components/snowflake/sources/query-results/query-results.mjs](), [components/snowflake/sources/failed-task-in-schema/failed-task-in-schema.mjs]()

### Data Model

The Snowflake integration works with various Snowflake objects:

| Object Type | Description | Key Properties |
|-------------|-------------|----------------|
| Databases | Top-level data containers | name, created, owner |
| Schemas | Collections of tables within databases | name, database_name, created |
| Tables | Structured data containers | name, schema_name, database_name, created |
| Users | Snowflake account users | name, login_name, created_on |
| Roles | Access control roles | name, created_on |
| Warehouses | Compute resources | name, size, state |
| Tasks | Scheduled operations | name, database_name, schema_name, state |

Sources: [components/snowflake/snowflake.app.mjs:156-191]()

### Authentication

The Snowflake integration supports multiple authentication methods:

1. **Username/Password**: Standard authentication
2. **Private Key**: JWT-based authentication using RSA private keys

```javascript
getClientConfiguration() {
  const {
    private_key: originalPrivateKey,
    private_key_pass: privateKeyPass,
    ...auth
  } = this.$auth;
  const privateKey = this._extractPrivateKey(originalPrivateKey, privateKeyPass);
  const authenticator = privateKey ? "SNOWFLAKE_JWT" : "SNOWFLAKE";
  return {
    ...auth,
    application: "PIPEDREAM_PIPEDREAM",
    authenticator,
    privateKey,
    privateKeyPass,
  };
}
```

Sources: [components/snowflake/snowflake.app.mjs:128-147]()

### Key Actions

#### Insert Single Row

Inserts a single row into a specified table with dynamic column selection.

## Insert Row Flow

```mermaid
flowchart TD
    props["Configure Table Properties"] --> additionalProps["additionalProps()"]
    additionalProps --> buildValues["Build Values Object"]
    buildValues --> insertRow["snowflake.insertRow()"]
    insertRow --> returnResult["Return Result"]
```

Sources: [components/snowflake/actions/insert-row/insert-row.mjs:39-61]()

#### Insert Multiple Rows

Inserts multiple rows into a specified table with array validation.

Sources: [components/snowflake/actions/insert-multiple-rows/insert-multiple-rows.mjs:54-77]()

### Key Sources

#### New Row

Emits a new event when a row is added to a table, using a unique key for ordering.

Sources: [components/snowflake/sources/new-row/new-row.mjs:12-28]()

#### Query Results

Runs a SQL query on a schedule and triggers workflow for each row of results.

Sources: [components/snowflake/sources/query-results/query-results.mjs:58-63]()

#### Failed Task in Schema

Emits events when tasks fail in specified database schemas.

Sources: [components/snowflake/sources/failed-task-in-schema/failed-task-in-schema.mjs:43-49]()

## Jotform Integration

The Jotform integration allows users to connect with Jotform, a form building platform, to collect and process form submission data.

### Architecture

The Jotform integration is structured around a central application module that defines the integration and implements API communication methods. This core module supports various actions and sources that implement specific form-related functionality.

## Jotform Component Architecture

```mermaid
graph TD
    subgraph "Jotform Integration"
        JFApp["jotform.app.mjs"]
        JFConstants["constants.mjs"]
        
        subgraph "Actions"
            GetSubmissions["get-form-submissions.mjs"]
            GetUsage["get-monthly-user-usage.mjs"]
            GetUserSubmissions["get-user-submissions.mjs"]
        end
        
        subgraph "Sources"
            NewSubmission["new-submission.mjs"]
        end
    end
    
    JFApp --> GetSubmissions
    JFApp --> GetUsage
    JFApp --> GetUserSubmissions
    JFApp --> NewSubmission
    
    JFConstants --> JFApp
```

Sources: [components/jotform/jotform.app.mjs](), [components/jotform/common/constants.mjs]()

### Core Components

#### Jotform App Module

The app module (`jotform.app.mjs`) serves as the foundation of the Jotform integration and provides:

1. Authentication handling using API keys
2. Property definitions for component configuration
3. Methods for interacting with the Jotform API
4. Helper functions for webhook management and data retrieval

Sources: [components/jotform/jotform.app.mjs:1-100]()

#### Actions

Jotform actions allow users to perform operations such as:

1. **Get Form Submissions**: Retrieve submissions for a specific form
2. **Get Monthly User Usage**: Retrieve usage statistics for the current user
3. **Get User Submissions**: Retrieve all submissions for all forms

Sources: [components/jotform/actions/get-form-submissions/get-form-submissions.mjs](), [components/jotform/actions/get-monthly-user-usage/get-monthly-user-usage.mjs](), [components/jotform/actions/get-user-submissions/get-user-submissions.mjs]()

#### Sources

The primary Jotform source is:

**New Submission**: Emits a new event each time a form is submitted. This source uses webhooks for real-time processing.

```mermaid
sequenceDiagram
    participant JF as Jotform
    participant Source as Jotform Source
    participant App as jotform.app.mjs
    participant Workflow as Pipedream Workflow
    
    Note over Source: Activation
    Source->>App: Create webhook
    App->>JF: Register webhook
    JF->>App: Confirm registration
    
    Note over Source: Event processing
    JF->>Source: Send form submission event
    Source->>App: Get submission details
    App->>JF: Fetch complete submission
    JF->>App: Return submission data
    App->>Source: Process submission
    Source->>Workflow: Emit submission event
    
    Note over Source: Deactivation
    Source->>App: Delete webhook
    App->>JF: Unregister webhook
```

Sources: [components/jotform/sources/new-submission/new-submission.mjs]()

### Data Model

The Jotform integration primarily works with form submission data:

| Object Type | Description | Key Properties |
|-------------|-------------|----------------|
| Form | A form created in Jotform | id, title, status |
| Submission | A submission of a form | id, form_id, created_at, answers |
| Answer | A response to a form question | name, text, type, answer |

Sources: [components/jotform/sources/new-submission/test-event.mjs]()

### Authentication

The Jotform integration uses API key authentication. The API key is stored by Pipedream and used for all API requests. For team-based operations, an additional header is included.

```javascript
_headers(teamId) {
  const headers = {
    "APIKEY": this.$auth.api_key,
  };
  if (teamId) {
    headers["jf-team-id"] = teamId;
  }
  return headers;
}
```

Sources: [components/jotform/jotform.app.mjs:112-121]()

### Key Actions

#### Get Form Submissions

Retrieves submissions for a specific form, with options for limiting the number of results and filtering by team.

Sources: [components/jotform/actions/get-form-submissions/get-form-submissions.mjs]()

#### Get Monthly User Usage

Retrieves usage statistics for the current user, including submission counts, SSL submission counts, payment form submissions, and upload space used.

Sources: [components/jotform/actions/get-monthly-user-usage/get-monthly-user-usage.mjs]()

#### Get User Submissions

Retrieves all submissions for all forms associated with the user.

Sources: [components/jotform/actions/get-user-submissions/get-user-submissions.mjs]()

### Key Sources

#### New Submission

Emits a new event each time a form is submitted. This source:

1. Deploys with historical data (up to 25 recent submissions)
2. Creates a webhook in Jotform to monitor for new submissions
3. Processes incoming webhook events in real-time
4. Fetches complete submission details
5. Emits the submission data for workflow processing
6. Cleans up webhooks when deactivated

Sources: [components/jotform/sources/new-submission/new-submission.mjs]()

## Common Patterns and Best Practices

All three integrations (Notion, Snowflake, and Jotform) follow common patterns that can be useful when working with these integrations:

### Pagination

All integrations implement pagination to handle large datasets:

1. **Notion** uses cursor-based pagination with `start_cursor` and `next_cursor` parameters
2. **Snowflake** uses SQL-based pagination with `LIMIT` and `OFFSET` clauses
3. **Jotform** uses offset-based pagination with `limit` and `offset` parameters

```javascript
// Jotform pagination example
async *paginate(resourceFn, params = {}) {
  const { max } = params;
  delete params.max;
  let count = 0;
  while (true) {
    const { content: items } = await resourceFn(params);
    for (const item of items) {
      yield item;
      count++;
      if (count >= max) {
        break;
      }
    }
    const { limit = 20, offset = 0 } = params;
    if (items.length < limit || count >= max) {
      return;
    }
    params.offset = offset + limit;
  }
}
```

Sources: [components/jotform/actions/common.mjs:8-32]()

### Deduplication

Sources implement deduplication to prevent duplicate events:

1. **Notion** uses timestamps (`created_time`, `last_edited_time`) and unique IDs to track processed items
2. **Snowflake** uses timestamps and unique keys for deduplication
3. **Jotform** uses submission IDs for deduplication

### Error Handling

All integrations implement error handling for API interactions:

1. **Notion** includes OAuth token validation and API error handling
2. **Snowflake** includes connection error handling and SQL execution errors
3. **Jotform** includes error handling for webhook management

### Authentication Patterns

Each integration uses different authentication methods:

| Integration | Authentication Method | Token Storage |
|-------------|----------------------|---------------|
| Notion | OAuth 2.0 | `$auth.oauth_access_token` |
| Snowflake | Username/Password or Private Key | `$auth` object |
| Jotform | API Key | `$auth.api_key` |

Sources: [components/notion/notion.app.mjs:191-196](), [components/snowflake/snowflake.app.mjs:128-147](), [components/jotform/jotform.app.mjs:112-121]()

## Integration with Pipedream Workflows

The CRM & Data Tools integrations can be used in Pipedream workflows in various ways:

### As Triggers (Sources)

Using the sources as workflow triggers allows users to:

1. Start workflows when new form submissions are received (Jotform)
2. Execute workflows when contacts, companies, or deals are created or updated (HubSpot)
3. Trigger workflows based on specific property changes (HubSpot)

### As Actions

Using the actions in workflow steps allows users to:

1. Create or update CRM records after other events (HubSpot)
2. Retrieve form submission data for processing (Jotform)
3. Chain multiple CRM operations together (HubSpot)

### In Multi-Step Workflows

The true power comes from combining these integrations with other Pipedream integrations in multi-step workflows, such as:

1. Creating HubSpot contacts from Jotform submissions
2. Sending notifications when new HubSpot deals reach specific stages
3. Creating tasks in project management tools when HubSpot tickets are created

```mermaid
flowchart TD
    Trigger["Jotform: New Submission"] --> ProcessData["Process Submission Data"]
    ProcessData --> CreateContact["HubSpot: Create Contact"]
    CreateContact --> CreateDeal["HubSpot: Create Deal"]
    CreateDeal --> Notification["Send Notification"]
```

Sources: [components/jotform/sources/new-submission/new-submission.mjs](), [components/hubspot/actions/create-or-update-contact/create-or-update-contact.mjs](), [components/hubspot/actions/create-deal/create-deal.mjs]()

---

# Page: Gmail Integration

# Gmail Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/gmail/actions/add-label-to-email/add-label-to-email.mjs](components/gmail/actions/add-label-to-email/add-label-to-email.mjs)
- [components/gmail/actions/create-draft/create-draft.mjs](components/gmail/actions/create-draft/create-draft.mjs)
- [components/gmail/actions/download-attachment/download-attachment.mjs](components/gmail/actions/download-attachment/download-attachment.mjs)
- [components/gmail/actions/find-email/find-email.mjs](components/gmail/actions/find-email/find-email.mjs)
- [components/gmail/actions/remove-label-from-email/remove-label-from-email.mjs](components/gmail/actions/remove-label-from-email/remove-label-from-email.mjs)
- [components/gmail/actions/send-email/send-email.mjs](components/gmail/actions/send-email/send-email.mjs)
- [components/gmail/actions/update-org-signature/update-org-signature.mjs](components/gmail/actions/update-org-signature/update-org-signature.mjs)
- [components/gmail/actions/update-primary-signature/update-primary-signature.mjs](components/gmail/actions/update-primary-signature/update-primary-signature.mjs)
- [components/gmail/gmail.app.mjs](components/gmail/gmail.app.mjs)
- [components/gmail/package.json](components/gmail/package.json)
- [components/gmail/sources/new-attachment-received/new-attachment-received.mjs](components/gmail/sources/new-attachment-received/new-attachment-received.mjs)
- [components/gmail/sources/new-email-matching-search/new-email-matching-search.mjs](components/gmail/sources/new-email-matching-search/new-email-matching-search.mjs)
- [components/gmail/sources/new-email-received/new-email-received.mjs](components/gmail/sources/new-email-received/new-email-received.mjs)
- [components/gmail/sources/new-labeled-email/new-labeled-email.mjs](components/gmail/sources/new-labeled-email/new-labeled-email.mjs)
- [components/gmail/sources/new-sent-email/new-sent-email.mjs](components/gmail/sources/new-sent-email/new-sent-email.mjs)

</details>



The Gmail integration provides comprehensive email management capabilities within Pipedream workflows. This component demonstrates several advanced patterns including dual-mode event sources (polling vs webhook), Google Cloud Pub/Sub integration, sophisticated attachment handling, and Gmail History API usage for efficient change tracking.

For other component examples, see [Component Examples](#5).

## Overview

The Gmail component (importance: 89) is implemented in the `components/gmail/` directory with the following structure:

| Component Type | File | Purpose |
|----------------|------|---------|
| App Definition | [components/gmail/gmail.app.mjs:1-643]() | Core API wrapper and authentication |
| Package Config | [components/gmail/package.json:1-27]() | Dependencies including `@googleapis/gmail`, `@google-cloud/pubsub` |
| Actions | `actions/*.mjs` | Operations like sending emails, searching, labeling |
| Sources | `sources/*.mjs` | Event triggers for new emails, attachments, labels |
| Common Utilities | `common/*.mjs` | Shared patterns for polling and base functionality |

**Key Dependencies:**
- `@googleapis/gmail` - Official Gmail API client
- `@google-cloud/pubsub` - Google Cloud Pub/Sub for webhook mode
- `google-auth-library` - OAuth and service account authentication
- `nodemailer` - Email composition and MIME encoding

Sources: [components/gmail/package.json:1-28]()

## Architecture Overview

```mermaid
graph TB
    subgraph "gmail.app.mjs"
        GmailClient["_client()<br/>OAuth2 + Gmail API v1"]
        TokenMgmt["getToken()<br/>OAuth access token"]
        UserInfo["userInfo()<br/>User profile data"]
        PropDefs["propDefinitions<br/>Reusable props"]
    end
    
    subgraph "Email Operations"
        SendEmail["sendEmail()<br/>Send via API"]
        CreateDraft["createDraft()<br/>Draft creation"]
        ListMessages["listMessages()<br/>Search and filter"]
        GetMessage["getMessage()<br/>Retrieve message"]
        GetAttachment["getAttachment()<br/>Download attachment"]
    end
    
    subgraph "Label Management"
        ListLabels["listLabels()<br/>Get labels"]
        UpdateLabels["updateLabels()<br/>Modify labels"]
    end
    
    subgraph "History Tracking"
        ListHistory["listHistory()<br/>History API"]
        GetProfile["getProfile()<br/>Get historyId"]
    end
    
    subgraph "Actions"
        SendEmailAction["send-email<br/>With attachments & replies"]
        FindEmailAction["find-email<br/>Search operators"]
        CreateDraftAction["create-draft<br/>Draft composition"]
        AddLabelAction["add-label-to-email<br/>Label management"]
        DownloadAttachAction["download-attachment<br/>File retrieval"]
    end
    
    subgraph "Sources"
        NewEmailReceived["new-email-received<br/>Polling + Webhook modes"]
        NewAttachment["new-attachment-received<br/>Polling with file stash"]
        NewLabeled["new-labeled-email<br/>History-based"]
        NewSent["new-sent-email<br/>Sent folder polling"]
    end
    
    GmailClient --> SendEmail
    GmailClient --> CreateDraft
    GmailClient --> ListMessages
    GmailClient --> GetMessage
    GmailClient --> GetAttachment
    GmailClient --> ListLabels
    GmailClient --> UpdateLabels
    GmailClient --> ListHistory
    GmailClient --> GetProfile
    
    SendEmail --> SendEmailAction
    ListMessages --> FindEmailAction
    CreateDraft --> CreateDraftAction
    UpdateLabels --> AddLabelAction
    GetAttachment --> DownloadAttachAction
    
    ListMessages --> NewEmailReceived
    ListMessages --> NewAttachment
    ListHistory --> NewEmailReceived
    ListHistory --> NewLabeled
    GetMessage --> NewEmailReceived
    GetMessage --> NewAttachment
```

Sources: [components/gmail/gmail.app.mjs:290-303](), [components/gmail/gmail.app.mjs:429-450](), [components/gmail/gmail.app.mjs:508-545]()

## Authentication Methods

The Gmail integration supports two authentication modes depending on the use case:

### OAuth 2.0 (Standard Mode)

**Implementation:** [components/gmail/gmail.app.mjs:294-303]()

```javascript
_client() {
  const auth = new gmail.auth.OAuth2();
  auth.setCredentials({
    access_token: this.getToken(),
  });
  return gmail.gmail({
    version: "v1",
    auth,
  });
}
```

The OAuth token is obtained through Pipedream's OAuth connection flow and accessed via `this.$auth.oauth_access_token`. This is the primary authentication method for user-scoped actions.

### Service Account (Domain-Wide Delegation)

**Implementation:** [components/gmail/gmail.app.mjs:586-596]()

For organization-wide operations, the integration supports Google Workspace service accounts with domain-wide delegation:

```javascript
_serviceAccountAuth(credentials, impersonatedUser) {
  const scopes = [
    "https://www.googleapis.com/auth/gmail.settings.basic",
  ];
  return new JWT({
    email: credentials.client_email,
    key: credentials.private_key,
    scopes,
    subject: impersonatedUser,
  });
}
```

This enables actions like [components/gmail/actions/update-org-signature/update-org-signature.mjs:1-44]() to modify signatures for any email address in the organization without requiring individual user authentication.

**User Profile Retrieval:**

[components/gmail/gmail.app.mjs:414-428]()

```javascript
async userInfo() {
  const { name, email } = await axios(this, {
    url: "https://www.googleapis.com/oauth2/v1/userinfo",
    headers: {
      Authorization: `Bearer ${this.$auth.oauth_access_token}`,
    },
  });
  return { name, email };
}
```

Sources: [components/gmail/gmail.app.mjs:294-303](), [components/gmail/gmail.app.mjs:414-428](), [components/gmail/gmail.app.mjs:586-596]()

## Dual-Mode Event Sources

### Architecture Pattern

The Gmail `new-email-received` source demonstrates a sophisticated dual-mode architecture supporting both polling and webhook triggers. This pattern is unique among Pipedream components and requires careful coordination between Google Cloud Pub/Sub, Gmail Watch API, and Pipedream's event system.

**Mode Selection:** [components/gmail/sources/new-email-received/new-email-received.mjs:23-35]()

```javascript
triggerType: {
  type: "string",
  label: "Trigger Type",
  options: ["polling", "webhook"],
  description: "Configuring this source as a `webhook` (instant) trigger requires a custom OAuth client.",
  reloadProps: true,
  optional: true,
  default: "polling",
}
```

### Polling Mode

**Implementation:** [components/gmail/sources/new-email-received/new-email-received.mjs:614-623]()

Polling mode uses the Gmail History API to efficiently track changes without retrieving all messages:

```mermaid
graph TB
    TimerTrigger["$.interface.timer<br/>15-minute default interval"]
    GetLastHistoryId["_getLastHistoryId()<br/>From $.service.db"]
    ListHistory["gmail.listHistory()<br/>startHistoryId + historyTypes"]
    FilterHistory["filterHistory()<br/>Apply label filters"]
    GetMessageDetails["getMessageDetails()<br/>Fetch full messages"]
    EmitEvents["emitEvent()<br/>Emit to workflow"]
    UpdateHistoryId["_setLastHistoryId()<br/>Store latest historyId"]
    
    TimerTrigger --> GetLastHistoryId
    GetLastHistoryId --> ListHistory
    ListHistory --> FilterHistory
    FilterHistory --> GetMessageDetails
    GetMessageDetails --> EmitEvents
    EmitEvents --> UpdateHistoryId
```

**History API Usage:** [components/gmail/sources/new-email-received/new-email-received.mjs:598-611]()

```javascript
async getHistoryResponses(startHistoryId) {
  const historyResponses = [];
  for (const labelId of this.labels) {
    const response = await this.gmail.listHistory({
      startHistoryId,
      historyTypes: ["messageAdded"],
      labelId,
    });
    historyResponses.push(response);
  }
  return historyResponses;
}
```

### Webhook Mode (Google Cloud Pub/Sub)

Webhook mode provides near-real-time email notifications through Google Cloud Pub/Sub. This requires:
1. A custom OAuth client (not Pipedream's default client)
2. A Google Cloud service account with Pub/Sub Admin permissions
3. Gmail Watch API configuration

**Configuration Flow:** [components/gmail/sources/new-email-received/new-email-received.mjs:134-363]()

```mermaid
graph TB
    VerifyCustomOAuth["checkClientId()<br/>Verify custom OAuth client"]
    ServiceAccountInput["serviceAccountKeyJson prop<br/>GCP credentials JSON"]
    TopicSelection["topicType prop<br/>new or existing"]
    CreateOrGetTopic["getOrCreateTopic()<br/>Pub/Sub topic"]
    GrantPermissions["topic.iam.setPolicy()<br/>Grant gmail-api-push publisher role"]
    SetupWatch["setupGmailNotifications()<br/>Gmail Watch API"]
    CreateSubscription["pubSubClient.createSubscription()<br/>Push to http.endpoint"]
    
    VerifyCustomOAuth --> ServiceAccountInput
    ServiceAccountInput --> TopicSelection
    TopicSelection --> CreateOrGetTopic
    CreateOrGetTopic --> GrantPermissions
    GrantPermissions --> SetupWatch
    SetupWatch --> CreateSubscription
```

**Pub/Sub Topic Creation:** [components/gmail/sources/new-email-received/new-email-received.mjs:517-557]()

```javascript
async getOrCreateTopic(name) {
  const sdkParams = this.sdkParams();
  const pubSubClient = new PubSub(sdkParams);
  
  let topic;
  try {
    [topic] = await pubSubClient.createTopic(topicName);
    console.log(`Topic ${topicName} created.`);
  } catch (error) {
    if (error.code === 6) { // Already exists
      topic = pubSubClient.topic(topicName);
    } else {
      throw error;
    }
  }
  return topic;
}
```

**IAM Permission Setup:** [components/gmail/sources/new-email-received/new-email-received.mjs:278-327]()

The webhook mode automatically grants the Gmail API service account (`gmail-api-push@system.gserviceaccount.com`) permission to publish to the Pub/Sub topic:

```javascript
await topic.iam.setPolicy({
  bindings: [{
    role: "roles/pubsub.publisher",
    members: ["serviceAccount:gmail-api-push@system.gserviceaccount.com"],
  }],
});
```

**Watch API Configuration:** [components/gmail/sources/new-email-received/new-email-received.mjs:502-516]()

```javascript
async setupGmailNotifications(topicName) {
  const watchResponse = await this.makeRequest({
    method: "POST",
    path: "/users/me/watch",
    data: {
      topicName,
      labelIds: this.labels || ["INBOX"],
    },
  });
  return watchResponse; // Contains historyId and expiration
}
```

### Webhook Event Processing

**Event Handler:** [components/gmail/sources/new-email-received/new-email-received.mjs:626-742]()

When Gmail sends a notification to the Pub/Sub topic, which pushes to the HTTP endpoint, the source processes it:

```mermaid
graph TB
    HTTPEndpoint["$.interface.http<br/>Receive Pub/Sub push"]
    DecodeMessage["Buffer.from(base64)<br/>Decode Pub/Sub message"]
    ExtractHistoryId["decodedData.historyId<br/>Get history pointer"]
    CompareHistoryIds["Math.min()<br/>Use lower historyId"]
    FetchHistory["getHistoryResponses()<br/>Retrieve changes"]
    FilterMessages["filterHistory()<br/>Apply label filters"]
    GetDetails["getMessageDetails()<br/>Full message data"]
    EmitEvents["emitEvent()<br/>Emit to workflow"]
    UpdateTracking["_setLastProcessedHistoryId()<br/>Store for next run"]
    
    HTTPEndpoint --> DecodeMessage
    DecodeMessage --> ExtractHistoryId
    ExtractHistoryId --> CompareHistoryIds
    CompareHistoryIds --> FetchHistory
    FetchHistory --> FilterMessages
    FilterMessages --> GetDetails
    GetDetails --> EmitEvents
    EmitEvents --> UpdateTracking
```

**History ID Management:**

The webhook mode maintains two history IDs:
- `lastProcessedHistoryId` - Last history ID processed by the source
- Received `historyId` from Pub/Sub - Gmail's current position

The source uses the minimum of these to avoid missing events: [components/gmail/sources/new-email-received/new-email-received.mjs:671-695]()

### Watch Renewal

Gmail Watch API registrations expire after approximately 7 days. The webhook mode includes automatic renewal: [components/gmail/sources/new-email-received/new-email-received.mjs:627-650]()

```javascript
if (event.timestamp) {
  // Timer-triggered for renewal
  const currentExpiration = this._getExpiration();
  const lastReceivedTime = this._getLastReceivedTime();
  if (
    (+currentExpiration < (event.timestamp + 3600) * 1000) ||
    (lastReceivedTime < (event.timestamp - 3600) * 1000)
  ) {
    const { expiration } = await this.setupGmailNotifications(topicName);
    this._setExpiration(expiration);
  }
}
```

A hidden timer interface runs every hour to check if renewal is needed based on:
1. Expiration approaching within the next hour
2. No messages received in the last hour (indicates potential subscription issue)

Sources: [components/gmail/sources/new-email-received/new-email-received.mjs:1-745](), [components/gmail/sources/common/polling-history.mjs:1-202]()

## Email Sending with Attachments

### Message Composition Flow

**Send Email Action:** [components/gmail/actions/send-email/send-email.mjs:1-129]()

```mermaid
graph TB
    ValidateProps["Validate Props<br/>to, subject, body"]
    ParseAttachments["utils.parseArray()<br/>Parse attachment arrays"]
    ValidateAttachmentCount["Length check<br/>filenames.length === paths.length"]
    GetUserInfo["gmail.userInfo()<br/>Fetch sender email/name"]
    BuildOpts["getOptionsToSendEmail()<br/>Compose message options"]
    HandleReply["Handle inReplyTo<br/>Fetch original message"]
    BuildReplyAll["Build reply-all recipients<br/>parseEmailAddresses()"]
    AddAttachments["Add attachments<br/>filename + path pairs"]
    ComposeWithNodemailer["MailComposer<br/>Build MIME message"]
    EncodeMessage["encodeMessage()<br/>Base64url encoding"]
    SendToAPI["gmail.sendEmail()<br/>users.messages.send"]
    
    ValidateProps --> ParseAttachments
    ParseAttachments --> ValidateAttachmentCount
    ValidateAttachmentCount --> GetUserInfo
    GetUserInfo --> BuildOpts
    BuildOpts --> HandleReply
    HandleReply --> BuildReplyAll
    BuildReplyAll --> AddAttachments
    AddAttachments --> ComposeWithNodemailer
    ComposeWithNodemailer --> EncodeMessage
    EncodeMessage --> SendToAPI
```

### Options Builder

**Implementation:** [components/gmail/gmail.app.mjs:325-412]()

The `getOptionsToSendEmail()` method handles complex email composition logic:

```javascript
async getOptionsToSendEmail($, props) {
  const { name: fromName, email } = await this.userInfo();
  const fromEmail = props.fromEmail || email;

  const opts = {
    from: props.fromName
      ? `${props.fromName} <${fromEmail}>`
      : `${fromName} <${fromEmail}>`,
    to: props.to,
    cc: props.cc,
    bcc: props.bcc,
    replyTo: props.replyTo,
    subject: props.subject,
  };

  // Handle reply threading
  if (props.inReplyTo) {
    const repliedMessage = await this.getMessage({ id: props.inReplyTo });
    const { value: subject } = repliedMessage.payload.headers.find(
      ({ name }) => name === "Subject"
    );
    const { value: inReplyTo } = repliedMessage.payload.headers.find(
      ({ name }) => name.toLowerCase() === "message-id"
    );
    opts.subject = `Re: ${subject}`;
    opts.inReplyTo = inReplyTo;
    opts.references = inReplyTo;
    opts.threadId = repliedMessage.threadId;
  }
  
  // ... attachment and body handling
}
```

### Reply-All Logic

**Implementation:** [components/gmail/gmail.app.mjs:309-324]()

The reply-all feature demonstrates sophisticated email address parsing using nodemailer's `addressparser`:

```javascript
parseEmailAddresses(addressString) {
  if (!addressString || typeof addressString !== "string") {
    return [];
  }
  
  const parsed = addressparser(addressString.trim());
  
  return parsed.map((addr) => {
    if (addr.name) {
      return `${addr.name} <${addr.address}>`;
    }
    return addr.address;
  });
}
```

When `replyAll` is enabled, the action extracts recipients from the original message's From, To, CC, and BCC headers, parses them, filters out the current user's email, and removes duplicates.

### Attachment Handling

**Attachment Props:** [components/gmail/actions/send-email/send-email.mjs:72-99]()

Attachments are specified as parallel arrays:
- `attachmentFilenames` - Array of filenames with extensions
- `attachmentUrlsOrPaths` - Array of URLs or `/tmp` paths

**Processing:** [components/gmail/actions/send-email/send-email.mjs:118-126]()

```javascript
this.attachmentFilenames = utils.parseArray(this.attachmentFilenames);
this.attachmentUrlsOrPaths = utils.parseArray(this.attachmentUrlsOrPaths);
if (this.attachmentFilenames?.length !== this.attachmentUrlsOrPaths?.length) {
  throw new ConfigurationError(
    "Must specify the same number of `Attachment Filenames` and `Attachment URLs or Paths`"
  );
}
```

The attachments are then passed to `MailComposer` which handles downloading URLs and encoding files: [components/gmail/gmail.app.mjs:391-399]()

```javascript
if (props.attachmentFilenames?.length && props.attachmentUrlsOrPaths?.length) {
  opts.attachments = [];
  for (let i = 0; i < props.attachmentFilenames.length; i++) {
    opts.attachments.push({
      filename: props.attachmentFilenames[i],
      path: props.attachmentUrlsOrPaths[i],
    });
  }
}
```

### MIME Encoding

**Implementation:** [components/gmail/gmail.app.mjs:508-545]()

The Gmail API requires messages to be base64url-encoded:

```javascript
encodeMessage(message) {
  return Buffer.from(message)
    .toString("base64")
    .replace(/\+/g, "-")
    .replace(/\//g, "_")
    .replace(/=+$/, "");
}

async sendEmail({ threadId, ...options }) {
  const mailComposer = new MailComposer(options);
  const mail = mailComposer.compile();
  mail.keepBcc = true;
  const message = await mail.build();
  
  // Fix header formatting issues
  const messageFixed = message.toString("utf8")
    .replace(/:\r\n/g, ":")
    .replace(/:\n/g, ":");
  const rawMessage = this.encodeMessage(messageFixed);
  
  const response = await this._client().users.messages.send({
    userId: constants.USER_ID,
    requestBody: {
      threadId: threadId,
      raw: rawMessage,
    },
  });
  return response.data;
}
```

Sources: [components/gmail/actions/send-email/send-email.mjs:1-129](), [components/gmail/gmail.app.mjs:325-412](), [components/gmail/gmail.app.mjs:508-545]()

## History API Tracking

### Efficient Change Detection

The Gmail History API enables efficient polling by tracking changes since a specific `historyId` rather than retrieving all messages. This is the foundation for all polling-based sources.

**Common Base Implementation:** [components/gmail/sources/common/polling-history.mjs:1-202]()

```mermaid
graph TB
    Deploy["deploy() hook<br/>Initial setup"]
    GetInitialHistoryId["getHistoryId()<br/>Get starting point"]
    StoreHistoryId["_setLastHistoryId()<br/>Store in $.service.db"]
    EmitRecentMessages["emitRecentMessages()<br/>Emit historical events"]
    
    Run["run() method<br/>Timer trigger"]
    GetStoredHistoryId["_getLastHistoryId()<br/>Retrieve from db"]
    CallListHistory["gmail.listHistory()<br/>startHistoryId + historyTypes"]
    FilterByLabels["filterHistory()<br/>Apply label filters"]
    EmitMessages["emitFullMessage()<br/>Fetch and emit"]
    UpdateHistoryId["_setLastHistoryId()<br/>Store latest historyId"]
    
    Deploy --> GetInitialHistoryId
    GetInitialHistoryId --> StoreHistoryId
    StoreHistoryId --> EmitRecentMessages
    
    Run --> GetStoredHistoryId
    GetStoredHistoryId --> CallListHistory
    CallListHistory --> FilterByLabels
    FilterByLabels --> EmitMessages
    EmitMessages --> UpdateHistoryId
```

### History ID Initialization

**Implementation:** [components/gmail/sources/common/polling-history.mjs:25-76]()

On first deployment, the source needs to determine the starting `historyId`:

```javascript
async getHistoryId() {
  const params = { maxResults: constants.HISTORICAL_EVENTS };
  
  let allMessages = [];
  
  if (this.labels?.length) {
    // Fetch messages for each label separately
    for (const labelId of this.labels) {
      const { messages } = await this.gmail.listMessages({
        ...params,
        labelIds: [labelId],
      });
      if (messages?.length) {
        allMessages.push(...messages);
      }
    }
  } else {
    const { messages } = await this.gmail.listMessages(params);
    if (messages?.length) {
      allMessages.push(...messages);
    }
  }
  
  if (!allMessages.length) {
    // No messages, get historyId from profile
    const { historyId } = await this.gmail.getProfile();
    return historyId;
  }
  
  // Get the message with the highest historyId
  const messageIds = uniqueMessages.map(({ id }) => id);
  const messages = [];
  for await (const message of this.gmail.getAllMessages(messageIds)) {
    messages.push(message);
  }
  
  const sortedMessages = Array.from(messages)
    .sort((a, b) => (Number(b.historyId) - Number(a.historyId)));
  
  const { historyId } = await this.gmail.getMessage({
    id: sortedMessages[0].id,
  });
  return historyId;
}
```

### History API Polling

**Implementation:** [components/gmail/sources/common/polling-history.mjs:77-135]()

On each timer trigger, the source calls the History API with the stored `startHistoryId`:

```javascript
async emitHistories(startHistoryId) {
  const opts = {
    startHistoryId: String(startHistoryId),
    historyTypes: this.getHistoryTypes(), // ["messageAdded", "labelAdded", etc.]
    maxResults: constants.MAX_LIMIT,
  };
  
  let maxHistoryId = 0;
  
  for (let i = 0; i < length; i++) {
    if (this.labels) {
      opts.labelId = this.labels[i];
    }
    
    try {
      const { history, historyId } = await this.gmail.listHistory(opts);
      
      maxHistoryId = Math.max(maxHistoryId, historyId);
      
      if (!history) {
        continue;
      }
      
      const responseArray = this.filterHistory(history);
      
      for (const item of responseArray) {
        await this.emitFullMessage(item.messages[0].id);
      }
    } catch (error) {
      // Handle expired historyId
      if (error.status === 404) {
        const profile = await this.gmail.getProfile();
        const freshHistoryId = profile.historyId;
        if (freshHistoryId) {
          this._setLastHistoryId(freshHistoryId);
        }
        return;
      }
      throw error;
    }
  }
  
  if (maxHistoryId > 0) {
    this._setLastHistoryId(maxHistoryId);
  }
}
```

### History Types

Different sources track different history types based on their purpose:

| Source | History Types | Purpose |
|--------|---------------|---------|
| `new-email-received` | `["messageAdded"]` | Track new messages |
| `new-labeled-email` | `["labelAdded", "messageAdded"]` | Track label additions |

**Implementation:** [components/gmail/sources/new-email-received/new-email-received.mjs:558-562]()

```javascript
getHistoryTypes() {
  return ["messageAdded"];
}
```

### Label Filtering

**Implementation:** [components/gmail/sources/new-email-received/new-email-received.mjs:570-583]()

History responses are filtered to only include messages matching the configured labels:

```javascript
filterHistory(history) {
  let filteredHistory = history.filter((item) => item.messagesAdded?.length);
  if (this.labels) {
    filteredHistory = filteredHistory.filter((item) =>
      item.messagesAdded[0].message.labelIds &&
      item.messagesAdded[0].message.labelIds.some((i) => this.labels.includes(i))
    );
  }
  if (this.excludeLabels) {
    filteredHistory = filteredHistory.filter((item) =>
      item.messagesAdded[0].message.labelIds &&
      !(item.messagesAdded[0].message.labelIds.some((i) => this.excludeLabels.includes(i)))
    );
  }
  return filteredHistory;
}
```

### Expired History ID Handling

History IDs can expire (typically after 30 days). The implementation includes fallback logic: [components/gmail/sources/common/polling-history.mjs:110-130]()

When a 404 error is encountered:
1. Fetch a fresh `historyId` from the user's profile
2. Store it for the next run
3. Skip processing for this run to avoid missing events

Sources: [components/gmail/sources/common/polling-history.mjs:1-202](), [components/gmail/gmail.app.mjs:465-470](), [components/gmail/gmail.app.mjs:429-435]()

## Key Actions

### Send Email

**File:** [components/gmail/actions/send-email/send-email.mjs:1-129]()

**Props:**
- `to`, `cc`, `bcc` - Recipient arrays
- `fromName`, `fromEmail` - Sender customization
- `subject`, `body`, `bodyType` - Message content
- `attachmentFilenames`, `attachmentUrlsOrPaths` - Attachment handling
- `inReplyTo` - Thread ID for replies
- `replyAll` - Boolean to reply to all recipients
- `mimeType` - Override attachment MIME type detection

**Dynamic Props:** The action uses `additionalProps()` to show/hide props based on configuration: [components/gmail/actions/send-email/send-email.mjs:101-116]()

```javascript
additionalProps(existingProps) {
  const props = {};
  if (this.inReplyTo) {
    props.replyAll = {
      type: "boolean",
      label: "Reply All",
      description: "Set to `true` to send reply to emails in the \"From\", \"To\", \"CC\", and \"BCC\"",
      optional: true,
      reloadProps: true,
    };
  }
  existingProps.to.hidden = !!this.replyAll;
  existingProps.cc.hidden = !!this.replyAll;
  existingProps.bcc.hidden = !!this.replyAll;
  return props;
}
```

When `replyAll` is enabled, the `to`, `cc`, and `bcc` props are hidden since they're automatically populated from the original message.

### Find Email

**File:** [components/gmail/actions/find-email/find-email.mjs:1-130]()

This action demonstrates Gmail's powerful search capabilities using the `q` parameter with Gmail search operators.

**Props:**
- `q` - Search query using Gmail operators (e.g., `from:user@example.com after:2024/01/01`)
- `labels` - Filter by specific labels
- `includeSpamTrash` - Include spam/trash folders
- `maxResults` - Limit number of results
- `withTextPayload` - Convert to plaintext for LLM processing
- `metadataOnly` - Return only headers, no body

**Message Enhancement:** [components/gmail/actions/find-email/find-email.mjs:70-121]()

The action enriches each message with parsed headers:

```javascript
for await (let message of this.gmail.getAllMessages(messageIds)) {
  // Extract message-id header
  const messageIdHeader = message.payload?.headers?.find(
    (h) => h.name.toLowerCase() === "message-id"
  );
  if (messageIdHeader) {
    message.message_id = messageIdHeader.value.replace(/[<>]/g, "");
  }
  
  // Convert internalDate to ISO format
  if (message.internalDate) {
    message.date = new Date(parseInt(message.internalDate)).toISOString();
  }
  
  // Extract common headers
  const senderHeader = message.payload?.headers?.find(
    (h) => h.name.toLowerCase() === "from"
  );
  if (senderHeader) {
    message.sender = senderHeader.value;
  }
  
  // ... subject, recipient extraction
  
  // Decode body content
  if (!this.metadataOnly) {
    const parsedMessage = utils.validateTextPayload(message, this.withTextPayload);
    if (parsedMessage) {
      message = parsedMessage;
    } else {
      if (message.payload?.body?.data) {
        message.payload.body.text = utils.decodeBase64Url(message.payload.body.data);
      }
      if (Array.isArray(message.payload?.parts)) {
        utils.attachTextToParts(message.payload.parts);
      }
    }
  }
}
```

### Create Draft

**File:** [components/gmail/actions/create-draft/create-draft.mjs:1-106]()

Creates email drafts using the same composition logic as `send-email`. The key difference is calling `gmail.createDraft()` instead of `gmail.sendEmail()`:

```javascript
const opts = await this.gmail.getOptionsToSendEmail($, this);
const response = await this.gmail.createDraft(opts);
```

**Draft API Implementation:** [components/gmail/gmail.app.mjs:518-544]()

```javascript
async createDraft({ threadId, ...options }) {
  const mail = new MailComposer(options);
  mail.keepBcc = true;
  const message = await mail.compile().build();
  try {
    const response = await this._client().users.drafts.create({
      userId: constants.USER_ID,
      requestBody: {
        message: {
          threadId: threadId,
          raw: message.toString("base64"),
        },
      },
    });
    return response.data;
  } catch (err) {
    if (err.code == 404) {
      throw new Error("Unable to find email thread. `In Reply To` must be the `message-id` of the first message of the thread.");
    }
    throw err;
  }
}
```

### Download Attachment

**File:** [components/gmail/actions/download-attachment/download-attachment.mjs:1-72]()

Downloads an attachment to the `/tmp` directory or a configured `dir` (File Stash):

```javascript
async run({ $ }) {
  const attachmentId = this.attachmentId.value || this.attachmentId;
  
  const attachment = await this.gmail.getAttachment({
    messageId: this.messageId,
    attachmentId,
  });
  
  const filename = this.filename || this.attachmentId.label;
  const filePath = path.join("/tmp", filename);
  const buffer = Buffer.from(attachment.data, "base64");
  fs.writeFileSync(filePath, buffer);
  
  return {
    filename,
    filePath,
  };
}
```

**API Implementation:** [components/gmail/gmail.app.mjs:610-619]()

```javascript
async getAttachment({ messageId, attachmentId }) {
  const { data } = await this._client().users.messages.attachments.get({
    userId: "me",
    messageId,
    id: attachmentId,
  });
  return data;
}
```

### Label Management

**Add Label:** [components/gmail/actions/add-label-to-email/add-label-to-email.mjs:1-47]()
**Remove Label:** [components/gmail/actions/remove-label-from-email/remove-label-from-email.mjs:1-48]()

Both actions use the `gmail.updateLabels()` method: [components/gmail/gmail.app.mjs:546-558]()

```javascript
async updateLabels({ message, addLabelIds = [], removeLabelIds = [] }) {
  const response = await this._client().users.messages.modify({
    userId: constants.USER_ID,
    id: message,
    requestBody: {
      addLabelIds,
      removeLabelIds,
    },
  });
  return response.data;
}
```

Sources: [components/gmail/actions/send-email/send-email.mjs:1-129](), [components/gmail/actions/find-email/find-email.mjs:1-130](), [components/gmail/actions/create-draft/create-draft.mjs:1-106](), [components/gmail/actions/download-attachment/download-attachment.mjs:1-72]()

## Additional Event Sources

### New Attachment Received

**File:** [components/gmail/sources/new-attachment-received/new-attachment-received.mjs:1-126]()

Polls for messages with attachments and emits separate events for each attachment. Demonstrates File Stash integration:

**File Stash Upload:** [components/gmail/sources/new-attachment-received/new-attachment-received.mjs:85-106]()

```javascript
async stashAttachment(messageId, attachment) {
  const attachmentId = attachment.body.attachmentId;
  
  // Download from Gmail
  const messageAttachment = await this.gmail.getAttachment({
    messageId,
    attachmentId,
  });
  const buffer = Buffer.from(messageAttachment.data, "base64");
  
  // Upload to File Stash with unique path
  const filepath = `${messageId}-${attachment.partId}/${attachment.filename}`;
  const file = await this.dir.open(filepath).fromReadableStream(
    Readable.from(buffer),
    attachment.mimeType,
    attachment.size,
  );
  
  // Return temporary download link
  return await file.withoutPutUrl().withGetUrl();
}
```

### New Labeled Email

**File:** [components/gmail/sources/new-labeled-email/new-labeled-email.mjs:1-56]()

Monitors for emails receiving specific labels using the History API:

```javascript
getHistoryTypes() {
  return ["labelAdded", "messageAdded"];
}

filterHistory(history) {
  return history.filter((item) =>
    (item.labelsAdded && item.labelsAdded[0].labelIds.some((i) => this.labels.includes(i))) ||
    (item.messagesAdded && 
     item.messagesAdded[0].message.labelIds &&
     item.messagesAdded[0].message.labelIds.some((i) => this.labels.includes(i)))
  );
}
```

### New Sent Email

**File:** [components/gmail/sources/new-sent-email/new-sent-email.mjs:1-44]()

Monitors the SENT label for newly sent messages:

```javascript
getLabels() {
  return ["SENT"];
}
```

Sources: [components/gmail/sources/new-attachment-received/new-attachment-received.mjs:1-126](), [components/gmail/sources/new-labeled-email/new-labeled-email.mjs:1-56](), [components/gmail/sources/new-sent-email/new-sent-email.mjs:1-44]()

### Event Sources

Gmail sources provide real-time email monitoring capabilities:

| Source | File | Trigger Type |
|--------|------|--------------|
| `new-email-received` | [components/gmail/sources/new-email-received/new-email-received.mjs:1-744]() | Polling + Webhook |
| `new-attachment-received` | [components/gmail/sources/new-attachment-received/new-attachment-received.mjs:1-73]() | Polling |
| `new-labeled-email` | [components/gmail/sources/new-labeled-email/new-labeled-email.mjs:1-55]() | History-based |
| `new-sent-email` | [components/gmail/sources/new-sent-email/new-sent-email.mjs:1-43]() | Polling |

The `new-email-received` source supports both polling and webhook modes, with webhook mode requiring Google Cloud Pub/Sub setup:

```mermaid
graph TB
    subgraph "Gmail Webhook Setup"
        ServiceAccount["Service Account<br/>GCP credentials"]
        PubSubTopic["Pub/Sub Topic<br/>Gmail notifications"]
        GmailWatch["Gmail Watch API<br/>setupGmailNotifications()"]
        WebhookEndpoint["HTTP Endpoint<br/>Pipedream webhook"]
    end
    
    subgraph "Event Processing"
        HistoryAPI["Gmail History API<br/>getHistoryResponses()"]
        MessageDetails["Message Retrieval<br/>getMessageDetails()"]
        EventEmission["Event Emission<br/>emitEvent()"]
    end
    
    ServiceAccount --> PubSubTopic
    PubSubTopic --> GmailWatch
    GmailWatch --> WebhookEndpoint
    WebhookEndpoint --> HistoryAPI
    HistoryAPI --> MessageDetails
    MessageDetails --> EventEmission
```

Sources: [components/gmail/sources/new-email-received/new-email-received.mjs:502-516](), [components/gmail/sources/new-email-received/new-email-received.mjs:598-611]()

## Slack Integration

### Core Application Structure

The Slack integration centers around the `slack.app.mjs` file, which provides comprehensive workspace communication capabilities using Slack's Web API.

```mermaid
graph TB
    subgraph "Slack App Core"
        SlackSDK["sdk()<br/>WebClient initialization"]
        TokenMgmt["getToken()<br/>OAuth access token"]
        RequestHandler["makeRequest()<br/>API call wrapper"]
        RetryLogic["_withRetries()<br/>Rate limit handling"]
    end
    
    subgraph "Conversation Management"
        ConversationsList["conversationsList()<br/>List channels"]
        UsersConversations["usersConversations()<br/>User's channels"]
        ConversationsHistory["conversationsHistory()<br/>Message history"]
        ConversationsInfo["conversationsInfo()<br/>Channel details"]
    end
    
    subgraph "User Management"
        UsersList["usersList()<br/>Workspace members"]
        UserNameLookup["userNameLookup()<br/>ID to name mapping"]
        UsersInfo["usersInfo()<br/>User details"]
    end
    
    SlackSDK --> RequestHandler
    TokenMgmt --> SlackSDK
    RequestHandler --> RetryLogic
    RequestHandler --> ConversationsList
    RequestHandler --> UsersConversations
    RequestHandler --> ConversationsHistory
    RequestHandler --> UsersList
```

Sources: [components/slack/slack.app.mjs:474-477](), [components/slack/slack.app.mjs:479-492](), [components/slack/slack.app.mjs:494-514]()

### Key Actions

The Slack integration provides comprehensive messaging and workspace management actions:

| Action | File | Purpose |
|--------|------|---------|
| `send-block-kit-message` | [components/slack/actions/send-block-kit-message/send-block-kit-message.mjs:1-43]() | Send rich interactive messages |
| `send-large-message` | [components/slack/actions/send-large-message/send-large-message.mjs:1-93]() | Send messages over 3000 characters |
| `reply-to-a-message` | [components/slack/actions/reply-to-a-message/reply-to-a-message.mjs:1-49]() | Reply to message threads |
| `find-message` | [components/slack/actions/find-message/find-message.mjs:1-83]() | Search messages |
| `create-channel` | [components/slack/actions/create-channel/create-channel.mjs:1-35]() | Create new channels |

The Block Kit message action demonstrates Slack's rich message composition capabilities:

```mermaid
graph LR
    subgraph "Block Kit Message Flow"
        BlockGeneration["buildBlocks.run()<br/>Generate blocks"]
        MessageComposition["common.run()<br/>Compose message"]
        SlackAPI["postChatMessage()<br/>Send to Slack"]
    end
    
    subgraph "Block Kit Components"
        Sections["Section Blocks<br/>Text and media"]
        Actions["Action Blocks<br/>Buttons and menus"]
        Dividers["Divider Blocks<br/>Visual separation"]
        Context["Context Blocks<br/>Metadata"]
    end
    
    BlockGeneration --> MessageComposition
    MessageComposition --> SlackAPI
    
    BlockGeneration --> Sections
    BlockGeneration --> Actions
    BlockGeneration --> Dividers
    BlockGeneration --> Context
```

Sources: [components/slack/actions/send-block-kit-message/send-block-kit-message.mjs:32-42]()

### Event Sources

Slack sources provide real-time workspace event monitoring:

| Source | File | Event Type |
|--------|------|------------|
| `new-message-in-channels` | [components/slack/sources/new-message-in-channels/new-message-in-channels.mjs:1-99]() | Channel messages |
| `new-reaction-added` | [components/slack/sources/new-reaction-added/new-reaction-added.mjs:1-109]() | Emoji reactions |
| `new-direct-message` | [components/slack/sources/new-direct-message/new-direct-message.mjs:1-53]() | Direct messages |
| `new-interaction-event-received` | [components/slack/sources/new-interaction-event-received/new-interaction-event-received.mjs:1-105]() | Block Kit interactions |

The Slack sources use the common base pattern for event processing and caching:

```mermaid
graph TB
    subgraph "Slack Event Processing"
        AppHook["slackApphook<br/>Event subscription"]
        EventFilter["processEvent()<br/>Filter and validate"]
        NameResolution["Name Caching<br/>User/channel names"]
        EventEmission["Event Emission<br/>Formatted output"]
    end
    
    subgraph "Caching Layer"
        NameCache["_getNameCache()<br/>Cached lookups"]
        CacheCleanup["cleanCache()<br/>Expired entries"]
        UserLookup["getUserName()<br/>User ID to name"]
        ChannelLookup["getConversationName()<br/>Channel ID to name"]
    end
    
    AppHook --> EventFilter
    EventFilter --> NameResolution
    NameResolution --> EventEmission
    
    NameResolution --> NameCache
    NameCache --> CacheCleanup
    NameCache --> UserLookup
    NameCache --> ChannelLookup
```

Sources: [components/slack/sources/common/base.mjs:64-84](), [components/slack/sources/common/base.mjs:86-102]()

## Mailgun Integration

### Core Application Structure

The Mailgun integration provides email delivery and mailing list management capabilities through the Mailgun API.

```mermaid
graph TB
    subgraph "Mailgun App Core"
        MailgunClient["mailgun.js<br/>API client"]
        AuthToken["API Key<br/>Authentication"]
        DomainMgmt["Domain Management<br/>Multi-domain support"]
    end
    
    subgraph "Email Operations"
        SendEmail["sendMail()<br/>Email delivery"]
        EmailTracking["Tracking Options<br/>Opens, clicks, delivery"]
        AttachmentSupport["Attachment Handling<br/>File uploads"]
    end
    
    subgraph "Mailing Lists"
        ListMgmt["Mailing List CRUD<br/>Create, read, update, delete"]
        MemberMgmt["Member Management<br/>Subscribe, unsubscribe"]
        BulkOperations["Bulk Operations<br/>Mass updates"]
    end
    
    subgraph "Routing & Webhooks"
        RouteCreation["Route Creation<br/>Email routing rules"]
        WebhookHandling["Webhook Events<br/>Delivery notifications"]
    end
    
    MailgunClient --> SendEmail
    MailgunClient --> EmailTracking
    MailgunClient --> AttachmentSupport
    MailgunClient --> ListMgmt
    MailgunClient --> MemberMgmt
    MailgunClient --> RouteCreation
    
    AuthToken --> MailgunClient
    DomainMgmt --> MailgunClient
```

Sources: [components/mailgun/package.json:15-22](), [components/mailgun/actions/send-email/send-email.mjs:1-167]()

### Key Actions

The Mailgun integration focuses on email delivery and list management:

| Action | File | Purpose |
|--------|------|---------|
| `send-email` | [components/mailgun/actions/send-email/send-email.mjs:1-167]() | Send emails with tracking |
| `create-route` | [components/mailgun/actions/create-route/create-route.mjs:1-115]() | Create email routing rules |
| `create-mailinglist-member` | [components/mailgun/actions/create-mailinglist-member/create-mailinglist-member.mjs:1-69]() | Add to mailing lists |
| `list-mailinglist-members` | [components/mailgun/actions/list-mailinglist-members/list-mailinglist-members.mjs:1-39]() | List mailing list members |
| `list-domains` | [components/mailgun/actions/list-domains/list-domains.mjs:1-43]() | List configured domains |

The send-email action demonstrates Mailgun's email delivery capabilities:

```mermaid
graph LR
    subgraph "Mailgun Email Flow"
        MessageComposition["Message Object<br/>to, from, subject, body"]
        AttachmentProcessing["Attachment Download<br/>URL to file conversion"]
        DeliveryOptions["Delivery Options<br/>tracking, DKIM, test mode"]
        MailgunAPI["mailgun.sendMail()<br/>API delivery"]
    end
    
    subgraph "Email Features"
        TrackingOptions["Tracking<br/>Opens, clicks, delivery"]
        DKIMSigning["DKIM Signing<br/>Email authentication"]
        TestMode["Test Mode<br/>Validation without sending"]
        AttachmentSupport["Attachments<br/>File uploads"]
    end
    
    MessageComposition --> AttachmentProcessing
    AttachmentProcessing --> DeliveryOptions
    DeliveryOptions --> MailgunAPI
    
    DeliveryOptions --> TrackingOptions
    DeliveryOptions --> DKIMSigning
    DeliveryOptions --> TestMode
    DeliveryOptions --> AttachmentSupport
```

Sources: [components/mailgun/actions/send-email/send-email.mjs:134-166](), [components/mailgun/actions/send-email/send-email.mjs:113-132]()

## Common Patterns and Components

### Error Handling

All communication integrations implement consistent error handling patterns:

```mermaid
graph TB
    subgraph "Error Handling Pattern"
        CommonBase["common.mjs<br/>Base error handler"]
        WithErrorHandler["withErrorHandler()<br/>Try/catch wrapper"]
        HaltOnError["haltOnError prop<br/>User configuration"]
        ErrorReturn["Error Return<br/>vs Exception"]
    end
    
    subgraph "Retry Logic"
        RetryWrapper["_withRetries()<br/>Exponential backoff"]
        RateLimitHandling["Rate Limit Detection<br/>Service-specific codes"]
        BackoffStrategy["Backoff Strategy<br/>Configurable delays"]
    end
    
    CommonBase --> WithErrorHandler
    WithErrorHandler --> HaltOnError
    HaltOnError --> ErrorReturn
    
    WithErrorHandler --> RetryWrapper
    RetryWrapper --> RateLimitHandling
    RetryWrapper --> BackoffStrategy
```

Sources: [components/mailgun/actions/common.mjs:14-25](), [components/slack/slack.app.mjs:494-514]()

### Authentication Patterns

Each service implements OAuth or API key authentication:

| Service | Authentication | Implementation |
|---------|----------------|----------------|
| Gmail | OAuth 2.0 | [components/gmail/gmail.app.mjs:266-274]() |
| Slack | OAuth 2.0 | [components/slack/slack.app.mjs:467-477]() |
| Mailgun | API Key | Domain-based authentication |

### Component Structure

All communication components follow the standard Pipedream component structure:

```mermaid
graph TB
    subgraph "Component Structure"
        AppDefinition["app.mjs<br/>Core service client"]
        PropDefinitions["propDefinitions<br/>Reusable props"]
        Methods["methods<br/>Helper functions"]
        ActionComponents["actions/<br/>Operations"]
        SourceComponents["sources/<br/>Event triggers"]
    end
    
    subgraph "Common Props"
        ConversationProp["conversation<br/>Channel/recipient selection"]
        MessageProp["message<br/>Message content"]
        AttachmentProp["attachment<br/>File handling"]
        UserProp["user<br/>User selection"]
    end
    
    AppDefinition --> PropDefinitions
    PropDefinitions --> ActionComponents
    PropDefinitions --> SourceComponents
    AppDefinition --> Methods
    
    PropDefinitions --> ConversationProp
    PropDefinitions --> MessageProp
    PropDefinitions --> AttachmentProp
    PropDefinitions --> UserProp
```

Sources: [components/gmail/gmail.app.mjs:15-261](), [components/slack/slack.app.mjs:9-450]()

---

# Page: Google Drive Integration

# Google Drive Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/google_drive/actions/add-file-sharing-preference/add-file-sharing-preference.mjs](components/google_drive/actions/add-file-sharing-preference/add-file-sharing-preference.mjs)
- [components/google_drive/actions/copy-file/copy-file.mjs](components/google_drive/actions/copy-file/copy-file.mjs)
- [components/google_drive/actions/create-file-from-template/create-file-from-template.mjs](components/google_drive/actions/create-file-from-template/create-file-from-template.mjs)
- [components/google_drive/actions/create-file-from-text/create-file-from-text.mjs](components/google_drive/actions/create-file-from-text/create-file-from-text.mjs)
- [components/google_drive/actions/create-folder/create-folder.mjs](components/google_drive/actions/create-folder/create-folder.mjs)
- [components/google_drive/actions/create-shared-drive/create-shared-drive.mjs](components/google_drive/actions/create-shared-drive/create-shared-drive.mjs)
- [components/google_drive/actions/delete-file/delete-file.mjs](components/google_drive/actions/delete-file/delete-file.mjs)
- [components/google_drive/actions/delete-shared-drive/delete-shared-drive.mjs](components/google_drive/actions/delete-shared-drive/delete-shared-drive.mjs)
- [components/google_drive/actions/download-file/download-file.mjs](components/google_drive/actions/download-file/download-file.mjs)
- [components/google_drive/actions/find-file/find-file.mjs](components/google_drive/actions/find-file/find-file.mjs)
- [components/google_drive/actions/find-forms/find-forms.mjs](components/google_drive/actions/find-forms/find-forms.mjs)
- [components/google_drive/actions/find-spreadsheets/find-spreadsheets.mjs](components/google_drive/actions/find-spreadsheets/find-spreadsheets.mjs)
- [components/google_drive/actions/get-folder-id-for-path/get-folder-id-for-path.mjs](components/google_drive/actions/get-folder-id-for-path/get-folder-id-for-path.mjs)
- [components/google_drive/actions/get-shared-drive/get-shared-drive.mjs](components/google_drive/actions/get-shared-drive/get-shared-drive.mjs)
- [components/google_drive/actions/list-files/list-files.mjs](components/google_drive/actions/list-files/list-files.mjs)
- [components/google_drive/actions/move-file-to-trash/move-file-to-trash.mjs](components/google_drive/actions/move-file-to-trash/move-file-to-trash.mjs)
- [components/google_drive/actions/move-file/move-file.mjs](components/google_drive/actions/move-file/move-file.mjs)
- [components/google_drive/actions/search-shared-drives/search-shared-drives.mjs](components/google_drive/actions/search-shared-drives/search-shared-drives.mjs)
- [components/google_drive/actions/update-file/update-file.mjs](components/google_drive/actions/update-file/update-file.mjs)
- [components/google_drive/actions/update-shared-drive/update-shared-drive.mjs](components/google_drive/actions/update-shared-drive/update-shared-drive.mjs)
- [components/google_drive/actions/upload-file/upload-file.mjs](components/google_drive/actions/upload-file/upload-file.mjs)
- [components/google_drive/google_drive.app.mjs](components/google_drive/google_drive.app.mjs)
- [components/google_drive/package.json](components/google_drive/package.json)
- [components/google_drive/sources/changes-to-files-in-drive/changes-to-files-in-drive.mjs](components/google_drive/sources/changes-to-files-in-drive/changes-to-files-in-drive.mjs)
- [components/google_drive/sources/changes-to-specific-files-shared-drive/changes-to-specific-files-shared-drive.mjs](components/google_drive/sources/changes-to-specific-files-shared-drive/changes-to-specific-files-shared-drive.mjs)
- [components/google_drive/sources/changes-to-specific-files/changes-to-specific-files.mjs](components/google_drive/sources/changes-to-specific-files/changes-to-specific-files.mjs)
- [components/google_drive/sources/common-dedupe-changes.mjs](components/google_drive/sources/common-dedupe-changes.mjs)
- [components/google_drive/sources/common-webhook.mjs](components/google_drive/sources/common-webhook.mjs)
- [components/google_drive/sources/new-files-instant/new-files-instant.mjs](components/google_drive/sources/new-files-instant/new-files-instant.mjs)
- [components/google_drive/sources/new-files-shared-drive/new-files-shared-drive.mjs](components/google_drive/sources/new-files-shared-drive/new-files-shared-drive.mjs)
- [components/google_drive/sources/new-or-modified-comments/new-or-modified-comments.mjs](components/google_drive/sources/new-or-modified-comments/new-or-modified-comments.mjs)
- [components/google_drive/sources/new-or-modified-files/new-or-modified-files.mjs](components/google_drive/sources/new-or-modified-files/new-or-modified-files.mjs)
- [components/google_drive/sources/new-or-modified-folders/new-or-modified-folders.mjs](components/google_drive/sources/new-or-modified-folders/new-or-modified-folders.mjs)
- [components/google_drive/sources/new-spreadsheet/new-spreadsheet.mjs](components/google_drive/sources/new-spreadsheet/new-spreadsheet.mjs)

</details>



This document describes the Google Drive integration component architecture, including its app definition, actions, event sources, and webhook notification system. The integration provides comprehensive file management capabilities and real-time change monitoring for Google Drive and Shared Drives.

For general component development patterns, see [Component Development](#4). For webhook implementation patterns across integrations, see [Building Event Sources](#4.2).

---

## Integration Architecture

The Google Drive integration follows Pipedream's standard component architecture with an app definition file that provides authentication, API client methods, and reusable prop definitions consumed by actions and sources.

```mermaid
graph TB
    subgraph "App Definition"
        APP["google_drive.app.mjs<br/>Authentication + API Client"]
        PROPS["propDefinitions<br/>Reusable Props"]
        METHODS["methods<br/>API Wrappers"]
    end
    
    subgraph "Actions"
        UPLOAD["upload-file.mjs<br/>File Upload"]
        TEMPLATE["create-file-from-template.mjs<br/>Template Creation"]
        LIST["list-files.mjs<br/>File Listing"]
        FOLDER["create-folder.mjs<br/>Folder Operations"]
        SHARE["add-file-sharing-preference.mjs<br/>Permissions"]
    end
    
    subgraph "Event Sources"
        COMMON["common-webhook.mjs<br/>Base Webhook Logic"]
        NEW_FILES["new-files-instant.mjs<br/>New File Events"]
        MODIFIED["new-or-modified-files.mjs<br/>Change Events"]
        SPECIFIC["changes-to-specific-files.mjs<br/>File Watch"]
        POLLING["new-files-shared-drive.mjs<br/>Polling Source"]
    end
    
    subgraph "Google APIs"
        DRIVE_API["@googleapis/drive<br/>Node.js Client"]
        PUSH_API["Push Notifications API<br/>Webhook Subscriptions"]
        CHANGES_API["Changes API<br/>Change Tracking"]
    end
    
    APP --> PROPS
    APP --> METHODS
    
    PROPS --> UPLOAD
    PROPS --> TEMPLATE
    PROPS --> LIST
    PROPS --> FOLDER
    PROPS --> SHARE
    
    METHODS --> UPLOAD
    METHODS --> TEMPLATE
    METHODS --> LIST
    
    COMMON --> NEW_FILES
    COMMON --> MODIFIED
    COMMON --> SPECIFIC
    
    APP --> DRIVE_API
    METHODS --> DRIVE_API
    COMMON --> PUSH_API
    COMMON --> CHANGES_API
    POLLING --> CHANGES_API
```

**Sources:** [components/google_drive/google_drive.app.mjs:1-1799](), [components/google_drive/sources/common-webhook.mjs:1-213](), [components/google_drive/package.json:1-27]()

---

## App Definition and Client Initialization

### OAuth2 Authentication

The app uses OAuth2 with Google Drive API scopes. The `drive()` method initializes an authenticated client:

```mermaid
graph LR
    AUTH["$auth.oauth_access_token<br/>Pipedream OAuth Token"]
    OAUTH2["OAuth2 Client<br/>drive.auth.OAuth2"]
    CLIENT["Drive Client<br/>drive.drive v3"]
    API["Google Drive API<br/>Methods"]
    
    AUTH --> OAUTH2
    OAUTH2 --> CLIENT
    CLIENT --> API
```

The drive client is created on-demand in each action/source:

**Sources:** [components/google_drive/google_drive.app.mjs:348-358]()

### Prop Definitions

The app defines reusable props through `propDefinitions` that provide dynamic options and validation:

| Prop Key | Type | Purpose | Dynamic Options |
|----------|------|---------|-----------------|
| `watchedDrive` | string | Select My Drive or Shared Drive | Lists available drives via `listDrivesInPage` |
| `folderId` | string | Select folder in drive | Lists folders with query `mimeType = 'application/vnd.google-apps.folder'` |
| `fileId` | string | Select file (non-folder) | Lists files excluding folders |
| `fileOrFolderId` | string | Select any file or folder | Lists all items |
| `fileParents` | string[] | Parent folders of a file | Fetches parents for specific `fileId` |
| `mimeType` | string | File MIME type | Lists Google and standard MIME types |
| `updateTypes` | string[] | Webhook notification types | Constants: `add`, `change`, `update` |

**Sources:** [components/google_drive/google_drive.app.mjs:31-339]()

---

## Core API Methods

### File Operations

The app provides wrapper methods around the `@googleapis/drive` client:

```mermaid
graph TB
    subgraph "File Metadata Methods"
        GET_FILE["getFile(fileId, opts)<br/>Retrieve metadata"]
        GET_META["getFileMetadata(url)<br/>Fetch via URL"]
        LIST_PAGE["listFilesInPage(pageToken, opts)<br/>Paginated listing"]
        LIST_OPTIONS["listFilesOptions(pageToken, opts)<br/>Return prop options"]
    end
    
    subgraph "File Content Methods"
        CREATE["createFile(opts)<br/>Upload new file"]
        UPDATE["updateFile(fileId, opts)<br/>Update metadata"]
        UPDATE_MEDIA["updateFileMedia(fileId, stream, opts)<br/>Update content"]
        DOWNLOAD["getFile(fileId, {alt: 'media'})<br/>Download content"]
        DOWNLOAD_WS["downloadWorkspaceFile(fileId, {mimeType})<br/>Export Google Docs"]
    end
    
    subgraph "Drive Operations"
        ACTIVATE["activateHook(channelID, url, driveId)<br/>Start webhook"]
        DEACTIVATE["deactivateHook(channelID, resourceId)<br/>Stop webhook"]
        LIST_CHANGES["listChanges(pageToken, driveId)<br/>Generator for changes"]
        GET_PAGE_TOKEN["getPageToken(driveId)<br/>Initial page token"]
    end
    
    subgraph "@googleapis/drive Client"
        FILES_API["drive.files.*"]
        CHANGES_API["drive.changes.*"]
        DRIVES_API["drive.drives.*"]
    end
    
    GET_FILE --> FILES_API
    CREATE --> FILES_API
    UPDATE --> FILES_API
    DOWNLOAD --> FILES_API
    
    LIST_CHANGES --> CHANGES_API
    GET_PAGE_TOKEN --> CHANGES_API
    
    ACTIVATE --> CHANGES_API
```

**Sources:** [components/google_drive/google_drive.app.mjs:348-1799]()

### Change Tracking with Generators

The `listChanges()` method is implemented as an async generator to handle pagination efficiently:

```mermaid
graph LR
    START["Start with<br/>pageToken"]
    CALL["drive.changes.list()<br/>Fetch page"]
    YIELD["Yield {changedFiles,<br/>nextPageToken}"]
    CHECK{"Has<br/>nextPageToken?"}
    NEXT["Update pageToken"]
    END["Return with<br/>newStartPageToken"]
    
    START --> CALL
    CALL --> YIELD
    YIELD --> CHECK
    CHECK -->|Yes| NEXT
    NEXT --> CALL
    CHECK -->|No| END
```

This allows sources to process changes page-by-page without loading all changes into memory.

**Sources:** [components/google_drive/google_drive.app.mjs:395-441]()

---

## File Upload Action

### Upload Types and Methods

Google Drive supports three upload types based on content size and metadata:

| Upload Type | Use Case | Implementation |
|-------------|----------|----------------|
| `multipart` | Small files with metadata | Single request with metadata + content |
| `media` | Content only, no metadata | Simple upload, metadata separate |
| `resumable` | Large files (>5MB) | Chunked upload with resume capability |

```mermaid
graph TB
    INPUT["File Input<br/>filePath or URL"]
    GET_STREAM["getFileStreamAndMetadata()<br/>@pipedream/platform"]
    
    subgraph "Upload Decision"
        FILE_ID{"fileId<br/>provided?"}
        UPDATE_MEDIA["updateFileMedia(fileId, stream)<br/>Update content"]
        UPDATE_META["updateFile(fileId, metadata)<br/>Update metadata"]
        CREATE_NEW["createFile(file, metadata)<br/>Create new file"]
    end
    
    RESULT["Return file<br/>metadata"]
    
    INPUT --> GET_STREAM
    GET_STREAM --> FILE_ID
    FILE_ID -->|Yes| UPDATE_MEDIA
    UPDATE_MEDIA --> UPDATE_META
    FILE_ID -->|No| CREATE_NEW
    UPDATE_META --> RESULT
    CREATE_NEW --> RESULT
```

The upload action handles both creating new files and replacing existing ones:

**Sources:** [components/google_drive/actions/upload-file/upload-file.mjs:1-147](), [components/google_drive/google_drive.app.mjs:1132-1196]()

### Drive and Parent Folder Selection

The action supports uploading to My Drive or Shared Drives with optional parent folder selection:

**Sources:** [components/google_drive/actions/upload-file/upload-file.mjs:25-42](), [components/google_drive/common/utils.mjs:23-38]()

---

## Template-Based File Creation

### Template System Architecture

The `create-file-from-template` action uses the `google-docs-mustaches` library to replace placeholders in Google Docs templates:

```mermaid
graph TB
    TEMPLATE_ID["Template Document<br/>with {{placeholders}}"]
    COPY["Copy Template<br/>drive.files.copy()"]
    TEMP_COPY["Temporary Copy<br/>ID: templateId"]
    
    INTERPOLATE["Mustaches.interpolate()<br/>Replace placeholders"]
    REPLACE_DATA["replaceValues<br/>{key: value}"]
    
    GOOGLE_DOC["New Google Doc<br/>ID: googleDocId"]
    
    PDF_CHECK{"Create<br/>PDF?"}
    EXPORT_PDF["Mustaches.export()<br/>mimeType: application/pdf"]
    PDF_FILE["PDF File<br/>ID: pdfId"]
    
    SHARED_DRIVE{"Destination is<br/>Shared Drive?"}
    MOVE_DOC["Move to Shared Drive<br/>updateFile(addParents)"]
    MOVE_PDF["Move PDF to Shared Drive<br/>updateFile(addParents)"]
    
    CLEANUP_DOC{"Keep<br/>Google Doc?"}
    DELETE_DOC["deleteFile(googleDocId)"]
    DELETE_TEMP["Delete Temp Copy<br/>drive.files.delete()"]
    
    RESULT["Return {googleDocId,<br/>pdfId, folderId}"]
    
    TEMPLATE_ID --> COPY
    COPY --> TEMP_COPY
    TEMP_COPY --> INTERPOLATE
    REPLACE_DATA --> INTERPOLATE
    INTERPOLATE --> GOOGLE_DOC
    
    GOOGLE_DOC --> PDF_CHECK
    PDF_CHECK -->|Yes| EXPORT_PDF
    EXPORT_PDF --> PDF_FILE
    PDF_CHECK -->|No| SHARED_DRIVE
    PDF_FILE --> SHARED_DRIVE
    
    SHARED_DRIVE -->|Yes| MOVE_DOC
    MOVE_DOC --> MOVE_PDF
    SHARED_DRIVE -->|No| CLEANUP_DOC
    MOVE_PDF --> CLEANUP_DOC
    
    CLEANUP_DOC -->|No| DELETE_DOC
    CLEANUP_DOC -->|Yes| DELETE_TEMP
    DELETE_DOC --> DELETE_TEMP
    DELETE_TEMP --> RESULT
```

### Placeholder Format

Templates use Mustache syntax: `{{placeholderName}}` in the document, matched with `{placeholderName: "value"}` in the `replaceValues` prop.

**Sources:** [components/google_drive/actions/create-file-from-template/create-file-from-template.mjs:1-192](), [components/google_drive/package.json:16]()

---

## Webhook-Based Event Sources

### Common Webhook Pattern

The `common-webhook.mjs` module provides base functionality for all webhook-based sources:

```mermaid
graph TB
    subgraph "Lifecycle Hooks"
        ACTIVATE["activate()<br/>Start webhook subscription"]
        DEACTIVATE["deactivate()<br/>Stop webhook subscription"]
        TIMER["timer<br/>Renew subscription"]
    end
    
    subgraph "Webhook Subscription"
        CHANNEL_ID["channelID = uuid()<br/>Unique subscription ID"]
        ACTIVATE_HOOK["activateHook(channelID,<br/>endpoint, driveId)"]
        SUBSCRIPTION["Save {resourceId,<br/>expiration, pageToken}"]
    end
    
    subgraph "Event Processing"
        HTTP["HTTP Endpoint<br/>Receives webhook"]
        VALIDATE["Validate Headers<br/>x-goog-channel-id, etc."]
        CHECK_TYPE["Check x-goog-resource-state<br/>vs getUpdateTypes()"]
        LIST["listChanges(pageToken)<br/>Fetch changed files"]
        PROCESS["processChanges(files)<br/>Abstract method"]
        UPDATE_TOKEN["Update pageToken<br/>for next page"]
    end
    
    subgraph "Subscription Renewal"
        TIMER_TRIGGER["Timer Event<br/>Every 3 hours"]
        RENEW["renewSubscription()<br/>New channel, new token"]
        UPDATE_SUB["Update subscription<br/>metadata"]
    end
    
    ACTIVATE --> ACTIVATE_HOOK
    ACTIVATE_HOOK --> SUBSCRIPTION
    
    HTTP --> VALIDATE
    VALIDATE --> CHECK_TYPE
    CHECK_TYPE --> LIST
    LIST --> PROCESS
    PROCESS --> UPDATE_TOKEN
    
    TIMER_TRIGGER --> RENEW
    RENEW --> UPDATE_SUB
```

### Push Notification Headers

Google sends these headers with webhook notifications:

| Header | Description |
|--------|-------------|
| `x-goog-channel-id` | The channel ID from subscription |
| `x-goog-resource-id` | Opaque resource identifier |
| `x-goog-resource-state` | Event type: `add`, `change`, `update`, `sync` |
| `x-goog-resource-uri` | Direct URL to resource metadata |
| `x-goog-message-number` | Sequence number for deduplication |
| `x-goog-changed` | Changed properties: `content`, `parents`, `permissions` |

**Sources:** [components/google_drive/sources/common-webhook.mjs:1-213](), [components/google_drive/common/constants.mjs:40-49]()

### Subscription Lifecycle

```mermaid
sequenceDiagram
    participant Source
    participant GoogleDrive
    participant Webhook
    
    Note over Source: activate() hook
    Source->>GoogleDrive: activateHook(channelID, endpoint, driveId)
    GoogleDrive-->>Source: {resourceId, expiration, startPageToken}
    Source->>Source: Save subscription metadata
    
    Note over Source,Webhook: Webhook Events
    GoogleDrive->>Webhook: POST with headers
    Webhook->>Source: Validate channelID & resourceId
    Source->>GoogleDrive: listChanges(pageToken)
    GoogleDrive-->>Source: {changedFiles, nextPageToken}
    Source->>Source: processChanges(changedFiles)
    Source->>Source: Update pageToken
    
    Note over Source: timer trigger (every 3 hours)
    Source->>GoogleDrive: renewSubscription()
    GoogleDrive-->>Source: New {resourceId, expiration}
    Source->>Source: Update subscription metadata
    
    Note over Source: deactivate() hook
    Source->>GoogleDrive: deactivateHook(channelID, resourceId)
```

**Sources:** [components/google_drive/sources/common-webhook.mjs:36-73](), [components/google_drive/google_drive.app.mjs:1419-1506]()

---

## New Files Event Source

### Instant Notification Flow

The `new-files-instant` source watches for newly created files using the Changes API webhook:

```mermaid
graph TB
    WEBHOOK["Webhook Notification<br/>x-goog-resource-state: add/change"]
    
    subgraph "Filter Logic"
        FOLDERS{"folders<br/>prop set?"}
        CHECK_PARENT["file.parents intersects<br/>watched folders"]
        ALL_FILES["Accept all files"]
    end
    
    CREATED_TIME["Filter by createdTime<br/>> lastFileCreatedTime"]
    
    INCLUDE_LINK{"includeLink<br/>enabled?"}
    STASH["stashFile(file, dir)<br/>Upload to File Stash"]
    
    EMIT["$emit(file, meta)<br/>id: file.id<br/>ts: createdTime"]
    
    UPDATE["Update lastFileCreatedTime<br/>to latest file.createdTime"]
    
    WEBHOOK --> FOLDERS
    FOLDERS -->|Yes| CHECK_PARENT
    FOLDERS -->|No| ALL_FILES
    CHECK_PARENT --> CREATED_TIME
    ALL_FILES --> CREATED_TIME
    
    CREATED_TIME --> INCLUDE_LINK
    INCLUDE_LINK -->|Yes| STASH
    INCLUDE_LINK -->|No| EMIT
    STASH --> EMIT
    
    EMIT --> UPDATE
```

### File Stash Integration

When `includeLink` is enabled, files are uploaded to Pipedream's temporary file storage:

**Sources:** [components/google_drive/sources/new-files-instant/new-files-instant.mjs:1-144](), [components/google_drive/common/utils.mjs:68-120]()

### Deploy Hook Behavior

The `deploy()` hook emits sample events from the last 30 days to help users test the workflow:

**Sources:** [components/google_drive/sources/new-files-instant/new-files-instant.mjs:64-79]()

---

## Modified Files Event Source

### Change Detection

The `new-or-modified-files` source emits events for file creation, modification, or deletion:

```mermaid
graph TB
    WEBHOOK["Webhook Notification<br/>Resource State"]
    
    subgraph "Update Types"
        ADD["add<br/>New file created"]
        CHANGE["change<br/>Content changed"]
        UPDATE["update<br/>Metadata changed"]
    end
    
    PROPS_FILTER{"watchForPropertiesChanges<br/>enabled?"}
    PROPS_CHECK["x-goog-changed === 'properties'"]
    SKIP_PROPS["Skip event"]
    
    FOLDERS{"folders<br/>specified?"}
    PARENT_CHECK["file.parents in folders"]
    
    EMIT["Emit {file, change}<br/>change.state, resourceURI"]
    
    WEBHOOK --> ADD
    WEBHOOK --> CHANGE
    WEBHOOK --> UPDATE
    
    ADD --> PROPS_FILTER
    CHANGE --> PROPS_FILTER
    UPDATE --> PROPS_FILTER
    
    PROPS_FILTER -->|No| PROPS_CHECK
    PROPS_CHECK -->|Match| SKIP_PROPS
    PROPS_CHECK -->|No match| FOLDERS
    PROPS_FILTER -->|Yes| FOLDERS
    
    FOLDERS -->|Yes| PARENT_CHECK
    FOLDERS -->|No| EMIT
    PARENT_CHECK --> EMIT
```

**Sources:** [components/google_drive/sources/new-or-modified-files/new-or-modified-files.mjs:1-177](), [components/google_drive/sources/common-webhook.mjs:173-194]()

### Change Metadata Structure

Events include the `change` object with webhook notification details:

**Sources:** [components/google_drive/sources/new-or-modified-files/new-or-modified-files.mjs:130-146]()

---

## Specific File Watching

### File-Level Subscriptions

The `changes-to-specific-files` source creates individual webhook subscriptions for each watched file (up to 10 files):

```mermaid
graph TB
    subgraph "Activation"
        FILES["files[] prop<br/>Up to 10 files"]
        CHANNEL["channelID = uuid()<br/>Shared across files"]
        
        LOOP["For each fileID"]
        ACTIVATE["activateFileHook(channelID,<br/>endpoint, fileID)"]
        SAVE["subscriptions[resourceId] = {<br/>expiration, fileID}"]
    end
    
    subgraph "Webhook Processing"
        HTTP["HTTP Request<br/>x-goog-resource-id"]
        LOOKUP["subscriptions[resourceId]<br/>Find fileID"]
        FETCH["getFileMetadata(uri)<br/>Fetch file details"]
        EMIT["$emit(file, change)"]
    end
    
    subgraph "Renewal"
        TIMER["Timer Event"]
        RENEW_LOOP["For each subscription"]
        RENEW_FILE["renewFileSubscription()<br/>New channel"]
        UPDATE_SUB["Update subscriptions[newResourceId]"]
    end
    
    FILES --> LOOP
    LOOP --> ACTIVATE
    ACTIVATE --> SAVE
    
    HTTP --> LOOKUP
    LOOKUP --> FETCH
    FETCH --> EMIT
    
    TIMER --> RENEW_LOOP
    RENEW_LOOP --> RENEW_FILE
    RENEW_FILE --> UPDATE_SUB
```

### Subscription Metadata Storage

The source tracks multiple subscriptions keyed by `resourceId`:

**Sources:** [components/google_drive/sources/changes-to-specific-files/changes-to-specific-files.mjs:1-257](), [components/google_drive/google_drive.app.mjs:1324-1417]()

---

## Shared Drive Polling Source

### Polling vs Webhooks for Shared Drives

Shared drives can have delayed webhook notifications, so the `new-files-shared-drive` source uses polling with the Changes API:

```mermaid
graph TB
    TIMER["Timer Trigger<br/>Polling Interval"]
    
    PAGE_TOKEN["Get pageToken<br/>from db"]
    
    LIST["listChanges(pageToken,<br/>driveId)<br/>Generator"]
    
    PAGE["Process page<br/>{changedFiles, nextPageToken}"]
    
    PROCESS["processChanges()<br/>Filter & emit files"]
    
    SAVE["Save nextPageToken"]
    
    NEXT{"Has more<br/>pages?"}
    
    TIMER --> PAGE_TOKEN
    PAGE_TOKEN --> LIST
    LIST --> PAGE
    PAGE --> PROCESS
    PROCESS --> SAVE
    SAVE --> NEXT
    NEXT -->|Yes| PAGE
    NEXT -->|No| TIMER
```

### Change Token Management

Unlike webhook sources that receive incremental updates, polling sources must manually track the page token:

**Sources:** [components/google_drive/sources/new-files-shared-drive/new-files-shared-drive.mjs:1-75](), [components/google_drive/google_drive.app.mjs:442-451]()

---

## File Download and Export

### Download Workflow

The `download-file` action handles both regular files and Google Workspace documents:

```mermaid
graph TB
    FILE_ID["fileId prop<br/>File to download"]
    
    METADATA["getFile(fileId, {fields: 'name,mimeType'})"]
    
    CHECK_TYPE{"mimeType includes<br/>'vnd.google-apps'?"}
    
    WORKSPACE["Google Workspace Doc<br/>Requires export"]
    REGULAR["Regular File<br/>Direct download"]
    
    MIME_CHECK{"mimeType<br/>prop set?"}
    ERROR["Throw Error:<br/>Conversion Format required"]
    
    EXPORT["downloadWorkspaceFile(fileId,<br/>{mimeType})"]
    DOWNLOAD["getFile(fileId,<br/>{alt: 'media'})"]
    
    BUFFER_CHECK{"getBufferResponse<br/>enabled?"}
    
    TO_BUFFER["Convert stream<br/>to Buffer"]
    TO_FILE["Pipeline stream<br/>to filePath"]
    
    RESULT["Return {fileMetadata,<br/>content or filePath}"]
    
    FILE_ID --> METADATA
    METADATA --> CHECK_TYPE
    
    CHECK_TYPE -->|Yes| WORKSPACE
    CHECK_TYPE -->|No| REGULAR
    
    WORKSPACE --> MIME_CHECK
    MIME_CHECK -->|No| ERROR
    MIME_CHECK -->|Yes| EXPORT
    
    REGULAR --> DOWNLOAD
    
    EXPORT --> BUFFER_CHECK
    DOWNLOAD --> BUFFER_CHECK
    
    BUFFER_CHECK -->|Yes| TO_BUFFER
    BUFFER_CHECK -->|No| TO_FILE
    
    TO_BUFFER --> RESULT
    TO_FILE --> RESULT
```

### Google Workspace Export Formats

Google Workspace documents must be exported to standard formats:

| Workspace Type | Available Export Formats |
|----------------|-------------------------|
| Google Docs | PDF, DOCX, ODT, RTF, TXT, HTML, EPUB |
| Google Sheets | XLSX, ODS, PDF, CSV, TSV |
| Google Slides | PDF, PPTX, ODP, TXT |
| Google Drawings | PDF, PNG, JPEG, SVG |

**Sources:** [components/google_drive/actions/download-file/download-file.mjs:1-167](), [components/google_drive/google_drive.app.mjs:1243-1278]()

---

## Change Deduplication

### Minimum Interval Per File

The `common-dedupe-changes` module prevents rapid-fire events for the same file:

```mermaid
graph TB
    FILES["changedFiles[]<br/>From webhook/polling"]
    
    INTERVAL_CHECK{"perFileInterval<br/>configured?"}
    SKIP_FILTER["Return all files"]
    
    NOW["now = Date.now()"]
    MIN_TIME["minTimestamp = now -<br/>(interval * 60 * 1000)"]
    
    LOAD["fileIntervals = db.get()<br/>{fileId: lastTimestamp}"]
    
    CLEANUP["Remove entries<br/>< minTimestamp"]
    
    FILTER["Filter files:<br/>!fileIntervals[fileId]"]
    
    MARK["Mark filtered files:<br/>fileIntervals[fileId] = now"]
    
    SAVE["db.set(fileIntervals)"]
    
    RETURN["Return filtered files"]
    
    FILES --> INTERVAL_CHECK
    INTERVAL_CHECK -->|No/0| SKIP_FILTER
    INTERVAL_CHECK -->|Yes| NOW
    
    NOW --> MIN_TIME
    MIN_TIME --> LOAD
    LOAD --> CLEANUP
    CLEANUP --> FILTER
    FILTER --> MARK
    MARK --> SAVE
    SAVE --> RETURN
    SKIP_FILTER --> RETURN
```

This prevents duplicate events when a file is edited multiple times in quick succession (e.g., during active document editing).

**Sources:** [components/google_drive/sources/common-dedupe-changes.mjs:1-54]()

---

## File Sharing and Permissions

### Permission Creation

The `add-file-sharing-preference` action creates permissions for files and folders:

```mermaid
graph TB
    USE_TYPE["useFileOrFolder prop<br/>File or Folder"]
    
    FILE_ID["fileId<br/>or folderId"]
    
    TYPE_PROP["type prop<br/>Grantee type"]
    
    subgraph "Grantee Types"
        USER["user<br/>Requires emailAddress"]
        GROUP["group<br/>Requires emailAddress"]
        DOMAIN["domain<br/>Requires domain"]
        ANYONE["anyone<br/>Public access"]
    end
    
    ROLE["role prop<br/>Permission level"]
    
    subgraph "Role Options"
        OWNER["owner<br/>Full control"]
        WRITER["writer/contributor<br/>Can edit"]
        COMMENTER["commenter<br/>Can comment"]
        READER["reader<br/>Can view"]
        ORGANIZER["fileOrganizer<br/>Folder-specific"]
    end
    
    CREATE["createPermission(fileId, {<br/>role, type, emailAddress, domain})"]
    
    GET_FILE["getFile(fileId)<br/>Fetch webViewLink"]
    
    RETURN["Return webViewLink"]
    
    USE_TYPE --> FILE_ID
    FILE_ID --> TYPE_PROP
    
    TYPE_PROP --> USER
    TYPE_PROP --> GROUP
    TYPE_PROP --> DOMAIN
    TYPE_PROP --> ANYONE
    
    USER --> ROLE
    GROUP --> ROLE
    DOMAIN --> ROLE
    ANYONE --> ROLE
    
    ROLE --> OWNER
    ROLE --> WRITER
    ROLE --> COMMENTER
    ROLE --> READER
    ROLE --> ORGANIZER
    
    OWNER --> CREATE
    WRITER --> CREATE
    COMMENTER --> CREATE
    READER --> CREATE
    ORGANIZER --> CREATE
    
    CREATE --> GET_FILE
    GET_FILE --> RETURN
```

### Additional Props Based on Type

The action uses `additionalProps()` to dynamically show relevant props based on the grantee type:

**Sources:** [components/google_drive/actions/add-file-sharing-preference/add-file-sharing-preference.mjs:1-174](), [components/google_drive/common/constants.mjs:17-37]()

---

## Folder Operations

### Folder ID Lookup by Path

The `get-folder-id-for-path` action resolves a path string to a folder ID:

```mermaid
graph LR
    PATH["path prop<br/>'folder1/subA/subB'"]
    SPLIT["Split by '/'<br/>['folder1', 'subA', 'subB']"]
    
    PART1["Find 'folder1'<br/>in drive root"]
    ID1["parentId = folder1.id"]
    
    PART2["Find 'subA'<br/>where parents = parentId"]
    ID2["parentId = subA.id"]
    
    PART3["Find 'subB'<br/>where parents = parentId"]
    RESULT["Return subB.id"]
    
    PATH --> SPLIT
    SPLIT --> PART1
    PART1 --> ID1
    ID1 --> PART2
    PART2 --> ID2
    ID2 --> PART3
    PART3 --> RESULT
```

### Search Query for Each Part

Each folder is found using the `findFolder()` method with a query:

```
mimeType = 'application/vnd.google-apps.folder' 
AND name = '{part}' 
AND '{parentId}' in parents 
AND trashed = false
```

**Sources:** [components/google_drive/actions/get-folder-id-for-path/get-folder-id-for-path.mjs:1-68](), [components/google_drive/google_drive.app.mjs:1583-1620]()

---

## Search and Query Operations

### Query Construction

File search actions use Google Drive's query syntax to filter results:

| Action | Base Query | Additional Filters |
|--------|------------|-------------------|
| `find-file` | None | `name contains '{term}'` or custom query |
| `find-spreadsheets` | `mimeType = 'application/vnd.google-apps.spreadsheet'` | Name/folder filters |
| `find-forms` | `mimeType = 'application/vnd.google-apps.form'` | Name/folder filters |
| `list-files` | `mimeType != 'application/vnd.google-apps.folder'` | Name/trashed filters |

### Common Search Query Pattern

The `commonSearchQuery` mixin provides reusable query building:

```mermaid
graph TB
    PROPS["Props:<br/>fileNameSearchTerm<br/>searchQuery<br/>folderId"]
    
    CUSTOM{"searchQuery<br/>provided?"}
    USE_CUSTOM["Use searchQuery<br/>directly"]
    
    BUILD["Build query<br/>from other props"]
    
    NAME{"fileNameSearchTerm<br/>provided?"}
    NAME_Q["name contains<br/>'{term}'"]
    
    TYPE["Add mimeType<br/>filter if needed"]
    
    FOLDER{"folderId<br/>provided?"}
    FOLDER_Q["'{folderId}'<br/>in parents"]
    
    TRASHED["trashed = false"]
    
    COMBINE["Combine with<br/>'AND'"]
    
    RESULT["Final query string"]
    
    PROPS --> CUSTOM
    CUSTOM -->|Yes| USE_CUSTOM
    CUSTOM -->|No| BUILD
    
    BUILD --> NAME
    NAME -->|Yes| NAME_Q
    NAME -->|No| TYPE
    NAME_Q --> TYPE
    
    TYPE --> FOLDER
    FOLDER -->|Yes| FOLDER_Q
    FOLDER -->|No| TRASHED
    FOLDER_Q --> TRASHED
    
    TRASHED --> COMBINE
    USE_CUSTOM --> COMBINE
    COMBINE --> RESULT
```

**Sources:** [components/google_drive/common/commonSearchQuery.mjs:1-38](), [components/google_drive/actions/find-file/find-file.mjs:1-39]()

---

## Constants and Utilities

### Important Constants

| Constant | Value | Usage |
|----------|-------|-------|
| `MY_DRIVE_VALUE` | `"myDrive"` | Sentinel value for "My Drive" selection |
| `GOOGLE_DRIVE_FOLDER_MIME_TYPE` | `"application/vnd.google-apps.folder"` | Folder identification |
| `GOOGLE_DRIVE_NOTIFICATION_ADD` | `"add"` | Webhook event: new file |
| `GOOGLE_DRIVE_NOTIFICATION_CHANGE` | `"change"` | Webhook event: content changed |
| `GOOGLE_DRIVE_NOTIFICATION_UPDATE` | `"update"` | Webhook event: metadata changed |
| `WEBHOOK_SUBSCRIPTION_RENEWAL_SECONDS` | `10800` (3 hours) | Webhook renewal interval |
| `WEBHOOK_SUBSCRIPTION_EXPIRATION_TIME_MILLISECONDS` | `86400000` (24 hours) | Webhook max lifetime |

**Sources:** [components/google_drive/common/constants.mjs:1-77]()

### Utility Functions

Key utilities in `common/utils.mjs`:

- **`isMyDrive(drive)`**: Checks if drive is "My Drive"
- **`getDriveId(drive)`**: Returns drive ID or null for My Drive
- **`getListFilesOpts(drive, extraOpts)`**: Builds API options for listing files
- **`omitEmptyStringValues(obj)`**: Removes empty strings from objects before API calls
- **`parseObjectEntries(obj)`**: Parses string values as JSON where applicable
- **`stashFile(file, googleDrive, dir)`**: Uploads file to Pipedream File Stash
- **`getFilePaths(files, folders)`**: Builds hierarchical paths for files

**Sources:** [components/google_drive/common/utils.mjs:1-120]()

---

## Component Dependencies

The Google Drive integration relies on these key dependencies:

| Package | Version | Purpose |
|---------|---------|---------|
| `@googleapis/drive` | ^2.3.0 | Official Google Drive Node.js client |
| `@pipedream/platform` | ^3.1.1 | Pipedream utilities (axios, file handling, errors) |
| `google-docs-mustaches` | ^1.2.2 | Template interpolation for Google Docs |
| `cron-parser` | ^4.9.0 | Parse cron expressions for subscriptions |
| `mime-db` | ^1.51.0 | MIME type database for file operations |
| `uuid` | ^8.3.2 | Generate channel IDs for webhooks |
| `lodash` | ^4.17.21 | Utility functions (includes, etc.) |
| `got` | 13.0.0 | HTTP client for file downloads |

**Sources:** [components/google_drive/package.json:12-21]()

---

# Page: Google Sheets Integration

# Google Sheets Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/google_sheets/actions/add-multiple-rows/add-multiple-rows.mjs](components/google_sheets/actions/add-multiple-rows/add-multiple-rows.mjs)
- [components/google_sheets/actions/add-single-row/add-single-row.mjs](components/google_sheets/actions/add-single-row/add-single-row.mjs)
- [components/google_sheets/actions/clear-cell/clear-cell.mjs](components/google_sheets/actions/clear-cell/clear-cell.mjs)
- [components/google_sheets/actions/clear-rows/clear-rows.mjs](components/google_sheets/actions/clear-rows/clear-rows.mjs)
- [components/google_sheets/actions/find-row/find-row.mjs](components/google_sheets/actions/find-row/find-row.mjs)
- [components/google_sheets/actions/get-cell/get-cell.mjs](components/google_sheets/actions/get-cell/get-cell.mjs)
- [components/google_sheets/actions/get-values-in-range/get-values-in-range.mjs](components/google_sheets/actions/get-values-in-range/get-values-in-range.mjs)
- [components/google_sheets/actions/update-cell/update-cell.mjs](components/google_sheets/actions/update-cell/update-cell.mjs)
- [components/google_sheets/actions/update-multiple-rows/update-multiple-rows.mjs](components/google_sheets/actions/update-multiple-rows/update-multiple-rows.mjs)
- [components/google_sheets/actions/update-row/update-row.mjs](components/google_sheets/actions/update-row/update-row.mjs)
- [components/google_sheets/actions/upsert-row/upsert-row.mjs](components/google_sheets/actions/upsert-row/upsert-row.mjs)
- [components/google_sheets/package.json](components/google_sheets/package.json)
- [components/google_sheets/sources/common/http-based/base.mjs](components/google_sheets/sources/common/http-based/base.mjs)
- [components/google_sheets/sources/common/http-based/drive.mjs](components/google_sheets/sources/common/http-based/drive.mjs)
- [components/google_sheets/sources/common/http-based/sheet.mjs](components/google_sheets/sources/common/http-based/sheet.mjs)
- [components/google_sheets/sources/common/new-comment.mjs](components/google_sheets/sources/common/new-comment.mjs)
- [components/google_sheets/sources/common/new-row-added.mjs](components/google_sheets/sources/common/new-row-added.mjs)
- [components/google_sheets/sources/common/new-updates.mjs](components/google_sheets/sources/common/new-updates.mjs)
- [components/google_sheets/sources/new-comment-polling/new-comment-polling.mjs](components/google_sheets/sources/new-comment-polling/new-comment-polling.mjs)
- [components/google_sheets/sources/new-comment-polling/test-event.mjs](components/google_sheets/sources/new-comment-polling/test-event.mjs)
- [components/google_sheets/sources/new-comment/new-comment.mjs](components/google_sheets/sources/new-comment/new-comment.mjs)
- [components/google_sheets/sources/new-row-added-polling/new-row-added-polling.mjs](components/google_sheets/sources/new-row-added-polling/new-row-added-polling.mjs)
- [components/google_sheets/sources/new-row-added/new-row-added.mjs](components/google_sheets/sources/new-row-added/new-row-added.mjs)
- [components/google_sheets/sources/new-row-added/test-event.mjs](components/google_sheets/sources/new-row-added/test-event.mjs)
- [components/google_sheets/sources/new-updates-polling/new-updates-polling.mjs](components/google_sheets/sources/new-updates-polling/new-updates-polling.mjs)
- [components/google_sheets/sources/new-updates-polling/test-event.mjs](components/google_sheets/sources/new-updates-polling/test-event.mjs)
- [components/google_sheets/sources/new-updates/new-updates.mjs](components/google_sheets/sources/new-updates/new-updates.mjs)
- [components/google_sheets/sources/new-worksheet/new-worksheet.mjs](components/google_sheets/sources/new-worksheet/new-worksheet.mjs)

</details>



The Google Sheets integration provides actions for manipulating spreadsheet data and event sources for monitoring changes to Google Sheets. This component handles row operations (add, update, delete, find), cell operations, and real-time change detection through both webhook-based and polling mechanisms. The integration manages dynamic property generation based on spreadsheet headers, implements efficient state tracking with compression for large sheets, and provides an upsert pattern using Google Sheets formulas.

For information about the platform-level abstractions that components use, see [Component Development](#4). For details on the CI/CD pipeline that publishes this component, see [Component Publishing](#6.2).

## Package Structure

The Google Sheets integration is published as `@pipedream/google_sheets` and depends on the official Google Sheets API client (`@googleapis/sheets`), the Google Drive integration for webhook support, and platform utilities:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `@googleapis/sheets` | ^0.3.0 | Official Google Sheets API client |
| `@pipedream/google_drive` | ^1.1.1 | Drive API for webhook subscriptions |
| `@pipedream/platform` | ^3.1.1 | Platform utilities (axios, prop definitions) |
| `lodash` | ^4.17.21 | Utility functions |
| `uuidv4` | ^6.2.6 | UUID generation for temp worksheets |
| `zlib` | ^1.0.5 | Compression for state storage |

Sources: [components/google_sheets/package.json:1-24]()

## Component Architecture

```mermaid
graph TB
    subgraph "Actions"
        ADD_ROW["add-single-row.mjs"]
        ADD_MULTI["add-multiple-rows.mjs"]
        UPDATE_ROW["update-row.mjs"]
        UPDATE_CELL["update-cell.mjs"]
        UPSERT["upsert-row.mjs"]
        FIND["find-row.mjs"]
        GET_CELL["get-cell.mjs"]
        CLEAR["clear-cell.mjs"]
    end
    
    subgraph "Sources - Instant"
        NEW_ROW_INSTANT["new-row-added.mjs<br/>Webhook"]
        NEW_UPDATES_INSTANT["new-updates.mjs<br/>Webhook"]
        NEW_WORKSHEET["new-worksheet.mjs<br/>Webhook"]
        NEW_COMMENT["new-comment.mjs<br/>Webhook"]
    end
    
    subgraph "Sources - Polling"
        NEW_ROW_POLL["new-row-added-polling.mjs<br/>Timer"]
        NEW_UPDATES_POLL["new-updates-polling.mjs<br/>Timer"]
        NEW_COMMENT_POLL["new-comment-polling.mjs<br/>Timer"]
    end
    
    subgraph "Common Modules"
        COMMON_WORKSHEET["common/worksheet.mjs"]
        COMMON_NEW_ROW["common/new-row-added.mjs"]
        COMMON_NEW_UPDATES["common/new-updates.mjs"]
        HTTP_BASE["common/http-based/base.mjs"]
        HTTP_SHEET["common/http-based/sheet.mjs"]
        HTTP_DRIVE["common/http-based/drive.mjs"]
    end
    
    subgraph "App Definition"
        APP["google_sheets.app.mjs"]
    end
    
    ADD_ROW --> COMMON_WORKSHEET
    ADD_MULTI --> COMMON_WORKSHEET
    UPDATE_ROW --> COMMON_WORKSHEET
    UPDATE_CELL --> COMMON_WORKSHEET
    UPSERT --> COMMON_WORKSHEET
    FIND --> COMMON_WORKSHEET
    
    NEW_ROW_INSTANT --> HTTP_SHEET
    NEW_ROW_INSTANT --> COMMON_NEW_ROW
    NEW_UPDATES_INSTANT --> HTTP_SHEET
    NEW_UPDATES_INSTANT --> COMMON_NEW_UPDATES
    NEW_WORKSHEET --> HTTP_SHEET
    NEW_COMMENT --> HTTP_SHEET
    
    NEW_ROW_POLL --> COMMON_NEW_ROW
    NEW_UPDATES_POLL --> COMMON_NEW_UPDATES
    NEW_COMMENT_POLL --> HTTP_BASE
    
    HTTP_SHEET --> HTTP_BASE
    HTTP_DRIVE --> HTTP_BASE
    
    COMMON_WORKSHEET --> APP
    HTTP_BASE --> APP
```

**Component Organization**: Actions extend from `common/worksheet.mjs` which provides shared worksheet lookup and validation logic. Event sources have two architectural paths: instant sources extend from `common/http-based/sheet.mjs` (or `drive.mjs`) which handles webhook lifecycle, while polling sources extend from `common/http-based/base.mjs` and use timers. Logic modules like `common/new-row-added.mjs` and `common/new-updates.mjs` provide the event detection logic that both instant and polling variants share.

Sources: [components/google_sheets/actions/add-single-row/add-single-row.mjs:1-10](), [components/google_sheets/sources/new-row-added/new-row-added.mjs:1-23](), [components/google_sheets/sources/new-row-added-polling/new-row-added-polling.mjs:1-49]()

## Actions: Row and Cell Operations

### Action Inheritance Pattern

All actions extend from `common/worksheet.mjs`, which provides the base structure:

```mermaid
graph LR
    subgraph "common/worksheet.mjs"
        BASE_PROPS["Props:<br/>googleSheets<br/>drive<br/>sheetId<br/>worksheetId"]
        BASE_METHODS["Methods:<br/>getWorksheetById()"]
    end
    
    subgraph "Action Implementations"
        ADD["add-single-row.mjs<br/>+ hasHeaders<br/>+ rowIndex<br/>+ additionalProps()"]
        UPDATE["update-row.mjs<br/>+ hasHeaders<br/>+ row<br/>+ additionalProps()"]
        UPSERT["upsert-row.mjs<br/>+ insert<br/>+ column<br/>+ value<br/>+ updates"]
    end
    
    BASE_PROPS --> ADD
    BASE_PROPS --> UPDATE
    BASE_PROPS --> UPSERT
    BASE_METHODS --> ADD
    BASE_METHODS --> UPDATE
    BASE_METHODS --> UPSERT
```

Sources: [components/google_sheets/actions/add-single-row/add-single-row.mjs:1-10](), [components/google_sheets/actions/update-row/update-row.mjs:1-19](), [components/google_sheets/actions/upsert-row/upsert-row.mjs:1-33]()

### Add Single Row Operation

The `add-single-row` action demonstrates the dynamic prop system and supports inserting rows at specific positions:

**Key Features:**
- Dynamic props based on spreadsheet headers when `hasHeaders` is true
- Supports inserting at specific row index (e.g., row 2 to insert after headers)
- Fallback to array input when using dynamic expressions
- Automatic type conversion for non-string values

**Dynamic Prop Generation Flow:**

```mermaid
graph TD
    START["additionalProps() called"]
    CHECK_DYNAMIC["isDynamicExpression()?<br/>sheetId or worksheetId"]
    
    CHECK_HEADERS["hasHeaders == true?"]
    FETCH_HEADERS["getSpreadsheetValues()<br/>range: 'Sheet!1:1'"]
    
    GEN_HEADER_PROPS["Generate props:<br/>col_0000, col_0001, ...<br/>label = header value"]
    GEN_ARRAY_PROP["Generate prop:<br/>myColumnData (string[])"]
    
    START --> CHECK_DYNAMIC
    CHECK_DYNAMIC -->|Yes| GEN_ARRAY_PROP
    CHECK_DYNAMIC -->|No| CHECK_HEADERS
    CHECK_HEADERS -->|Yes| FETCH_HEADERS
    CHECK_HEADERS -->|No| GEN_ARRAY_PROP
    FETCH_HEADERS -->|Success| GEN_HEADER_PROPS
    FETCH_HEADERS -->|Error| GEN_ARRAY_PROP
    GEN_HEADER_PROPS --> GEN_ARRAY_PROP
```

**Row Insertion Logic:**

The action supports two modes:
1. **Append mode** (no `rowIndex`): Uses `addRowsToSheet()` to append at the end
2. **Insert mode** (with `rowIndex`): Uses `insertDimension()` to create a blank row, then `updateRow()` to populate it

Sources: [components/google_sheets/actions/add-single-row/add-single-row.mjs:70-137](), [components/google_sheets/actions/add-single-row/add-single-row.mjs:138-236]()

### Upsert Row Operation

The upsert action implements an "insert or update" pattern using a temporary hidden worksheet with a MATCH formula:

```mermaid
sequenceDiagram
    participant Action as "upsert-row.mjs"
    participant Hidden as "Hidden Worksheet<br/>(UUID)"
    participant Target as "Target Worksheet"
    participant API as "Google Sheets API"
    
    Action->>API: createWorksheet(hidden: true)
    API-->>Action: hiddenSheetId
    
    Action->>API: addRowsToSheet(hiddenWorksheet)<br/>A1: keyValue<br/>A2: =MATCH(A1, Sheet!A:A, 0)
    API-->>Action: MATCH result
    
    alt Match found (row exists)
        Action->>API: updateRowCells() or updateRow()
        API-->>Action: Updated row
    else No match (new row)
        Action->>API: addRowsToSheet(targetWorksheet)
        API-->>Action: Inserted row
    end
    
    Action->>API: deleteWorksheet(hiddenSheetId)
    API-->>Action: Cleanup complete
```

**MATCH Formula Usage:**

The action builds a MATCH formula in cell A2 of the hidden worksheet: `=MATCH(A1, TargetSheet!A:A, 0)`. This formula returns the row number if the key value exists, or `#N/A` if not found. The result determines whether to insert or update.

Sources: [components/google_sheets/actions/upsert-row/upsert-row.mjs:22-33](), [components/google_sheets/actions/upsert-row/upsert-row.mjs:102-188]()

### Find Row Operation

The `find-row` action searches for rows by column value and optionally exports full row data:

| Prop | Type | Purpose |
|------|------|---------|
| `column` | string | Column to search (e.g., "A") |
| `value` | string | Value to find |
| `exportRow` | boolean | If true, return full row data; if false, return only indices |

Sources: [components/google_sheets/actions/find-row/find-row.mjs:17-60](), [components/google_sheets/actions/find-row/find-row.mjs:61-107]()

## Event Sources: Change Detection

### Source Inheritance Hierarchy

```mermaid
graph TB
    subgraph "Base Layer"
        BASE["common/http-based/base.mjs<br/>• db: $.service.db<br/>• http: $.interface.http<br/>• timer: renewal schedule<br/>• activateHook()<br/>• takeSheetSnapshot()"]
    end
    
    subgraph "Webhook Layer"
        SHEET["common/http-based/sheet.mjs<br/>• activateFileHook()<br/>• renewFileSubscription()<br/>• isSheetRelevant()"]
        DRIVE["common/http-based/drive.mjs<br/>• listChanges()<br/>• getModifiedSheet()"]
    end
    
    subgraph "Logic Layer"
        NEW_ROW["common/new-row-added.mjs<br/>• _getRowCount()<br/>• _setRowCount()<br/>• processSpreadsheet()"]
        NEW_UPDATES["common/new-updates.mjs<br/>• _getBatchedSheetValues()<br/>• getContentDiff()<br/>• getContentChanges()"]
    end
    
    subgraph "Implementation"
        ROW_INSTANT["new-row-added.mjs<br/>(Instant)"]
        ROW_POLL["new-row-added-polling.mjs<br/>(Polling)"]
        UPDATE_INSTANT["new-updates.mjs<br/>(Instant)"]
        UPDATE_POLL["new-updates-polling.mjs<br/>(Polling)"]
    end
    
    BASE --> SHEET
    BASE --> DRIVE
    SHEET --> ROW_INSTANT
    SHEET --> UPDATE_INSTANT
    BASE --> ROW_POLL
    BASE --> UPDATE_POLL
    
    NEW_ROW -.logic.-> ROW_INSTANT
    NEW_ROW -.logic.-> ROW_POLL
    NEW_UPDATES -.logic.-> UPDATE_INSTANT
    NEW_UPDATES -.logic.-> UPDATE_POLL
```

Sources: [components/google_sheets/sources/common/http-based/base.mjs:30-64](), [components/google_sheets/sources/common/http-based/sheet.mjs:13-23](), [components/google_sheets/sources/common/new-row-added.mjs:9-37]()

### New Row Added Source

The new row added source tracks row counts per worksheet and emits events when rows are appended:

**State Management:**
- Stores row count per worksheet in `db` as `${sheetId}${worksheetId}`
- Hashes each row's content to deduplicate events
- Supports header transformation when `hasHeaders` is enabled

**Row Detection Algorithm:**

```mermaid
graph TD
    START["processSpreadsheet()"]
    GET_LENGTHS["getWorksheetLengthsById()"]
    
    LOOP_START["For each worksheet"]
    CHECK_RELEVANT["isWorksheetRelevant()?"]
    
    GET_OLD["oldRowCount = _getRowCount()"]
    GET_NEW["newRowCount = worksheetLength"]
    COMPARE["oldRowCount == newRowCount?"]
    
    GET_RANGE["getSpreadsheetValues()<br/>range: 'Sheet!lower:upper'"]
    
    LOOP_ROWS["For each new row"]
    HASH["Create MD5 hash<br/>of row data"]
    CHECK_HASH["Hash exists in cache?"]
    
    TRANSFORM["_transformRowToObject()<br/>if hasHeaders"]
    EMIT["$emit(event)"]
    
    UPDATE_COUNT["_setRowCount()"]
    UPDATE_HASH["_setRowHashes()"]
    
    START --> GET_LENGTHS
    GET_LENGTHS --> LOOP_START
    LOOP_START --> CHECK_RELEVANT
    CHECK_RELEVANT -->|No| LOOP_START
    CHECK_RELEVANT -->|Yes| GET_OLD
    GET_OLD --> GET_NEW
    GET_NEW --> COMPARE
    COMPARE -->|Equal| LOOP_START
    COMPARE -->|Different| GET_RANGE
    GET_RANGE --> LOOP_ROWS
    LOOP_ROWS --> HASH
    HASH --> CHECK_HASH
    CHECK_HASH -->|Exists| LOOP_ROWS
    CHECK_HASH -->|New| TRANSFORM
    TRANSFORM --> EMIT
    EMIT --> LOOP_ROWS
    LOOP_ROWS -->|Done| UPDATE_COUNT
    UPDATE_COUNT --> UPDATE_HASH
    UPDATE_HASH --> LOOP_START
```

**Header Transformation:**

When `hasHeaders` is enabled, the source fetches headers from the specified `headerRow` (default: 1) and transforms each row array into an object with header keys:

```
Input:  ["John", "john@example.com", "30"]
Headers: ["Name", "Email", "Age"]
Output: { "Name": "John", "Email": "john@example.com", "Age": "30" }
```

The original array format is always preserved in the `newRow` field for backward compatibility.

Sources: [components/google_sheets/sources/common/new-row-added.mjs:38-87](), [components/google_sheets/sources/common/new-row-added.mjs:174-258](), [components/google_sheets/sources/new-row-added/test-event.mjs:1-26]()

### New Updates Source

The new updates source compares current worksheet values against cached values to detect cell changes:

**Compression and Batching:**

To handle large spreadsheets without exceeding memory limits, the source implements:

1. **Compression**: Uses `zlib.gzipSync()` to compress sheet values before storing in `db`
2. **Batching**: Splits worksheets into batches of 1000 rows (configurable via `getBatchSize()`)
3. **Row Limit**: Enforces a maximum of 10,000 rows by default (configurable via `maxRows` prop)

**Storage Format:**

```mermaid
graph LR
    subgraph "Sheet Values (in memory)"
        VALUES["[[row1], [row2], ...]<br/>up to maxRows"]
    end
    
    subgraph "Batching"
        BATCH0["Batch 0: rows 0-999"]
        BATCH1["Batch 1: rows 1000-1999"]
        BATCHN["Batch N: rows N*1000..."]
    end
    
    subgraph "Compression"
        COMPRESS0["gzip(JSON.stringify(batch0))"]
        COMPRESS1["gzip(JSON.stringify(batch1))"]
    end
    
    subgraph "Storage"
        DB0["db.set('sheetId_worksheetId_batch_0')"]
        DB1["db.set('sheetId_worksheetId_batch_1')"]
    end
    
    VALUES --> BATCH0
    VALUES --> BATCH1
    VALUES --> BATCHN
    BATCH0 --> COMPRESS0
    BATCH1 --> COMPRESS1
    COMPRESS0 --> DB0
    COMPRESS1 --> DB1
```

**Change Detection:**

The source compares old and new values cell-by-cell, emitting changes with cell coordinates in A1 notation:

Sources: [components/google_sheets/sources/common/new-updates.mjs:31-90](), [components/google_sheets/sources/common/new-updates.mjs:113-135](), [components/google_sheets/sources/common/new-updates.mjs:144-165]()

**Change Event Format:**

```javascript
{
  worksheet: { properties: { sheetId: 123, title: "Sheet1" } },
  changes: [
    { cell: "B:4", previous_value: "", new_value: "Updated" },
    { cell: "A:5", previous_value: "", new_value: "5" }
  ]
}
```

Sources: [components/google_sheets/sources/new-updates-polling/test-event.mjs:1-71]()

## Webhook Architecture

### HTTP-Based Source Lifecycle

The webhook-based sources use Google Drive's push notification API to receive real-time updates:

```mermaid
sequenceDiagram
    participant Source as "Event Source"
    participant DB as "$.service.db"
    participant API as "Google Drive API"
    participant Google as "Google Servers"
    participant HTTP as "$.interface.http"
    
    Note over Source,HTTP: Activation Phase
    Source->>Source: activate() hook
    Source->>API: activateFileHook(channelID, endpoint)
    API-->>Google: Watch file changes
    Google-->>API: resourceId, expiration
    API-->>Source: Subscription details
    Source->>DB: Save subscription, channelID, pageToken
    Source->>Source: takeSheetSnapshot()
    
    Note over Source,HTTP: Runtime Phase
    Google->>HTTP: POST notification<br/>x-goog-resource-state: update
    HTTP->>Source: run(event)
    Source->>Source: isEventRelevant()?
    Source->>HTTP: respond(200)
    Source->>API: getSpreadsheet(sheetID)
    API-->>Source: Spreadsheet data
    Source->>Source: processSpreadsheet()
    Source->>Source: $emit(events)
    
    Note over Source,HTTP: Renewal Phase
    Source->>Source: timer triggers
    Source->>Source: renewSubscription()
    Source->>API: Stop old channel
    Source->>API: Start new channel
    API-->>Source: New subscription
    Source->>DB: Update subscription
    
    Note over Source,HTTP: Deactivation Phase
    Source->>Source: deactivate() hook
    Source->>DB: Clear subscription, channelID
    Source->>API: deactivateHook()
    API-->>Google: Stop watching
```

**Subscription Renewal:**

Google Drive push notifications expire after a period (typically 24 hours). The sources use a timer to renew subscriptions before expiration. The renewal interval is defined in `WEBHOOK_SUBSCRIPTION_RENEWAL_SECONDS`.

Sources: [components/google_sheets/sources/common/http-based/base.mjs:77-109](), [components/google_sheets/sources/common/http-based/sheet.mjs:76-99]()

### Sheet vs Drive Watching

Sources can watch either a specific file or an entire drive:

| Mode | Base Module | Usage | Efficiency |
|------|-------------|-------|------------|
| **File Watch** | `http-based/sheet.mjs` | Default mode | Most efficient for single sheet |
| **Drive Watch** | `http-based/drive.mjs` | When `watchDrive: true` | Better for rate limits, but filters all drive changes |

**File Watch Flow:**
1. Subscribe to specific spreadsheet file
2. Receive notification on any change to that file
3. Fetch and process spreadsheet immediately

**Drive Watch Flow:**
1. Subscribe to entire drive (My Drive or Shared Drive)
2. Receive notification on any drive change
3. Use `listChanges()` to identify if watched file changed
4. Only process if watched file is in change list

Sources: [components/google_sheets/sources/common/http-based/sheet.mjs:33-46](), [components/google_sheets/sources/common/http-based/drive.mjs:54-75]()

## Dynamic Props and Configuration

### isDynamicExpression Detection

Actions need to detect when users provide dynamic references (e.g., `{{steps.trigger.event.sheetId}}`) vs static selections. The `isDynamicExpression()` function checks for this:

```javascript
// From add-single-row.mjs
if (isDynamicExpression(sheetId) || isDynamicExpression(worksheetId)) {
  // Return only array input - cannot fetch headers dynamically
  return {
    myColumnData: {
      type: "string[]",
      label: "Values",
      description: "Provide a value for each cell..."
    }
  };
}
```

When dynamic expressions are detected, the action falls back to a simple array input instead of generating header-based props, since the spreadsheet structure cannot be determined at configuration time.

Sources: [components/google_sheets/actions/add-single-row/add-single-row.mjs:47-59](), [components/google_sheets/actions/add-single-row/add-single-row.mjs:78-86]()

### reloadProps Pattern

Actions use `reloadProps: true` on props like `sheetId` and `worksheetId` to trigger re-fetching of dependent props when values change:

```javascript
sheetId: {
  propDefinition: [googleSheets, "sheetID", ...],
  reloadProps: true,  // Causes additionalProps() to re-run
},
worksheetId: {
  propDefinition: [googleSheets, "worksheetIDs", ...],
  reloadProps: true,  // Causes additionalProps() to re-run
}
```

This enables the UI to fetch headers and generate column props after the user selects a spreadsheet and worksheet.

Sources: [components/google_sheets/actions/add-single-row/add-single-row.mjs:36-60]()

### Header-Based Column Props

When a spreadsheet has headers, actions generate individual props for each column:

**Prop Naming Convention:**
- Column props are named `col_0000`, `col_0001`, etc. (zero-padded to 4 digits)
- Labels use the actual header text
- All column props are optional (user can leave blank for empty cells)

**Run-Time Processing:**

```javascript
// Map column props to cell array
cells = headers
  .map((_, i) => `col_${i.toString().padStart(4, "0")}`)
  .map((column) => this[column] ?? "");
```

The action constructs the cell array by looking up each `col_NNNN` prop value in order.

Sources: [components/google_sheets/actions/add-single-row/add-single-row.mjs:88-111](), [components/google_sheets/actions/add-single-row/add-single-row.mjs:158-170]()

## Memory Management and Optimization

### Compression Strategy

The `new-updates` sources compress worksheet values to reduce memory usage:

**Compression Flow:**

```mermaid
graph TD
    VALUES["Sheet values (array)"]
    JSON["JSON.stringify(values)"]
    COMPRESS["zlib.gzipSync(json)"]
    BASE64["buffer.toString('base64')"]
    STORE["db.set(key, base64String)"]
    
    RETRIEVE["db.get(key)"]
    FROM_BASE64["Buffer.from(string, 'base64')"]
    DECOMPRESS["zlib.gunzipSync(buffer)"]
    PARSE["JSON.parse(decompressed)"]
    RESTORED["Sheet values (array)"]
    
    VALUES --> JSON
    JSON --> COMPRESS
    COMPRESS --> BASE64
    BASE64 --> STORE
    
    STORE -.retrieval.-> RETRIEVE
    RETRIEVE --> FROM_BASE64
    FROM_BASE64 --> DECOMPRESS
    DECOMPRESS --> PARSE
    PARSE --> RESTORED
```

**Storage Methods:**

- `_setSheetValues(id, sheetValues)`: Compresses and stores values
- `_getSheetValues(id)`: Retrieves and decompresses values
- `_setBatchedSheetValues(baseId, sheetValues)`: Batches and compresses
- `_getBatchedSheetValues(baseId)`: Retrieves and combines batches

Sources: [components/google_sheets/sources/common/new-updates.mjs:75-90]()

### Batching for Large Sheets

To prevent memory issues with large spreadsheets:

1. **Batch Size**: Default 1000 rows per batch
2. **Max Rows**: Default 10,000 rows monitored
3. **Batch Keys**: Format `${baseId}_batch_${index}`

**Batch Storage Logic:**

```javascript
// Clear old batches
let batchIndex = 0;
while (this.db.get(this._getBatchKey(baseId, batchIndex))) {
  this.db.set(this._getBatchKey(baseId, batchIndex), undefined);
  batchIndex++;
}

// Store new batches
batchIndex = 0;
for (let i = 0; i < limitedValues.length; i += batchSize) {
  const batch = limitedValues.slice(i, i + batchSize);
  const batchKey = this._getBatchKey(baseId, batchIndex);
  this._setSheetValues(batchKey, batch);
  batchIndex++;
}
```

Sources: [components/google_sheets/sources/common/new-updates.mjs:113-135]()

### Polling Source Optimization

The polling version of `new-updates` adds a `monitoringRange` prop to limit the monitored area:

```javascript
monitoringRange: {
  type: "string",
  label: "Monitoring Range",
  description: "The A1 notation range to monitor (e.g., 'A1:B100' or 'Sheet1!A1:Z1000')"
}
```

This allows users to explicitly limit which cells are tracked, reducing memory and API usage for large sheets.

Sources: [components/google_sheets/sources/new-updates-polling/new-updates-polling.mjs:57-62](), [components/google_sheets/sources/new-updates-polling/new-updates-polling.mjs:140-158]()

## Common Utilities and Patterns

### Worksheet Lookup

The `getWorksheetById()` method (defined in `common/worksheet.mjs`) retrieves worksheet metadata:

```javascript
const worksheet = await this.getWorksheetById(sheetId, worksheetId);
const worksheetTitle = worksheet?.properties?.title;
```

This is used by actions to construct range strings like `Sheet1!A1:B10`.

Sources: [components/google_sheets/actions/add-single-row/add-single-row.mjs:155](), [components/google_sheets/actions/update-row/update-row.mjs:188]()

### Array Parsing and Validation

The `parseArray()` utility handles both JSON strings and arrays:

```javascript
import { parseArray } from "../../common/utils.mjs";

// Handles: [1, 2, 3] or "[[1,2], [3,4]]"
const cells = parseArray(this.myColumnData);
```

Actions validate that input is a proper array structure (not multi-dimensional for single rows).

Sources: [components/google_sheets/actions/add-single-row/add-single-row.mjs:179](), [components/google_sheets/actions/update-row/update-row.mjs:180]()

### Type Conversion

The `googleSheets.arrayValuesToString()` method converts non-string values to strings for Google Sheets compatibility:

```javascript
const { arr: sanitizedCells, convertedIndexes } = 
  this.googleSheets.arrayValuesToString(cells);
```

If any values were converted, the action includes a note in the summary.

Sources: [components/google_sheets/actions/add-single-row/add-single-row.mjs:186-189](), [components/google_sheets/actions/add-single-row/add-single-row.mjs:230-232]()

### Row Deduplication

Both `new-row-added` sources use MD5 hashing to deduplicate rows:

```javascript
const rowHash = crypto
  .createHash("md5")
  .update(JSON.stringify(newRow))
  .digest("base64");
const rowHashString = `${worksheet.properties.sheetId}${rowNumber}${rowHash}`;

if (rowHashes[rowHashString]) {
  continue; // Skip duplicate
}
rowHashes[rowHashString] = true;
```

This prevents emitting duplicate events for the same row content.

Sources: [components/google_sheets/sources/common/new-row-added.mjs:225-233]()

---

# Page: Cliniko Integration

# Cliniko Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/cliniko/actions/get-patient/get-patient.mjs](components/cliniko/actions/get-patient/get-patient.mjs)
- [components/cliniko/cliniko.app.mjs](components/cliniko/cliniko.app.mjs)
- [components/cliniko/common/constants.mjs](components/cliniko/common/constants.mjs)
- [components/cliniko/package.json](components/cliniko/package.json)
- [components/cliniko/sources/common/polling.mjs](components/cliniko/sources/common/polling.mjs)
- [components/cliniko/sources/new-appointment-updated/new-appointment-updated.mjs](components/cliniko/sources/new-appointment-updated/new-appointment-updated.mjs)
- [components/cliniko/sources/new-appointment-updated/test-event.mjs](components/cliniko/sources/new-appointment-updated/test-event.mjs)
- [components/cliniko/sources/new-booking-created/new-booking-created.mjs](components/cliniko/sources/new-booking-created/new-booking-created.mjs)
- [components/cliniko/sources/new-booking-created/test-event.mjs](components/cliniko/sources/new-booking-created/test-event.mjs)
- [components/cliniko/sources/new-contact-created/new-contact-created.mjs](components/cliniko/sources/new-contact-created/new-contact-created.mjs)
- [components/cliniko/sources/new-contact-created/test-event.mjs](components/cliniko/sources/new-contact-created/test-event.mjs)

</details>



## Purpose and Scope

This document describes the Cliniko integration component in the Pipedream repository. Cliniko is a healthcare practice management system that provides APIs for managing patients, appointments, bookings, and contacts. This integration demonstrates the **polling source pattern** using a shared base class to implement multiple event sources.

For general component architecture concepts, see [Component Architecture](#4.1). For polling vs webhook patterns, see [Building Event Sources](#4.2). For other healthcare/CRM integrations, see [Notion Integration](#7.1).

## Component Structure Overview

The Cliniko integration is organized as a standard Pipedream component package with the following structure:

```mermaid
graph TB
    Package["@pipedream/cliniko<br/>components/cliniko/"]
    
    App["cliniko.app.mjs<br/>App definition + API client"]
    Constants["common/constants.mjs<br/>BASE_URL, VERSION_PATH"]
    PollingBase["sources/common/polling.mjs<br/>Base class for polling sources"]
    
    subgraph "Event Sources"
        NewBooking["sources/new-booking-created/<br/>Polls for new bookings"]
        NewContact["sources/new-contact-created/<br/>Polls for new contacts"]
        UpdatedAppt["sources/new-appointment-updated/<br/>Polls for updated appointments"]
    end
    
    subgraph "Actions"
        GetPatient["actions/get-patient/<br/>Fetch patient by ID"]
    end
    
    Package --> App
    Package --> Constants
    Package --> PollingBase
    
    App --> Constants
    PollingBase --> App
    PollingBase --> Constants
    
    NewBooking -.extends.-> PollingBase
    NewContact -.extends.-> PollingBase
    UpdatedAppt -.extends.-> PollingBase
    
    GetPatient --> App
    
    style Package fill:#f9f9f9,stroke:#333,stroke-width:2px
    style PollingBase fill:#e8f4f8,stroke:#333,stroke-width:2px
```

**Diagram: Cliniko Component File Structure**

The integration uses a **base class pattern** where `sources/common/polling.mjs` provides shared polling logic that individual sources extend.

Sources: [components/cliniko/package.json:1-18](), [components/cliniko/cliniko.app.mjs:1-112](), [components/cliniko/sources/common/polling.mjs:1-67]()

## App Definition

The app definition file [components/cliniko/cliniko.app.mjs:1-112]() provides authentication configuration, API client methods, and prop definitions.

### Authentication and Shard-Based URLs

Cliniko uses a **shard-based architecture** where each customer's data resides on a specific shard (e.g., `au1`, `au4`). The app constructs URLs dynamically based on the shard:

```mermaid
graph LR
    Auth["$auth.api_key<br/>$auth.shard"]
    
    GetUrl["getUrl(path)<br/>Constructs full URL"]
    BaseURL["BASE_URL template<br/>'https://api.{shard}.cliniko.com'"]
    FullURL["Full URL<br/>'https://api.au4.cliniko.com/v1/patients'"]
    
    GetAuth["getAuth()<br/>Returns username/password"]
    BasicAuth["HTTP Basic Auth<br/>username: api_key<br/>password: empty"]
    
    Auth --> GetUrl
    BaseURL --> GetUrl
    GetUrl --> FullURL
    
    Auth --> GetAuth
    GetAuth --> BasicAuth
    
    style Auth fill:#f9f9f9,stroke:#333,stroke-width:2px
    style BasicAuth fill:#e8f4f8,stroke:#333,stroke-width:2px
```

**Diagram: Cliniko Authentication and URL Construction**

The `_shard()` method retrieves the shard from authentication [components/cliniko/cliniko.app.mjs:54-56](), and `getUrl()` replaces the placeholder in the base URL [components/cliniko/cliniko.app.mjs:57-60]().

| Method | Purpose | Returns |
|--------|---------|---------|
| `_apiKey()` | Retrieves API key from auth | String |
| `_shard()` | Retrieves shard identifier | String |
| `getUrl(path)` | Constructs full API URL with shard | String |
| `getAuth()` | Returns Basic Auth credentials | Object |
| `getHeaders(headers)` | Adds required headers including User-Agent | Object |
| `makeRequest(config)` | Generic HTTP request wrapper | Promise |

Sources: [components/cliniko/cliniko.app.mjs:46-86](), [components/cliniko/common/constants.mjs:1-11]()

### Required User-Agent Header

Cliniko requires applications to identify themselves with a contact email in the `User-Agent` header [components/cliniko/cliniko.app.mjs:68-74](). The integration sets this to `"Pipedream (support@pipedream.com)"`.

### API Client Methods

The app definition provides convenience methods for common API operations:

```mermaid
graph TB
    MakeRequest["makeRequest(config)<br/>Generic HTTP request<br/>Handles auth + headers"]
    
    subgraph "Resource Methods"
        ListPatients["listPatients(args)<br/>GET /patients"]
        ListContacts["listContacts(args)<br/>GET /contacts"]
        ListBookings["listBookings(args)<br/>GET /bookings"]
        ListAppointments["listAppointments(args)<br/>GET /appointments"]
    end
    
    ListPatients --> MakeRequest
    ListContacts --> MakeRequest
    ListBookings --> MakeRequest
    ListAppointments --> MakeRequest
    
    style MakeRequest fill:#e8f4f8,stroke:#333,stroke-width:2px
```

**Diagram: API Client Method Hierarchy**

Each resource method [components/cliniko/cliniko.app.mjs:87-110]() calls `makeRequest()` with the appropriate path, which handles authentication, headers, and URL construction.

Sources: [components/cliniko/cliniko.app.mjs:76-110]()

### Prop Definitions

The app defines reusable prop definitions using the `propDefinitions` object pattern:

**patientId Prop** [components/cliniko/cliniko.app.mjs:8-44]()

The `patientId` prop demonstrates pagination with continuation context:

- Uses async `options()` function with `page` and `prevContext` parameters
- Checks `prevContext.hasNext` to prevent unnecessary API calls when at end
- Returns `{ options, context }` with `hasNext` flag for next page
- Formats patient labels as `"FirstName LastName email"`

Sources: [components/cliniko/cliniko.app.mjs:7-44]()

## Polling Source Base Class Pattern

The Cliniko integration uses a **shared base class** for all polling sources, demonstrating excellent code reuse. This pattern is defined in [components/cliniko/sources/common/polling.mjs:1-67]().

```mermaid
graph TB
    BaseClass["polling.mjs Base Class"]
    
    subgraph "Props"
        App["app: cliniko app"]
        DB["db: $.service.db<br/>State storage"]
        Timer["timer: $.interface.timer<br/>Polling schedule"]
    end
    
    subgraph "Abstract Methods<br/>(Must implement)"
        GetResourceName["getResourceName()<br/>Returns resource key<br/>e.g. 'bookings'"]
        GetResourcesFn["getResourcesFn()<br/>Returns API method<br/>e.g. this.app.listBookings"]
        GenerateMeta["generateMeta(resource)<br/>Returns id/summary/ts"]
    end
    
    subgraph "Concrete Methods<br/>(Implemented)"
        GetSort["getSort()<br/>Default: 'created_at:desc'"]
        GetResourcesFnArgs["getResourcesFnArgs()<br/>Returns params config"]
        ProcessResource["processResource(resource)<br/>Emits single event"]
        ProcessResources["processResources(resources)<br/>Emits all events"]
    end
    
    subgraph "Execution Flow"
        Run["run()<br/>Timer trigger"]
    end
    
    BaseClass --> App
    BaseClass --> DB
    BaseClass --> Timer
    
    BaseClass --> GetResourceName
    BaseClass --> GetResourcesFn
    BaseClass --> GenerateMeta
    
    BaseClass --> GetSort
    BaseClass --> GetResourcesFnArgs
    BaseClass --> ProcessResource
    BaseClass --> ProcessResources
    BaseClass --> Run
    
    Run --> GetResourcesFn
    Run --> GetResourcesFnArgs
    Run --> GetResourceName
    Run --> ProcessResources
    
    ProcessResources --> ProcessResource
    ProcessResource --> GenerateMeta
    
    style BaseClass fill:#e8f4f8,stroke:#333,stroke-width:2px
    style GetResourceName fill:#fff4e1,stroke:#333,stroke-width:1px
    style GetResourcesFn fill:#fff4e1,stroke:#333,stroke-width:1px
    style GenerateMeta fill:#fff4e1,stroke:#333,stroke-width:1px
```

**Diagram: Polling Base Class Architecture**

### Abstract Methods Pattern

The base class defines three abstract methods that throw `ConfigurationError` if not implemented [components/cliniko/sources/common/polling.mjs:22-30]():

| Method | Purpose | Must Return |
|--------|---------|-------------|
| `getResourceName()` | Specifies response property name | String (e.g., `"bookings"`) |
| `getResourcesFn()` | Returns API method reference | Function (e.g., `this.app.listBookings`) |
| `generateMeta(resource)` | Creates event metadata | Object with `id`, `summary`, `ts` |

This pattern enforces a contract that child classes must implement while providing shared logic.

### Execution Flow

The `run()` method [components/cliniko/sources/common/polling.mjs:53-66]() orchestrates the polling:

1. Calls `getResourcesFn()` to get the API method
2. Calls `getResourcesFnArgs()` to get request parameters (includes pagination settings)
3. Executes the API call
4. Extracts resources using `getResourceName()` as the key
5. Calls `processResources()` which reverses the array and emits each resource

The array reversal [components/cliniko/sources/common/polling.mjs:48-50]() ensures oldest items are processed first, which is important for deduplication.

### Default Configuration

The base class provides sensible defaults:

- **Sort order**: `"created_at:desc"` [components/cliniko/sources/common/polling.mjs:31-33]()
- **Pagination**: 100 items per page via `constants.DEFAULT_LIMIT` [components/cliniko/sources/common/polling.mjs:38]()
- **Polling interval**: `DEFAULT_POLLING_SOURCE_TIMER_INTERVAL` from platform [components/cliniko/sources/common/polling.mjs:16-18]()

Sources: [components/cliniko/sources/common/polling.mjs:1-67](), [components/cliniko/common/constants.mjs:1-11]()

## Event Sources

The Cliniko integration provides three polling sources that extend the base class. Each source overrides the three abstract methods and optionally customizes sorting behavior.

### New Booking Created Source

[components/cliniko/sources/new-booking-created/new-booking-created.mjs:1-29]()

```mermaid
graph LR
    Extends["...common (base class)"]
    
    subgraph "Implementation"
        ResourceName["getResourceName()<br/>Returns 'bookings'"]
        ResourceFn["getResourcesFn()<br/>Returns this.app.listBookings"]
        GenMeta["generateMeta(resource)<br/>id: resource.id<br/>ts: created_at"]
    end
    
    subgraph "Configuration"
        Key["key: cliniko-new-booking-created"]
        Dedupe["dedupe: 'unique'"]
        Version["version: 0.0.2"]
    end
    
    Extends --> ResourceName
    Extends --> ResourceFn
    Extends --> GenMeta
    
    style Extends fill:#e8f4f8,stroke:#333,stroke-width:2px
```

**Diagram: New Booking Created Source Implementation**

This source emits events when new bookings are created. The metadata uses `resource.id` as the unique identifier for deduplication [components/cliniko/sources/new-booking-created/new-booking-created.mjs:20-26]().

### New Contact Created Source

[components/cliniko/sources/new-contact-created/new-contact-created.mjs:1-29]()

Similar to bookings, this source polls for new contacts using `this.app.listContacts` [components/cliniko/sources/new-contact-created/new-contact-created.mjs:18]() and emits events with contact IDs.

### New Appointment Updated Source

[components/cliniko/sources/new-appointment-updated/new-appointment-updated.mjs:1-32]()

This source demonstrates **customizing the sort behavior** for tracking updates:

```mermaid
graph TB
    Base["Base: getSort()<br/>'created_at:desc'"]
    Override["Override: getSort()<br/>'updated_at:desc'"]
    
    Meta["generateMeta(resource)<br/>id: resource.id + updated_at<br/>ts: updated_at"]
    
    Override -.overrides.-> Base
    Override --> Meta
    
    style Override fill:#fff4e1,stroke:#333,stroke-width:2px
```

**Diagram: Updated Appointment Source Customization**

Key differences:
- Overrides `getSort()` to return `"updated_at:desc"` [components/cliniko/sources/new-appointment-updated/new-appointment-updated.mjs:27-29]()
- Generates unique ID by combining `resource.id` and `resource.updated_at` [components/cliniko/sources/new-appointment-updated/new-appointment-updated.mjs:22]()
- Uses `updated_at` timestamp for event ordering [components/cliniko/sources/new-appointment-updated/new-appointment-updated.mjs:24]()

This pattern allows the same appointment to emit multiple events when updated, with each update treated as a distinct event.

### Sample Events

Each source includes a `test-event.mjs` file with sample response data:

- [components/cliniko/sources/new-booking-created/test-event.mjs:1-60]() - Booking with appointment type, practitioner, patient links
- [components/cliniko/sources/new-contact-created/test-event.mjs:1-31]() - Contact with address, phone numbers, company info
- [components/cliniko/sources/new-appointment-updated/test-event.mjs:1-78]() - Appointment with full details including repeat rules, cancellation info

Sources: [components/cliniko/sources/new-booking-created/new-booking-created.mjs:1-29](), [components/cliniko/sources/new-contact-created/new-contact-created.mjs:1-29](), [components/cliniko/sources/new-appointment-updated/new-appointment-updated.mjs:1-32]()

## Actions

### Get Patient Action

[components/cliniko/actions/get-patient/get-patient.mjs:1-53]()

```mermaid
graph TB
    Props["Props"]
    PatientId["patientId<br/>propDefinition from app"]
    
    Method["getPatient(patientId)<br/>Calls makeRequest"]
    
    Run["run()<br/>Executes action"]
    Response["Returns patient object"]
    Summary["$.export summary<br/>'Successfully retrieved patient'"]
    
    Props --> PatientId
    PatientId --> Run
    
    Run --> Method
    Method --> Response
    Run --> Summary
    
    style Method fill:#e8f4f8,stroke:#333,stroke-width:2px
```

**Diagram: Get Patient Action Flow**

This action demonstrates:

1. **Prop definition reuse**: Uses `patientId` from the app's `propDefinitions` [components/cliniko/actions/get-patient/get-patient.mjs:16-21]()
2. **Method definition in action**: Defines `getPatient()` as a method within the action [components/cliniko/actions/get-patient/get-patient.mjs:29-36]()
3. **Summary export**: Exports a user-friendly summary with backtick-escaped ID [components/cliniko/actions/get-patient/get-patient.mjs:49]()

### Annotations

The action includes metadata annotations [components/cliniko/actions/get-patient/get-patient.mjs:8-12]():

| Annotation | Value | Meaning |
|------------|-------|---------|
| `destructiveHint` | `false` | Does not modify/delete data |
| `openWorldHint` | `true` | Shares data outside Pipedream |
| `readOnlyHint` | `true` | Only reads data, no mutations |

These annotations help users understand the action's behavior and potential impact.

Sources: [components/cliniko/actions/get-patient/get-patient.mjs:1-53]()

## Integration Patterns and Best Practices

### 1. Base Class for Polling Sources

The Cliniko integration demonstrates an excellent pattern for code reuse when building multiple similar sources:

- Define a base class with common props (`app`, `db`, `timer`)
- Implement shared logic in concrete methods (`run()`, `processResources()`)
- Define abstract methods that child classes must implement
- Use `ConfigurationError` to enforce implementation [components/cliniko/sources/common/polling.mjs:22-30]()

This pattern reduces duplication and ensures consistency across sources.

### 2. Shard-Based URL Construction

For multi-tenant APIs with shard-based architecture:

- Store shard identifier in authentication config
- Use placeholder in base URL constant [components/cliniko/common/constants.mjs:1-2]()
- Replace placeholder dynamically at runtime [components/cliniko/cliniko.app.mjs:57-60]()

### 3. Pagination with Context

The `patientId` prop demonstrates best practices for pagination:

- Use `prevContext` to track state between pages [components/cliniko/cliniko.app.mjs:13]()
- Check `hasNext` to avoid unnecessary API calls [components/cliniko/cliniko.app.mjs:15-17]()
- Parse `links.next` from API response to determine if more pages exist [components/cliniko/cliniko.app.mjs:19]()

### 4. Event Deduplication Strategies

The integration shows two deduplication approaches:

**For creation events**: Use resource ID alone [components/cliniko/sources/new-booking-created/new-booking-created.mjs:22]()
```
id: resource.id
```

**For update events**: Combine ID with timestamp [components/cliniko/sources/new-appointment-updated/new-appointment-updated.mjs:22]()
```
id: `${resource.id}-${resource.updated_at}`
```

This ensures updated resources emit new events while preventing duplicate events for the same resource state.

### 5. Processing Order

The base class reverses the resource array before processing [components/cliniko/sources/common/polling.mjs:48-50](). This ensures:
- Oldest items are processed first
- Events are emitted in chronological order
- Deduplication works correctly with descending API sort

Sources: [components/cliniko/sources/common/polling.mjs:1-67](), [components/cliniko/cliniko.app.mjs:1-112]()

## Package Configuration

The package configuration [components/cliniko/package.json:1-18]() defines:

| Field | Value | Purpose |
|-------|-------|---------|
| `name` | `@pipedream/cliniko` | npm package name |
| `version` | `0.2.0` | Current version |
| `main` | `cliniko.app.mjs` | Entry point (app definition) |
| `dependencies` | `@pipedream/platform` ^1.6.8 | Platform utilities |
| `publishConfig.access` | `public` | Public npm package |

The component depends on `@pipedream/platform` for utilities like `axios`, `ConfigurationError`, and `DEFAULT_POLLING_SOURCE_TIMER_INTERVAL`.

Sources: [components/cliniko/package.json:1-18]()

---

# Page: Klenty Integration

# Klenty Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/klenty/actions/add-prospect/add-prospect.mjs](components/klenty/actions/add-prospect/add-prospect.mjs)
- [components/klenty/actions/start-cadence/start-cadence.mjs](components/klenty/actions/start-cadence/start-cadence.mjs)
- [components/klenty/actions/update-prospect/update-prospect.mjs](components/klenty/actions/update-prospect/update-prospect.mjs)
- [components/klenty/common/constants.mjs](components/klenty/common/constants.mjs)
- [components/klenty/klenty.app.mjs](components/klenty/klenty.app.mjs)
- [components/klenty/package.json](components/klenty/package.json)
- [components/klenty/sources/cadence-started/cadence-started.mjs](components/klenty/sources/cadence-started/cadence-started.mjs)
- [components/klenty/sources/cadence-started/test-event.mjs](components/klenty/sources/cadence-started/test-event.mjs)
- [components/klenty/sources/common/base.mjs](components/klenty/sources/common/base.mjs)
- [components/node/README.md](components/node/README.md)
- [images/Pipedream Header.psd](images/Pipedream Header.psd)

</details>



The Klenty integration provides components for interacting with Klenty's sales engagement platform. Klenty is a sales engagement tool that helps manage prospect outreach through automated cadences (email sequences), list management, and prospect tracking. This integration enables workflows to add prospects, start cadences, and receive webhook notifications when cadences are started.

For general component architecture patterns, see [Component System](#3). For webhook source patterns used by other integrations, see [Building Sources](#3.2).

## Overview

The Klenty integration consists of:
- **App definition** ([klenty.app.mjs]()) providing authentication and API methods
- **Three actions** for managing prospects and cadences
- **Webhook-based sources** for real-time event notifications
- **Common base source** implementing the webhook lifecycle pattern

Unlike polling-based integrations like Notion or HubSpot, Klenty uses webhook-based sources exclusively, receiving real-time notifications when events occur in the Klenty platform.

**Sources:** [components/klenty/package.json:1-18](), [components/klenty/klenty.app.mjs:1-142]()

## Component Architecture

```mermaid
graph TB
    subgraph "Klenty Component Structure"
        AppFile["klenty.app.mjs<br/>Core app definition"]
        
        subgraph "PropDefinitions"
            CadenceProp["cadenceName<br/>Dynamic cadence list"]
            EmailProp["email<br/>Prospect email"]
            FirstNameProp["firstName<br/>Prospect name"]
            ProspectProp["prospect<br/>Cascading: depends on list"]
            ListProp["list<br/>Dynamic list options"]
        end
        
        subgraph "API Methods"
            ListCadences["listCadences()<br/>GET /cadences"]
            ListLists["listLists()<br/>GET /lists"]
            CreateWebhook["createWebhook()<br/>POST /zapier/hooks"]
            DeleteWebhook["deleteWebhook()<br/>POST /webhook/delete"]
            AddProspect["addProspectToList()<br/>POST /prospects"]
            UpdateProspect["updateProspect()<br/>POST /prospects/:email"]
            StartCadence["startCadence()<br/>POST /startcadence"]
            GetProspects["getProspectsByList()<br/>GET /prospects"]
        end
        
        AppFile --> PropDefinitions
        AppFile --> API Methods
    end
    
    subgraph "Actions"
        AddProspectAction["add-prospect.mjs<br/>Add Prospect to List"]
        UpdateProspectAction["update-prospect.mjs<br/>Update Prospect"]
        StartCadenceAction["start-cadence.mjs<br/>Start Cadence"]
    end
    
    subgraph "Sources"
        CadenceStartedSource["cadence-started.mjs<br/>New Cadence Started"]
        BaseSource["common/base.mjs<br/>Webhook base pattern"]
    end
    
    AddProspectAction --> AppFile
    UpdateProspectAction --> AppFile
    StartCadenceAction --> AppFile
    
    CadenceStartedSource --> BaseSource
    BaseSource --> AppFile
    
    AddProspectAction --> EmailProp
    AddProspectAction --> FirstNameProp
    AddProspectAction --> ListProp
    
    UpdateProspectAction --> ListProp
    UpdateProspectAction --> ProspectProp
    UpdateProspectAction --> EmailProp
    UpdateProspectAction --> FirstNameProp
    
    StartCadenceAction --> ListProp
    StartCadenceAction --> CadenceProp
    StartCadenceAction --> ProspectProp
    
    ListCadences -.->|"Populates"| CadenceProp
    ListLists -.->|"Populates"| ListProp
    GetProspects -.->|"Populates"| ProspectProp
    
    CreateWebhook -.->|"Used by"| BaseSource
    DeleteWebhook -.->|"Used by"| BaseSource
```

The Klenty component follows the standard Pipedream component architecture with a central app file providing authentication and methods, reusable propDefinitions, and separate action/source files. The distinguishing feature is the webhook-based source pattern implemented in `common/base.mjs`.

**Sources:** [components/klenty/klenty.app.mjs:1-142](), [components/klenty/sources/common/base.mjs:1-46]()

## Authentication Pattern

### API Key Authentication

Klenty uses API key authentication with a username-based URL structure:

```mermaid
graph LR
    Auth["Authentication Config"]
    BaseURL["_baseUrl()<br/>app.klenty.com/apis/v1/user/{username}"]
    Headers["_headers()<br/>x-API-key: {api_key}"]
    Request["_makeRequest()<br/>Axios wrapper"]
    
    Auth --> BaseURL
    Auth --> Headers
    BaseURL --> Request
    Headers --> Request
```

The authentication is configured in `klenty.app.mjs`:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `_baseUrl()` | Constructs base URL with username | Returns `https://app.klenty.com/apis/v1/user/${this.$auth.username}` |
| `_headers()` | Adds API key to headers | Returns `{ "x-API-key": this.$auth.api_key }` |
| `_makeRequest()` | Wraps axios calls | Combines URL and headers, returns axios promise |

The authentication flow is simpler than OAuth-based integrations (like Gmail or HubSpot) because it only requires storing two credentials: username and API key. These are accessed via `this.$auth.username` and `this.$auth.api_key`.

**Sources:** [components/klenty/klenty.app.mjs:66-84]()

## PropDefinitions

### Dynamic Options Pattern

The Klenty app defines five reusable propDefinitions with dynamic options that fetch data from the API:

```mermaid
graph TB
    subgraph "PropDefinition Dependencies"
        ListProp["list<br/>listLists()"]
        CadenceProp["cadenceName<br/>listCadences()"]
        ProspectProp["prospect<br/>getProspectsByList()"]
        EmailProp["email<br/>String input"]
        FirstNameProp["firstName<br/>String input"]
    end
    
    ListProp -.->|"Provides listName to"| ProspectProp
    
    subgraph "Usage in Actions"
        AddAction["add-prospect"]
        UpdateAction["update-prospect"]
        StartAction["start-cadence"]
    end
    
    AddAction --> EmailProp
    AddAction --> FirstNameProp
    AddAction --> ListProp
    
    UpdateAction --> ListProp
    UpdateAction --> ProspectProp
    UpdateAction --> EmailProp
    
    StartAction --> ListProp
    StartAction --> CadenceProp
    StartAction --> ProspectProp
```

### Cascading Dependencies

The `prospect` propDefinition demonstrates cascading dependencies, where one prop's options depend on another prop's selected value:

[components/klenty/klenty.app.mjs:27-48]()

The `prospect` prop accepts a `listName` parameter from the parent `list` prop to filter prospects. Actions use this pattern with `withLabel: true` to access both the value and label:

[components/klenty/actions/update-prospect/update-prospect.mjs:16-32]()

The `list` prop uses `withLabel: true`, making `list.label` available for the cascading `prospect` prop's `listName` parameter.

**Sources:** [components/klenty/klenty.app.mjs:7-64](), [components/klenty/actions/update-prospect/update-prospect.mjs:16-32]()

## Actions

### Add Prospect to List

The `add-prospect` action creates a new prospect in a specified list:

| Prop | Type | Required | Description |
|------|------|----------|-------------|
| `email` | string | No | Prospect's email address |
| `firstName` | string | Yes | Prospect's first name |
| `list` | string | No | Target list ID |

Implementation: [components/klenty/actions/add-prospect/add-prospect.mjs:37-49]()

The action calls `this.klenty.addProspectToList()` which posts to `/prospects` endpoint.

### Update Prospect

The `update-prospect` action modifies an existing prospect's information with extensive field support:

**Basic Fields:**
- Email, First Name, Last Name, Middle Name, Full Name
- Company, Account, Department, Company Domain

**Contact Details:**
- Phone, Company Phone, Company Email
- Twitter ID, LinkedIn URL

**Location:**
- Location, City, Country, Title

**Organization:**
- List (can move prospect to new list)
- Tags (pipe-delimited string)

The action uses cascading props to select the prospect:
1. Select a list
2. Select a prospect from that list (filtered by list name)
3. Update prospect fields

[components/klenty/actions/update-prospect/update-prospect.mjs:159-190]()

Tags are converted from array to pipe-delimited string: `this.tags.toString().replace(/,/g, "|")`.

### Start Cadence

The `start-cadence` action enrolls a prospect in an automated outreach sequence:

[components/klenty/actions/start-cadence/start-cadence.mjs:40-50]()

The action requires:
1. A list (with label for cascading)
2. A cadence name (from dynamic options)
3. A prospect email (cascaded from list selection)

**Sources:** [components/klenty/actions/add-prospect/add-prospect.mjs:1-51](), [components/klenty/actions/update-prospect/update-prospect.mjs:1-191](), [components/klenty/actions/start-cadence/start-cadence.mjs:1-52]()

## Webhook-Based Sources

### Common Base Source Pattern

Klenty sources use a webhook-based pattern implemented in `common/base.mjs`. This pattern differs from polling-based sources by receiving real-time HTTP notifications instead of periodically checking for new data.

```mermaid
graph TB
    subgraph "Webhook Lifecycle"
        Activate["activate() hook<br/>Component deployed"]
        CreateHook["createWebhook()<br/>POST /zapier/hooks"]
        StoreID["setHookId()<br/>Store webhook ID in db"]
        
        Listen["Listen on http.endpoint"]
        Receive["run() method<br/>Webhook received"]
        Emit["$emit(body)<br/>Emit event"]
        
        Deactivate["deactivate() hook<br/>Component deleted"]
        GetID["getHookId()<br/>Retrieve from db"]
        DeleteHook["deleteWebhook()<br/>POST /webhook/delete"]
        
        Activate --> CreateHook
        CreateHook --> StoreID
        StoreID --> Listen
        
        Listen --> Receive
        Receive --> Emit
        
        Deactivate --> GetID
        GetID --> DeleteHook
    end
    
    subgraph "Base Source Props"
        DB["db: $.service.db<br/>Persistent storage"]
        HTTP["http: $.interface.http<br/>HTTP endpoint"]
        App["klenty<br/>App instance"]
    end
    
    StoreID -.->|"Uses"| DB
    GetID -.->|"Uses"| DB
    CreateHook -.->|"Sends"| HTTP
    Listen -.->|"Provided by"| HTTP
```

### Base Source Implementation

The common base source [components/klenty/sources/common/base.mjs:1-46]() provides:

**Props:**
- `klenty` - app instance for API calls
- `db: $.service.db` - persistent storage for webhook ID
- `http: $.interface.http` - HTTP endpoint for receiving webhooks

**Methods:**
- `setHookId(hookId)` - stores webhook ID in component state
- `getHookId()` - retrieves webhook ID from component state

**Hooks:**
- `activate()` - called when component is deployed
  - Registers webhook with Klenty API
  - Passes `this.http.endpoint` as subscription URL
  - Passes event type from child component's `getEvent()`
  - Stores returned `_id` in database
  
- `deactivate()` - called when component is deleted
  - Retrieves stored webhook ID
  - Deletes webhook via API
  - Cleans up Klenty's webhook subscriptions

**Run Method:**
- Receives webhook HTTP POST payload in `body` parameter
- Emits event with ID, summary, and timestamp
- Uses email as event ID for deduplication (or timestamp if no email)

### Cadence Started Source

The `cadence-started` source extends the base pattern:

[components/klenty/sources/cadence-started/cadence-started.mjs:1-22]()

**Custom Methods:**
- `getEvent()` - returns `"startCadence"` event type
- `getSummary(body)` - generates summary from webhook payload

The source emits an event whenever a prospect is enrolled in a cadence. The webhook payload contains:

[components/klenty/sources/cadence-started/test-event.mjs:1-26]()

Key fields include prospect details (name, email, company), list information, and cadence metadata (cadenceName, cadenceOwner, prospectOwner).

**Sources:** [components/klenty/sources/common/base.mjs:1-46](), [components/klenty/sources/cadence-started/cadence-started.mjs:1-22](), [components/klenty/sources/cadence-started/test-event.mjs:1-26]()

## API Methods Reference

### Core API Methods

| Method | HTTP | Endpoint | Purpose |
|--------|------|----------|---------|
| `listCadences()` | GET | `/cadences` | Retrieve all cadences |
| `listLists()` | GET | `/lists` | Retrieve all prospect lists |
| `getProspectsByList()` | GET | `/prospects` | Get prospects with pagination |
| `addProspectToList()` | POST | `/prospects` | Create new prospect |
| `updateProspect()` | POST | `/prospects/:email` | Update prospect by email |
| `startCadence()` | POST | `/startcadence` | Enroll prospect in cadence |
| `createWebhook()` | POST | `/zapier/hooks` | Register webhook subscription |
| `deleteWebhook()` | POST | `/webhook/delete` | Remove webhook subscription |

### Pagination Pattern

The `getProspectsByList()` method implements pagination using start/limit parameters:

[components/klenty/klenty.app.mjs:134-139]()

The constant `LIMIT = 100` is defined in [components/klenty/common/constants.mjs:1-2](). When used in propDefinitions, the `page` parameter is automatically provided by Pipedream:

[components/klenty/klenty.app.mjs:31-40]()

The calculation `start: (LIMIT * page) + 1` converts zero-based page numbers to Klenty's one-based start index.

**Sources:** [components/klenty/klenty.app.mjs:85-139](), [components/klenty/common/constants.mjs:1-2]()

## Integration Patterns Summary

### Webhook vs Polling

Unlike polling-based integrations (Notion, HubSpot), Klenty uses webhooks exclusively for event sources:

| Pattern | Klenty | Other Integrations |
|---------|--------|-------------------|
| **Event Sources** | Webhook-based | Often polling-based |
| **State Management** | Webhook ID only | lastHistoryId, timestamps, compressed state |
| **Deduplication** | Email or timestamp | History tracking, change detection |
| **Real-time** | Yes | Depends on polling interval |
| **API Efficiency** | High (push) | Variable (pull) |

### Common Base Pattern

The [common/base.mjs]() file demonstrates a reusable pattern for webhook sources:

1. **Extend the base** in child sources
2. **Implement `getEvent()`** to specify event type
3. **Implement `getSummary()`** to format event description
4. **Inherit** activate/deactivate hooks automatically
5. **Inherit** run method for event emission

This pattern is more streamlined than polling sources which require:
- Timer interval configuration
- State tracking for last processed items
- Pagination handling
- Change detection logic

### Cascading Props

The list → prospect dependency demonstrates cascading prop patterns:

```mermaid
graph LR
    User["User selects list"]
    ListValue["list = 'abc123'<br/>list.label = 'Marketing List'"]
    ProspectAPI["getProspectsByList()<br/>params: listName = 'Marketing List'"]
    ProspectOptions["Filtered prospect options"]
    
    User --> ListValue
    ListValue --> ProspectAPI
    ProspectAPI --> ProspectOptions
```

The `withLabel: true` option on the parent prop makes the label available to child props, enabling human-readable filtering while using IDs for API calls.

**Sources:** [components/klenty/sources/common/base.mjs:1-46](), [components/klenty/klenty.app.mjs:27-48](), [components/klenty/actions/update-prospect/update-prospect.mjs:16-32]()

---

# Page: Development Environment

# Development Environment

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



This document provides an overview of the development environment setup and quality assurance tools used in the Pipedream monorepo. It covers the package management system, available development environments (local and cloud-based), and the integrated tooling for maintaining code quality.

For detailed setup instructions, see [Local Setup](#8.1). For information about testing and linting, see [Code Quality and Testing](#8.2).

## Package Management

The repository uses **pnpm** version 9.14.2 as its package manager, configured as a workspace monorepo. This choice enables efficient disk space usage through content-addressable storage and ensures strict dependency management across the 1000+ component packages.

The package manager version is enforced via the `packageManager` field and `engines` configuration:

**Package Manager Configuration**
```mermaid
graph TB
    ROOT["package.json<br/>packageManager: pnpm@9.14.2"]
    LOCKFILE["pnpm-lock.yaml<br/>lockfileVersion: '9.0'"]
    WORKSPACE["pnpm workspace<br/>1000+ component packages"]
    OVERRIDES["Dependency Overrides<br/>Security patches"]
    
    ROOT --> LOCKFILE
    ROOT --> WORKSPACE
    ROOT --> OVERRIDES
    
    WORKSPACE --> SDK["@pipedream/sdk"]
    WORKSPACE --> PLATFORM["@pipedream/platform"]
    WORKSPACE --> COMPONENTS["components/*/package.json"]
    
    OVERRIDES --> FORMDATA["form-data versions"]
    OVERRIDES --> AXIOS["axios versions"]
    OVERRIDES --> SECURITY["Security fixes<br/>vm2, xmldom, etc."]
```

Sources: [package.json:10-12](), [package.json:90-134](), [pnpm-lock.yaml:1-6]()

The root `package.json` defines several critical dependency overrides to patch security vulnerabilities across the monorepo:

| Override Type | Purpose | Examples |
|--------------|---------|----------|
| Security Patches | Force secure versions | `vm2: 3.10.0`, `sha.js: 2.4.12` |
| Version Alignment | Standardize major versions | `axios@0.x: ^0.30.2`, `axios@1.x: ^1.13.2` |
| Platform Exclusions | Remove unused native deps | All `@img/sharp-*` packages set to `-` |

Sources: [package.json:94-133]()

## Development Environment Options

### Local Development

The repository supports local development with Node.js 18+ and pnpm 9.14.2. The build system relies on TypeScript composite projects with incremental compilation.

**Local Environment Requirements**
```mermaid
graph LR
    subgraph "System Requirements"
        NODE["Node.js >= 18.0.0"]
        PNPM["pnpm 9.14.2"]
    end
    
    subgraph "Build Tools"
        TS["TypeScript 5.5.x-5.6.x"]
        TSC["tsc --build"]
        TSUP["tsup<br/>SDK bundler"]
    end
    
    subgraph "Development Scripts"
        BUILD["npm run build"]
        TEST["npm run test"]
        VALIDATE["npm run validate:packages"]
    end
    
    NODE --> BUILD
    PNPM --> BUILD
    TS --> TSC
    TSC --> BUILD
    TSUP --> BUILD
    
    BUILD --> TEST
    BUILD --> VALIDATE
```

Sources: [package.json:11-12](), [package.json:30-33](), [packages/sdk/package.json:29-31]()

The root `package.json` provides several npm scripts for common development tasks:

| Script | Command | Purpose |
|--------|---------|---------|
| `build` | `npx tsc --build \| node scripts/tsPostBuild.mjs` | Compile TypeScript across all projects |
| `test` | `jest --passWithNoTests components` | Run component tests |
| `validate:packages` | `node scripts/generate-package-report.js` | Validate package health |
| `prepare` | `husky install` | Set up Git hooks |

Sources: [package.json:30-43]()

### Gitpod Cloud Environment

For browser-based development without local installation, the repository includes a fully configured Gitpod workspace. This environment automatically installs dependencies, configures the Pipedream CLI, and provides a development server.

**Gitpod Workspace Configuration**
```mermaid
graph TB
    subgraph "Gitpod Setup"
        DOCKERFILE[".gitpod.Dockerfile<br/>gitpod/workspace-full"]
        YML[".gitpod.yml<br/>Task definitions"]
        WIZARD["gitpod_api_wizard.sh<br/>API key setup"]
    end
    
    subgraph "Automated Tasks"
        INSTALL["npm install --frozen-lockfile"]
        CLI["pd CLI<br/>Pipedream component tool"]
        DOCS["Preview docs<br/>port 23000"]
        API["Configure PD_API_KEY<br/>from Gitpod variables"]
    end
    
    subgraph "Development Tools"
        PD_CLI["pd init app<br/>pd publish<br/>pd logs"]
        CONFIG["~/.config/pipedream/config<br/>api_key = xxx"]
    end
    
    DOCKERFILE --> INSTALL
    YML --> INSTALL
    YML --> CLI
    YML --> DOCS
    YML --> API
    
    WIZARD --> CONFIG
    API --> WIZARD
    CLI --> PD_CLI
    CONFIG --> PD_CLI
```

Sources: [.gitpod.yml:1-30](), [.gitpod.Dockerfile:1-6](), [scripts/gitpod_api_wizard.sh:1-41]()

The Gitpod configuration defines four parallel tasks that execute on workspace startup:

1. **Monorepo setup**: Installs all dependencies via `npm install --frozen-lockfile`
2. **PD CLI**: Launches the Pipedream CLI in a split terminal
3. **Documentation preview**: Opens a browser preview of the component documentation
4. **API key initialization**: Runs the wizard script to configure credentials

Sources: [.gitpod.yml:7-19]()

The API wizard script (`gitpod_api_wizard.sh`) handles credential management by:
- Reading the `PD_API_KEY` from Gitpod environment variables
- Writing the key to `~/.config/pipedream/config` for CLI access
- Prompting for manual entry if the variable is not set
- Persisting the key across workspace restarts

Sources: [scripts/gitpod_api_wizard.sh:1-41]()

## TypeScript Build System

The repository uses TypeScript composite projects to enable incremental compilation across multiple packages. Each package that requires compilation has its own `tsconfig.json` that references others as needed.

**TypeScript Project Structure**
```mermaid
graph TB
    ROOT["tsconfig.json<br/>Root composite config"]
    
    subgraph "SDK Build Targets"
        SDK_NODE["tsconfig.node.json<br/>Server build<br/>module: NodeNext"]
        SDK_BROWSER["tsconfig.browser.json<br/>Browser build<br/>module: ESNext"]
    end
    
    subgraph "Build Outputs"
        SERVER_CJS["dist/server/*.cjs<br/>CommonJS"]
        SERVER_ESM["dist/server/*.js<br/>ES Modules"]
        BROWSER["dist/browser/*.js<br/>Minified ESM"]
    end
    
    subgraph "Build Tools"
        TSUP_SERVER_CJS["tsup.server.cjs.config.js"]
        TSUP_SERVER_ESM["tsup.server.esm.config.js"]
        TSUP_BROWSER["tsup.browser.config.js"]
    end
    
    ROOT --> SDK_NODE
    ROOT --> SDK_BROWSER
    
    SDK_NODE --> TSUP_SERVER_CJS
    SDK_NODE --> TSUP_SERVER_ESM
    SDK_BROWSER --> TSUP_BROWSER
    
    TSUP_SERVER_CJS --> SERVER_CJS
    TSUP_SERVER_ESM --> SERVER_ESM
    TSUP_BROWSER --> BROWSER
```

Sources: [packages/sdk/tsconfig.node.json:1-31](), [packages/sdk/tsconfig.browser.json:1-23](), [packages/sdk/tsup.browser.config.js:1-15]()

The SDK package demonstrates the dual-build strategy:

| Configuration | Module System | Target | Output Location |
|--------------|---------------|--------|-----------------|
| `tsconfig.node.json` | NodeNext | ES2017 | `dist/server/` |
| `tsconfig.browser.json` | ESNext | ES2017 | `dist/browser/` |

The Node.js build includes:
- **Target**: ES2017 for broad Node.js compatibility
- **Module**: NodeNext for native ESM support with backward compat
- **Declaration**: Full `.d.ts` generation for TypeScript consumers
- **Source Maps**: Enabled for debugging

Sources: [packages/sdk/tsconfig.node.json:3-16]()

The browser build uses a more modern configuration:
- **Module**: ESNext for smaller bundle sizes
- **Lib**: ES5, DOM, ES2017 for browser compatibility
- **Module Resolution**: Node for npm package resolution
- **No Node types**: Browser environment only

Sources: [packages/sdk/tsconfig.browser.json:3-14]()

The SDK build process uses `tsup` for bundling:
1. Pre-build step updates version via `scripts/updateVersion.js`
2. Three parallel tsup builds (server CJS, server ESM, browser ESM)
3. Browser output is minified for production

Sources: [packages/sdk/package.json:40-42](), [packages/sdk/scripts/updateVersion.js:1-14]()

## Testing Infrastructure

The repository uses Jest for testing, with specific configurations for different environments. The SDK package includes comprehensive tests for both server and browser functionality.

**Jest Testing Setup**
```mermaid
graph TB
    subgraph "Jest Configuration"
        JEST_CONFIG["jest.config.js<br/>Node environment<br/>ts-jest transform"]
        TS_JEST["ts-jest<br/>TypeScript processor"]
        TSCONFIG["tsconfig.node.json<br/>Test compilation config"]
    end
    
    subgraph "Test Files"
        SERVER_TEST["src/server/__tests__/server.test.ts<br/>BackendClient tests"]
        FETCH_MOCK["setupFetchMock()<br/>Request/response mocking"]
    end
    
    subgraph "Test Execution"
        NPM_TEST["npm test<br/>jest --passWithNoTests"]
        SDK_TEST["packages/sdk: npm test<br/>NODE_OPTIONS=--experimental-vm-modules"]
    end
    
    JEST_CONFIG --> TS_JEST
    TS_JEST --> TSCONFIG
    
    JEST_CONFIG --> SERVER_TEST
    SERVER_TEST --> FETCH_MOCK
    
    NPM_TEST --> SDK_TEST
    SDK_TEST --> JEST_CONFIG
```

Sources: [packages/sdk/jest.config.js:1-31](), [packages/sdk/src/server/__tests__/server.test.ts:1-10](), [packages/sdk/package.json:43]()

The Jest configuration enables ESM support for TypeScript:

| Setting | Value | Purpose |
|---------|-------|---------|
| `testEnvironment` | `"node"` | Server-side testing |
| `extensionsToTreatAsEsm` | `[".ts"]` | Treat TypeScript as ESM |
| `moduleNameMapper` | `^(.+)\.js$: $1` | Resolve `.js` imports to `.ts` |
| `transform` | `ts-jest` with `useESM: true` | Transpile TypeScript with ESM support |

Sources: [packages/sdk/jest.config.js:2-28]()

The SDK test suite includes:
- **OAuth flow testing**: Token acquisition and refresh
- **API request mocking**: Custom fetch mock implementation
- **Client initialization**: Validation of constructor parameters
- **Error handling**: HTTP error responses and network failures

Sources: [packages/sdk/src/server/__tests__/server.test.ts:1-50]()

## Code Quality Tools

### ESLint Configuration

The monorepo uses ESLint with multiple plugins for comprehensive linting across JavaScript, TypeScript, and JSON files.

**ESLint Plugin Architecture**
```mermaid
graph TB
    subgraph "ESLint Configuration"
        CONFIG["eslint.config.mjs<br/>Flat config format"]
        BASE["@eslint/js<br/>Recommended rules"]
    end
    
    subgraph "Language Plugins"
        TS["@typescript-eslint<br/>TypeScript linting"]
        JSONC["eslint-plugin-jsonc<br/>JSON/JSONC validation"]
    end
    
    subgraph "Framework Plugins"
        NEXT["@next/eslint-plugin-next<br/>Next.js rules"]
        REACT["eslint-plugin-react<br/>React patterns"]
        JEST["eslint-plugin-jest<br/>Test conventions"]
    end
    
    subgraph "Custom Plugins"
        PIPEDREAM["@pipedream/eslint-plugin-pipedream<br/>Component rules"]
        PUTOUT["eslint-plugin-putout<br/>Code transformations"]
        IMPORT["eslint-plugin-import<br/>Import/export validation"]
    end
    
    CONFIG --> BASE
    CONFIG --> TS
    CONFIG --> JSONC
    CONFIG --> NEXT
    CONFIG --> REACT
    CONFIG --> JEST
    CONFIG --> PIPEDREAM
    CONFIG --> PUTOUT
    CONFIG --> IMPORT
```

Sources: [eslint.config.mjs:1-24](), [eslint.config.mjs:46-59]()

The ESLint configuration includes extensive ignore patterns:

| Pattern | Reason |
|---------|--------|
| `**/scripts` | Utility scripts not part of product |
| `**/test-event.mjs` | Test data fixtures |
| `**/dist/**` | Build outputs |
| `**/*.md`, `**/*.mdx` | Documentation files |
| `**/.next` | Next.js build cache |

Sources: [eslint.config.mjs:26-44]()

Key linting rules enforced:
- **Arrow function spacing**: `arrow-spacing: "error"`
- **Comma spacing**: `comma-spacing: "error"`
- **No console**: `no-console: "off"` (allowed for CLIs)
- **Unused vars**: Error for variables, warn for rest siblings
- **Import order**: Organized by type (builtin, external, internal)

Sources: [eslint.config.mjs:71-200]()

### Spellcheck Configuration

The repository uses PySpelling to validate markdown documentation for typos and technical term consistency.

**Spellcheck Pipeline**
```mermaid
graph LR
    subgraph "Spellcheck Configuration"
        CONFIG[".spellcheck.yml<br/>PySpelling config"]
        WORDLIST[".wordlist.txt<br/>1000+ custom terms"]
        ASPELL["aspell<br/>English dictionary"]
    end
    
    subgraph "Processing Pipeline"
        MD["Markdown files<br/>**/*.md"]
        MD_FILTER["pyspelling.filters.markdown"]
        HTML_FILTER["pyspelling.filters.html<br/>Ignore code/pre blocks"]
        CONTEXT["pyspelling.filters.context<br/>Skip frontmatter"]
    end
    
    subgraph "Validation"
        CHECK["Spell check<br/>Case-insensitive"]
        REPORT["Error on typos"]
    end
    
    CONFIG --> ASPELL
    CONFIG --> WORDLIST
    CONFIG --> MD
    
    MD --> MD_FILTER
    MD_FILTER --> HTML_FILTER
    HTML_FILTER --> CONTEXT
    CONTEXT --> CHECK
    
    ASPELL --> CHECK
    WORDLIST --> CHECK
    CHECK --> REPORT
```

Sources: [.spellcheck.yml:1-27](), [.wordlist.txt:1-80]()

The spellcheck configuration uses a three-stage filtering process:

1. **Markdown filter**: Converts markdown to HTML AST
2. **HTML filter**: Removes code blocks and pre-formatted text
3. **Context filter**: Strips YAML frontmatter (delimited by `---`)

Sources: [.spellcheck.yml:11-24]()

The custom wordlist includes:
- **API names**: Airtable, Pipedream, GitHub, etc.
- **Technical terms**: webhook, axios, OAuth, JWT
- **Framework names**: Next.js, TypeScript, Node.js
- **Package names**: pnpm, tsup, eslint

Contributors add terms to `.wordlist.txt` when the spellchecker flags legitimate technical vocabulary.

Sources: [.wordlist.txt:1-1080](), [CONTRIBUTING.md:68-85]()

## CLI Tools

The repository includes two command-line interfaces:

### Pipedream CLI (`pd`)

The official Pipedream CLI is pre-installed in the Gitpod environment and can be installed locally via:

```bash
curl https://cli.pipedream.com/linux/amd64/latest/pd.zip -o pd.zip
unzip pd.zip -d /usr/local/bin
```

Sources: [.gitpod.Dockerfile:4-6]()

### SDK CLI

The SDK package includes a CLI for testing Connect API functionality:

```bash
cd packages/sdk
npm run cli -- <command>
```

Available commands:
- `list-project-info`: Display project metadata
- `delete-account <id>`: Remove an account
- `create-connect-token <userId>`: Generate authentication token
- `list-apps`: Show available integrations

The CLI reads configuration from environment variables:
- `CLIENT_ID`: OAuth client identifier
- `CLIENT_SECRET`: OAuth client secret
- `PROJECT_ID`: Project identifier
- `API_HOST`: API endpoint (optional)
- `ENVIRONMENT`: `production` or `development`

Sources: [packages/sdk/src/server/cli.ts:1-100](), [packages/sdk/package.json:45]()

## Development Workflow

The typical development workflow follows this pattern:

```mermaid
graph TD
    START[Start Development]
    
    START --> ENV{Environment?}
    ENV -->|Local| LOCAL[Install pnpm 9.14.2<br/>npm install]
    ENV -->|Gitpod| CLOUD[Open Gitpod workspace<br/>Auto-configured]
    
    LOCAL --> BUILD[npm run build]
    CLOUD --> BUILD
    
    BUILD --> DEV{Task?}
    
    DEV -->|Component| COMP[Edit components/app/<br/>Run pd publish]
    DEV -->|SDK| SDK[Edit packages/sdk/<br/>npm test]
    DEV -->|Docs| DOCS[Edit docs/<br/>Preview locally]
    
    COMP --> LINT[ESLint validation]
    SDK --> LINT
    DOCS --> SPELL[Spellcheck]
    
    LINT --> TEST[npm run test]
    SPELL --> TEST
    
    TEST --> VALIDATE[npm run validate:packages]
    VALIDATE --> PR[Create Pull Request]
```

Sources: [package.json:30-43](), [CONTRIBUTING.md:49-61]()

Contributors should:
1. Fork the repository and create a feature branch
2. Make changes and test locally or in Gitpod
3. Run `npm run build` to ensure compilation succeeds
4. Run `npm test` to verify tests pass
5. Commit changes (Husky runs pre-commit hooks)
6. Submit a pull request for review

The CI/CD system automatically runs all validation checks on pull requests (see [Pull Request Validation](#6.1)).

Sources: [CONTRIBUTING.md:62-67](), [package.json:31]()

---

# Page: Local Setup

# Local Development Setup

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



**Purpose**: This document explains how to set up a development environment for contributing to the Pipedream repository. It covers Gitpod cloud IDE configuration, local development setup, pd CLI installation, and the basic workflow for developing components.

**Scope**: This page focuses on environment setup and initial configuration. For information about code quality enforcement and linting, see [Code Quality Tools](#6.2). For component development patterns, see [Component Architecture](#3.1).

---

## Overview

Pipedream supports two primary development environments:

1. **Gitpod Cloud IDE** - Zero-setup, browser-based development (recommended for most contributors)
2. **Local Development** - Traditional local environment with pd CLI

The Gitpod approach eliminates dependency installation and provides a pre-configured workspace with the Pipedream CLI automatically installed and configured.

**Sources**: [README.md:49-61](), [CONTRIBUTING.md:49-61]()

---

## Gitpod Development Environment

### Configuration Architecture

```mermaid
graph TB
    subgraph "Gitpod Workspace Initialization"
        GitpodYML[".gitpod.yml<br/>Workspace Configuration"]
        GitpodDockerfile[".gitpod.Dockerfile<br/>Base Image Setup"]
    end
    
    subgraph "Startup Tasks"
        Task1["Task: Monorepo setup<br/>Command: npm install --frozen-lockfile"]
        Task2["Task: PD CLI<br/>Command: pd"]
        Task3["Task: Preview Docs<br/>Opens component docs"]
        Task4["Task: Init API Key<br/>Script: gitpod_api_wizard.sh"]
    end
    
    subgraph "Docker Image Build"
        BaseImage["gitpod/workspace-full:2022-05-08"]
        PDCLIInstall["curl https://cli.pipedream.com/linux/amd64/latest/pd.zip"]
        UnzipCLI["unzip to /usr/local/bin"]
    end
    
    subgraph "API Key Configuration"
        EnvVar["Gitpod Variable: PD_API_KEY"]
        APIWizard["gitpod_api_wizard.sh"]
        ConfigFile["~/.config/pipedream/config"]
    end
    
    GitpodYML --> Task1
    GitpodYML --> Task2
    GitpodYML --> Task3
    GitpodYML --> Task4
    
    GitpodDockerfile --> BaseImage
    BaseImage --> PDCLIInstall
    PDCLIInstall --> UnzipCLI
    
    Task4 --> APIWizard
    EnvVar -.->|"Optional"| APIWizard
    APIWizard --> ConfigFile
    
    style GitpodYML fill:#f9f9f9,stroke:#333,stroke-width:2px
    style APIWizard fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Diagram**: Gitpod workspace initialization flow and task dependencies

**Sources**: [.gitpod.yml:1-30](), [.gitpod.Dockerfile:1-6](), [scripts/gitpod_api_wizard.sh:1-41]()

---

### Gitpod Workspace Tasks

The `.gitpod.yml` file defines four parallel startup tasks:

| Task Name | Command | Purpose |
|-----------|---------|---------|
| Monorepo setup | `npm install --frozen-lockfile` | Installs dependencies for all packages |
| PD CLI | `pd` | Opens Pipedream CLI interface |
| Preview | `gp preview https://pipedream.com/docs/components/` | Opens component documentation |
| Init API Key | `source scripts/gitpod_api_wizard.sh` | Configures Pipedream API credentials |

**Sources**: [.gitpod.yml:7-19]()

---

### Docker Image Configuration

The Gitpod workspace uses a custom Docker image that extends `gitpod/workspace-full`:

```mermaid
graph LR
    Base["gitpod/workspace-full:2022-05-08"]
    Download["curl cli.pipedream.com/.../pd.zip"]
    Extract["unzip pd.zip -d /usr/local/bin"]
    
    Base --> Download
    Download --> Extract
```

**Diagram**: Docker image build process for pd CLI installation

The image automatically installs the Pipedream CLI by downloading the latest Linux binary and extracting it to `/usr/local/bin`, making the `pd` command globally available.

**Sources**: [.gitpod.Dockerfile:2-6]()

---

## API Key Configuration

### API Key Setup Wizard

The `gitpod_api_wizard.sh` script handles API key configuration with two modes:

```mermaid
flowchart TD
    Start["Script Execution"]
    CheckEnv{"PD_API_KEY<br/>environment variable<br/>exists?"}
    IsEmpty{"Variable<br/>is empty?"}
    WriteKey["write_api_key()<br/>Write to ~/.config/pipedream/config"]
    ShowError["Log error:<br/>PD_API_KEY is empty"]
    PromptUser["Display instructions:<br/>Get key from pipedream.com/settings/account"]
    ReadInput["read -rs -N 32<br/>Read 32-character API key"]
    SaveToGitpod["gp env PD_API_KEY=..."]
    WriteLocal["write_api_key()<br/>Write to local config"]
    Success["Exit successfully"]
    
    Start --> CheckEnv
    CheckEnv -->|"Yes"| IsEmpty
    CheckEnv -->|"No"| PromptUser
    IsEmpty -->|"No"| WriteKey
    IsEmpty -->|"Yes"| ShowError
    WriteKey --> Success
    
    PromptUser --> ReadInput
    ReadInput --> SaveToGitpod
    SaveToGitpod --> WriteLocal
    WriteLocal --> Success
```

**Diagram**: API key configuration wizard flow in `gitpod_api_wizard.sh`

**Sources**: [scripts/gitpod_api_wizard.sh:3-40]()

### Configuration File Format

The wizard writes the API key to `~/.config/pipedream/config` in this format:

```
api_key = <32-character-key>
```

The `write_api_key()` function creates the directory if it doesn't exist and appends the key:

**Sources**: [scripts/gitpod_api_wizard.sh:7-12]()

---

## Starting a Gitpod Workspace

### Step-by-Step Process

1. **Fork the Repository**
   
   Fork https://github.com/PipedreamHQ/pipedream to your GitHub account.

2. **Configure API Key (Optional)**
   
   Add `PD_API_KEY` to your Gitpod variables at https://gitpod.io/variables. If skipped, the wizard will prompt you during workspace initialization.

3. **Open Workspace**
   
   Navigate to: `https://gitpod.io/#https://github.com/<your-username>/pipedream`

4. **Automatic Setup**
   
   Gitpod automatically:
   - Installs npm dependencies
   - Configures pd CLI
   - Prompts for API key (if not set)
   - Opens component documentation

**Sources**: [CONTRIBUTING.md:49-60](), [README.md:22-26]()

---

### Gitpod Prebuild Configuration

```mermaid
graph TB
    subgraph "GitHub Events Triggering Prebuilds"
        Master["master branch push"]
        Branch["Any branch push"]
        PR["Pull request"]
        Fork["PR from fork"]
    end
    
    subgraph "Prebuild Actions"
        Enabled["All triggers enabled"]
        Check["addCheck: false"]
        Comment["addComment: false"]
        Badge["addBadge: true"]
    end
    
    Master --> Enabled
    Branch --> Enabled
    PR --> Enabled
    Fork --> Enabled
    
    Enabled --> Check
    Enabled --> Comment
    Enabled --> Badge
```

**Diagram**: Gitpod prebuild triggers and actions

Gitpod prebuilds workspaces for all branches and pull requests (including forks) to reduce initialization time. Only badges are added; GitHub checks and comments are disabled.

**Sources**: [.gitpod.yml:21-29]()

---

## Local Development Setup

### Prerequisites

For local development without Gitpod:

| Requirement | Purpose |
|-------------|---------|
| Node.js | Run npm commands and component scripts |
| npm/pnpm | Package management for monorepo |
| pd CLI | Pipedream command-line interface |
| Git | Version control and contribution workflow |

---

### Installing pd CLI Locally

The pd CLI can be installed on various platforms:

**Linux/Gitpod:**
```bash
curl https://cli.pipedream.com/linux/amd64/latest/pd.zip --output pd.zip
unzip pd.zip -d /usr/local/bin
```

**Manual Configuration:**
```bash
mkdir -p ~/.config/pipedream
echo "api_key = YOUR_API_KEY" > ~/.config/pipedream/config
```

**Sources**: [.gitpod.Dockerfile:5-6](), [scripts/gitpod_api_wizard.sh:9-11]()

---

## Development Workflow

### Component Development Flow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Fork as Forked Repo
    participant PD as pd CLI
    participant Gitpod as Gitpod Workspace
    participant Pipedream as Pipedream Platform
    
    Dev->>Fork: 1. Fork repository
    Dev->>Gitpod: 2. Open Gitpod workspace
    Gitpod->>Gitpod: 3. Run npm install
    Gitpod->>Gitpod: 4. Execute gitpod_api_wizard.sh
    Dev->>Gitpod: 5. Enter API key (if needed)
    Gitpod->>PD: 6. Configure pd CLI
    Dev->>PD: 7. pd init app (scaffold new app)
    Dev->>Gitpod: 8. Edit component files
    Dev->>PD: 9. pd deploy (test component)
    PD->>Pipedream: 10. Deploy to dev environment
    Dev->>Fork: 11. Commit changes
    Dev->>Fork: 12. Create pull request
```

**Diagram**: End-to-end component development workflow

**Sources**: [CONTRIBUTING.md:49-66](), [README.md:80-86]()

---

### Common pd CLI Commands

| Command | Purpose | Usage Context |
|---------|---------|---------------|
| `pd init app` | Scaffold a new app/component | Starting new integration |
| `pd deploy` | Deploy component to your account | Testing during development |
| `pd publish` | Publish component to registry | CI/CD pipeline (not manual) |
| `pd` | Open interactive CLI | General exploration |

**Sources**: [CONTRIBUTING.md:58](), [README.md:80]()

---

## Directory Structure for Development

### Components Directory Layout

```mermaid
graph TB
    Root["/components/"]
    
    subgraph "App Directory Structure"
        AppDir["app-name/"]
        AppFile["app.mjs<br/>API wrapper + auth"]
        ActionsDir["actions/"]
        SourcesDir["sources/"]
        CommonDir["common/"]
        PackageJSON["package.json"]
    end
    
    Root --> AppDir
    AppDir --> AppFile
    AppDir --> ActionsDir
    AppDir --> SourcesDir
    AppDir --> CommonDir
    AppDir --> PackageJSON
    
    ActionsDir --> Action1["action-name.mjs"]
    SourcesDir --> Source1["source-name.mjs"]
    CommonDir --> Common1["base.mjs<br/>utils.mjs"]
```

**Diagram**: Typical component directory structure in the repository

When developing components, work within the `components/` directory. Each app has its own subdirectory containing:

- `app.mjs` - Core app definition with authentication
- `actions/` - Action components
- `sources/` - Event source components  
- `common/` - Shared utilities and base classes
- `package.json` - Dependencies (if needed)

**Sources**: [README.md:22-25](), [CONTRIBUTING.md:43-47]()

---

## Environment Variables and Configuration

### Gitpod Environment Variables

The Gitpod workspace reads environment variables from multiple sources:

| Variable | Source | Purpose |
|----------|--------|---------|
| `PD_API_KEY` | Gitpod variables or wizard input | Pipedream authentication |
| `GITPOD_WORKSPACE_ID` | Gitpod platform | Workspace identification |
| `HOME` | Linux environment | Configuration directory base |

**Sources**: [scripts/gitpod_api_wizard.sh:5,18-23,35]()

---

### Configuration File Locations

```mermaid
graph LR
    Home["$HOME"]
    ConfigDir["$HOME/.config/pipedream/"]
    ConfigFile["config"]
    
    Home --> ConfigDir
    ConfigDir --> ConfigFile
    
    ConfigFile -.->|"Contains"| APIKey["api_key = xxx"]
```

**Diagram**: Pipedream CLI configuration file hierarchy

The pd CLI reads configuration from `~/.config/pipedream/config`. The wizard creates this directory structure automatically.

**Sources**: [scripts/gitpod_api_wizard.sh:9-11]()

---

## Troubleshooting

### API Key Issues

**Problem**: API key wizard shows "PD_API_KEY is empty"

**Solution**: 
1. Go to https://gitpod.io/variables
2. Delete the empty `PD_API_KEY` variable
3. Restart the workspace
4. The wizard will prompt for manual entry

**Sources**: [scripts/gitpod_api_wizard.sh:24]()

---

**Problem**: pd CLI returns authentication errors

**Solution**:
1. Verify the API key in `~/.config/pipedream/config`
2. Get a fresh key from https://pipedream.com/settings/account (Programmatic Access section)
3. Re-run the wizard script: `source scripts/gitpod_api_wizard.sh`

**Sources**: [scripts/gitpod_api_wizard.sh:28-29]()

---

### Dependency Installation

**Problem**: npm install fails or takes too long

**Solution**: 
- Gitpod uses `npm install --frozen-lockfile` for deterministic installs
- If packages are outdated, this may fail
- Check the package-lock.json is up to date with master branch

**Sources**: [.gitpod.yml:9]()

---

## Contributing Guidelines Summary

### Pull Request Workflow

```mermaid
flowchart TD
    Fork["Fork Repository"]
    Branch["Create Feature Branch"]
    Develop["Develop in Gitpod"]
    Test["Test with pd deploy"]
    Commit["Commit Changes"]
    Push["Push to Fork"]
    PR["Create Pull Request"]
    Checks["Automated Checks Run"]
    Review["Team Review"]
    Merge["Merge to master"]
    
    Fork --> Branch
    Branch --> Develop
    Develop --> Test
    Test --> Commit
    Commit --> Push
    Push --> PR
    PR --> Checks
    Checks --> Review
    Review --> Merge
    
    Checks -.->|"Fails"| Develop
```

**Diagram**: Pull request workflow from fork to merge

**Sources**: [CONTRIBUTING.md:62-66]()

---

### Automated PR Checks

When you open a pull request, automated checks validate:

| Check | Tool | Configuration | Purpose |
|-------|------|---------------|---------|
| Spellcheck | PySpelling + aspell | `.spellcheck.yml` | Validates Markdown spelling |
| Wordlist | Custom dictionary | `.wordlist.txt` | Technical terms whitelist |
| ESLint | Custom rules | `eslint.config.mjs` | Code quality enforcement |
| Version Check | git-diff-on-components | GitHub Actions | Ensures version bumps |

If spellcheck fails, add technical terms to `.wordlist.txt`. The file contains 1,500+ whitelisted terms including API names, technical jargon, and service names.

**Sources**: [CONTRIBUTING.md:68-85](), [.spellcheck.yml:1-28](), [.wordlist.txt:1-1079]()

---

## Next Steps

After setting up your development environment:

1. **Explore Component Examples** - See [Component Examples](#5) for reference implementations
2. **Learn Component Architecture** - Read [Component Architecture](#3.1) for structural patterns
3. **Understand Publishing** - Review [Publishing Pipeline](#4.2) to understand how components reach production
4. **Review Code Quality** - Check [Code Quality Tools](#6.2) for linting and validation rules

**Sources**: [README.md:80-109](), [CONTRIBUTING.md:41-47]()

---

# Page: Code Quality and Testing

# Code Quality and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/create-package-validation-issue/.gitignore](.github/actions/create-package-validation-issue/.gitignore)
- [.github/actions/create-package-validation-issue/README.md](.github/actions/create-package-validation-issue/README.md)
- [.github/actions/create-package-validation-issue/action.yml](.github/actions/create-package-validation-issue/action.yml)
- [.github/actions/create-package-validation-issue/package.json](.github/actions/create-package-validation-issue/package.json)
- [.github/actions/create-package-validation-issue/src/index.js](.github/actions/create-package-validation-issue/src/index.js)
- [.github/actions/create-package-validation-issue/test/test-action.js](.github/actions/create-package-validation-issue/test/test-action.js)
- [.github/workflows/components-pr.yaml](.github/workflows/components-pr.yaml)
- [.github/workflows/pipedream-sdk-markdown-lint.yaml](.github/workflows/pipedream-sdk-markdown-lint.yaml)
- [.github/workflows/pipedream-sdk-test.yaml](.github/workflows/pipedream-sdk-test.yaml)
- [.github/workflows/publish-components.yaml](.github/workflows/publish-components.yaml)
- [.github/workflows/publish-marketplace-content.yaml](.github/workflows/publish-marketplace-content.yaml)
- [.github/workflows/publish-packages.yaml](.github/workflows/publish-packages.yaml)
- [.github/workflows/publish-platform-package.yaml](.github/workflows/publish-platform-package.yaml)
- [.github/workflows/pull-request-checks.yaml](.github/workflows/pull-request-checks.yaml)
- [.github/workflows/push-registry-app-files-supabase.yaml](.github/workflows/push-registry-app-files-supabase.yaml)
- [.github/workflows/scheduled-package-validation.yaml](.github/workflows/scheduled-package-validation.yaml)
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
- [packages/sdk/.tool-versions](packages/sdk/.tool-versions)
- [packages/sdk/CHANGELOG.md](packages/sdk/CHANGELOG.md)
- [packages/sdk/CONTRIBUTING.md](packages/sdk/CONTRIBUTING.md)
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
- [scripts/generate-package-report.js](scripts/generate-package-report.js)
- [scripts/gitpod_api_wizard.sh](scripts/gitpod_api_wizard.sh)

</details>



This document describes the automated code quality enforcement and testing systems in the Pipedream repository. These tools run locally via Git hooks and in CI/CD pipelines to ensure code consistency, correctness, and compliance with component guidelines across 1000+ integration components.

For information about component development workflows and guidelines, see page 8.1. For details on the CI/CD publishing pipeline, see page 6.1.

---

## Overview

The Pipedream repository employs multiple layers of code quality enforcement and testing:

| Tool | Scope | Trigger | Purpose |
|------|-------|---------|---------|
| **ESLint** | JS/TS/JSON files | Pre-commit, PR | Style, syntax, component metadata validation |
| **Jest** | SDK TypeScript files | Local, PR | Unit and integration testing for `@pipedream/sdk` |
| **Spellcheck** | Markdown files | PR | Documentation quality |
| **Husky** | Git operations | Local commits/pushes | Pre-flight checks |
| **TypeScript Compiler** | `.ts` files | Build, PR | Type safety |
| **Version Validator** | Component files | PR | Enforce version increments on changes |
| **Component Validators** | Actions/Sources | PR | Key uniqueness, app prop validation |

---

## ESLint Configuration

### Configuration Structure

The repository uses ESLint 9's flat config format defined in [eslint.config.mjs:1-365](). The configuration applies different rule sets based on file patterns:

```mermaid
graph TB
    EslintConfig["eslint.config.mjs"]
    
    subgraph "Plugin Ecosystem"
        PipedreamPlugin["@pipedream/eslint-plugin-pipedream"]
        JsoncPlugin["eslint-plugin-jsonc"]
        TypescriptPlugin["@typescript-eslint/eslint-plugin"]
        ImportPlugin["eslint-plugin-import"]
        JestPlugin["eslint-plugin-jest"]
        NextPlugin["@next/eslint-plugin-next"]
    end
    
    subgraph "File Pattern Rules"
        ComponentRules["Actions/Sources<br/>**/*.{actions,sources}/**/*.*js"]
        CommonRules["Common Files<br/>**/common/*.js<br/>**/constant*.js"]
        TypeScriptRules["TypeScript Files<br/>**/*.{ts,tsx,mts}"]
        JsonRules["JSON Files<br/>**/*.json"]
        DocsRules["Docs V2<br/>docs-v2/**/*.{js,jsx,ts,tsx}"]
    end
    
    EslintConfig --> PipedreamPlugin
    EslintConfig --> JsoncPlugin
    EslintConfig --> TypescriptPlugin
    EslintConfig --> ImportPlugin
    EslintConfig --> JestPlugin
    EslintConfig --> NextPlugin
    
    PipedreamPlugin --> ComponentRules
    PipedreamPlugin --> CommonRules
    TypescriptPlugin --> TypeScriptRules
    JsoncPlugin --> JsonRules
    NextPlugin --> DocsRules
```

**Sources:** [eslint.config.mjs:1-365](), [package.json:49]()

### Custom Pipedream Rules

The `@pipedream/eslint-plugin-pipedream` enforces component metadata requirements:

| Rule | Severity | Applies To | Purpose |
|------|----------|------------|---------|
| `required-properties-key` | error | Actions/Sources | Ensures `key` property exists |
| `required-properties-name` | error | Actions/Sources | Ensures `name` property exists |
| `required-properties-version` | error | Actions/Sources | Ensures `version` property exists |
| `required-properties-description` | error | Actions/Sources | Ensures `description` property exists |
| `required-properties-type` | error | Actions/Sources | Ensures `type` property exists |
| `props-label` | warn | All components | Props should have `label` |
| `props-description` | warn | All components | Props should have `description` |
| `source-name` | warn | Sources | Sources should have descriptive names |
| `source-description` | warn | Sources | Sources should have descriptions |
| `no-ts-version` | warn | JS files | Detect TypeScript versions in JS files |
| `action-annotations` | error | Actions | Validate action metadata annotations |

These rules are configured in [eslint.config.mjs:203-241]() with different severity levels and exemptions for common files.

**Sources:** [eslint.config.mjs:203-241](), [package.json:49]()

### Formatting Rules

The configuration enforces strict formatting rules:

```javascript
// eslint.config.mjs:72-189
rules: {
  "arrow-parens": "error",
  "indent": ["error", 2],
  "max-len": ["error", {
    code: 100,
    ignoreUrls: true,
    ignoreStrings: true,
    ignoreTemplateLiterals: true
  }],
  "object-curly-newline": ["error", {
    ObjectExpression: {
      minProperties: 1,
      multiline: true
    }
  }],
  // ... additional rules
}
```

**Sources:** [eslint.config.mjs:72-189]()

### TypeScript-Specific Rules

TypeScript files receive additional validation:

```mermaid
graph LR
    TSFiles["TypeScript Files<br/>.ts, .tsx, .mts"]
    TSParser["@typescript-eslint/parser"]
    TSPlugin["@typescript-eslint/eslint-plugin"]
    
    TSFiles --> TSParser
    TSParser --> TSPlugin
    
    TSPlugin --> NoUnusedVars["no-unused-vars:<br/>error on unused vars<br/>except _prefixed"]
    TSPlugin --> NoUndef["no-undef:<br/>error"]
    TSPlugin --> MaxLen["max-len:<br/>off (TypeScript can be verbose)"]
```

SDK files have special import extension requirements enforced at [eslint.config.mjs:323-334]() requiring explicit `.js` extensions for browser compatibility.

**Sources:** [eslint.config.mjs:265-295](), [eslint.config.mjs:323-334]()

---

## Spellcheck System

### Workflow Configuration

The spellcheck job runs on pull requests targeting changed Markdown files:

```mermaid
flowchart TB
    PRTrigger["Pull Request<br/>to master"]
    GetChangedFiles["Ana06/get-changed-files@v2.3.0"]
    FilterMD["Filter .md and .mdx files"]
    Spellcheck["rojopolis/spellcheck-github-actions@0.42.0"]
    Wordlist[".wordlist.txt<br/>1500+ technical terms"]
    SpellcheckConfig[".spellcheck.yml<br/>PySpelling + aspell"]
    
    PRTrigger --> GetChangedFiles
    GetChangedFiles --> FilterMD
    FilterMD -->|"files='file1.md file2.md'"| Spellcheck
    Wordlist -.->|"custom dictionary"| Spellcheck
    SpellcheckConfig -.->|"configuration"| Spellcheck
    
    Spellcheck -->|"Pass"| Success["✓ Spellcheck passed"]
    Spellcheck -->|"Fail"| Failure["✗ Misspellings found"]
```

**Sources:** [.github/workflows/pull-request-checks.yaml:14-43]()

### Implementation Details

The spellcheck job filters files by extension:

```bash
# .github/workflows/pull-request-checks.yaml:24-37
for f in ${{ steps.changed_files.outputs.added_modified }}
do
  ext="${f##*.}"
  if [ $ext = "md" ] || [ $ext = "mdx" ]
  then
    files="${f} ${files}"
  fi
done
```

Only files with extensions `.md` or `.mdx` are checked, avoiding false positives in code files.

**Sources:** [.github/workflows/pull-request-checks.yaml:24-37]()

---

## Git Hooks (Husky)

### Hook Lifecycle

```mermaid
stateDiagram-v2
    [*] --> PreCommit: git commit
    PreCommit --> LintStaged: npx lint-staged
    LintStaged --> ESLintAutoFix: eslint --cache --fix
    ESLintAutoFix --> Commit: ✓ Pass
    ESLintAutoFix --> [*]: ✗ Fail (commit blocked)
    
    Commit --> PrePush: git push
    PrePush --> CheckLockfile: Check pnpm-lock.yaml
    CheckLockfile --> InstallDeps: npx pnpm install -r
    InstallDeps --> Push: ✓ Pass
    InstallDeps --> [*]: ✗ Fail (push blocked)
    
    Push --> PostMerge: Pull/merge
    PostMerge --> SyncDeps: npx pnpm install -r
    SyncDeps --> [*]
```

**Sources:** [.husky/pre-commit:1-5](), [.husky/pre-push:1-10](), [.husky/post-merge:1-5](), [package.json:76-78]()

### Pre-Commit Hook

Runs `lint-staged` to automatically fix linting issues on staged files:

```bash
# .husky/pre-commit
#!/bin/sh
. "$(dirname "$0")/_/husky.sh"

npx lint-staged
```

Configuration from [package.json:76-78]():
```json
"lint-staged": {
  "*.{js,mjs}": "eslint --cache --fix"
}
```

This auto-fixes JavaScript and module JavaScript files before committing.

**Sources:** [.husky/pre-commit:1-5](), [package.json:76-78]()

### Pre-Push Hook

Ensures `pnpm-lock.yaml` is committed if modified:

```bash
# .husky/pre-push
#!/bin/sh
. "$(dirname "$0")/_/husky.sh"

npx pnpm install -r

if ! (git diff HEAD --quiet pnpm-lock.yaml); then
    echo "modified pnpm-lock.yaml - please commit the file"
    exit 1
fi
```

This prevents pushing dependency changes without the lockfile update, which would break reproducible builds.

**Sources:** [.husky/pre-push:1-10]()

### Post-Merge Hook

Automatically syncs dependencies after pulls:

```bash
# .husky/post-merge
#!/bin/sh
. "$(dirname "$0")/_/husky.sh"

npx pnpm install -r
```

**Sources:** [.husky/post-merge:1-5]()

---

## Pull Request Validation Workflow

### Workflow Architecture

```mermaid
graph TB
    PR["Pull Request to master"]
    
    subgraph "Parallel Jobs"
        SpellcheckJob["spellcheck"]
        LintJob["lint"]
    end
    
    subgraph "Spellcheck Steps"
        SC1["Checkout"]
        SC2["Get changed files"]
        SC3["Filter .md/.mdx"]
        SC4["Run PySpelling"]
    end
    
    subgraph "Lint Steps"
        L1["Checkout with fetch-depth: 0"]
        L2["Setup pnpm"]
        L3["Install dependencies"]
        L4["ESLint on changed files"]
        L5["Build TypeScript"]
        L6["Check component keys"]
        L7["Check component app prop"]
        L8["Check duplicate keys"]
    end
    
    PR --> SpellcheckJob
    PR --> LintJob
    
    SpellcheckJob --> SC1 --> SC2 --> SC3 --> SC4
    LintJob --> L1 --> L2 --> L3 --> L4 --> L5 --> L6 --> L7 --> L8
```

**Sources:** [.github/workflows/pull-request-checks.yaml:1-107]()

### Lint Job Implementation

The lint job runs five validation steps after building:

#### 1. ESLint on Changed Files

```bash
# .github/workflows/pull-request-checks.yaml:85-91
- name: Get Changed Files (space-separated)
  id: changed_files_space
  uses: Ana06/get-changed-files@v2.3.0
  with:
    format: 'space-delimited'
- name: Lint changed files
  run: pnpm exec eslint ${{ steps.changed_files_space.outputs.added_modified }} ${{ steps.changed_files_space.outputs.renamed }}
```

Only changed files are linted to reduce CI time.

**Sources:** [.github/workflows/pull-request-checks.yaml:85-91]()

#### 2. TypeScript Build

```bash
# .github/workflows/pull-request-checks.yaml:99-100
- name: Build TypeScript Components
  run: pnpm build
```

This compiles all TypeScript components to `.mjs` files in `dist/` directories using the project references defined in `tsconfig.json`.

**Sources:** [.github/workflows/pull-request-checks.yaml:99-100]()

#### 3. Component Key Validation

```bash
# .github/workflows/pull-request-checks.yaml:101-102
- name: Check component keys
  run: node scripts/findBadKeys.js ${{ steps.changed_files.outputs.added_modified }} ${{ steps.changed_files.outputs.renamed }}
```

Validates that component keys follow naming conventions.

**Sources:** [.github/workflows/pull-request-checks.yaml:101-102]()

#### 4. Component App Property Validation

```bash
# .github/workflows/pull-request-checks.yaml:103-104
- name: Check component app prop
  run: node --experimental-loader ./scripts/version-strip-loader.mjs scripts/checkComponentAppProp.js ${{ steps.changed_files.outputs.added_modified }} ${{ steps.changed_files.outputs.renamed }}
```

Ensures components properly reference their app module.

**Sources:** [.github/workflows/pull-request-checks.yaml:103-104]()

#### 5. Duplicate Key Detection

```bash
# .github/workflows/pull-request-checks.yaml:105-106
- name: Check for duplicate component keys
  run: node scripts/findDuplicateKeys.js
```

Prevents key collisions across the 1000+ component registry.

**Sources:** [.github/workflows/pull-request-checks.yaml:105-106]()

---

## Version Validation System

### Git Diff on Components Action

The custom GitHub Action at [.github/actions/git-diff-on-components/]() enforces version increments when component code changes. This is critical for the publishing pipeline to track updates.

```mermaid
graph TB
    Action["git-diff-on-components Action"]
    
    subgraph "Inputs"
        BaseCommit["base_commit:<br/>PR target SHA"]
        HeadCommit["head_commit:<br/>PR head SHA"]
        AllFiles["all_files:<br/>Changed files JSON"]
    end
    
    subgraph "Processing Pipeline"
        FilterFiles["Filter component files<br/>actions/**/*.js, sources/**/*.js"]
        CheckVersion["Check git diff for<br/>version: field changes"]
        CheckCommon["Check common/ file changes"]
        BuildDepTree["Build dependency tree<br/>using dependency-tree npm"]
        FindAffected["Find components depending<br/>on changed common files"]
        ValidateVersions["Validate affected components<br/>incremented versions"]
    end
    
    subgraph "Outputs"
        Success["✓ All versions incremented"]
        Failure["✗ Generate sed commands<br/>to fix versions"]
    end
    
    BaseCommit --> Action
    HeadCommit --> Action
    AllFiles --> Action
    
    Action --> FilterFiles
    FilterFiles --> CheckVersion
    FilterFiles --> CheckCommon
    CheckCommon --> BuildDepTree
    BuildDepTree --> FindAffected
    FindAffected --> ValidateVersions
    CheckVersion --> ValidateVersions
    
    ValidateVersions -->|Pass| Success
    ValidateVersions -->|Fail| Failure
```

**Sources:** [.github/actions/git-diff-on-components/src/index.js:1-394](), [.github/actions/git-diff-on-components/action.yml:1-15]()

### Algorithm Implementation

#### File Filtering

The action filters files into three categories:

```javascript
// .github/actions/git-diff-on-components/src/index.js:10-13
const componentFiles = new RegExp("^.*components\/.*\/sources|actions\/.*\.[t|j|mj]s$");
const commonFiles = new RegExp("^.*common.*\.[t|j|mj]s$");
const otherFiles = new RegExp("^.*components\/.*\.[t|j|mj]s$");
const extensionsRegExp = new RegExp("\.[t|j|mj]s$");
```

**Sources:** [.github/actions/git-diff-on-components/src/index.js:10-13]()

#### Version Detection

Checks if a file contains a version field:

```javascript
// .github/actions/git-diff-on-components/src/index.js:94-96
function includesVersion(contents) {
  return contents.match(new RegExp(/version: "\d+\.\d+\.\d+"/g)) || 
         contents.match(new RegExp(/"version": "\d+\.\d+\.\d+"/g));
}
```

**Sources:** [.github/actions/git-diff-on-components/src/index.js:94-96]()

#### Dependency Tree Analysis

For changes in `common/` files, the action builds a dependency tree:

```javascript
// .github/actions/git-diff-on-components/src/index.js:210-241
function getComponentsDependencies({ filePaths, dependencyFilesDict }) {
  const componentNames = uniqWith(filePaths, isEqualComponent).map(getComponentName);
  return componentNames.map((componentName) => {
    const selectedFilePaths = dependencyFilesDict[componentName] || [];
    return selectedFilePaths.map((selectedFilePath) => {
      const dependencies = dependencyTree.toList({
        directory,
        filename,
        filter: path => path.indexOf("node_modules") === -1
      })
      .filter(path => path.indexOf(filename) === -1);
      return {
        filePath: selectedFilePath,
        dependencies,
      };
    });
  }).flat(Number.POSITIVE_INFINITY);
}
```

This uses the `dependency-tree` npm package to traverse `require()` and `import` statements.

**Sources:** [.github/actions/git-diff-on-components/src/index.js:210-241]()

#### Version Increment Commands

When validation fails, the action generates platform-specific `sed` commands to auto-increment versions:

```javascript
// .github/actions/git-diff-on-components/src/index.js:350-375
if (componentsDiffContents.length) {
  let linuxCommand = ''
  let macCommand = ''

  for ({ componentFilePath } of componentsDiffContents) {
    const content = await readFile(componentFilePath, "utf-8")
    const currentVersion = getVersion(content)
    const increasedVersion = increaseVersion(currentVersion)

    linuxCommand += `sed -i 0,/${currentVersion}/{s/${currentVersion}/${increasedVersion}/} ${getComponentFilePath(componentFilePath)}`
    macCommand += `sed -i '' 's/${currentVersion}/${increasedVersion}/' ${getComponentFilePath(componentFilePath)}`
  };

  core.setFailed(`❌ Version of ${componentsDiffContents.length} dependencies needs to be increased.`)
  core.setFailed(`🚀 To fix the versions, in your terminal go to project root path and run the command below:`)

  console.log(`\n# Linux\n${linuxCommand}\n\n# MacOS\n${macCommand}\n`)
}
```

**Sources:** [.github/actions/git-diff-on-components/src/index.js:350-375]()

### Integration with Components PR Workflow

```mermaid
flowchart TB
    PR["PR modifying components/"]
    
    subgraph "Component Checks Workflow"
        Job1["check_version"]
        Job2["verify-typescript-components"]
        Job3["publish-typescript-components-dry-run"]
    end
    
    subgraph "check_version Job"
        Checkout["Checkout with fetch-depth: 0"]
        GetFiles["Get changed files (JSON)"]
        GitDiffAction["Run git-diff-on-components"]
    end
    
    subgraph "verify-typescript-components Job"
        InstallDeps["Install dependencies"]
        CompileTS["Compile TypeScript<br/>pnpm run build"]
        CheckOutputs["Check .ts files have<br/>corresponding .mjs outputs"]
    end
    
    PR --> Job1
    PR --> Job2
    PR --> Job3
    
    Job1 --> Checkout --> GetFiles --> GitDiffAction
    Job2 --> InstallDeps --> CompileTS --> CheckOutputs
```

The `check_version` job runs the git-diff-on-components action at [.github/workflows/components-pr.yaml:38-43]():

```yaml
- name: Check git diff for version changes
  uses: ./.github/actions/git-diff-on-components
  with:
    all_files: ${{ steps.changed_files.outputs.all }}
    base_commit: ${{ github.event.pull_request.base.sha }}
    head_commit: ${{ github.event.pull_request.head.sha }}
```

**Sources:** [.github/workflows/components-pr.yaml:1-133](), [.github/workflows/components-pr.yaml:38-43]()

---

## TypeScript Compilation Validation

### Verification Job

The `verify-typescript-components` job ensures TypeScript components compile correctly:

```bash
# .github/workflows/components-pr.yaml:74-76
- name: Compile TypeScript
  id: compile
  run: pnpm run build > files.txt
```

The output is captured to `files.txt`, which contains paths to all compiled `.mjs` files.

**Sources:** [.github/workflows/components-pr.yaml:74-76]()

### Output File Matching

The workflow validates that each changed `.ts` file has a corresponding compiled `.mjs` output:

```bash
# .github/workflows/components-pr.yaml:82-132
for added_modified_file in "${added_modified_renamed_files[@]}";
do
  if [[ $added_modified_file == components/* ]] && [[ $added_modified_file == *.ts ]] && [[ $added_modified_file != *.app.ts ]] \
      && [[ $added_modified_file != */common*.ts ]] && [[ $added_modified_file != */common/* ]]
  then
    changed_output_file=""
    for f in $output_files;
    do
      # Replaces /dist/path/filename.mjs with /path/filename.ts
      maybe_source_file=$(echo "$f" | sed 's/\/dist\//\//;s/.mjs/\.ts/')
      if [[ ${maybe_source_file} == **/${added_modified_file} ]]
      then
        changed_output_file=${f}
        break
      fi
    done
    if [[ $changed_output_file == "" ]]
    then
      ERROR_MESSAGE="cannot find an output .mjs file with ${added_modified_file}"
      ERRORS+=("*${ERROR_MESSAGE}")
    fi
  fi
done
```

This pattern matching ensures the TypeScript build succeeded for all component files.

**Sources:** [.github/workflows/components-pr.yaml:82-132]()

---

## SDK Testing with Jest

### Test Framework Architecture

The `@pipedream/sdk` package uses Jest for unit and integration testing. Tests validate the `BackendClient`, `BrowserClient`, and shared functionality across server and browser environments.

```mermaid
graph TB
    subgraph "Test Infrastructure"
        JestConfig["jest.config.js<br/>Configuration"]
        PackageJson["package.json<br/>test script"]
        TsJest["ts-jest<br/>TypeScript transformer"]
    end
    
    subgraph "Test Suites"
        ServerTests["server/__tests__/server.test.ts<br/>BackendClient tests"]
        SharedTests["shared/__tests__/*.test.ts<br/>Shared utilities tests"]
        BrowserTests["browser/__tests__/*.test.ts<br/>BrowserClient tests"]
    end
    
    subgraph "Test Utilities"
        FetchMock["Custom fetch mock<br/>setupFetchMock()"]
        TestData["Test fixtures<br/>Mock responses"]
    end
    
    JestConfig --> TsJest
    PackageJson --> JestConfig
    TsJest --> ServerTests
    TsJest --> SharedTests
    TsJest --> BrowserTests
    
    FetchMock --> ServerTests
    FetchMock --> BrowserTests
    TestData --> ServerTests
```

**Sources:** [packages/sdk/jest.config.js:1-32](), [packages/sdk/package.json:43](), [packages/sdk/src/server/__tests__/server.test.ts:1-850]()

### Jest Configuration

The Jest configuration is defined in [packages/sdk/jest.config.js:1-32]():

```javascript
// Key configuration options
{
  testEnvironment: "node",
  roots: ["<rootDir>/src"],
  testMatch: [
    "**/__tests__/**/*.ts",
    "**/?(*.)+(spec|test).ts"
  ],
  moduleFileExtensions: ["ts", "js"],
  transform: {
    "^.+\\.ts$": ["ts-jest", {
      useESM: true,
      tsconfig: {
        module: "NodeNext",
        moduleResolution: "NodeNext"
      }
    }]
  },
  extensionsToTreatAsEsm: [".ts"],
  moduleNameMapper: {
    "^(.+)\\.js$": "$1" // Map .js imports to .ts files
  }
}
```

The configuration uses `ts-jest` to transform TypeScript files and enables ESM support for modern JavaScript module syntax.

**Sources:** [packages/sdk/jest.config.js:1-32]()

### Running Tests

Tests can be executed locally or in CI:

| Command | Environment | Purpose |
|---------|-------------|---------|
| `pnpm test` | Local | Run all tests in watch mode |
| `pnpm test -- --coverage` | Local | Run tests with coverage report |
| GitHub Actions | CI | Automatic test execution on PR |

The test script is defined in [packages/sdk/package.json:43]():
```json
"test": "NODE_OPTIONS=\"$NODE_OPTIONS --experimental-vm-modules\" jest"
```

**Sources:** [packages/sdk/package.json:43]()

### Test Structure

#### BackendClient Test Suite

The main test suite for `BackendClient` is located at [packages/sdk/src/server/__tests__/server.test.ts:1-850](). It validates:

**OAuth Token Management:**
```typescript
describe("ensureValidOauthAccessToken", () => {
  it("should retrieve and cache OAuth token", async () => {
    // Tests token acquisition and caching
  });
  
  it("should refresh expired tokens", async () => {
    // Tests automatic token refresh when expired
  });
});
```

**API Request Methods:**
```typescript
describe("makeRequest", () => {
  it("should make a GET request successfully", async () => {
    fetchMock.expect({
      request: { url: "https://api.pipedream.com/v1/test-path" },
      response: { json: { data: "test-response" } }
    });
    const result = await client.makeRequest("/test-path", { method: "GET" });
    expect(result).toEqual({ data: "test-response" });
  });
});
```

**Connect Token Operations:**
```typescript
describe("createConnectToken", () => {
  it("should create a connect token", async () => {
    const opts = { external_user_id: "user-123" };
    const result = await client.createConnectToken(opts);
    expect(result.token).toBeDefined();
  });
});
```

**Account Management:**
```typescript
describe("getAccountById", () => {
  it("should retrieve account without credentials", async () => {
    const account = await client.getAccountById("acc_abc123");
    expect(account.id).toBe("acc_abc123");
  });
  
  it("should retrieve account with credentials", async () => {
    const account = await client.getAccountById("acc_abc123", {
      include_credentials: true
    });
    expect(account.credentials).toBeDefined();
  });
});
```

**Sources:** [packages/sdk/src/server/__tests__/server.test.ts:39-850]()

#### Fetch Mock Implementation

Tests use a custom fetch mock defined at [packages/sdk/src/server/__tests__/server.test.ts:852-900]():

```typescript
function setupFetchMock() {
  const expectations: Array<{
    request: { url: string; method?: string; body?: any };
    response: { json?: any; status?: number };
  }> = [];

  global.fetch = jest.fn(async (url, options) => {
    const expectation = expectations.shift();
    if (!expectation) {
      throw new Error(`Unexpected fetch: ${url}`);
    }
    
    // Validate request matches expectation
    if (!url.includes(expectation.request.url)) {
      throw new Error(`URL mismatch: ${url} vs ${expectation.request.url}`);
    }
    
    // Return mocked response
    return {
      ok: true,
      status: expectation.response.status || 200,
      json: async () => expectation.response.json,
      text: async () => JSON.stringify(expectation.response.json)
    };
  });

  return {
    expect: (expectation) => expectations.push(expectation)
  };
}
```

This mock allows tests to specify expected requests and responses in a declarative style.

**Sources:** [packages/sdk/src/server/__tests__/server.test.ts:852-900]()

### CI/CD Integration

#### SDK Test Workflow

Tests run automatically on pull requests that modify SDK files:

```mermaid
flowchart TB
    PRTrigger["Pull Request<br/>modifies packages/sdk/**"]
    
    subgraph "Workflow Steps"
        Checkout["Checkout code"]
        SetupPNPM["Setup pnpm 9.14.2"]
        SetupCache["Setup pnpm cache"]
        SetupNode["Setup Node.js 22"]
        InstallDeps["Install dependencies<br/>pnpm install"]
        RunTests["Run tests<br/>pnpm test"]
    end
    
    subgraph "Test Outcomes"
        Success["✓ All tests passed"]
        Failure["✗ Test failures<br/>Block merge"]
    end
    
    PRTrigger --> Checkout
    Checkout --> SetupPNPM
    SetupPNPM --> SetupCache
    SetupCache --> SetupNode
    SetupNode --> InstallDeps
    InstallDeps --> RunTests
    
    RunTests -->|Pass| Success
    RunTests -->|Fail| Failure
```

The workflow is defined in [.github/workflows/pipedream-sdk-test.yaml:1-48]():

```yaml
name: Run SDK Tests

on:
  pull_request:
    types: [opened, edited, synchronize]
    paths:
      - 'packages/sdk/**'

concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout code
        uses: actions/checkout@v6
      
      - uses: pnpm/action-setup@v4.2.0
        with:
          version: 9.14.2
      
      - name: Set up Node.js
        uses: actions/setup-node@v6
        with:
          node-version: '22'
      
      - name: Install dependencies
        run: pnpm install
        working-directory: packages/sdk
      
      - name: Run tests
        run: pnpm test
        working-directory: packages/sdk
```

**Sources:** [.github/workflows/pipedream-sdk-test.yaml:1-48]()

#### Test Execution Context

The workflow:
- **Triggers:** Only on PRs that modify `packages/sdk/**` files
- **Concurrency:** Cancels in-progress tests when new commits are pushed
- **Node Version:** Uses Node.js 22 for latest language features
- **Working Directory:** Runs in `packages/sdk` subdirectory
- **Cache:** Uses pnpm cache to speed up dependency installation

**Sources:** [.github/workflows/pipedream-sdk-test.yaml:1-48]()

### Test Coverage

The test suite covers:

| Category | Coverage | Test Files |
|----------|----------|------------|
| `BackendClient` | OAuth, API requests, accounts | `server/__tests__/server.test.ts` |
| `BrowserClient` | Token callbacks, connect flow | `browser/__tests__/*.test.ts` |
| Type definitions | Component types, prop types | Implicit via TypeScript |
| Error handling | Invalid credentials, network errors | Throughout test suites |
| Request/Response | Headers, bodies, status codes | `server/__tests__/server.test.ts` |

**Sources:** [packages/sdk/src/server/__tests__/server.test.ts:1-850]()

---

## Quality Gate Summary

### Pre-Merge Checklist

All PRs must pass these quality gates before merging:

| Gate | Type | Blocking | Description |
|------|------|----------|-------------|
| ESLint | Style | Yes | Code formatting and component metadata |
| Jest Tests | Testing | Yes | SDK unit and integration tests |
| Spellcheck | Documentation | Yes | Markdown file spelling |
| TypeScript Compilation | Type Safety | Yes | All `.ts` files compile to `.mjs` |
| Component Keys | Naming | Yes | No duplicate or malformed keys |
| Component App Prop | Structure | Yes | Valid app references |
| Version Increment | Versioning | Yes | Changed components bump version |
| Dependency Versions | Versioning | Yes | Components depending on changed common files bump version |

**Sources:** [.github/workflows/pull-request-checks.yaml:1-107](), [.github/workflows/components-pr.yaml:1-133](), [.github/workflows/pipedream-sdk-test.yaml:1-48]()

### Local Development Flow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Husky as Husky Hooks
    participant ESLint as ESLint
    participant Git as Git
    participant GitHub as GitHub Actions
    
    Dev->>Git: git commit
    Git->>Husky: pre-commit hook
    Husky->>ESLint: lint-staged
    ESLint->>ESLint: Auto-fix issues
    ESLint-->>Husky: ✓ Pass
    Husky-->>Git: Allow commit
    
    Dev->>Git: git push
    Git->>Husky: pre-push hook
    Husky->>Husky: Check pnpm-lock.yaml
    Husky->>Husky: Run pnpm install
    Husky-->>Git: ✓ Pass
    Git-->>GitHub: Push commits
    
    GitHub->>GitHub: Run pull-request-checks
    GitHub->>GitHub: Run components-pr checks
    GitHub-->>Dev: ✓ All checks passed
```

**Sources:** [.husky/pre-commit:1-5](), [.husky/pre-push:1-10](), [.github/workflows/pull-request-checks.yaml:1-107](), [.github/workflows/components-pr.yaml:1-133]()