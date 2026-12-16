<!-- source: DeepWiki mcp.deepwiki.com · repo HumanCompatibleAI/imitation · page 6 Infrastructure and Development · fetched 2026-11-13 -->

# Infrastructure and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [Dockerfile](Dockerfile)
- [ci/Xdummy-entrypoint.py](ci/Xdummy-entrypoint.py)
- [ci/build_and_activate_venv.sh](ci/build_and_activate_venv.sh)
- [runners/build_push_image.sh](runners/build_push_image.sh)
- [runners/launch_docker-dev.sh](runners/launch_docker-dev.sh)
- [setup.py](setup.py)
- [tests/conftest.py](tests/conftest.py)

</details>



This page covers the build system, continuous integration, containerization, and testing infrastructure that supports development and deployment of the imitation learning library. For information about the training scripts and execution system, see [Training and Execution](#5). For documentation generation and maintenance, see [Documentation System](#6.3).

## Build System and Packaging

The library uses a sophisticated packaging system built around `setup.py` with dynamic versioning, multiple dependency sets, and cross-platform support.

### Package Configuration

The core package configuration in [setup.py:180-265]() defines the library metadata, dependencies, and entry points:

```mermaid
graph TD
    setuppy["setup.py"] --> metadata["Package Metadata<br/>name, description, author"]
    setuppy --> deps["Dependencies"]
    setuppy --> entry["Entry Points"]
    setuppy --> versioning["Dynamic Versioning"]
    
    deps --> install_req["install_requires<br/>Core dependencies"]
    deps --> extras["extras_require"]
    
    extras --> dev_req["dev: Development tools"]
    extras --> test_req["test: Testing framework"] 
    extras --> docs_req["docs: Documentation"]
    extras --> parallel_req["parallel: Ray Tune"]
    extras --> atari_req["atari: Atari environments"]
    extras --> mujoco_req["mujoco: MuJoCo environments"]
    
    entry --> console_scripts["Console Scripts"]
    console_scripts --> eval_script["imitation-eval-policy"]
    console_scripts --> parallel_script["imitation-parallel"]
    console_scripts --> train_scripts["imitation-train-*"]
    
    versioning --> scm["setuptools_scm"]
    scm --> get_version["get_version()"]
    scm --> get_local_version["get_local_version()"]
```

**Sources:** [setup.py:180-265](), [setup.py:105-178]()

### Dependency Management

The package defines multiple requirement sets for different use cases:

| Requirement Set | Purpose | Key Dependencies |
|-----------------|---------|------------------|
| `install_requires` | Core runtime dependencies | gymnasium, torch, stable-baselines3, sacred |
| `TESTS_REQUIRE` | Testing and quality assurance | pytest, black, flake8, mypy, coverage |
| `DOCS_REQUIRE` | Documentation generation | sphinx, furo, myst-nb |
| `PARALLEL_REQUIRE` | Distributed execution | ray[debug,tune] |
| `ATARI_REQUIRE` | Atari environment support | seals[atari] |

**Sources:** [setup.py:16-79](), [setup.py:197-234]()

### Dynamic Versioning System

The package uses a custom versioning scheme that handles development builds using git commit hashes:

```mermaid
graph LR
    git_repo["Git Repository"] --> setuptools_scm["setuptools_scm"]
    setuptools_scm --> version_obj["ScmVersion Object"]
    
    version_obj --> exact_check{"Exact Tag?"}
    exact_check -->|Yes| tagged_version["format_with('{tag}')"]
    exact_check -->|No| dev_version["Development Version"]
    
    dev_version --> commit_hash["Node: Commit Hash"]
    commit_hash --> hex_to_dec["Convert hex to decimal"]
    hex_to_dec --> final_format["{guessed}.dev{node}"]
    
    version_obj --> dirty_check{"Dirty Tree?"}
    dirty_check -->|Yes| local_suffix["+d{timestamp}"]
    dirty_check -->|No| no_local["No local version"]
```

**Sources:** [setup.py:105-178]()

## CI/CD Pipeline

The continuous integration system uses CircleCI with multiple executors and comprehensive testing across platforms.

### Pipeline Architecture

```mermaid
graph TB
    subgraph "CircleCI Executors"
        unit_test_linux["unit-test-linux<br/>xlarge, 8 CPUs"]
        static_xlarge["static-analysis-xlarge<br/>xlarge, 8 CPUs"]  
        static_medium["static-analysis-medium<br/>medium, 2 CPUs"]
    end
    
    subgraph "Quality Assurance Jobs"
        lint["lint<br/>shellcheck, flake8, black, isort"]
        doctest["doctest<br/>sphinx doctest"]
        type_check["type<br/>pytype, mypy"]
    end
    
    subgraph "Testing Jobs"
        unit_linux["unit-test-linux<br/>pytest with coverage"]
        unit_macos["unit-test-macos<br/>pytest parallel shards"]
        unit_windows["unit-test-windows<br/>pytest on Windows"]
    end
    
    subgraph "Infrastructure"
        docker_creds["docker-hub-creds<br/>Context"]
        dependencies["dependencies-*<br/>Commands"]
        cache_system["Cache System<br/>pytest, venv, lfs"]
    end
    
    docker_creds --> lint
    docker_creds --> doctest  
    docker_creds --> type_check
    docker_creds --> unit_linux
    
    dependencies --> lint
    dependencies --> unit_linux
    dependencies --> unit_macos
    dependencies --> unit_windows
    
    cache_system --> unit_linux
    cache_system --> unit_macos
    cache_system --> unit_windows
```

**Sources:** [.circleci/config.yml:425-442](), [.circleci/config.yml:16-43]()

### Caching Strategy

The CI system implements multi-layer caching to optimize build times:

| Cache Type | Key Pattern | Contents |
|------------|-------------|----------|
| Virtual Environment | `v8linux-dependencies-{setup.py checksum}` | Python packages |
| Git LFS | `v1-lfscache-{.lfs-assets-id checksum}` | Large files |
| Pytest Cache | `v7-pytest-cache-{arch}-{setup.py checksum}` | Expert policies, test data |

**Sources:** [.circleci/config.yml:66-78](), [.circleci/config.yml:54-63](), [.circleci/config.yml:211-227]()

### Cross-Platform Testing

```mermaid
graph LR
    subgraph "Linux Testing"
        linux_docker["Docker Container<br/>humancompatibleai/imitation:base"]
        linux_deps["dependencies-linux<br/>Command"]
        linux_test["pytest -n 8<br/>Parallel execution"]
    end
    
    subgraph "macOS Testing" 
        macos_brew["Homebrew Packages<br/>coreutils, parallel"]
        macos_deps["dependencies-macos<br/>Command"]  
        macos_shard["CircleCI Test Splitting<br/>2 parallel shards"]
    end
    
    subgraph "Windows Testing"
        win_choco["Chocolatey Packages<br/>python, ffmpeg, openssl"]
        win_deps["dependencies-windows<br/>PowerShell"]
        win_test["pytest -n auto<br/>PowerShell execution"]
    end
    
    linux_docker --> linux_deps --> linux_test
    macos_brew --> macos_deps --> macos_shard  
    win_choco --> win_deps --> win_test
```

**Sources:** [.circleci/config.yml:327-357](), [.circleci/config.yml:359-382](), [.circleci/config.yml:385-423]()

## Docker Infrastructure

The containerization system uses multi-stage builds to optimize for different use cases.

### Multi-Stage Build Architecture

```mermaid
graph TB
    subgraph "Dockerfile Stages"
        base["base<br/>FROM nvidia/cuda:11.8.0"]
        python_req["python-req<br/>FROM base"]
        full["full<br/>FROM python-req"]
    end
    
    subgraph "Base Stage Components"
        base --> system_deps["System Dependencies<br/>build-essential, git, python3.8"]
        base --> gl_libs["OpenGL Libraries<br/>libgl1-mesa, libosmesa6"]
        base --> xserver["X Server Setup<br/>xpra, xorg"]
        base --> entrypoint["Xdummy-entrypoint.py<br/>X server wrapper"]
    end
    
    subgraph "Python-Req Stage"
        python_req --> venv_setup["Virtual Environment<br/>/venv"]
        python_req --> pip_deps["Python Dependencies<br/>pip install .[docs,parallel,test]"]
    end
    
    subgraph "Full Stage"  
        full --> code_copy["Copy Source Code"]
        full --> wheel_build["Build Wheel<br/>python setup.py bdist_wheel"]
        full --> install["Install Package<br/>pip install dist/imitation-*.whl"]
    end
    
    subgraph "Build Scripts"
        build_script["build_push_image.sh"]
        launch_script["launch_docker-dev.sh"]
    end
    
    build_script --> base
    build_script --> python_req
    launch_script --> python_req
```

**Sources:** [Dockerfile:1-85](), [runners/build_push_image.sh:50-63](), [runners/launch_docker-dev.sh:36-56]()

### X Server Configuration

The Docker setup includes headless rendering capabilities for environments that require graphics:

```mermaid
graph LR
    xdummy_script["Xdummy-entrypoint.py"] --> xorg_start["Start Xorg Server<br/>:0 display"]
    xorg_start --> display_env["Set DISPLAY=:0<br/>Environment variable"]
    display_env --> exec_command["Execute wrapped command<br/>os.execvpe()"]
    
    xorg_config["xorg.conf<br/>Dummy configuration"] --> xorg_start
    dockerfile_copy["COPY ci/Xdummy-entrypoint.py"] --> xdummy_script
```

**Sources:** [ci/Xdummy-entrypoint.py:15-49](), [Dockerfile:49-51]()

## Testing Framework

The testing infrastructure provides fixtures, parallel execution, and cross-platform compatibility.

### Test Configuration and Fixtures

```mermaid
graph TB
    subgraph "conftest.py Fixtures"
        cartpole_venv["cartpole_venv<br/>@pytest.fixture"]
        custom_logger["custom_logger<br/>@pytest.fixture"] 
        rng_fixture["rng<br/>@pytest.fixture"]
        torch_config["torch_single_threaded<br/>@pytest.fixture(autouse=True)"]
    end
    
    subgraph "Environment Setup"
        cartpole_venv --> vec_env["VecEnv creation<br/>util.make_vec_env()"]
        vec_env --> rollout_wrapper["RolloutInfoWrapper<br/>Post-wrapper"]
        cartpole_venv --> param_n_envs["Parametrized: 1, 4 envs"]
    end
    
    subgraph "Global Configuration"
        torch_config --> single_thread["torch.set_num_threads(1)<br/>torch.set_num_interop_threads(1)"]
        single_thread --> parallel_testing["Enable parallel test execution<br/>pytest -n auto"]
    end
    
    subgraph "Utilities"
        custom_logger --> hierarchical["HierarchicalLogger<br/>logger.configure()"]
        rng_fixture --> numpy_rng["np.random.default_rng(seed=0)<br/>Deterministic randomness"]
    end
```

**Sources:** [tests/conftest.py:15-48](), [tests/conftest.py:26-38]()

### Build Environment Setup

The virtual environment creation process is standardized across platforms:

```mermaid
graph LR
    build_script["build_and_activate_venv.sh"] --> params["Parse parameters<br/>venv_path, python_version"]
    params --> create_venv["virtualenv -p {python_version}<br/>{venv_path}"]
    create_venv --> activate["source {venv_path}/bin/activate"]
    activate --> upgrade_pip["pip install --upgrade pip"]
    
    upgrade_pip --> platform_check{"Platform check<br/>$OSTYPE"}
    platform_check -->|"linux-gnu"| torch_cpu["pip install torch<br/>--index-url CPU version"]
    platform_check -->|"other"| skip_torch["Skip torch pre-install"]
    
    torch_cpu --> install_deps["pip install .[docs,parallel,test]"]
    skip_torch --> install_deps
```

**Sources:** [ci/build_and_activate_venv.sh:9-35]()

## Development Workflows

The infrastructure supports various development workflows through Docker and local development scripts.

### Docker Development Environment

```mermaid
graph TB
    subgraph "Development Containers"
        python_req_image["humancompatibleai/imitation:python-req<br/>Base development image"]
        local_mount["Volume Mount<br/>-v ${IMIT_LOCAL_MNT}:/imitation"]
        dev_install["pip install -e .[docs,parallel,test]<br/>Development mode installation"]
    end
    
    subgraph "Launch Script Flow"
        launch_script["launch_docker-dev.sh"] --> parse_args["Parse arguments<br/>--pull flag"]
        parse_args --> pull_check{"Pull image?"}
        pull_check -->|Yes| docker_pull["docker pull image"]
        pull_check -->|No| skip_pull["Use local image"]
        
        docker_pull --> run_container["docker run -it --rm --init"]
        skip_pull --> run_container
        run_container --> mount_code["Mount local code"]
        mount_code --> dev_install
    end
    
    subgraph "Build and Push Workflow"
        build_push_script["build_push_image.sh"] --> target_selection["Select build targets<br/>base, python-req"]
        target_selection --> docker_build["docker build --target {stage}"]
        docker_build --> push_check{"Push flag set?"}
        push_check -->|Yes| docker_push["docker push image"]
        push_check -->|No| local_only["Local build only"]
    end
```

**Sources:** [runners/launch_docker-dev.sh:36-56](), [runners/build_push_image.sh:45-63]()

### Quality Assurance Integration

The development workflow integrates multiple quality assurance tools:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| `black` | Code formatting | [setup.py:28]() |
| `flake8` | Linting and style checks | [setup.py:34-40]() |
| `mypy` | Static type checking | [setup.py:47]() |
| `pytype` | Additional type analysis | [setup.py:20]() |
| `pytest` | Test execution | [setup.py:49-53]() |
| `coverage` | Test coverage analysis | [setup.py:29-30]() |

**Sources:** [setup.py:26-63](), [.circleci/config.yml:263-326]()

---

