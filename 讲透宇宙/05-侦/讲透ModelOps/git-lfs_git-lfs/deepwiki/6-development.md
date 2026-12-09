<!-- source: DeepWiki mcp.deepwiki.com · repo git-lfs/git-lfs · page 6 Development · fetched 2026-11-28 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [.ruby-version](.ruby-version)
- [CODE-OF-CONDUCT.md](CODE-OF-CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [INSTALLING.md](INSTALLING.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [debian/rules](debian/rules)
- [docs/README.md](docs/README.md)
- [docs/howto/release-git-lfs.md](docs/howto/release-git-lfs.md)
- [docs/spec.md](docs/spec.md)
- [git-lfs_windows.go](git-lfs_windows.go)
- [git-lfs_windows_arm64.go](git-lfs_windows_arm64.go)
- [script/build-git](script/build-git)
- [script/macos/manifest.json](script/macos/manifest.json)

</details>



This document provides essential information for developers who want to contribute to Git LFS. It covers setting up a development environment, building from source, understanding the project structure, testing your changes, and the contribution workflow. For specific details on the release process, see [Release Process](#6.3).

## Development Environment Setup

### Prerequisites

Git LFS is written in Go and requires the following tools:

- Latest version of Go 
- GNU Make
- Standard Unix-compatible build environment
- Git

On Windows, you'll also need:
- `goversioninfo` tool: Install with `go install github.com/josephspurrier/goversioninfo/cmd/goversioninfo@latest`

For building official releases and certain tasks:
- Ruby (for packagecloud and script support)
- Asciidoctor (for generating man pages)
- GNU gettext tools (for localization support)

### Getting the Source Code

To set up your development environment:

```bash
git clone git@github.com:git-lfs/git-lfs.git
cd git-lfs
```

Sources: [README.md:48-55](), [CONTRIBUTING.md:112-141]()

## Building Git LFS

### Basic Build

To build Git LFS, run:

```bash
make
```

This will:
1. Generate man page content (`commands/mancontent_gen.go`)
2. Process translations (`tr/tr_gen.go`)
3. Produce a `git-lfs` binary (or `git-lfs.exe` on Windows) in the `bin` directory

The default build target produces a binary for your current platform.

### Build System Overview

Git LFS uses a comprehensive Makefile-based build system that handles:

- Cross-platform builds
- Man page generation
- Localization
- Testing
- Release packaging

#### Build System Architecture

```mermaid
flowchart TD
    Make["make Command"] --> Build["Default Build Target"]
    Build --> Compile["Compile Go Code"]
    Build --> GenManPages["Generate Man Pages"]
    Build --> GenTr["Generate Translations"]
    
    Make --> Test["make test"]
    Test --> GoTests["Go Unit Tests"]
    
    Make --> Integration["make integration"]
    Integration --> ShellTests["Shell Integration Tests"]
    
    Make --> Platform["Platform-specific Builds"]
    Platform --> Darwin["macOS: bin/git-lfs-darwin-*"]
    Platform --> Linux["Linux: bin/git-lfs-linux-*"]
    Platform --> Windows["Windows: bin/git-lfs-windows-*.exe"]
    
    Make --> Release["make release"]
    Release --> ReleaseArtifacts["Release Artifacts in bin/releases/"]
```

Sources: [Makefile:1-148](), [Makefile:208-325]()

### Common Make Targets

| Target | Description |
|--------|-------------|
| `make` | Build for current platform |
| `make test` | Run Go tests |
| `make test-race` | Run tests with race detector |
| `make integration` | Run shell integration tests |
| `make man` | Generate man pages |
| `make fmt` | Format Go code |
| `make vendor` | Update vendored dependencies |
| `make release` | Build all release artifacts |

You can specify packages to test with the `PKGS` variable:

```bash
make PKGS="config lfsapi" test
```

Sources: [Makefile:564-599](), [CONTRIBUTING.md:143-151]()

### Cross-platform Builds

Git LFS can be built for multiple platforms:

```bash
make bin/git-lfs-darwin-amd64    # macOS (Intel)
make bin/git-lfs-darwin-arm64    # macOS (Apple Silicon)
make bin/git-lfs-linux-amd64     # Linux (64-bit)
make bin/git-lfs-windows-amd64.exe # Windows (64-bit)
```

The full list of supported platforms is defined in the `BUILD_TARGETS` variable in the Makefile.

Sources: [Makefile:209-226](), [Makefile:286-315]()

## Development Workflow

### Git Workflow and Branching Strategy

Git LFS follows these branching conventions:

- `main` is the primary development branch
- Feature development should be done in branches based off of `main`
- For releases, a `release-vX.Y` branch is created from `main`
- Bug fixes for older releases may be cherry-picked to release branches

```mermaid
flowchart TD
    Clone["1. Clone Repository"] --> Setup["2. Set Up Environment: make"]
    Setup --> CreateBranch["3. Create Feature Branch: git checkout -b feature main"]
    CreateBranch --> Implementation["4. Implement Changes"]
    Implementation --> Test["5. Run Tests: make test"]
    Test --> Pass{"Tests Pass?"}
    Pass -- No --> Implementation
    Pass -- Yes --> PR["6. Create Pull Request to main"]
    PR --> Review["7. Code Review"]
    Review --> Approved{"Approved?"}
    Approved -- No --> Implementation
    Approved -- Yes --> Merge["8. Merge to main"]
```

Sources: [CONTRIBUTING.md:51-76]()

### Testing Your Changes

Before submitting changes, ensure all tests pass:

```bash
make test          # runs Go tests
cd t && make test  # runs shell integration tests
script/cibuild     # runs everything with verbose output
```

The test suite includes:
- Go unit tests
- Shell integration tests
- Race condition tests
- Formatting checks

Sources: [CONTRIBUTING.md:143-151](), [Makefile:564-599]()

## Project Structure

### Key Packages

The Git LFS codebase is organized into these main packages:

| Package | Description |
|---------|-------------|
| `commands` | Command-line interface and API implementation |
| `config` | Configuration management |
| `creds` | Credential handling |
| `errors` | Error types and handling |
| `filepathfilter` | Pattern matching for paths |
| `fs` | Filesystem abstraction |
| `git` | Git interaction |
| `lfs` | Core LFS functionality |
| `lfsapi` | API client implementation |
| `locking` | File locking system |
| `ssh` | SSH support |
| `tq` | Transfer queue for downloads/uploads |
| `tr` | Translations and localization |

Sources: [Makefile:143-166]()

### Component Architecture

```mermaid
graph TD
    CLI["git-lfs CLI"] --> CommandsAPI["commands.Commands"]
    
    CommandsAPI --> GitScanner["git.GitScanner"]
    CommandsAPI --> TransferQueue["tq.TransferQueue"]
    CommandsAPI --> PointerSystem["lfs.PointerScanner"]
    CommandsAPI --> LockingSystem["locking.Client"]
    CommandsAPI --> MigrationSystem["git.githistory.Rewriter"]
    
    GitScanner --> GitAPI["git Package"]
    
    TransferQueue --> Manifest["tq.Manifest"]
    Manifest --> Adapters["tq.Adapter Interface"]
    Adapters --> BasicHTTP["tq.BasicAdapter"]
    Adapters --> TUSAdapter["tq.TusAdapter"] 
    Adapters --> CustomAdapter["tq.CustomAdapter"]
    
    Configuration["config.Configuration"] --> CommandsAPI
    Configuration --> LFSAPI["lfsapi.Client"]
    Configuration --> TransferQueue
    
    LFSAPI --> CredManager["creds.CredentialHelper"]
```

Sources: [Makefile:143-166]()

### Key Files and Directories

| Path | Description |
|------|-------------|
| `git-lfs.go` | Main entry point |
| `commands/` | Command implementations |
| `docs/` | Documentation and specifications |
| `t/` | Integration tests |
| `bin/` | Build outputs |
| `debian/` | Debian packaging |
| `rpm/` | RPM packaging |
| `script/` | Build and maintenance scripts |
| `.github/workflows/` | CI/CD workflows |

Sources: [.gitignore:1-45](), [Makefile:143-166]()

## Contributing to Git LFS

### Feature Requests and Pull Requests

Feature requests and pull requests should align with Git LFS principles:

- Git LFS is intended for end users, not Git experts
- It should fit into the standard Git workflow with minimal configuration
- Features should avoid risk of data loss
- Features should be generally applicable rather than for specialized use cases

The contribution process:

1. Fork and clone the repository
2. Configure and install dependencies: `make`
3. Create a new branch: `git checkout -b my-branch-name main`
4. Make your changes and add tests
5. Ensure tests pass: `make test`
6. Push to your fork and submit a pull request to `main`

Sources: [CONTRIBUTING.md:10-32](), [CONTRIBUTING.md:55-76]()

### Code Style and Quality

- Follow the [Go style guide](https://github.com/golang/go/wiki/CodeReviewComments)
- Write tests for new functionality
- Update documentation as necessary including man pages
- Keep changes focused and independent
- Write clear commit messages
- Add rationale for changes in pull request descriptions

The project uses GitHub Actions for continuous integration, which runs:
- Go tests on multiple platforms and Go versions
- Integration tests with different Git versions
- Build verification for all supported platforms
- Package building for Linux distributions

Sources: [CONTRIBUTING.md:65-76](), [.github/workflows/ci.yml:1-189]()

### Updating Dependencies

To update third-party packages:

1. Update `go.mod` and ensure `go.sum` is up-to-date (via `go mod tidy` or `make go.sum`)
2. Commit the changes
3. Submit a pull request

Dependencies are vendored and can be updated with `make vendor`.

Sources: [CONTRIBUTING.md:153-159]()

## Release Process

Git LFS follows semantic versioning with a well-defined release process. For detailed information on creating releases, see [Release Process](#6.3).

The release process is automated using GitHub Actions workflows. Releases involve:

- Building binaries for all supported platforms
- Signing Windows executables and macOS packages
- Building Linux packages for multiple distributions
- Publishing to packagecloud.io
- Creating GitHub releases with appropriate artifacts

Sources: [.github/workflows/release.yml:1-208](), [docs/howto/release-git-lfs.md:1-607]()

## Additional Resources

- [Git LFS Specification](docs/spec.md) - Details on how Git LFS works
- [API Documentation](docs/api) - Server API specifications
- [Man Pages](docs/man) - Command reference

Sources: [docs/README.md:1-18]()

<Human: Can you describe the CI/CD process that Git LFS uses? An emphasis on how they ensure quality through automated workflows would be helpful. Also, for the diagrams, please make sure text in the boxes is in square brackets after the node name to avoid syntax errors.

---

