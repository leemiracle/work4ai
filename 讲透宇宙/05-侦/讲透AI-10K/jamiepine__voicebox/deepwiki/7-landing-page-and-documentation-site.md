<!-- source: DeepWiki mcp.deepwiki.com · repo jamiepine/voicebox · page 7 Landing Page and Documentation Site · fetched 2026-11-19 -->

# Landing Page and Documentation Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bun.lock](bun.lock)
- [docs/README.md](docs/README.md)
- [docs/app/[[...slug]]/layout.tsx](docs/app/[[...slug]]/layout.tsx)
- [docs/app/[[...slug]]/page.tsx](docs/app/[[...slug]]/page.tsx)
- [docs/content/docs/overview/docker.mdx](docs/content/docs/overview/docker.mdx)
- [docs/lib/source.ts](docs/lib/source.ts)
- [landing/src/app/page.tsx](landing/src/app/page.tsx)
- [landing/src/components/ApiSection.tsx](landing/src/components/ApiSection.tsx)
- [landing/src/components/Footer.tsx](landing/src/components/Footer.tsx)
- [landing/src/components/Navbar.tsx](landing/src/components/Navbar.tsx)

</details>



The Voicebox project maintains two primary web-facing properties: the **Landing Page** (voicebox.sh) and the **Documentation Site** (docs.voicebox.sh). These sites serve as the entry points for users to discover the product, download the application, and for developers to integrate with the local REST API.

Both sites are hosted within the monorepo as distinct workspaces using Next.js, as defined in the root workspace configuration [bun.lock:76-106]().

## System Architecture Overview

The following diagram illustrates the relationship between the web properties, the GitHub API for distribution data, and the local Voicebox server instance.

### Web and Distribution Flow
```mermaid
graph TD
    subgraph "Public_Web_Space"
        LP["@voicebox/landing (Next.js)"]
        DOCS["@voicebox/docs (Fumadocs)"]
    end

    subgraph "External_APIs"
        GH["GitHub API (api.github.com)"]
    end

    subgraph "User_Environment"
        APP["Voicebox Desktop (Tauri)"]
        SRV["voicebox-server (FastAPI)"]
        LOCAL_DOCS["OpenAPI Swagger UI"]
    end

    LP -- "fetch /api/releases & /api/stars" --> GH
    LP -- "Download Routing" --> APP
    DOCS -- "Technical Guides" --> SRV
    SRV -- "serves UI at port 17493" --> LOCAL_DOCS
    LP -- "links to docs.voicebox.sh" --> DOCS
    LP -- "links to localhost:17493/docs" --> LOCAL_DOCS
```
Sources: [landing/src/app/page.tsx:24-37](), [landing/src/components/Navbar.tsx:19-31](), [landing/src/components/ApiSection.tsx:121-129](), [docs/README.md:21-26](), [docs/content/docs/overview/docker.mdx:18-18]()

## Landing Page
The landing page (`@voicebox/landing`) is a high-performance Next.js application designed to showcase the application's capabilities and facilitate downloads. It features interactive components that mock the application's UI to provide a "preview" experience without requiring a local installation.

### Key Capabilities
*   **Dynamic Release Management**: The site queries internal API routes (`/api/releases`) which proxy the GitHub API to determine the latest version and total download counts [landing/src/app/page.tsx:24-33]().
*   **Platform-Specific Routing**: It provides specific download links for macOS (Apple Silicon/Intel), Windows, and Linux via query parameters like `?platform=macArm` [landing/src/app/page.tsx:174-210]().
*   **API Showcase**: Provides a reference to the built-in REST API that runs on `127.0.0.1:17493`, including a `CURL_SNIPPET` for quick testing [landing/src/components/ApiSection.tsx:11-36]().
*   **Interactive Components**: Includes the `ControlUI`, `VoiceCreator`, and `CaptureSection` components which demonstrate the speech generation and dictation workflow [landing/src/app/page.tsx:128-144]().
*   **Navigation and Discovery**: The `Navbar` provides links to features, pricing, the blog, and external documentation [landing/src/components/Navbar.tsx:50-96]().

For details, see [Landing Page](#7.1).

Sources: [landing/src/app/page.tsx:20-40](), [landing/src/components/ApiSection.tsx:59-80](), [landing/src/components/Navbar.tsx:49-97]()

## Documentation Site
The documentation site (`@voicebox/docs`) is built using **Fumadocs**, a specialized framework for building documentation with Next.js [docs/README.md:1-4](). It serves as the central repository for technical guides, API references, and deployment instructions.

### Content and Structure
*   **MDX-Based Content**: All documentation is written in MDX, allowing for rich interactive components like `<Callout />` within the technical text [docs/content/docs/overview/docker.mdx:20-22]().
*   **Source Adapter**: Uses a custom `loader` in `lib/source.ts` to transform the `content/docs` directory into a searchable, hierarchical page tree [docs/lib/source.ts:6-10]().
*   **Deployment Guides**: Covers advanced topics such as Docker deployment, GPU acceleration (NVIDIA/AMD), and reverse proxy configurations [docs/content/docs/overview/docker.mdx:108-179]().

### Integration Points
The documentation bridges the gap between the static site and the live application:
1.  **OpenAPI Reference**: Directs users to the `/docs` endpoint of their local `voicebox-server` for real-time API testing [landing/src/components/ApiSection.tsx:121-131]().
2.  **AI-Assisted Actions**: Provides `MarkdownCopyButton` and `ViewOptionsPopover` components in `docs/app/[[...slug]]/page.tsx` for processing page content for AI consumption [docs/app/[[...slug]]/page.tsx:5-36]().

For details, see [Documentation Site](#7.2).

Sources: [docs/README.md:1-30](), [docs/app/[[...slug]]/layout.tsx:1-11](), [docs/content/docs/overview/docker.mdx:6-10]()

## Code Entity Mapping

The following table maps conceptual landing/docs features to their specific implementation files in the codebase.

| Feature | Implementation File | Responsibility |
| :--- | :--- | :--- |
| **Release Fetching** | `landing/src/app/page.tsx` | Calls `/api/releases` to update `version` and `totalDownloads`. [landing/src/app/page.tsx:24-37]() |
| **API Reference** | `landing/src/components/ApiSection.tsx` | Displays `ENDPOINTS` and `CURL_SNIPPET` for the local server. [landing/src/components/ApiSection.tsx:11-36]() |
| **Docs Loader** | `docs/lib/source.ts` | Configures Fumadocs `source` and `loader` for content. [docs/lib/source.ts:1-10]() |
| **Global Nav** | `landing/src/components/Navbar.tsx` | Handles GitHub `starCount` fetching and cross-site navigation. [landing/src/components/Navbar.tsx:16-31]() |
| **Footer Links** | `landing/src/components/Footer.tsx` | Links to `DONATE_URL`, `GITHUB_REPO`, and community tokens. [landing/src/components/Footer.tsx:5-11]() |
| **Docker Docs** | `docs/content/docs/overview/docker.mdx` | Defines the environment variables and volumes for containerized use. [docs/content/docs/overview/docker.mdx:74-107]() |

### Data Flow: Site to Repository
```mermaid
sequenceDiagram
    participant U as User Browser
    participant N as Next.js App (@voicebox/landing)
    participant G as GitHub API
    participant D as Fumadocs (@voicebox/docs)

    U->>N: Request Home Page
    N->>G: fetch /api/releases
    G-->>N: latest version info
    N-->>U: Render Hero with version string

    U->>D: Request /docs/overview/docker
    D->>D: source.getPage(['overview', 'docker'])
    D-->>U: Render MDX content
```
Sources: [landing/src/app/page.tsx:26-34](), [docs/lib/source.ts:6-10](), [docs/app/[[...slug]]/page.tsx:10-15]()

---

