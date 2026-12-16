<!-- source: DeepWiki mcp.deepwiki.com · repo redballoonsecurity/ofrak · page 5 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build_image.py](build_image.py)
- [disassemblers/ofrak_angr/Makefile](disassemblers/ofrak_angr/Makefile)
- [disassemblers/ofrak_binary_ninja/Makefile](disassemblers/ofrak_binary_ninja/Makefile)
- [disassemblers/ofrak_binary_ninja/ofrak_binary_ninja/components/blocks/unpackers.py](disassemblers/ofrak_binary_ninja/ofrak_binary_ninja/components/blocks/unpackers.py)
- [disassemblers/ofrak_capstone/Makefile](disassemblers/ofrak_capstone/Makefile)
- [disassemblers/ofrak_ghidra/Dockerstub](disassemblers/ofrak_ghidra/Dockerstub)
- [disassemblers/ofrak_ghidra/Makefile](disassemblers/ofrak_ghidra/Makefile)
- [docs/contributor-guide/getting-started.md](docs/contributor-guide/getting-started.md)
- [ofrak-core-dev.yml](ofrak-core-dev.yml)
- [ofrak_core/Dockerstub](ofrak_core/Dockerstub)
- [ofrak_core/Makefile](ofrak_core/Makefile)
- [ofrak_core/test_ofrak/components/test_uefi_component.py](ofrak_core/test_ofrak/components/test_uefi_component.py)
- [ofrak_io/Makefile](ofrak_io/Makefile)
- [ofrak_patch_maker/Dockerstub](ofrak_patch_maker/Dockerstub)
- [ofrak_patch_maker/Makefile](ofrak_patch_maker/Makefile)
- [ofrak_patch_maker/ofrak_patch_maker/toolchain.conf](ofrak_patch_maker/ofrak_patch_maker/toolchain.conf)
- [ofrak_tutorial/Makefile](ofrak_tutorial/Makefile)
- [ofrak_type/Makefile](ofrak_type/Makefile)

</details>



This guide provides detailed information for developers who want to contribute to or extend OFRAK. It covers building from source, Docker integration, CI/CD processes, and how to create new components for the framework.

For information about using OFRAK as an end-user, see the [User Guide](#2). For details about the core architecture, see [Architecture](#1.1).

## Building from Source

OFRAK uses a Makefile-based build system with standard targets across all packages. Each package in the OFRAK ecosystem follows the same build pattern, making development consistent.

### Package Structure and Dependencies

```mermaid
graph TD
    ofrak_type["ofrak_type"] --> ofrak_io["ofrak_io"]
    ofrak_type --> ofrak_patch_maker["ofrak_patch_maker"]
    ofrak_io --> ofrak_core["ofrak_core"]
    ofrak_patch_maker --> ofrak_core
    ofrak_core --> ofrak_ghidra["ofrak_ghidra"]
    ofrak_core --> ofrak_angr["ofrak_angr"]
    ofrak_core --> ofrak_capstone["ofrak_capstone"]
    ofrak_core --> ofrak_binary_ninja["ofrak_binary_ninja"]
    ofrak_core --> frontend["frontend/GUI"]
```

When building from source, it's important to respect these dependencies and build packages in the correct order.

Sources: [ofrak-core-dev.yml:4-12]()

### Standard Makefile Targets

Each package's Makefile includes the following targets:

| Target | Description |
|--------|-------------|
| `install` | Installs the package |
| `develop` | Installs the package in development mode (editable) |
| `inspect` | Runs static code analysis (mypy) |
| `test` | Runs tests with coverage reporting |

Example from `ofrak_core`:

```bash
# Clone the repository
git clone https://github.com/redballoonsecurity/ofrak.git
cd ofrak

# Build and install in development mode
cd ofrak_type
make develop
cd ../ofrak_io
make develop
cd ../ofrak_patch_maker
make develop
cd ../ofrak_core
make develop
```

Sources: [ofrak_core/Makefile:4-22](), [ofrak_type/Makefile:4-20](), [ofrak_io/Makefile:4-20](), [ofrak_patch_maker/Makefile:4-21]()

## Docker Integration

OFRAK provides a comprehensive Docker-based development environment to simplify setup and ensure consistent behavior.

### Docker Build System

```mermaid
flowchart TD
    config["YAML Config File"] --> build_image["build_image.py"]
    dockerstubs["Package Dockerstubs"] --> build_image
    makefiles["Package Makefiles"] --> build_image
    
    build_image --> base_dockerfile["Create base.Dockerfile"]
    build_image --> finish_dockerfile["Create finish.Dockerfile"]
    
    base_dockerfile --> base_image["Build Base Image"]
    finish_dockerfile --> finish_image["Build Final Image"]
    base_image --> finish_image
    
    subgraph "Base Image Steps"
        direction TB
        install_deps["Install Dependencies"]
        install_toolchains["Install Toolchains"]
        setup_env["Setup Environment"]
    end
    
    subgraph "Final Image Steps"
        direction TB
        add_packages["Add Package Source Code"]
        run_make["Run make install/develop"]
        setup_tests["Setup Test Environment"]
    end
```

The Docker build system uses a Python script (`build_image.py`) to create Docker images from configuration files.

Sources: [build_image.py:1-298]()

### Configuration Files

Docker build configuration is specified in YAML files like `ofrak-core-dev.yml`:

```yaml
registry: "redballoonsecurity/ofrak"
base_image_name: "core-dev-base"
image_name: "core-dev"
packages_paths:
  [
    "ofrak_type",
    "ofrak_io",
    "ofrak_patch_maker",
    "ofrak_core",
    "frontend",
  ]
python_image: "python:3.11.11-bookworm@sha256:b337e1fd27dbacda505219f713789bf82766694095876769ea10c2d34b4f470b"
```

Sources: [ofrak-core-dev.yml:1-13]()

### Building Docker Images

To build a Docker image for development:

```bash
python3 build_image.py --config ofrak-core-dev.yml --base --finish
```

The build process will:
1. Read the configuration file
2. Create base and finish Dockerfiles
3. Build the base image with system dependencies
4. Build the final image with OFRAK packages installed

Sources: [build_image.py:60-139]()

## CI/CD Integration

OFRAK uses several tools to ensure code quality and consistency.

### Pre-commit Hooks

OFRAK uses pre-commit for code quality checks:

```bash
pip3 install --user pre-commit
pre-commit install
```

Pre-commit enforces:
- Code formatting with `black`
- PEP 8 compliance
- Import sorting
- Various other code quality checks

Sources: [docs/contributor-guide/getting-started.md:8-27]()

### Testing

Each package includes a `test` Makefile target that runs tests with coverage reporting:

```mermaid
flowchart LR
    code_change["Code Change"] --> pre_commit["Pre-commit Hooks"]
    pre_commit --> static_analysis["Static Analysis"]
    static_analysis --> unit_tests["Unit Tests"]
    unit_tests --> coverage["Coverage Check"]
    coverage --> pr_merge["PR Merged"]
    
    subgraph "Test Process"
        direction TB
        mypy["Run mypy"]
        pytest["Run pytest"]
        fun_coverage["Check 100% coverage"]
    end
```

OFRAK enforces 100% function coverage for all packages.

Sources: [ofrak_core/Makefile:16-22](), [ofrak_type/Makefile:16-20](), [ofrak_patch_maker/Makefile:17-21]()

## Creating Components

### Component Development Workflow

```mermaid
flowchart TD
    resource["OFRAK Resource"] --> identify["Identify"]
    identify --> unpack["Unpack"]
    unpack --> analyze["Analyze"]
    analyze --> modify["Modify"]
    modify --> pack["Pack"]
    
    subgraph "Component Classes"
        direction LR
        Identifier["Identifier Component"]
        Unpacker["Unpacker Component"]
        Analyzer["Analyzer Component"]
        Modifier["Modifier Component"]
        Packer["Packer Component"]
    end
    
    identify -.-> Identifier
    unpack -.-> Unpacker
    analyze -.-> Analyzer
    modify -.-> Modifier
    pack -.-> Packer
```

OFRAK is built around a component system with five core component types. Developers can create new components to extend OFRAK's capabilities.

Sources: [disassemblers/ofrak_binary_ninja/ofrak_binary_ninja/components/blocks/unpackers.py:29-273]()

### Component Types

| Component Type | Purpose | Base Class |
|----------------|---------|------------|
| **Identifier** | Identifies resource types | `Identifier` |
| **Unpacker** | Extracts child resources from a parent | `Unpacker` |
| **Analyzer** | Adds attributes to resources | `Analyzer` |
| **Modifier** | Modifies resources | `Modifier` |
| **Packer** | Packs child resources back into a parent | `Packer` |

### Example Component Implementation

Each component must:
1. Inherit from the appropriate base class
2. Define its target resource types
3. Implement the required method(s)

For example, a Binary Ninja-based unpacker might look like:

```python
class BinaryNinjaCodeRegionUnpacker(CodeRegionUnpacker):
    async def unpack(self, resource: Resource, config=None):
        # Implementation details
        # Extract child resources from the parent resource
        pass
```

Sources: [disassemblers/ofrak_binary_ninja/ofrak_binary_ninja/components/blocks/unpackers.py:29-147]()

## Adding New Packages

To add a new package to OFRAK:

1. Create a directory structure for your package:
   ```
   ofrak_my_package/
   ├── Dockerstub
   ├── Makefile
   ├── setup.py
   ├── requirements.txt
   ├── ofrak_my_package/
   │   └── ... (source code)
   └── ofrak_my_package_test/
       └── ... (test code)
   ```

2. Create a `Makefile` with standard targets (install, develop, inspect, test)

3. Create a `Dockerstub` file containing any system dependencies needed

4. Update a configuration YAML file to include your package

Sources: [docs/contributor-guide/getting-started.md:128-142]()

## Toolchain Configuration

OFRAK's patch making capabilities rely on various compiler toolchains. These are configured in `ofrak_patch_maker/ofrak_patch_maker/toolchain.conf`.

```mermaid
flowchart LR
    subgraph "Toolchain Configuration"
        direction TB
        toolchain_conf["toolchain.conf"]
        toolchain_conf --> llvm["LLVM_12_0_1"]
        toolchain_conf --> arm["GNU_ARM_NONE_EABI_10_2_1"]
        toolchain_conf --> m68k["GNU_M68K_LINUX_10"]
        toolchain_conf --> x86_64["GNU_X86_64_LINUX_EABI_10_3_0"]
        toolchain_conf --> other_toolchains["...Other Toolchains"]
    end
    
    subgraph "Docker Integration"
        direction TB
        dockerstub["ofrak_patch_maker/Dockerstub"]
        dockerstub --> install_llvm["Install LLVM"]
        dockerstub --> install_arm["Install ARM Toolchain"]
        dockerstub --> install_m68k["Install M68K Toolchain"]
        dockerstub --> install_other["Install Other Toolchains"]
    end
    
    Docker["Docker Build Process"] --> dockerstub
    PatchMaker["OFRAK Patch Maker"] --> toolchain_conf
```

When adding support for a new architecture, you'll need to:
1. Install the appropriate toolchain in the Docker image
2. Add the toolchain configuration to `toolchain.conf`

Sources: [ofrak_patch_maker/ofrak_patch_maker/toolchain.conf:1-80](), [ofrak_patch_maker/Dockerstub:1-138]()

## Python Coding Standards

OFRAK follows specific coding standards:

1. **PEP 8** compliance with:
   - 100 character line limit
   - Enforced by `black`

2. **Type Annotations** and static analysis with `mypy`

3. **Docstrings** for all public-facing classes, methods, and functions:
   - Use Sphinx syntax for annotations
   - Follow specific formatting conventions

4. **Exception handling** standards:
   - Always instantiate exceptions when raising
   - Document all errors that can be raised

Sources: [docs/contributor-guide/getting-started.md:28-127]()

---

This guide covers the main aspects of developing for and contributing to OFRAK. For more specific information about individual components or subsystems, refer to the other wiki pages or the source code.

---

