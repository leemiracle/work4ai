<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/huggingface_hub · page 7 Command Line Interface · fetched 2026-11-22 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/guides/cli-extensions.md](docs/source/en/guides/cli-extensions.md)
- [docs/source/en/guides/cli.md](docs/source/en/guides/cli.md)
- [docs/source/en/guides/community.md](docs/source/en/guides/community.md)
- [docs/source/en/package_reference/cli.md](docs/source/en/package_reference/cli.md)
- [src/huggingface_hub/cli/_cli_utils.py](src/huggingface_hub/cli/_cli_utils.py)
- [src/huggingface_hub/cli/_completion.py](src/huggingface_hub/cli/_completion.py)
- [src/huggingface_hub/cli/_file_listing.py](src/huggingface_hub/cli/_file_listing.py)
- [src/huggingface_hub/cli/_framework.py](src/huggingface_hub/cli/_framework.py)
- [src/huggingface_hub/cli/_help_formatter.py](src/huggingface_hub/cli/_help_formatter.py)
- [src/huggingface_hub/cli/_output.py](src/huggingface_hub/cli/_output.py)
- [src/huggingface_hub/cli/discussions.py](src/huggingface_hub/cli/discussions.py)
- [src/huggingface_hub/cli/extensions.py](src/huggingface_hub/cli/extensions.py)
- [src/huggingface_hub/cli/hf.py](src/huggingface_hub/cli/hf.py)
- [src/huggingface_hub/cli/jobs.py](src/huggingface_hub/cli/jobs.py)
- [src/huggingface_hub/utils/_terminal.py](src/huggingface_hub/utils/_terminal.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_cli_discussions.py](tests/test_cli_discussions.py)
- [tests/test_cli_framework.py](tests/test_cli_framework.py)
- [tests/test_cli_output.py](tests/test_cli_output.py)

</details>



The Command Line Interface (CLI) in the Hugging Face Hub library provides a comprehensive set of tools for interacting with the Hugging Face Hub directly from your terminal. The CLI is implemented using [Typer](https://typer.tiangolo.com/) and provides a hierarchical command structure with the main `hf` command and numerous subcommands organized into logical groups.

For information about programmatically interacting with the Hub using the Python API, see [Core API Client (HfApi)](#2). For detailed command references and examples, see [CLI Command Reference](../package_reference/cli.md).

## Overview

The Hugging Face CLI (`hf`) provides access to:

- **Authentication**: Log in, log out, switch between tokens
- **File Operations**: Upload and download files and folders
- **Repository Management**: Create, delete, and manage repositories
- **Cache Management**: Scan, prune, and verify local cache
- **Jobs**: Run compute jobs on Hugging Face infrastructure
- **Buckets**: Manage S3-like object storage with Xet backend
- **Collections**: Organize and curate Hub content
- **Community Features**: Manage discussions, pull requests, and webhooks
- **Extensions**: Install and manage third-party CLI extensions

The CLI is organized into command groups, each handling a specific domain:

**Diagram 1: CLI Command Structure**
```mermaid
graph TB
    subgraph "CLI Entry Point"
        Main["hf<br/>(HFCliTyperGroup)"]
    end

    subgraph "Top-Level Commands"
        Download["download"]
        Upload["upload"]
        Cp["cp"]
        Sync["sync"]
        Env["env"]
        Version["version"]
        Update["update"]
        LfsEnableLargefiles["lfs-enable-largefiles"]
        LfsMultipartUpload["lfs-multipart-upload"]
    end

    subgraph "Command Groups"
        Auth["auth<br/>(login/logout/whoami/switch)"]
        Buckets["buckets<br/>(create/ls/cp/sync/rm)"]
        Cache["cache<br/>(ls/rm/prune/verify)"]
        Collections["collections<br/>(create/add-item/delete)"]
        Datasets["datasets<br/>(ls/info)"]
        Discussions["discussions<br/>(create/comment/close)"]
        Endpoints["endpoints<br/>(deploy/pause/resume)"]
        Extensions["extensions<br/>(install/list/remove)"]
        Jobs["jobs<br/>(run/uv run/logs/stats)"]
        Models["models<br/>(ls/info)"]
        Papers["papers<br/>(ls/info)"]
        Repos["repos<br/>(create/delete/move)"]
        Sandbox["sandbox<br/>(run/ls/rm)"]
        Skills["skills<br/>(add/list/preview)"]
        Spaces["spaces<br/>(ls/info/hardware/secrets)"]
        Webhooks["webhooks<br/>(create/ls/delete)"]
    end

    Main --> Download
    Main --> Upload
    Main --> Cp
    Main --> Sync
    Main --> Env
    Main --> Version
    Main --> Update
    Main --> LfsEnableLargefiles
    Main --> LfsMultipartUpload

    Main --> Auth
    Main --> Buckets
    Main --> Cache
    Main --> Collections
    Main --> Datasets
    Main --> Discussions
    Main --> Endpoints
    Main --> Extensions
    Main --> Jobs
    Main --> Models
    Main --> Papers
    Main --> Repos
    Main --> Sandbox
    Main --> Skills
    Main --> Spaces
    Main --> Webhooks
```
Sources: [src/huggingface_hub/cli/hf.py:98-128](), [docs/source/en/package_reference/cli.md:25-51]()

## Installation

The CLI can be installed in several ways depending on your preference:

### Standalone Installer (Recommended)

The quickest way to install the `hf` CLI is with a single command:

**On macOS and Linux:**
```bash
curl -LsSf https://hf.co/cli/install.sh | bash
```

**On Windows:**
```powershell
powershell -ExecutionPolicy ByPass -c "irm https://hf.co/cli/install.ps1 | iex"
```

### Using uv

Run the CLI directly with [`uvx`](https://docs.astral.sh/uv/) without installation:

```bash
uvx hf auth login
uvx hf download gpt2
```

### Using pip

Install with the core `huggingface_hub` package:

```bash
pip install -U "huggingface_hub"
```

### Using Homebrew

On macOS, you can install via [Homebrew](https://brew.sh/):

```bash
brew install hf
```

After installation, verify it's working:

```bash
hf --help
```
Sources: [docs/source/en/guides/cli.md:21-124]()

## CLI Architecture

The `hf` CLI is built using the Typer framework and follows a hierarchical command structure. The main entry point is the `app` object in [src/huggingface_hub/cli/hf.py:55-61]() which uses a custom `HFCliTyperGroup` for consistent styling and behavior.

**Diagram 2: CLI Implementation Architecture**
```mermaid
graph TB
    subgraph "CLI Framework"
        Typer["Typer Framework"]
        Click["Click Framework"]
        HfGroup["HfGroup<br/>(click.Group)"]
        HFCliTyperGroup["HFCliTyperGroup<br/>(Custom HfGroup)"]
    end

    subgraph "Entry Point"
        Main["main()<br/>cli/hf.py:153"]
        App["app<br/>(HFCliTyperGroup instance)"]
    end

    subgraph "Command Modules"
        AuthCLI["auth_cli<br/>cli/auth.py"]
        BucketsCLI["buckets_cli<br/>cli/buckets.py"]
        CacheCLI["cache_cli<br/>cli/cache.py"]
        JobsCLI["jobs_cli<br/>cli/jobs.py"]
        DownloadCmd["download()<br/>cli/download.py"]
        UploadCmd["upload()<br/>cli/upload.py"]
        LazyHfCommand["LazyHfCommand"]
        LazyHfGroup["LazyHfGroup"]
    end

    subgraph "Backend"
        GetHfApi["get_hf_api()<br/>cli/_cli_utils.py:57"]
        HfApi["HfApi<br/>hf_api.py"]
    end

    Typer --> Click
    Click --> HfGroup
    HfGroup --> HFCliTyperGroup
    HFCliTyperGroup --> App

    Main --> App
    App --> LazyHfCommand
    App --> LazyHfGroup
    LazyHfGroup --> AuthCLI
    LazyHfGroup --> BucketsCLI
    LazyHfGroup --> CacheCLI
    LazyHfGroup --> JobsCLI
    LazyHfCommand --> DownloadCmd
    LazyHfCommand --> UploadCmd

    AuthCLI --> GetHfApi
    BucketsCLI --> GetHfApi
    JobsCLI --> GetHfApi
    DownloadCmd --> GetHfApi
    UploadCmd --> GetHfApi

    GetHfApi --> HfApi
```
Sources: [src/huggingface_hub/cli/hf.py:55-61](), [src/huggingface_hub/cli/_cli_utils.py:107-119](), [src/huggingface_hub/cli/hf.py:98-128]()

### Custom CLI Components

The CLI uses several custom components for consistent behavior:

- **`HFCliTyperGroup`** [src/huggingface_hub/cli/_cli_utils.py:107-119](): A custom Click group that implements alphabetical command sorting, topic-based organization, command aliasing support, global formatting flag consumption, repository type prefix rewriting, and enriched error messages.
- **`LazyHfCommand`** and **`LazyHfGroup`** [src/huggingface_hub/cli/_cli_utils.py:158-163](): These classes enable lazy loading of commands and groups, improving CLI startup performance by only importing modules when their commands are actually invoked.
- **`typer_factory()`** [src/huggingface_hub/cli/_cli_utils.py:64-65](): A factory function that creates Typer apps with consistent settings including help formatting, completion, and context settings.
- **`get_hf_api()`** [src/huggingface_hub/cli/_cli_utils.py:57-61](): A helper that creates an `HfApi` instance with CLI-specific metadata for telemetry.

### Common CLI Patterns

All CLI commands follow consistent patterns:

| Pattern | Implementation | Example |
|---------|----------------|---------|
| Token authentication | `TokenOpt` type annotation | `token: TokenOpt = None` |
| Repository type selection | `RepoTypeOpt` enum | `repo_type: RepoTypeOpt = RepoType.model` |
| Output formatting | `FormatOpt`, `JsonOpt`, `QuietOpt` | `hf auth whoami --format json` |
| Pagination | `LimitOpt` type annotation | `limit: LimitOpt = 10` |
| Examples in help | `examples=[]` parameter | `@app.command(examples=["hf download gpt2"])` |

Sources: [src/huggingface_hub/cli/_cli_utils.py:57-179](), [src/huggingface_hub/cli/hf.py:98-128]()

## Command Groups Overview

The CLI is organized into command groups, each focusing on a specific aspect of the Hub. Here's a brief overview of the main groups:

### File and Repository Commands

- **`hf download`**: Download files or entire repositories from the Hub. Supports filtering with `--include` and `--exclude`, revision selection, and local directory output. For details, see [File and Repository Commands](#7.1).
- **`hf upload`**: Upload files or folders to repositories. Supports scheduled uploads with `--every`, commit messages, and pattern-based filtering. For details, see [File and Repository Commands](#7.1).
- **`hf cp`**: Copy files between local paths, repositories, and buckets. For details, see [File and Repository Commands](#7.1).
- **`hf sync`**: Bidirectional sync between local directories and buckets (alias for `hf buckets sync`).

### Cache Management

- **`hf cache ls`**: List cached repositories and revisions with filtering and sorting options.
- **`hf cache rm`**: Remove specific repositories or revisions from cache.
- **`hf cache prune`**: Remove detached revisions to free up space.
- **`hf cache verify`**: Verify checksums of cached files against remote versions.

For details, see [Cache Management Commands](#7.2).

### Jobs System

The Jobs system allows you to run compute workloads on Hugging Face infrastructure with various hardware options (CPU, GPU, TPU):

- **`hf jobs run`**: Run a job with a Docker image and command.
- **`hf jobs uv run`**: Run UV scripts with automatic dependency management.
- **`hf jobs logs`**: Fetch logs from running or completed jobs.
- **`hf jobs stats`**: Monitor resource usage and metrics.
- **`hf jobs ps`**: List running and completed jobs.

For details, see [Jobs and Compute System](#7.3).

### Repository and Content Management

- **`hf models`**: List and get info about models (`ls`, `info`).
- **`hf datasets`**: List and get info about datasets (`ls`, `info`).
- **`hf spaces`**: Manage Spaces, including hardware, secrets, and variables (`ls`, `info`, `hardware`, `secrets`).
- **`hf collections`**: Create and manage collections of Hub content.
- **`hf papers`**: Interact with papers on the Hub.
- **`hf repos`**: General repository operations (create, delete, move).

### Authentication

- **`hf auth login`**: Log in with a token.
- **`hf auth logout`**: Log out and remove tokens.
- **`hf auth whoami`**: Display current user information.
- **`hf auth switch`**: Switch between multiple saved tokens.
- **`hf auth list`**: List all stored tokens.

For details, see [Authentication Commands](#7.4).

### Community Features

- **`hf discussions`**: Create, comment, close, and manage discussions and pull requests.
- **`hf webhooks`**: Create and manage webhooks for repository events.

### Buckets

The Buckets system provides S3-like object storage with content-addressable deduplication:

- **`hf buckets create`**: Create a new bucket.
- **`hf buckets list`**: List buckets or files in a bucket.
- **`hf buckets cp`**: Copy files to/from buckets.
- **`hf buckets sync`**: Sync directories with buckets.
- **`hf buckets rm`**: Remove files from buckets.

### Extensions, Skills and System Commands

- **`hf extensions install`**: Install third-party CLI extensions from GitHub.
- **`hf extensions list`**: List installed extensions.
- **`hf extensions remove`**: Uninstall extensions.
- **`hf skills`**: Manage skills for AI assistants.
- **`hf system`**: Print system information.
- **`hf lfs-enable-largefiles`**: Configure repository for large file uploads.

For details, see [Extensions, Skills and System Commands](#7.5).
Sources: [src/huggingface_hub/cli/hf.py:98-128](), [docs/source/en/package_reference/cli.md:25-51]()

## Integration with HfApi Backend

All CLI commands ultimately delegate to methods in the `HfApi` class. The CLI acts as a user-friendly interface that handles argument parsing, formatting, and user interaction, while the heavy lifting is done by `HfApi`.

**Diagram 3: CLI to HfApi Integration**
```mermaid
graph TB
    subgraph "CLI Layer"
        DownloadCLI["download()<br/>cli/download.py"]
        UploadCLI["upload()<br/>cli/upload.py"]
        JobsRunCLI["jobs_run()<br/>cli/jobs.py"]
        CacheLsCLI["cache_ls()<br/>cli/cache.py"]
        ModelsInfoCLI["models_info()<br/>cli/models.py"]
    end

    subgraph "CLI Utils"
        GetHfApi["get_hf_api()<br/>_cli_utils.py:57"]
        SetOutputFormat["set_output_format()<br/>_cli_utils.py:64"]
        Out["out<br/>_output.py:51"]
    end

    subgraph "HfApi Methods"
        HfHubDownload["hf_hub_download()"]
        SnapshotDownload["snapshot_download()"]
        UploadFile["upload_file()"]
        UploadFolder["upload_folder()"]
        RunJob["run_job()"]
        ModelInfo["model_info()"]
        ScanCache["scan_cache_dir()"]
    end

    DownloadCLI --> GetHfApi
    UploadCLI --> GetHfApi
    JobsRunCLI --> GetHfApi
    ModelsInfoCLI --> GetHfApi

    DownloadCLI --> SetOutputFormat
    UploadCLI --> SetOutputFormat
    JobsRunCLI --> SetOutputFormat
    ModelsInfoCLI --> SetOutputFormat
    CacheLsCLI --> SetOutputFormat

    SetOutputFormat --> Out

    GetHfApi --> HfHubDownload
    GetHfApi --> SnapshotDownload
    GetHfApi --> UploadFile
    GetHfApi --> UploadFolder
    GetHfApi --> RunJob
    GetHfApi --> ModelInfo

    CacheLsCLI --> ScanCache
```
Sources: [src/huggingface_hub/cli/_cli_utils.py:57-61](), [src/huggingface_hub/cli/_output.py:51-52]()

### Example: Download Command Flow

The `hf download` command demonstrates the typical CLI-to-API flow:

1. **Argument Parsing**: The `download` function in [src/huggingface_hub/cli/download.py]() parses command-line arguments using Typer annotations.
2. **Output Formatting**: Global formatting flags (`--json`, `--format`, `--quiet`, `--no-truncate`) are consumed by `HFCliTyperGroup` and applied to the global `out` object via `set_output_format` [src/huggingface_hub/cli/_cli_utils.py:64-65]().
3. **API Instance Creation**: `get_hf_api(token=token)` creates an `HfApi` instance with CLI-specific library identification.
4. **Backend Delegation**: Depending on whether a filename is specified, the command calls either `hf_hub_download()` for single files or `snapshot_download()` for entire repos.
5. **Output Formatting**: The path to downloaded files is printed to stdout using `out.text()`, with optional quiet mode for scripting.

### Example: Jobs Command Flow

The `hf jobs run` command shows how complex operations are handled:

1. **Configuration Resolution**: The `_resolve_uv_job_config` context manager [src/huggingface_hub/cli/jobs.py:171-189]() merges CLI flags with job configurations defined in UV scripts.
2. **Environment Variable Parsing**: Environment variables and secrets are loaded from files or command-line options using `parse_env_map` [src/huggingface_hub/cli/_cli_utils.py:62-63]().
3. **Volume Synchronization**: Local directories specified as volumes are synced to Hub buckets via `_parse_and_sync_job_volumes` [src/huggingface_hub/cli/jobs.py:102-144]().
4. **API Call**: `api.create_job()` is called with the resolved job specification.
5. **Log Streaming**: If not in detached mode, the command streams logs using `api.fetch_job_logs()`.

### Common Output Patterns

The CLI uses the `out` object [src/huggingface_hub/cli/_output.py:51-52]() for consistent output formatting:

| Method | Purpose | Usage |
|----------|---------|-------|
| `out.table()` | Format lists as tables, TSV, or JSON | List commands (models, datasets, cache) |
| `out.dict()` | Print structured data as JSON | `hf auth whoami --format json` |
| `out.text()` | Print free-form text | Download messages, hints |
| `out.result()` | Print success messages with key-value details | `hf auth login` success |
| `out.error()` | Print error messages | All error handling |

Sources: [src/huggingface_hub/cli/_cli_utils.py:57-65](), [src/huggingface_hub/cli/download.py](), [src/huggingface_hub/cli/jobs.py:102-189](), [src/huggingface_hub/cli/_output.py:51-170]()

## Extension System

The CLI supports a plugin-like extension system that allows third-party developers to add new commands to the `hf` CLI. Extensions can be either binary executables or Python packages.

**Diagram 4: Extension System Architecture**
```mermaid
graph TB
    subgraph "Extension Discovery"
        Main["hf CLI entry point"]
        UnknownCmd["Unknown command?"]
        Dispatcher["_dispatch_unknown_top_level_extension()<br/>cli/hf.py:37"]
        ExtList["_list_installed_extensions_for_help()<br/>cli/hf.py:43"]
    end

    subgraph "Extension Storage"
        ExtRoot["~/.local/share/hf/extensions/"]
        ExtDir["<extension_name>/"]
        Manifest["manifest.json"]
        Binary["executable or venv/"]
    end

    subgraph "Extension Management"
        Install["extension_install()<br/>cli/extensions.py:110"]
        List["extension_list()<br/>cli/extensions.py:207"]
        Remove["extension_remove()<br/>cli/extensions.py:230"]
    end

    Main --> UnknownCmd
    UnknownCmd --> Dispatcher
    Dispatcher --> ExtRoot

    ExtList --> ExtRoot

    ExtRoot --> ExtDir
    ExtDir --> Manifest
    ExtDir --> Binary

    Install --> ExtDir
    Remove --> ExtDir
```
Sources: [src/huggingface_hub/cli/hf.py:37-43](), [src/huggingface_hub/cli/extensions.py:42-43]()

### Installing Extensions

Extensions are installed from GitHub repositories with the naming pattern `hf-<name>`:

```bash
# Install from default owner (huggingface)
hf extensions install hf-claude

# Install from specific owner
hf extensions install hanouticelina/hf-claude
```

The installation process [src/huggingface_hub/cli/extensions.py:110-148]():

1. Normalizes the repository name and checks for conflicts with built-in commands.
2. Resolves the repository information from GitHub (default branch, description).
3. Checks for a binary executable in the root directory.
4. If a binary exists, installs as a binary extension; otherwise, installs as a Python package in a virtual environment.
5. Saves a manifest file with metadata about the extension.

### Extension Types

**Binary Extensions**: Single executable files downloaded from the repository root. They are made executable and invoked directly when the command is run.

**Python Extensions**: Repositories without a root binary are treated as Python packages. A virtual environment is created, the package is installed, and the entry point is registered.

### Extension Dispatch

When an unknown command is entered, the CLI checks installed extensions [src/huggingface_hub/cli/extensions.py:600-634]():

1. Scans `~/.local/share/hf/extensions/` for installed extensions.
2. Matches the command name against extension short names.
3. Executes the extension binary or Python entry point with remaining arguments.
4. Returns the exit code from the extension process.

### Security Considerations

Extensions are third-party code that runs with the same privileges as the CLI. The CLI displays security warnings when installing extensions and recommends installing only from trusted sources.
Sources: [src/huggingface_hub/cli/extensions.py:110-148](), [src/huggingface_hub/cli/extensions.py:600-634]()

## Common Patterns and Best Practices

### Authentication

Most CLI commands that interact with the Hub require authentication. The CLI supports multiple authentication methods with the following priority:

1. **`--token` option**: Explicitly pass a token via command line
2. **`HF_TOKEN` environment variable**: Set in the current shell session
3. **Saved token file**: Located at `~/.cache/huggingface/token` (saved via `hf auth login`)

For multi-account workflows, use `hf auth switch` to manage multiple named tokens.

### Output Formatting

Many list commands support consistent output formatting options:

| Option | Format | Use Case |
|--------|--------|----------|
| `--format human` | Pretty-printed table with colors | Human-readable interactive terminal output |
| `--format agent` | Tab-separated values without truncation | AI agent consumption |
| `--format json` | JSON array | Machine parsing, scripting |
| `--quiet` or `-q` | Plain IDs (one per line) | Pipe to other commands |
| `--no-truncate` | Show full values in human tables | Avoid truncation for long strings |

Example:
```bash
# Human-readable
hf models ls --limit 5

# For scripting
hf models ls --limit 5 --format json | jq '.[].id'

# For piping
hf models ls --limit 5 -q | xargs -I {} hf models info {}
```
Sources: [docs/source/en/guides/cli.md:138-150]()

### Filtering and Sorting

List commands typically support:

- **`--filter`**: Apply tag-based filters (e.g., `--filter text-classification`)
- **`--search`**: Text search in names and descriptions
- **`--author`**: Filter by author or organization
- **`--sort`**: Sort results by various keys (downloads, likes, etc.)
- **`--limit`**: Limit number of results

### Repository Type Selection

Commands that work with repositories use `--repo-type` or `--type` to specify:
- `model` (default for most commands)
- `dataset`
- `space`

### Revision Selection

Use `--revision` to specify a Git reference:
- Branch name: `--revision main`
- Tag: `--revision v1.0`
- Commit hash: `--revision a1b2c3d4`

### Dry Run and Confirmation

Destructive operations often support:
- **`--dry-run`**: Preview what would happen without making changes
- **`--yes` or `-y`**: Skip confirmation prompts for scripting

## Environment Variables

The CLI behavior can be influenced by several environment variables:

| Variable | Description | Default |
|----------|-------------|---------|
| `HF_HOME` | Base directory for Hugging Face files | `~/.cache/huggingface` |
| `HF_HUB_CACHE` | Directory for cached repositories | `$HF_HOME/hub` |
| `HF_ASSETS_CACHE` | Directory for cached assets | `$HF_HOME/assets` |
| `HF_TOKEN` | User access token for authentication | None |
| `HF_TOKEN_PATH` | Path to the token file | `$HF_HOME/token` |
| `HF_HUB_OFFLINE` | Enables offline mode | `False` |
| `HF_HUB_DISABLE_PROGRESS_BARS` | Disables progress bars | `None` |
| `HF_HUB_ETAG_TIMEOUT` | Timeout for ETag requests | `10` |
| `HF_HUB_DOWNLOAD_TIMEOUT` | Timeout for download requests | `10` |

## Implementation Details

The CLI is implemented using Typer and Click, with commands organized into modules and lazily loaded for performance.

```mermaid
classDiagram
    class HFCliTyperGroup {
        +invoke(ctx)
        +resolve_command(ctx, args)
        +list_commands(ctx)
    }

    class LazyHfCommand {
        +materialize()
    }

    class LazyHfGroup {
        +materialize()
    }

    class CommandModule {
        +command_function()
        +group_cli()
    }

    HFCliTyperGroup "1" *-- "N" LazyHfCommand : registers
    HFCliTyperGroup "1" *-- "N" LazyHfGroup : registers
    LazyHfCommand --> CommandModule : loads
    LazyHfGroup --> CommandModule : loads
```
Sources: [src/huggingface_hub/cli/_cli_utils.py:107-179](), [src/huggingface_hub/cli/hf.py:98-128]()

## Common Use Cases

### Working with Model Files

```bash
# Download a pre-trained model
hf download gpt2

# Upload your fine-tuned model
hf upload my-username/my-fine-tuned-gpt2 ./fine-tuned-model .

# Copy a file from a repo to local
hf cp hf://models/gpt2/config.json ./local_config.json
```

### Managing Datasets

```bash
# Create a dataset repository
hf repos create my-dataset --type dataset

# Upload dataset files
hf upload my-username/my-dataset ./data .

# Download a specific revision of a dataset
hf download some-dataset --revision v1.0
```

### Cleaning Up Cache

```bash
# See what's in your cache
hf cache ls

# Remove old revisions
hf cache prune --max-age 30d
```

---

