<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/agents · page 8 Build System and Contributing · fetched 2026-11-13 -->

# Build System and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/overview.md](docs/overview.md)
- [pip_pkg.sh](pip_pkg.sh)
- [setup.py](setup.py)
- [tests_release.sh](tests_release.sh)
- [tf_agents/version.py](tf_agents/version.py)

</details>



This document explains the build system for TF-Agents, how to set up a development environment, testing practices, and how to make contributions to the project. It covers the technical aspects of working with the codebase rather than using the library as an end user. For general installation information for users, see [Overview](#1).

## Table of Contents
- [Build System Overview](#build-system-overview)
- [Building and Installing from Source](#building-and-installing-from-source)
- [Testing Framework](#testing-framework)
- [Release Process](#release-process)
- [Contributing Guidelines](#contributing-guidelines)

## Build System Overview

TF-Agents uses a Python-based build system centered around `setuptools` for packaging and distribution. The project supports both stable releases and nightly builds, with configurable dependencies to support different versions of TensorFlow and related libraries.

```mermaid
flowchart TD
    subgraph "Build System Components"
        setup["setup.py
        Main build configuration"]
        pip_pkg["pip_pkg.sh
        Wheel package builder"]
        version["version.py
        Version definitions"]
        tests_release["tests_release.sh
        Release testing"]
    end
    
    setup --> pip_pkg
    version --> setup
    setup --> tests_release
    
    subgraph "Package Types"
        stable["tf-agents
        Stable Release"]
        nightly["tf-agents-nightly
        Development Build"]
    end
    
    setup --> stable
    setup --> nightly
    
    subgraph "Dependencies"
        tf["TensorFlow"]
        tfp["TensorFlow Probability"]
        reverb["Reverb"]
        rlds["RLDS"]
        tf_keras["TF-Keras"]
        other["Other Dependencies
        (numpy, absl-py, etc.)"]
    end
    
    stable --> tf
    stable --> tfp
    stable --> reverb
    stable --> rlds
    stable --> tf_keras
    stable --> other
    
    nightly --> tf
    nightly --> tfp
    nightly --> reverb
    nightly --> rlds
    nightly --> tf_keras
    nightly --> other
```

Sources: [setup.py:16-396](), [pip_pkg.sh:1-52](), [tf_agents/version.py:16-39]()

## Building and Installing from Source

### Prerequisites

Before building TF-Agents from source, you need to have Python (3.8 or newer), pip, and git installed. TF-Agents supports Python 3.9, 3.10, and 3.11.

### Development Installation

To install TF-Agents for development:

1. Clone the repository:
```shell
git clone https://github.com/tensorflow/agents.git
cd agents
```

2. Install in development mode with test dependencies:
```shell
pip install -e .[tests]
```

3. Install TensorFlow separately (for flexibility with versions):
```shell
pip install --user tf-nightly  # For development with latest TensorFlow
# OR
pip install --user tensorflow  # For a stable TensorFlow version
```

4. Set the environment variable to use keras-2 (tf-keras):
```shell
export TF_USE_LEGACY_KERAS=1
```

```mermaid
flowchart LR
    subgraph "Development Installation Process"
        direction TB
        clone["Clone Repository"]
        dev_install["Install in Dev Mode
        pip install -e .[tests]"]
        tf_install["Install TensorFlow"]
        env_var["Set TF_USE_LEGACY_KERAS=1"]
    end
    
    clone --> dev_install --> tf_install --> env_var
    
    subgraph "Build Artifacts"
        dev_env["Development Environment"]
    end
    
    env_var --> dev_env
```

Sources: [README.md:162-167](), [setup.py:275-331]()

### Building a Wheel Package

To build a wheel package for distribution:

1. Set the Python version to use for building:
```shell
export PYTHON_VERSION=python3.9  # Or your preferred Python version
```

2. Run the pip package script:
```shell
./pip_pkg.sh /path/to/output/directory
```

3. For a release build, add the `--release` flag:
```shell
./pip_pkg.sh /path/to/output/directory --release
```

The script will create a wheel file in the specified directory, which can then be installed with pip.

Sources: [pip_pkg.sh:1-52](), [setup.py:275-331]()

## Testing Framework

TF-Agents has a comprehensive testing framework that includes unit tests, integration tests, and tests for Colab notebooks. The testing system is integrated with the build system through custom test commands in `setup.py`.

### Running Tests

To run the tests:

```shell
python setup.py test
```

For release testing:

```shell
python setup.py test --release
```

### Test Architecture

```mermaid
flowchart TD
    subgraph "Test Command Flow"
        setup_test["setup.py test"]
        test_loader["TestLoader
        Discovers and filters tests"]
        main_tests["Main grouped tests"]
        individual_tests["Individual tests
        from test_individually.txt"]
        broken_tests["Broken tests
        from broken_tests.txt"]
    end
    
    setup_test --> test_loader
    test_loader --> main_tests
    test_loader --"Exclude"--> individual_tests
    test_loader --"Exclude"--> broken_tests
    
    subgraph "Test Execution"
        main_suite["Run main test suite"]
        run_individual["Run individual tests
        as separate processes"]
        report["Generate test report"]
    end
    
    main_tests --> main_suite
    individual_tests --> run_individual
    main_suite --> report
    run_individual --> report
    
    subgraph "Optional Tests"
        colab_tests["Colab notebook tests"]
    end
    
    setup_test --"If --test_colabs=true"--> colab_tests
```

The testing system separates tests into three categories:
1. Main grouped tests - Run together in a single process
2. Individual tests - Tests that must be run in separate processes (listed in `test_individually.txt`)
3. Broken tests - Tests that are temporarily disabled (listed in the file specified by `--broken_tests`)

Sources: [setup.py:68-166](), [tests_release.sh:151-250]()

### Test Configuration

Tests can be configured with various flags to control dependencies and test execution:

- `--broken_tests`: Specify a file listing tests to exclude
- `--tf_version`, `--reverb_version`, etc.: Override specific dependency versions
- `--release`: Run tests for a stable release build

Sources: [setup.py:89-161](), [tests_release.sh:11-116]()

## Release Process

TF-Agents follows a versioning scheme based on Semantic Versioning, with support for both stable releases and development (nightly) builds.

### Version Numbering

Version numbers follow the format `MAJOR.MINOR.PATCH[SUFFIX]`, where:
- `MAJOR`: Major version, currently 0 (pre-1.0 release)
- `MINOR`: Minor version, incremented for new features
- `PATCH`: Patch version, incremented for bug fixes
- `SUFFIX`: Either empty for stable releases or `dev` for development builds

```mermaid
flowchart TD
    subgraph "Versioning System"
        version_def["version.py
        Defines version components"]
        
        subgraph "Version Types"
            dev["Development Version
            e.g., 0.20.0.dev20230215"]
            rel["Release Version
            e.g., 0.20.0"]
        end
        
        version_def --> dev
        version_def --> rel
    end
    
    subgraph "Release Pipeline"
        release_branch["Create Release Branch"]
        update_version["Update Version Numbers"]
        build_pkg["Build Release Package"]
        test_pkg["Test Package"]
        publish["Publish to PyPI"]
    end
    
    release_branch --> update_version --> build_pkg --> test_pkg --> publish
```

Sources: [tf_agents/version.py:16-39](), [setup.py:261-273]()

### Release Types

TF-Agents provides two types of releases:

1. **Stable Releases**: Published as `tf-agents` on PyPI
   - Tagged with version numbers like `v0.19.0`
   - Compatible with specific versions of TensorFlow and dependencies
   - Built with `--release` flag

2. **Nightly Builds**: Published as `tf-agents-nightly` on PyPI
   - Include the latest features and fixes
   - Built from the master branch
   - Have version numbers with date stamps (e.g., `0.20.0.dev20230215`)

Each release is tested against specific versions of TensorFlow, TF-Probability, Reverb, and other dependencies. The compatibility matrix is documented in the [README.md](README.md:184-214).

Sources: [README.md:177-214](), [setup.py:261-273](), [tests_release.sh:197-218]()

### Building and Testing Releases

The `tests_release.sh` script is used to build and test releases:

```shell
# For nightly releases:
./tests_release.sh

# For stable releases:
./tests_release.sh --type stable
```

This script:
1. Creates a virtual environment
2. Installs dependencies
3. Runs tests
4. Builds a wheel package
5. Optionally tests Colab notebooks

Sources: [tests_release.sh:1-262]()

## Contributing Guidelines

TF-Agents welcomes contributions from the community. The contribution process follows standard GitHub workflows with pull requests.

### Development Workflow

```mermaid
flowchart LR
    subgraph "Contribution Process"
        fork["Fork Repository"]
        clone["Clone Fork"]
        branch["Create Branch"]
        changes["Make Changes"]
        test["Run Tests"]
        pr["Create Pull Request"]
        review["Address Reviews"]
        merge["Merge"]
    end
    
    fork --> clone --> branch --> changes --> test --> pr --> review --> merge
```

### Contribution Best Practices

1. **Code Style**: Follow the TensorFlow style guide.
2. **Testing**: Add tests for new features and ensure existing tests pass.
3. **Documentation**: Document new features and update existing documentation as needed.
4. **Commit Messages**: Write clear commit messages describing your changes.
5. **Pull Requests**: Create focused pull requests that address specific issues.

### Testing Your Changes

Before submitting a pull request, ensure that your changes pass all tests:

```shell
python setup.py test
```

For comprehensive testing, you can use the release test script:

```shell
./tests_release.sh
```

Sources: [README.md:168-176](), [CONTRIBUTING.md]() (referenced in [README.md:172-173]())

## Dependency Management

TF-Agents has several dependencies, with special handling for key components like TensorFlow, TensorFlow Probability, and Reverb.

```mermaid
flowchart TD
    subgraph "Core Dependencies"
        tf["TensorFlow"]
        tfp["TensorFlow Probability"]
        reverb["Reverb"]
        tf_keras["TF-Keras"]
        rlds["RLDS"]
    end
    
    subgraph "Other Dependencies"
        absl["absl-py"]
        numpy["numpy"]
        gym["gym"]
        gymnasium["gymnasium"]
        cloudpickle["cloudpickle"]
        gin["gin-config"]
        six["six"]
        protobuf["protobuf"]
        wrapt["wrapt"]
        typing_ext["typing-extensions"]
    end
    
    subgraph "Test Dependencies"
        mock["mock"]
        opencv["opencv-python"]
        pybullet["pybullet"]
        scipy["scipy"]
    end
    
    tf --> tf_agents
    tfp --> tf_agents
    reverb --> tf_agents
    tf_keras --> tf_agents
    rlds --> tf_agents
    
    absl --> tf_agents
    numpy --> tf_agents
    gym --> tf_agents
    gymnasium --> tf_agents
    cloudpickle --> tf_agents
    gin --> tf_agents
    six --> tf_agents
    protobuf --> tf_agents
    wrapt --> tf_agents
    typing_ext --> tf_agents
    
    mock --> test_env
    opencv --> test_env
    pybullet --> test_env
    scipy --> test_env
    
    test_env --> tf_agents
```

Dependencies are managed in `setup.py` with specific version requirements. For development flexibility, TensorFlow and some other key dependencies can be installed separately from TF-Agents.

Sources: [setup.py:176-232](), [README.md:89-167]()

### Dependency Version Overrides

The build system allows overriding default dependency versions with flags:

- `--tf-version`: Override TensorFlow version
- `--reverb-version`: Override Reverb version
- `--tfp-version`: Override TensorFlow Probability version
- `--rlds-version`: Override RLDS version
- `--tf-keras-version`: Override TF-Keras version

These flags can be passed to `setup.py` or the release test script.

Sources: [setup.py:342-383](), [tests_release.sh:30-102]()

---

