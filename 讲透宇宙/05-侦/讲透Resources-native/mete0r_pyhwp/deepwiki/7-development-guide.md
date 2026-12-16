<!-- source: DeepWiki mcp.deepwiki.com · repo mete0r/pyhwp · page 7 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [Makefile](Makefile)
- [buildout.cfg](buildout.cfg)
- [buildouts/components/xalan-j-2.7.2.cfg](buildouts/components/xalan-j-2.7.2.cfg)
- [buildouts/developer.cfg](buildouts/developer.cfg)
- [buildouts/maintainer.cfg](buildouts/maintainer.cfg)
- [buildouts/tester.cfg](buildouts/tester.cfg)
- [buildouts/translator.cfg](buildouts/translator.cfg)
- [buildouts/user.cfg](buildouts/user.cfg)
- [docs/conf.py](docs/conf.py)
- [misc/docs-upload](misc/docs-upload)
- [requirements.txt](requirements.txt)
- [requirements/dev.in](requirements/dev.in)
- [requirements/dev.txt](requirements/dev.txt)
- [requirements/docs.in](requirements/docs.in)
- [requirements/docs.txt](requirements/docs.txt)
- [requirements/lint.txt](requirements/lint.txt)
- [requirements/test.in](requirements/test.in)
- [requirements/test.txt](requirements/test.txt)
- [src/hwp5/compressed.py](src/hwp5/compressed.py)
- [tools/unpack/pyhwp_unpack.py](tools/unpack/pyhwp_unpack.py)
- [tools/unpack/setup.py](tools/unpack/setup.py)
- [tox.ini](tox.ini)
- [tox.ini.in](tox.ini.in)

</details>



## Purpose and Scope

This guide provides a comprehensive overview of the pyhwp development infrastructure, including environment setup, build systems, testing frameworks, and release processes. It is intended for developers who wish to contribute to pyhwp or extend its functionality.

For specific subsystems, see:
- Development environment setup procedures: [Development Environment Setup](#7.1)
- Build system internals: [Build System](#7.2)
- Testing procedures: [Testing Framework](#7.4)
- Documentation contribution: [Documentation Build System](#7.9)

## Development Infrastructure Overview

The pyhwp project employs a sophisticated multi-layered development infrastructure designed to support Python 2.7-3.8, PyPy, and Jython 2.7. The system is built around three core technologies:

| Technology | Purpose | Configuration Files |
|------------|---------|-------------------|
| **pip-tools** | Reproducible dependency management with lock files | `requirements/*.in` → `requirements/*.txt` |
| **tox** | Multi-environment testing across Python versions | `tox.ini` |
| **buildout** | Development environment bootstrapping | `buildout.cfg`, `buildouts/*.cfg` |
| **Travis CI** | Continuous integration and automated testing | `.travis.yml` |
| **Sphinx** | Multi-language documentation generation | `docs/conf.py` |

Sources: [buildout.cfg:1-20](), [tox.ini:1-45](), [Makefile:1-146](), [.travis.yml:1-54]()

## Build System Architecture

```mermaid
graph TD
    subgraph "Bootstrap Layer"
        VE["virtualenv<br/>Python 2.7 or 3.x"]
        PIPTOOLS["pip-tools<br/>pip-compile<br/>pip-sync"]
        BUILDOUT["buildout<br/>zc.buildout"]
    end
    
    subgraph "Requirements Management"
        REQIN["requirements/*.in<br/>Abstract dependencies"]
        REQTXT["requirements/*.txt<br/>Locked versions"]
        REQDEV["requirements/dev.txt"]
        REQTEST["requirements/test.txt"]
        REQDOCS["requirements/docs.txt"]
        REQLINT["requirements/lint.txt"]
    end
    
    subgraph "Build Targets (Makefile)"
        BOOTSTRAP["make bootstrap"]
        UPDATE["make update-requirements"]
        EXTRACT["make extract-messages"]
        COMPILE["make compile-catalog"]
        TEST["make test"]
        CLITEST["make clitest"]
    end
    
    subgraph "Buildout Components"
        PYHWP["[pyhwp]<br/>zc.recipe.egg"]
        CLITEST_DL["[clitest]<br/>hexagonit.recipe.download"]
        DEVELOPER["buildouts/developer.cfg"]
        TESTER["buildouts/tester.cfg"]
    end
    
    BOOTSTRAP --> VE
    VE --> PIPTOOLS
    PIPTOOLS --> UPDATE
    UPDATE --> REQIN
    REQIN --> REQTXT
    REQTXT --> REQDEV
    REQTXT --> REQTEST
    REQTXT --> REQDOCS
    REQTXT --> REQLINT
    
    BUILDOUT --> PYHWP
    BUILDOUT --> CLITEST_DL
    BUILDOUT --> DEVELOPER
    BUILDOUT --> TESTER
    
    EXTRACT --> "babel extract_messages"
    COMPILE --> "babel compile_catalog"
    
    TEST --> "tox"
    CLITEST --> "bin/clitest"
```

**Build System Architecture**

The build system uses a two-tier approach: **pip-tools** for dependency management and **buildout** for component assembly. The `make bootstrap` target [Makefile:59-64]() initializes a virtualenv, installs pip-tools, and runs buildout to set up the development environment.

Sources: [Makefile:56-84](), [buildout.cfg:1-20](), [requirements/dev.txt:1-460]()

## Development Workflow

```mermaid
graph LR
    subgraph "Initial Setup"
        CLONE["git clone"]
        BOOT["make bootstrap"]
    end
    
    subgraph "Dependency Updates"
        EDITIN["Edit requirements/*.in"]
        COMPILE["pip-compile"]
        SYNC["pip-sync dev.txt"]
    end
    
    subgraph "Development Cycle"
        CODE["Edit source code"]
        UNIT["unittest discover"]
        CLI["clitest"]
        TOX["tox --parallel"]
    end
    
    subgraph "Quality Checks"
        LINT["flake8 pyhwp"]
        MANIFEST["check-manifest"]
        PYROMA["pyroma ."]
    end
    
    subgraph "Documentation"
        EXTRACT_POT["extract_messages"]
        UPDATE_PO["update_catalog"]
        BUILD_DOCS["sphinx-build"]
    end
    
    subgraph "Release"
        VERSION["Update version"]
        SDIST["python setup.py sdist"]
        WHEEL["python setup.py bdist_wheel"]
        UPLOAD["twine upload"]
    end
    
    CLONE --> BOOT
    BOOT --> CODE
    
    EDITIN --> COMPILE
    COMPILE --> SYNC
    SYNC --> CODE
    
    CODE --> UNIT
    UNIT --> CLI
    CLI --> TOX
    TOX --> LINT
    
    LINT --> MANIFEST
    MANIFEST --> PYROMA
    
    CODE --> EXTRACT_POT
    EXTRACT_POT --> UPDATE_PO
    UPDATE_PO --> BUILD_DOCS
    
    PYROMA --> VERSION
    VERSION --> SDIST
    SDIST --> WHEEL
    WHEEL --> UPLOAD
```

**Typical Developer Workflow**

Sources: [Makefile:59-146](), [tox.ini:1-45]()

## Dependency Management Strategy

The project uses **pip-tools** for deterministic dependency resolution, maintaining separate requirement files for different purposes:

| File | Purpose | Dependencies |
|------|---------|--------------|
| `requirements.in` | Core runtime dependencies | `cryptography>=40.0.1`, `lxml>=4.9.2`, `olefile>=0.46` |
| `requirements/test.in` | Testing dependencies | `coverage>=7.2.3` |
| `requirements/lint.in` | Code quality tools | `flake8==3.7.9`, `check-manifest==0.42`, `pyroma==2.6` |
| `requirements/docs.in` | Documentation tools | `sphinx>=1.5`, `sphinx-intl`, `babel>=2.12.1` |
| `requirements/dev.in` | Full development stack | All of the above plus `tox>=4.4.11`, `jupyter`, `zc.buildout>=3.0.1` |

The `pip-compile` command [Makefile:71-83]() generates `.txt` lock files with exact versions and transitive dependencies. The `make update-requirements` target [Makefile:66-68]() compiles all requirement files and synchronizes the current environment.

**Security-conscious versioning**: Both `cryptography>=40.0.1` and `lxml>=4.9.2` have explicit minimum versions addressing CVEs (CVE-2023-0286 and CVE-2022-2309 respectively) [requirements/dev.txt:67,180]().

Sources: [Makefile:66-83](), [requirements/dev.txt:1-460](), [requirements.txt:1-17](), [requirements/test.txt:1-19]()

## Multi-Environment Testing Infrastructure

```mermaid
graph TD
    subgraph "tox.ini Configuration"
        TOXINI["[tox]<br/>envlist"]
        PY27["py27"]
        PY35["py35"]
        PY36["py36"]
        PY37["py37"]
        PY38["py38"]
        PYPY["pypy"]
        PYPY3["pypy3"]
        JY27["jy27"]
        DOCS["docs"]
        LINT["lint"]
    end
    
    subgraph "Test Execution"
        UNITTEST["coverage run -m unittest discover"]
        CLITEST["env LANG=C clitest"]
        SAMPLES["tests/cli_tests/*.txt"]
    end
    
    subgraph "Coverage Collection"
        PARALLEL["--parallel mode"]
        COMBINE["coverage combine .tox/*/tmp"]
        REPORT["coverage report"]
        HTML["coverage html"]
        XML["coverage xml"]
    end
    
    subgraph "External Tools"
        LIBXML["libxml2-utils"]
        XSLTPROC["xsltproc"]
    end
    
    TOXINI --> PY27
    TOXINI --> PY35
    TOXINI --> PY36
    TOXINI --> PY37
    TOXINI --> PY38
    TOXINI --> PYPY
    TOXINI --> PYPY3
    TOXINI --> JY27
    TOXINI --> DOCS
    TOXINI --> LINT
    
    PY27 --> UNITTEST
    PY38 --> UNITTEST
    UNITTEST --> CLITEST
    CLITEST --> SAMPLES
    
    UNITTEST --> PARALLEL
    PARALLEL --> COMBINE
    COMBINE --> REPORT
    REPORT --> HTML
    REPORT --> XML
    
    CLITEST --> LIBXML
    CLITEST --> XSLTPROC
```

**Multi-Environment Testing with tox**

The `tox.ini` configuration [tox.ini:1-45]() defines 10 test environments spanning Python 2.7, 3.5-3.8, PyPy, PyPy3, and Jython 2.7. Each `[testenv]` executes:

1. **Unit tests**: `coverage run --parallel -m unittest discover` [tox.ini:12]()
2. **CLI tests**: `clitest` for command-line interface validation [tox.ini:14]()
3. **Coverage aggregation**: Results from all environments are combined [Makefile:129]()

The Jython environment requires special setup with `make install-jython` [Makefile:139-145](), which downloads and installs Jython 2.7.1 to `parts/jython2.7/`.

Sources: [tox.ini:1-45](), [Makefile:123-133](), [.travis.yml:37-48]()

## Continuous Integration Pipeline

```mermaid
graph TD
    subgraph "Travis CI Matrix (.travis.yml)"
        MATRIX["Build Matrix"]
        PYTHON27["Python 2.7<br/>TOXENV=py27"]
        PYTHON35["Python 3.5<br/>TOXENV=py35"]
        PYTHON36["Python 3.6<br/>TOXENV=py36"]
        PYTHON37["Python 3.7<br/>TOXENV=py37"]
        PYTHON38_LINT["Python 3.8<br/>TOXENV=lint"]
        PYTHON38_TEST["Python 3.8<br/>TOXENV=py38"]
        PYPY_TEST["PyPy<br/>TOXENV=pypy"]
        PYPY3_TEST["PyPy3<br/>TOXENV=pypy3"]
        JY27_TEST["Jython 2.7<br/>TOXENV=jy27"]
    end
    
    subgraph "Before Install"
        APT["sudo apt-get update"]
        LIBXML_INSTALL["apt-get install<br/>libxml2-utils xsltproc"]
    end
    
    subgraph "Install Phase"
        PIP_UPGRADE["pip install -U<br/>setuptools pip wheel jip"]
        BUILDOUT_INSTALL["pip install -U<br/>zc.buildout tox coverage"]
        BUILDOUT_RUN["buildout"]
        JY_INSTALL["make install-jython"]
    end
    
    subgraph "Test Phase"
        TOX_RUN["tox"]
    end
    
    subgraph "After Success"
        COV_COMBINE["coverage combine .tox/*/tmp"]
        COV_REPORT["coverage report"]
        COVERALLS["coveralls"]
    end
    
    MATRIX --> PYTHON27
    MATRIX --> PYTHON35
    MATRIX --> PYTHON36
    MATRIX --> PYTHON37
    MATRIX --> PYTHON38_LINT
    MATRIX --> PYTHON38_TEST
    MATRIX --> PYPY_TEST
    MATRIX --> PYPY3_TEST
    MATRIX --> JY27_TEST
    
    APT --> LIBXML_INSTALL
    LIBXML_INSTALL --> PIP_UPGRADE
    PIP_UPGRADE --> BUILDOUT_INSTALL
    BUILDOUT_INSTALL --> BUILDOUT_RUN
    BUILDOUT_RUN --> JY_INSTALL
    JY_INSTALL --> TOX_RUN
    
    TOX_RUN --> COV_COMBINE
    COV_COMBINE --> COV_REPORT
    COV_REPORT --> COVERALLS
```

**Travis CI Configuration**

The `.travis.yml` [.travis.yml:1-54]() defines a build matrix with 9 test environments. Key aspects:

- **System dependencies**: `libxml2-utils` and `xsltproc` for XSLT processing [.travis.yml:38-39]()
- **Allowed failures**: PyPy and Jython environments [.travis.yml:30-36]()
- **Coverage reporting**: Results uploaded to Coveralls [.travis.yml:50-53]()
- **Platform-specific builds**: Python 3.7-3.8 require Ubuntu Xenial [.travis.yml:18-23]()

Sources: [.travis.yml:1-54](), [Makefile:123-133]()

## Code Quality and Linting

```mermaid
graph LR
    subgraph "Lint Tools (requirements/lint.txt)"
        FLAKE8["flake8==3.7.9<br/>PEP 8 compliance"]
        MANIFEST["check-manifest==0.42<br/>MANIFEST.in validation"]
        PYROMA["pyroma==2.6<br/>Package quality"]
    end
    
    subgraph "tox lint Environment"
        LINT_ENV["[testenv:lint]"]
        CHECK_CMD["check-manifest"]
        PYROMA_CMD["pyroma ."]
        FLAKE8_CMD["flake8 pyhwp"]
    end
    
    subgraph "Buildout Code Analysis"
        PLONE_CA["plone.recipe.codeanalysis"]
        FLAKE8_COMPLEX["flake8-max-complexity=30"]
        UTF8_HEADER["utf8-header=True"]
    end
    
    FLAKE8 --> LINT_ENV
    MANIFEST --> LINT_ENV
    PYROMA --> LINT_ENV
    
    LINT_ENV --> CHECK_CMD
    LINT_ENV --> PYROMA_CMD
    LINT_ENV --> FLAKE8_CMD
    
    PLONE_CA --> FLAKE8_COMPLEX
    PLONE_CA --> UTF8_HEADER
```

**Code Quality Toolchain**

The lint environment [tox.ini:37-44]() executes three quality checks:

1. **check-manifest**: Validates `MANIFEST.in` completeness
2. **pyroma**: Evaluates package metadata quality
3. **flake8**: Checks PEP 8 style compliance for `pyhwp/` directory

The buildout developer configuration [buildouts/developer.cfg:82-90]() adds `plone.recipe.codeanalysis` with custom settings for complexity analysis (max complexity 30) and UTF-8 header enforcement.

Sources: [tox.ini:37-44](), [requirements/lint.txt:1-32](), [buildouts/developer.cfg:82-90]()

## Internationalization System

```mermaid
graph TD
    subgraph "Message Domains"
        PROC["hwp5proc"]
        HTML["hwp5html"]
        ODT["hwp5odt"]
        TXT["hwp5txt"]
        VIEW["hwp5view"]
    end
    
    subgraph "Extraction (Makefile extract-messages)"
        EXTRACT_PROC["extract_messages<br/>--input-paths=pyhwp/hwp5/proc<br/>--output-file=...hwp5proc.pot"]
        EXTRACT_HTML["extract_messages<br/>--input-paths=...hwp5html.py<br/>--output-file=...hwp5html.pot"]
        EXTRACT_ODT["extract_messages<br/>--input-paths=...hwp5odt.py<br/>--output-file=...hwp5odt.pot"]
        EXTRACT_TXT["extract_messages<br/>--input-paths=...hwp5txt.py<br/>--output-file=...hwp5txt.pot"]
        EXTRACT_VIEW["extract_messages<br/>--input-paths=...hwp5view.py<br/>--output-file=...hwp5view.pot"]
    end
    
    subgraph "Translation Workflow"
        INIT["make init-catalog<br/>init_catalog --locale=ko"]
        UPDATE["make update-catalog<br/>update_catalog"]
        TRANSLATE["Edit .po files"]
        COMPILE["make compile-catalog<br/>compile_catalog → .mo"]
    end
    
    subgraph "babel Configuration"
        BABEL_DEP["babel>=2.12.1"]
        SETUP_PY["setup.py<br/>extract_messages<br/>init_catalog<br/>update_catalog<br/>compile_catalog"]
    end
    
    PROC --> EXTRACT_PROC
    HTML --> EXTRACT_HTML
    ODT --> EXTRACT_ODT
    TXT --> EXTRACT_TXT
    VIEW --> EXTRACT_VIEW
    
    EXTRACT_PROC --> INIT
    EXTRACT_HTML --> INIT
    EXTRACT_ODT --> INIT
    EXTRACT_TXT --> INIT
    EXTRACT_VIEW --> INIT
    
    INIT --> UPDATE
    UPDATE --> TRANSLATE
    TRANSLATE --> COMPILE
    
    BABEL_DEP --> SETUP_PY
    SETUP_PY --> EXTRACT_PROC
```

**Domain-Based i18n Architecture**

The project uses **babel** [requirements/dev.txt:26-30]() with five separate message domains, one per command-line tool. The `Makefile` defines targets for the complete translation workflow:

- **Extract**: `make extract-messages` [Makefile:86-92]() extracts translatable strings from Python source to `.pot` templates
- **Initialize**: `make init-catalog` [Makefile:94-100]() creates Korean locale `.po` files
- **Update**: `make update-catalog` [Makefile:102-108]() synchronizes `.po` files with `.pot` templates
- **Compile**: `make compile-catalog` [Makefile:110-116]() generates binary `.mo` files for runtime use

Each domain has its own POT file in `pyhwp/hwp5/locale/` directory, enabling modular translation of individual tools.

Sources: [Makefile:86-116](), [requirements/dev.txt:26-30]()

## Documentation Build System

```mermaid
graph TD
    subgraph "Sphinx Configuration (docs/conf.py)"
        SPHINX["Sphinx 3.0.3"]
        EXTENSIONS["Extensions:<br/>sphinx.ext.autodoc<br/>sphinx.ext.coverage<br/>sphinxarg.ext"]
        LOCALE["locale_dirs=['translated']"]
        VERSION["version from hwp5.__version__"]
    end
    
    subgraph "Multi-Language Support"
        RST["docs/*.rst<br/>ReStructuredText"]
        GETTEXT["sphinx-build -b gettext<br/>→ .pot files"]
        PO_EN["translated/en/LC_MESSAGES/*.po"]
        PO_KO["translated/ko/LC_MESSAGES/*.po"]
        MO["msgfmt → .mo files"]
    end
    
    subgraph "Build Targets (buildouts/translator.cfg)"
        UPDATE_PO["docs-update-po<br/>msgmerge --update"]
        BUILD_HTML["docs-build<br/>sphinx-build -Dlanguage=<lang>"]
        BUILD_LATEX["docs-build-latex<br/>sphinx-build -b latex"]
        UPLOAD["docs-upload<br/>upload_docs -r pypi"]
    end
    
    subgraph "Output Formats"
        HTML_EN["docs/.build/html/en/"]
        HTML_KO["docs/.build/html/ko/"]
        PDF_EN["dist/pyhwp.en.pdf"]
        PDF_KO["dist/pyhwp.ko.pdf"]
    end
    
    SPHINX --> EXTENSIONS
    SPHINX --> LOCALE
    SPHINX --> VERSION
    
    RST --> GETTEXT
    GETTEXT --> PO_EN
    GETTEXT --> PO_KO
    PO_EN --> MO
    PO_KO --> MO
    
    MO --> UPDATE_PO
    UPDATE_PO --> BUILD_HTML
    UPDATE_PO --> BUILD_LATEX
    
    BUILD_HTML --> HTML_EN
    BUILD_HTML --> HTML_KO
    BUILD_LATEX --> PDF_EN
    BUILD_LATEX --> PDF_KO
    
    HTML_EN --> UPLOAD
    HTML_KO --> UPLOAD
```

**Sphinx Documentation Pipeline**

The documentation system [docs/conf.py:1-266]() uses **Sphinx 3.0.3** with three extensions:
- `sphinx.ext.autodoc`: API documentation from docstrings
- `sphinx.ext.coverage`: Documentation coverage analysis
- `sphinxarg.ext`: Command-line argument documentation

The `buildouts/translator.cfg` [buildouts/translator.cfg:1-126]() defines three build scripts:
1. **docs-update-po** [buildouts/translator.cfg:11-40](): Extracts gettext messages and merges into PO files
2. **docs-build** [buildouts/translator.cfg:41-85](): Builds HTML for English and Korean
3. **docs-build-latex** [buildouts/translator.cfg:86-126](): Builds PDF documentation

The build process uses `msgfmt` to compile `.po` to `.mo` files, then `sphinx-build -Dlanguage=ko` for Korean output.

Sources: [docs/conf.py:1-266](), [buildouts/translator.cfg:1-126](), [requirements/docs.txt:1-76]()

## Sample Management System

```mermaid
graph TD
    subgraph "Sample Collection (buildouts/developer.cfg)"
        COLLECT["collect-samples<br/>find *.hwp | parallel save-sample"]
        SAVE["save-sample script"]
        HWPPROC_VER["hwp5proc version"]
        SHA1SUM["sha1sum -b"]
    end
    
    subgraph "Sample Repository"
        BLOB["samples.local/blob/<sha1>"]
        VERSIONED["samples.local/<version>/<sha1>.hwp"]
    end
    
    subgraph "Mass Testing"
        MASSTEST["masstest script<br/>find *.hwp | parallel masstest-worker"]
        WORKER["masstest-worker<br/>hwp5proc xml | xmllint"]
        FAILED["parts/masstest/failed/"]
        ERRORS["parts/masstest/errors/"]
    end
    
    subgraph "Expected Output Updates"
        UPDATE["expected-output-update"]
        UPDATE_WORKER["expected-output-update-worker"]
        DOCINFO["*.hwp.docinfo.json"]
        SECTION0["*.hwp.bodytext.section0.json"]
        XMLFORMAT["*.hwp.formatted.xml"]
        ODT_OUTPUT["*.hwp.odt.d/"]
        HTML_OUTPUT["*.hwp.html.d/"]
    end
    
    COLLECT --> SAVE
    SAVE --> HWPPROC_VER
    SAVE --> SHA1SUM
    SHA1SUM --> BLOB
    BLOB --> VERSIONED
    
    VERSIONED --> MASSTEST
    MASSTEST --> WORKER
    WORKER --> FAILED
    WORKER --> ERRORS
    
    VERSIONED --> UPDATE
    UPDATE --> UPDATE_WORKER
    UPDATE_WORKER --> DOCINFO
    UPDATE_WORKER --> SECTION0
    UPDATE_WORKER --> XMLFORMAT
    UPDATE_WORKER --> ODT_OUTPUT
    UPDATE_WORKER --> HTML_OUTPUT
```

**SHA1-Based Sample Organization**

The sample management system [buildouts/developer.cfg:91-338]() organizes HWP files by SHA1 hash to deduplicate and version samples:

1. **collect-samples** [buildouts/developer.cfg:91-103](): Recursively finds HWP files and processes them with `save-sample`
2. **save-sample** [buildouts/developer.cfg:104-147](): Computes SHA1, determines HWP version via `hwp5proc version`, stores in `samples.local/blob/` and creates symlinks in `samples.local/<version>/`
3. **masstest** [buildouts/developer.cfg:160-181](): Tests all samples by converting to XML and validating with `xmllint`
4. **expected-output-update** [buildouts/developer.cfg:258-338](): Regenerates test fixtures for all samples

Failed samples are tracked in `parts/masstest/failed/` with error logs in `parts/masstest/errors/`.

Sources: [buildouts/developer.cfg:91-338]()

## Release Management Overview

The project uses **zest.releaser** [requirements/dev.txt:450-451]() for release automation. The release workflow involves:

1. **Version bumping**: Update version in source
2. **Package building**: `python setup.py sdist bdist_wheel`
3. **PyPI upload**: `twine upload` to production or test PyPI
4. **Documentation upload**: `python setup.py upload_docs`

The `buildouts/maintainer.cfg` [buildouts/maintainer.cfg:1-36]() extends the tester configuration with release-specific scripts:
- **test-upload**: Upload to test PyPI
- **upload**: Upload to production PyPI
- **docs-upload** [misc/docs-upload:1-18](): Upload Sphinx documentation

The `.gitignore` [.gitignore:1-49]() excludes build artifacts (`/build`, `/dist`, `*.egg-info`, `/releases`) and test outputs (`/.tox`, `.coverage*`, `xsltcoverage.xml`).

Sources: [buildouts/maintainer.cfg:1-36](), [misc/docs-upload:1-18](), [.gitignore:1-49](), [requirements/dev.txt:450-451]()

## Key Development Files Reference

| File | Purpose | Key Entities |
|------|---------|--------------|
| `Makefile` | Build automation | `bootstrap`, `update-requirements`, `extract-messages`, `compile-catalog`, `test`, `clitest` |
| `tox.ini` | Multi-environment testing | `[testenv]`, `py27`, `py35-py38`, `pypy`, `jy27`, `[testenv:docs]`, `[testenv:lint]` |
| `buildout.cfg` | Buildout configuration | `[buildout]`, `[pyhwp]`, `[clitest]` |
| `.travis.yml` | CI configuration | Build matrix, `before_install`, `install`, `script`, `after_success` |
| `requirements/*.in` | Abstract dependencies | `requirements.in`, `dev.in`, `test.in`, `docs.in`, `lint.in` |
| `requirements/*.txt` | Locked dependencies | Auto-generated by `pip-compile` |
| `docs/conf.py` | Sphinx configuration | `project`, `extensions`, `locale_dirs`, `html_theme` |

Sources: [Makefile:1-146](), [tox.ini:1-45](), [buildout.cfg:1-20](), [.travis.yml:1-54]()

---

