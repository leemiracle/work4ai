<!-- source: DeepWiki mcp.deepwiki.com · repo nexmoe/VidBee · page 10 Contributing to VidBee · fetched 2026-11-17 -->

# Contributing to VidBee

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/release-skills/SKILL.md](.agents/skills/release-skills/SKILL.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page provides an overview of how to contribute to the VidBee project, covering setup requirements, development workflows, code quality standards, and the pull request process. Whether you're fixing a bug, adding a feature, improving documentation, or translating the interface, these guidelines ensure contributions remain maintainable and easy to review.

For detailed code style rules, commit conventions, and development best practices, see [Contribution Guidelines](#10.1). For information on reporting bugs and requesting features, see [Issue Reporting](#10.2).

## Prerequisites and Environment Setup

VidBee requires Node.js 18 or higher and pnpm 8 or higher. The monorepo uses pnpm workspaces to manage dependencies across five applications (`apps/desktop`, `apps/web`, `apps/api`, `apps/docs`, `apps/extension`) and three shared packages (`packages/downloader-core`, `packages/ui`, `packages/i18n`).

### Environment Setup Flow

```mermaid
graph TB
    START["Start: Fresh Clone"]
    
    PREREQ_CHECK["Verify Prerequisites<br/>Node.js 18+<br/>pnpm 8+"]
    
    INSTALL["pnpm install<br/>(Root workspace)"]
    
    SETUP_BIN["Setup Development Binaries<br/>pnpm run setup-dev-binaries"]
    
    subgraph "Binary Downloads"
        YTDLP_DL["Download yt-dlp<br/>Platform-specific binary"]
        FFMPEG_DL["Download ffmpeg/ffprobe<br/>Platform-specific binaries"]
    end
    
    BIN_CHECK["Verify Binaries<br/>apps/desktop/resources/"]
    
    DEV_READY["Ready for Development<br/>pnpm dev"]
    
    START --> PREREQ_CHECK
    PREREQ_CHECK --> INSTALL
    INSTALL --> SETUP_BIN
    SETUP_BIN --> YTDLP_DL
    SETUP_BIN --> FFMPEG_DL
    YTDLP_DL --> BIN_CHECK
    FFMPEG_DL --> BIN_CHECK
    BIN_CHECK --> DEV_READY
```

**Sources:** [CONTRIBUTING.md:5-8](), [scripts/setup-dev-binaries.js]()

The `pnpm install` command installs all workspace dependencies using pnpm's content-addressable storage for deduplication. The `setup-dev-binaries` script downloads platform-specific binaries of `yt-dlp`, `ffmpeg`, and `ffprobe` into `apps/desktop/resources/ffmpeg/`, creating universal macOS binaries using `lipo` when run on macOS.

**Sources:** [CONTRIBUTING.md:15-17](), [scripts/setup-dev-binaries.js:1-200]()

## Contribution Types

VidBee accepts multiple contribution types, each with specific workflows:

| Contribution Type | Primary Files | Validation Process |
|-------------------|---------------|-------------------|
| **Code** | `apps/`, `packages/` | Biome linting, TypeScript type checking, CI build |
| **Documentation** | `README.md`, `CONTRIBUTING.md`, `apps/docs/` | Spelling, link validation |
| **Translations** | `apps/desktop/src/renderer/src/locales/en.json` | i18next key validation |
| **Issues** | GitHub Issues | Template compliance |
| **Features** | All areas | Design discussion, implementation, tests |

**Sources:** [CONTRIBUTING.md:30-79]()

### Translation Workflow

The internationalization system uses i18next with separate namespace files for each language. Contributors should only edit the English locale file at [apps/desktop/src/renderer/src/locales/en.json](). Maintainers handle translations to other locales (Simplified Chinese at `zh-CN.json`, etc.) to ensure consistency.

**Sources:** [CONTRIBUTING.md:47-50]()

Translation keys follow a hierarchical structure with dot notation (e.g., `"home.title"`, `"settings.general.theme"`). When adding new UI text, add the key to `en.json` and use the `useTranslation` hook in React components:

```typescript
const { t } = useTranslation();
return <h1>{t('home.title')}</h1>;
```

**Sources:** [CONTRIBUTING.md:47-50]()

## Development Workflow

The monorepo provides workspace-level scripts that delegate to application-specific commands. The primary development command is `pnpm dev`, which starts the desktop application with hot module replacement enabled.

### Development Command Graph

```mermaid
graph TB
    ROOT_DEV["pnpm dev<br/>(Root workspace)"]
    
    DESKTOP_DEV["pnpm --filter desktop dev<br/>apps/desktop"]
    
    subgraph "Electron Processes"
        VITE_MAIN["electron-vite dev<br/>Main Process Build"]
        VITE_RENDERER["electron-vite dev<br/>Renderer Process Build + HMR"]
        ELECTRON_RUN["Electron Launch<br/>with --inspect=5858"]
    end
    
    WEB_DEV["pnpm --filter web dev<br/>TanStack Start Dev Server<br/>Port 3000"]
    
    API_DEV["pnpm --filter api dev<br/>Fastify Dev Server<br/>Port 3100"]
    
    ROOT_DEV --> DESKTOP_DEV
    DESKTOP_DEV --> VITE_MAIN
    DESKTOP_DEV --> VITE_RENDERER
    VITE_MAIN --> ELECTRON_RUN
    VITE_RENDERER --> ELECTRON_RUN
    
    ROOT_DEV -.-> WEB_DEV
    ROOT_DEV -.-> API_DEV
```

**Sources:** [CONTRIBUTING.md:15-18](), [apps/desktop/package.json:scripts]()

For multi-app development, run each application in separate terminals:

```bash
# Terminal 1: API server
pnpm --filter api dev

# Terminal 2: Web client
pnpm --filter web dev

# Terminal 3: Desktop app
pnpm --filter desktop dev
```

The web client at `apps/web` connects to the API server via oRPC at `http://localhost:3100`. Environment variables in `.env.local` can override the default API URL using `VITE_API_URL`.

**Sources:** [apps/web/package.json](), [apps/api/package.json]()

### Build Commands

| Command | Purpose | Output |
|---------|---------|--------|
| `pnpm run typecheck` | Type-check main and renderer processes | Console errors only |
| `pnpm build` | Type-check + production bundles | `apps/desktop/dist/` |
| `pnpm build:win` | Windows distributable | `.exe`, `.zip` |
| `pnpm build:mac` | macOS distributable | `.dmg` (code signed if certs available) |
| `pnpm build:linux` | Linux distributables | `.AppImage`, `.deb`, `.rpm`, `.snap` |
| `pnpm build:unpack` | Unpacked directories | `apps/desktop/dist/win-unpacked/`, etc. |

**Sources:** [CONTRIBUTING.md:20-28]()

The `build:unpack` command is useful for inspecting the bundled application structure without creating installers. External binaries (`yt-dlp`, `ffmpeg`, `ffprobe`) must exist in `apps/desktop/resources/ffmpeg/` before packaging, or the build will fail.

**Sources:** [CONTRIBUTING.md:57-61]()

## Code Quality Standards

VidBee enforces code quality through three layers: Biome for formatting/linting, TypeScript for type safety, and GitHub Actions for CI validation.

### Quality Toolchain

```mermaid
graph LR
    DEV["Developer Writes Code"]
    
    PRECOMMIT["Pre-commit Hook<br/>Husky"]
    
    BIOME["Biome Check<br/>pnpm run check"]
    
    subgraph "Biome Tasks"
        FORMAT["Format Code<br/>biome format --write"]
        LINT["Lint Code<br/>biome lint --write"]
    end
    
    TS_CHECK["TypeScript Type Check<br/>pnpm run typecheck"]
    
    COMMIT["git commit"]
    
    CI["GitHub Actions CI<br/>.github/workflows/ci.yml"]
    
    BUILD["Build Workflow<br/>.github/workflows/build.yml"]
    
    DEV --> PRECOMMIT
    PRECOMMIT --> BIOME
    BIOME --> FORMAT
    BIOME --> LINT
    FORMAT --> TS_CHECK
    LINT --> TS_CHECK
    TS_CHECK --> COMMIT
    COMMIT --> CI
    CI --> BUILD
```

**Sources:** [CONTRIBUTING.md:28](), [.github/workflows/ci.yml:1-12]()

### Biome Configuration

The root `biome.json` configures formatting and linting rules for all workspace packages. Before committing, run `pnpm run check` to format and auto-fix linting issues:

```bash
pnpm run check
```

This command executes `biome check --write .`, which:
1. Formats all TypeScript, JavaScript, JSON, and CSS files
2. Applies safe auto-fixes for linting violations
3. Reports remaining violations that require manual fixes

**Sources:** [CONTRIBUTING.md:28](), [biome.json]()

### TypeScript Type Checking

The `typecheck` script validates type safety across the desktop application's main and renderer processes:

```bash
pnpm run typecheck
```

This delegates to `pnpm --filter desktop typecheck`, which runs `vue-tsc --noEmit` for both processes. Type errors must be resolved before submitting pull requests, as the CI workflow fails on type check errors.

**Sources:** [CONTRIBUTING.md:24](), [apps/desktop/package.json:scripts.typecheck]()

## Pull Request Process

Pull requests trigger the CI workflow at [.github/workflows/ci.yml:1-12](), which delegates to the reusable build workflow at [.github/workflows/build.yml](). The build workflow uses a matrix strategy to validate builds on Windows, macOS, and Linux in parallel.

### Pull Request Lifecycle

```mermaid
graph TB
    FORK["Fork Repository<br/>github.com/nexmoe/VidBee"]
    
    CLONE["Clone Fork<br/>git clone"]
    
    BRANCH["Create Feature Branch<br/>git checkout -b fix/issue-123"]
    
    DEVELOP["Make Changes<br/>Code, tests, docs"]
    
    CHECK["Run Quality Checks<br/>pnpm run check<br/>pnpm run typecheck"]
    
    COMMIT["Commit Changes<br/>Conventional Commits Format"]
    
    PUSH["Push to Fork<br/>git push origin fix/issue-123"]
    
    PR["Open Pull Request<br/>to main branch"]
    
    subgraph "GitHub Actions CI"
        CI_TRIGGER["ci.yml Triggered<br/>pull_request event"]
        BUILD_WF["build.yml Workflow<br/>Reusable"]
        
        subgraph "Matrix Jobs"
            BUILD_WIN["windows-latest<br/>Build + Artifact"]
            BUILD_MAC["macos-latest<br/>Build + Artifact"]
            BUILD_LINUX["ubuntu-latest<br/>Build + Artifact"]
        end
        
        ARTIFACT_UP["Upload Artifacts<br/>dist-windows, dist-macos, dist-linux"]
    end
    
    REVIEW["Code Review<br/>Maintainer Feedback"]
    
    MERGE["Merge to main<br/>Squash or Rebase"]
    
    FORK --> CLONE
    CLONE --> BRANCH
    BRANCH --> DEVELOP
    DEVELOP --> CHECK
    CHECK --> COMMIT
    COMMIT --> PUSH
    PUSH --> PR
    
    PR --> CI_TRIGGER
    CI_TRIGGER --> BUILD_WF
    BUILD_WF --> BUILD_WIN
    BUILD_WF --> BUILD_MAC
    BUILD_WF --> BUILD_LINUX
    
    BUILD_WIN --> ARTIFACT_UP
    BUILD_MAC --> ARTIFACT_UP
    BUILD_LINUX --> ARTIFACT_UP
    
    ARTIFACT_UP --> REVIEW
    REVIEW --> MERGE
```

**Sources:** [.github/workflows/ci.yml:1-12](), [.github/workflows/build.yml]()

### Commit Message Format

VidBee uses conventional commit format for all commits. The format is:

```
<type>(<scope>): <description>

[optional body]

[optional footer]
```

Common types:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `refactor`: Code refactoring
- `perf`: Performance improvements
- `test`: Test additions/changes
- `chore`: Maintenance tasks (dependency updates, build config)
- `style`: Formatting changes (not CSS)

**Sources:** [.agents/skills/release-skills/SKILL.md:82-93]()

Example commits:

```
feat(desktop): add playlist batch download support

fix(api): resolve memory leak in SSE connection handling

docs: update architecture diagrams in CONTRIBUTING.md

refactor(downloader-core): extract task queue logic to separate class
```

Breaking changes must include `BREAKING CHANGE:` in the commit body or footer, or start the subject with `BREAKING CHANGE:`.

**Sources:** [.agents/skills/release-skills/SKILL.md:95-99]()

### Pull Request Description

Pull requests should include:

1. **Motivation**: Explain why the change is needed (reference issue if applicable)
2. **Implementation**: Describe the approach taken
3. **User-facing changes**: List any UI changes, new features, or breaking changes
4. **Testing**: Describe how the change was tested
5. **Follow-up work**: Note any out-of-scope items for future PRs

**Sources:** [CONTRIBUTING.md:73-76]()

Pull requests that modify UI text must only update [apps/desktop/src/renderer/src/locales/en.json](). Maintainers handle translation to other locales.

**Sources:** [CONTRIBUTING.md:47-50]()

## Release Process

VidBee uses an automated release workflow powered by the `release-skills` agent skill. The workflow supports semantic versioning with multi-language changelog generation.

### Release Workflow Overview

```mermaid
graph TB
    ANALYZE["Analyze Commits Since Last Tag<br/>git log v{last}..HEAD"]
    
    CATEGORIZE["Categorize by Conventional Commit Type<br/>feat, fix, docs, refactor, perf"]
    
    DETECT_BREAKING["Detect Breaking Changes<br/>BREAKING CHANGE: in message"]
    
    VERSION_BUMP["Determine Version Bump<br/>Breaking → Major<br/>feat → Minor<br/>Otherwise → Patch"]
    
    CHANGELOG_GEN["Generate Multi-language Changelogs<br/>CHANGELOG.md (en)<br/>CHANGELOG.zh.md (zh)"]
    
    VERSION_UPDATE["Update Version Files<br/>package.json, apps/*/package.json"]
    
    COMMIT_RELEASE["Commit Release<br/>chore: release v{version}"]
    
    TAG_CREATE["Create Git Tag<br/>git tag v{version}"]
    
    PUSH["Push to Origin<br/>git push origin main<br/>git push origin v{version}"]
    
    GH_ACTIONS["GitHub Actions Triggered<br/>.github/workflows/release.yml"]
    
    BUILD_MATRIX["Build Matrix<br/>Windows, macOS, Linux"]
    
    GH_RELEASE["Create GitHub Release<br/>Upload platform artifacts"]
    
    ANALYZE --> CATEGORIZE
    CATEGORIZE --> DETECT_BREAKING
    DETECT_BREAKING --> VERSION_BUMP
    VERSION_BUMP --> CHANGELOG_GEN
    CHANGELOG_GEN --> VERSION_UPDATE
    VERSION_UPDATE --> COMMIT_RELEASE
    COMMIT_RELEASE --> TAG_CREATE
    TAG_CREATE --> PUSH
    PUSH --> GH_ACTIONS
    GH_ACTIONS --> BUILD_MATRIX
    BUILD_MATRIX --> GH_RELEASE
```

**Sources:** [.agents/skills/release-skills/SKILL.md:1-463]()

The release process is typically executed by maintainers, but contributors can preview the changes using the `--dry-run` flag:

```bash
/release-skills --dry-run
```

This shows the proposed version bump, changelog entries, and commit messages without making any changes.

**Sources:** [.agents/skills/release-skills/SKILL.md:407-452]()

### Version Bump Rules

Version bumps follow semantic versioning:

| Condition | Bump Type | Example |
|-----------|-----------|---------|
| Commit contains `BREAKING CHANGE:` | Major | 1.2.3 → 2.0.0 |
| Commit type is `feat:` | Minor | 1.2.3 → 1.3.0 |
| Commit type is `fix:`, `perf:`, `refactor:` | Patch | 1.2.3 → 1.2.4 |
| Commit type is `docs:`, `test:`, `chore:` | Patch | 1.2.3 → 1.2.4 |

**Sources:** [.agents/skills/release-skills/SKILL.md:103-108]()

The automated release workflow updates version numbers in all `package.json` files across the monorepo, generates changelog entries in multiple languages, creates a release commit, tags it, and pushes to GitHub. The tag push triggers the release workflow at [.github/workflows/release.yml](), which builds platform-specific distributables and creates a GitHub Release with all artifacts.

**Sources:** [.agents/skills/release-skills/SKILL.md:318-356](), [.github/workflows/release.yml]()

## Additional Resources

For more detailed information on specific contribution aspects:

- **Code Style and Best Practices**: See [Contribution Guidelines](#10.1) for detailed code style rules, naming conventions, and architectural patterns
- **Bug Reports and Feature Requests**: See [Issue Reporting](#10.2) for information on using issue templates, providing logs, and describing reproducible steps
- **Development Setup**: See [Getting Started](#5.1) for initial environment setup and dependency installation
- **Technology Stack**: See [Technology Stack](#5.4) for a complete reference of all technologies, frameworks, and libraries used in VidBee

For questions not covered by documentation, open a GitHub Discussion or reach out in the project's community channels.

**Sources:** [CONTRIBUTING.md:1-79]()

---

