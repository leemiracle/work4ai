<!-- source: DeepWiki mcp.deepwiki.com · repo quantopian/pyfolio · page 6 Development Guide · fetched 2026-11-12 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [conda/bld.bat](conda/bld.bat)
- [conda/build.sh](conda/build.sh)
- [conda/meta.yaml](conda/meta.yaml)
- [mkdocs.yml](mkdocs.yml)
- [pyfolio/__init__.py](pyfolio/__init__.py)
- [pyfolio/ipycompat.py](pyfolio/ipycompat.py)
- [pyfolio/tests/test_nbs.py](pyfolio/tests/test_nbs.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This guide provides essential information for developers who want to contribute to PyFolio. It covers development environment setup, testing procedures, documentation practices, and contribution workflows. For information about using PyFolio in your own projects, refer to the [Overview](#1) and [Usage Examples](#5).

## Installation and Setup for Development

### Setting Up a Development Environment

To set up PyFolio for development, follow these steps:

1. Clone the repository:
   ```bash
   git clone https://github.com/quantopian/pyfolio.git
   cd pyfolio
   ```

2. Install development dependencies:
   ```bash
   pip install -e .[all]
   ```

   This command installs PyFolio in development mode with all the dependencies needed for testing.

### Dependencies

PyFolio has several dependencies that need to be installed for development:

```mermaid
graph TD
    subgraph "Development Dependencies"
        core["Core Dependencies"]
        test["Test Dependencies"]
        all["All Dependencies"]
    end
    
    subgraph "Core Requirements"
        ipython["ipython"]
        matplotlib["matplotlib>=1.4.0"]
        numpy["numpy>=1.11.1"]
        pandas["pandas>=0.18.1"]
        pytz["pytz>=2014.10"]
        scipy["scipy>=0.14.0"]
        sklearn["scikit-learn>=0.16.1"]
        seaborn["seaborn>=0.7.1"]
        empyrical["empyrical>=0.5.0"]
    end
    
    subgraph "Test Requirements"
        nose["nose>=1.3.7"]
        nose_param["nose-parameterized>=0.5.0"]
        runipy["runipy>=0.1.3"]
    end
    
    core --> ipython
    core --> matplotlib
    core --> numpy
    core --> pandas
    core --> pytz
    core --> scipy
    core --> sklearn
    core --> seaborn
    core --> empyrical
    
    test --> nose
    test --> nose_param
    test --> runipy
    
    all --> core
    all --> test
```

Sources: [setup.py:44-61]()

### Python Version Compatibility

PyFolio supports Python 2.7, 3.4, and 3.5. The CI system tests against these versions to ensure compatibility.

Sources: [setup.py:29-40](), [.travis.yml:4-6]()

## Repository Structure

The PyFolio repository is organized as follows:

```mermaid
graph TD
    root["Repository Root"]
    pyfolio["pyfolio/"]
    tests["pyfolio/tests/"]
    examples["examples/"]
    conda["conda/"]
    docs["docs/"]
    
    root --> pyfolio
    root --> examples
    root --> conda
    root --> docs
    
    pyfolio --> tests
    
    subgraph "Core Modules"
        tears["tears.py"]
        plotting["plotting.py"]
        timeseries["timeseries.py"]
        utils["utils.py"]
        pos["pos.py"]
        txn["txn.py"]
        perf_attrib["perf_attrib.py"]
        roundtrips["round_trips.py"]
        capacity["capacity.py"]
    end
    
    pyfolio --> tears
    pyfolio --> plotting
    pyfolio --> timeseries
    pyfolio --> utils
    pyfolio --> pos
    pyfolio --> txn
    pyfolio --> perf_attrib
    pyfolio --> roundtrips
    pyfolio --> capacity
```

Sources: [pyfolio/__init__.py:1-19](), [setup.py:74-75]()

## Testing Framework

PyFolio uses `nose` as its testing framework. Tests are located in the `pyfolio/tests/` directory.

### Running Tests

To run the tests:

```bash
nosetests
```

For a specific test file:

```bash
nosetests pyfolio/tests/test_file.py
```

### Notebook Tests

PyFolio includes a system to test example notebooks using `runipy`:

```mermaid
graph TD
    test_nbs["test_nbs.py"]
    notebook_runner["NotebookRunner"]
    examples["example/*.ipynb files"]
    
    test_nbs --> notebook_runner
    notebook_runner --> examples
    
    subgraph "Testing Process"
        find["Find all notebooks"]
        read["Read notebook"]
        run["Run notebook"]
        validate["Validate no exceptions"]
    end
    
    find --> read
    read --> run
    run --> validate
```

The notebook testing system loads each notebook in the `examples/` directory and executes all cells, checking for exceptions.

Sources: [pyfolio/tests/test_nbs.py:1-22](), [setup.py:56]()

### Continuous Integration

PyFolio uses Travis CI for continuous integration testing. The CI configuration is defined in `.travis.yml` and tests:

- Python 2.7 with pandas 0.18.1
- Python 3.7 with pandas 0.25.0

The CI process also includes a linting step using `flake8` to ensure code quality.

Sources: [.travis.yml:1-55]()

## Documentation

PyFolio's documentation is built using MkDocs, a Markdown-based documentation system.

### Documentation Structure

The documentation is organized as follows:

```mermaid
graph TD
    mkdocs["mkdocs.yml"]
    index["docs/index.md"]
    whatsnew["docs/whatsnew.md"]
    
    tutorials["Tutorial notebooks"]
    single_stock["Single stock example"]
    zipline_algo["Zipline algorithm example"]
    sector["Sector analysis example"]
    round_trip["Round trip analysis example"]
    slippage["Slippage analysis example"]
    
    mkdocs --> index
    mkdocs --> whatsnew
    mkdocs --> tutorials
    
    tutorials --> single_stock
    tutorials --> zipline_algo
    tutorials --> sector
    tutorials --> round_trip
    tutorials --> slippage
```

Sources: [mkdocs.yml:1-16]()

### Building Documentation

To build the documentation:

1. Install MkDocs:
   ```bash
   pip install mkdocs
   ```

2. Build the documentation:
   ```bash
   mkdocs build
   ```

3. To preview the documentation locally:
   ```bash
   mkdocs serve
   ```

### Documentation Guidelines

When adding or updating documentation:

1. Use Markdown syntax for all documentation files
2. Place example notebooks in the `examples/` directory
3. Add notebook references to `mkdocs.yml` if they should appear in the documentation
4. Ensure all public functions have proper docstrings

## Contribution Workflow

The recommended workflow for contributing to PyFolio is:

```mermaid
graph LR
    fork["Fork repository"]
    clone["Clone fork locally"]
    branch["Create feature branch"]
    develop["Make changes"]
    test["Run tests"]
    document["Update documentation"]
    push["Push changes"]
    pr["Create pull request"]
    
    fork --> clone
    clone --> branch
    branch --> develop
    develop --> test
    test --> document
    document --> push
    push --> pr
    
    subgraph "Quality Checks"
        style_check["Run flake8"]
        unit_tests["Run unit tests"]
        notebook_tests["Run notebook tests"]
    end
    
    test --> style_check
    test --> unit_tests
    test --> notebook_tests
```

### Pull Request Guidelines

When submitting a pull request:

1. Create a feature branch for your changes
2. Ensure all tests pass by running `nosetests`
3. Add tests for new functionality
4. Update documentation as needed
5. Follow the existing code style
6. Add an entry to the changelog if appropriate

### Code Style

PyFolio follows PEP 8 Python style guidelines. Use `flake8` to check your code for style issues:

```bash
flake8 pyfolio
```

This is the same check that's run in the CI process.

Sources: [.travis.yml:43-44]()

## Package Distribution

PyFolio is distributed through PyPI and Conda. The package configuration is managed through `setup.py` and Conda recipe files.

### Building a conda package

The conda recipe is located in the `conda/` directory. To build a conda package:

```bash
cd conda
conda build .
```

Sources: [conda/meta.yaml:1-44](), [conda/build.sh:1-10](), [conda/bld.bat:1-9]()

## IPython Compatibility

PyFolio maintains compatibility with different versions of IPython through its `ipycompat.py` module. This module handles importing from different locations depending on the IPython version.

Sources: [pyfolio/ipycompat.py:1-20]()

---

This development guide provides the essential information needed to start contributing to PyFolio. For more detailed information about the system architecture and components, refer to the [Core Architecture](#2) documentation.

---

