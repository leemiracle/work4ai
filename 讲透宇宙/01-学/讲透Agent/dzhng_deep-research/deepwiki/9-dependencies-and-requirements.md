<!-- source: DeepWiki mcp.deepwiki.com · repo dzhng/deep-research · page 9 Dependencies and Requirements · fetched 2026-11-13 -->

# Dependencies and Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.nvmrc](.nvmrc)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



This document provides a comprehensive overview of all dependencies, requirements, and external services needed to run the Deep Research system. It covers runtime dependencies, development tooling, Node.js version requirements, and external API integrations. For information about environment configuration and deployment setup, see [System Configuration](#5).

## Node.js Runtime Requirements

The Deep Research system requires **Node.js version 22.x** for execution. This requirement is strictly enforced across all execution modes.

**Node Version Configuration**
```mermaid
graph LR
    nvmrc[".nvmrc"] --> v22["Node.js v22"]
    packagejson["package.json engines"] --> v22
    v22 --> tsx["tsx runtime"]
    v22 --> esbuild["esbuild compiler"]
```

Sources: [.nvmrc:1](), [package.json:40-42]()

## Core Runtime Dependencies

The system's runtime dependencies are organized into functional categories based on their purpose in the application architecture.

### AI Integration Layer

**Primary AI SDK Dependencies**
```mermaid
graph TD
    ai["ai@4.1.17"] --> aiProvider["@ai-sdk/provider"]
    ai --> aiUtils["@ai-sdk/provider-utils"]
    ai --> aiReact["@ai-sdk/react"]
    ai --> aiUI["@ai-sdk/ui-utils"]
    
    openai["@ai-sdk/openai@1.1.9"] --> aiProvider
    fireworks["@ai-sdk/fireworks@0.1.14"] --> openaiCompat["@ai-sdk/openai-compatible"]
    fireworks --> aiProvider
    
    tiktoken["js-tiktoken@1.0.17"] --> base64["base64-js"]
```

The AI integration relies on the unified `ai` package which provides abstractions for multiple AI providers including OpenAI and Fireworks AI through their respective SDK packages.

Sources: [package.json:28-29,31,34]()

### Web Services and HTTP Server

**Express.js Web Framework Stack**
```mermaid
graph LR
    express["express@4.18.3"] --> bodyParser["body-parser"]
    express --> accepts["accepts"]
    express --> cookie["cookie"]
    express --> etag["etag"]
    
    cors["cors@2.8.5"] --> express
    
    firecrawl["@mendable/firecrawl-js@1.16.0"] --> axios["axios"]
    firecrawl --> zod["zod@3.24.1"]
```

The web server functionality is built on Express.js with CORS support, while web scraping capabilities are provided through the Firecrawl JavaScript SDK.

Sources: [package.json:30,32-33]()

### Utility Libraries

| Dependency | Version | Purpose |
|------------|---------|---------|
| `lodash-es` | ^4.17.21 | Functional programming utilities |
| `uuid` | ^9.0.1 | UUID generation for request tracking |
| `p-limit` | ^6.2.0 | Concurrency control for API requests |
| `zod` | ^3.24.1 | Runtime type validation and parsing |

These utilities support core functionality including request limiting, data validation, and general-purpose operations throughout the system.

Sources: [package.json:35-38]()

## Development Dependencies

The development environment requires TypeScript compilation, code formatting, and type definitions for JavaScript libraries.

### TypeScript Build System

**Development Toolchain**
```mermaid
graph TD
    tsx["tsx@4.19.2"] --> esbuild["esbuild@0.23.1"]
    tsx --> tsconfig["get-tsconfig"]
    
    typescript["typescript@5.7.3"] --> tsc["TypeScript Compiler"]
    typescript --> tsserver["TypeScript Language Server"]
    
    prettier["prettier@3.4.2"] --> importSort["@ianvs/prettier-plugin-sort-imports@4.4.1"]
```

The `tsx` package provides TypeScript execution without pre-compilation, utilizing esbuild for fast compilation during development and production execution.

Sources: [package.json:24-25]()

### Type Definitions

The following TypeScript declaration packages provide type safety for JavaScript dependencies:

- `@types/node@22.13.0` - Node.js core API types
- `@types/express@4.17.21` - Express.js framework types  
- `@types/cors@2.8.17` - CORS middleware types
- `@types/lodash-es@4.17.12` - Lodash utility library types
- `@types/uuid@9.0.8` - UUID library types

Sources: [package.json:17-22]()

## Package Management and Lock Files

**Dependency Resolution System**
```mermaid
graph LR
    packageJson["package.json"] --> lockFile["package-lock.json"]
    lockFile --> nodeModules["node_modules/"]
    
    packageJson --> engines["Node.js 22.x requirement"]
    packageJson --> scripts["npm scripts"]
    
    scripts --> tsx
    scripts --> prettier
    scripts --> docker
```

The system uses npm for package management with a comprehensive lock file ensuring reproducible installations across environments.

Sources: [package.json:1-43](), [package-lock.json:1-2470]()

## External Service Integration Requirements

The system integrates with external APIs that require configuration through environment variables:

### AI Service Providers

| Service | Required Variables | Purpose |
|---------|-------------------|---------|
| OpenAI | `OPENAI_KEY` | o3-mini model access |
| Fireworks AI | `FIREWORKS_KEY` | DeepSeek R1 model access |
| Custom OpenAI-Compatible | `OPENAI_ENDPOINT`, `CUSTOM_MODEL` | Alternative AI providers |

### Web Scraping Services  

| Service | Required Variables | Purpose |
|---------|-------------------|---------|
| Firecrawl Cloud | `FIRECRAWL_KEY` | Managed web scraping service |
| Self-hosted Firecrawl | `FIRECRAWL_BASE_URL` | Custom Firecrawl instance |

Sources: Referenced from system overview diagrams and architectural documentation

## Execution Environment Dependencies

**Runtime Execution Modes**
```mermaid
graph TD
    npm["npm start"] --> tsxDev["tsx --env-file=.env.local src/run.ts"]
    npmApi["npm run api"] --> tsxApi["tsx --env-file=.env.local src/api.ts"]
    npmDocker["npm run docker"] --> tsxProd["tsx src/run.ts"]
    
    tsxDev --> nodeV22["Node.js v22"]
    tsxApi --> nodeV22
    tsxProd --> nodeV22
    
    nodeV22 --> esbuildRuntime["esbuild runtime compilation"]
```

All execution modes require the tsx runtime for TypeScript execution and depend on the specified Node.js version for consistent behavior across development and production environments.

Sources: [package.json:5-11](), [.nvmrc:1]()

---

