<!-- source: DeepWiki mcp.deepwiki.com · repo erocarrera/pefile · page 6 Package Distribution and Maintenance · fetched 2026-11-16 -->

# Package Distribution and Maintenance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [LICENSE](LICENSE)
- [MANIFEST.in](MANIFEST.in)
- [setup.py](setup.py)

</details>



This document covers the package distribution configuration, licensing, and maintenance processes for the pefile library. It explains how the package is structured for distribution, how version management works, and the various metadata files that support proper attribution and citation.

For information about the testing and CI/CD infrastructure that supports package quality, see [CI/CD Pipeline and Automation](#4.2). For development environment setup, see [Development Environment Setup](#4.3).

## Package Configuration

The pefile library uses setuptools for package distribution, configured through [setup.py:1-81](). The configuration dynamically extracts metadata from the main module to avoid circular imports and ensure consistency.

### Dynamic Metadata Extraction

The package configuration uses AST parsing to extract metadata from the main `pefile.py` module without importing it:

| Function | Purpose | Implementation |
|----------|---------|---------------|
| `_read_doc()` | Extracts docstring for long description | [setup.py:16-23]() |
| `_read_attr()` | Extracts version, author, contact info | [setup.py:26-37]() |

This approach prevents import-time dependencies and ensures the setup process remains lightweight.

**Package Structure Diagram**
```mermaid
graph TB
    subgraph "Package Distribution"
        SETUP["setup.py"]
        MANIFEST["MANIFEST.in"]
        LICENSE["LICENSE"]
        CITATION["CITATION.cff"]
    end
    
    subgraph "Core Modules"
        PEFILE["pefile.py"]
        PEUTILS["peutils.py"]
    end
    
    subgraph "Ordinal Lookup Package"
        ORDLOOKUP_PKG["ordlookup/"]
        WS2_32["ordlookup/ws2_32.py"]
        OLEAUT32["ordlookup/oleaut32.py"]
        WSOCK32["ordlookup/wsock32.py"]
    end
    
    subgraph "Excluded from Distribution"
        TESTS["tests/"]
        README["README.md"]
        REQUIREMENTS["requirements.txt"]
        RUN_TESTS["run_tests.py"]
    end
    
    SETUP -->|"reads metadata"| PEFILE
    SETUP -->|"includes py_modules"| PEFILE
    SETUP -->|"includes py_modules"| PEUTILS
    SETUP -->|"includes packages"| ORDLOOKUP_PKG
    MANIFEST -->|"recursive-include"| ORDLOOKUP_PKG
    MANIFEST -->|"exclude"| README
    MANIFEST -->|"exclude"| REQUIREMENTS
    MANIFEST -->|"exclude"| RUN_TESTS
    MANIFEST -->|"prune"| TESTS
```

Sources: [setup.py:1-81](), [MANIFEST.in:1-8]()

### Setup Configuration Details

The setuptools configuration specifies the following key parameters:

| Parameter | Value/Source | Description |
|-----------|--------------|-------------|
| `name` | "pefile" | Package name on PyPI |
| `version` | `_read_attr("__version__")` | Extracted from pefile.py |
| `author` | `_read_attr("__author__")` | Extracted from pefile.py |
| `author_email` | `_read_attr("__contact__")` | Extracted from pefile.py |
| `py_modules` | ["pefile", "peutils"] | Top-level modules |
| `packages` | ["ordlookup"] | Sub-packages |
| `python_requires` | ">=3.6.0" | Minimum Python version |
| `install_requires` | [] | No external dependencies |

Sources: [setup.py:56-81]()

### Custom Test Command

The package includes a custom test command class that integrates with setuptools:

```python
class TestCommand(Command):
    def run(self):
        test_suite = TestLoader().discover("./tests", pattern="*_test.py")
        test_results = TextTestRunner(verbosity=2).run(test_suite)
```

This allows running tests via `python setup.py test`, discovering all test files matching the pattern `*_test.py` in the tests directory.

Sources: [setup.py:40-54]()

## File Distribution Rules

The [MANIFEST.in:1-8]() file controls which files are included or excluded from the source distribution:

**Distribution Rules Diagram**
```mermaid
graph LR
    subgraph "Include Rules"
        INCLUDE_PY["include *.py"]
        INCLUDE_LICENSE["include LICENSE"]
        RECURSIVE_ORDLOOKUP["recursive-include ordlookup *.py"]
    end
    
    subgraph "Exclude Rules"
        EXCLUDE_RUN_TESTS["exclude run_tests.py"]
        EXCLUDE_REQUIREMENTS["exclude requirements.txt"]
        EXCLUDE_README["exclude README.md"]
        PRUNE_TESTS["prune tests"]
    end
    
    subgraph "Result: Distribution Contents"
        DIST_PEFILE["pefile.py"]
        DIST_PEUTILS["peutils.py"]
        DIST_LICENSE["LICENSE"]
        DIST_ORDLOOKUP["ordlookup/*.py"]
    end
    
    INCLUDE_PY --> DIST_PEFILE
    INCLUDE_PY --> DIST_PEUTILS
    INCLUDE_LICENSE --> DIST_LICENSE
    RECURSIVE_ORDLOOKUP --> DIST_ORDLOOKUP
```

Sources: [MANIFEST.in:1-8]()

The manifest ensures that:
- All Python files in the root directory are included
- The LICENSE file is included for legal compliance
- All ordinal lookup modules are recursively included
- Development and testing files are excluded from distribution
- Documentation files are excluded (assumed to be available online)

## Licensing

The pefile library is distributed under the MIT License, as specified in [LICENSE:1-22](). The license provides:

| Permission | Restriction | Condition |
|------------|-------------|-----------|
| Commercial use | None | Include copyright notice |
| Modification | None | Include license text |
| Distribution | None | No warranty provided |
| Private use | None | |

The MIT license is also referenced in the setup configuration [setup.py:80]() and citation metadata [CITATION.cff:8]().

Sources: [LICENSE:1-22](), [setup.py:80](), [CITATION.cff:8]()

## Citation and Academic Metadata

The [CITATION.cff:1-13]() file provides structured citation metadata in Citation File Format (CFF) for academic use:

**Citation Metadata Structure**
```mermaid
graph TB
    subgraph "Citation File Format Metadata"
        CFF_VERSION["cff-version: 1.2.0"]
        TITLE["title: pefile"]
        VERSION["version: 2024.8.26"]
        RELEASE_DATE["date-released: 2024-08-26"]
    end
    
    subgraph "Author Information"
        FAMILY_NAME["family-names: Carrera Ventura"]
        GIVEN_NAME["given-names: Ero"]
        ORCID["orcid: https://orcid.org/0000-0002-9549-9291"]
    end
    
    subgraph "Repository and License"
        REPO_CODE["repository-code: github.com/erocarrera/pefile"]
        LICENSE_CFF["license: MIT"]
        ABSTRACT["abstract: Python module to read and work with PE files"]
    end
    
    CFF_VERSION --> TITLE
    TITLE --> VERSION
    VERSION --> RELEASE_DATE
    FAMILY_NAME --> GIVEN_NAME
    GIVEN_NAME --> ORCID
    REPO_CODE --> LICENSE_CFF
    LICENSE_CFF --> ABSTRACT
```

Sources: [CITATION.cff:1-13]()

The CFF file enables automatic citation generation in academic tools and provides structured metadata for research attribution.

## Version Management

Version information is managed centrally in the main `pefile.py` module and extracted during package build:

1. **Version Definition**: The version is defined as `__version__` in [pefile.py]()
2. **Version Extraction**: [setup.py:26-37]() uses regex parsing to extract the version
3. **Citation Sync**: [CITATION.cff:12]() must be manually synchronized with releases
4. **Download URL**: [setup.py:63]() includes a versioned download URL for GitHub releases

**Version Management Workflow**
```mermaid
graph TD
    PEFILE_VERSION["__version__ in pefile.py"]
    SETUP_EXTRACT["_read_attr() in setup.py"]
    CITATION_MANUAL["Manual update in CITATION.cff"]
    DOWNLOAD_URL["download_url in setup.py"]
    GITHUB_RELEASE["GitHub Release Tag"]
    
    PEFILE_VERSION -->|"extracted by"| SETUP_EXTRACT
    PEFILE_VERSION -.->|"manually sync"| CITATION_MANUAL
    PEFILE_VERSION -.->|"manually sync"| DOWNLOAD_URL
    GITHUB_RELEASE -->|"must match"| DOWNLOAD_URL
    GITHUB_RELEASE -.->|"should match"| CITATION_MANUAL
```

Sources: [setup.py:58](), [setup.py:63](), [CITATION.cff:12]()

## Distribution Workflow

The package distribution process involves several coordinated steps:

1. **Development**: Code changes in core modules
2. **Version Update**: Update `__version__` in pefile.py
3. **Metadata Sync**: Update CITATION.cff and setup.py download URL
4. **Package Build**: setuptools reads configuration and creates distribution
5. **Upload**: Distribution uploaded to PyPI
6. **GitHub Release**: Tagged release created with matching version

Sources: [setup.py:1-81](), [CITATION.cff:1-13](), [MANIFEST.in:1-8]()