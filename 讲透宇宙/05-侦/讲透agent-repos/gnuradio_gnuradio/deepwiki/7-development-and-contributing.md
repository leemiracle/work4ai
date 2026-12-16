<!-- source: DeepWiki mcp.deepwiki.com · repo gnuradio/gnuradio · page 7 Development and Contributing · fetched 2026-11-19 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/make-test.yml](.github/workflows/make-test.yml)
- [.github/workflows/pkg-debian.yml](.github/workflows/pkg-debian.yml)
- [.github/workflows/pkg-fedora.yml](.github/workflows/pkg-fedora.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [cmake/Modules/FindMPLIB.cmake](cmake/Modules/FindMPLIB.cmake)
- [cmake/Modules/GrMiscUtils.cmake](cmake/Modules/GrMiscUtils.cmake)
- [cmake/Modules/GrVersion.cmake](cmake/Modules/GrVersion.cmake)
- [config.h.in](config.h.in)
- [gnuradio-runtime/CMakeLists.txt](gnuradio-runtime/CMakeLists.txt)
- [gnuradio-runtime/gnuradio-runtime.pc.in](gnuradio-runtime/gnuradio-runtime.pc.in)
- [gnuradio-runtime/include/gnuradio/CMakeLists.txt](gnuradio-runtime/include/gnuradio/CMakeLists.txt)
- [gnuradio-runtime/include/gnuradio/version.h.in](gnuradio-runtime/include/gnuradio/version.h.in)
- [gnuradio-runtime/lib/CMakeLists.txt](gnuradio-runtime/lib/CMakeLists.txt)
- [gnuradio-runtime/python/gnuradio/gr/bindings/CMakeLists.txt](gnuradio-runtime/python/gnuradio/gr/bindings/CMakeLists.txt)
- [gnuradio-runtime/python/gnuradio/gr/bindings/python_bindings.cc](gnuradio-runtime/python/gnuradio/gr/bindings/python_bindings.cc)
- [gnuradio-runtime/python/gnuradio/gr/bindings/rpccallbackregister_base_python.cc](gnuradio-runtime/python/gnuradio/gr/bindings/rpccallbackregister_base_python.cc)
- [gnuradio-runtime/python/gnuradio/gr/bindings/rpcmanager_python.cc](gnuradio-runtime/python/gnuradio/gr/bindings/rpcmanager_python.cc)
- [gnuradio-runtime/python/gnuradio/gr/bindings/rpcserver_booter_base_python.cc](gnuradio-runtime/python/gnuradio/gr/bindings/rpcserver_booter_base_python.cc)
- [gr-utils/modtool/templates/gr-newmod/CMakeLists.txt](gr-utils/modtool/templates/gr-newmod/CMakeLists.txt)
- [gr-utils/modtool/templates/gr-newmod/examples/CMakeLists.txt](gr-utils/modtool/templates/gr-newmod/examples/CMakeLists.txt)
- [tools/check_installation_duplicates.bash](tools/check_installation_duplicates.bash)
- [tools/clang_format.py](tools/clang_format.py)
- [tools/collect_coredumps.bash](tools/collect_coredumps.bash)
- [tools/collect_installation.bash](tools/collect_installation.bash)
- [tools/setup_cmake_cache_flags.bash](tools/setup_cmake_cache_flags.bash)
- [tools/template_convert.py](tools/template_convert.py)
- [tox.ini](tox.ini)

</details>



This page describes how to set up a development environment for GNU Radio, understand the project's build system, and contribute code to the project. For information about the general architecture of GNU Radio, refer to [Architecture](#1.1).

## Development Environment Setup

Before you can contribute to GNU Radio, you'll need to set up a development environment.

### Prerequisites

The following dependencies are required to build GNU Radio from source:

- **C/C++ compiler** (GCC or Clang)
- **CMake** (version 3.8 or later)
- **Python** (version 3.6 or later)
- **SWIG**
- **Boost** libraries
- **Various libraries** depending on which components you want to build

For a complete list of dependencies, see the [Installation and Building](#1.2) page.

### Getting the Source Code

Clone the GNU Radio repository:

```bash
git clone https://github.com/gnuradio/gnuradio.git
cd gnuradio
```

Sources: [README.md:63-88]()

### Building GNU Radio

GNU Radio uses CMake as its build system. To build GNU Radio:

```bash
mkdir build
cd build
cmake ..
make -j$(nproc)
```

For development, you may want to install GNU Radio to a custom prefix:

```bash
cmake -DCMAKE_INSTALL_PREFIX=<your-install-location> ..
make install
```

Sources: [.github/workflows/make-test.yml:126-129](), [README.md:79-87]()

## Contribution Workflow

The following diagram illustrates the typical workflow for contributing to GNU Radio:

```mermaid
graph TD
    subgraph "Preparation"
        Fork["Fork GitHub Repository"]
        Clone["Clone Forked Repository"]
        Setup["Setup Development Environment"]
        Branch["Create Feature Branch"]
    end
    
    subgraph "Development"
        Code["Write Code"]
        Format["Format Code"]
        Test["Write and Run Tests"]
        Document["Update Documentation"]
    end
    
    subgraph "Submission"
        Commit["Commit Changes with DCO Sign-off"]
        Push["Push to GitHub"]
        PR["Create Pull Request"]
        Review["Address Review Comments"]
        Merge["Maintainer Merges PR"]
    end
    
    Fork --> Clone
    Clone --> Setup
    Setup --> Branch
    Branch --> Code
    Code --> Format
    Format --> Test
    Test --> Document
    Document --> Commit
    Commit --> Push
    Push --> PR
    PR --> Review
    Review --Approved--> Merge
```

Sources: [CONTRIBUTING.md:1-94](), [.github/pull_request_template.md:1-40]()

## Coding Guidelines

GNU Radio follows specific coding guidelines to maintain code consistency.

### C++ Coding Style

C++ code should follow the style defined in [GREP1](https://github.com/gnuradio/greps/blob/main/grep-0001-coding-guidelines.md). The repository uses clang-format (version 14.0) to enforce code style.

To check if your code adheres to the style guidelines:

```bash
tools/clang_format.py lint
```

To automatically format your code:

```bash
tools/clang_format.py format
```

Sources: [tools/clang_format.py:1-826](), [CONTRIBUTING.md:44-48]()

### Python Coding Style

Python code should follow PEP8 with some exceptions defined in `tox.ini`:

```
max-line-length = 120
extend-ignore = E265,E266,E275,E402,E501,E704,E712,E713,E714,E711,E721,E722,E741,W504,W605
```

Sources: [tox.ini:1-9](), [.github/workflows/make-test.yml:45-59]()

### Git Commit Messages

Commit messages should follow this format:
- Subject line begins with the component followed by a colon (e.g., `runtime:`)
- Keep subject lines under 50 characters
- Separate the subject from the body with a blank line
- Wrap the body at 72 characters
- Use the body to explain what and why, not how

Sources: [CONTRIBUTING.md:56-65]()

## DCO Sign-off Process

GNU Radio requires all contributions to be signed using the Developer's Certificate of Origin (DCO). This certifies that you have the right to submit your code to the project.

To sign your commits, use the `-s` flag:

```bash
git commit -s -m "Your commit message"
```

This will add a "Signed-off-by" line to your commit message.

Sources: [CONTRIBUTING.md:26-41](), [DCO.txt:1-40]()

## Pull Request Process

```mermaid
graph TD
    subgraph "Pull Request Creation"
        Create["Create Pull Request"]
        Template["Fill PR Template<br/>- Description<br/>- Related Issue<br/>- Affected Areas<br/>- Testing Done<br/>- Checklist"]
        Submit["Submit PR"]
    end
    
    subgraph "Automated Checks"
        Formatting["Code Formatting Check"]
        HashCheck["Binding Hash Check"]
        Tests["CI Tests on Multiple Platforms"]
    end
    
    subgraph "Review Process"
        PeerReview["Peer Review"]
        Feedback["Address Feedback"]
        Approval["Get Approval"]
    end
    
    subgraph "Merge Process"
        Merge["Maintainer Merges PR"]
        Squash["Squash Commits if Needed"]
    end
    
    Create --> Template
    Template --> Submit
    Submit --> Formatting
    Submit --> HashCheck
    Submit --> Tests
    
    Formatting --> PeerReview
    HashCheck --> PeerReview
    Tests --> PeerReview
    
    PeerReview --> Feedback
    Feedback --Changes Made--> PeerReview
    PeerReview --Approved--> Approval
    Approval --> Merge
    Merge --> Squash
```

When creating a pull request:

1. Use the provided PR template
2. Reference any related issues
3. Explain what areas of the code are affected
4. Describe how you tested your changes
5. Complete the checklist

GNU Radio follows the "buddy principle": for every PR you submit, you should review another PR.

Sources: [.github/pull_request_template.md:1-40](), [CONTRIBUTING.md:77-84]()

## Continuous Integration and Delivery

GNU Radio uses GitHub Actions for continuous integration and delivery.

### CI/CD Pipeline

```mermaid
graph TD
    subgraph "CI Triggers"
        PR["Pull Request"]
        Push["Push to main"]
    end
    
    subgraph "Initial Checks"
        Hashes["Check Binding Hashes"]
        CppFormat["Check C++ Formatting"]
        PyFormat["Check Python Formatting"]
    end
    
    subgraph "Build Matrix"
        Ubuntu2004["Ubuntu 20.04"]
        Ubuntu2204["Ubuntu 22.04"]
        Ubuntu2404["Ubuntu 24.04"]
        Fedora40["Fedora 40"]
        Fedora41["Fedora 41 (clang)"]
        Debian12["Debian 12"]
        Debian11["Debian 11 (32-bit)"]
        MinGW["Windows (MinGW-w64)"]
    end
    
    subgraph "Build Steps"
        CMake["CMake Configuration"]
        Make["Build"]
        Test["Run Tests"]
        Install["Test Installation"]
        PythonTest["Test Python Imports"]
    end
    
    PR --> Hashes
    Push --> Hashes
    
    Hashes --> CppFormat
    CppFormat --> PyFormat
    
    PyFormat --> Ubuntu2004
    PyFormat --> Ubuntu2204
    PyFormat --> Ubuntu2404
    PyFormat --> Fedora40
    PyFormat --> Fedora41
    PyFormat --> Debian12
    PyFormat --> Debian11
    PyFormat --> MinGW
    
    Ubuntu2004 --> CMake
    Ubuntu2204 --> CMake
    Ubuntu2404 --> CMake
    Fedora40 --> CMake
    Fedora41 --> CMake
    Debian12 --> CMake
    Debian11 --> CMake
    MinGW --> CMake
    
    CMake --> Make
    Make --> Test
    Test --> Install
    Install --> PythonTest
```

The CI system runs several steps:
1. **Check binding hashes** - Verifies that C++ binding files are up-to-date
2. **Check formatting** - Ensures code follows style guidelines
3. **Build matrix** - Builds GNU Radio on multiple platforms/configurations
4. **Test** - Runs the test suite
5. **Install** - Tests installation
6. **Python test** - Verifies Python bindings work

Sources: [.github/workflows/make-test.yml:1-238]()

### Packaging

GNU Radio also has workflows for packaging:
- Debian/Ubuntu packages via Launchpad
- Fedora packages via COPR
- Conda packages

Sources: [.github/workflows/pkg-debian.yml:1-77](), [.github/workflows/pkg-fedora.yml:1-77](), [.conda-forge.yml:1-55]()

## Build System Architecture

GNU Radio uses CMake as its build system. The following diagram shows the components of the build system:

```mermaid
graph TD
    subgraph "CMake Build Configuration"
        CMake["CMake"]
        GrBoost["GrBoost.cmake<br/>(Boost Integration)"]
        GrPython["GrPython.cmake<br/>(Python Integration)"]
        GrTest["GrTest.cmake<br/>(Testing Framework)"]
        GrSWIG["GrSwig.cmake<br/>(SWIG Integration)"]
    end
    
    subgraph "Source Organization"
        Runtime["gnuradio-runtime"]
        GrBlocks["gr-blocks"]
        GrModules["Other gr-* Modules"]
        GRC["GNU Radio Companion"]
        Docs["Documentation"]
    end
    
    subgraph "Build Outputs"
        Libraries["C++ Libraries"]
        Bindings["Python Bindings"]
        Executables["Executables"]
        Tests["Test Programs"]
        DocsOut["Documentation Files"]
    end
    
    CMake --> GrBoost
    CMake --> GrPython
    CMake --> GrTest
    CMake --> GrSWIG
    
    GrBoost --> Runtime
    GrPython --> Runtime
    GrSWIG --> Runtime
    GrTest --> Runtime
    
    Runtime --> GrBlocks
    Runtime --> GrModules
    Runtime --> GRC
    
    Runtime --> Libraries
    GrBlocks --> Libraries
    GrModules --> Libraries
    GRC --> Libraries
    
    Libraries --> Bindings
    Libraries --> Executables
    Libraries --> Tests
    
    Docs --> DocsOut
```

Sources: [.github/workflows/make-test.yml:119-164](), [.conda/recipe/meta.yaml:33-46]()

## Testing Framework

GNU Radio uses CTest for testing. Tests are located in each module, typically in directories named `qa` (Quality Assurance).

### Writing Tests

Test files usually follow these naming conventions:
- C++ tests: `qa_*.cc`
- Python tests: `qa_*.py`

Python tests typically use `gr_unittest`, which extends Python's unittest framework.

Example of a Python test:

```python
# Example test structure
from gnuradio import gr, gr_unittest, blocks

class qa_example(gr_unittest.TestCase):
    def setUp(self):
        self.tb = gr.top_block()
        
    def tearDown(self):
        self.tb = None
        
    def test_001_t(self):
        # Test implementation
        self.assertEqual(expected, actual)
```

Sources: [gr-blocks/python/blocks/qa_message_debug.py:1-70](), [gr-blocks/python/blocks/qa_message_strobe.py:1-70]()

### Running Tests

Tests are run using CTest:

```bash
cd build
ctest
```

To run a specific test:

```bash
ctest -R test_name
```

Sources: [.github/workflows/make-test.yml:139-142]()

## Documentation System

GNU Radio uses Doxygen for code documentation. Documentation is generated from:

1. Doxygen comments in the source code
2. Standalone documentation files in the `docs/doxygen` directory

### Writing Documentation

For C++ code, use Doxygen-style comments:

```cpp
/**
 * \brief Brief description
 *
 * Detailed description
 *
 * \param param1 Description of first parameter
 * \param param2 Description of second parameter
 * \return Description of return value
 */
```

For Python code, use docstrings:

```python
def function(param1, param2):
    """
    Brief description
    
    Detailed description
    
    Parameters
    ----------
    param1 : type
        Description of param1
    param2 : type
        Description of param2
        
    Returns
    -------
    type
        Description of return value
    """
```

Sources: [docs/doxygen/doxypy.py:1-447](), [docs/doxygen/doxyxml/doxyindex.py:1-295]()

### Generating Documentation

To build the documentation:

```bash
cd build
cmake -DENABLE_DOXYGEN=ON ..
make docs
```

The generated documentation will be in `build/docs/doxygen/html`.

Sources: [.github/workflows/make-test.yml:77-81]()

## Summary

Contributing to GNU Radio involves understanding the build system, following coding guidelines, writing good tests, and documenting your code. The CI/CD pipeline helps ensure that contributions meet quality standards across multiple platforms.

To summarize the contribution process:
1. Set up your development environment
2. Make your changes following the coding guidelines
3. Write tests for your changes
4. Sign your commits with DCO
5. Create a pull request
6. Address review feedback
7. After approval, your changes will be merged

Sources: [CONTRIBUTING.md:1-94](), [.github/pull_request_template.md:1-40]()

---

