<!-- source: DeepWiki mcp.deepwiki.com · repo vercel/eve · page 8 Infrastructure & CI/CD · fetched 2026-11-13 -->

# Infrastructure & CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/config.json](.changeset/config.json)
- [.github/scripts/discover-e2e-fixtures.mjs](.github/scripts/discover-e2e-fixtures.mjs)
- [.github/scripts/discover-e2e-fixtures.test.mjs](.github/scripts/discover-e2e-fixtures.test.mjs)
- [.github/workflows/bundle-analysis.yml](.github/workflows/bundle-analysis.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/e2e-local.yml](.github/workflows/e2e-local.yml)
- [.github/workflows/e2e-postgres.yml](.github/workflows/e2e-postgres.yml)
- [.github/workflows/e2e-vercel.yml](.github/workflows/e2e-vercel.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.syncpackrc.json](.syncpackrc.json)
- [e2e/README.md](e2e/README.md)
- [e2e/fixtures/agent-prompt-cache/agent/agent.ts](e2e/fixtures/agent-prompt-cache/agent/agent.ts)
- [e2e/fixtures/agent-prompt-cache/agent/instructions.md](e2e/fixtures/agent-prompt-cache/agent/instructions.md)
- [e2e/fixtures/agent-prompt-cache/evals/evals.config.ts](e2e/fixtures/agent-prompt-cache/evals/evals.config.ts)
- [e2e/fixtures/agent-prompt-cache/package.json](e2e/fixtures/agent-prompt-cache/package.json)
- [e2e/fixtures/agent-prompt-cache/tsconfig.json](e2e/fixtures/agent-prompt-cache/tsconfig.json)
- [e2e/fixtures/agent-self-modification/.gitignore](e2e/fixtures/agent-self-modification/.gitignore)
- [e2e/fixtures/agent-self-modification/.vercelignore](e2e/fixtures/agent-self-modification/.vercelignore)
- [e2e/fixtures/agent-self-modification/agent/agent.ts](e2e/fixtures/agent-self-modification/agent/agent.ts)
- [e2e/fixtures/agent-self-modification/agent/channels/eve.ts](e2e/fixtures/agent-self-modification/agent/channels/eve.ts)
- [e2e/fixtures/agent-self-modification/agent/instructions.md](e2e/fixtures/agent-self-modification/agent/instructions.md)
- [e2e/fixtures/agent-tools-sandbox/evals/sandbox/redeploy.eval.ts](e2e/fixtures/agent-tools-sandbox/evals/sandbox/redeploy.eval.ts)
- [package.json](package.json)
- [packages/eve-buzz-acp-adapter/CHANGELOG.md](packages/eve-buzz-acp-adapter/CHANGELOG.md)
- [packages/eve-buzz-acp-adapter/package.json](packages/eve-buzz-acp-adapter/package.json)
- [packages/eve-self-modification/CHANGELOG.md](packages/eve-self-modification/CHANGELOG.md)
- [packages/eve-self-modification/package.json](packages/eve-self-modification/package.json)
- [packages/eve/CHANGELOG.md](packages/eve/CHANGELOG.md)
- [packages/eve/package.json](packages/eve/package.json)
- [packages/eve/src/harness/prompt-cache-accounting.test.ts](packages/eve/src/harness/prompt-cache-accounting.test.ts)
- [scripts/assert-changeset-publish-packages.mjs](scripts/assert-changeset-publish-packages.mjs)

</details>



This section provides a high-level overview of the infrastructure components that support the development, continuous integration, continuous delivery, and deployment of the Eve framework. The repository is organized as a performant monorepo optimized for rapid iteration, rigorous validation, and automated release processes. Emphasizing a "filesystem-first" approach, Eve's infrastructure spans tooling, build pipelines, release management, and deployment strategies, ensuring consistency and reliability from source code to runtime environments.

---

### Monorepo & Tooling Overview

Eve employs a **pnpm workspace** alongside **Turborepo** to orchestrate dependency management and execute tasks efficiently across its multiple packages and applications. This setup facilitates parallel and incremental builds, optimizing developer and CI turnaround times. Consistency is strongly enforced by:

- **Node.js Version Pinning**: The repository requires Node.js version `>=24`, declared in the `engines` field of the root `package.json` and ensured in CI through `.nvmrc` [package.json:47-51](), [.github/workflows/ci.yml:40-45]().

- **Code Quality**: Code formatting and linting utilize `oxfmt` and `oxlint`, invoked through defined npm scripts to maintain uniform style and detect issues early [package.json:18-21]().

- **Dependency Version Synchronization**: `syncpack` manages alignment of dependency versions across all workspace packages. Certain packages, such as published extensions and separate Eve packages, have specific version pinning rules to prevent incompatible upgrades [`.syncpackrc.json:1-94`()].

- **Internal Guard Scripts**: Custom Node.js scripts like `guard:invariants` and `guard:fixtures` automatically detect mechanical code regressions and validate test fixtures integrity, safeguarding against accidental repository inconsistencies [package.json:19-22]().

Together, these tooling policies enable a stable and maintainable development environment that scales as the codebase evolves.

For implementation details, see [Monorepo Tooling](#8.1).

---

### CI/CD Pipeline

Eve’s continuous integration pipeline is orchestrated via GitHub Actions workflows that subdivide validation logically to improve feedback speed and coverage fidelity. Key workflows include:

- `ci.yml`: The main CI pipeline that runs linting, type checking, unit tests, integration and scenario tests, plus documentation checks and internal guard validations.

- `bundle-analysis.yml`: Analyzes bundle sizes and reports to maintain visibility into deployment artifact storage budgets.

- `container.yml`: Builds and pushes Docker images to container registries with caching strategies.

- `e2e-local.yml` and `e2e-vercel.yml`: Execute end-to-end test suites, running fixture agents against local workflow execution and live Vercel deployments respectively, ensuring correctness at multiple integration levels [`.github/workflows/ci.yml:9-171`()] [`.github/workflows/e2e-local.yml:1-170`()] [`.github/workflows/e2e-vercel.yml:1-162`()].

The overall CI validation graph maps jobs to executed commands and guard scripts as follows:

```mermaid
graph TD
  subgraph "GitHub Actions Workflows"
    CI["ci.yml"]
    BUNDLE["bundle-analysis.yml"]
    CONTAINER["container.yml"]
    E2E_Local["e2e-local.yml"]
    E2E_Vercel["e2e-vercel.yml"]
  end

  subgraph "pnpm Scripts & Utilities"
    GuardInvariants["pnpm guard:invariants"]
    GuardFixtures["pnpm guard:fixtures"]
    Typecheck["pnpm typecheck"]
    UnitTests["pnpm test:unit"]
    IntegrationTests["pnpm test:integration"]
    ScenarioTests["pnpm test:scenario"]
    E2E_Evals["eve eval --strict"]
    DocsCheck["pnpm docs:check"]
  end

  CI --> GuardInvariants
  CI --> GuardFixtures
  CI --> DocsCheck
  CI --> Typecheck
  CI --> UnitTests
  CI --> IntegrationTests
  CI --> ScenarioTests
  E2E_Local --> E2E_Evals
  E2E_Vercel --> E2E_Evals
  BUNDLE --> BundleReport["build-profile-report.mjs"]
  CONTAINER --> DockerBuild["docker buildx build"]
```

This modular structure allows selective execution based on changed files, reducing CI costs and providing timely feedback on relevant changes.

For full workflow definitions and step details, see [CI Workflows](#8.2).

---

### Release & Versioning

Eve uses **Changesets**, a robust versioning and changelog system, to automate the release lifecycle across its monorepo packages. Key practices and components include:

- The root package manages `@changesets/cli` to create, version, and publish changesets.

- A dedicated GitHub Actions workflow (`release.yml`) automates the release procedure on the main branch, which includes:

  - Full dependency installation with frozen lockfiles.
  
  - Version stamping through `pnpm version-packages`.
  
  - Publishing to npm and container registries.
  
  - Version token stamping integrated with build pipelines to embed package versions in release artifacts [`.github/workflows/release.yml:20-167`()], [package.json:11-33]().

- To ensure that released versions maintain registry consistency and do not reference unpublished package versions, the `materialize-registry-release-requirements.mjs` script verifies registry requirements prior to publishing [scripts/materialize-registry-release-requirements.mjs:1-67]().

This process guarantees transparent semver progression, changelog accuracy, and seamless publication of packages and container images.

For an in-depth explanation, see [Release & Versioning](#8.3).

---

### Containerization & Deployment

Eve supports flexible deployment models optimized for both Vercel's serverless infrastructure and self-hosted container environments:

- A centralized `Dockerfile` in `packages/eve` builds the sandbox base image for Eve agents. It ensures a stable, reproducible runtime environment standardized across deployments [packages/eve/Dockerfile:1-43](), [.github/workflows/container.yml:80-183]().

- The Docker build process leverages Buildx for multi-platform builds and uses layer caching to speed up rebuilds. Artifacts are pushed to both the GitHub Container Registry (GHCR) and Vercel Container Registry (VCR) with OIDC authentication for secure automated builds [`.github/workflows/release.yml:50-160`()].

- The `.dockerignore` and `.vercelignore` files optimize container and production deploy size by excluding unnecessary source files.

- A typical deployment workflow involves building Eve artifacts using `eve build` (which invokes `.output` directory production bundles), deploying containers to registries, and running fixture tests in Vercel preview deployments through `vc deploy --prebuilt` commands in the CI pipeline [`.github/workflows/e2e-vercel.yml:138-162`()].

The diagram below describes the relationship between build tools, generated artifacts, and deployment targets:

```mermaid
graph LR
  subgraph "Build Phase"
    EveBuild["eve build"]
    DockerBuild["docker buildx build (packages/eve/Dockerfile)"]
    ChangesetPublish["changeset publish"]
  end

  subgraph "Artifacts"
    ContainerImage["VCR / GHCR Docker Image"]
    NitroDist[".output / dist bundles"]
    NpmPackages["npm Packages (eve, extensions)"]
  end

  subgraph "Deployment & Consumption"
    VercelDeploy["Vercel Project/Preview Deployments"]
    Sandbox["Eve Sandbox Container Runtime"]
    UserInit["User-facing: `npx eve init` & apps"]
  end

  DockerBuild --> ContainerImage
  EveBuild --> NitroDist
  ChangesetPublish --> NpmPackages
  ContainerImage --> Sandbox
  NitroDist --> VercelDeploy
  NpmPackages --> UserInit
```

This architecture enables robust deployments ranging from local Docker-based hosting to fully managed Vercel serverless environments.

For deployment guidelines and image optimization strategies, see [Containerization & Self-Hosting](#8.4).

---

## Summary

The Eve framework’s infrastructure and CI/CD systems provide a comprehensive foundation for:

- Managing multiple packages and applications with strict dependency alignment and tooling consistency.

- Validating code correctness, documentation, bundle, and container sizes via specialized GitHub Actions workflows.

- Automating versioning, changelog generation, and publishing of npm packages and container images through Changesets and integrated workflows.

- Supporting both cloud-targeted (Vercel) and containerized self-hosting deployment options with clear artifact workflows.

Explore the linked child pages for detailed insights into each of these critical system areas:

- [Monorepo Tooling](#8.1)
- [CI Workflows](#8.2)
- [Release & Versioning](#8.3)
- [Containerization & Self-Hosting](#8.4)

---

**Sources:**  
- [package.json:1-51]()  
- [package.json:5-46]()  
- [.syncpackrc.json:1-94]()  
- [.github/workflows/ci.yml:1-171]()  
- [.github/workflows/e2e-local.yml:1-170]()  
- [.github/workflows/e2e-vercel.yml:1-162]()  
- [.github/workflows/release.yml:20-167]()  
- [.github/workflows/container.yml:80-183]()  
- [scripts/materialize-registry-release-requirements.mjs:1-67]()

---

