<!-- source: DeepWiki mcp.deepwiki.com · repo DayuanJiang/next-ai-draw-io · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/cn/FAQ.md](docs/cn/FAQ.md)
- [docs/cn/README_CN.md](docs/cn/README_CN.md)
- [docs/en/FAQ.md](docs/en/FAQ.md)
- [docs/ja/FAQ.md](docs/ja/FAQ.md)
- [docs/ja/README_JA.md](docs/ja/README_JA.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/mcp-server/package-lock.json](packages/mcp-server/package-lock.json)

</details>



This document guides technical users and developers through initial setup, environment configuration, and first-time usage of Next AI Draw.io across local, desktop, containerized, and cloud deployment environments.

**Scope**: This page covers the complete setup and initialization lifecycle. For deep architectural details, see [Architecture Overview](#3). For AI provider tuning, see [AI Provider Configuration](#4.2). For deployment options, see [Deployment Architecture](#3.4).

---

## Overview of Setup Options

Next AI Draw.io supports multiple execution environments ranging from zero-config hosted instances to fully self-hosted Docker containers, cloud serverless workers, and native desktop runtimes built via Electron [package.json:20-29]().

```mermaid
graph TB
    ["Start"]("Getting Started Setup")
    
    ["Start"] --> ["Q1"]{"Deployment Target?"}
    ["Q1"] -->|"Cloud / Web"| ["Online"]("Online Demo<br/>next-ai-drawio.jiang.jp")
    ["Q1"] -->|"Desktop App"| ["Desktop"]("Electron App<br/>dist-electron/main/index.js")
    ["Q1"] -->|"Local Code"| ["Local"]("Node.js Dev Server<br/>npm run dev")
    ["Q1"] -->|"Container"| ["Container"]("Docker / Compose<br/>Dockerfile")
    
    ["Online"] --> ["ConfigOnline"]("SettingsDialog<br/>components/settings/settings-dialog.tsx")
    ["Desktop"] --> ["ConfigDesktop"]("Electron IPC & Preload<br/>electron/preload/index.ts")
    ["Local"] --> ["EnvLocal"](".env.local configuration<br/>env.example")
    ["Container"] --> ["EnvDocker"]("Environment variables<br/>docker-compose.yml")
```

**Sources**: [README.md:143-200](), [package.json:6-29]()

---

## Try Online Demo

The fastest evaluation path requires no local installation. Access the hosted production instance at `https://next-ai-drawio.jiang.jp/`.

| Feature | Implementation Detail |
|---------|------------------------|
| **Default Provider & Model** | ByteDance Doubao `glm-4.7` via Volcengine integration [README.md:22]() |
| **Quota Enforcement** | Daily usage limits tracked via AWS DynamoDB (`@aws-sdk/client-dynamodb`) [package-lock.json:22]() |
| **BYOK (Bring Your Own Key)** | Configured through `SettingsDialog` (`components/settings/settings-dialog.tsx`), persisted strictly in browser local storage |
| **Client State Persistence** | Managed locally via IndexedDB (`idb`) and local storage [package-lock.json:52]() |

**Sources**: [README.md:145-154](), [package-lock.json:22-52]()

---

## Desktop Application (Electron)

The project includes native desktop packaging scripts leveraging Electron and `electron-builder` [package.json:20-29]().

### Build and Package Commands

To build and compile native binaries locally:
- Compile main and preload bundles: `npm run electron:compile` [package.json:21]()
- Run desktop dev environment: `npm run electron:dev` [package.json:19]()
- Package application for all platforms: `npm run dist:all` [package.json:29]()

**Sources**: [package.json:19-29](), [package-lock.json:96-97]()

---

## Local Development Setup

For local contributors and self-hosters, Next.js runs with Turbopack on port `6002` [package.json:8]().

```mermaid
graph LR
    ["Clone"]("git clone repository") --> ["Install"]("npm install<br/>package.json")
    ["Install"] --> ["CopyEnv"]("cp env.example .env.local<br/>Environment Setup")
    ["CopyEnv"] --> ["DevScript"]("npm run dev<br/>next dev --turbopack --port 6002")
    ["DevScript"]("npm run dev") --> ["Browser"]("Open http://localhost:6002<br/>ChatPanel Initialization")
```

### Installation Steps

1. Clone the repository and install dependencies:
```bash
git clone https://github.com/DayuanJiang/next-ai-draw-io
cd next-ai-draw-io
npm install
```
[README.md:151-156]()

2. Initialize environment variables from the template:
```bash
cp env.example .env.local
```
[README.md:157]()

3. Start the Next.js development server with Turbopack:
```bash
npm run dev
```
[package.json:8]()

**Sources**: [README.md:151-170](), [package.json:8-11]()

---

## Cloud Deployment Options

The application supports production deployment on multiple edge and serverless platforms:

* **Vercel**: Zero-configuration Next.js deployment. Ensure environment secrets are added in the Vercel dashboard [README.md:183-189]().
* **Tencent EdgeOne Pages**: Automated deployment pipeline with native Edge integration and bundled free DeepSeek token allocation [README.md:172-182]().
* **Cloudflare Workers**: Edge-native deployment utilizing `@opennextjs/cloudflare` and `wrangler` [package.json:15-18]().

**Sources**: [README.md:170-194](), [package.json:15-18]()

---

## First Diagram: Usage Walkthrough (Natural Language to Code Entity Space)

Once running, natural language commands are translated into executable tool calls that manipulate the embedded `draw.io` XML model.

```mermaid
graph TD
    ["UserPrompt"]("User Prompt<br/>'Draw a cat'") --> ["ChatPanel"]("ChatPanel Component<br/>components/chat/chat-panel.tsx")
    ["ChatPanel"] -->|"POST /api/chat"| ["ChatRoute"]("Chat API Route<br/>app/api/chat/route.ts")
    ["ChatRoute"] -->|"streamText()"| ["AITools"]("AI Tools System<br/>lib/ai/tools.ts")
    ["AITools"] -->|"display_diagram"| ["DiagramContext"]("Diagram Context Provider<br/>components/diagram/diagram-context.tsx")
    ["DiagramContext"] -->|"postMessage XML"| ["DrawIOEmbed"]("React DrawIO Embed<br/>react-drawio")
```

### Example Prompts

| Category | Example Prompt | Target Component & Flow |
|----------|----------------|-------------------------|
| **Basic Sketch** | `"Draw a cute cat for me."` [README.md:97]() | `display_diagram` tool generates root `mxGraphModel` XML. |
| **Cloud Architecture** | `"Generate authentication process using React with AWS."` [README.md:85]() | `get_shape_library` loads AWS catalog (`docs/shape-libraries/`) into system prompt context. |
| **Animated Connectors** | `"Give me a animated connector diagram of transformer's architecture."` [README.md:73]() | Emits specialized cell styles with animation attributes. |

**Sources**: [README.md:62-99](), [components/chat/chat-panel.tsx:1-50](), [app/api/chat/route.ts:1-50](), [lib/ai/tools.ts:1-50]()

---

