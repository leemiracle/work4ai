<!-- source: DeepWiki mcp.deepwiki.com · repo zaidmukaddam/scira · page 10 Infrastructure & Deployment · fetched 2026-11-19 -->

# Infrastructure & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [docker-compose.yml](docker-compose.yml)
- [package.json](package.json)

</details>



This section outlines the deployment strategy, containerization architecture, and developer workflows for the Scira platform. Scira is built as a modern Next.js application designed for high-performance AI interactions, requiring a robust infrastructure that supports streaming, real-time voice, and complex tool executions.

## Overview

Scira's infrastructure is centered around a containerized Next.js environment that leverages standalone build outputs to minimize production footprints. The deployment pipeline is optimized for Vercel but maintains flexibility for self-hosting via Docker.

### System Infrastructure Overview

The following diagram illustrates the relationship between the development environment, the containerization layers, and the production runtime.

**Infrastructure Component Flow**

```mermaid
graph TD
    subgraph "Development Space"
        A["package.json"] -- "defines scripts" --> B["pnpm dev/build"]
        C[".github/workflows"] -- "CI/CD" --> D["GitHub Actions"]
    end

    subgraph "Container Space (Code Entity)"
        E["Dockerfile"] -- "Stage 1: deps" --> F["node_modules"]
        E -- "Stage 2: builder" --> G[".next/standalone"]
        E -- "Stage 3: runner" --> H["server.js"]
    end

    subgraph "Deployment Space"
        I["docker-compose.yml"] -- "orchestrates" --> J["scira.app container"]
        K["Vercel CLI"] -- "vc --prod" --> L["Vercel Edge/Serverless"]
    end

    B --> E
    D -- "triggers" --> K
```

**Sources:**
- [package.json:6-18]()
- [Dockerfile:1-66]()
- [docker-compose.yml:1-15]()

## Containerization

Scira utilizes a multi-stage `Dockerfile` to ensure small, secure, and efficient production images. By using the `node:22-alpine` base image, the system maintains a minimal attack surface while providing the latest Node.js runtime features required by the AI SDKs.

- **Dependency Management**: Uses `pnpm` within the `deps` stage for efficient caching and installation [Dockerfile:15-18]().
- **Standalone Builds**: The build process utilizes Next.js output tracing to generate a `standalone` folder, which contains only the necessary files for production, significantly reducing image size [Dockerfile:50-53]().
- **Security**: The runtime environment switches from `root` to a non-privileged `nextjs` user to adhere to security best practices [Dockerfile:42-56]().

For detailed configuration on environment variable injection and port mapping, see **[Docker & Containerization](#10.1)**.

**Sources:**
- [Dockerfile:4-5]()
- [Dockerfile:42-44]()
- [Dockerfile:52-53]()

## Developer Tooling & CI/CD

The project includes a comprehensive suite of scripts for maintaining code quality and managing the deployment lifecycle.

| Script | Command | Purpose |
| :--- | :--- | :--- |
| `dev` | `next dev` | Local development server [package.json:7]() |
| `build` | `next build` | Production build generation [package.json:8]() |
| `lint` | `eslint` | Static code analysis [package.json:10]() |
| `typecheck` | `tsgo --noEmit` | TypeScript validation [package.json:11]() |
| `deploy` | `vc --prod` | Production deployment via Vercel CLI [package.json:16]() |
| `knip` | `knip` | Unused dependency and file detection [package.json:14]() |

Scira uses GitHub for version control and automated workflows. The repository includes templates for bug reports and feature requests to standardize community contributions.

For details on contributing and automated workflows, see **[GitHub Workflows & Contributing](#10.2)**.

**Sources:**
- [package.json:6-17]()

## Deployment Orchestration

While optimized for serverless environments, Scira provides a `docker-compose.yml` for local orchestration or VPS deployment. This configuration maps internal port `3000` to the host and ensures the container restarts unless manually stopped.

**Service Mapping**

```mermaid
graph LR
    subgraph "Host Machine"
        P["Port 3000"]
    end

    subgraph "scira.app Container"
        S["server.js"] -- "listens" --> I["Internal Port 3000"]
        ENV["Environment Variables"] --> S
    end

    P <--> I
```

**Sources:**
- [docker-compose.yml:4-14]()
- [Dockerfile:62-66]()

---

## Child Pages
- **[Docker & Containerization](#10.1)**: Detailed documentation of the Docker build process, Alpine compatibility, and container orchestration.
- **[GitHub Workflows & Contributing](#10.2)**: Guide to CI/CD pipelines, issue templates, and the open-source contribution process.

---

