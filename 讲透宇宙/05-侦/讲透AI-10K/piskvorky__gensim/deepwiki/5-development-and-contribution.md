<!-- source: DeepWiki mcp.deepwiki.com · repo piskvorky/gensim · page 5 Development and Contribution · fetched 2026-11-19 -->

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/build-docs.yml](.github/workflows/build-docs.yml)
- [.github/workflows/build-wheels.yml](.github/workflows/build-wheels.yml)
- [.github/workflows/installwheel.py](.github/workflows/installwheel.py)
- [.github/workflows/linters.yml](.github/workflows/linters.yml)
- [.github/workflows/test_wheel.py](.github/workflows/test_wheel.py)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [HACKTOBERFEST.md](HACKTOBERFEST.md)
- [ISSUE_TEMPLATE.md](ISSUE_TEMPLATE.md)
- [MANIFEST.in](MANIFEST.in)
- [config.sh](config.sh)
- [continuous_integration/upgrade_pip_py310.py](continuous_integration/upgrade_pip_py310.py)
- [docs/notebooks/Any2Vec_Filebased.ipynb](docs/notebooks/Any2Vec_Filebased.ipynb)
- [docs/src/apiref.rst](docs/src/apiref.rst)
- [docs/src/conf.py](docs/src/conf.py)
- [docs/src/sphinx_rtd_theme/layouthome.html](docs/src/sphinx_rtd_theme/layouthome.html)
- [docs/src/support.rst](docs/src/support.rst)
- [gensim/__init__.py](gensim/__init__.py)
- [gensim/models/__init__.py](gensim/models/__init__.py)
- [gensim/models/rpmodel.py](gensim/models/rpmodel.py)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This page provides comprehensive information for developers who want to contribute to Gensim. It covers the build system, testing framework, continuous integration pipeline, and guidelines for contributing to the project. For specific details about the inner workings of core components like Word Embeddings or Topic Models, see [Core Components](#2).

## Setting Up Development Environment

To set up a local development environment for Gensim:

1. **Fork and clone the repository**:
   ```bash
   git clone https://github.com/YOUR-USERNAME/gensim.git
   cd gensim
   ```
   [CONTRIBUTING.md:11-13]()

2. **Install development dependencies**:
   Gensim uses different test extras depending on the operating system.
   ```bash
   pip install -e .[test]      # On Linux/macOS
   pip install -e .[test-win]  # On Windows
   ```
   [CONTRIBUTING.md:18-20](), [setup.py:272-293]()

3. **Install documentation dependencies** (optional):
   ```bash
   pip install -e .[docs]
   ```
   [setup.py:263-270]()

Sources: [CONTRIBUTING.md:11-20](), [setup.py:263-293]()

## Build System Architecture

Gensim's build system is designed to compile high-performance Cython extensions while maintaining compatibility across platforms and Python versions.

### Build System Overview

```mermaid
flowchart TD
    subgraph "Build Process"
        setup["setup.py"]
        pyproject["pyproject.toml"]
        manifest["MANIFEST.in"]
        
        cython_check["need_cython()"]
        make_ext["make_c_ext() / make_cpp_ext()"]
        build_ext["CustomBuildExt class"]
        numpy_include["numpy.get_include()"]
        cythonize["Cython.Build.cythonize()"]
    end

    subgraph "Native Extensions"
        c_ext["C Extensions (c_extensions)"]
        cpp_ext["C++ Extensions (cpp_extensions)"]
    end

    setup --> cython_check
    pyproject --> build_ext
    cython_check --> make_ext
    make_ext --> build_ext
    build_ext --> numpy_include
    numpy_include --> cythonize
    cythonize --> c_ext
    cythonize --> cpp_ext
    manifest --> setup
```

The build system revolves around `setup.py`, which defines C and C++ extensions. The `CustomBuildExt` class handles bootstrapping, ensuring `numpy` and `Cython` are available and correctly configured before compilation.

Sources: [setup.py:23-37](), [setup.py:95-125](), [pyproject.toml:1-12](), [MANIFEST.in:1-37]()

### Cython Extensions

Gensim uses Cython to optimize performance-critical code. The extensions are defined in `setup.py`:

| Extension Type | Module Name | Source Path |
| :--- | :--- | :--- |
| **C** | `gensim.models.word2vec_inner` | `gensim/models/word2vec_inner.c` |
| **C** | `gensim.corpora._mmreader` | `gensim/corpora/_mmreader.c` |
| **C** | `gensim.models.fasttext_inner` | `gensim/models/fasttext_inner.c` |
| **C** | `gensim._matutils` | `gensim/_matutils.c` |
| **C** | `gensim.models.nmf_pgd` | `gensim/models/nmf_pgd.c` |
| **C** | `gensim.similarities.fastss` | `gensim/similarities/fastss.c` |
| **C++** | `gensim.models.doc2vec_inner` | `gensim/models/doc2vec_inner.cpp` |
| **C++** | `gensim.models.word2vec_corpusfile` | `gensim/models/word2vec_corpusfile.cpp` |

For details, see [Build System](#5.1).

Sources: [setup.py:23-37]()

## Testing Framework

Gensim has a comprehensive testing infrastructure to ensure code quality across platforms.

### Test Structure

```mermaid
flowchart TD
    subgraph "Test Infrastructure"
        pytest["pytest runner"]
        test_dir["gensim/test/"]
        test_data["gensim/test/test_data/"]
    end
    
    subgraph "Base Classes & Utils"
        corpus_case["CorpusTestCase"]
        sim_abc["_TestSimilarityABC"]
        nosy["nosy.py (File Watcher)"]
    end
    
    test_dir --> test_data
    pytest --> test_dir
    test_dir --> corpus_case
    test_dir --> sim_abc
```

The testing framework uses `pytest` to run tests. CI workflows execute tests on Ubuntu, Windows, and macOS for Python versions 3.9 through 3.13.

For details, see [Testing Framework](#5.3).

Sources: [.github/workflows/tests.yml:55-80](), [.github/workflows/build-wheels.yml:57-81](), [MANIFEST.in:1]()

## CI/CD Pipeline

Gensim uses GitHub Actions for continuous integration, linting, and automated wheel distribution.

### CI/CD Workflow

```mermaid
flowchart TD
    subgraph "GitHub Actions"
        push["Push/PR to develop"]
        linters["linters.yml"]
        tests["tests.yml"]
        build_wheels["build-wheels.yml"]
        build_docs["build-docs.yml"]
    end
    
    subgraph "Deployment"
        s3["s3://gensim-wheels/"]
        pypi["PyPI (Release)"]
    end
    
    push --> linters
    linters --> tests
    linters --> build_wheels
    build_wheels --> s3
    build_docs --> build_wheels
```

The pipeline includes:
1. **Linting**: Code style checks using `flake8`. [CONTRIBUTING.md:23]()
2. **Testing**: Matrix testing across OS and Python versions. [.github/workflows/tests.yml:62-77]()
3. **Wheel Building**: Using `cibuildwheel` for multiple architectures (x86_64, aarch64, arm64). [.github/workflows/build-wheels.yml:38-48]()
4. **Documentation**: Automated Sphinx builds. [.github/workflows/build-docs.yml:42-45]()

For details, see [CI/CD Pipeline](#5.2).

Sources: [.github/workflows/tests.yml:1-11](), [.github/workflows/build-wheels.yml:1-56](), [.github/workflows/build-docs.yml:9-10]()

## Documentation System

Gensim uses Sphinx to generate documentation from RST files and Python docstrings.

- **Configuration**: Managed in `docs/src/conf.py`. [docs/src/conf.py:1-21]()
- **Theme**: Uses `sphinx_rtd_theme`. [docs/src/conf.py:24]()
- **Extensions**: Includes `autodoc`, `napoleon`, and `sphinx_gallery`. [docs/src/conf.py:28-34]()

To build documentation locally:
```bash
python setup.py build_ext --inplace
make -C docs/src clean html
```
[CONTRIBUTING.md:24](), [.github/workflows/tests.yml:52-53]()

Sources: [docs/src/conf.py:24-34](), [CONTRIBUTING.md:24]()

## Contribution Guidelines

### Development Workflow
1. Fork the repository and create a branch from `develop`. [CONTRIBUTING.md:11-13]()
2. Implement changes and add unit tests in `gensim/test/`. [CONTRIBUTING.md:21-25]()
3. Verify PEP8 compliance: `flake8 --ignore E12,W503 --max-line-length 120 --show-source gensim`. [CONTRIBUTING.md:23]()
4. Submit a Pull Request with a clear description and reference to any fixed issues. [CONTRIBUTING.md:27-30]()

### Versioning
The project version is maintained in `gensim/__init__.py`.
- **Current Version**: 4.4.0 [gensim/__init__.py:7]()

Sources: [CONTRIBUTING.md:11-30](), [gensim/__init__.py:7]()

---

