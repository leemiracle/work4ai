<!-- source: DeepWiki mcp.deepwiki.com · repo yc-software/qm · page 13 CI/CD & Release Pipeline · fetched 2026-11-13 -->

# CI/CD & Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cicd.yml](.github/workflows/cicd.yml)
- [.github/workflows/publish-cli.yml](.github/workflows/publish-cli.yml)
- [.github/workflows/release-package.yml](.github/workflows/release-package.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [AGENTS.md](AGENTS.md)
- [cli/README.md](cli/README.md)
- [deploy/helm/Chart.yaml](deploy/helm/Chart.yaml)
- [deploy/helm/templates/deployment.yaml](deploy/helm/templates/deployment.yaml)
- [deploy/helm/templates/secret.yaml](deploy/helm/templates/secret.yaml)
- [deploy/helm/values.yaml](deploy/helm/values.yaml)
- [eslint.config.mjs](eslint.config.mjs)
- [plugins/web-ui/src/files.ts](plugins/web-ui/src/files.ts)
- [plugins/web-ui/src/memory.ts](plugins/web-ui/src/memory.ts)
- [scripts/deploy-helm.sh](scripts/deploy-helm.sh)
- [src/sandbox/porter-client.ts](src/sandbox/porter-client.ts)
- [test/e2e/memorable-cli.e2e.test.ts](test/e2e/memorable-cli.e2e.test.ts)
- [test/release-workflows.test.ts](test/release-workflows.test.ts)

</details>



The QM repository utilizes GitHub Actions to automate testing, linting, typechecking, and the multi-stage release process. The pipeline ensures that the core runtime, CLI, and various plugins maintain high quality and that releases are cryptographically signed and correctly pinned.

## Pipeline Overview

The CI/CD infrastructure is divided into primary workflows:

1.  **CI/CD (`cicd.yml`)**: Triggered on every push and pull request. It executes the test suite (sharded for performance), typechecks the entire monorepo, lints, and validates the CLI contract [.github/workflows/cicd.yml:1-150]().
2.  **Release Package (`release-package.yml`)**: A reusable workflow that builds and signs Docker images for all QM services (core, web-ui, admin, portal, auth, egress-proxy, and sandbox-base) using `cosign` [.github/workflows/release-package.yml:1-35]().
3.  **Release (`release.yml`)**: The top-level orchestrator for cutting a new release. It coordinates preflight tag validation, image building, CLI publishing to npm with pinned digests, and creating the GitHub Release with resolved digests attached [.github/workflows/release.yml:1-101]().
4.  **Publish CLI (`publish-cli.yml`)**: Publishes the `@yc-software/qm` package to npm with provenance, pinning exact image digests in `cli/manifest.json` [.github/workflows/publish-cli.yml:1-110]().

Sources: [.github/workflows/cicd.yml:1-150](), [.github/workflows/release-package.yml:1-35](), [.github/workflows/release.yml:1-101](), [.github/workflows/publish-cli.yml:1-110]()

### Continuous Integration Flow

The `cicd.yml` workflow enforces strict quality gates:
*   **Sharded Core Tests**: Core tests are split into 5 shards to reduce execution time [.github/workflows/cicd.yml:29-52]().
*   **Postgres Tests**: A dedicated job runs integration tests against a real Postgres 16 instance to verify durability, cross-process locking, and memorable CLI e2e [.github/workflows/cicd.yml:150-191]().
*   **Linting & Knip**: Runs formatting checks, full-repo linting, Oxlint, and dead code analysis with knip [.github/workflows/cicd.yml:125-149]().
*   **Co-author Trailers Gate**: Rejects AI coauthor trailers and noreply addresses on pull requests [.github/workflows/cicd.yml:92-124]().

Sources: [.github/workflows/cicd.yml:29-191]()

### Release & Signing Architecture

QM releases prioritize provenance. Images are signed using OpenID Connect (OIDC) identities via GitHub Actions [.github/workflows/release-package.yml:56-62]().

Release Pipeline Flow
```mermaid
graph TD
    subgraph "GitHub Actions"
        A["release.yml"] --> B["preflight job"]
        B --> C["release-package.yml (images)"]
        C --> D["Build Docker Images & Cosign Sign OIDC"]
        D --> E["publish-cli.yml (cli)"]
        E --> F["Pin Digests in cli/manifest.json"]
        F --> G["NPM Publish @yc-software/qm (Provenance)"]
        G --> H["Create GitHub Release & Tag"]
    end
    
    subgraph "Registry Space"
        D -.-> GHCR["ghcr.io/yc-software/qm/*"]
        G -.-> NPM["npmjs.com/package/@yc-software/qm"]
    end
```
Sources: [.github/workflows/release.yml:11-101](), [.github/workflows/release-package.yml:36-69](), [.github/workflows/publish-cli.yml:31-107]()

## The CLI Publish Process

The `publish-cli.yml` workflow creates the `@yc-software/qm` npm package [.github/workflows/publish-cli.yml:32-107](). A critical step is pinning image digests: the CLI checks out and populates `cli/manifest.json` with the exact SHA256 digests of the Docker images built during the release [.github/workflows/publish-cli.yml:53-84](). This ensures that when a user installs the CLI and runs deployment commands, they reference the exact verified images.

Sources: [.github/workflows/publish-cli.yml:32-107](), [cli/README.md:21-29]()

## Test Infrastructure

The testing strategy encompasses unit tests, sharded core tests, Postgres integration tests, packaged-artifact tests, and end-to-end flows.

For details, see [Test Infrastructure](#13.1).

Sources: [.github/workflows/cicd.yml:1-191](), [test/release-workflows.test.ts:1-143]()

## Operational Scripts & Maintenance Jobs

The `scripts/` directory and operational tooling support local development, Helm chart packaging, database indexing, and smoke testing.

For details, see [Operational Scripts & Maintenance Jobs](#13.2).

Sources: [scripts/deploy-helm.sh:1-47](), [deploy/helm/values.yaml:1-153]()

---

