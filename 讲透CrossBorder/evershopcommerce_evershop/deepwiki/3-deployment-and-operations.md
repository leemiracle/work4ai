<!-- source: DeepWiki mcp.deepwiki.com · repo evershopcommerce/evershop · page 3 Deployment and Operations · fetched 2026-11-17 -->

# Deployment and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/images/banner.png](.github/images/banner.png)
- [.github/images/evershop-demo-back.png](.github/images/evershop-demo-back.png)
- [.github/images/evershop-demo-front.png](.github/images/evershop-demo-front.png)
- [.github/images/logo-green.png](.github/images/logo-green.png)
- [.github/images/sponsors/bountyhub.png](.github/images/sponsors/bountyhub.png)
- [.github/workflows/build_test.yml](.github/workflows/build_test.yml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docker-compose.yml](docker-compose.yml)
- [jest.config.js](jest.config.js)
- [packages/evershop/src/lib/util/getEnv.ts](packages/evershop/src/lib/util/getEnv.ts)
- [packages/evershop/src/modules/checkout/tests/unit/addItemSideEffect.test.js](packages/evershop/src/modules/checkout/tests/unit/addItemSideEffect.test.js)
- [packages/evershop/src/modules/checkout/tests/unit/removeItemSideEffect.test.js](packages/evershop/src/modules/checkout/tests/unit/removeItemSideEffect.test.js)
- [packages/evershop/src/modules/checkout/tests/unit/updateCartItemQtySideEffect.test.js](packages/evershop/src/modules/checkout/tests/unit/updateCartItemQtySideEffect.test.js)
- [packages/postgres-query-builder/.swcrc](packages/postgres-query-builder/.swcrc)
- [tsconfig.json](tsconfig.json)

</details>



This document covers the deployment strategies, containerization, continuous integration, and operational aspects of running Evershop in production. It explains Docker-based deployment, the build pipeline, environment configuration, and testing infrastructure.

For development setup and local installation, see [Getting Started](#1.2). For details on the build system's internal workings (Webpack, TypeScript compilation), see [Build System](#2.2). For testing individual modules and creating tests, see [Testing and CI/CD](#3.2).

---

## Docker-Based Deployment

Evershop provides a containerized deployment strategy using Docker and Docker Compose. This is the recommended approach for production deployments as it encapsulates all dependencies and ensures consistent runtime behavior.

### Docker Compose Architecture

The application uses a multi-service Docker Compose configuration that orchestrates the Node.js application and PostgreSQL database:

```mermaid
graph TB
    subgraph "Docker Host"
        subgraph "MyEverShop Bridge Network"
            APP["app service<br/>evershop/evershop:latest<br/>Port 3000"]
            DB["database service<br/>postgres:16<br/>Port 5432"]
        end
        VOLUME["postgres-data volume<br/>/var/lib/postgresql/data"]
    end
    
    CLIENT["External Clients<br/>Port 3000"] --> APP
    APP -->|"DB_HOST=database<br/>DB_PORT=5432"| DB
    DB --> VOLUME
    
    style APP fill:#f9f9f9
    style DB fill:#f9f9f9
    style VOLUME fill:#f9f9f9
```

**Sources:** [docker-compose.yml:1-42]()

The Docker Compose configuration defines:

| Service | Image | Purpose | Exposed Port |
|---------|-------|---------|--------------|
| `app` | `evershop/evershop:latest` | Main application server | 3000 |
| `database` | `postgres:16` | PostgreSQL database | 5432 |

**Key Configuration Details:**

- **Network:** `MyEverShop` bridge network enables service-to-service communication using service names as hostnames
- **Volume:** `postgres-data` provides persistent storage for database files
- **Restart Policy:** `app` service uses `always`, `database` uses `unless-stopped` for automatic recovery
- **Dependencies:** `app` service explicitly depends on `database` to ensure proper startup order

**Sources:** [docker-compose.yml:3-42]()

### Environment Variables

The application container receives database connection parameters through environment variables:

```mermaid
graph LR
    ENV["Environment Variables"] --> APP["app Container"]
    
    ENV -->|DB_HOST=database| APP
    ENV -->|DB_PORT=5432| APP
    ENV -->|DB_USER=postgres| APP
    ENV -->|DB_PASSWORD=postgres| APP
    ENV -->|DB_NAME=postgres| APP
    
    APP -->|"Reads via process.env"| CODE["Application Code<br/>getEnv()"]
```

**Sources:** [docker-compose.yml:7-12](), [packages/evershop/src/lib/util/getEnv.ts:1-12]()

The `getEnv()` utility function [packages/evershop/src/lib/util/getEnv.ts:8-11]() provides a type-safe way to read environment variables with optional default values. This pattern is used throughout the codebase to access configuration:

```typescript
export function getEnv(name: string, defaultValue?: string): string
```

### Docker Image Build Process

The Dockerfile defines a multi-stage build process that compiles TypeScript, bundles client assets, and prepares the runtime environment:

```mermaid
graph TB
    BASE["Base: node:18-alpine"] --> WORKDIR["WORKDIR /app"]
    WORKDIR --> NPM["npm install -g npm@9"]
    NPM --> COPY1["COPY package*.json"]
    COPY1 --> COPY2["COPY packages, themes,<br/>extensions, public,<br/>media, config, translations"]
    COPY2 --> INSTALL["npm install<br/>Install dependencies"]
    INSTALL --> BUILD["npm run build<br/>Compile TypeScript<br/>Bundle client assets"]
    BUILD --> EXPOSE["EXPOSE 80"]
    EXPOSE --> CMD["CMD npm run start"]
    
    style BUILD fill:#f9f9f9
    style INSTALL fill:#f9f9f9
```

**Sources:** [Dockerfile:1-16]()

**Build Steps:**

1. **Base Image:** Uses `node:18-alpine` for a lightweight runtime (line 1)
2. **Package Manager:** Upgrades to npm@9 for consistency (line 3)
3. **Dependencies:** Copies `package.json` and installs all dependencies including devDependencies needed for build (lines 4-12)
4. **Build:** Executes `npm run build` which triggers TypeScript compilation and Webpack bundling (line 13)
5. **Runtime:** Exposes port 80 and runs `npm run start` (lines 15-16)

**Important:** The Dockerfile copies the entire monorepo structure (`packages`, `themes`, `extensions`) to ensure all modules are available during build and runtime.

### Quick Start Deployment

The recommended deployment method uses a single Docker Compose command:

```bash
curl -sSL https://raw.githubusercontent.com/evershopcommerce/evershop/main/docker-compose.yml > docker-compose.yml
docker compose up -d
```

**Sources:** [README.md:25-33]()

This command:
1. Downloads the production-ready `docker-compose.yml` configuration
2. Pulls the pre-built `evershop/evershop:latest` image from Docker Hub
3. Starts both `app` and `database` services in detached mode
4. Creates the persistent `postgres-data` volume
5. Establishes the `MyEverShop` network

The application becomes available at `http://localhost:3000` once both services are healthy.

**Sources:** [README.md:25-35](), [docker-compose.yml:1-42]()

---

## Continuous Integration Pipeline

Evershop uses GitHub Actions for automated testing on every pull request. The CI pipeline validates code across multiple Node.js versions.

### GitHub Actions Workflow

```mermaid
graph TB
    PR["Pull Request Trigger"] --> MATRIX["Matrix Strategy<br/>Node 20, 22"]
    
    subgraph "Build Job (ubuntu-latest)"
        MATRIX --> CHECKOUT["actions/checkout@v2"]
        CHECKOUT --> SETUP["actions/setup-node@v2<br/>Set Node version"]
        SETUP --> NPM["npm install -g npm@9"]
        NPM --> INSTALL["npm install"]
        INSTALL --> COMPILE["npm run compile<br/>TypeScript Compilation"]
        COMPILE --> COMPILEDB["npm run compile:db<br/>Database Schema"]
        COMPILEDB --> TEST["npm run test<br/>Jest Test Suite"]
    end
    
    TEST --> SUCCESS["CI Passes"]
    
    style COMPILE fill:#f9f9f9
    style TEST fill:#f9f9f9
```

**Sources:** [.github/workflows/build_test.yml:1-23]()

### Workflow Configuration

The workflow is defined in `.github/workflows/build_test.yml` with the following characteristics:

| Property | Value | Purpose |
|----------|-------|---------|
| **Trigger** | `on: [pull_request]` | Runs on every PR |
| **Runner** | `ubuntu-latest` | GitHub-hosted Ubuntu VM |
| **Strategy** | Matrix with Node 20, 22 | Tests across Node versions |
| **Steps** | 7 sequential steps | Checkout → Setup → Build → Test |

**Sources:** [.github/workflows/build_test.yml:1-23]()

**Key Steps:**

1. **Checkout:** `actions/checkout@v2` clones the repository (line 14)
2. **Node Setup:** `actions/setup-node@v2` installs the matrix Node version (lines 15-18)
3. **NPM Upgrade:** Ensures npm@9 is used consistently (line 19)
4. **Dependencies:** `npm install` installs all workspace packages (line 20)
5. **TypeScript Compilation:** `npm run compile` builds the codebase (line 21)
6. **Database Compilation:** `npm run compile:db` compiles database-specific code (line 22)
7. **Testing:** `npm run test` executes the Jest test suite (line 23)

The CI pipeline fails if any step returns a non-zero exit code, preventing broken code from being merged.

**Sources:** [.github/workflows/build_test.yml:13-23]()

---

## Build and Compilation Process

The build process transforms TypeScript source code and React components into executable JavaScript and optimized client bundles.

### Build Tool Chain

```mermaid
graph TB
    SRC["TypeScript Source<br/>src/**/*.ts<br/>src/**/*.tsx"] --> TSC["TypeScript Compiler<br/>tsc"]
    SRC --> SWC["@swc/core<br/>Fast Compilation"]
    
    TSC --> TYPES["Type Declarations<br/>dist/types/**/*.d.ts"]
    SWC --> DIST["Compiled JavaScript<br/>dist/**/*.js"]
    
    REACT["React Components<br/>*.jsx"] --> WEBPACK["Webpack Bundler"]
    GQL["GraphQL Schemas<br/>*.graphql"] --> WEBPACK
    STYLES["SCSS Files<br/>*.scss"] --> WEBPACK
    
    WEBPACK --> BUNDLES["Client Bundles<br/>admin-vendor.js<br/>frontstore-vendor.js<br/>route-specific.js"]
    
    CONFIG1["tsconfig.json"] -.-> TSC
    CONFIG2[".swcrc"] -.-> SWC
    
    style TSC fill:#f9f9f9
    style SWC fill:#f9f9f9
    style WEBPACK fill:#f9f9f9
```

**Sources:** [tsconfig.json:1-27](), [packages/postgres-query-builder/.swcrc:1-27](), High-level Diagram 3

### TypeScript Configuration

The `tsconfig.json` configures compilation for Node.js ES modules:

**Key Compiler Options:**

| Option | Value | Purpose |
|--------|-------|---------|
| `module` | `NodeNext` | ES module support with Node.js resolution |
| `target` | `ES2018` | Output compatible with Node.js 18+ |
| `outDir` | `./dist` | Compiled output directory |
| `declaration` | `true` | Generate `.d.ts` type declaration files |
| `declarationDir` | `./dist/types` | Type declarations location |
| `sourceMap` | `true` | Generate source maps for debugging |

**Sources:** [tsconfig.json:2-10]()

**Path Mappings:**

The configuration defines module path aliases for cleaner imports:

- `@components/*` → `packages/evershop/src/components/*`
- `@evershop/postgres-query-builder` → `packages/postgres-query-builder/src/index.ts`

These aliases are resolved during compilation to enable clean import statements like:

```typescript
import { Select } from '@evershop/postgres-query-builder';
```

**Sources:** [tsconfig.json:19-24]()

### SWC Compilation

SWC (`@swc/core`) provides fast TypeScript and JSX compilation with configuration in `.swcrc`:

**Parser Configuration:**

- Syntax: TypeScript with JSX support
- Features: Dynamic imports, decorators, top-level await, import assertions
- Target: ES2022 for modern JavaScript features
- Module: ES6 for import/export statements

**Sources:** [packages/postgres-query-builder/.swcrc:1-27]()

The SWC compiler is significantly faster than the TypeScript compiler (`tsc`) but does not perform type checking. The build process uses both: `tsc` for type validation and declaration generation, and SWC for fast compilation.

### Build Commands

The build process is orchestrated through npm scripts:

| Command | Purpose | Used By |
|---------|---------|---------|
| `npm run compile` | Compile all TypeScript code | CI, Docker build |
| `npm run compile:db` | Compile database-specific modules | CI |
| `npm run build` | Full production build (compile + bundle) | Docker build |
| `npm run start` | Start production server | Docker runtime |

**Sources:** [.github/workflows/build_test.yml:21-22](), [Dockerfile:13-16]()

---

## Testing Infrastructure

Evershop uses Jest as the primary testing framework with configuration optimized for ES modules and TypeScript.

### Jest Configuration

```mermaid
graph TB
    JEST["Jest Test Runner"] --> CONFIG["jest.config.js"]
    
    CONFIG --> ENV["testEnvironment: node"]
    CONFIG --> MAPPER["moduleNameMapper<br/>Path alias resolution"]
    CONFIG --> TRANSFORM["transformIgnorePatterns<br/>Handle ES modules"]
    CONFIG --> MATCH["testMatch<br/>Pattern: dist/**/tests/**/unit/**/*.test.js"]
    
    MATCH --> TESTS["Test Files<br/>*.test.js in dist/"]
    
    MAPPER -.-> QUERY["@evershop/postgres-query-builder<br/>→ dist/index.js"]
    
    style CONFIG fill:#f9f9f9
    style TESTS fill:#f9f9f9
```

**Sources:** [jest.config.js:1-13]()

### Jest Configuration Details

**Module Name Mapping:**

The configuration maps module aliases to their compiled locations:

```javascript
moduleNameMapper: {
  '^@evershop/postgres-query-builder$': '<rootDir>/packages/postgres-query-builder/dist/index.js',
  '^@evershop/postgres-query-builder/(.*)$': '<rootDir>/packages/postgres-query-builder/dist/$1',
  '^(\\.{1,2}/.*)\\.js$': '$1'
}
```

This ensures import statements in tests resolve to the compiled JavaScript in `dist/` directories rather than TypeScript source in `src/`.

**Sources:** [jest.config.js:3-7]()

**Transform Configuration:**

```javascript
transformIgnorePatterns: [
  "/node_modules/(?!(@evershop)/)"
]
```

This pattern allows Jest to transform ES modules from `@evershop` scoped packages while ignoring other node_modules.

**Sources:** [jest.config.js:8-10]()

**Test File Pattern:**

```javascript
testMatch: ["**/dist/**/tests/**/unit/**/*.test.[jt]s"]
```

Tests must be located in `dist/` (compiled output) under `tests/unit/` directories. The source TypeScript tests are in `src/` but Jest executes the compiled versions.

**Sources:** [jest.config.js:11]()

### Test Execution Pattern

```mermaid
graph LR
    SOURCE["TypeScript Test<br/>src/**/tests/unit/*.test.js"] -->|"npm run compile"| COMPILED["Compiled Test<br/>dist/**/tests/unit/*.test.js"]
    
    COMPILED -->|"npm run test"| JEST["Jest Executor"]
    
    JEST --> SETUP["Test Setup<br/>basicSetup.js<br/>Mock dependencies"]
    SETUP --> RUN["Run Test Suites"]
    RUN --> REPORT["Test Results"]
    
    style COMPILED fill:#f9f9f9
    style JEST fill:#f9f9f9
```

**Sources:** [jest.config.js:11-12](), [packages/evershop/src/modules/checkout/tests/unit/addItemSideEffect.test.js:1-9]()

### Example Test Structure

Tests import setup files and use Jest's describe/it/expect API:

```javascript
import '../basicSetup.js';
import { Cart } from '../../services/cart/Cart.js';
import { hookAfter, hookBefore } from '../../../../lib/util/hookable.js';

describe('Test addCartItem side effects', () => {
  it('Auto adding another item based on SKU', async () => {
    // Test implementation
  });
});
```

**Key Testing Patterns:**

1. **Setup Files:** `basicSetup.js` initializes test environment and mocks
2. **Hooks Testing:** Tests extensively use `hookBefore` and `hookAfter` to verify extensibility
3. **Async Testing:** All cart operations are async and use `async/await`
4. **Service Testing:** Tests focus on service classes like `Cart` rather than HTTP endpoints

**Sources:** [packages/evershop/src/modules/checkout/tests/unit/addItemSideEffect.test.js:1-84](), [packages/evershop/src/modules/checkout/tests/unit/updateCartItemQtySideEffect.test.js:1-83](), [packages/evershop/src/modules/checkout/tests/unit/removeItemSideEffect.test.js:1-80]()

### Environment Configuration for Tests

Tests can mutate configuration using the `config` module:

```javascript
process.env.ALLOW_CONFIG_MUTATIONS = 'true';
import config from 'config';

config.util.setModuleDefaults('pricing', {
  tax: {
    price_including_tax: false
  }
});
```

This pattern allows tests to set up specific configuration scenarios without affecting other tests or the global configuration.

**Sources:** [packages/evershop/src/modules/checkout/tests/unit/addItemSideEffect.test.js:1-15]()

---

## Production Deployment Checklist

When deploying Evershop to production, ensure the following:

### Environment Configuration

| Variable | Required | Purpose | Example |
|----------|----------|---------|---------|
| `DB_HOST` | Yes | Database hostname | `database` or IP address |
| `DB_PORT` | Yes | Database port | `5432` |
| `DB_USER` | Yes | Database username | `postgres` |
| `DB_PASSWORD` | Yes | Database password | Secure password |
| `DB_NAME` | Yes | Database name | `evershop_prod` |
| `NODE_ENV` | Recommended | Runtime environment | `production` |

**Sources:** [docker-compose.yml:7-12](), [packages/evershop/src/lib/util/getEnv.ts:8-11]()

### Pre-Deployment Steps

1. **Build Verification:** Run `npm run compile` locally to verify TypeScript compilation
2. **Test Execution:** Run `npm run test` to ensure all tests pass
3. **Database Preparation:** Ensure PostgreSQL 16 is available with appropriate configuration
4. **Volume Setup:** Create or identify persistent storage location for `postgres-data`
5. **Network Planning:** Configure firewall rules for port 3000 (or 80 in container)
6. **Secrets Management:** Store database credentials securely (avoid committing to version control)

**Sources:** [.github/workflows/build_test.yml:21-23](), [docker-compose.yml:24-31]()

### Post-Deployment Verification

```bash
# Verify services are running
docker compose ps

# Check application logs
docker compose logs app

# Check database logs
docker compose logs database

# Verify database connectivity
docker compose exec app node -e "console.log(process.env.DB_HOST)"

# Health check endpoint (if available)
curl http://localhost:3000/health
```

**Sources:** [docker-compose.yml:1-42]()

### Scaling Considerations

For production scaling:

- **Database:** Use external PostgreSQL with replication instead of containerized database
- **Application:** Scale horizontally by running multiple `app` service replicas behind a load balancer
- **Static Assets:** Configure CDN for `/public` and `/media` directories
- **Session Storage:** Use Redis or external session store instead of in-memory sessions
- **Monitoring:** Add health check endpoints and integrate with monitoring tools

The Docker Compose configuration provided is suitable for single-server deployments. For high-availability scenarios, consider orchestration platforms like Kubernetes or Docker Swarm.

**Sources:** [docker-compose.yml:1-42](), [Dockerfile:1-16]()

---

