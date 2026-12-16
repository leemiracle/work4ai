<!-- source: DeepWiki mcp.deepwiki.com · repo nicrusso7/rex-gym · page 2 CLI Reference · fetched 2026-12-07 -->

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [rex_gym/cli/entry_point.py](rex_gym/cli/entry_point.py)
- [rex_gym/playground/policy_player.py](rex_gym/playground/policy_player.py)
- [rex_gym/playground/trainer.py](rex_gym/playground/trainer.py)

</details>



This page documents all `rex-gym` CLI commands, their flags, and how those flags map to internal configuration. It covers the two subcommands (`train` and `policy`), every accepted flag, and the `flag_mapper` lookup tables that link environment IDs to config names, policy checkpoint paths, and default signal types.

For an explanation of the IK vs. open-loop control modes, see [Control Modes: IK and Open Loop](#3.3). For details on how the `Trainer` and `PolicyPlayer` consume the parsed flags, see [Trainer](#5.1) and [Pre-trained Policies](#5.3).

---

## Entry Point

The CLI is implemented with [Click](https://click.palletsprojects.com/) in [rex_gym/cli/entry_point.py]() and registered as the `rex-gym` console script via the package's `setup.py`. The top-level group is the `cli()` function at [rex_gym/cli/entry_point.py:7-9]().

```
rex-gym --help
rex-gym COMMAND --help
```

**Command group structure:**

```mermaid
graph TD
    cligroup["rex-gym (cli group)\ncli/entry_point.py:cli()"]
    policy["policy subcommand\nentry_point.py:policy()"]
    train["train subcommand\nentry_point.py:train()"]
    cligroup --> policy
    cligroup --> train
```

Sources: [rex_gym/cli/entry_point.py:7-9]()

---

## `policy` — Run a Pre-trained Agent

Loads a saved TensorFlow checkpoint and runs a single episode in the PyBullet visualizer.

```
rex-gym policy --env ENV_NAME [OPTIONS]
```

### Flags

| Flag | Short | Type | Required | Default | Description |
|---|---|---|---|---|---|
| `--env` | `-e` | choice | **yes** | — | Environment ID (see [Environment IDs](#environment-ids)) |
| `--arg` | `-a` | `(str, float)` | no | — | Numeric env parameter (repeatable) |
| `--flag` | `-f` | `(str, bool)` | no | — | Boolean env parameter (repeatable) |
| `--open-loop` | `-ol` | flag | no | `False` | Force open-loop signal type |
| `--inverse-kinematics` | `-ik` | flag | no | `False` | Force IK signal type |
| `--terrain` | `-t` | choice | no | `plane` | Terrain type (see [Terrain Types](#terrain-types)) |
| `--mark` | `-m` | choice | no | `base` | Rex robot model variant |

### Behavior

[rex_gym/cli/entry_point.py:25-31]() parses the input flags via `_parse_input()`, then constructs a `PolicyPlayer(env, args, signal_type)` and calls `.play()`. `PolicyPlayer` is imported locally inside the function body to avoid loading PyBullet at import time.

The `signal_type` determines which checkpoint is loaded. If neither `-ol` nor `-ik` is passed, `PolicyPlayer` falls back to `flag_mapper.DEFAULT_SIGNAL[env_id]` [rex_gym/playground/policy_player.py:24-25]().

Sources: [rex_gym/cli/entry_point.py:12-31](), [rex_gym/playground/policy_player.py:21-51]()

---

## `train` — Start a Training Session

Starts a PPO training session — either a single rendered "playground" session or a full batch session with multiple parallel environments.

```
rex-gym train --env ENV_NAME --log-dir LOG_DIR [OPTIONS]
```

### Flags

| Flag | Short | Type | Required | Default | Description |
|---|---|---|---|---|---|
| `--env` | `-e` | choice | **yes** | — | Environment ID (see [Environment IDs](#environment-ids)) |
| `--log-dir` | `-log`, `-l` | path | **yes** | — | Directory where checkpoints and summaries are written |
| `--arg` | `-a` | `(str, float)` | no | — | Numeric env parameter (repeatable) |
| `--flag` | `-f` | `(str, bool)` | no | — | Boolean env parameter (repeatable) |
| `--playground` | `-p` | bool | no | `False` | Run 1 agent with rendering enabled |
| `--agents-number` | `-n` | int | no | `None` | Override the number of parallel agents (default from config is 20) |
| `--open-loop` | `-ol` | flag | no | `False` | Force open-loop signal type |
| `--inverse-kinematics` | `-ik` | flag | no | `False` | Force IK signal type |
| `--terrain` | `-t` | choice | no | `plane` | Terrain type (see [Terrain Types](#terrain-types)) |
| `--mark` | `-m` | choice | no | `base` | Rex robot model variant |

### Behavior

[rex_gym/cli/entry_point.py:48-54]() calls `_parse_input()` then constructs `Trainer(env, args, playground, log_dir, agents_number, signal_type)` and calls `.start_training()`. The `Trainer` is imported locally to avoid PyBullet loading at CLI startup.

`--playground True` sets `agents=1` and `render=True` inside the `Trainer`. Without it, the number of agents comes from `--agents-number` or, if that is `None`, from the per-task PPO config (default 20).

Log directories are created as `LOG_DIR/TIMESTAMP-ENV_SIGNAL/`, e.g. `./logs/20240101T120000-walk_ol/`. See [rex_gym/playground/trainer.py:131-132]().

### Batch vs. Playground Mode

| Mode | `--playground` | Agents | Render |
|---|---|---|---|
| Batch training | `False` (default) | `--agents-number` or config default | No |
| Playground (single) | `True` | 1 | Yes |

Sources: [rex_gym/cli/entry_point.py:34-54](), [rex_gym/playground/trainer.py:128-138]()

---

## Argument Parsing Pipeline

All shared parsing lives in helper functions at [rex_gym/cli/entry_point.py:57-90]().

**Diagram: `_parse_input` decomposition**

```mermaid
flowchart TD
    raw["CLI raw input\n(arg, flag, terrain, mark, open_loop, inverse_kinematics)"]
    parse_input["_parse_input()\nentry_point.py:57-63"]
    parse_args["_parse_args(arg + flag)\n→ dict of k/v pairs"]
    parse_terrain["_parse_terrain(terrain)\n→ terrain_type, terrain_id"]
    parse_mark["_parse_mark(mark)\n→ mark key/value"]
    parse_signal["_parse_signal_type(open_loop, ik)\n→ 'ol' | 'ik' | None"]
    merged["args dict\n(passed to gym.make / Trainer / PolicyPlayer)"]
    signal["signal_type str\n(or None → resolved via DEFAULT_SIGNAL)"]

    raw --> parse_input
    parse_input --> parse_args --> merged
    parse_input --> parse_terrain --> merged
    parse_input --> parse_mark --> merged
    parse_input --> parse_signal --> signal
```

- `_parse_args` [rex_gym/cli/entry_point.py:78-82]() converts the repeatable `--arg` and `--flag` tuples into a flat dict.
- `_parse_terrain` [rex_gym/cli/entry_point.py:70-76]() looks up `flag_mapper.TERRAIN_TYPE[terrain_id]` and returns both the numeric type and the string ID.
- `_parse_mark` [rex_gym/cli/entry_point.py:66-67]() passes the mark string directly into the args dict.
- `_parse_signal_type` [rex_gym/cli/entry_point.py:85-90]() returns `'ol'` if `--open-loop` is set, `'ik'` if `--inverse-kinematics` is set, and `None` otherwise. When `None`, both `Trainer` and `PolicyPlayer` fall back to `flag_mapper.DEFAULT_SIGNAL[env_id]`.

Sources: [rex_gym/cli/entry_point.py:57-90](), [rex_gym/playground/trainer.py:25-29](), [rex_gym/playground/policy_player.py:22-26]()

---

## Environment IDs

The `--env` choice list is generated dynamically from `flag_mapper.ENV_ID_TO_ENV_NAMES.keys()` [rex_gym/cli/entry_point.py:14]().

The full environment key used internally (for config lookup and checkpoint path resolution) is `{env_id}_{signal_type}`, e.g. `gallop_ol` or `walk_ik`.

| `--env` value | Available signal types | Notes |
|---|---|---|
| `gallop` | `ik`, `ol` | Gallop forward to target position |
| `walk` | `ik`, `ol` | Walk forward/backward to target position |
| `turn` | `ik`, `ol` | Turn on spot to target orientation |
| `standup` | `ol` | Stand up from rest position |
| `poses` | `ik` | Assume static poses |
| `go` | `ol` | Navigate to goal |

Sources: [rex_gym/cli/entry_point.py:13-14](), [rex_gym/playground/trainer.py:25-29](), [rex_gym/playground/policy_player.py:22-27]()

---

## `flag_mapper` Lookup Tables

`rex_gym/util/flag_mapper.py` is the central registry that the CLI and playground layer query. Three tables are relevant to CLI behavior:

**Diagram: flag_mapper usage by CLI components**

```mermaid
graph LR
    ep["entry_point.py\n(CLI)"]
    trainer["trainer.py\nTrainer"]
    player["policy_player.py\nPolicyPlayer"]
    fm["flag_mapper.py"]

    ENV_ID_TO_ENV_NAMES["ENV_ID_TO_ENV_NAMES\n→ valid --env choices"]
    TERRAIN_TYPE["TERRAIN_TYPE\n→ terrain_id → terrain numeric type"]
    DEFAULT_SIGNAL["DEFAULT_SIGNAL\n→ env_id → 'ol' | 'ik'"]
    ENV_ID_TO_POLICY["ENV_ID_TO_POLICY\n→ policy_id → (path, checkpoint)"]

    ep -->|"keys()"| ENV_ID_TO_ENV_NAMES
    ep -->|"keys()"| TERRAIN_TYPE
    ep --> fm

    trainer -->|"DEFAULT_SIGNAL[env_id]"| fm
    player -->|"DEFAULT_SIGNAL[env_id]"| fm
    player -->|"ENV_ID_TO_POLICY[policy_id]"| fm

    fm --> ENV_ID_TO_ENV_NAMES
    fm --> TERRAIN_TYPE
    fm --> DEFAULT_SIGNAL
    fm --> ENV_ID_TO_POLICY
```

| Table | Key | Value | Used by |
|---|---|---|---|
| `ENV_ID_TO_ENV_NAMES` | `env_id` (e.g. `gallop`) | human-readable name | CLI `--env` choices |
| `TERRAIN_TYPE` | terrain string (e.g. `hills`) | numeric terrain type constant | `_parse_terrain()` |
| `DEFAULT_SIGNAL` | `env_id` (e.g. `walk`) | `'ol'` or `'ik'` | `Trainer.__init__`, `PolicyPlayer.play` |
| `ENV_ID_TO_POLICY` | `policy_id` (e.g. `gallop_ol`) | `[relative_path, checkpoint_name]` | `PolicyPlayer.play` |

When `--open-loop` or `--inverse-kinematics` is not specified, `DEFAULT_SIGNAL` provides the fallback so the system always resolves to a concrete config function name (e.g. `configs.walk_ol`).

Sources: [rex_gym/playground/trainer.py:28-29](), [rex_gym/playground/policy_player.py:24-34](), [rex_gym/cli/entry_point.py:13-14, 20]()

---

## Terrain Types

The `--terrain` flag choices are drawn from `flag_mapper.TERRAIN_TYPE.keys()` [rex_gym/cli/entry_point.py:20]().

| `--terrain` value | Description |
|---|---|
| `plane` | Flat ground (default) |
| `random` | Random heightfield, regenerated at every reset |
| `hills` | Continuous uneven terrain |
| `mounts` | Steeper uneven terrain |
| `maze` | Walled maze layout |

Terrain selection is passed into the environment as `terrain_type` and `terrain_id` keys in the `args` dict. See [Terrain Generation](#4.5) for how the `Terrain` class consumes these values.

Sources: [rex_gym/cli/entry_point.py:19-21, 70-76]()

---

## `--mark` Flag

The `--mark` flag selects the Rex robot model variant. Valid values come from `mark_constants.MARK_LIST` [rex_gym/cli/entry_point.py:22-24]().

| Value | Description |
|---|---|
| `base` | Standard Rex quadruped (default) |
| `arm` | Rex with Poppy Ergo Jr robotic arm mounted on top |

The mark value is forwarded into `gym.make()` as the `mark` key inside the `args` dict.

Sources: [rex_gym/cli/entry_point.py:21-24, 66-67]()

---

## End-to-End Flag Flow

The following diagram traces a complete `train` invocation from CLI flags to the `Trainer` constructor.

**Diagram: `rex-gym train` flag flow to Trainer**

```mermaid
sequenceDiagram
    participant "User" as user
    participant "train() entry_point.py:48" as cmd
    participant "_parse_input() :57" as pi
    participant "flag_mapper" as fm
    participant "Trainer.__init__ trainer.py:19" as tr

    user->>cmd: "rex-gym train --env walk -ol --terrain hills --log-dir ./logs -n 10"
    cmd->>pi: "arg=(), flag=(), terrain='hills', mark='base', open_loop=True, ik=False"
    pi->>fm: "TERRAIN_TYPE['hills']"
    fm-->>pi: "terrain_type constant"
    pi-->>cmd: "args={terrain_type, terrain_id, mark}, signal_type='ol'"
    cmd->>tr: "Trainer('walk', args, False, './logs', 10, 'ol')"
    tr->>fm: "DEFAULT_SIGNAL['walk'] (not used, signal_type already set)"
    tr-->>tr: "self.env_id = 'walk_ol'"
```

Sources: [rex_gym/cli/entry_point.py:48-54](), [rex_gym/playground/trainer.py:19-29]()

---

