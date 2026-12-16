<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/agent-skills · page 12 deploy-to-vercel Skill · fetched 2026-11-19 -->

# deploy-to-vercel Skill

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



The `deploy-to-vercel` skill (v3.0.0) is designed to automate the deployment of applications and websites to the Vercel platform. Its primary objective is to transition users toward an optimal long-term workflow: a project linked to Vercel with automated deployments triggered by `git push` [skills/deploy-to-vercel/SKILL.md:2-13]().

The skill dynamically adapts its deployment strategy based on the local project state, ranging from standard CLI-based deployments to an unauthenticated "claimable" fallback for restricted environments like the Claude.ai sandbox [skills/deploy-to-vercel/SKILL.md:15-162]().

### System Architecture Overview

The skill follows a tiered execution logic that begins with state discovery and ends with a specific deployment method.

#### Deployment Flow: Natural Language to Code Entity
The following diagram maps user intents to the internal scripts and CLI commands used by the skill.

**Intent-to-Execution Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'deploy my app'"]
        B["'push this live'"]
        C["'create a preview'"]
    end

    subgraph "Code Entity Space (deploy-to-vercel)"
        D["SKILL.md (Trigger Match)"]
        E{"Project State Check"}
        F["git push"]
        G["vercel deploy"]
        H["deploy.sh (Claimable)"]
    end

    A --> D
    B --> D
    C --> D
    D --> E
    E -- "Linked + Git" --> F
    E -- "Linked + No Git" --> G
    E -- "No Auth / Sandbox" --> H
```
Sources: [skills/deploy-to-vercel/SKILL.md:2-13](), [skills/deploy-to-vercel/SKILL.md:162-167]()

### Core Components

The skill is organized into three primary functional areas, detailed in the child pages.

#### 1. Project State Detection
Before any action is taken, the skill executes a four-check discovery process to determine the environment's capabilities and current project configuration. This includes checking for Git remotes, existing Vercel link files (`.vercel/project.json` or `.vercel/repo.json`), and CLI authentication status via `vercel whoami` [skills/deploy-to-vercel/SKILL.md:15-31]().

For details, see [Project State Detection](#12.1).

#### 2. Deployment Methods
The skill supports four distinct deployment paths based on the detected state:
*   **Git Push:** The preferred method for projects already integrated with a Git provider [skills/deploy-to-vercel/SKILL.md:55-71]().
*   **Vercel Deploy:** Direct CLI deployment for linked projects without Git remotes [skills/deploy-to-vercel/SKILL.md:84-101]().
*   **Link-then-Deploy:** A multi-step process for authenticated but unlinked projects to establish a permanent connection [skills/deploy-to-vercel/SKILL.md:105-132]().
*   **Claimable Upload:** A fallback script (`deploy.sh`) that packages the project into a tarball and uploads it to a specialized endpoint, returning a "Claim URL" for the user to take ownership [skills/deploy-to-vercel/SKILL.md:162-171]().

For details, see [Deployment Methods](#12.2).

#### 3. Environment and Post-Deploy Management
Beyond the initial upload, the skill manages the deployment lifecycle. This includes handling team scopes via the `--scope` flag, managing environment variables using `vercel env add`, and monitoring deployment status via `vercel inspect` or `vercel ls --format json` [skills/deploy-to-vercel/SKILL.md:37-41](), [skills/deploy-to-vercel/SKILL.md:73-78]().

For details, see [Environment Variables and Post-Deploy](#12.3).

### Logic Flow for Deployment Selection

The following diagram illustrates the decision logic used to select the appropriate `Code Entity` for deployment.

**Deployment Logic Flow**
```mermaid
flowchart TD
    START["Start: Gather Project State"] --> AUTH{"vercel whoami?"}
    AUTH -- "Authenticated" --> LINKED{".vercel/ exists?"}
    AUTH -- "Not Authenticated" --> SANDBOX{"Is Sandbox?"}
    
    LINKED -- "Yes" --> GIT{"git remote exists?"}
    LINKED -- "No" --> LINK["vercel link --repo"]
    LINK --> GIT
    
    GIT -- "Yes" --> PUSH["git push"]
    GIT -- "No" --> VDEPLOY["vercel deploy --no-wait"]
    
    SANDBOX -- "Yes" --> SH["deploy.sh (Claimable)"]
    SANDBOX -- "No" --> LOGIN["vercel login"]
    LOGIN --> AUTH
```
Sources: [skills/deploy-to-vercel/SKILL.md:15-171]()

### Skill Resources

The skill includes standalone shell scripts to handle complex deployment logic in restricted environments.

| File | Purpose |
| :--- | :--- |
| `SKILL.md` | Main instruction set and logic definitions for the agent [skills/deploy-to-vercel/SKILL.md:1-7](). |
| `resources/deploy.sh` | Handles tarball packaging and anonymous deployment to `claude-skills-deploy.vercel.com` [skills/deploy-to-vercel/resources/deploy.sh:1-9](). |
| `resources/deploy-codex.sh` | Specialized version of the deployment script for Codex environments [skills/deploy-to-vercel/resources/deploy-codex.sh:1-9](). |

Sources: [skills/deploy-to-vercel/SKILL.md](), [skills/deploy-to-vercel/resources/deploy.sh](), [skills/deploy-to-vercel/resources/deploy-codex.sh]()

---

