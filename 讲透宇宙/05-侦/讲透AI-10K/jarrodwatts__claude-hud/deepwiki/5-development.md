<!-- source: DeepWiki mcp.deepwiki.com · repo jarrodwatts/claude-hud · page 5 Development · fetched 2026-11-19 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.github/workflows/build-dist.yml](.github/workflows/build-dist.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/claude.yml](.github/workflows/claude.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [RELEASING.md](RELEASING.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



This page provides an overview of the development practices, workflow, and standards for contributing to claude-hud. It covers the fork-to-merge developer workflow, build system architecture, testing requirements, version management, and governance policies.

For detailed development environment setup instructions, see [Development Setup](#5.1). For comprehensive testing documentation, see [Testing Strategy](#5.2). For CI/CD pipeline details, see [CI/CD Pipeline](#5.3). For specific contribution guidelines and PR requirements, see [Contributing and Releasing](#5.4). For security policies and community standards, see [Security and Governance](#5.5).

---

## Developer Workflow

The claude-hud development workflow follows a standard fork-and-pull-request model with a critical security constraint: **contributors only modify files in `src/`** — the `dist/` directory is automatically compiled by CI after merge. This separation prevents malicious code injection through pre-compiled artifacts in pull requests.

**Developer Workflow Diagram**

```mermaid
graph TB
    Fork["Fork Repository"]
    Clone["Clone Fork Locally"]
    Branch["Create Feature Branch"]
    
    subgraph "Local Development"
        ModifySrc["Modify src/ Files Only<br/>❌ Do not touch dist/"]
        RunTests["npm ci<br/>npm test<br/>npm run build"]
        Commit["git commit"]
    end
    
    subgraph "Pull Request"
        OpenPR["Open PR to main"]
        CITests["ci.yml Workflow<br/>Test on Node 18.x & 20.x"]
        CodeReview["Code Review<br/>Source-only changes"]
    end
    
    subgraph "Post-Merge Automation"
        MergeToMain["Merge to main"]
        BuildWorkflow["build-dist.yml Workflow<br/>npm run build<br/>git add dist/ --force<br/>git commit -m 'build: compile dist/ [auto]'"]
        DistCommit["dist/ Compiled & Committed"]
    end
    
    Fork --> Clone
    Clone --> Branch
    Branch --> ModifySrc
    ModifySrc --> RunTests
    RunTests --> Commit
    Commit --> OpenPR
    
    OpenPR --> CITests
    CITests --> CodeReview
    CodeReview --> MergeToMain
    
    MergeToMain --> BuildWorkflow
    BuildWorkflow --> DistCommit
```

**Sources:** [CONTRIBUTING.md:1-46](), [.github/workflows/ci.yml:1-24](), [.github/workflows/build-dist.yml:1-42]()

### Fork and Clone

Start by forking the repository on GitHub and cloning your fork locally:

```bash
git clone https://github.com/YOUR_USERNAME/claude-hud.git
cd claude-hud
```

### Create Feature Branch

Create a descriptive branch for your changes:

```bash
git checkout -b fix-context-calculation
```

### Local Development Loop

Install dependencies and verify the build using scripts defined in `package.json` [package.json:13-20]():

```bash
npm ci
npm run build
npm test
```

Modify only files in the `src/` directory. The `dist/` directory is excluded from PRs via [.github/workflows/ci.yml:7-8]() which ignores `dist/**` changes in the CI trigger.

### Testing Before Submission

Run the full test suite locally before opening a PR using the test scripts [package.json:16-17]():

```bash
npm test           # Run all tests
npm run test:coverage  # Generate coverage report using c8
```

See [Testing Strategy](#5.2) for details on test categories and fixtures.

### Pull Request Submission

Open a pull request with:
- Clear description of the problem and solution
- Test evidence or explanation why tests aren't needed
- Only `src/` file modifications (no `dist/` changes) [CONTRIBUTING.md:32-34]()

The CI workflow ([.github/workflows/ci.yml:1-24]()) tests your changes on Node.js 18.x and 20.x [.github/workflows/ci.yml:15]().

**Sources:** [CONTRIBUTING.md:1-46](), [.github/workflows/ci.yml:1-24](), [package.json:13-20]()

---

## Build and Compilation

The build system transforms TypeScript source code in `src/` into executable JavaScript in `dist/` as specified by the `main` entry point [package.json:6](). The compilation process is automated by CI to ensure build integrity.

**Build Pipeline Diagram**

```mermaid
graph LR
    subgraph "Source Code"
        srcIndex["src/index.ts<br/>Entry point"]
        srcConstants["src/constants.ts<br/>System constants"]
    end
    
    subgraph "Build Configuration"
        tsconfig["tsconfig.json<br/>Compiler options"]
        packageJson["package.json<br/>Build scripts"]
    end
    
    subgraph "Build Process"
        tsc["tsc<br/>TypeScript Compiler"]
    end
    
    subgraph "Output Artifacts"
        distIndex["dist/index.js<br/>Executable"]
    end
    
    srcIndex --> tsc
    srcConstants --> tsc
    
    tsconfig --> tsc
    packageJson --> tsc
    
    tsc --> distIndex
```

**Sources:** [CONTRIBUTING.md:32-39](), [.github/workflows/build-dist.yml:29-42](), [package.json:6-15]()

### Build Command

The `npm run build` command executes the TypeScript compiler [package.json:14]():

```bash
npm run build  # Invokes tsc
```

### Build Verification

The build-dist workflow ([.github/workflows/build-dist.yml:33-34]()) verifies that the primary artifact exists after compilation:

```bash
test -f dist/index.js || exit 1
```

### Automated dist/ Commits

After merging a PR to `main`, the `build-dist.yml` workflow:

1. Compiles source: `npm run build` [.github/workflows/build-dist.yml:31]()
2. Force-adds dist: `git add dist/ --force` [.github/workflows/build-dist.yml:40]()
3. Commits with tag: `git commit -m "build: compile dist/ [auto]"` [.github/workflows/build-dist.yml:41]()
4. Pushes back to main

The `[auto]` tag in the commit message prevents infinite loops by causing the workflow to skip itself ([.github/workflows/build-dist.yml:17]()).

**Sources:** [.github/workflows/build-dist.yml:1-42](), [CONTRIBUTING.md:32-39]()

---

## Testing Requirements

All pull requests must pass the test suite on both Node.js 18.x and 20.x. The CI workflow ([.github/workflows/ci.yml:1-24]()) enforces this requirement.

| Test Category | Command | Purpose |
|---------------|---------|---------|
| Unit/Integration | `npm test` | Build and run Node.js native tests [package.json:16]() |
| Coverage | `npm run test:coverage` | Generate coverage with `c8` [package.json:17]() |
| Snapshots | `npm run test:update-snapshots` | Update golden-output fixtures [package.json:18]() |
| Stdin Smoke Test | `npm run test:stdin` | Verify rendering via piped JSON [package.json:19]() |

### Test Matrix

The CI workflow tests on multiple Node.js versions [.github/workflows/ci.yml:15]():

```yaml
strategy:
  matrix:
    node-version: [18.x, 20.x]
```

### Running Tests Locally

Execute tests before submitting a PR:

```bash
npm ci                    # Clean install dependencies
npm test                  # Run all tests
npm run test:coverage     # Generate coverage report
```

For detailed testing documentation including fixtures like `render-basic.txt` [tests/fixtures/expected/render-basic.txt:1-2](), see [Testing Strategy](#5.2).

**Sources:** [.github/workflows/ci.yml:1-24](), [CONTRIBUTING.md:13-23](), [package.json:13-20]()

---

## Version Management and Releases

Version numbers must be synchronized across three files to ensure consistent plugin identification. Releases are triggered by pushing git tags matching the pattern `v*.*.*`.

**Version Synchronization Diagram**

```mermaid
graph TB
    subgraph "Version Files"
        packageJson["package.json<br/>'version': '0.8.0'"]
        pluginJson[".claude-plugin/plugin.json<br/>'version': '0.8.0'"]
        marketJson[".claude-plugin/marketplace.json<br/>'version': '0.8.0'"]
    end
    
    subgraph "Release Process"
        UpdateVersions["1. Update version in all 3 files"]
        UpdateChangelog["2. Update CHANGELOG.md"]
        CommitMerge["3. Commit and merge to main"]
        CreateTag["4. Create git tag vX.Y.Z"]
    end
    
    subgraph "Automated Release"
        ReleaseWorkflow["release.yml Workflow<br/>npm run build<br/>npm test"]
        CreateRelease["Create GitHub Release<br/>Extract notes from CHANGELOG.md"]
    end
    
    UpdateVersions --> packageJson
    UpdateVersions --> pluginJson
    UpdateVersions --> marketJson
    
    UpdateChangelog --> CommitMerge
    CommitMerge --> CreateTag
    
    CreateTag --> ReleaseWorkflow
    ReleaseWorkflow --> CreateRelease
```

**Sources:** [CONTRIBUTING.md:48-76](), [.github/workflows/release.yml:1-25](), [package.json:3](), [.claude-plugin/plugin.json:4](), [.claude-plugin/marketplace.json:9]()

### Version File Synchronization

When releasing a new version, update the version number in these locations:

| File | Field | Current Value | Location |
|------|-------|---------------|----------|
| `package.json` | `"version"` | `0.8.0` | [package.json:3]() |
| `.claude-plugin/plugin.json` | `"version"` | `0.8.0` | [.claude-plugin/plugin.json:4]() |
| `.claude-plugin/marketplace.json` | `"version"` | `0.8.0` | [.claude-plugin/marketplace.json:9]() |

### Semantic Versioning

The project follows semantic versioning ([CONTRIBUTING.md:70-75]()):

- **PATCH** (0.0.x): Bug fixes, minor improvements
- **MINOR** (0.x.0): New features, non-breaking changes
- **MAJOR** (x.0.0): Breaking changes

### Release Workflow Trigger

The release workflow ([.github/workflows/release.yml:1-25]()) triggers on tags matching `v*.*.*`:

```yaml
on:
  push:
    tags:
      - "v*.*.*"
```

### How Users Receive Updates

Claude Code compares the installed version against the `version` field in `plugin.json` [.claude-plugin/plugin.json:4](). Users update via the `/plugin` interface [CONTRIBUTING.md:63-68]().

**Sources:** [CONTRIBUTING.md:48-76](), [.github/workflows/release.yml:1-25](), [CHANGELOG.md:1-13]()

---

## Security and Governance

The project maintains strict build security and follows standard community governance.

### Build Security Model

The separation of `src/` (developer-modified) and `dist/` (CI-compiled) prevents a critical attack vector: malicious contributors cannot inject pre-compiled code into pull requests [CONTRIBUTING.md:32-39](). Reviewers only inspect human-readable TypeScript source.

### Claude Code Integration

The repository includes a Claude Code GitHub Action ([.github/workflows/claude.yml:1-48]()) that allows the model to assist with issues and pull requests when tagged with `@claude` [.github/workflows/claude.yml:16-19](). It uses the `claude-opus-4-5-20251101` model [.github/workflows/claude.yml:47]().

### Code Style and Standards

The project optimizes for clarity and quick review ([CONTRIBUTING.md:25-29]()):

| Standard | Requirement |
|----------|-------------|
| Change Scope | Keep changes focused and small |
| Testing | Prefer tests for behavior changes |
| Dependencies | Avoid introducing dependencies unless necessary [package.json:31-35]() |
| File Modifications | Only modify `src/` files in PRs |

**Sources:** [CONTRIBUTING.md:13-29](), [.github/workflows/claude.yml:1-48](), [package.json:31-35]()

---

## Related Documentation

- [Development Setup](#5.1) - Local environment setup and build instructions
- [Testing Strategy](#5.2) - Test categories, fixtures, and snapshot updates
- [CI/CD Pipeline](#5.3) - Detailed workflow documentation
- [Contributing and Releasing](#5.4) - PR requirements and standards
- [Security and Governance](#5.5) - Security policy and code of conduct

---

