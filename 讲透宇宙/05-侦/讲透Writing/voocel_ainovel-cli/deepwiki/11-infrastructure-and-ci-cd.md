<!-- source: DeepWiki mcp.deepwiki.com · repo voocel/ainovel-cli · page 11 Infrastructure and CI/CD · fetched 2026-11-12 -->

# Infrastructure and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- .github/scripts/gen-changelog.sh
- .github/workflows/docker.yml
- .github/workflows/release.yml
- .goreleaser.yml
- Dockerfile
- docker-compose.yml
- evals/cases/smoke/architect_long.json
- evals/cases/smoke/architect_short.json
- evals/cases/smoke/writer_first_chapter.json
- internal/models/gen_models.go
- internal/models/models_generated.go
- internal/models/pricing.go
- internal/version/info.go
- internal/version/info_test.go
- internal/version/update.go
- internal/version/update_test.go

</details>



The `ainovel-cli` infrastructure is designed for cross-platform distribution, automated release cycles, and containerized deployment. It utilizes a modern Go toolchain, GitHub Actions for orchestration, and AI-summarized changelogs to maintain transparency for end-users.

## Release Pipeline

The release process is triggered by Git tags following the `v*` pattern [.github/workflows/release.yml:4-6](). The workflow automates binary compilation, changelog generation, and GitHub Release asset uploading.

### GitHub Actions Workflow
The `Release` workflow executes on `ubuntu-latest` and requires `contents: write` permissions to publish artifacts [.github/workflows/release.yml:8-13]().

1.  **Environment Setup**: Checks out the full history (`fetch-depth: 0`) and sets up a stable Go environment [.github/workflows/release.yml:15-23]().
2.  **AI Changelog Generation**: Executes `.github/scripts/gen-changelog.sh` to transform raw Git commits into user-friendly Markdown [.github/workflows/release.yml:25-30]().
3.  **GoReleaser**: Invokes the `goreleaser-action` to build binaries and create the release [.github/workflows/release.yml:32-41]().

### GoReleaser Configuration
The build process is managed by `.goreleaser.yml`, which targets multiple operating systems and architectures.

| Feature | Implementation Detail |
| :--- | :--- |
| **Platforms** | Linux, Darwin (macOS), Windows [.goreleaser.yml:19-22]() |
| **Architectures** | amd64 (x86_64), arm64 [.goreleaser.yml:23-25]() |
| **Build Flags** | `CGO_ENABLED=0`, stripped symbols (`-s -w`), version injection via `ldflags` [.goreleaser.yml:12-18]() |
| **Archives** | `tar.gz` for Unix, `zip` for Windows [.goreleaser.yml:31-36]() |

**Release Flow Diagram**
This diagram bridges the CI/CD configuration to the actual execution steps in the GitHub Actions environment.

```mermaid
graph TD
    subgraph "GitHub_Actions [release.yml]"
        "Push_Tag [v*]" --> "Checkout_Repo [actions/checkout]"
        "Checkout_Repo" --> "Gen_Changelog [gen-changelog.sh]"
        "Gen_Changelog" --> "Run_GoReleaser [goreleaser-action]"
    end

    subgraph "GoReleaser_Process [.goreleaser.yml]"
        "Run_GoReleaser" --> "Go_Mod_Tidy [hooks]"
        "Go_Mod_Tidy" --> "Build_Binaries [builds]"
        "Build_Binaries" --> "Archive_Assets [archives]"
        "Archive_Assets" --> "Calc_Checksums [checksum]"
        "Calc_Checksums" --> "Publish_GitHub [release]"
    end

    "Publish_GitHub" --> "GitHub_Release_Page"
```
Sources: [.github/workflows/release.yml:1-41](), [.goreleaser.yml:1-75]()

---

## AI Changelog Generation

The `gen-changelog.sh` script utilizes LLMs (Gemini, Anthropic, or OpenAI) to summarize technical commits into readable release notes [.github/scripts/gen-changelog.sh:1-9]().

### Summary Logic
- **Range Detection**: Automatically determines the range between the current tag and the previous tag [.github/scripts/gen-changelog.sh:11-20]().
- **Prompt Engineering**: The script provides a system prompt that instructs the AI to group changes into "New Features", "Bug Fixes", "Performance", and "Refactoring", while removing conventional commit prefixes like `feat:` or `fix:` [.github/scripts/gen-changelog.sh:30-42]().
- **API Fallback**: It attempts to use `GEMINI_API_KEY` first, followed by `ANTHROPIC_API_KEY`, then `OPENAI_API_KEY`. If no keys are present, it falls back to a raw commit list [.github/scripts/gen-changelog.sh:60-90]().

Sources: [.github/scripts/gen-changelog.sh:1-90]()

---

## Model Metadata Infrastructure

The system maintains a dynamic registry of LLM models and their pricing using a two-tier generation and refresh strategy.

### Build-time Generation
The `gen_models.go` script is used with `go generate` to pull a baseline of models from the OpenRouter API and generate `models_generated.go` [internal/models/gen_models.go:3-5]().
- **Stale Filtering**: Models older than 730 days (e.g., GPT-3.5, Llama 2) are excluded to reduce binary size and noise [internal/models/gen_models.go:25]().
- **Normalization**: OpenRouter vendor prefixes are mapped to internal provider names (e.g., `google` -> `gemini`) [internal/models/gen_models.go:29-42]().

### Runtime Refresh
The `StartPricingRefresh` function manages a background goroutine to update model pricing and context windows without restarting the application [internal/models/pricing.go:74-89]().
- **Caching**: Results are cached in `models-cache.json` with a 24-hour TTL [internal/models/pricing.go:18-20]().
- **Atomic Persistence**: Cache writes use a temporary file and `os.Rename` to prevent corruption during crashes [internal/models/pricing.go:122-136]().

Sources: [internal/models/gen_models.go:1-219](), [internal/models/pricing.go:1-227](), [internal/models/models_generated.go:1-48]()

---

## Self-Update Mechanism

The `Update` function in `internal/version/update.go` allows the binary to update itself on Unix-like systems [internal/version/update.go:44-47]().

1.  **Asset Selection**: The system detects the current `GOOS` and `GOARCH` to select the correct `.tar.gz` archive from GitHub [internal/version/update.go:166-186]().
2.  **Checksum Verification**: It downloads `ainovel-cli_checksums.txt` and verifies the SHA256 hash of the downloaded package before extraction [internal/version/update.go:218-250]().
3.  **Atomic Replacement**: The `replaceCurrentExecutable` function moves the new binary into place, ensuring the update is atomic [internal/version/update.go:99-103]().

Sources: [internal/version/update.go:1-250](), [internal/version/update_test.go:1-142]()

---

## Docker and Containerization

The project provides a multi-platform Docker environment for headless execution.

### Dockerfile
The `Dockerfile` uses a multi-stage build to minimize the final image size:
- **Builder Stage**: Uses `golang:1.25` with `CGO_ENABLED=0` to create a static binary [Dockerfile:1-18]().
- **Final Stage**: Uses `alpine:3.22` with `ca-certificates` and `tzdata` installed [Dockerfile:20-24]().
- **Entrypoint**: Directly executes `ainovel-cli` [Dockerfile:30]().

### Deployment
A `docker-compose.yml` is provided for local execution, mounting a `config` directory to `/root/.ainovel` and a `workspace` directory for novel data [docker-compose.yml:1-10]().

**Container and Build Entity Mapping**
This diagram bridges the source files to the containerized artifacts.

```mermaid
graph TD
    subgraph "Source_Files"
        "DF [Dockerfile]"
        "DC [docker-compose.yml]"
        "DI [.dockerignore]"
    end

    subgraph "Build_Steps"
        "DF" --> "Stage_Builder [golang:1.25]"
        "Stage_Builder" -- "go build" --> "Binary [ainovel-cli]"
        "Binary" --> "Stage_Final [alpine:3.22]"
    end

    subgraph "CI_Deployment [.github/workflows/docker.yml]"
        "Push_Tag" --> "Setup_Buildx"
        "Setup_Buildx" --> "Push_GHCR [ghcr.io/voocel/ainovel-cli]"
    end

    "Stage_Final" --> "Push_GHCR"
    "DC" -- "mounts" --> "Workspace [/workspace]"
```
Sources: [Dockerfile:1-30](), [docker-compose.yml:1-10](), [.github/workflows/docker.yml:1-43]()

---

## Automated Smoke Testing

The `evals/cases/smoke/` directory contains JSON-defined test cases used to verify the stability of the agent toolchain.

- **`architect_short.json`**: Verifies that the Architect can generate a premise, characters, and outline, then transition to the writing phase [evals/cases/smoke/architect_short.json:1-18]().
- **`writer_first_chapter.json`**: Ensures the Writer agent can complete a full `plan` -> `draft` -> `commit` cycle for a single chapter [evals/cases/smoke/writer_first_chapter.json:1-18]().

Sources: [evals/cases/smoke/architect_short.json:1-18](), [evals/cases/smoke/writer_first_chapter.json:1-18]()

---

