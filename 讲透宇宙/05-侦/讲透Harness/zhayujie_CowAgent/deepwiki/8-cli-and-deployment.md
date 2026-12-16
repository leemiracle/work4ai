<!-- source: DeepWiki mcp.deepwiki.com · repo zhayujie/CowAgent · page 8 CLI and Deployment · fetched 2026-11-13 -->

# CLI and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy-image-arm.yml](.github/workflows/deploy-image-arm.yml)
- [.github/workflows/deploy-image.yml](.github/workflows/deploy-image.yml)
- [Dockerfile](Dockerfile)
- [cli/__init__.py](cli/__init__.py)
- [cli/cli.py](cli/cli.py)
- [cli/commands/context.py](cli/commands/context.py)
- [cli/commands/install.py](cli/commands/install.py)
- [cli/commands/process.py](cli/commands/process.py)
- [cli/commands/skill.py](cli/commands/skill.py)
- [cli/utils.py](cli/utils.py)
- [docker/Dockerfile.latest](docker/Dockerfile.latest)
- [docker/build.latest.sh](docker/build.latest.sh)
- [docker/entrypoint.sh](docker/entrypoint.sh)
- [plugins/cow_cli/cow_cli.py](plugins/cow_cli/cow_cli.py)

</details>



CowAgent provides a robust Command Line Interface (CLI) named `cow` for managing the application lifecycle, along with comprehensive Docker support for containerized deployments. This page provides a high-level overview of how to manage a CowAgent instance and the available deployment strategies.

## CLI Overview

The `cow` CLI is the primary administrative tool for CowAgent. It is defined as a central entry point, mapping the command `cow` to the `main` function in the CLI package [cli/cli.py:46-53]().

The CLI serves several primary roles:
1.  **Process Management**: Starting, stopping, restarting, and updating the CowAgent daemon [cli/commands/process.py:105-195]().
2.  **Resource Management**: Managing skills [cli/commands/skill.py:1-6](), knowledge bases [cli/commands/knowledge.py:1-9](), and conversation context [cli/commands/context.py:1-12]().
3.  **Environment Setup**: Installing browser dependencies for web-based tools [cli/commands/install.py:1-8]().

### Command Interception
Commands can be executed directly in the terminal or via chat interfaces (e.g., WeChat, Web Console) if the `CowCliPlugin` is enabled [plugins/cow_cli/cow_cli.py:67-74](). The plugin intercepts messages starting with `cow ` or `/` and dispatches them to the corresponding internal logic [plugins/cow_cli/cow_cli.py:154-193]().

### Process Control Flow
The CLI manages the `app.py` process by tracking its state in a `.cow.pid` file [cli/commands/process.py:33-35](). It uses cross-platform logic to check process liveness and terminate instances [cli/commands/process.py:41-57]().

| Command | Action | Implementation |
| :--- | :--- | :--- |
| `start` | Launches `app.py` in background (daemonized) or foreground [cli/commands/process.py:105-162](). | `subprocess.Popen` [cli/commands/process.py:148-154]() |
| `stop` | Terminates the process using PID from `.cow.pid` [cli/commands/process.py:164-186](). | `_kill_pid` [cli/commands/process.py:60-72]() |
| `restart` | Stops and then starts the process [cli/commands/process.py:188-195](). | `ctx.invoke(stop)` then `start` [cli/commands/process.py:193-195]() |
| `install-browser` | Installs Playwright and Chromium for the browser tool [cli/commands/install.py:103-120](). | `run_install_browser` [cli/commands/install.py:103]() |

For a full list of commands and arguments, see **[CLI Reference](#8.1)**.

Sources: [cli/cli.py:67-77](), [cli/commands/process.py:33-72](), [plugins/cow_cli/cow_cli.py:34-41]()

---

## Deployment Options

CowAgent supports several deployment environments ranging from local development to production-grade containers.

### Docker Deployment
The project provides multiple Dockerfile variants to optimize for different architectures and needs:
*   **`Dockerfile.latest`**: Based on `python:3.10-slim-bullseye`. It includes options for China mirrors (`USE_CN_MIRROR`) and automatic Playwright/Chromium installation [docker/Dockerfile.latest:1-10]().
*   **`entrypoint.sh`**: Handles environment variable injection and ensures the process runs under a non-root `agent` user [docker/entrypoint.sh:46-51]().
*   **Multi-Arch Support**: GitHub Actions workflows are configured to build and push images for both `amd64` and `arm64` platforms [ .github/workflows/deploy-image-arm.yml:62-69]().

### Build and CI/CD
The repository includes automated build scripts like `build.latest.sh` which tags images with the current date for versioning [docker/build.latest.sh:5-8](). Deployment is further automated via GitHub Actions, which publishes images to both Docker Hub and GitHub Container Registry (GHCR) [ .github/workflows/deploy-image.yml:17-20]().

For detailed setup instructions and build scripts, see **[Docker and Container Deployment](#8.2)**.

Sources: [docker/Dockerfile.latest:1-57](), [docker/entrypoint.sh:1-55](), [ .github/workflows/deploy-image.yml:50-67]()

---

## Technical Architecture Diagrams

### CLI to Process Mapping
This diagram shows how the `cow` command interacts with the underlying Python process and filesystem.

"CLI to Code Entity Mapping"
```mermaid
graph TD
    subgraph "Natural Language / Shell Space"
        User["User Command: 'cow start'"]
        ChatCmd["Chat Message: '/skill list'"]
    end

    subgraph "Code Entity Space (cli/)"
        CLI_Entry["cli.cli:main"]
        Proc_Cmd["cli.commands.process:start"]
        Skill_Cmd["cli.commands.skill:skill"]
        PID_File[".cow.pid"]
    end

    subgraph "Runtime Space"
        App["app.py (Main Entry)"]
        SubProc["subprocess.Popen"]
        CowCliPlugin["plugins.cow_cli.cow_cli:CowCliPlugin"]
    end

    User --> CLI_Entry
    CLI_Entry --> Proc_Cmd
    Proc_Cmd --> PID_File
    Proc_Cmd --> SubProc
    SubProc --> App
    
    ChatCmd --> CowCliPlugin
    CowCliPlugin -- "internally calls" --> Skill_Cmd
```
Sources: [cli/cli.py:46-77](), [cli/commands/process.py:105-156](), [plugins/cow_cli/cow_cli.py:124-153]()

### Docker Deployment Lifecycle
Bridging the container configuration to the running application environment.

"Container Deployment Flow"
```mermaid
graph LR
    subgraph "Natural Language Space"
        Env["ENV CHATGPT_ON_WECHAT_EXEC=..."]
    end

    subgraph "Code Entity Space"
        DF["docker/Dockerfile.latest"]
        EP["docker/entrypoint.sh"]
        Config["config.json"]
    end

    subgraph "Runtime Space"
        UserContext["User: agent"]
        AppPy["python app.py"]
    end

    Env --> EP
    DF -- "ENTRYPOINT" --> EP
    EP -- "loads" --> Config
    EP -- "su agent" --> UserContext
    UserContext --> AppPy
```
Sources: [docker/Dockerfile.latest:52-57](), [docker/entrypoint.sh:26-55]()

---

## Related Pages
*   **[CLI Reference](#8.1)**: Detailed command-line usage for skills, knowledge, and process management.
*   **[Docker and Container Deployment](#8.2)**: Guide to building images, using `docker-compose`, and CI/CD workflows.

---

