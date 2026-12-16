<!-- source: DeepWiki mcp.deepwiki.com · repo medusajs/medusa · page 8 Medusa Cloud · fetched 2026-11-17 -->

# Medusa Cloud

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [www/apps/book/app/learn/installation/page.mdx](www/apps/book/app/learn/installation/page.mdx)
- [www/apps/book/app/learn/page.mdx](www/apps/book/app/learn/page.mdx)
- [www/apps/book/app/start/_md-content.mdx](www/apps/book/app/start/_md-content.mdx)
- [www/apps/book/app/start/page.mdx](www/apps/book/app/start/page.mdx)
- [www/apps/book/public/llms.txt](www/apps/book/public/llms.txt)
- [www/apps/cloud/app/billing/manage/page.mdx](www/apps/cloud/app/billing/manage/page.mdx)
- [www/apps/cloud/app/billing/page.mdx](www/apps/cloud/app/billing/page.mdx)
- [www/apps/cloud/app/billing/plans/page.mdx](www/apps/cloud/app/billing/plans/page.mdx)
- [www/apps/cloud/app/database/page.mdx](www/apps/cloud/app/database/page.mdx)
- [www/apps/cloud/app/deployments/access/page.mdx](www/apps/cloud/app/deployments/access/page.mdx)
- [www/apps/cloud/app/deployments/page.mdx](www/apps/cloud/app/deployments/page.mdx)
- [www/apps/cloud/app/emails/page.mdx](www/apps/cloud/app/emails/page.mdx)
- [www/apps/cloud/app/environments/custom-domains/page.mdx](www/apps/cloud/app/environments/custom-domains/page.mdx)
- [www/apps/cloud/app/environments/environment-variables/page.mdx](www/apps/cloud/app/environments/environment-variables/page.mdx)
- [www/apps/cloud/app/environments/long-lived/page.mdx](www/apps/cloud/app/environments/long-lived/page.mdx)
- [www/apps/cloud/app/environments/page.mdx](www/apps/cloud/app/environments/page.mdx)
- [www/apps/cloud/app/environments/preview/page.mdx](www/apps/cloud/app/environments/preview/page.mdx)
- [www/apps/cloud/app/faq/page.mdx](www/apps/cloud/app/faq/page.mdx)
- [www/apps/cloud/app/logs/page.mdx](www/apps/cloud/app/logs/page.mdx)
- [www/apps/cloud/app/organizations/page.mdx](www/apps/cloud/app/organizations/page.mdx)
- [www/apps/cloud/app/page.mdx](www/apps/cloud/app/page.mdx)
- [www/apps/cloud/app/projects/page.mdx](www/apps/cloud/app/projects/page.mdx)
- [www/apps/cloud/app/s3/page.mdx](www/apps/cloud/app/s3/page.mdx)
- [www/apps/cloud/app/sign-up/page.mdx](www/apps/cloud/app/sign-up/page.mdx)
- [www/apps/cloud/app/usage/page.mdx](www/apps/cloud/app/usage/page.mdx)
- [www/apps/cloud/generated/changelog/2026-08-24.mjs](www/apps/cloud/generated/changelog/2026-08-24.mjs)
- [www/apps/cloud/generated/changelog/2026-09-22.mjs](www/apps/cloud/generated/changelog/2026-09-22.mjs)
- [www/apps/cloud/generated/changelog/2026-09-25.mjs](www/apps/cloud/generated/changelog/2026-09-25.mjs)
- [www/apps/cloud/generated/changelog/2026-09-28.mjs](www/apps/cloud/generated/changelog/2026-09-28.mjs)
- [www/apps/cloud/generated/changelog/2026-09-30.mjs](www/apps/cloud/generated/changelog/2026-09-30.mjs)
- [www/apps/cloud/generated/changelog/2026-10-02.mjs](www/apps/cloud/generated/changelog/2026-10-02.mjs)
- [www/apps/cloud/generated/changelog/index.mjs](www/apps/cloud/generated/changelog/index.mjs)
- [www/apps/cloud/generated/edit-dates.mjs](www/apps/cloud/generated/edit-dates.mjs)
- [www/apps/cloud/generated/sidebar.mjs](www/apps/cloud/generated/sidebar.mjs)
- [www/apps/cloud/sidebar.mjs](www/apps/cloud/sidebar.mjs)

</details>



Medusa Cloud is a Platform-as-a-Service (PaaS) offering that provides fully-managed infrastructure for deploying and scaling Medusa applications. Cloud handles server provisioning, resource management, deployments, and scaling, allowing teams to focus on building commerce features rather than managing infrastructure. [www/apps/cloud/app/page.mdx:7-11]()

This page provides an overview of Cloud covering the platform architecture, project management model, deployment pipeline, and managed services. Subsections cover:

| Section | Contents |
|---------|----------|
| **[Cloud Platform Architecture](#8.1)** | PaaS overview, infrastructure, CLI tools, and AI agent integration. |
| **[Projects and Organizations](#8.2)** | Organization hierarchy, project creation, and team management. |
| **[Environments and Deployments](#8.3)** | Long-lived and preview environments, build pipeline, and zero-downtime deployments. |
| **[Managed Services](#8.4)** | Managed PostgreSQL, Redis, S3, Medusa Emails, and usage-based billing. |

---

## Platform Architecture Overview

Cloud organizes resources in a hierarchical structure where **Organizations** contain **Projects**, Projects contain **Environments**, and Environments contain **Deployments**. [www/apps/cloud/sidebar.mjs:51-53]()

**Cloud Resource Hierarchy with Environment Variables and URL Patterns**

```mermaid
graph TB
    subgraph Org["Organization (Billing Unit)"]
        subgraph Project["Project (GitHub Repository)"]
            subgraph ProdEnv["Production Environment (main branch)"]
                ProdURL["Backend: {subdomain}.medusajs.app\nStorefront: {subdomain}.medusajs.site"]
                ProdDB[("PostgreSQL\nDATABASE_URL")]
                ProdRedis[("Redis\nREDIS_URL")]
                ProdS3[("S3\nAWS_ACCESS_KEY_ID\nAWS_SECRET_ACCESS_KEY")]
            end

            subgraph StagingEnv["Staging Environment (staging branch)"]
                StagingURL["Backend: {subdomain}-staging.medusajs.app"]
                StagingDB[("PostgreSQL\nDATABASE_URL")]
                StagingRedis[("Redis\nREDIS_URL")]
                StagingS3[("S3\nAWS_ACCESS_KEY_ID")]
            end

            subgraph PreviewEnv["Preview Environment (PR branch)"]
                PreviewURL["Backend: {pr-branch}-{handle}.medusajs.app"]
                PreviewDB[("PostgreSQL\n(replicated from Production)")]
                PreviewRedis[("Redis\nREDIS_URL")]
                PreviewS3[("S3")]
            end
        end

        GitHubRepo["GitHub Repository\n(source code)"]
        BillingPlan["Billing Plan\n(Develop / Launch / Scale / Enterprise)"]
    end

    GitHubRepo -->|"linked to"| Project
    Org -->|"billed under"| BillingPlan
    ProdEnv -. "isolated" .-> StagingEnv
    StagingEnv -. "isolated" .-> PreviewEnv
```

**Sources:** [www/apps/cloud/sidebar.mjs:1-228](), [www/apps/cloud/app/page.mdx:1-44](), [www/apps/cloud/app/projects/page.mdx:1-114](), [www/apps/cloud/app/environments/environment-variables/page.mdx:16-44]()

### Infrastructure and Tooling
The platform integrates deeply with developer tools to streamline management. This includes the **Cloud CLI** for managing resources from the terminal and an **MCP Server** for AI-assisted development. [www/apps/cloud/app/page.mdx:32-35]() For details, see [Cloud Platform Architecture](#8.1).

---

## Organizations and Projects

Medusa Cloud organizes your commerce applications into **Organizations** and **Projects**. An Organization acts as a container for multiple Projects, managing billing, team access, and shared settings. [www/apps/cloud/app/organizations/page.mdx:12-17]() For details, see [Projects and Organizations](#8.2).

### Project Configuration
A **Project** maps to a single GitHub repository. Projects are configured during creation with parameters such as the project name, custom subdomain, and deployment region. [www/apps/cloud/app/projects/page.mdx:100-113]()

**Project Configuration to Deployed URLs**

```mermaid
graph TB
    GitHubRepo["GitHub Repository\n(monorepo structure)"]

    subgraph ProjectConfig["Project Configuration"]
        ProjectName["project_name: 'my-store'"]
        Subdomain["subdomain: 'my-store'"]
        Region["region: 'us-east-1'"]
        BackendRoot["backend_root: 'apps/backend'"]
        StorefrontRoot["storefront_root: 'apps/storefront'"]
    end

    subgraph DeployedResources["Deployed Resources"]
        BackendURL["my-store.medusajs.app\n(Medusa server + admin at /app)"]
        StorefrontURL["my-store.medusajs.site\n(storefront)"]
        RegionInfra["AWS us-east-1\n(cannot change after creation)"]
    end

    GitHubRepo --> ProjectConfig
    ProjectConfig --> DeployedResources
```

**Sources:** [www/apps/cloud/app/projects/page.mdx:100-114](), [www/apps/cloud/app/organizations/page.mdx:12-17]()

---

## Environment Types and Lifecycle

Medusa Cloud provides different environment types to support various stages of development. For details, see [Environments and Deployments](#8.3).

### Long-Lived vs. Preview Environments
- **Long-Lived**: Stable environments like Production or Staging that track specific branches. They feature zero-downtime deployments and autoscaling. [www/apps/cloud/app/environments/long-lived/page.mdx:22-26]()
- **Preview**: Ephemeral environments created automatically for pull requests. They are scaled to zero after 10 minutes of inactivity to save resources. [www/apps/cloud/app/environments/preview/page.mdx:9-26]()

### Deployment Pipeline
The build process triggers on Git pushes. It executes `medusa build`, compiles TypeScript to the `.medusa/server` directory, and bundles the admin dashboard. [www/apps/cloud/app/deployments/page.mdx:36-66]()

```mermaid
graph TB
    GitCommit["Git Push to Branch"]
    
    subgraph BuildPhase["Build Phase"]
        InstallDeps["npm install"]
        BuildScript["npm run build"]
        MedusaBuild["medusa build"]
        BackendCompile["Compile to .medusa/server"]
        AdminBundle["Bundle Admin"]
    end
    
    subgraph DeployPhase["Deploy Phase"]
        RunMigrations["Run Migrations"]
        SyncLinks["Sync Links"]
        StartServers["Start Instances"]
    end
    
    GitCommit --> InstallDeps
    InstallDeps --> BuildScript
    BuildScript --> MedusaBuild
    MedusaBuild --> BackendCompile
    MedusaBuild --> AdminBundle
    BackendCompile --> RunMigrations
    RunMigrations --> SyncLinks
    SyncLinks --> StartServers
```

**Sources:** [www/apps/cloud/app/deployments/page.mdx:32-83](), [www/apps/cloud/app/environments/page.mdx:21-28]()

---

## Managed Services

Medusa Cloud automatically provisions essential infrastructure services for each environment. For details, see [Managed Services](#8.4).

### Core Managed Resources
- **PostgreSQL**: Isolated database per environment with 14-day automated backups. [www/apps/cloud/app/database/page.mdx:12-32]()
- **Redis**: Powers the Event Bus, Cache, and Workflow Engine. [www/apps/cloud/app/redis/page.mdx:13-16]()
- **S3**: Object storage for files, configured via the `@medusajs/medusa/file-s3` provider. [www/apps/cloud/app/s3/page.mdx:13-14]()

### Additional Services
- **Medusa Cache**: Redis-based caching layer for high-performance API responses. [www/apps/cloud/app/cache/page.mdx:12-13]()
- **Medusa Emails**: Transactional email service supporting React Email templates. [www/apps/cloud/app/emails/page.mdx:12-28]()

**Redis Infrastructure Modules (Auto-Configured via `REDIS_URL`)**

```mermaid
graph LR
    REDIS_URL["REDIS_URL\n(reserved env var)"]

    subgraph AutoConfiguredModules["Auto-Configured Modules"]
        EventModule["Redis Event Module"]
        CacheModule["Redis Caching Module"]
        LockingModule["Redis Locking Module"]
        WorkflowModule["Redis Workflow Engine"]
    end

    REDIS_URL --> EventModule
    REDIS_URL --> CacheModule
    REDIS_URL --> LockingModule
    REDIS_URL --> WorkflowModule
```

**Sources:** [www/apps/cloud/app/database/page.mdx:12-32](), [www/apps/cloud/app/redis/page.mdx:13-16](), [www/apps/cloud/app/cache/page.mdx:12-13](), [www/apps/cloud/app/emails/page.mdx:12-28]()

---

## Billing and Monitoring

### Usage and Billing
Billing is based on a combination of fixed plan costs (Develop, Launch, Scale, Enterprise) and **Flex Usage** charges for resources like compute hours, data transfer, and storage. [www/apps/cloud/app/billing/plans/page.mdx:25](), [www/apps/cloud/app/usage/page.mdx:12-21]()

### Monitoring Tools
- **Logs**: Real-time build and runtime logs. [www/apps/cloud/app/logs/page.mdx:12-13]()
- **Metrics**: HTTP, server, and worker performance metrics. [www/apps/cloud/app/monitoring/page.mdx:40-42]()

**Sources:** [www/apps/cloud/app/billing/page.mdx:12-15](), [www/apps/cloud/app/usage/page.mdx:12-21](), [www/apps/cloud/app/logs/page.mdx:12-13]()

---

