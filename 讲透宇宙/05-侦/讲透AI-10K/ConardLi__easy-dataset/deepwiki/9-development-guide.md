<!-- source: DeepWiki mcp.deepwiki.com · repo ConardLi/easy-dataset · page 9 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env](.env)
- [.gitattributes](.gitattributes)
- [.husky/commit-msg](.husky/commit-msg)
- [.npmrc](.npmrc)
- [.prettierrc.js](.prettierrc.js)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [README.tr.md](README.tr.md)
- [README.zh-CN.md](README.zh-CN.md)
- [commitlint.config.mjs](commitlint.config.mjs)
- [docker-compose.yml](docker-compose.yml)
- [docker-entrypoint.sh](docker-entrypoint.sh)
- [lib/llm/core/providers/minimax.js](lib/llm/core/providers/minimax.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [prisma/schema.prisma](prisma/schema.prisma)
- [prisma/sql.json](prisma/sql.json)
- [public/imgs/arc3.png](public/imgs/arc3.png)

</details>



This guide provides developers with comprehensive information for setting up, modifying, and deploying the Easy Dataset application. It covers the development environment, build system, key technologies, and development workflows.

For specific setup instructions, see [Local Development Setup](#9.1). For database-specific operations, see [Database Management](#9.2). For containerized deployment, see [Docker Deployment](#9.3). For desktop packaging, see [Building Desktop Application](#9.4).

## Development Environment Overview

Easy Dataset is built using a modern web technology stack with both web and desktop deployment targets. The application uses Next.js as the primary framework with Electron for desktop packaging and Prisma for database operations.

### System Architecture Diagram
```mermaid
graph TB
    subgraph "Development Environment"
        NextJS["Next.js 14<br/>Port 1717"]
        React["React 18<br/>UI Framework"]
        Prisma["Prisma ORM<br/>Database Layer"]
        SQLite[("SQLite Database<br/>./local-db/db.sqlite")]
    end
    
    subgraph "Desktop Packaging"
        ElectronMain["electron/main.js<br/>Main Process"]
        ElectronRenderer["Electron Renderer<br/>Next.js App"]
        ElectronBuilder["electron-builder<br/>Cross-platform builds"]
    end
    
    subgraph "AI Integration"
        AISDK["@ai-sdk/openai<br/>AI Provider Abstraction"]
        LangChain["langchain<br/>Document Processing"]
        Providers["OpenAI | Ollama | Zhipu<br/>LLM Providers"]
    end
    
    subgraph "Document Processing"
        PDF2MD["@opendocsg/pdf2md<br/>PDF Processing"]
        Mammoth["mammoth<br/>DOCX Processing"]
        Turndown["turndown<br/>HTML to Markdown"]
    end
    
    NextJS --> React
    NextJS --> Prisma
    Prisma --> SQLite
    ElectronMain --> ElectronRenderer
    ElectronRenderer --> NextJS
    NextJS --> AISDK
    NextJS --> LangChain
    AISDK --> Providers
    NextJS --> PDF2MD
    NextJS --> Mammoth
    NextJS --> Turndown
```

**Sources:** [package.json:48-98](), [package.json:115-115](), [prisma/schema.prisma:1-9]()

## Build System and Scripts

The project uses `npm`/`pnpm` scripts for development, building, and deployment. The build system supports multiple deployment targets including web, Electron desktop apps, Docker containers, and standalone binaries.

### Build Pipeline Flow
```mermaid
flowchart TD
    Dev["pnpm dev<br/>Development Server"] --> PrismaDB["prisma db push<br/>Database Setup"]
    Dev --> NextDev["next dev -p 1717<br/>Next.js Dev Server"]
    
    Build["pnpm build<br/>Production Build"] --> PrismaBuild["prisma db push<br/>Database Migration"]
    Build --> NextBuild["next build<br/>Next.js Build"]
    
    ElectronDev["pnpm electron-dev<br/>Electron Development"] --> Dev
    ElectronDev --> WaitOn["wait-on http://localhost:1717<br/>Wait for Server"]
    ElectronDev --> ElectronStart["electron .<br/>Start Electron"]
    
    ElectronBuild["pnpm electron-build<br/>Desktop Distribution"] --> CleanDist["rm -rf dist<br/>Clean Build"]
    ElectronBuild --> DBTemplate["pnpm db:template<br/>Generate Template DB"]
    ElectronBuild --> Build
    ElectronBuild --> ElectronBuilderCmd["electron-builder -mwl<br/>Cross-platform Build"]
    
    Docker["pnpm docker<br/>Docker Build"] --> DockerBuild["docker build -t easy-dataset .<br/>Container Build"]
    
    PKGBuild["pkg Build<br/>Binary Packaging"] --> PKGConfig["pkg configuration<br/>Targets: mac|win|linux"]
```

**Sources:** [package.json:11-30](), [package.json:32-47](), [Dockerfile:1-45]()

## Key Technologies and Dependencies

The application relies on several core technology stacks organized by functionality:

| Category | Technology | Purpose | Version |
|----------|------------|---------|---------|
| **Framework** | `Next.js` | Web framework | `^14.2.29` |
| **Runtime** | `React` | UI library | `^18.2.0` |
| **Desktop** | `Electron` | Desktop wrapper | `^35.0.0` |
| **Database** | `Prisma` | ORM and migrations | `^6.6.0` |
| **Database** | `SQLite` | Local database | N/A |
| **AI SDK** | `@ai-sdk/openai` | AI abstraction | `^1.3.9` |
| **State** | `Jotai` | State management | `^2.12.3` |
| **UI** | `Material-UI` | Component library | `5.16.14` |
| **i18n** | `i18next` | Internationalization | `^24.2.2` |
| **Build** | `electron-builder` | Desktop packaging | `^24.13.3` |

**Sources:** [package.json:48-111](), [pnpm-lock.yaml:10-187]()

## Development Workflow

The typical development workflow involves several key commands and file locations:

### Local Development
1. **Environment Setup**: Configure `.env` file with `DATABASE_URL` (usually pointing to a local SQLite file).
2. **Database Initialization**: Run `pnpm db:push` to set up the `prisma/schema.prisma` definitions in the database. [package.json:13-13]()
3. **Development Server**: Execute `pnpm dev` to start Next.js on port 1717. [package.json:15-15]()
4. **Electron Development**: Use `pnpm electron-dev` for desktop app development, which concurrently runs the Next.js server and the Electron main process. [package.json:20-20]()

### Key Configuration Files
- **Environment**: `.env` contains database and local paths configuration.
- **Package Management**: `.npmrc` configures npm registry settings, including optional mirrors for Chinese users. [.npmrc:1-3]()
- **Database**: `prisma/schema.prisma` defines data models like `Projects`, `Chunks`, and `Questions`. [prisma/schema.prisma:11-39]()
- **Electron**: `electron/main.js` contains main process logic and window management. [package.json:115-115]()
- **Docker**: `Dockerfile` and `docker-compose.yml` for containerization. [Dockerfile:1-87](), [docker-compose.yml:1-11]()

**Sources:** [.env:1-8](), [.npmrc:1-3](), [package.json:15-20](), [prisma/schema.prisma:11-39]()

## Development Commands Reference

Essential commands for different development scenarios:

### Database Management
- `npm run db:studio` - Open Prisma Studio for database inspection. [package.json:12-12]()
- `npm run db:push` - Push schema changes to the SQLite database. [package.json:13-13]()
- `npm run db:template` - Generate template database for distribution. [package.json:14-14]()

### Development Servers
- `npm run dev` - Start development server with database setup. [package.json:15-15]()
- `npm run start` - Start production server on port 1717. [package.json:17-17]()
- `npm run electron-dev` - Start Electron development with hot reload. [package.json:20-20]()

### Build and Package
- `npm run build` - Build production Next.js application. [package.json:16-16]()
- `npm run electron-pack` - Package Electron app without distribution. [package.json:21-21]()
- `npm run electron-build` - Build cross-platform desktop distributions. [package.json:24-24]()
- `npm run docker` - Build Docker container. [package.json:28-28]()

### Platform-Specific Builds
- `npm run electron-build-mac` - Build macOS application. [package.json:25-25]()
- `npm run electron-build-win` - Build Windows application. [package.json:26-26]()
- `npm run electron-build-linux` - Build Linux application. [package.json:27-27]()

## Packaging and Distribution

Easy Dataset supports multiple distribution formats:

### Electron Desktop Applications
The `electron-builder` configuration in `package.json` defines cross-platform builds:
- **macOS**: DMG packages for Intel and ARM64 architectures. [package.json:151-167]()
- **Windows**: NSIS installer for x64 architecture. [package.json:168-183]()
- **Linux**: AppImage format for x64 architecture. [package.json:27-27]()

### Docker Containers
The `Dockerfile` uses a multi-stage build to support both AMD64 and ARM64 platforms. It automatically configures the correct Prisma `binaryTargets` based on the `TARGETPLATFORM`. [Dockerfile:33-42]()

### Standalone Binaries
The `pkg` configuration creates self-contained executables for macOS, Windows, and Linux by bundling the `.next` output and `node_modules`. [package.json:32-47]()

## Architecture Integration Points

For developers modifying the system, key integration points include:

- **LLM Integration**: Provider abstractions are managed through the AI SDK. See [Technology Stack](#3.1).
- **Database Schema**: The `prisma/schema.prisma` file is the source of truth for all entities. [prisma/schema.prisma:11-200]()
- **Desktop Features**: The `electron/main.js` file manages native desktop capabilities. [package.json:115-115]()
- **API Endpoints**: Next.js API routes handle backend logic. See [Backend API Architecture](#3.4).

**Sources:** [package.json:1-185](), [prisma/schema.prisma:1-200](), [Dockerfile:1-87]()

---

