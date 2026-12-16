<!-- source: DeepWiki mcp.deepwiki.com · repo pwndbg/pwndbg · page 10 Development and Testing · fetched 2026-11-16 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DEVELOPING.md](DEVELOPING.md)
- [Dockerfile](Dockerfile)
- [Dockerfile.arch](Dockerfile.arch)
- [Dockerfile.lldb](Dockerfile.lldb)
- [docker-compose.yml](docker-compose.yml)
- [pwndbg/commands/reload.py](pwndbg/commands/reload.py)
- [pwndbg/commands/shell.py](pwndbg/commands/shell.py)
- [tests.sh](tests.sh)

</details>



This page serves as a comprehensive guide for developers who want to contribute to the pwndbg project. It covers setting up a development environment, running and writing tests, and following the project's development practices. For information about using pwndbg as an end-user, refer to the [Overview](#1) page.

## Development Environment Setup

Setting up a proper development environment is the first step to contributing to pwndbg. The project offers several methods for development setup.

### Basic Setup

After installing pwndbg by running `setup.sh`, you need to install additional development dependencies:

```bash
./setup-dev.sh
```

This script installs the necessary tools for development, testing, and linting.

### Docker Development Environment

Docker provides an isolated environment with all dependencies pre-installed, which is ideal for development and testing.

```mermaid
flowchart TD
    subgraph "Docker Development Environment"
        Build["Build Docker Image"] --> Run["Run Container"]
        Run --> MountVolume["Mount pwndbg directory"]
        MountVolume --> UseContainer["Develop in container"]
    end
    
    subgraph "Alternative Methods"
        DockerCompose["Docker Compose"]
        Nix["Nix Development Shell"]
    end
    
    DockerCompose --> UseContainer
    Nix --> NixBuild["Build with nix build .#pwndbg-dev"]
```

The project provides Dockerfiles for different environments:
- Main Dockerfile for Ubuntu/Debian-based development
- Dockerfile.arch for Arch Linux development
- Dockerfile.lldb for LLDB-based development

To build and run a Docker container:

```bash
# Build the image
docker build -t pwndbg .

# Run container with proper permissions and volume mount
docker run -it --cap-add=SYS_PTRACE --security-opt seccomp=unconfined -v `pwd`:/pwndbg pwndbg bash
```

Alternatively, you can use Docker Compose:

```bash
docker compose run -i main
```

### Development using Nix

For Nix users, the project provides a development shell:

```bash
# Enter the development environment
nix develop

# Build the development version
nix build .#pwndbg-dev
```

Sources: [DEVELOPING.md:27-53](), [Dockerfile:1-61](), [docker-compose.yml:1-58]()

## Testing Framework

The testing framework in pwndbg is designed to verify functionality across different architectures and environments. Tests run inside isolated GDB sessions and use Python's `pytest` framework.

### Test Types

```mermaid
flowchart TD
    subgraph "pwndbg Test Framework"
        MainTests["./tests.sh\nMain GDB Tests"]
        QEMUTests["./qemu-tests.sh\nCross-architecture Tests"]
        UnitTests["./unit-tests.sh\nUnit Tests"]
        KernelTests["Kernel Tests"]
        
        MainTests --> RegularTests["x86 GDB Tests"]
        QEMUTests --> EmulationTests["QEMU Emulation Tests"]
        KernelTests --> SystemTests["System-level Tests"]
    end
    
    DockerTesting["Docker-based Testing"] --> TestRunner["Test Runner"]
    TestRunner --> MainTests
    TestRunner --> QEMUTests
    TestRunner --> UnitTests
```

Pwndbg has four main types of tests:

1. **GDB Tests** - Regular x86 tests located in `tests/gdb-tests/`
2. **QEMU Tests** - Cross-architecture tests in `tests/qemu-tests/tests/user/`
3. **Unit Tests** - Standard Python unit tests
4. **Kernel Tests** - Linux kernel tests in `tests/qemu-tests/tests/system/`

### Running Tests

To run tests, use the appropriate script:

```bash
# Run regular tests (with optional filter)
./tests.sh [filter]

# Run with debugger on failure
./tests.sh --pdb

# Run cross-architecture tests
./qemu-tests.sh

# Run unit tests
./unit-tests.sh
```

For Docker-based testing:

```bash
# Run tests in Docker environment
docker compose run --rm --build ubuntu24.04-mount ./tests.sh

# Cross-architecture tests in Docker
docker compose run --rm --build ubuntu24.04-mount ./qemu-tests.sh
```

The `-mount` suffix indicates that the local pwndbg directory is mounted into the container, preventing the need to rebuild for each code change.

Sources: [DEVELOPING.md:54-78](), [tests.sh:1-11]()

## Writing Tests

Tests in pwndbg are written as Python functions that run inside isolated GDB sessions. Here's how to create effective tests:

```mermaid
flowchart LR
    subgraph "Test Writing Process"
        CreateTest["Write Test Function"] --> UsePytest["Use pytest Fixtures"]
        UsePytest --> RunGDBCommands["Execute GDB Commands"]
        RunGDBCommands --> VerifyResults["Verify with Assertions"]
    end
    
    subgraph "Available Fixtures"
        GDBFixture["start_binary\n(GDB tests)"]
        QEMUFixture["qemu_assembly_run\n(QEMU tests)"]
    end
    
    GDBFixture --> UsePytest
    QEMUFixture --> UsePytest
```

Each test function should:
1. Use a pytest fixture to set up the environment
2. Run GDB commands through `gdb.execute()`
3. Verify results using Python assertions

Example test structure:

```python
import gdb
import pwndbg
import tests

BINARY = tests.binaries.get("example_binary.out")

def test_example(start_binary):
    start_binary(BINARY)
    
    # Execute commands
    gdb.execute("break main")
    gdb.execute("continue")
    
    # Verify results
    value = pwndbg.aglib.regs.rax
    assert value == expected_value
```

For QEMU tests, use the `qemu_assembly_run` fixture to test across different architectures without creating external files.

Sources: [DEVELOPING.md:79-115]()

## Linting and Code Quality

Maintaining code quality is essential for the project. The `lint.sh` script helps enforce code style standards.

### Available Linters

| Tool | Purpose | Auto-fix Flag |
|------|---------|---------------|
| isort | Sort Python imports | Yes (`-f`) |
| ruff | Python linting | Yes (`-f`) |
| shfmt | Shell script formatting | No |
| vermin | Check minimum Python version compatibility | No |

Run linting with:

```bash
# Check code without fixing
./lint.sh

# Automatically fix issues where possible
./lint.sh -f
```

You can set up a pre-push Git hook to automatically run linting before pushing changes:

```bash
#!/usr/bin/env bash

./lint.sh || exit 1
```

Sources: [DEVELOPING.md:130-148]()

## Minimum Supported Versions

Pwndbg aims to support all Ubuntu LTS releases that have not reached end-of-life, with other platforms supported on a best-effort basis.

Currently, code should work on:
- Ubuntu 22.04 and 24.04
- GDB 12.1 and later
- Python 3.10 and later

The `vermin` tool (run by `lint.sh`) ensures code doesn't use features unavailable in Python 3.10.

Sources: [DEVELOPING.md:146-153]()

## Adding New Features

### Adding a Command

To add a new command to pwndbg, create a new Python file in `pwndbg/commands/` and use the ArgparsedCommand decorator:

```python
import argparse
import pwndbg.commands

parser = argparse.ArgumentParser(description="Command description.")
parser.add_argument("arg", type=str, help="An example argument.")

@pwndbg.commands.ArgparsedCommand(parser)
def my_command(arg: str) -> None:
    """Print the argument"""
    print(f"Argument is {arg}")
```

Don't forget to import your new command file in `pwndbg/commands/__init__.py`.

### Adding a Configuration Option

To add a new configuration option:

```python
import pwndbg

pwndbg.config.add_param("config-name", False, "example configuration option")
```

The configuration will be available as `pwndbg.config.config_name` with the specified default value.

#### Configuration Documentation

When adding configuration parameters:
- Use noun phrases for the `set_show_doc` parameter
- Follow GDB documentation formatting conventions
- Use appropriate parameter classes and enum sequences when needed

Sources: [DEVELOPING.md:154-195](), [pwndbg/commands/shell.py:1-95]()

## Reloading during Development

During development, you can reload pwndbg without restarting GDB using the `reload` command:

```mermaid
flowchart TD
    subgraph "Reload Process"
        ReloadCmd["reload command"] --> ClearCache["Clear module cache"]
        ClearCache --> ReimportModules["Reimport pwndbg modules"]
        ReimportModules --> ReloadEvents["Run reload events"]
    end
    
    subgraph "Alternative Commands"
        ReinitCmd["reinit_pwndbg command"]
        ReinitCmd --> ClearCaches["Clear function caches"]
        ClearCaches --> ReloadEvents
    end
```

The reload command:
1. Unloads all pwndbg modules from `sys.modules`
2. Reimports the modules
3. Handles event callbacks for reloading

For cases where you only need to clear caches without full reloading, use the `reinit_pwndbg` command.

Sources: [pwndbg/commands/reload.py:1-44]()

## Docker Testing Environments

The project provides multiple Docker environments for testing across different distributions and configurations:

| Environment | Description | Base Image |
|-------------|-------------|------------|
| ubuntu22.04 | Ubuntu 22.04 (LTS) | ubuntu:22.04 |
| ubuntu24.04 | Ubuntu 24.04 (LTS) | ubuntu:24.04 |
| ubuntu24.04-mount | Ubuntu with volume mounting | ubuntu:24.04 |
| debian12 | Debian 12 | debian:12 |
| lldb | LLDB-enabled environment | debian:12 |
| archlinux | Arch Linux | archlinux:latest |

These environments ensure pwndbg works correctly across different Linux distributions and GDB/LLDB versions.

To run a specific environment:

```bash
docker compose run --rm --build <environment-name>
```

Sources: [docker-compose.yml:1-66](), [Dockerfile:1-61](), [Dockerfile.arch:1-55](), [Dockerfile.lldb:1-68]()

## Development Best Practices

When contributing to pwndbg, keep these best practices in mind:

1. **Test your changes**: Write tests for new functionality
2. **Run linting**: Ensure code passes style checks with `./lint.sh`
3. **Follow minimum version requirements**: Code must work on Python 3.10
4. **Use the debugger API correctly**: Access debugger-specific functionality through `pwndbg.dbg`
5. **Prefer `aglib` over `gdblib`**: Use `pwndbg.aglib` for consistent interfaces
6. **Document configuration options**: Provide clear documentation for new settings
7. **Credit original authors**: When porting public tools, provide proper attribution

When porting public tools to pwndbg, credit the original author in `CREDITS.md` and ensure the license is compatible with pwndbg (such as MIT).

Sources: [DEVELOPING.md:196-241]()

## Troubleshooting

When developing and testing pwndbg, you may encounter issues. Here are some useful approaches:

- Use GDB's `pi` or `py` commands to interact with pwndbg functions directly
- For LLDB, use `lldb` followed by `script` to enter an interactive Python REPL
- Use `pwndbg.lib.cache.clear_caches()` to clear cached results
- Enable debug output for specific modules when troubleshooting
- Check pwndbg's event system for debugging functionality timings

If you're experiencing specific problems with annotations or instruction handling, see the detailed guidance in the [Bug root cause](DEVELOPING.md#bug-root-cause) section of the development documentation.

Sources: [DEVELOPING.md:207-506]()