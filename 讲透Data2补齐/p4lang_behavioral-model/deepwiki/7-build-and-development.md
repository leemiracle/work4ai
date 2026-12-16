<!-- source: DeepWiki mcp.deepwiki.com · repo p4lang/behavioral-model · page 7 Build and Development · fetched 2026-11-22 -->

# Build and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/doxygen.yml](.github/workflows/doxygen.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [Dockerfile](Dockerfile)
- [Dockerfile.noPI](Dockerfile.noPI)
- [Makefile.am](Makefile.am)
- [README.md](README.md)
- [ci/check-nnpy.py](ci/check-nnpy.py)
- [ci/codecov.sh](ci/codecov.sh)
- [ci/common.sh](ci/common.sh)
- [ci/install-nanomsg.sh](ci/install-nanomsg.sh)
- [ci/install-nnpy.sh](ci/install-nnpy.sh)
- [configure.ac](configure.ac)
- [install_deps.sh](install_deps.sh)
- [install_deps_ubuntu_22.04.sh](install_deps_ubuntu_22.04.sh)
- [services/Makefile.am](services/Makefile.am)
- [targets/simple_switch/Makefile.am](targets/simple_switch/Makefile.am)

</details>



This document provides detailed information on how to build, configure, and develop the BMv2 (Behavioral Model v2) software switch. It covers the build system, configuration options, development workflows, testing procedures, and continuous integration setup. For information about running P4 programs in BMv2, see [Overview](#1).

## Building from Source

### Prerequisites

Before building BMv2, you need to install several dependencies. The exact packages vary by operating system, but the core requirements include:

- C++ build tools (automake, cmake, g++)
- GMP library for arbitrary precision arithmetic
- Boost libraries (system, filesystem, thread, program-options)
- pcap library for packet capture
- Thrift (for the control plane API)
- nanomsg (for the event logger and debugger)

BMv2 provides convenience scripts to install these dependencies:

| Operating System | Script |
|------------------|--------|
| Ubuntu 20.04 | [install_deps.sh]() |
| Ubuntu 22.04 | [install_deps_ubuntu_22.04.sh]() |
| macOS | [tools/macos/bootstrap_mac.sh]() |

Sources: [install_deps.sh](), [install_deps_ubuntu_22.04.sh](), [README.md:74-115]()

### Build Process

The BMv2 build process follows the standard GNU build system workflow:

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Run ./autogen.sh"]
    B --> C["Run ./configure [options]"]
    C --> D["Run make"]
    D --> E["Run sudo make install"]
    E --> F["Run sudo ldconfig (Linux only)"]
    
    style A fill:#f9f9f9
    style B fill:#f9f9f9
    style C fill:#f9f9f9
    style D fill:#f9f9f9
    style E fill:#f9f9f9
    style F fill:#f9f9f9
```

Basic build commands:

```bash
git clone https://github.com/p4lang/behavioral-model.git
cd behavioral-model
./autogen.sh
./configure
make
sudo make install
sudo ldconfig  # On Linux
```

Sources: [README.md:67-126]()

### Configuration Options

BMv2 has many configuration options that can be passed to the `./configure` script. The most important options are:

| Option | Default | Description |
|--------|---------|-------------|
| `--disable-logging-macros` | Enabled | Disable debug and trace logging macros |
| `--enable-debugger` | Disabled | Enable the remote debugger (requires nanomsg) |
| `--enable-coverage` | Disabled | Enable code coverage tracking |
| `--without-targets` | Enabled | Build without target switches |
| `--with-pdfixed` | Disabled | Build pdfixed for bmv2 |
| `--with-nanomsg` | Enabled | Enable nanomsg support for events |
| `--with-thrift` | Enabled | Build Thrift RPC service |
| `--with-pi` | Disabled | Build PI implementation for bmv2 |
| `--enable-modules` | Auto-detected | Allow loading modules at runtime |
| `--enable-WP4-16-stacks` | Enabled | Implement stacks per P4_16 spec |
| `CXXFLAGS='-O0 -g'` | N/A | Debug build with symbols |

For development and debugging, you might want to use:

```bash
./configure CXXFLAGS='-O0 -g' --enable-debugger
```

Sources: [configure.ac:17-244](), [README.md:128-137]()

## Project Structure

BMv2 is organized into several key components:

```mermaid
flowchart TD
    subgraph "Project Structure"
        src["src/"] --> bm_sim["bm_sim/"]
        src --> bm_runtime["bm_runtime/"]
        src --> BMI["BMI/"]
        src --> bf_lpm_trie["bf_lpm_trie/"]
        src --> bm_apps["bm_apps/"]
        
        targets["targets/"] --> simple_switch["simple_switch/"]
        targets --> simple_switch_grpc["simple_switch_grpc/"]
        targets --> psa_switch["psa_switch/"]
        targets --> pna_nic["pna_nic/"]
        targets --> simple_router["simple_router/"]
        targets --> l2_switch["l2_switch/"]
        
        thrift_src["thrift_src/"]
        PI["PI/"]
        services["services/"]
        third_party["third_party/"]
        tools["tools/"]
        include["include/"]
        tests["tests/"]
    end
    
    style src fill:#f9f9f9
    style targets fill:#f9f9f9
    style bm_sim fill:#f9f9f9
    style simple_switch fill:#f9f9f9
```

Key directories:
- `src/bm_sim/`: Core switch behavioral model
- `src/bm_runtime/`: Runtime interfaces
- `targets/`: Switch implementations (simple_switch, psa_switch, etc.)
- `PI/`: Protocol Independent interface
- `thrift_src/`: Thrift service definitions
- `include/`: Header files
- `tests/`: Test suite

Sources: [Makefile.am:3-23](), [configure.ac:304-341]()

## Testing

### Running Tests

BMv2 includes a comprehensive test suite that can be run with:

```bash
make check
```

Note that some tests may require root permissions or the use of `sudo` to handle nanomsg sockets:

```bash
sudo make check
```

Sources: [README.md:139-146]()

### Testing Infrastructure

```mermaid
flowchart LR
    subgraph "Testing Framework"
        unit["Unit Tests"] --> check["make check"]
        stress["Stress Tests"] --> check
        cli_tests["CLI Tests"] --> check
        undeter["Undeterministic Tests"] --> check
    end
    
    subgraph "Test Types"
        check --> gtest["Google Test Framework"]
        gtest --> test_files["test_{component}.cpp Files"]
        
        check --> CLI_tests["simple_switch/tests/CLI_tests/"]
        CLI_tests --> run_tests["run_one_test.py"]
        
        check --> mininet["Mininet Tests"]
    end
    
    style unit fill:#f9f9f9
    style check fill:#f9f9f9
    style gtest fill:#f9f9f9
```

The test suite includes:
- Unit tests using Google Test
- CLI tests for testing the command-line interface
- Stress tests (optional, enabled with `--with-stress-tests`)
- Undeterministic tests (can be skipped with `--disable-undeterministic-tests`)

Sources: [configure.ac:34-39](), [configure.ac:91-95](), [README.md:139-146]()

## Docker-based Development

BMv2 provides Docker configurations for development and testing.

### Available Docker Images

| Image | Description |
|-------|-------------|
| `p4lang/behavioral-model:latest` | Latest BMv2 with PI support |
| `p4lang/behavioral-model:stable` | Stable BMv2 with PI support |
| `p4lang/behavioral-model:no-pi` | BMv2 without PI dependencies |

Sources: [.github/workflows/build.yml:1-77](), [Dockerfile:1-58](), [Dockerfile.noPI:1-50]()

### Building Docker Images

To build a Docker image for development:

```bash
docker build -t bmv2-dev --build-arg IMAGE_TYPE=test .
```

To build without PI dependencies:

```bash
docker build -t bmv2-no-pi -f Dockerfile.noPI .
```

Sources: [Dockerfile:5-9](), [Dockerfile.noPI:6-10]()

## Continuous Integration

BMv2 uses GitHub Actions for continuous integration to ensure code quality.

```mermaid
flowchart TD
    subgraph "CI/CD Workflows"
        PR["Pull Request"] --> tests["Test Workflow"]
        push["Push to main"] --> tests
        push --> build["Build & Push Images"]
        push --> docs["Generate Doxygen"]
        
        tests --> matrix["Test Matrix"]
        matrix --> gcc["GCC Build & Test"]
        matrix --> clang8["Clang 8 Build & Test"]
        matrix --> clang10["Clang 10 Build & Test"]
        
        tests --> no_pi["Build & Test without PI"]
        tests --> ubuntu22["Ubuntu 22.04 Test"]
        
        build --> latest["p4lang/behavioral-model:latest"]
        build --> no_pi_img["p4lang/behavioral-model:no-pi"]
        
        docs --> doxygen["Generate Documentation"]
        doxygen --> s3["Upload to S3/bmv2.org"]
    end
    
    style PR fill:#f9f9f9
    style push fill:#f9f9f9
    style tests fill:#f9f9f9
    style matrix fill:#f9f9f9
    style build fill:#f9f9f9
```

The CI workflows:
1. **Test**: Runs on pull requests and pushes to main
   - Tests with multiple compilers (GCC, Clang 8, Clang 10)
   - Tests without PI dependencies
   - Tests on Ubuntu 22.04

2. **Build**: Runs on pushes to main
   - Builds and pushes Docker images
   - Tagged as `latest` for main branch
   - Tagged as `stable` for stable branch

3. **Doxygen**: Generates API documentation
   - Runs on pushes to main
   - Uploads to bmv2.org

Sources: [.github/workflows/test.yml:1-84](), [.github/workflows/build.yml:1-77](), [.github/workflows/doxygen.yml:1-28]()

## Development Guidelines

### Code Organization

The BMv2 codebase is structured around the core behavioral model implementation and various target switches:

```mermaid
classDiagram
    class Switch {
        +init_objects()
        +receive(port, packet)
        +start_and_return()
    }
    
    class SimpleSwitch {
        -ingress_pipeline
        -egress_pipeline
        +process_packet()
    }
    
    class PSASwitch {
        -parser
        -pipeline
        -deparser
    }
    
    class P4Objects {
        +init_objects()
        +init_from_json()
    }
    
    class MatchActionUnit {
        +apply_action()
        +lookup()
    }
    
    Switch <|-- SimpleSwitch
    Switch <|-- PSASwitch
    SimpleSwitch --> P4Objects
    PSASwitch --> P4Objects
    SimpleSwitch --> MatchActionUnit
    
    note for Switch "Base class for all target switches"
    note for P4Objects "Manages P4 program representation"
```

Sources: [configure.ac:304-341](), [Makefile.am:3-23]()

### Build System

BMv2 uses the GNU build system (Autoconf, Automake) to manage the build process:

```mermaid
flowchart LR
    subgraph "Build System"
        src_files["Source Files (.cpp, .h)"] --> makefile_am["Makefile.am"]
        makefile_am --> configure_ac["configure.ac"]
        configure_ac --> autogen["autogen.sh"]
        autogen --> configure["configure"]
        configure --> makefile["Makefile"]
        makefile --> make["make"]
    end
    
    style src_files fill:#f9f9f9
    style makefile_am fill:#f9f9f9
    style configure_ac fill:#f9f9f9
    style makefile fill:#f9f9f9
```

Key build system files:
- `configure.ac`: Autoconf configuration
- `Makefile.am`: Automake templates
- `autogen.sh`: Script to generate configure script
- `third_party/`: External dependencies bundled with the source

Sources: [configure.ac:1-363](), [Makefile.am:1-66]()

## Troubleshooting

### Common Build Issues

| Issue | Solution |
|-------|----------|
| Missing dependencies | Run the appropriate `install_deps*.sh` script |
| Nanomsg errors in tests | Run tests with `sudo make check` |
| Thrift compiler errors | Ensure thrift 0.11.0 or later is installed |
| Missing shared libraries | Run `sudo ldconfig` after installation |
| Compiler warnings as errors | Configure without `--enable-Werror` |

Sources: [README.md:139-146](), [README.md:85-92]()

### Checking Installation

To verify that BMv2 is correctly installed, you can check for the presence of the main executables:

```bash
which simple_switch
which simple_switch_grpc  # If built with gRPC support
```

The location of installed binaries is typically `/usr/local/bin` unless a different prefix was specified during configuration.

Sources: [README.md:122-126]()

---

