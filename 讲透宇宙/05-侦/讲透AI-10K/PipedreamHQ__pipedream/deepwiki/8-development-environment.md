<!-- source: DeepWiki mcp.deepwiki.com · repo PipedreamHQ/pipedream · page 8 Development Environment · fetched 2026-11-19 -->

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

