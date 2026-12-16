<!-- source: DeepWiki mcp.deepwiki.com · repo Grid2op/grid2op · page 10 API Reference · fetched 2026-11-13 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yml](.readthedocs.yml)
- [docs/makeenv.rst](docs/makeenv.rst)
- [grid2op/Download/__init__.py](grid2op/Download/__init__.py)
- [grid2op/Download/download.py](grid2op/Download/download.py)
- [grid2op/Episode/__init__.py](grid2op/Episode/__init__.py)
- [grid2op/PlotGrid/__init__.py](grid2op/PlotGrid/__init__.py)
- [grid2op/command_line.py](grid2op/command_line.py)
- [grid2op/main.py](grid2op/main.py)

</details>



This page provides comprehensive documentation for Grid2Op's programmatic API and command-line interfaces. It covers the main entry points, module structure, and key functions that users interact with when working with Grid2Op.

For information about specific environment creation and management, see [Environment Creation and Management](#3.1). For details about the core simulation system, see [Core Environment System](#3).

## Main API Entry Points

Grid2Op provides several primary entry points for users to interact with the framework. The most important is the `grid2op.make()` function, which serves as the main environment factory.

### Environment Creation API

```mermaid
graph TD
    MAKE_FUNC["grid2op.make()"]
    MAKE_FROM_PATH["make_from_dataset_path()"]
    UPDATE_ENV["update_env()"]
    LIST_LOCAL["list_available_local_env()"]
    LIST_REMOTE["list_available_remote_env()"]
    
    MAKE_FUNC --> ENV_INSTANCE["Environment Instance"]
    MAKE_FROM_PATH --> ENV_INSTANCE
    UPDATE_ENV --> CACHE_UPDATE["Cache Update"]
    LIST_LOCAL --> LOCAL_ENVS["Local Environment List"]
    LIST_REMOTE --> REMOTE_ENVS["Remote Environment List"]
    
    MAKE_FUNC --> DOWNLOAD_CHECK["Download Check"]
    DOWNLOAD_CHECK --> AUTO_DOWNLOAD["Automatic Download"]
    AUTO_DOWNLOAD --> ENV_INSTANCE
```

**Core Functions:**
- `grid2op.make(env_name, **kwargs)` - Primary environment creation function
- `make_from_dataset_path(dataset_path, **kwargs)` - Create environment from local path
- `update_env(env_name)` - Update downloaded environment
- `list_available_local_env()` - List locally available environments
- `list_available_remote_env()` - List remotely available environments

**Configuration Functions:**
- `get_current_local_dir()` - Get current cache directory
- `change_local_dir(new_path)` - Change cache directory location

Sources: [docs/makeenv.rst:1-196](), [grid2op/MakeEnv/PathUtils.py:16]()

### Environment Factory Parameters

The `grid2op.make()` function accepts numerous parameters for customization:

| Parameter | Type | Description |
|-----------|------|-------------|
| `dataset_path` | str | Environment name or path |
| `backend` | Backend | Power flow computation backend |
| `reward_class` | BaseReward | Reward function class |
| `other_reward` | dict | Additional reward functions |
| `difficulty` | str/int | Difficulty level |
| `param` | Parameters | Game parameters |
| `chronics_class` | GridValue | Time series data handler |
| `n_busbar` | int | Number of busbars per substation |

Sources: [docs/makeenv.rst:141-163]()

## Command-Line Interface

Grid2Op provides several command-line tools for different operations. These are accessible through entry points defined in the package.

### CLI Architecture

```mermaid
graph TD
    CLI_MAIN["grid2op (main CLI)"]
    CLI_DOWNLOAD["grid2op-download"]
    CLI_REPLAY["grid2op-replay"]
    CLI_TEST["grid2op-testinstall"]
    
    CLI_MAIN --> MAIN_FUNC["main()"]
    CLI_DOWNLOAD --> DOWNLOAD_FUNC["download()"]
    CLI_REPLAY --> REPLAY_FUNC["replay()"]
    CLI_TEST --> TEST_FUNC["testinstall()"]
    
    MAIN_FUNC --> MAIN_CLI["main_cli()"]
    DOWNLOAD_FUNC --> DOWNLOAD_MAIN["download.main()"]
    REPLAY_FUNC --> REPLAY_MAIN["EpisodeReplay.main()"]
    TEST_FUNC --> TEST_RUNNER["unittest.TestLoader"]
    
    MAIN_CLI --> RUNNER_EXEC["Runner Execution"]
    DOWNLOAD_MAIN --> DATASET_DOWNLOAD["Dataset Download"]
    REPLAY_MAIN --> EPISODE_REPLAY["Episode Replay"]
    TEST_RUNNER --> TEST_EXECUTION["Test Execution"]
```

### Main CLI Tool

The primary command-line interface allows running Grid2Op simulations directly:

**Usage:**
```bash
grid2op --path_casefile PATH --path_chronics PATH [options]
```

**Arguments:**
- `--path_casefile` (required) - Path to case file describing the power grid
- `--path_chronics` (required) - Path to chronics (temporal data)  
- `--path_parameters` - Path to game parameters
- `--nb_episode` - Number of episodes to run (default: 3)
- `--nb_process` - Number of processes to use (default: 1)
- `--path_save` - Path to save results

Sources: [grid2op/main.py:66-106](), [grid2op/command_line.py:41-42]()

### Download CLI Tool

**Usage:**
```bash
grid2op-download --name ENV_NAME [--path_save PATH]
```

**Arguments:**
- `--name` - Environment name to download (default: "l2rpn_case14_sandbox")
- `--path_save` - Download destination path

Sources: [grid2op/Download/download.py:44-61](), [grid2op/command_line.py:45-46]()

### Test Installation Tool

**Usage:**
```bash
grid2op-testinstall
```

Runs a basic test suite to verify Grid2Op installation and functionality.

Sources: [grid2op/command_line.py:62-100]()

### Episode Replay Tool

**Usage:**
```bash
grid2op-replay
```

Launches the episode replay interface for analyzing previously recorded episodes.

Sources: [grid2op/command_line.py:49-60]()

## Module Structure API

Grid2Op is organized into several major modules, each providing specific functionality through well-defined APIs.

### Core Modules

```mermaid
graph TD
    GRID2OP["grid2op"]
    
    GRID2OP --> MAKEENV["MakeEnv"]
    GRID2OP --> ENVIRONMENT["Environment"]
    GRID2OP --> ACTION["Action"]
    GRID2OP --> OBSERVATION["Observation"]
    GRID2OP --> BACKEND["Backend"]
    GRID2OP --> CHRONICS["Chronics"]
    GRID2OP --> REWARD["Reward"]
    GRID2OP --> RULES["Rules"]
    GRID2OP --> RUNNER["Runner"]
    GRID2OP --> EPISODE["Episode"]
    
    MAKEENV --> MAKE_FUNC["make()"]
    MAKEENV --> PATH_UTILS["PathUtils"]
    MAKEENV --> UPDATE_ENV_FUNC["update_env()"]
    
    EPISODE --> EPISODE_DATA["EpisodeData"]
    EPISODE --> EPISODE_REPLAY["EpisodeReplay"]
    EPISODE --> COMPACT_EPISODE["CompactEpisodeData"]
    
    GRID2OP --> PLOTGRID["PlotGrid"]
    GRID2OP --> DOWNLOAD["Download"]
    GRID2OP --> GYMCOMPAT["gym_compat"]
    
    PLOTGRID --> BASE_PLOT["BasePlot"]
    PLOTGRID --> PLOT_MATPLOT["PlotMatplot"]
    PLOTGRID --> PLOT_PLOTLY["PlotPlotly"]
```

### Public API Exports

Each module exports specific classes and functions through its `__init__.py` file:

**Episode Module:**
- `EpisodeData` - Core episode data structure
- `CompactEpisodeData` - Memory-efficient episode storage
- `EpisodeReplay` - Episode replay functionality (optional)

**PlotGrid Module:**
- `BasePlot` - Base plotting interface
- `PlotMatplot` - Matplotlib-based plotting (optional)
- `PlotPlotly` - Plotly-based plotting (optional)
- Color and type constants for visualization

Sources: [grid2op/Episode/__init__.py:1-12](), [grid2op/PlotGrid/__init__.py:1-32]()

## Key Classes and Functions

### Environment Management

The environment management system provides the primary interface for creating and configuring Grid2Op environments.

```mermaid
graph TD
    ENV_FACTORY["Environment Factory"]
    
    ENV_FACTORY --> MAKE_MAIN["make()"]
    ENV_FACTORY --> MAKE_FROM_PATH["make_from_dataset_path()"]
    ENV_FACTORY --> VALIDATION["Parameter Validation"]
    ENV_FACTORY --> DOWNLOAD_SYSTEM["Download System"]
    
    MAKE_MAIN --> ENV_RESOLUTION["Environment Resolution"]
    ENV_RESOLUTION --> LOCAL_CHECK["Local Environment Check"]
    ENV_RESOLUTION --> REMOTE_DOWNLOAD["Remote Download"]
    ENV_RESOLUTION --> TEST_ENV["Test Environment"]
    
    MAKE_FROM_PATH --> DIRECT_LOAD["Direct Path Loading"]
    VALIDATION --> PARAM_CHECK["Parameter Checking"]
    DOWNLOAD_SYSTEM --> CACHE_MGMT["Cache Management"]
    
    LOCAL_CHECK --> ENV_INSTANCE["Environment Instance"]
    REMOTE_DOWNLOAD --> ENV_INSTANCE
    TEST_ENV --> ENV_INSTANCE
    DIRECT_LOAD --> ENV_INSTANCE
```

### Runner System

The `Runner` class orchestrates simulation execution and provides batch processing capabilities.

**Key Functions:**
- `runner.run(nb_episode, nb_process, path_save)` - Execute simulation
- `runner.run_one_episode()` - Run single episode
- Constructor parameters for customization

**Runner Configuration:**
- `init_grid_path` - Path to grid configuration
- `path_chron` - Path to chronics data
- `parameters_path` - Path to parameters
- `backendClass` - Backend implementation
- `agentClass` - Agent implementation
- `rewardClass` - Reward function
- `observationClass` - Observation class
- `legalActClass` - Legal action checker

Sources: [grid2op/main.py:48-62]()

### Cache Management API

Grid2Op provides functions for managing the local environment cache:

```mermaid
graph LR
    CACHE_API["Cache Management API"]
    
    CACHE_API --> GET_DIR["get_current_local_dir()"]
    CACHE_API --> CHANGE_DIR["change_local_dir()"]
    CACHE_API --> LIST_LOCAL["list_available_local_env()"]
    CACHE_API --> LIST_REMOTE["list_available_remote_env()"]
    CACHE_API --> UPDATE_ENV["update_env()"]
    
    GET_DIR --> CURRENT_PATH["Current Cache Path"]
    CHANGE_DIR --> NEW_PATH["Updated Cache Path"]
    LIST_LOCAL --> LOCAL_ENVS["Local Environment List"]
    LIST_REMOTE --> REMOTE_ENVS["Remote Environment List"]
    UPDATE_ENV --> UPDATED_ENV["Updated Environment"]
```

**Cache Functions:**
- `get_current_local_dir()` - Returns current cache directory
- `change_local_dir(new_path)` - Changes cache directory location  
- `list_available_local_env()` - Lists locally available environments
- `list_available_remote_env()` - Lists remotely available environments
- `update_env(env_name)` - Updates specific environment

Sources: [docs/makeenv.rst:105-128]()

### Error Handling and Validation

The API includes comprehensive error handling and validation:

- `EnvError` - Raised when environment creation fails
- Parameter validation for all configuration options
- Network connectivity checks for remote operations
- Path validation for local operations

**Security Considerations:**
- The `grid2op.make()` function can execute arbitrary code
- Only use trusted environment sources
- Validate paths and parameters before use

Sources: [docs/makeenv.rst:36-39](), [docs/makeenv.rst:101]()