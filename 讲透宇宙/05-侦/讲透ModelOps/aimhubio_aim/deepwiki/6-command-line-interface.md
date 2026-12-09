<!-- source: DeepWiki mcp.deepwiki.com · repo aimhubio/aim · page 6 Command Line Interface · fetched 2026-11-28 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aim/cli/cli.py](aim/cli/cli.py)
- [aim/cli/configs.py](aim/cli/configs.py)
- [aim/cli/init/commands.py](aim/cli/init/commands.py)
- [aim/cli/server/commands.py](aim/cli/server/commands.py)
- [aim/sdk/remote_repo_proxy.py](aim/sdk/remote_repo_proxy.py)
- [docs/source/_static/images/ui/run_details/run-overview-artifacts.png](docs/source/_static/images/ui/run_details/run-overview-artifacts.png)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/refs/cli.md](docs/source/refs/cli.md)
- [docs/source/using/artifacts.md](docs/source/using/artifacts.md)
- [docs/source/using/manage_runs.md](docs/source/using/manage_runs.md)
- [docs/source/using/search.md](docs/source/using/search.md)

</details>



This page describes the top-level structure of the `aim` command line interface: how the CLI is assembled, which commands are registered, and what each one is responsible for. Detailed documentation for each command group is in the subsections:

- Repository initialization, run management, and storage maintenance → see [Repository Management](#6.1)
- Launching the web UI and the remote tracking server → see [UI and Server Commands](#6.2)
- Importing data from third-party systems → see [Data Conversion](#6.3)

---

## Entry Point

The CLI is built with [Click](https://click.palletsprojects.com/). The root group is `cli_entry_point`, defined in [aim/cli/cli.py]().

[aim/cli/cli.py:25-38]()

`cli_entry_point` is a Click group that accepts a single global flag (`-v` / `--verbose`). All sub-commands are attached via `add_command`. The command names are defined as string constants in [aim/cli/configs.py]().

[aim/cli/configs.py:1-7]()

The `cli_entry_point` function is registered as the `aim` console script entry point in the package configuration (see [Build System and Deployment](#8.1)).

A second, independent entry point `aim-watcher` is also installed for training-run status monitoring. It is separate from `cli_entry_point` and is documented in [Repository Management](#6.1).

---

## Command Tree

The following diagram maps the command tree to the source modules that implement each command.

**Aim CLI Command Tree**

```mermaid
graph TD
    AIM["aim\n(cli_entry_point)\naim/cli/cli.py"] --> INIT["aim init\naim/cli/init/commands.py"]
    AIM --> VERSION["aim version\naim/cli/version/commands.py"]
    AIM --> UP["aim up\naim/cli/up/commands.py"]
    AIM --> SERVER["aim server\naim/cli/server/commands.py"]
    AIM --> RUNS["aim runs\naim/cli/runs/commands.py"]
    AIM --> CONVERT["aim convert\naim/cli/convert/commands.py"]
    AIM --> STORAGE["aim storage\naim/cli/storage/commands.py"]

    RUNS --> RUNS_LS["ls"]
    RUNS --> RUNS_RM["rm"]
    RUNS --> RUNS_CP["cp"]
    RUNS --> RUNS_MV["mv"]
    RUNS --> RUNS_UPLOAD["upload"]

    CONVERT --> CONV_TB["tensorboard"]
    CONVERT --> CONV_MF["mlflow"]
    CONVERT --> CONV_WB["wandb"]

    STORAGE --> STOR_REINDEX["reindex"]
    STORAGE --> STOR_PRUNE["prune"]
    STORAGE --> STOR_UPGRADE["upgrade 3.11+"]
    STORAGE --> STOR_RESTORE["restore"]

    WATCHER["aim-watcher\naim/cli/watcher/"] --> WATCH_START["start"]
    WATCHER --> WATCH_NOTIFIERS["notifiers\n(add / list / remove / disable / enable)"]
```

Sources: [aim/cli/cli.py](), [aim/cli/configs.py](), [docs/source/refs/cli.md]()

---

## Top-Level Commands Reference

| Command | Registered Name | Source Module | Purpose |
|---|---|---|---|
| `init` | `INIT_NAME` | `aim/cli/init/commands.py` | Initialize a `.aim` repository |
| `version` | `VERSION_NAME` | `aim/cli/version/commands.py` | Print the installed Aim version |
| `up` | `UP_NAME` | `aim/cli/up/commands.py` | Start the web UI server |
| `server` | `SERVER_NAME` | `aim/cli/server/commands.py` | Start the remote tracking server |
| `runs` | `RUNS_NAME` | `aim/cli/runs/commands.py` | Manage run data (list, delete, copy, move, upload) |
| `convert` | `CONVERT` | `aim/cli/convert/commands.py` | Import data from TensorBoard, MLflow, W&B |
| `storage` | `STORAGE` | `aim/cli/storage/commands.py` | Maintain internal storage (reindex, prune, upgrade, restore) |

Sources: [aim/cli/cli.py:32-38](), [aim/cli/configs.py:1-7]()

---

## Structural Pattern

Every command group follows the same three-layer pattern:

```mermaid
graph LR
    A["cli_entry_point\n(click.group)"] -->|"add_command()"| B["Command Group\n(click.group or click.command)"]
    B -->|"sub-commands"| C["Leaf Command\n(click.command)"]
    C --> D["SDK / Storage calls\n(Repo, RocksContainer, etc.)"]
    C --> E["Service startup\nuvicorn via exec_cmd()"]
```

- **Leaf commands** that manage data (e.g., `aim runs rm`, `aim storage prune`) call `Repo` or lower-level storage APIs directly.
- **Service commands** (`aim up`, `aim server`) build a `uvicorn` shell command and hand off to `exec_cmd` from `aim/cli/utils.py`, which execs the ASGI application in a subprocess.

Sources: [aim/cli/server/commands.py:87-96](), [aim/cli/init/commands.py:19-42]()

---

## `aim init` Quick Summary

`aim init` is the simplest leaf command. It calls `Repo.exists()` to check whether a repository is already present at the target path. If it is, the user is prompted before the old `.aim` directory is cleared and a new one is created via `Repo.from_path(repo_path, init=True)`.

[aim/cli/init/commands.py:13-42]()

| Option | Description |
|---|---|
| `--repo <path>` | Parent directory for the `.aim` repo. Defaults to `os.getcwd()`. |
| `-y` / `--yes` | Auto-confirm the re-initialization prompt. |
| `-s` / `--skip-if-exists` | Exit silently if a repo already exists. |

> `aim init` is not required before tracking. The `Run` constructor initializes a repository automatically on first use.

Sources: [aim/cli/init/commands.py](), [docs/source/refs/cli.md:17-35]()

---

## Service Command Architecture

`aim up` and `aim server` both delegate process execution to `build_uvicorn_command` + `exec_cmd` from `aim/cli/utils.py`. They differ only in which ASGI application they target:

| Command | ASGI App | Default Port |
|---|---|---|
| `aim up` | `aim.web.app` | `43800` |
| `aim server` | `aim.ext.transport.run:app` | `53800` |

Configuration is passed to the ASGI app via environment variables, not command-line arguments, so the running process can read them without needing Click context. For example, `aim server` sets `AIM_SERVER_MOUNTED_REPO_PATH` before forking.

[aim/cli/server/commands.py:53-96]()

Detailed option tables for both commands are in [UI and Server Commands](#6.2).

---

## `aim-watcher` Entry Point

`aim-watcher` is a separate console script (not a sub-command of `aim`) for monitoring training run health. It polls the repository for runs that have become stuck or failed and dispatches notifications via configured notifiers (Slack, Workplace, etc.).

```
aim-watcher [--repo <path>] SUBCOMMAND
```

| Sub-command | Description |
|---|---|
| `start` | Begin watching the given repo |
| `notifiers add` | Add a notification channel |
| `notifiers list` | Show configured notifiers |
| `notifiers remove [ID]` | Remove a notifier |
| `notifiers disable [ID]` | Pause a notifier |
| `notifiers enable [ID]` | Resume a notifier |

Sources: [docs/source/refs/cli.md:218-277]()

---

