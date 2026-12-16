<!-- source: DeepWiki mcp.deepwiki.com · repo liustack/modlens · page 9 Development & Release · fetched 2026-11-13 -->

# Development & Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [docs/commit.md](docs/commit.md)
- [docs/research-gemini-claude-skills.md](docs/research-gemini-claude-skills.md)
- [docs/testing.md](docs/testing.md)
- [package.json](package.json)
- [vite.config.ts](vite.config.ts)

</details>



This page provides a high-level overview of the ModLens development lifecycle, from local environment setup and testing conventions to the automated release pipeline. ModLens is maintained as a high-integrity, single-maintainer project with strict enforcement of code quality and version synchronization.

## Development Philosophy

ModLens follows a strict ownership model. As a matter of policy, the project does not accept external pull requests to ensure every line remains author-owned and vetted [CONTRIBUTING.md:3-5](). Developers working on forks are encouraged to follow the established conventions for consistency.

### Core Workflow
The development workflow is driven by `pnpm` scripts defined in the root configuration [package.json:9-21]().

| Task | Command | Description |
| :--- | :--- | :--- |
| **Install** | `pnpm install` | Installs dependencies including Vite, Biome, and Vitest [package.json:60-67](). |
| **Lint** | `pnpm lint` | Runs Biome check on `src` and `scripts` [package.json:15](). |
| **Format** | `pnpm format` | Applies Biome formatting rules (4-space indentation) [package.json:16](), [CONTRIBUTING.md:56-56](). |
| **Build** | `pnpm build` | Invokes Vite to produce the `dist/main.js` bundle [package.json:11](). |
| **Test** | `pnpm test` | Executes the Vitest suite [package.json:13](). |
| **Release** | `pnpm release` | Orchestrates version stamping and changelog extraction [package.json:18](). |

**Sources:** [package.json:9-21](), [CONTRIBUTING.md:25-31](), [CONTRIBUTING.md:56-56]()

## Build System & Testing

The build system is centered around **Vite**, configured to bundle the entire TypeScript source into a single ESM library for Node.js [vite.config.ts:10-15](). Testing is performed using **Vitest**, emphasizing co-location and isolation.

### Build Pipeline
The build process targets `node18` and externalizes all Node.js built-ins and primary dependencies like `commander` to ensure the final bundle remains lean and avoids silent bundling errors [vite.config.ts:16-25]().

### Testing Conventions
*   **Co-location**: Test files (`*.test.ts`) live directly alongside the modules they verify [docs/testing.md:13-13]().
*   **Network Isolation**: Unit tests are strictly offline; `fetch` must be stubbed via `vi.stubGlobal` [docs/testing.md:25-25]().
*   **Environment Mocking**: Tests often fake `$HOME` or use `fs.mkdtempSync` to test file-system operations without polluting the developer's environment [CONTRIBUTING.md:41-43]().

For details on the build configuration, linting rules, and testing patterns, see **[Build System & Testing](#9.1)**.

**Sources:** [vite.config.ts:10-25](), [docs/testing.md:13-29](), [CONTRIBUTING.md:37-45]()

## Release Pipeline & Version Stamping

ModLens uses a semi-automated release process to ensure that version numbers are synchronized across the CLI, the launcher scripts, and the documentation provided to AI agents.

### Release Orchestration
The `scripts/release.mjs` script serves as the primary coordinator [package.json:18](). It performs the following critical tasks:
1.  **Version Synchronization**: Stamping the new version into `run.sh`, `run.ps1`, `runtime.md`, and `SKILL.md`.
2.  **Changelog Management**: Extracting the latest entries from `CHANGELOG.md` for GitHub Release notes.
3.  **Validation**: Running `stamp.test.mjs` to ensure no files were missed during the update.

### CI/CD Integration
The project utilizes GitHub Actions for automated publishing to npm. This pipeline leverages OIDC trusted publishing and generates npm provenance for supply chain security.

For details on the release script logic and CI/CD workflows, see **[Release Pipeline & Version Stamping](#9.2)**.

**Sources:** [package.json:18-20](), [package.json:28-28]()

## System Integration Maps

### Development to Artifact Mapping
This diagram shows how source entities map to the final distributed assets.

```mermaid
graph TD
    subgraph "Source Space"
        src_main["src/main.ts (Entry)"]
        src_logic["src/*.ts (Logic)"]
        src_test["src/*.test.ts (Vitest)"]
    end

    subgraph "Build System (Vite)"
        vite_config["vite.config.ts"]
        vite_build["vite build"]
    end

    subgraph "Distribution Space"
        dist_bin["dist/main.js (CLI Bin)"]
        skill_md["skills/modlens/SKILL.md"]
        launchers["run.sh / run.ps1"]
    end

    src_main --> vite_build
    src_logic --> vite_build
    vite_config --> vite_build
    vite_build --> dist_bin
    src_test -. "Excluded by build" .-> dist_bin
```
**Sources:** [package.json:7-11](), [vite.config.ts:10-29](), [docs/testing.md:13-13]()

### Release Stamping Workflow
This diagram illustrates how `release.mjs` synchronizes the version across the codebase.

```mermaid
graph TD
    subgraph "Natural Language / Metadata"
        pkg_json["package.json (Version Source)"]
        changelog["CHANGELOG.md"]
    end

    subgraph "Orchestrator"
        release_script["scripts/release.mjs"]
    end

    subgraph "Target Code Entities"
        launcher_sh["skills/modlens/scripts/run.sh"]
        launcher_ps1["skills/modlens/scripts/run.ps1"]
        skill_doc["skills/modlens/SKILL.md"]
        app_version["__APP_VERSION__ (Vite Define)"]
    end

    pkg_json -- "Reads Version" --> release_script
    changelog -- "Extracts Notes" --> release_script
    release_script -- "stampLaunchers()" --> launcher_sh
    release_script -- "stampLaunchers()" --> launcher_ps1
    release_script -- "Updates Frontmatter" --> skill_doc
    pkg_json -- "vite.config.ts define" --> app_version
```
**Sources:** [package.json:3-3](), [vite.config.ts:7-9](), [package.json:18-18]()

---

