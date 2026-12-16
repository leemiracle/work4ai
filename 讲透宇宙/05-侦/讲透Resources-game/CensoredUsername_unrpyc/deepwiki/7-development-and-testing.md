<!-- source: DeepWiki mcp.deepwiki.com · repo CensoredUsername/unrpyc · page 7 Development and Testing · fetched 2026-11-16 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [bintray-template.json](bintray-template.json)
- [make-bintray-json.sh](make-bintray-json.sh)
- [setup.py](setup.py)

</details>



This document provides information for developers who want to contribute to or modify the unrpyc Ren'Py script decompiler. It covers development environment setup, repository structure, testing processes, and packaging information. For details about using unrpyc as an end-user, see [Installation and Usage](#2). For specific information about the testing framework implementation, see [Testing Framework](#7.1).

## Development Environment Setup

Setting up a development environment for unrpyc is straightforward:

1. **Clone the repository**
   ```bash
   git clone https://github.com/CensoredUsername/unrpyc.git
   cd unrpyc
   ```

2. **Install in development mode**
   For development work, install the package in editable mode:
   ```bash
   pip install -e .
   ```

This development mode installation allows you to modify the source code while having the package available for execution anywhere in your Python environment.

Sources: [setup.py:1-17]()

## Repository Structure

### Development Directory Layout

```mermaid
graph TD
    subgraph "Source Code Modules"
        decompiler_pkg["decompiler/"]
        decompiler_init["decompiler/__init__.py<br>Main decompiler logic"]
        util["decompiler/util.py<br>DecompilerBase class"]
        sl2["decompiler/sl2decompiler.py<br>SL2Decompiler class"]
        atl["decompiler/atldecompiler.py<br>ATLDecompiler class"]
        testcasedec["decompiler/testcasedecompiler.py<br>TestcaseDecompiler class"]
        magic["decompiler/magic.py<br>Safe unpickling"]
        astdump["decompiler/astdump.py<br>AST pretty printing"]
        
        decompiler_pkg --> decompiler_init
        decompiler_pkg --> util
        decompiler_pkg --> sl2
        decompiler_pkg --> atl
        decompiler_pkg --> testcasedec
        decompiler_pkg --> magic
        decompiler_pkg --> astdump
    end
    
    subgraph "Entry Points"
        cli["unrpyc.py<br>Command-line interface"]
        deob["deobfuscate.py<br>Deobfuscation module"]
    end
    
    subgraph "Test Framework"
        testdir["testcases/"]
        originals["testcases/originals/<br>Source .rpy files"]
        compiled["testcases/compiled/<br>Compiled .rpyc files"]
        expected["testcases/expected/<br>Expected output .rpy files"]
        
        testdir --> originals
        testdir --> compiled
        testdir --> expected
    end
    
    subgraph "Packaging Assets"
        setup["setup.py<br>Python package configuration"]
        manifest["MANIFEST.in<br>Package file manifest"]
        unrpyc_dir["un.rpyc/<br>Game injection files"]
    end
    
    decompiler_pkg --> cli
    decompiler_pkg --> unrpyc_dir
```

Sources: [.gitignore:1-23](), [setup.py:1-17]()

### Test Directory Organization

The repository includes a structured testing framework with dedicated directories:

- `testcases/originals/` - Original Ren'Py script (`.rpy`) files used as test inputs
- `testcases/compiled/` - Compiled script (`.rpyc`) files that will be decompiled during tests
- `testcases/expected/` - Expected output files after decompilation for comparison

These directories are specifically preserved in the `.gitignore` file with negated rules, ensuring test cases are tracked in version control while other generated files are ignored.

Sources: [.gitignore:10-22]()

## Development Workflow

### Core Development Process

```mermaid
flowchart TD
    issue["Identify Issue or Feature"] --> branch["Create Git Branch"]
    branch --> implement["Modify Decompiler Classes"]
    implement --> testcase["Add/Update Test Cases"]
    testcase --> test["Run Decompiler on Test .rpyc Files"]
    test --> compare["Compare with Expected Output"]
    compare -->|"Match"| pr["Create Pull Request"]
    compare -->|"Differences"| implement
    
    subgraph "Key Files Modified"
        dm["decompiler/__init__.py"]
        du["decompiler/util.py"]
        dsl["decompiler/sl2decompiler.py"]
        datl["decompiler/atldecompiler.py"]
    end
    
    implement --- dm
    implement --- du
    implement --- dsl
    implement --- datl
```

The typical development workflow involves:

1. Identifying an issue or new feature to implement
2. Creating a branch for development
3. Modifying the relevant decompiler classes and methods
4. Adding or updating test cases to verify the changes
5. Running the decompiler against test cases and comparing outputs
6. Submitting a pull request when tests pass

Sources: [.gitignore:10-22](), [setup.py:1-17]()

## Testing Methodology

### Test Execution Flow

```mermaid
flowchart LR
    input["testcases/originals/*.rpy"] --> compile["Compile with Ren'Py"]
    compile --> compiled["testcases/compiled/*.rpyc"]
    compiled --> decompile["Run unrpyc.py Decompiler"]
    decompile --> output["Generated .rpy Files"]
    output --> compare{"Compare with Expected"}
    expected["testcases/expected/*.rpy"] --> compare
    compare -->|"Match"| pass["Test Passes"]
    compare -->|"Difference"| fail["Test Fails<br>Debug Decompiler Code"]
```

The testing process verifies that the decompiler can correctly reconstruct Ren'Py scripts from compiled files. Test cases cover various Ren'Py language features and edge cases to ensure broad compatibility.

### Test Case Development

When creating new test cases:

1. Create original `.rpy` files in `testcases/originals/` with specific language features or syntax
2. Compile them using Ren'Py to create `.rpyc` files in `testcases/compiled/`
3. For new features, manually create expected output in `testcases/expected/` or use a verified working version to generate the reference files
4. Run tests to verify that decompilation produces the expected output

The test suite should cover various Ren'Py features:
- Basic script statements (say, menu, labels)
- Screen language (SL2) constructs
- Animation and transformation language (ATL) features
- Python functions and classes
- Edge cases and complex expressions

Sources: [.gitignore:20-22]()

## Building and Packaging

### Python Package Structure

The `setup.py` file defines unrpyc as a Python package with the following components:

| Component | Value |
|-----------|-------|
| Name | `unrpyc` |
| Version | `0.1` |
| Description | "Tool to decompile Ren'Py compiled .rpyc script files." |
| Modules | `unrpyc`, `.deobfuscate` |
| Packages | `decompiler` |
| Scripts | `unrpyc.py` |

To build the Python package:
```bash
python setup.py sdist bdist_wheel
```

Sources: [setup.py:7-17]()

### Game Injection Package

For the game injection method (placing `un.rpyc` in a game's directory):

1. The `un.rpyc` directory contains the necessary files for creating the injection package
2. Bintray was previously used as a distribution platform, with templates in `bintray-template.json`
3. The `make-bintray-json.sh` script generates the Bintray configuration file

The deployment process uses Git branch names and tags for versioning:
```bash
sed -e s/BRANCHNAME/${TRAVIS_BRANCH}/ -e s/VERSION/$(git describe --tags)/ bintray-template.json > bintray.json
```

Sources: [bintray-template.json:1-18](), [make-bintray-json.sh:1-2]()

## Continuous Integration

The repository uses Travis CI for automated testing and deployments. The build process:

1. Tests the codebase against test cases
2. Creates packages for distribution
3. Deploys packages to distribution platforms on successful builds

The `make-bintray-json.sh` script and `bintray-template.json` files suggest that Bintray was used for distributing the compiled `un.rpyc` file.

Sources: [make-bintray-json.sh:1-2](), [bintray-template.json:1-18]()

## Contributing Guidelines

When contributing to unrpyc:

1. Follow the existing code style patterns
2. Add appropriate tests for new functionality or bug fixes
3. Ensure compatibility with different Ren'Py versions where possible
4. Update documentation as needed
5. Use clear commit messages explaining the purpose of changes

The most commonly modified files for feature development are:
- `decompiler/__init__.py` - Core decompiler functionality
- `decompiler/util.py` - Base classes and utilities
- Specialized decompilers for specific language features:
  - `decompiler/sl2decompiler.py` - Screen Language
  - `decompiler/atldecompiler.py` - Animation/Transformation Language

Sources: [setup.py:1-17](), [.gitignore:10-22]()

## Handling Version Compatibility

unrpyc aims to support multiple versions of Ren'Py, which introduces some development challenges:

1. Ren'Py's bytecode and AST structure can change between versions
2. Decompiler code may need version-specific handling for different Ren'Py versions
3. Test cases should ideally cover multiple Ren'Py versions to ensure broad compatibility

When adding support for new Ren'Py versions:
- Update relevant decompiler classes to handle new or changed AST nodes
- Add test cases that demonstrate the new syntax or features
- Maintain backward compatibility with older Ren'Py versions where possible

Sources: [.gitignore:10-22]()

---

