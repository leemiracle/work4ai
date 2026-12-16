<!-- source: DeepWiki mcp.deepwiki.com · repo LingyiChen-AI/AIComicBuilder · page 9 Infrastructure & Deployment · fetched 2026-11-12 -->

# Infrastructure & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- .env.example
- Dockerfile
- drizzle/0000_chemical_tyrannus.sql
- drizzle/meta/0000_snapshot.json
- next.config.ts
- [src/app/[locale]/layout.tsx](src/app/[locale]/layout.tsx)
- src/lib/ai/index.ts
- src/lib/ai/setup.ts
- src/lib/bootstrap.ts
- src/lib/db/index.ts
- src/lib/utils/upload-url.ts
- src/proxy.ts

</details>



This page documents the system architecture, deployment configuration, and persistence layers of the AI Comic Builder. It covers how the application is packaged, how it handles local storage for assets and data, and the runtime environment configuration.

## Deployment Architecture

AI Comic Builder is designed as a self-contained, containerized application using Next.js **standalone** output mode. The infrastructure relies on local file system persistence for both the SQLite database and generated media assets.

### System Infrastructure Overview

The following diagram illustrates the relationship between the deployment environment, the filesystem, and the core runtime entities.

**Infrastructure to Code Mapping**
```mermaid
graph TD
    subgraph "Docker Container (runner)"
        A["node server.js"] -- "manages" --> B["Task Worker"]
        B -- "executes" --> C["Pipeline Handlers"]
        C -- "uses" --> D["AI Providers"]
    end

    subgraph "Persistent Volume (/app/data)"
        E[("aicomic.db")]
    end

    subgraph "Persistent Volume (/app/uploads)"
        F["/frames"]
        G["/videos"]
        H["/characters"]
    end

    A -- "DATABASE_URL" --> E
    A -- "UPLOAD_DIR" --> F
    A -- "UPLOAD_DIR" --> G
    
    subgraph "Code Entities"
        E -- "mapped via" --> I["src/lib/db/schema.ts"]
        D -- "configured in" --> J["src/lib/ai/setup.ts"]
        B -- "defined in" --> K["src/lib/task-queue/index.ts"]
    end
```
**Sources:** [Dockerfile:22-40](), [src/lib/db/index.ts:18-22](), [src/lib/bootstrap.ts:8-25]()

---

## Docker Environment

The application uses a multi-stage Docker build to optimize image size and ensure all native dependencies (like `ffmpeg` and `better-sqlite3`) are correctly compiled and available.

### Build Stages
1.  **Base**: Installs `pnpm`, `ffmpeg`, and `font-noto-cjk` [Dockerfile:1-8](). The inclusion of `libass` via `apk add ffmpeg` is critical for burning subtitles into videos [Dockerfile:7]().
2.  **Dependencies**: Installs build-time tools (`python3`, `make`, `g++`) required for compiling native Node.js modules like `better-sqlite3` [Dockerfile:10-14]().
3.  **Builder**: Runs `pnpm build` to generate the `.next/standalone` output [Dockerfile:17-19]().
4.  **Runner**: The production image. It sets `NODE_ENV=production` and exposes port 3000 [Dockerfile:22-35]().

### Container Entrypoint
On startup, the container executes `node server.js` [Dockerfile:40](). This triggers the `bootstrap()` sequence which performs the following:
*   Runs Drizzle migrations to ensure the SQLite schema is up-to-date [src/lib/bootstrap.ts:13]().
*   Initializes AI providers (OpenAI, Gemini, Seedance) based on environment variables [src/lib/bootstrap.ts:16]().
*   Starts the background `Task Worker` for asynchronous generation [src/lib/bootstrap.ts:22]().

---

## Persistence & Storage

### SQLite Database
The application uses **SQLite** via the `better-sqlite3` driver [next.config.ts:9](). 
*   **Path**: Configured via `DATABASE_URL` (default: `./data/aicomic.db`) [src/lib/db/index.ts:20]().
*   **Performance**: The database is initialized with `PRAGMA journal_mode = WAL` (Write-Ahead Logging) for better concurrency [src/lib/db/index.ts:40]().
*   **Migrations**: Managed by Drizzle ORM. For details on the migration history and schema evolution, see [Database Migrations](#9.1).

### Uploads Directory Layout
Media assets are stored in a local directory defined by `UPLOAD_DIR` [Dockerfile:38](). The `uploadUrl` utility converts these physical paths into accessible API endpoints [src/lib/utils/upload-url.ts:5-16]().

| Directory | Content Description |
| :--- | :--- |
| `/uploads/frames` | Generated PNG/JPG frames for shots and characters. |
| `/uploads/videos` | Generated MP4 clips and the final assembled episode. |
| `/uploads/temp` | Temporary storage for script imports (PDF/DOCX). |

---

## Environment Variables

The system requires several environment variables for core functionality and AI provider authentication.

| Variable | Default | Purpose |
| :--- | :--- | :--- |
| `DATABASE_URL` | `file:./data/aicomic.db` | Connection string for SQLite [.env.example:2](). |
| `UPLOAD_DIR` | `./uploads` | Root path for media storage [.env.example:3](). |
| `OPENAI_API_KEY` | - | Key for OpenAI/GPT-4o (Text/Image) [src/lib/ai/setup.ts:11](). |
| `GEMINI_API_KEY` | - | Key for Google Gemini (Text/Image) [src/lib/ai/setup.ts:16](). |
| `SEEDANCE_API_KEY` | - | Key for Seedance (Video Generation) [src/lib/ai/setup.ts:23](). |

---

## Routing & Proxy

### Request Interception (`proxy.ts`)
The application uses a custom middleware named `proxy` to manage user identity and internationalization before pages render.

**Request Flow**
```mermaid
sequenceDiagram
    participant Browser
    participant Middleware as proxy.ts
    participant Intl as next-intl
    participant App as Next.js Page

    Browser->>Middleware: GET /dashboard
    Middleware->>Middleware: Check "ai_comic_uid" cookie
    Note over Middleware: If missing, crypto.randomUUID()
    Middleware->>Intl: Pass to intlMiddleware
    Intl-->>Middleware: Locale-resolved response
    Middleware->>App: Render with userId
```
**Sources:** [src/proxy.ts:9-26](), [src/app/[locale]/layout.tsx:59]()

*   **User Identity**: If the `ai_comic_uid` cookie is missing, the proxy generates a random UUID. This allows server components to query data for a "user" even on the very first request before the client-side `FingerprintProvider` hydrates [src/proxy.ts:16-23]().
*   **i18n**: The proxy wraps `next-intl/middleware` to handle localized routing for `/en`, `/zh`, etc [src/proxy.ts:7-9]().

---

## Child Pages

*   [Database Migrations](#9.1) — Detailed guide on Drizzle ORM migrations, baselining existing schemas, and the history of schema changes.

---

