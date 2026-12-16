<!-- source: DeepWiki mcp.deepwiki.com · repo SillyTavern/SillyTavern · page 10 Developer Guide · fetched 2026-11-19 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.eslintrc.cjs](.eslintrc.cjs)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [default/config.yaml](default/config.yaml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [public/global.d.ts](public/global.d.ts)
- [public/jsconfig.json](public/jsconfig.json)
- [public/lib.js](public/lib.js)
- [server.js](server.js)

</details>



This guide provides technical resources for developers contributing to or extending SillyTavern. It covers development environment setup, project structure, coding standards, build systems, and development workflows. For creating custom extensions, see [Extension Development Guide](#10.2). For adding new backend endpoints, see [Backend API Development](#10.3).

---

## Prerequisites

**Required Software:**
- **Node.js** >= 20.0.0 (specified in [package.json:101]())
- **npm** (included with Node.js)
- **Git** (for version control and repository management)

**Optional Runtimes:**
SillyTavern supports alternative JavaScript runtimes via specific npm scripts:
- **Deno** - Run with `npm run start:deno` ([package.json:125]())
- **Bun** - Run with `npm run start:bun` ([package.json:126]())

**Development Tools:**
- **ESLint** - Code linting and static analysis ([.eslintrc.cjs:1-129]())
- **TypeScript** - Provided via JSDoc and global definitions ([public/global.d.ts:1-247]())
- **Webpack** - Bundles client-side libraries ([package.json:93]())

Sources: [package.json:93-101](), [.eslintrc.cjs:1-129](), [public/global.d.ts:1-247]()

---

## Project Structure

This is a high-level overview of the repository organization. For a deep dive into directory layout and the build system, see [Project Structure and Build System](#10.1).

**System Architecture Diagram:**

```mermaid
graph TB
    subgraph "Server_Space_(Node.js_/_ESM)"
        ["server.js"]
        ["src/server-global.js"]
        ["src/server-init.js"]
        ["src/endpoints/"]
    end
    
    subgraph "Client_Space_(Browser_/_jQuery)"
        ["public/index.html"]
        ["public/lib.js"]
        ["public/global.d.ts"]
        ["public/scripts/"]
    end

    subgraph "Dependency_Space"
        ["package.json"]
        ["node_modules/"]
    end

    ["server.js"] --> ["src/endpoints/"]
    ["src/server-global.js"] --> ["server.js"]
    ["src/server-init.js"] -- "Initializes" --> ["Dependency_Space"]
    
    ["public/index.html"] --> ["public/scripts/"]
    ["public/scripts/"] --> ["public/lib.js"]
    ["public/global.d.ts"] -- "Type_Hinting" --> ["public/scripts/"]
    
    ["public/scripts/"] -- "XHR/Fetch" --> ["src/endpoints/"]
```

**Key Code Entities:**

| Entity | Role | Location |
|--------|------|----------|
| `SillyTavern.getContext` | Main client-side state accessor | [public/global.d.ts:177]() |
| `initLibraryShims` | Exposes bundled libs to `window` for legacy extensions | [public/lib.js:34-82]() |
| `ChatMessage` | Interface defining message structure | [public/global.d.ts:66-81]() |
| `MediaAttachment` | Props for multimodal message attachments | [public/global.d.ts:130-137]() |
| `server-init.js` | Logic for first-time setup and initialization | [package.json:120]() |

Sources: [public/lib.js:34-82](), [public/global.d.ts:66-177](), [package.json:120]()

---

## Development Workflow

### Initial Setup

1. **Clone and Install:**
   ```bash
   git clone https://github.com/SillyTavern/SillyTavern.git
   npm install
   ```

2. **Run Development Server:**
   ```bash
   npm start              # Standard startup (server.js) [package.json:121]
   npm run debug          # Node.js --inspect mode for debugging [package.json:122]
   ```

### Code Standards
The project enforces strict ESLint rules defined in [.eslintrc.cjs](). 
- **Indentation:** 4 spaces ([.eslintrc.cjs:91]())
- **Quotes:** Single quotes ([.eslintrc.cjs:89]())
- **Semicolons:** Required ([.eslintrc.cjs:90]())
- **Environment Specifics:** Node.js for `src/` and Browser/jQuery for `public/` ([.eslintrc.cjs:18-54]())
- **Type Checking:** Use `checkJs: true` in [public/jsconfig.json:3]().

Sources: [package.json:121-122](), [.eslintrc.cjs:89-91](), [public/jsconfig.json:3]()

---

## Extension and Backend Integration

SillyTavern is designed to be highly extensible. Developers can add functionality through two primary paths:

### Frontend Extensions
Extensions reside in `public/scripts/extensions/`. They utilize the core API to hook into the application lifecycle.
- **Library Shims:** Common libraries like `lodash`, `Fuse`, and `DOMPurify` are exposed globally for compatibility ([public/lib.js:34-82]()).
- **Global Types:** Extensions should reference `public/global.d.ts` for type safety ([public/global.d.ts:1-247]()).
- **Quick Reply API:** Specialized API for the Quick Reply system ([public/global.d.ts:4, 174]()).

For details, see [Extension Development Guide](#10.2).

### Backend Endpoints
The server uses Express routers to handle API requests. 
- **ESM Modules:** The backend uses `"type": "module"` ([package.json:112]()).
- **Binary Entry:** The package can be installed globally using `src/server-global.js` as the bin entry ([package.json:134]()).
- **Initialization:** Server-side init logic is handled via `src/server-init.js` ([package.json:120]()).

For details, see [Backend API Development](#10.3).

---

## Testing and CI Infrastructure

SillyTavern maintains a test suite and automated GitHub Workflows to ensure stability and code quality.

**Natural Language to Code Mapping:**

```mermaid
graph LR
    subgraph "Testing_Context"
        ["Linter"]
        ["Unit_Tests"]
        ["CI_Automation"]
    end

    subgraph "Code_Entities"
        ["npm_run_lint"]
        ["package.json:_devDependencies"]
        [".eslintrc.cjs"]
        [".github/workflows/"]
    end

    ["Linter"] --- ["npm_run_lint"]
    ["npm_run_lint"] --- [".eslintrc.cjs"]
    ["Unit_Tests"] --- ["package.json:_devDependencies"]
    ["CI_Automation"] --- [".github/workflows/"]
```

**Testing Commands:**
- **Linting:** `npm run lint` ([package.json:128]())
- **Fixing:** `npm run lint:fix` ([package.json:129]())
- **Dev Dependencies:** Includes `eslint-plugin-jest` and `eslint-plugin-playwright` for testing frameworks ([package.json:170-172]()).

**CI Workflows:**
- **Pull Request Manager:** Automates labeling and management of PRs ([.github/workflows/pr-auto-manager.yml:1-18]()).
- **Docker Publish:** Automatically builds images for releases and staging ([.github/workflows/docker-publish.yml:1-16]()).
- **Stale Manager:** Automatically handles inactive issues and PRs ([.github/workflows/job-close-stale.yml:1-7]()).

For details, see [Testing Infrastructure](#10.4).

Sources: [package.json:128-172](), [.github/workflows/pr-auto-manager.yml:1-18](), [.github/workflows/docker-publish.yml:1-16](), [.github/workflows/job-close-stale.yml:1-7]()

---

