<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/playwright-mcp · page 7 Development and Contributing · fetched 2026-11-13 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [src/README.md](src/README.md)

</details>



This page provides a high-level guide for contributors to the Playwright MCP project, covering the development workflow, build processes, release procedures, and repository conventions. For detailed information on each topic, please refer to the linked child pages.

## Build, Release, and CI/CD Pipelines

The Playwright MCP project leverages a sophisticated set of build, release, and continuous integration/continuous deployment (CI/CD) pipelines to manage dependencies, ensure code quality, and publish artifacts. The core of this process involves syncing with the upstream Playwright monorepo, running automated tests, and publishing to various registries.

The `roll.js` script is central to keeping the `@playwright/mcp` package synchronized with the `playwright-core` alpha from the Playwright monorepo [CLAUDE.md:3-4, 54-56](). This script updates the `playwright`, `playwright-core`, and `@playwright/test` dependencies, refreshes `config.d.ts`, and regenerates the `README.md` [CLAUDE.md:54-56]().

CI/CD workflows are defined in the `.github/workflows/` directory. These include `ci.yml` for linting and testing, `publish.yml` for canary and release npm publications, and `release.yml` for orchestrating the release process [CLAUDE.md:70-73](). Azure Pipelines are used for ESRP signing, and Docker images are built and published via `Dockerfile`, `utils/docker/build.sh`, `publish_docker.sh`, and `.azure-pipelines/publish-docker.yml`.

For details, see [Build, Release, and CI/CD Pipelines](#7.1).

## Documentation Maintenance

Maintaining accurate and up-to-date documentation is crucial for the Playwright MCP project. A key aspect of this is the automated generation of tool definitions within the `README.md` file.

The `update-readme.js` script is responsible for reading tool definitions directly from `playwright-core`'s `coreBundle` and regenerating relevant sections of the `README.md` [CLAUDE.md:5-6](). This ensures that the documented tools always reflect the current state of the codebase. A `lint` script and a `git-diff` check are in place to enforce this regeneration, failing CI if the `README.md` is not up-to-date after changes [CLAUDE.md:5-6]().

For details, see [Documentation Maintenance](#7.2).

## Project Structure and Conventions

Understanding the project's structure and adhering to its conventions is essential for effective contribution. The Playwright MCP repository acts as a thin wrapper around the core Playwright functionality, which resides in the main Playwright monorepo.

The repository layout is designed to be minimal, with `src/README.md` explicitly pointing to the Playwright monorepo's `packages/playwright-core/src/tools/mcp` directory as the source of truth for the core MCP implementation [src/README.md:1-3](). Key files like `CLAUDE.md` provide agent instructions and development guidelines [CLAUDE.md:1-75](), while `CONTRIBUTING.md` outlines general contribution policies, including licensing, `.gitignore`/`.npmignore` conventions, and the use of devcontainers [CONTRIBUTING.md:1-148](). Semantic commit messages are enforced, following the `label(scope): description` format [CLAUDE.md:23-24]().

For details, see [Project Structure and Conventions](#7.3).

## Issue Triage and Release Automation Skills

The Playwright MCP project utilizes automated tooling and AI-driven skills to streamline issue triage and release automation. These systems help maintainers manage the project efficiently and ensure timely releases.

Automated maintenance tooling is primarily driven by GitHub Actions workflows located in `.github/workflows/`. Specifically, `triage.yml` and `revision.yml` are used for issue and pull request management [CLAUDE.md:66-71](). The `setup-triage-runner` is a composite action that supports these workflows. Furthermore, Claude skills, defined in `.claude/skills/release.md` and `playwright-triage/SKILL.md`, are employed to automate tasks such as generating release notes and assisting with triage [CLAUDE.md:63-64, 72-73](). These bots respond to specific GitHub labels like `needs-triage`, `needs-revision`, `needs-roll`, and `needs-release` to trigger their respective actions [CLAUDE.md:66-73]().

For details, see [Issue Triage and Release Automation Skills](#7.4).

---

