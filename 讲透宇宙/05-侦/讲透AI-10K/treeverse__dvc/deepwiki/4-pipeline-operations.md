<!-- source: DeepWiki mcp.deepwiki.com · repo treeverse/dvc · page 4 Pipeline Operations · fetched 2026-11-19 -->

# Pipeline Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [dvc/output.py](dvc/output.py)
- [dvc/repo/index.py](dvc/repo/index.py)
- [dvc/repo/reproduce.py](dvc/repo/reproduce.py)
- [dvc/repo/run.py](dvc/repo/run.py)
- [dvc/repo/stage.py](dvc/repo/stage.py)
- [dvc/stage/__init__.py](dvc/stage/__init__.py)
- [dvc/stage/run.py](dvc/stage/run.py)
- [pyproject.toml](pyproject.toml)
- [tests/func/test_commit.py](tests/func/test_commit.py)
- [tests/func/test_lockfile.py](tests/func/test_lockfile.py)
- [tests/func/test_repo_index.py](tests/func/test_repo_index.py)
- [tests/func/test_stage.py](tests/func/test_stage.py)
- [tests/func/test_stage_load.py](tests/func/test_stage_load.py)
- [tests/unit/repo/test_repo.py](tests/unit/repo/test_repo.py)
- [tests/unit/repo/test_reproduce.py](tests/unit/repo/test_reproduce.py)
- [tests/unit/stage/test_run.py](tests/unit/stage/test_run.py)

</details>



This page provides an overview of DVC's pipeline definition and execution capabilities. It covers the core concepts, stage types, execution mechanisms, and state management that enable DVC to track and reproduce computational workflows.

For specific operations, see:
- [Adding and Tracking Data](#4.1) for `dvc add` operations
- [Importing Data](#4.2) for `dvc import` and `dvc import-url` operations  
- [Running and Reproducing Pipelines](#4.3) for `dvc run` and `dvc reproduce` operations
- [External Repository Integration](#4.4) for working with external repositories

For information about the underlying stage and output abstractions, see [Stage and Output System](#2.2). For stage collection and dependency graph construction, see [Index and Graph System](#2.3).

## Core Concepts

DVC pipelines are composed of **stages** that define computational steps with their inputs (**dependencies**) and outputs. The pipeline system tracks these relationships to enable reproduction, caching, and change detection.

### Stage-Dependency-Output Model

```mermaid
graph LR
    subgraph "Stage Components"
        Stage["Stage<br/>(dvc/stage/__init__.py)"]
        Cmd["cmd: str<br/>Command to execute"]
        Deps["deps: list[Dependency]<br/>Input dependencies"]
        Outs["outs: list[Output]<br/>Output artifacts"]
    end
    
    subgraph "Dependency Types"
        FileDep["File/Directory<br/>Dependency"]
        ParamsDep["ParamsDependency<br/>Parameter files"]
        RepoDep["RepoDependency<br/>External DVC repos"]
    end
    
    subgraph "Output Types"
        CachedOut["Cached Output<br/>cache=true"]
        MetricOut["Metric Output<br/>metric=true"]
        PlotOut["Plot Output<br/>plot=true"]
        PersistOut["Persist Output<br/>persist=true"]
    end
    
    Stage --> Cmd
    Stage --> Deps
    Stage --> Outs
    
    Deps --> FileDep
    Deps --> ParamsDep
    Deps --> RepoDep
    
    Outs --> CachedOut
    Outs --> MetricOut
    Outs --> PlotOut
    Outs --> PersistOut
```

Sources: [dvc/stage/__init__.py:129-165](), [dvc/output.py:281-309](), [dvc/dependency/__init__.py]()

### Stage States

A stage can be in various states that determine whether it needs to be executed:

| State | Description | Detection Method |
|-------|-------------|------------------|
| **Changed** | Stage definition, dependencies, or outputs have changed | `Stage.changed()` [dvc/stage/__init__.py:361-373]() |
| **Frozen** | Stage is locked and will not be reproduced | `Stage.frozen` attribute [dvc/stage/__init__.py:159]() |
| **Callback** | Stage runs on every reproduction (no deps/outs) | `Stage.is_callback` [dvc/stage/__init__.py:244-249]() |
| **Cached** | Stage results are available in run cache | `RunCache.restore()` [dvc/stage/run.py:174]() |

Sources: [dvc/stage/__init__.py:301-373](), [dvc/stage/run.py:166-183]()

## Stage Types

DVC supports two primary stage types with different purposes and storage formats:

### Stage Type Comparison

```mermaid
graph TB
    subgraph "Stage Type Hierarchy"
        BaseStage["Stage<br/>(dvc/stage/__init__.py:129)"]
        SingleStage["Stage<br/>Single-stage files (.dvc)"]
        PipelineStage["PipelineStage<br/>Pipeline files (dvc.yaml)"]
    end
    
    subgraph "File Formats"
        DvcFile[".dvc files<br/>SingleStageFile"]
        YamlFile["dvc.yaml<br/>ProjectFile"]
        LockFile["dvc.lock<br/>Lockfile"]
    end
    
    subgraph "Stage Characteristics"
        DataSource["Data Source<br/>cmd=None"]
        Computational["Computational<br/>cmd!=None"]
        Import["Import<br/>1 dep, 1 out, no cmd"]
    end
    
    BaseStage --> SingleStage
    BaseStage --> PipelineStage
    
    SingleStage --> DvcFile
    PipelineStage --> YamlFile
    YamlFile --> LockFile
    
    BaseStage --> DataSource
    BaseStage --> Computational
    DataSource --> Import
```

Sources: [dvc/stage/__init__.py:129](), [dvc/stage/params.py](), [dvc/dvcfile.py]()

### Data Source Stages

Data source stages are created by `dvc add`, `dvc import`, or `dvc import-url` and have no command. They track data artifacts without defining how to generate them.

**Key properties:**
- `Stage.is_data_source` returns `True` when `cmd is None` [dvc/stage/__init__.py:239-241]()
- `Stage.is_import` identifies import-specific stages [dvc/stage/__init__.py:252-254]()
- Stored in `.dvc` files for `dvc add` operations
- Do not compute stage MD5 for simple `dvc add` [dvc/stage/__init__.py:483-490]()

### Computational Stages

Computational stages execute commands and define how outputs are generated from dependencies. Created by `dvc run` or defined in `dvc.yaml`.

**Key properties:**
- Have a `cmd` field defining the command to execute
- Support run caching for reproducibility [dvc/stage/run.py:166-183]()
- Compute stage MD5 from stage definition [dvc/stage/utils.py:compute_md5]()
- Can have multiple dependencies and outputs

Sources: [dvc/stage/__init__.py:239-249](), [dvc/stage/run.py:139-183]()

## Pipeline Definition

Pipelines are defined in two file formats, each serving different use cases:

### File Format Structure

**SingleStageFile (.dvc files):**
```yaml
# Generated by dvc add or dvc import-url
outs:
- path: data.csv
  md5: 5d41402abc4b2a76b9719d911017c592
  size: 1234
```

**ProjectFile (dvc.yaml + dvc.lock):**
```yaml
# dvc.yaml - stage definitions
stages:
  preprocess:
    cmd: python preprocess.py
    deps:
    - raw_data.csv
    outs:
    - processed_data.csv
    
# dvc.lock - execution state
stages:
  preprocess:
    cmd: python preprocess.py
    deps:
    - path: raw_data.csv
      md5: abc123...
    outs:
    - path: processed_data.csv
      md5: def456...
```

Sources: [dvc/dvcfile.py](), [tests/func/test_lockfile.py:18-24]()

### Stage Creation Flow

```mermaid
sequenceDiagram
    participant User
    participant StageLoad["StageLoad<br/>(dvc/repo/stage.py)"]
    participant CreateStage["create_stage()<br/>(dvc/stage/__init__.py)"]
    participant Stage["Stage/PipelineStage"]
    participant DvcFile["DvcFile"]
    
    User->>StageLoad: create(cmd, deps, outs)
    StageLoad->>CreateStage: create_stage(cls, repo, path, **kwargs)
    CreateStage->>CreateStage: validate paths and arguments
    CreateStage->>CreateStage: fill_stage_outputs()
    CreateStage->>CreateStage: fill_stage_dependencies()
    CreateStage->>CreateStage: check_circular_dependency()
    CreateStage->>Stage: __init__(repo, path, cmd, deps, outs)
    Stage-->>StageLoad: stage instance
    StageLoad->>DvcFile: stage.dump()
    DvcFile-->>User: stage persisted
```

Sources: [dvc/repo/stage.py:146-199](), [dvc/stage/__init__.py:83-102](), [dvc/stage/utils.py:fill_stage_outputs]()

## Pipeline Execution

Pipeline execution involves running stages, saving their state, and managing output artifacts.

### Stage Execution Lifecycle

```mermaid
stateDiagram-v2
    [*] --> ValidateStage
    ValidateStage --> CheckCache: Run cache enabled
    ValidateStage --> RemoveOutputs: No cache / force
    
    CheckCache --> RestoreFromCache: Cache hit
    CheckCache --> RemoveOutputs: Cache miss
    
    RestoreFromCache --> [*]: Skip execution
    
    RemoveOutputs --> ExecuteCommand
    ExecuteCommand --> SaveDependencies
    SaveDependencies --> SaveOutputs
    SaveOutputs --> CommitToCache: cache=true
    SaveOutputs --> ComputeMD5: cache=false
    
    CommitToCache --> UpdateStageFile
    ComputeMD5 --> UpdateStageFile
    
    UpdateStageFile --> [*]
```

Sources: [dvc/stage/__init__.py:586-625](), [dvc/stage/run.py:166-183]()

### Run Operation

The `Stage.run()` method orchestrates execution: [dvc/stage/__init__.py:586-625]()

1. **Remove existing outputs** (if not frozen/persistent) [dvc/stage/__init__.py:376-384]()
2. **Sync imports** for import stages [dvc/stage/__init__.py:598-599]()
3. **Execute command** for computational stages [dvc/stage/__init__.py:600-601]()
4. **Save stage state** (dependencies and outputs) [dvc/stage/__init__.py:492-526]()
5. **Commit outputs to cache** [dvc/stage/__init__.py:548-561]()

**Command execution details** [dvc/stage/run.py:139-154]():
```python
def cmd_run(stage, dry=False, run_env=None):
    logger.info("Running stage '%s':", stage.addressing)
    commands = _enforce_cmd_list(stage.cmd)
    kwargs = prepare_kwargs(stage, run_env=run_env)
    executable = get_executable()  # Shell to use
    
    for cmd in commands:
        display_command(cmd)
        if not dry:
            _run(executable, cmd, **kwargs)
```

Sources: [dvc/stage/run.py:78-154](), [dvc/stage/__init__.py:586-625]()

### Output Saving and Caching

Output saving involves computing hashes and transferring data to cache:

```mermaid
graph TD
    SaveOut["Output.save()<br/>(dvc/output.py:682-728)"]
    Build["build()<br/>Compute hashes"]
    Cache["Transfer to Cache<br/>otransfer()"]
    Ignore["Add to .gitignore"]
    
    SaveOut --> Ignore
    SaveOut --> Build
    Build --> Cache
    
    Build --> CheckEmpty["Check if empty<br/>warn if so"]
    Build --> VerifyMetric["verify_metric()<br/>for metrics"]
    Build --> BuildODB["_build(cache, path, fs)"]
    
    BuildODB --> ComputeHashes["Compute MD5/etag<br/>dvc_data.hashfile.build"]
    ComputeHashes --> TreeDigest["tree.digest()<br/>for directories"]
    
    Cache --> LinkToWorkspace["Checkout/relink<br/>if needed"]
```

Sources: [dvc/output.py:682-728](), [dvc/output.py:538-565](), [dvc/stage/__init__.py:512-526]()

## Pipeline Reproduction

Reproduction executes stages in dependency order, respecting the pipeline graph and skipping unchanged stages.

### Reproduction Flow

```mermaid
graph TB
    ReproduceEntry["reproduce()<br/>(dvc/repo/reproduce.py:210)"]
    CollectStages["collect_stages()<br/>Target stages"]
    BuildGraph["get_active_graph()<br/>Exclude frozen stages"]
    PlanRepro["plan_repro()<br/>DFS post-order"]
    ExecuteStages["_reproduce()<br/>Execute in order"]
    
    ReproduceEntry --> CollectStages
    CollectStages --> BuildGraph
    BuildGraph --> PlanRepro
    PlanRepro --> ExecuteStages
    
    ExecuteStages --> CheckChanged{"Stage.changed()?"}
    CheckChanged -->|Yes| RunStage["Stage.reproduce()"]
    CheckChanged -->|No| SkipStage["Skip stage"]
    
    RunStage --> UpdateState["Stage.dump()"]
    RunStage --> HandleError{"Error?"}
    HandleError -->|fail| AbortRepro["Abort"]
    HandleError -->|keep-going| SkipDeps["Skip dependents"]
    HandleError -->|ignore| Continue["Continue"]
```

Sources: [dvc/repo/reproduce.py:210-248](), [dvc/repo/reproduce.py:158-206](), [dvc/repo/reproduce.py:65-109]()

### Change Detection

Stages determine if they need to run by checking multiple conditions [dvc/stage/__init__.py:301-373]():

1. **Stage definition changed** - Compare stage MD5 [dvc/stage/__init__.py:354-358]()
2. **Dependencies changed** - Check dependency status [dvc/stage/__init__.py:301-335]()
3. **Outputs changed** - Verify output state [dvc/stage/__init__.py:337-352]()

**Change detection logic:**
```python
def changed(self, allow_missing: bool = False, upstream: Optional[list] = None) -> bool:
    is_changed = (
        self.changed_stage()  # Stage definition MD5
        or self.changed_deps(allow_missing, upstream)  # Dependency state
        or self.changed_outs(allow_missing)  # Output state
    )
    return is_changed
```

Sources: [dvc/stage/__init__.py:301-373](), [dvc/output.py:599-642]()

### Execution Order Planning

The reproduction planner uses graph algorithms to determine execution order [dvc/repo/reproduce.py:65-109]():

```python
def plan_repro(
    graph: "DiGraph",
    stages: Optional[list["T"]] = None,
    pipeline: bool = False,
    downstream: bool = False,
) -> list["T"]:
    """Derive evaluation order using DFS post-order traversal."""
    import networkx as nx
    
    sub = get_subgraph(graph, stages, pipeline, downstream)
    return list(nx.dfs_postorder_nodes(sub))
```

This ensures stages run after their dependencies, enabling proper data flow through the pipeline.

Sources: [dvc/repo/reproduce.py:65-109](), [dvc/repo/graph.py]()

## Stage Collection and Loading

DVC provides flexible mechanisms to load and collect stages based on targets, supporting various selection patterns.

### Stage Collection Methods

```mermaid
graph TB
    subgraph "Collection Entry Points"
        CollectGranular["collect_granular()<br/>(dvc/repo/stage.py:361)"]
        Collect["collect()<br/>(dvc/repo/stage.py:311)"]
        LoadAll["load_all()<br/>(dvc/repo/stage.py:253)"]
        LoadOne["load_one()<br/>(dvc/repo/stage.py:286)"]
    end
    
    subgraph "Target Resolution"
        ParseTarget["parse_target()<br/>Split file:name"]
        CheckDvcYaml["Check dvc.yaml<br/>for stage name"]
        FindOutput["find_outs_by_path()<br/>Match outputs"]
        RecursiveDir["collect_inside_path()<br/>Recursive collection"]
    end
    
    subgraph "Stage Loading"
        LoadFile["load_file()<br/>DvcFile"]
        StageLoader["StageLoader<br/>Multiple stages"]
        SingleStage["SingleStageLoader<br/>.dvc files"]
    end
    
    CollectGranular --> ParseTarget
    ParseTarget --> CheckDvcYaml
    CheckDvcYaml --> FindOutput
    CheckDvcYaml --> RecursiveDir
    
    Collect --> LoadFile
    LoadAll --> LoadFile
    LoadOne --> LoadFile
    
    LoadFile --> StageLoader
    LoadFile --> SingleStage
```

Sources: [dvc/repo/stage.py:311-417](), [dvc/dvcfile.py]()

### Target Patterns

The stage collection system supports various target patterns [dvc/repo/stage.py:318-345]():

| Pattern | Example | Description |
|---------|---------|-------------|
| **Stage name** | `train` | Stage in `dvc.yaml` |
| **File path** | `foo.dvc` | Specific DVC file |
| **File:stage** | `dvc.yaml:train` | Stage in specific file |
| **Output path** | `data/processed.csv` | Find stage by output |
| **Foreach group** | `build` | All stages in foreach group |
| **Glob pattern** | `build*` | Wildcard stage matching |
| **Recursive dir** | `dir/` | All stages in directory |

Sources: [dvc/repo/stage.py:311-417](), [tests/func/test_stage_load.py:20-60]()

### Stage Collection with Dependencies

The `with_deps` flag enables collecting stages with their upstream dependencies using graph traversal [dvc/repo/stage.py:40-54]():

```python
def _collect_with_deps(stages: StageList, graph: "DiGraph") -> StageSet:
    """Collect stages and their dependencies from graph."""
    res: StageSet = set()
    for stage in stages:
        pl = list(collect_pipeline(stage, graph=graph))
        res.update(pl)
    return res
```

This is used by commands like `dvc repro --with-deps` to ensure all dependencies are available.

Sources: [dvc/repo/stage.py:40-54](), [dvc/repo/graph.py:collect_pipeline]()

## Index and Graph Integration

The `Index` class aggregates all stages and constructs dependency graphs for the repository. See [Index and Graph System](#2.3) for detailed information.

### Index Role in Pipeline Operations

```mermaid
graph LR
    subgraph "Index Construction"
        CollectFiles["collect_files()<br/>(dvc/repo/index.py:47)"]
        LoadStages["Load stages from<br/>DVC files"]
        BuildGraph["build_graph()<br/>Create DiGraph"]
    end
    
    subgraph "Index Properties"
        Stages["index.stages<br/>All stages"]
        Graph["index.graph<br/>Dependency graph"]
        OutsTrie["index.outs_trie<br/>Output lookup"]
        DataTree["index.data_tree<br/>Data index"]
    end
    
    subgraph "Pipeline Operations"
        Reproduce["reproduce()<br/>Use graph"]
        Status["status()<br/>Check stages"]
        Commit["commit()<br/>Update outputs"]
    end
    
    CollectFiles --> LoadStages
    LoadStages --> BuildGraph
    BuildGraph --> Graph
    LoadStages --> Stages
    Stages --> OutsTrie
    Stages --> DataTree
    
    Graph --> Reproduce
    Stages --> Status
    Stages --> Commit
```

Sources: [dvc/repo/index.py:47-108](), [dvc/repo/index.py:286-441]()

### Graph Construction

The dependency graph enables change detection and execution planning:

- **Nodes**: Stage objects [dvc/repo/graph.py:build_graph]()
- **Edges**: Dependency relationships (stage → dependent stage)
- **Validation**: Checks for cycles and duplicate outputs [dvc/repo/graph.py:check_acyclic]()

Sources: [dvc/repo/graph.py](), [dvc/repo/index.py:405-408]()

## Stage State Management

Stages track their state across multiple dimensions to enable change detection and caching.

### Stage Checksum

The stage MD5 is computed from its definition (excluding metadata) [dvc/stage/utils.py:compute_md5]():

```python
def compute_md5(stage: "Stage") -> Optional[str]:
    """Compute stage definition hash, excluding metadata and annotations."""
    from dvc.dvcfile import PROJECT_FILE
    
    d = stage.dumpd()
    # Remove metadata fields that don't affect execution
    d.pop(Stage.PARAM_DESC, None)
    d.pop(Stage.PARAM_META, None)
    
    # Remove annotation fields from outputs
    for out in d.get(Stage.PARAM_OUTS, []):
        for key in ANNOTATION_FIELDS:
            out.pop(key, None)
    
    return dict_md5(d)
```

Sources: [dvc/stage/utils.py:compute_md5](), [tests/func/test_stage.py:125-168]()

### Dependency and Output Status

Dependencies and outputs track their status independently:

**Output status methods** [dvc/output.py:621-642]():
- `workspace_status()` - Check if file changed on disk
- `status()` - Check workspace and cache status
- `changed_checksum()` - Compare computed vs stored hash
- `changed_cache()` - Verify cache availability

**Dependency status** [dvc/dependency/base.py]():
- Similar to outputs but focused on input changes
- Used by `Stage.changed_deps()` to determine if stage should run

Sources: [dvc/output.py:599-642](), [dvc/stage/__init__.py:301-335]()

### Lock Files

Pipeline stages store execution state in `dvc.lock` files [dvc/dvcfile.py:Lockfile]():

```yaml
schema: '2.0'
stages:
  preprocess:
    cmd: python preprocess.py
    deps:
    - path: raw_data.csv
      hash: md5
      md5: abc123...
      size: 1234
    outs:
    - path: processed_data.csv  
      hash: md5
      md5: def456...
      size: 5678
```

Lock files enable:
- Reproducibility - Exact state of dependencies/outputs
- Change detection - Compare current vs locked state
- Cache key generation - Use hashes for cache lookups

Sources: [dvc/dvcfile.py:Lockfile](), [tests/func/test_lockfile.py]()

## Error Handling

Pipeline operations include robust error handling for various failure scenarios.

### Reproduction Error Modes

The `on_error` parameter controls error handling during reproduction [dvc/repo/reproduce.py:158-206]():

| Mode | Behavior | Use Case |
|------|----------|----------|
| `fail` | Abort on first error | Default - ensure correctness |
| `keep-going` | Skip failed stage and dependents | CI/CD - get partial results |
| `ignore` | Continue despite errors | Debugging - see all failures |

```python
def _reproduce(stages, on_error: str = "fail", **kwargs):
    """Execute stages with error handling."""
    assert on_error in ("fail", "keep-going", "ignore")
    
    for stage in stages:
        try:
            ret = repro_fn(stage, **kwargs)
        except Exception as exc:
            if on_error == "fail":
                raise ReproductionError(...)
            
            # Track dependents to skip
            dependents = handle_error(graph, on_error, exc, stage)
            to_skip.update(dict.fromkeys(dependents, stage))
```

Sources: [dvc/repo/reproduce.py:158-206](), [dvc/repo/reproduce.py:135-149]()

### Stage Validation

Stage creation validates various constraints [dvc/stage/utils.py]():

- **Circular dependencies** - Prevent cycles in pipeline graph
- **Duplicate outputs** - Ensure no output conflicts
- **Path validation** - Check paths are within repository
- **External outputs** - Validate remote storage configuration

Sources: [dvc/stage/utils.py:check_circular_dependency](), [dvc/stage/utils.py:check_duplicated_arguments](), [dvc/exceptions.py:OutputDuplicationError]()

---

