<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/agent-skills · page 5 vercel-deploy-claimable Skill · fetched 2026-11-19 -->

# vercel-deploy-claimable Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [skills/deploy-to-vercel.zip](skills/deploy-to-vercel.zip)
- [skills/deploy-to-vercel/Archive.zip](skills/deploy-to-vercel/Archive.zip)
- [skills/deploy-to-vercel/SKILL.md](skills/deploy-to-vercel/SKILL.md)
- [skills/deploy-to-vercel/resources/deploy-codex.sh](skills/deploy-to-vercel/resources/deploy-codex.sh)
- [skills/deploy-to-vercel/resources/deploy.sh](skills/deploy-to-vercel/resources/deploy.sh)

</details>



This document describes the `vercel-deploy-claimable` skill, which provides automated deployment functionality for applications and websites to the Vercel platform. The skill packages projects into tarballs, auto-detects frameworks from over 40 supported types, uploads to the deployment service, and returns both a live preview URL and a claimable ownership transfer link. This enables AI agents to perform deployments directly from conversations without requiring user authentication.

For information about installation methods, see [Installation Methods](#2.1). For the integrated deployment workflow that includes Git and CLI authentication, see [deploy-to-vercel Skill](#12).

---

## Skill Metadata and Activation

The skill is identified by the name `deploy-to-vercel` and activates on deployment-related user requests.

| Property | Value |
|----------|-------|
| Skill Name | `deploy-to-vercel` |
| Version | `3.0.0` |
| Author | `vercel` |
| Primary Script | `resources/deploy.sh` |
| Authentication | Not required (No-Auth Fallback) |

**Activation Triggers:**

The skill activates when users request deployment actions with phrases including:
- "Deploy my app"
- "Deploy and give me the link"
- "Push this live"
- "Create a preview deployment"

Sources: [skills/deploy-to-vercel/SKILL.md:1-7](), [skills/deploy-to-vercel/SKILL.md:162-164]()

---

## Deployment Pipeline Architecture

### End-to-End Deployment Flow

```mermaid
graph TB
    User["User Request<br/>'Deploy my app'"]
    Agent["AI Agent"]
    DeployScript["deploy.sh"]
    
    subgraph "Phase 1: Project Packaging"
        TarCreate["Create Tarball"]
        Exclude["Exclude node_modules<br/>Exclude .git<br/>Exclude .env*"]
        TmpTar["Temporary .tgz File"]
    end
    
    subgraph "Phase 2: Framework Detection"
        CheckPkg["Check package.json"]
        DetectFW["detect_framework()"]
        StaticHTML["Static HTML Detection"]
        FWResult["Framework ID<br/>(nextjs, vite, astro, etc.)"]
    end
    
    subgraph "Phase 3: Upload & Deploy"
        Upload["POST to DEPLOY_ENDPOINT"]
        VercelAPI["claude-skills-deploy.vercel.com"]
        Deploy["Build & Deploy"]
    end
    
    subgraph "Phase 4: URL Generation"
        PreviewURL["previewUrl<br/>(Live Site)"]
        ClaimURL["claimUrl<br/>(Transfer Link)"]
        DeploymentID["deploymentId"]
        ProjectID["projectId"]
    end
    
    User --> Agent
    Agent --> DeployScript
    
    DeployScript --> TarCreate
    TarCreate --> Exclude
    Exclude --> TmpTar
    
    TmpTar --> CheckPkg
    CheckPkg --> DetectFW
    CheckPkg --> StaticHTML
    DetectFW --> FWResult
    StaticHTML --> FWResult
    
    FWResult --> Upload
    Upload --> VercelAPI
    VercelAPI --> Deploy
    
    Deploy --> PreviewURL
    Deploy --> ClaimURL
    Deploy --> DeploymentID
    Deploy --> ProjectID
    
    PreviewURL --> Agent
    ClaimURL --> Agent
    
    Agent --> User
```

**Phase 1: Project Packaging**

The `deploy.sh` script stages files into a temporary directory and creates a compressed tarball while automatically excluding:
- `node_modules/`
- `.git/`
- `.env` and `.env.*` files (to prevent credential leakage)

**Phase 2: Framework Detection**

The script executes `detect_framework` to examine `package.json` dependencies. If no `package.json` exists, it attempts to identify a static HTML project.

**Phase 3: Upload & Deploy**

The tarball is POSTed to the `DEPLOY_ENDPOINT` (`https://claude-skills-deploy.vercel.com/api/deploy`). This service handles the build and deployment on Vercel's infrastructure.

**Phase 4: URL Generation**

Upon successful deployment, the script parses the JSON response to extract the `previewUrl` and `claimUrl`.

Sources: [skills/deploy-to-vercel/resources/deploy.sh:9-10](), [skills/deploy-to-vercel/resources/deploy.sh:164-227](), [skills/deploy-to-vercel/SKILL.md:162-175]()

---

## Framework Detection System

### Detection Algorithm

```mermaid
flowchart TD
    Start["deploy.sh Execution"]
    CheckPath["Check INPUT_PATH"]
    
    IsTgz{"Is .tgz file?"}
    UseTgz["Use Existing Tarball"]
    CreateTgz["Create Staging & Tarball"]
    
    CheckPkgJson{"package.json<br/>exists?"}
    
    ParseDeps["detect_framework()"]
    
    MatchFramework["Match Dependencies"]
    
    NextJS{"'next'?"}
    Gatsby{"'gatsby'?"}
    Remix{"'@remix-run/'?"}
    SvelteKit{"'@sveltejs/kit'?"}
    Astro{"'astro'?"}
    Vite{"'vite'?"}
    
    StaticHTML["Check for HTML files"]
    
    SingleHTML{"Exactly one .html<br/>not index.html?"}
    RenameHTML["Rename to index.html"]
    
    PackageTar["Create .tgz from Staging"]
    Upload["Upload to Vercel"]
    
    Start --> CheckPath
    CheckPath --> IsTgz
    
    IsTgz -->|Yes| UseTgz
    IsTgz -->|No| CreateTgz
    
    CreateTgz --> CheckPkgJson
    
    CheckPkgJson -->|Yes| ParseDeps
    CheckPkgJson -->|No| StaticHTML
    
    ParseDeps --> MatchFramework
    
    MatchFramework --> NextJS
    NextJS -->|Yes| PackageTar
    NextJS -->|No| Gatsby
    
    Gatsby -->|Yes| PackageTar
    Gatsby -->|No| Remix
    
    Remix -->|Yes| PackageTar
    Remix -->|No| SvelteKit
    
    SvelteKit -->|Yes| PackageTar
    SvelteKit -->|No| Astro
    
    Astro -->|Yes| PackageTar
    Astro -->|No| Vite
    
    Vite -->|Yes| PackageTar
    
    StaticHTML --> SingleHTML
    SingleHTML -->|Yes| RenameHTML
    SingleHTML -->|No| PackageTar
    RenameHTML --> PackageTar
    
    UseTgz --> Upload
    PackageTar --> Upload
```

### Supported Frameworks

The `detect_framework` function in `deploy.sh` uses `grep` to check for specific dependencies in `package.json`. It supports over 40 framework identifiers including:

| Category | Frameworks | Detection Key |
|----------|-----------|---------------|
| **React** | Next.js, Gatsby, Remix, React Router v7, TanStack Start, Hydrogen | `next`, `gatsby`, `@remix-run/`, `@react-router/`, `@tanstack/start`, `@shopify/hydrogen` |
| **Vue** | Nuxt, Vitepress, Vuepress, Gridsome | `nuxt`, `vitepress`, `vuepress`, `gridsome` |
| **Svelte** | SvelteKit, Svelte, Sapper | `@sveltejs/kit`, `svelte`, `sapper` |
| **Other** | Astro, SolidStart, Angular, Docusaurus, RedwoodJS | `astro`, `@solidjs/start`, `@angular/core`, `@docusaurus/core`, `@redwoodjs/` |
| **Backend** | NestJS, Elysia, Hono, Fastify, Express, Nitro | `@nestjs/core`, `elysia`, `hono`, `fastify`, `express`, `nitropack` |

**Static HTML Handling:**

If no `package.json` is found, the script searches for HTML files in the root. If exactly one HTML file exists and it is not named `index.html`, it is automatically renamed to `index.html` to ensure the project deploys correctly as a static site.

Sources: [skills/deploy-to-vercel/resources/deploy.sh:11-162](), [skills/deploy-to-vercel/resources/deploy.sh:209-223]()

---

## Configuration and Settings

### Script Interface

The deployment script is located at `resources/deploy.sh` and is intended for use in environments where the Vercel CLI is not authenticated (e.g., the claude.ai sandbox).

**Usage:**
```bash
bash /mnt/skills/user/deploy-to-vercel/resources/deploy.sh [path]
```

### Key Constants

| Constant | Value | Description |
|----------|-------|-------------|
| `DEPLOY_ENDPOINT` | `https://claude-skills-deploy.vercel.com/api/deploy` | The API endpoint for tarball uploads. |
| `STAGING_DIR` | `$TEMP_DIR/staging` | Temporary directory used to filter files before tarballing. |

### Environment Settings

The skill respects local configurations if present in `.claude/settings.local.json`, although the primary mechanism for this specific skill is the execution of the `deploy.sh` script with the target path as an argument.

Sources: [skills/deploy-to-vercel/resources/deploy.sh:9](), [skills/deploy-to-vercel/resources/deploy.sh:170](), [skills/deploy-to-vercel/SKILL.md:167-171]()

---

## Troubleshooting Deployment

### Network Egress Errors

On platforms like `claude.ai`, the agent may encounter network egress restrictions. If the deployment fails to connect to the Vercel API, the user must whitelist the deployment domain.

**Resolution:**
1. Navigate to the agent's capability settings (e.g., `https://claude.ai/settings/capabilities`).
2. Add `*.vercel.com` to the allowed domains list.
3. Retry the deployment.

### Common Failure Modes

- **Missing Entry Point**: For static sites, ensure at least one `.html` file is present.
- **Dependency Conflicts**: If framework detection fails, it defaults to `null`, which may result in a static deployment of source code rather than a built application.
- **Environment Variables**: Since `.env` files are excluded for safety, any required build-time environment variables must be configured after claiming the deployment via the Vercel Dashboard.

Sources: [skills/deploy-to-vercel/resources/deploy.sh:202-205](), [skills/deploy-to-vercel/SKILL.md:162-175](), [.gitignore:1-3]()

---

