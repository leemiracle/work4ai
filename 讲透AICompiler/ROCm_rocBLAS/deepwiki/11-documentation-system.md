<!-- source: DeepWiki mcp.deepwiki.com · repo ROCm/rocBLAS · page 11 Documentation System · fetched 2026-11-17 -->

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.readthedocs.yaml](.readthedocs.yaml)
- [CHANGELOG.md](CHANGELOG.md)
- [docs/.gitignore](docs/.gitignore)
- [docs/conceptual/rocblas-design-notes.rst](docs/conceptual/rocblas-design-notes.rst)
- [docs/conf.py](docs/conf.py)
- [docs/doxygen/Doxyfile](docs/doxygen/Doxyfile)
- [docs/how-to/Contributors_Guide.rst](docs/how-to/Contributors_Guide.rst)
- [docs/how-to/Programmers_Guide.rst](docs/how-to/Programmers_Guide.rst)
- [docs/how-to/logging-in-rocblas.rst](docs/how-to/logging-in-rocblas.rst)
- [docs/index.rst](docs/index.rst)
- [docs/install/Linux_Install_Guide.rst](docs/install/Linux_Install_Guide.rst)
- [docs/install/Windows_Install_Guide.rst](docs/install/Windows_Install_Guide.rst)
- [docs/license.rst](docs/license.rst)
- [docs/reference/API_Reference-Guide.rst](docs/reference/API_Reference-Guide.rst)
- [docs/reference/acknowledge.rst](docs/reference/acknowledge.rst)
- [docs/reference/beta-features.rst](docs/reference/beta-features.rst)
- [docs/reference/data-type-support.rst](docs/reference/data-type-support.rst)
- [docs/reference/datatypes.rst](docs/reference/datatypes.rst)
- [docs/reference/deprecations.rst](docs/reference/deprecations.rst)
- [docs/reference/level-1.rst](docs/reference/level-1.rst)
- [docs/reference/level-2.rst](docs/reference/level-2.rst)
- [docs/reference/level-3.rst](docs/reference/level-3.rst)
- [docs/reference/memory-alloc.rst](docs/reference/memory-alloc.rst)
- [docs/sphinx/_toc.yml.in](docs/sphinx/_toc.yml.in)
- [docs/sphinx/requirements.in](docs/sphinx/requirements.in)
- [docs/sphinx/requirements.txt](docs/sphinx/requirements.txt)
- [docs/what-is-rocblas.rst](docs/what-is-rocblas.rst)
- [library/src/blas3/rocblas_gemm.cpp](library/src/blas3/rocblas_gemm.cpp)

</details>



## Purpose and Scope

The rocBLAS Documentation System is a comprehensive framework for generating, maintaining, and publishing documentation for the rocBLAS library. This document explains the architecture, components, and workflow of the documentation system, including how API reference documentation is generated from code comments and how standalone documentation files are organized and processed.

The documentation system is designed to produce several output formats including HTML, PDF, and XML, making the documentation accessible through the ROCm documentation website and other channels.

## Documentation Architecture

```mermaid
graph TD
    subgraph "Documentation Sources"
        APIHeaders["API Headers<br>(.h files)"]
        RST["reStructuredText<br>(.rst files)"]
        MD["Markdown<br>(.md files)"]
        Examples["Example Code<br>(.cpp files)"]
    end

    subgraph "Documentation Tools"
        Doxygen["Doxygen<br>API Extractor"]
        Sphinx["Sphinx<br>Doc Generator"]
        ROCmDocs["rocm-docs-core<br>Integration"]
        Breathe["Breathe<br>Doxygen-Sphinx Bridge"]
    end

    subgraph "Configuration"
        ConfPy["docs/conf.py<br>Sphinx Config"]
        DoxyFile["docs/doxygen/Doxyfile<br>Doxygen Config"]
        RTDYaml[".readthedocs.yaml<br>ReadTheDocs Config"]
        Requirements["docs/sphinx/requirements.txt<br>Dependencies"]
    end

    subgraph "Documentation Outputs"
        HTML["HTML Documentation"]
        PDF["PDF Manual"]
        XML["XML for Integration"]
    end

    APIHeaders --> Doxygen
    RST --> Sphinx
    MD --> Sphinx
    Examples --> Sphinx

    Doxygen --> DoxygenXML["Doxygen XML"]
    DoxygenXML --> Breathe
    Breathe --> Sphinx

    ConfPy --> Sphinx
    DoxyFile --> Doxygen
    RTDYaml --> ROCmDocs
    Requirements --> ROCmDocs

    ROCmDocs --> Sphinx

    Sphinx --> HTML
    Sphinx --> PDF
    Sphinx --> XML
```

Sources:
- [docs/sphinx/requirements.in:1-2]()
- [docs/sphinx/requirements.txt:1-279]()
- [docs/doxygen/Doxyfile:1-163]()
- [.readthedocs.yaml:1-19]()

The documentation system architecture follows a multi-stage process that converts source code comments and dedicated documentation files into user-facing documentation in various formats. The central component is Sphinx, which integrates with Doxygen-generated API reference information through the Breathe extension. The rocm-docs-core package provides ROCm-specific styling and integration.

## Documentation Sources

### API Documentation

API documentation is primarily generated from:

1. **Header Files**: Special formatted comments in C/C++ header files
2. **Implementation Files**: Additional comments in implementation files

```mermaid
flowchart LR
    subgraph "Header Files"
        rocblasH["rocblas.h"]
        rocblasTypes["rocblas-types.h"]
        rocblasFunctions["rocblas-functions.h"]
    end

    subgraph "Implementation Files"
        srcFiles["BLAS Implementation<br>(.cpp files)"]
    end

    subgraph "Doxygen Process"
        extractor["Comment Extractor"]
        parser["Documentation Parser"]
        xmlGen["XML Generator"]
    end

    rocblasH --> extractor
    rocblasTypes --> extractor
    rocblasFunctions --> extractor
    srcFiles --> extractor

    extractor --> parser
    parser --> xmlGen
    xmlGen --> doxygenXML["XML Documentation"]
```

Sources:
- [docs/how-to/Programmers_Guide.rst:1-32]()
- [library/include/internal/rocblas-beta.h:1-37]()

API documentation is generated through Doxygen, which extracts specially formatted comments from header files like `rocblas.h` and implementation files. The main headers for API documentation are located in `library/include`, with the most important being `rocblas.h`, which defines the public API.

### Standalone Documentation

Standalone documentation consists of:

1. **reStructuredText (.rst) Files**: Most documentation content
2. **Markdown (.md) Files**: Some documentation content, like CHANGELOG.md
3. **Example Code**: Sample code to demonstrate library usage

The documentation is organized into logical sections:

| Section | Description | Location |
|---------|-------------|----------|
| Overview | Introduction to rocBLAS | docs/what-is-rocblas.rst |
| Installation | Installation guides for Linux and Windows | docs/install/ |
| Conceptual | Design notes and architecture | docs/conceptual/ |
| How-to | Programming guides and tutorials | docs/how-to/ |
| Examples | Sample code | clients/samples/ |
| API Reference | Reference documentation | docs/reference/ |

Sources:
- [docs/index.rst:1-52]()
- [docs/sphinx/_toc.yml.in:1-63]()
- [docs/how-to/Programmers_Guide.rst:1-32]()
- [docs/conceptual/rocblas-design-notes.rst:1-20]()

## Documentation Build Process

```mermaid
flowchart TB
    subgraph "Build Entry Points"
        sphinx["sphinx-build"]
        rtd["ReadTheDocs Build"]
        localBuild["Local Build"]
    end

    subgraph "Build Process"
        confPy["Load conf.py"]
        runDoxygen["Run Doxygen"]
        processRST["Process RST Files"]
        integrateDoxy["Integrate Doxygen Output"]
        generateHTML["Generate HTML"]
        generatePDF["Generate PDF"]
    end

    subgraph "Outputs"
        htmlDocs["HTML Documentation"]
        pdfDocs["PDF Documentation"]
        epubDocs["EPUB Documentation"]
    end

    sphinx --> confPy
    rtd --> confPy
    localBuild --> confPy

    confPy --> runDoxygen
    confPy --> processRST
    
    runDoxygen --> doxygenXML["Doxygen XML"]
    doxygenXML --> integrateDoxy
    processRST --> integrateDoxy
    
    integrateDoxy --> generateHTML
    integrateDoxy --> generatePDF
    
    generateHTML --> htmlDocs
    generatePDF --> pdfDocs
    generateHTML --> epubDocs
```

Sources:
- [docs/conf.py:1-35]()
- [.readthedocs.yaml:1-19]()

The documentation build process is orchestrated by Sphinx, which is configured through `docs/conf.py`. When building the documentation:

1. Sphinx loads the configuration from `conf.py`
2. The `rocm_docs` object runs Doxygen to generate XML from code comments
3. Sphinx processes the RST files and integrates the Doxygen output
4. Sphinx generates HTML, PDF, and EPUB documentation

The documentation can be built through:
- ReadTheDocs automated builds
- Local builds using `sphinx-build`

## Documentation Content Organization

The documentation content is organized according to the table of contents defined in `docs/sphinx/_toc.yml.in`. This structure is processed by Sphinx to generate the navigation for the documentation website.

The main sections are:

1. **Introduction**: What is rocBLAS
2. **Installation**: Linux and Windows installation guides
3. **Conceptual**: Design notes and architecture
4. **How-to**: Programming guides and tutorials
5. **Examples**: Sample code
6. **API Reference**:
   - Data types
   - Enumerations
   - Helper functions
   - Level 1, 2, and 3 BLAS functions
   - Extensions
   - Beta features
   - Memory allocation
   - Deprecations
7. **About**: License, references, acknowledgements

Sources:
- [docs/sphinx/_toc.yml.in:1-63]()
- [docs/index.rst:1-52]()

## Contributing to Documentation

```mermaid
flowchart LR
    subgraph "Contribution Workflow"
        identify["Identify Documentation Need"]
        create["Create/Edit Documentation Files"]
        test["Test Documentation Locally"]
        submit["Submit Pull Request"]
        review["Code Review"]
        merge["Merge and Publish"]
    end

    identify --> create
    create --> test
    test --> submit
    submit --> review
    review --> merge
```

Sources:
- [.github/CODEOWNERS:1-11]()
- [docs/how-to/Contributors_Guide.rst:1-13]()

Contributing to rocBLAS documentation follows a standard GitHub workflow:

1. Identify documentation needs or issues
2. Create or edit documentation files
3. Test the documentation locally using Sphinx
4. Submit a pull request
5. Undergo code review by documentation owners
6. Merge and publish

Documentation changes are reviewed by the rocBLAS team and the ROCm documentation team, as specified in the `.github/CODEOWNERS` file.

## CI/CD and Maintenance

The documentation system is integrated with CI/CD pipelines to ensure quality and up-to-date content:

1. **Dependency Management**: Dependabot automatically updates documentation dependencies
2. **Testing**: Documentation builds are tested as part of the CI pipeline
3. **Ownership**: Documentation is owned by both the rocBLAS team and the ROCm documentation team

Sources:
- [.github/dependabot.yml:1-20]()
- [.github/CODEOWNERS:1-11]()
- [CHANGELOG.md:1-69]()

## Documentation Outputs and Access

The documentation is published in several formats:

1. **HTML**: Available on the [ROCm Documentation website](https://rocm.docs.amd.com/projects/rocBLAS/en/latest/index.html)
2. **PDF**: Available for download from the website
3. **EPUB**: Available for download from the website

The documentation is also accessible through ReadTheDocs directly.

Sources:
- [CHANGELOG.md:1-5]()
- [.readthedocs.yaml:1-19]()

## Logging Documentation

One notable feature of the rocBLAS documentation is the comprehensive coverage of the logging system, which is important for debugging and performance analysis:

```mermaid
flowchart TD
    subgraph "Logging Configuration"
        envVars["Environment Variables<br>ROCBLAS_LAYER, ROCBLAS_LOG_*"]
        handleConfig["Handle Configuration<br>rocblas_handle"]
    end

    subgraph "Logging Types"
        trace["Trace Logging<br>Function Calls"]
        bench["Bench Logging<br>Benchmark Commands"]
        profile["Profile Logging<br>YAML Performance Data"]
        internal["Internal API Logging<br>Backend Info"]
    end

    subgraph "Logging Outputs"
        stdErr["Standard Error<br>(Default)"]
        logFiles["Log Files<br>(Configurable)"]
        rocTX["rocTX Integration<br>(Advanced Profiling)"]
    end

    envVars --> trace
    envVars --> bench
    envVars --> profile
    envVars --> internal
    
    handleConfig --> trace
    handleConfig --> bench
    handleConfig --> profile
    
    trace --> stdErr
    trace --> logFiles
    trace --> rocTX
    
    bench --> stdErr
    bench --> logFiles
    bench --> rocTX
    
    profile --> stdErr
    profile --> logFiles
    
    internal --> stdErr
    internal --> logFiles
```

Sources:
- [docs/how-to/logging-in-rocblas.rst:1-126]()

The logging system in rocBLAS is extensively documented, providing users with multiple options for debugging and performance analysis. It supports four types of logging (trace, bench, profile, and internal API) that can be configured through environment variables and directed to standard error or log files.