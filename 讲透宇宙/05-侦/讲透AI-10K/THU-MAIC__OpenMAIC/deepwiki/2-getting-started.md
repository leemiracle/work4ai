<!-- source: DeepWiki mcp.deepwiki.com · repo THU-MAIC/OpenMAIC · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README-zh.md](README-zh.md)
- [README.md](README.md)
- [package.json](package.json)
- [packages/docs/content/docs/deployment.ar.mdx](packages/docs/content/docs/deployment.ar.mdx)
- [packages/docs/content/docs/deployment.ja.mdx](packages/docs/content/docs/deployment.ja.mdx)
- [packages/docs/content/docs/deployment.mdx](packages/docs/content/docs/deployment.mdx)
- [packages/docs/content/docs/deployment.ru.mdx](packages/docs/content/docs/deployment.ru.mdx)
- [packages/docs/content/docs/deployment.zh-cn.mdx](packages/docs/content/docs/deployment.zh-cn.mdx)
- [packages/docs/content/docs/deployment.zh-tw.mdx](packages/docs/content/docs/deployment.zh-tw.mdx)
- [packages/docs/content/docs/getting-started.ar.mdx](packages/docs/content/docs/getting-started.ar.mdx)
- [packages/docs/content/docs/getting-started.ja.mdx](packages/docs/content/docs/getting-started.ja.mdx)
- [packages/docs/content/docs/getting-started.mdx](packages/docs/content/docs/getting-started.mdx)
- [packages/docs/content/docs/getting-started.ru.mdx](packages/docs/content/docs/getting-started.ru.mdx)
- [packages/docs/content/docs/getting-started.zh-cn.mdx](packages/docs/content/docs/getting-started.zh-cn.mdx)

</details>



This page provides a high-level guide to getting started with OpenMAIC, introducing the initial setup approaches, prerequisites, and first steps. OpenMAIC is a Next.js application that runs on your local machine or server and requires at least one Large Language Model (LLM) provider along with a PostgreSQL database [packages/docs/content/docs/getting-started.mdx:6-7](). 

This is a PARENT page. For detailed step-by-step instructions and advanced parameters, refer to the child pages:
- [Installation & Local Setup](#2.1) — Instructions for cloning the repository, installing dependencies, provisioning PostgreSQL, and running locally.
- [OpenClaw Integration](#2.2) — Explain how to use OpenMAIC through messaging apps (Feishu, Slack, Telegram) via the OpenClaw skill in `skills/openmaic/`.
- [Configuration & API Keys](#2.3) — Guide to setting up `.env.local`, `openmaic.yml`, and configuring LLM and media provider API keys.

Sources: [packages/docs/content/docs/getting-started.mdx:1-8]()

---

## Overview of Setup Paths

OpenMAIC supports three primary setup paths depending on your deployment scenario:

| Setup Path | Use Case | Entry Point | Key Prerequisites |
| --- | --- | --- | --- |
| **Local Development** | Running OpenMAIC locally for development or personal use | Command line interface | Node.js >= 22.19.0, pnpm 10.28.0, PostgreSQL |
| **OpenClaw Integration** | Using OpenMAIC skill within messaging apps (Feishu, Slack, Telegram) | Chat interface | OpenClaw platform installed and connected |
| **Server/Docker Deployment** | Hosting OpenMAIC for team use or production | Docker Compose / CLI | Docker, PostgreSQL database |

### Setup Workflow Comparison

```mermaid
graph TB
    U["User Wants to Use OpenMAIC"] --> Choice{"Choose Setup Path"}
    
    Choice -->|Local Development| Local["Local Setup Flow"]
    Choice -->|Messaging App| Claw["OpenClaw Flow"]
    Choice -->|Cloud / Docker| Deploy["Deployment Flow"]
    
    Local --> LC1["git clone repository"]
    LC1 --> LC2["pnpm install (builds monorepo workspaces)"]
    LC2 --> LC3["Configure .env.local and openmaic.yml"]
    LC3 --> LC4["pnpm db:up (start local PostgreSQL)"]
    LC4 --> LC5["pnpm dev (start Next.js server)"]
    
    Claw --> OC1["clawhub install openmaic"]
    OC1 --> OC2["Chat: 'install OpenMAIC skill'"]
    OC2 --> OC3["Guided setup via messaging app"]
    OC3 --> OC4["Configure API keys"]
    OC4 --> OC5["Chat: 'teach me quantum physics'"]
    
    Deploy --> DP1["Configure openmaic.yml & .env.local"]
    DP1 --> DP2["docker compose up --build"]
    DP2 --> DP3["Access containerized service"]
    
    LC5 --> Use1["Generate Classrooms"]
    OC5 --> Use1
    DP3 --> Use1
```

Sources: [packages/docs/content/docs/getting-started.mdx:16-79](), [CONTRIBUTING.md:35-55]()

---

## Prerequisites & Requirements

Regardless of the installation path, OpenMAIC requires:
1. **Node.js**: Version `22.19.0` or later [packages/docs/content/docs/getting-started.mdx:10]().
2. **pnpm**: Version `10.28.0` [packages/docs/content/docs/getting-started.mdx:11]().
3. **Database**: A PostgreSQL 16 database instance (managed via `pnpm db:up` for local development or Docker Compose) [CONTRIBUTING.md:29-51]().
4. **LLM Provider**: At least one configured provider (such as OpenAI, Anthropic, DeepSeek, or local Ollama/Lemonade) [packages/docs/content/docs/getting-started.mdx:6-12]().

Sources: [packages/docs/content/docs/getting-started.mdx:6-12](), [CONTRIBUTING.md:29-51]()

---

## Configuration Overview

OpenMAIC reads configuration primarily from environment variables in `.env.local` and an optional `openmaic.yml` file at the root directory [packages/docs/content/docs/getting-started.mdx:28-48]().

```bash title=".env.local"
OPENAI_API_KEY=sk-...
DATABASE_URL=postgres://openmaic:openmaic-dev@127.0.0.1:5432/openmaic
```

```yaml title="openmaic.yml"
providers:
  openai:
    preset: openai
    apiKey: ${OPENAI_API_KEY}

slots:
  llm: openai:gpt-5.5
```

For detailed options on model presets, slot configuration, feature flags, and media providers, see [Configuration & API Keys](#2.3).

Sources: [packages/docs/content/docs/getting-started.mdx:34-48]()

---

## First Steps & Verification

Once setup is complete, you can start the development server:

```bash
pnpm dev
```

Open [http://localhost:3000](http://localhost:3000) to view the classroom generator [packages/docs/content/docs/getting-started.mdx:73-79](). You can enter a topic, attach study materials, and click **Generate** to trigger the multi-agent orchestration pipeline.

Sources: [packages/docs/content/docs/getting-started.mdx:73-79]()

---

# Bridging Natural Language Space to Code Entity Space

### Diagram 1: Setup and Startup to Code Entities

```mermaid
graph TB
  UserAction["User runs 'pnpm dev' or 'pnpm build'"] --> NextRunner["Next.js Dev Server (next dev)"]
  NextRunner --> ScriptPrep["Startup Scripts (scripts/sync-interactive-assets.mjs)"]
  ScriptPrep --> DBCheck["PostgreSQL Connection via DATABASE_URL"]
  
  DBCheck --> ConfigLoad["Config Loader (lib/server/provider-config.ts)"]
  ConfigLoad --> EnvParse["Parse .env.local & openmaic.yml"]
  EnvParse --> LLMProviderInit["Initialize AI SDK Providers (ai package)"]
  
  LLMProviderInit --> AppReady["Application Ready at localhost:3000"]

  style UserAction fill:#f9f,stroke:#333,stroke-width:1px
  style NextRunner fill:#bbf,stroke:#333,stroke-width:1px
  style ScriptPrep fill:#ccf,stroke:#333,stroke-width:1px
  style DBCheck fill:#ddf,stroke:#333,stroke-width:1px
  style ConfigLoad fill:#eef,stroke:#333,stroke-width:1px
  style LLMProviderInit fill:#fbb,stroke:#333,stroke-width:1px
  style AppReady fill:#afa,stroke:#333,stroke-width:1px
```

Sources: [package.json:17-18](), [lib/server/provider-config.ts:1-120]()

---

### Diagram 2: OpenClaw Messaging Integration to Server API

```mermaid
graph LR
  MessagingApp["Messaging App (Feishu / Slack / Telegram)"] --> OpenClaw["OpenClaw Agent Runtime"]
  OpenClaw --> SkillFile["Skill Package (skills/openmaic/SKILL.md)"]
  
  SkillFile --> APIRouter["OpenMAIC API Endpoints (/api/generate-classroom)"]
  APIRouter --> JobRunner["Job Manager (lib/job/job-runner.ts)"]
  JobRunner --> GenerationPipeline["Generation Pipeline (@openmaic/generation)"]
  
  style MessagingApp fill:#fdd,stroke:#333,stroke-width:1px
  style OpenClaw fill:#dfd,stroke:#333,stroke-width:1px
  style SkillFile fill:#ffd,stroke:#333,stroke-width:1px
  style APIRouter fill:#ddf,stroke:#333,stroke-width:1px
  style JobRunner fill:#ccf,stroke:#333,stroke-width:1px
  style GenerationPipeline fill:#afa,stroke:#333,stroke-width:1px
```

Sources: [skills/openmaic/SKILL.md](), [pages/api/generate-classroom.ts:1-45]()

---

For detailed implementation procedures, proceed to the child pages:
- [Installation & Local Setup](#2.1)
- [OpenClaw Integration](#2.2)
- [Configuration & API Keys](#2.3)

---

