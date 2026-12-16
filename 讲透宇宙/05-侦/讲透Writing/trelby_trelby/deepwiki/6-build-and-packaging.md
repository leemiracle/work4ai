<!-- source: DeepWiki mcp.deepwiki.com · repo trelby/trelby · page 6 Build and Packaging · fetched 2026-11-12 -->

# Build and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Makefile
- debian/compat
- debian/control
- debian/copyright
- debian/source/format

</details>



## Purpose and Scope

This document explains the build system and packaging mechanisms used in Trelby, covering how the application is built from source code, compiled, and packaged for distribution. For information on the internal version management system, see [Version Management](#6.3).

## Build System Overview

Trelby uses a Makefile-based build system to prepare source files for distribution. The build process primarily involves:

1. Compressing data files to reduce package size
2. Generating documentation (HTML manual and man pages)
3. Running tests before packaging
4. Preparing files for Debian packaging

```mermaid
graph TD
    subgraph "Source Files"
        PySrc["Python Source Files"]
        DataFiles["Data Files\n- names.txt\n- dict_en.dat"]
        DocFiles["Documentation Files"]
    end
    
    subgraph "Build Process (Makefile)"
        CompressData["Data Compression"]
        DocGeneration["Documentation Generation"]
        TestSuite["Test Suite (pytest)"]
    end
    
    subgraph "Build Outputs"
        CompressedData["Compressed Data Files\n- names.txt.gz\n- dict_en.dat.gz"]
        HTMLManual["manual.html"]
        ManPage["trelby.1.gz"]
    end
    
    PySrc --> TestSuite
    DataFiles --> CompressData
    DocFiles --> DocGeneration
    
    CompressData --> CompressedData
    DocGeneration --> HTMLManual
    DocGeneration --> ManPage
    
    CompressedData --> Package["Packaging"]
    HTMLManual --> Package
    ManPage --> Package
    TestSuite --> Package
```

Sources: [Makefile:1-24]()

## Makefile Targets

The Makefile defines several key targets for building and packaging Trelby:

| Target | Purpose | Command |
|--------|---------|---------|
| `dist` | Main target to prepare all files for distribution | `make dist` |
| `clean` | Remove all generated files and build artifacts | `make clean` |
| `test` | Run the test suite using pytest | `make test` |

### Data File Compression

Data files are compressed using gzip to reduce the package size:

```mermaid
graph LR
    names["names.txt"] --> gzip1["gzip compression"]
    dict["dict_en.dat"] --> gzip2["gzip compression"]
    
    gzip1 --> namesGz["names.txt.gz"]
    gzip2 --> dictGz["dict_en.dat.gz"]
```

Sources: [Makefile:6-10]()

### Documentation Generation

Documentation is generated in both HTML and man page formats:

```mermaid
graph TD
    docDir["doc/ directory"] --> makeDoc["make -C doc html"]
    docDir --> makeMan["make -C doc manpage"]
    
    makeDoc --> htmlManual["manual.html"]
    makeMan --> manPage["trelby.1.gz"]
    
    htmlManual --> moveHTML["Move to trelby/"]
    manPage --> moveMan["Move to trelby/"]
```

Sources: [Makefile:12-16]()

### Cleaning Build Artifacts

The `clean` target removes all generated files and build directories:

```mermaid
graph LR
    clean["make clean"] --> removePyc["Remove .pyc files"]
    clean --> removeGz["Remove compressed files"]
    clean --> removeDoc["Remove generated docs"]
    clean --> removeBuild["Remove build directories"]
```

Sources: [Makefile:18-20]()

## Debian Packaging

Trelby is packaged for Debian-based Linux distributions using the standard Debian packaging infrastructure.

### Debian Package Configuration

```mermaid
graph TD
    subgraph "debian/"
        control["control\n- Package metadata\n- Dependencies"]
        compat["compat\n- Debhelper compatibility level"]
        copyright["copyright\n- License information"]
        format["source/format\n- 3.0 (native)"]
    end
    
    subgraph "Build System"
        debuild["debuild command"]
    end
    
    control --> debuild
    compat --> debuild
    copyright --> debuild
    format --> debuild
    
    debuild --> deb[".deb package"]
```

Sources: [debian/control:1-39](), [debian/compat:1-2](), [debian/copyright:1-54](), [debian/source/format:1-2]()

### Dependencies

#### Build Dependencies

The `debian/control` file specifies the following build dependencies:

- `debhelper (>= 8)` - Helper scripts for Debian packaging
- `python3-all (>= 3.7)` - For supporting multiple Python versions
- `xsltproc, docbook-xsl` - For documentation generation
- `devscripts, fakeroot` - For package building
- `python3-mock` - For testing
- `dh-python, pybuild-plugin-pyproject` - For Python packaging
- `python3-wxgtk4.0` - wxPython library
- `sgml-base, sgml-data, docbook-xml` - For documentation
- `python3-reportlab, python3-lxml` - For PDF generation and XML processing

#### Runtime Dependencies

The package has the following runtime dependencies:

- `python3-wxgtk4.0` - For the graphical user interface
- `python3-cryptography` - For security features
- `python3-lxml` - For XML processing (imports/exports)

Sources: [debian/control:5-12]()

### Package Description

The Debian package includes a detailed description of Trelby's features, including:

- Screenplay editing with correct format and pagination
- Multi-platform compatibility
- Multiple viewing modes
- Name database with over 200,000 names
- Reporting capabilities
- Script comparison tools
- Import/export functionality
- PDF generation

Sources: [debian/control:13-38]()

## Building from Source

To build Trelby from source, follow these steps:

1. Clone the repository:
   ```
   git clone https://github.com/trelby/trelby.git
   cd trelby
   ```

2. Install build dependencies (on Debian/Ubuntu):
   ```
   sudo apt-get install python3-wxgtk4.0 python3-lxml python3-reportlab python3-cryptography xsltproc docbook-xsl
   ```

3. Build the project:
   ```
   make dist
   ```

4. To build a Debian package:
   ```
   debuild -us -uc
   ```

5. To run tests:
   ```
   make test
   ```

## Build and Test Workflow

The complete build and test workflow for Trelby is illustrated below:

```mermaid
graph TD
    checkout["Checkout Code"] --> installDeps["Install Dependencies"]
    installDeps --> makeDist["make dist"]
    makeDist --> runTests["make test"]
    
    runTests -- "Pass" --> packaging["Packaging"]
    runTests -- "Fail" --> fixIssues["Fix Issues"]
    fixIssues --> makeDist
    
    packaging --> debianPkg["Debian Package"]
    
    subgraph "Build Artifacts"
        deb["trelby_X.X.X_all.deb"]
    end
    
    debianPkg --> deb
```

Sources: [Makefile:22-23]()

## Conclusion

Trelby uses a straightforward Makefile-based build system combined with standard Debian packaging tools to create distributable packages. The primary build steps involve compressing data files, generating documentation, and running tests before packaging. The Debian packaging configuration handles dependencies and package metadata.

For developers looking to contribute to Trelby, understanding this build system is essential for testing changes and preparing new releases.

---

