<!-- source: DeepWiki mcp.deepwiki.com · repo geldata/gel · page 7 Developer Tools and Operations · fetched 2026-11-19 -->

# Developer Tools and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/Makefile](.github/Makefile)
- [.github/scripts/patches/compute-versions.py](.github/scripts/patches/compute-versions.py)
- [.github/scripts/patches/create-databases.py](.github/scripts/patches/create-databases.py)
- [.github/scripts/patches/test-downgrade.py](.github/scripts/patches/test-downgrade.py)
- [.github/workflows.src/build.inc.yml](.github/workflows.src/build.inc.yml)
- [.github/workflows.src/build.targets.yml](.github/workflows.src/build.targets.yml)
- [.github/workflows.src/nightly.targets.yml](.github/workflows.src/nightly.targets.yml)
- [.github/workflows.src/nightly.tpl.yml](.github/workflows.src/nightly.tpl.yml)
- [.github/workflows.src/release.targets.yml](.github/workflows.src/release.targets.yml)
- [.github/workflows.src/release.tpl.yml](.github/workflows.src/release.tpl.yml)
- [.github/workflows.src/tests-ha.tpl.yml](.github/workflows.src/tests-ha.tpl.yml)
- [.github/workflows.src/tests-managed-pg.tpl.yml](.github/workflows.src/tests-managed-pg.tpl.yml)
- [.github/workflows.src/tests-patches.tpl.yml](.github/workflows.src/tests-patches.tpl.yml)
- [.github/workflows.src/tests-pg-versions.tpl.yml](.github/workflows.src/tests-pg-versions.tpl.yml)
- [.github/workflows.src/tests-reflection.targets.yml](.github/workflows.src/tests-reflection.targets.yml)
- [.github/workflows.src/tests-reflection.tpl.yml](.github/workflows.src/tests-reflection.tpl.yml)
- [.github/workflows.src/tests.inc.yml](.github/workflows.src/tests.inc.yml)
- [.github/workflows.src/tests.tpl.yml](.github/workflows.src/tests.tpl.yml)
- [.github/workflows/dryrun.yml](.github/workflows/dryrun.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/testing.yml](.github/workflows/testing.yml)
- [.github/workflows/tests-ha.yml](.github/workflows/tests-ha.yml)
- [.github/workflows/tests-inplace.yml](.github/workflows/tests-inplace.yml)
- [.github/workflows/tests-managed-pg.yml](.github/workflows/tests-managed-pg.yml)
- [.github/workflows/tests-patches.yml](.github/workflows/tests-patches.yml)
- [.github/workflows/tests-pg-versions.yml](.github/workflows/tests-pg-versions.yml)
- [.github/workflows/tests-pool.yml](.github/workflows/tests-pool.yml)
- [.github/workflows/tests-reflection.yml](.github/workflows/tests-reflection.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [edb/cli/__init__.py](edb/cli/__init__.py)
- [edb/common/retryloop.py](edb/common/retryloop.py)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [tests/common/test_debug.py](tests/common/test_debug.py)

</details>



This document provides an overview of the developer tools, build system, and operational infrastructure used in EdgeDB development. It covers the build system architecture, CI/CD pipelines, testing frameworks, and operational procedures essential for contributing to and maintaining the EdgeDB codebase.

## Build System

EdgeDB uses a sophisticated build system that combines Python, Rust, C, and PostgreSQL components. The build system is designed to handle the complex interdependencies between these components and provide a consistent development experience.

### Architecture and Components

```mermaid
flowchart TD
    subgraph "Build System Components"
        setuppy["setup.py Main Build Orchestrator"]
        pyproj["pyproject.toml\nDependency Specs"]
        
        subgraph "Python Extensions"
            cython["Cython Extensions"]
            rust["Rust Extensions"]
        end
        
        subgraph "External Dependencies"
            postgres["PostgreSQL Builder"]
            pgvector["pgvector Extension"]
            edbss["edb_stat_statements"]
            libpgquery["libpg_query"]
            ui["EdgeDB Studio UI"]
        end
        
        subgraph "Build Commands"
            build_ext["build_ext"]
            build_rust["build_rust"]
            build_postgres["build_postgres"]
            build_parsers["build_parsers"]
            build_ui["build_ui"]
            build_libpg_query["build_libpg_query"]
            build_metadata["build_metadata"]
        end
    end
    
    setuppy --> pyproj
    setuppy --> build_ext
    setuppy --> build_rust
    setuppy --> build_postgres
    setuppy --> build_parsers
    setuppy --> build_ui
    setuppy --> build_libpg_query
    setuppy --> build_metadata
    
    build_ext --> cython
    build_rust --> rust
    build_postgres --> postgres
    build_postgres --> pgvector
    build_postgres --> edbss
    build_libpg_query --> libpgquery
    build_ui --> ui
```

Sources: [setup.py:17-181](). [pyproject.toml:1-50]()

### Build Process Customization

EdgeDB extends Python's setuptools with custom build commands to handle its complex build requirements. The main build orchestration is defined in `setup.py`, which includes specialized commands for building various components:

| Command | Purpose |
|---------|---------|
| `build` | Main build command that orchestrates the entire build process |
| `build_libpg_query` | Builds the PostgreSQL query parser library |
| `build_ext` | Builds Cython extensions |
| `build_rust` | Builds Rust extensions |
| `build_postgres` | Builds and configures PostgreSQL |
| `build_parsers` | Builds the EdgeQL parser |
| `build_ui` | Builds the EdgeDB Studio UI |
| `build_metadata` | Generates build metadata |
| `ci_helper` | Helper for CI operations |

Sources: [setup.py:523-694]()

### Building EdgeDB from Source

The build process involves multiple steps that need to be executed in the correct order:

1. Prepare the build environment with required dependencies
2. Build libpg_query
3. Build Rust extensions
4. Build Cython extensions
5. Build EdgeQL parsers
6. Build PostgreSQL with extensions
7. Build UI components
8. Generate metadata

Sources: [setup.py:200-313](), [setup.py:527-535]()

## CI/CD Pipelines

EdgeDB uses GitHub Actions for continuous integration and delivery. The CI/CD system automates building, testing, and releasing EdgeDB across multiple platforms and architectures.

### CI/CD Workflow Overview

```mermaid
flowchart TD
    subgraph "CI/CD Pipeline"
        pr["Pull Request or Push"]
        
        subgraph "Build and Test"
            build["Build Job"]
            cargotest["Cargo Tests"]
            pytest["Python Tests"]
            hatest["High Availability Tests"]
            pgtest["PostgreSQL Version Tests"]
        end
        
        subgraph "Release Workflows"
            nightly["Nightly Builds"]
            testing["Testing Releases"]
            release["Production Releases"]
        end
        
        subgraph "Target Platforms"
            debian["Debian\n(Buster, Bullseye, Bookworm)"]
            ubuntu["Ubuntu\n(Focal, Jammy, Noble)"]
            centos["CentOS 8"]
            rocky["Rocky Linux 9"]
            linux["Generic Linux\n(glibc and musl)"]
            macos["macOS\n(x86_64, aarch64)"]
        end
    end
    
    pr --> build
    build --> cargotest
    build --> pytest
    build --> hatest
    build --> pgtest
    
    pr --> nightly
    pr --> testing
    pr --> release
    
    nightly --> debian
    nightly --> ubuntu
    nightly --> centos
    nightly --> rocky
    nightly --> linux
    nightly --> macos
    
    testing --> debian
    testing --> ubuntu
    testing --> centos
    testing --> rocky
    testing --> linux
    testing --> macos
    
    release --> debian
    release --> ubuntu
    release --> centos
    release --> rocky
    release --> linux
    release --> macos
```

Sources: [.github/workflows/tests.yml:1-25](), [.github/workflows/nightly.yml:1-15](), [.github/workflows/release.yml:1-10]()

### Main Workflow Types

EdgeDB's CI/CD system consists of several workflow types for different purposes:

1. **Test Workflows**
   - Main test workflow runs on every PR and push to main branches
   - Specialized tests for high availability, PostgreSQL versions, etc.
   - Tests are sharded for faster execution

2. **Build Workflows**
   - Nightly builds for development versions
   - Release builds for stable versions
   - Testing builds for pre-release testing

3. **Platform-Specific Builds**
   - Builds for different Linux distributions and versions
   - Builds for different architectures (x86_64, aarch64)
   - Builds for macOS

Sources: [.github/workflows/tests.yml:15-386](), [.github/workflows/nightly.yml:12-603](), [.github/workflows/release.yml:7-638](), [.github/workflows.src/build.inc.yml:1-57]()

### Build Artifacts and Caching

The CI system uses extensive caching to speed up builds:

```mermaid
flowchart TB
    subgraph "Build Cache System"
        cache_key["Cache Keys Generation"]
        
        subgraph "Binary Caches"
            rust_cache["Rust Extensions Cache"]
            ext_cache["Cython Extensions Cache"]
            pg_cache["PostgreSQL Build Cache"]
            parser_cache["Parser Cache"]
            libpgquery_cache["libpg_query Cache"]
            bootstrap_cache["Bootstrap Cache"]
        end
        
        subgraph "Artifacts"
            packages["OS Packages"]
            installers["Installers"]
            binaries["Binary Archives"]
        end
    end
    
    cache_key --> rust_cache
    cache_key --> ext_cache
    cache_key --> pg_cache
    cache_key --> parser_cache
    cache_key --> libpgquery_cache
    cache_key --> bootstrap_cache
    
    rust_cache --> packages
    ext_cache --> packages
    pg_cache --> packages
    parser_cache --> packages
    libpgquery_cache --> packages
    bootstrap_cache --> packages
    
    packages --> installers
    packages --> binaries
```

Sources: [.github/workflows/tests.yml:73-101](), [.github/workflows/tests.yml:110-148]()

## Test Infrastructure

EdgeDB has a comprehensive test suite covering various aspects of the system, from unit tests to integration and system tests.

### Test Organization

The test infrastructure is organized into several categories:

1. **Rust Tests**
   - Tests for Rust components using Cargo's test framework

2. **Python Tests**
   - Unit tests for Python components
   - Integration tests for EdgeDB functionality
   - Tests are sharded for parallel execution

3. **Specialized Tests**
   - High Availability tests
   - PostgreSQL version compatibility tests
   - Managed PostgreSQL tests
   - In-place upgrade tests

Sources: [.github/workflows/tests.yml:313-386](), [.github/workflows/tests.yml:387-513](), [.github/workflows/tests-ha.yml:1-14](), [.github/workflows/tests-pg-versions.yml:1-14]()

### Test Execution Framework

```mermaid
flowchart TD
    subgraph "Test Execution"
        test_cmd["edb test\nMain Test Command"]
        
        subgraph "Test Types"
            unit["Unit Tests"]
            functional["Functional Tests"]
            integration["Integration Tests"]
            ha["High Availability Tests"]
        end
        
        subgraph "Test Configurations"
            sharding["Test Sharding"]
            parallel["Parallel Execution"]
            repeat["Test Repeats"]
            timing["Test Timing"]
        end
        
        subgraph "Test Reporting"
            results["Test Results"]
            logs["Test Logs"]
            coverage["Coverage Reports"]
        end
    end
    
    test_cmd --> unit
    test_cmd --> functional
    test_cmd --> integration
    test_cmd --> ha
    
    test_cmd --> sharding
    test_cmd --> parallel
    test_cmd --> repeat
    test_cmd --> timing
    
    unit --> results
    functional --> results
    integration --> results
    ha --> results
    
    results --> logs
    results --> coverage
```

Sources: [.github/workflows/tests.yml:96-102](), [.github/workflows/tests.yml:521-605]()

### Test Sharding and Optimization

EdgeDB uses test sharding to parallelize test execution and reduce the overall testing time. The main test workflow divides tests into 16 shards that run in parallel. The system also monitors test execution times to optimize shard allocation:

```
edb test --jobs 2 --verbose --shard ${SHARD}/16 \
  --running-times-log=results/running_times_${SHARD}.csv \
  --result-log=results/result_${SHARD}.json
```

Sources: [.github/workflows/tests.yml:99-101](), [.github/workflows.src/tests.tpl.yml:99-101]()

## Package Building and Distribution

EdgeDB uses a sophisticated package building system to create distribution packages for various platforms and architectures.

### Package Building Infrastructure

```mermaid
flowchart TD
    subgraph "Package Building"
        build_trigger["Build Trigger\n(Manual, Scheduled, Push)"]
        
        subgraph "Build Workflows"
            nightly_flow["Nightly Build Workflow"]
            testing_flow["Testing Build Workflow"]
            release_flow["Release Build Workflow"]
        end
        
        subgraph "Package Types"
            deb["Debian/Ubuntu Packages"]
            rpm["RPM Packages"]
            generic["Generic Linux Packages"]
            macos_pkg["macOS Packages"]
        end
        
        subgraph "Publishing"
            apt_repo["APT Repository"]
            yum_repo["YUM Repository"]
            generic_repo["Generic Package Repository"]
        end
    end
    
    build_trigger --> nightly_flow
    build_trigger --> testing_flow
    build_trigger --> release_flow
    
    nightly_flow --> deb
    nightly_flow --> rpm
    nightly_flow --> generic
    nightly_flow --> macos_pkg
    
    testing_flow --> deb
    testing_flow --> rpm
    testing_flow --> generic
    testing_flow --> macos_pkg
    
    release_flow --> deb
    release_flow --> rpm
    release_flow --> generic
    release_flow --> macos_pkg
    
    deb --> apt_repo
    rpm --> yum_repo
    generic --> generic_repo
    macos_pkg --> generic_repo
```

Sources: [.github/workflows/nightly.yml:1-15](), [.github/workflows/release.yml:1-10](), [.github/workflows/testing.yml:1-10]()

### Package Building Process

The package building process involves several steps:

1. **Preparation**: Check if the package needs to be built (for nightly builds)
2. **Building**: Build the package for the specific platform and architecture
3. **Testing**: Test the built package to ensure it works correctly
4. **Publishing**: Publish the package to the appropriate repository

For each platform and architecture combination, EdgeDB builds packages using specific Docker containers or virtual machines to ensure consistent build environments.

Sources: [.github/workflows/nightly.yml:13-603](), [.github/workflows/release.yml:8-638](), [.github/workflows.src/build.inc.yml:59-216]()

### Supported Platforms and Architectures

EdgeDB packages are built for a wide range of platforms and architectures:

| Platform | Versions | Architectures |
|----------|----------|---------------|
| Debian | Buster, Bullseye, Bookworm | x86_64, aarch64 |
| Ubuntu | Focal, Jammy, Noble | x86_64, aarch64 |
| CentOS/RHEL | 8 | x86_64, aarch64 |
| Rocky Linux | 9 | x86_64, aarch64 |
| Generic Linux | glibc, musl | x86_64, aarch64 |
| macOS | - | x86_64, aarch64 |

Sources: [.github/workflows.src/build.targets.yml:6-53](), [.github/workflows.src/nightly.targets.yml:6-53](), [.github/workflows.src/release.targets.yml:6-53]()

## Development Utilities

EdgeDB provides various utilities and tools to help developers work with the codebase more effectively.

### Build Configuration Tools

EdgeDB's build system includes several utilities for configuring and customizing the build process:

```mermaid
flowchart LR
    subgraph "Development Utilities"
        subgraph "Build Configuration"
            build_ext_mode["BUILD_EXT_MODE\nControls extension building"]
            edgedb_debug["EDGEDB_DEBUG\nEnables debug mode"]
            pg_config["EDGEDB_BUILD_PG_CONFIG\nCustom PostgreSQL config"]
        end
        
        subgraph "Debugging Tools"
            edb_cmd["edb CLI tool"]
            ci_helper["ci_helper\nCI debugging utility"]
        end
        
        subgraph "Testing Tools"
            test_cmd["edb test\nTest runner"]
            coverage["Coverage reporting"]
        end
    end
```

Sources: [setup.py:520-535](), [setup.py:595-694](), [pyproject.toml:224-239]()

### Development Environment Configuration

The project uses various configuration files to standardize the development environment:

1. **pyproject.toml**: Defines project dependencies, build requirements, and development tools configurations
2. **Black configuration**: Ensures consistent code formatting
3. **MyPy configuration**: Provides type checking settings
4. **Ruff configuration**: Configures linting rules
5. **Coverage configuration**: Sets up code coverage reporting

Sources: [pyproject.toml:117-269]()

The `pyproject.toml` file defines dev dependencies that are useful for development:

```
test = [
    'black~=24.2.0',
    'coverage~=7.4',
    'ruff==0.11.2',
    'asyncpg~=0.30.0',
    ...
]
```

Sources: [pyproject.toml:42-83]()

## Conclusion

EdgeDB's developer tools and operations infrastructure provide a robust foundation for developing, testing, and deploying the database system. The modular build system, comprehensive CI/CD pipelines, and extensive testing infrastructure ensure high quality and reliability while enabling developers to work effectively with the codebase.

For more information about specific subsystems, refer to the following pages:
- For build system internals, see [Build System](#7.1)
- For CI/CD pipelines, see [CI/CD Pipelines](#7.2)
- For test infrastructure, see [Test Infrastructure](#7.3)

---

