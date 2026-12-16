<!-- source: DeepWiki mcp.deepwiki.com · repo earthtojake/text-to-cad · page 15 CI/CD and Release Pipeline · fetched 2026-11-19 -->

# CI/CD and Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy-docs.yml](.github/workflows/deploy-docs.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [scripts/viewer/sync-cad-viewer-repo.sh](scripts/viewer/sync-cad-viewer-repo.sh)

</details>



This section provides an overview of the automation and branch strategy that governs the development and release of the text-to-cad harness. The system uses a dual-branch architecture (`develop` and `main`) to balance developer experience (using symlinks) with production reliability (using bundled, self-contained assets).

## Branch Architecture and Strategy

The repository operates on a strict branch separation policy to ensure that the "Natural Language Space" of coding agents can interact with a stable "Code Entity Space."

*   **`develop`**: The primary branch for active development. It uses a **development layout** where shared code in `packages/` is symlinked into various `skills/` and the `viewer/` to allow for immediate feedback during editing [CONTRIBUTING.md:128-135]().
*   **`main`**: The production-ready branch. It uses a **release layout** where all symlinks are replaced by physical copies of their targets via the bundling process [CONTRIBUTING.md:173-182](). This branch is publish-only and should never be pushed to directly [CONTRIBUTING.md:188-189]().
*   **`build-test`**: A rehearsal branch used by the `Release` workflow to validate production bundles before they are merged into `main` [.github/workflows/release.yml:25-32]().

### Development vs. Production Layouts

| Feature | Development (`develop`) | Production (`main`) |
| :--- | :--- | :--- |
| **Code Sharing** | Symlinks via `setup-symlinks.sh` | Physical copies via `bundle.sh` |
| **Viewer** | Source-mapped Vite dev server | Minified assets in `viewer/dist` |
| **Validation** | `setup-symlinks.sh --check` | `check-builds.sh` |
| **Dependencies** | `requirements-dev.txt` | Skill-local `requirements.txt` |

**Sources:** [CONTRIBUTING.md:17-30](), [CONTRIBUTING.md:153-156](), [CONTRIBUTING.md:186-189]()

## GitHub Actions Workflows

The automation suite is divided into three primary functional areas: testing, release orchestration, and documentation deployment.

### Workflow Orchestration

```mermaid
graph TD
    subgraph "CI Pipeline (test.yml)"
        A["Push to develop"] --> B["check-version.sh"]
        B --> B1["setup-symlinks.sh --check"]
        B1 --> B2["scripts/test/test.sh"]
    end

    subgraph "Release Pipeline (release.yml)"
        C["workflow_dispatch"] --> D["bump-version.sh"]
        D --> E["sync-version.mjs"]
        E --> F["Release PR to develop"]
        F -- "Auto-merge" --> G["Publish Job"]
        G --> H["bundle.sh --clean"]
        H --> I["Production Release (main)"]
    end
```
**Sources:** [.github/workflows/release.yml:4-52](), [.github/workflows/release.yml:126-130](), [CONTRIBUTING.md:153-156]()

### Workflow Definitions

*   **Release (`release.yml`)**: A unified workflow that handles both release preparation and publishing. It manages version bumping (via `bump-version.sh`), metadata synchronization (via `sync-version.mjs`), and the final production bundling [.github/workflows/release.yml:110-140]().
*   **Deploy Docs (`deploy-docs.yml`)**: Deploys the Next.js documentation site to Vercel. Crucially, this must run from a **source ref** (like `develop` or a release source commit) because the `main` branch drops the `docs/` and `packages/` directories required for the build [.github/workflows/deploy-docs.yml:3-13]().
*   **Sync CAD Viewer**: While not a GitHub Action, `sync-cad-viewer-repo.sh` is used to mirror the `viewer/` source into the standalone `cad-viewer` repository, dereferencing symlinks into real directories [scripts/viewer/sync-cad-viewer-repo.sh:4-15]().

**Sources:** [.github/workflows/release.yml:1-60](), [.github/workflows/deploy-docs.yml:51-63]()

## Release Lifecycle and Gates

The release process is protected by several "gates" to prevent broken builds from reaching `main`.

1.  **Version Gate**: `check-version.sh` ensures that the version in `VERSION` has been incremented relative to both the `main` branch and the latest Git tag [.github/workflows/release.yml:141-155]().
2.  **Symlink Gate**: `setup-symlinks.sh --check` ensures that the development branch maintains its expected symlink structure and hasn't drifted into a "bundled" state [.github/workflows/release.yml:157-158]().
3.  **Publish Source Gate**: The `Publish` job within `release.yml` performs a "generated merge commit" to `main`. It ensures the production bundle is committed while preserving the source history from `develop` as a parent commit [.github/workflows/release.yml:235-248]().

For a detailed walkthrough of the release steps, see **[Release Workflow: develop → main](#15.1)**.

**Sources:** [.github/workflows/release.yml:141-158](), [scripts/viewer/sync-cad-viewer-repo.sh:229-232]()

## Bundling and Vercel Deployment

The bundling process transforms the modular development environment into a set of self-contained skills and a static viewer.

### The Bundling Pipeline

```mermaid
graph LR
    subgraph "Source Space (develop)"
        P["packages/*"]
        V["viewer/"]
        S["skills/*"]
    end

    subgraph "Bundling (bundle.sh --clean)"
        B1["Dereference Symlinks"]
        B2["Copy Package Sources"]
        B3["Vite Production Build"]
    end

    subgraph "Production Space (main)"
        S_PROD["skills/ (Self-Contained)"]
        V_DIST["skills/cad-viewer/scripts/viewer/dist"]
    end

    P -- "Copy to Skill" --> S_PROD
    S -- "Physical Copy" --> S_PROD
    V -- "Build & Copy" --> V_DIST
```
**Sources:** [CONTRIBUTING.md:123-140](), [scripts/viewer/sync-cad-viewer-repo.sh:229-236]()

### Vercel Configuration
The repository includes configuration for deploying the documentation and the CAD Viewer to Vercel. 
*   **Docs**: The documentation site is deployed using the Vercel CLI via `deploy-vercel-app.sh`, targeting a specific `VERCEL_DOCS_PROJECT_ID` [.github/workflows/deploy-docs.yml:73-89]().
*   **Viewer**: The viewer's Vercel deployment handles asset hosting and is referenced in the release process for publishing the production runtime.

For technical details on the symlink-to-physical-copy transformation and the isolation rules, see **[Bundling, Symlinks, and Skill Isolation](#15.2)**.

**Sources:** [.github/workflows/deploy-docs.yml:85-88](), [scripts/viewer/sync-cad-viewer-repo.sh:4-15]()

---

