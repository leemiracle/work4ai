<!-- source: DeepWiki mcp.deepwiki.com · repo mujocolab/mjlab · extra page Testing · fetched 2026-12-07 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [README.md](README.md)
- [RELEASING.md](RELEASING.md)
- [docs/index.rst](docs/index.rst)
- [docs/source/installation.rst](docs/source/installation.rst)
- [notebooks/create_new_task.ipynb](notebooks/create_new_task.ipynb)
- [notebooks/demo.ipynb](notebooks/demo.ipynb)
- [src/mjlab/rl/vecenv_wrapper.py](src/mjlab/rl/vecenv_wrapper.py)
- [tests/smoke_test.py](tests/smoke_test.py)
- [tests/test_notebooks.py](tests/test_notebooks.py)
- [tests/test_observation_nan_handling.py](tests/test_observation_nan_handling.py)
- [tests/test_task_configs.py](tests/test_task_configs.py)
- [tests/test_tracking_task.py](tests/test_tracking_task.py)
- [tests/test_velocity_task.py](tests/test_velocity_task.py)

</details>



Testing in `mjlab` is designed to ensure the integrity of the GPU-accelerated simulation, the correctness of the manager-based MDP abstractions, and the stability of the public API. The suite leverages `pytest` and integrates with GitHub Actions for automated validation across multiple Python versions.

## Test Framework and Execution

### Running Tests

The test suite is located in the `tests/` directory at the repository root. It uses `pytest` markers to distinguish between fast unit tests and slow integration tests.

**Standard Test Commands:**

| Command | Purpose |
|---------|---------|
| `uv run pytest` | Run the full test suite [.github/workflows/ci.yml:72-72]() |
| `make test` | Alias for running the full test suite [Makefile:26-28]() |
| `make test-fast` | Run tests excluding those marked as `@pytest.mark.slow` [Makefile:30-32]() |
| `make test-cpu` | Force CPU-only execution for environments without GPUs [Makefile:34-36]() |
| `uv run pytest tests/<file>.py` | Run a specific test file |

### Test Philosophy

The development workflow emphasizes targeted testing and type safety:
- **No Test Classes:** Tests should use functions and fixtures rather than classes to remain lightweight.
- **Efficiency:** Favor targeted tests over exhaustive edge-case coverage to maintain fast iteration.
- **Type Checking:** All code must pass `pyright` and `ty check` before being considered stable [.github/workflows/ci.yml:79-110]().
- **Smoke Testing:** Packaging integrity is verified by installing built wheels in isolated environments and running a minimal simulation loop [RELEASING.md:23-26]().

Sources: [.github/workflows/ci.yml:1-110](), [Makefile:26-44](), [RELEASING.md:1-26]()

---

## Notebook and API Integrity

To prevent "API rot" where public symbols are renamed but documentation or tutorials remain outdated, `mjlab` includes specialized tests that parse Jupyter notebooks.

### Notebook Import Validation

The `test_notebooks.py` suite validates that all code cells in the `notebooks/` directory only import symbols that actually exist in the current `mjlab` package.

**Validation Logic:**
1. **Extraction:** It extracts Python source from `.ipynb` JSON, handling `%%writefile` magics and stripping shell escapes.
2. **Filtering:** It identifies modules the notebook creates itself (e.g., custom CartPole robots in `create_new_task.ipynb`) and skips them to avoid false negatives [notebooks/create_new_task.ipynb:181-187]().
3. **Resolution:** It uses `importlib` to verify that every `from mjlab... import X` statement resolves to a valid attribute in the installed package.

```mermaid
graph TD
    subgraph NotebookValidation["test_notebook_mjlab_imports_resolve"]
        Parse["json.loads(notebook)"]
        Extract["_extract_python_source()"]
        Collect["_collect_mjlab_imports()"]
        Verify["importlib.import_module()"]
    end

    Parse --> Extract
    Extract -->|Strip % and !| Collect
    Collect -->|Filter self-written| Verify
    Verify -->|hasattr(mod, name)| Result{"Pass/Fail"}
```

Sources: [notebooks/create_new_task.ipynb:1-187](), [tests/test_notebooks.py:1-10]()

---

## Task Configuration Integrity

The test suite validates that registered tasks follow specific patterns for training and evaluation (play mode). This is primarily handled via `load_env_cfg` which applies modifications based on the `play` flag.

### Play vs. Training Mode Validation

The suite ensures that `load_env_cfg(task_id, play=True)` correctly modifies the environment for evaluation, such as disabling curriculum learning on rough terrain [tests/test_velocity_task.py:144-163]().

| Feature | Training Mode | Play Mode |
|---------|---------------|-----------|
| **Terrain Curriculum** | Enabled for rough tasks [tests/test_velocity_task.py:138-141]() | Disabled [tests/test_velocity_task.py:160-163]() |
| **Sensors** | Required (e.g. `feet_ground_contact`) [tests/test_velocity_task.py:62-67]() | Same as training |
| **Action Scale** | Specific to robot (e.g. `G1_ACTION_SCALE`) [tests/test_velocity_task.py:178-180]() | Same as training |

```mermaid
graph TD
    Registry["mjlab.tasks.registry.load_env_cfg"]
    
    subgraph ModeSelection["Mode Selection"]
        TrainMode["Training Mode<br/>(play=False)"]
        PlayMode["Play Mode<br/>(play=True)"]
    end
    
    Registry --> TrainMode
    Registry --> PlayMode
    
    TrainMode --> TrainCfg["ManagerBasedRlEnvCfg<br/>- curriculum: True<br/>- sensors: Required"]
    PlayMode --> PlayCfg["ManagerBasedRlEnvCfg<br/>- curriculum: False<br/>- sensors: Required"]
```

Sources: [tests/test_velocity_task.py:41-180](), [tests/test_task_configs.py:1-10]()

---

## Smoke Testing and Packaging

Before a release, `mjlab` performs a "smoke test" to ensure the package can be imported and a basic environment can be instantiated without an NVIDIA GPU (using `device="cpu"`).

### Basic Functionality Test
The `smoke_test.py` script attempts to initialize a `ManagerBasedRlEnv` using a standard configuration like `unitree_go1_flat_env_cfg` [tests/smoke_test.py:17-26]().

**Verification Steps:**
1. Redirect `stdout`/`stderr` to suppress environment initialization logs [tests/smoke_test.py:23-23]().
2. Initialize `ManagerBasedRlEnv` on `cpu` [tests/smoke_test.py:24-24]().
3. Verify simulation time starts at `0.0` [tests/smoke_test.py:25-25]().
4. Close environment to release resources [tests/smoke_test.py:26-26]().

Sources: [tests/smoke_test.py:1-37](), [.github/workflows/release.yml:29-36]()

---

## Continuous Integration (CI)

The project uses GitHub Actions to run the test suite across multiple Python versions (3.10 to 3.13) [.github/workflows/ci.yml:42-47]().

### CI Pipeline Architecture

The CI pipeline is split into several primary jobs to ensure code quality and runtime stability:

1. **Lint-Format:** Uses `ruff` to verify code style and formatting [.github/workflows/ci.yml:27-40]().
2. **Tests:** Runs `pytest` using the `cpu` extra. This ensures core logic (math, configuration, state transforms) works even on runners without an NVIDIA GPU [.github/workflows/ci.yml:42-77]().
3. **Pyright:** Performs thorough static type checking [.github/workflows/ci.yml:79-93]().
4. **Ty-Check:** Runs `ty check`, providing a secondary layer of type validation [.github/workflows/ci.yml:95-109]().
5. **Stubs:** Regenerates MuJoCo type stubs and verifies they match the committed version [.github/workflows/ci.yml:111-130]().

### Performance Optimization

To minimize test latency, the CI pipeline implements kernel caching:
- **Warp Kernel Cache:** Compiled MuJoCo-Warp kernels are cached using `actions/cache`. The cache key is tied to `uv.lock` and the `mjlab` source code, ensuring kernels are only recompiled when dependencies or logic change [.github/workflows/ci.yml:63-69]().

```mermaid
graph LR
    subgraph CI_Pipeline["GitHub Actions (.github/workflows/ci.yml)"]
        Lint["Lint & Format<br/>(ruff)"]
        Type["Type Check<br/>(pyright & ty)"]
        Test["Unit Tests<br/>(pytest --extra cpu)"]
        Stubs["Stub Verification<br/>(generate_mujoco_stubs.sh)"]
    end

    Cache[("Warp Kernel Cache")]
    Test <--> Cache
    
    Lint --> Type
    Type --> Test
    Test --> Stubs
```

Sources: [.github/workflows/ci.yml:1-130](), [Makefile:1-44]()

---

