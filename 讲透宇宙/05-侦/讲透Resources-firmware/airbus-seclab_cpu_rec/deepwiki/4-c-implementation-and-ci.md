<!-- source: DeepWiki mcp.deepwiki.com · repo airbus-seclab/cpu_rec · page 4 C Implementation and CI · fetched 2026-11-16 -->

# C Implementation and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/portability.yml](.github/workflows/portability.yml)
- [cpu_rec.c](cpu_rec.c)

</details>



This section provides an overview of the high-performance native C implementation of the recognition engine (`cpu_rec.c`) and the automated continuous integration (CI) and static analysis pipelines that validate portability across operating systems, runtime environments, and architectures. 

For comprehensive deep dives into each component, refer to the dedicated child pages linked below.

Sources: [`cpu_rec.c:1-143`]()

---

## 4.1 Native C Engine Overview

The native C engine (`cpu_rec.c`) provides a high-speed alternative to the Python recognition pipeline, delivering roughly a 4x performance increase [cpu_rec.c:1-3](). It reads uncompressed corpus signature files from a designated base directory (`/tmp/cpu_rec_corpus`), computes bigram (`M2C`) and trigram (`M3C`) occurrence counts, normalizes them into frequency distributions, and computes the Kullback-Leibler (KL) divergence against target binary files [cpu_rec.c:4-143]().

Unlike the Python implementation, the native engine operates on whole files without sliding window heuristics or container unpacking [cpu_rec.c:1-6](). 

For full technical details on buffer sizing (`BUFSIZE`), memory allocation strategies, and command-line usage, see [cpu_rec.c Native Engine](#4.1).

Sources: [`cpu_rec.c:1-143`]()

---

## 4.2 Portability and Testing Workflows

Automated testing across diverse operating systems and interpreter versions is defined in the GitHub Actions workflow [`.github/workflows/portability.yml:1-150](). The test matrix covers Ubuntu and macOS environments alongside multiple Python runtimes including standard CPython, PyPy, GraalPy, and legacy Python 2.4.6 [`.github/workflows/portability.yml:1-16`, `96-114](). 

The workflow validates core functionalities such as:
- Corpus uncompression under constrained environments [`.github/workflows/portability.yml:27-31`]()
- Integration and testing with multiple `elfesteem` forks via `PYTHONPATH` [`.github/workflows/portability.yml:38-61`]()
- Optional `lief` and `binwalk` module integration [`.github/workflows/portability.yml:62-95`]()
- Compilation and execution of the native C engine in the `test-C` job [`.github/workflows/portability.yml:132-150`]()

For details on the matrix configuration and legacy compatibility steps, see [Portability Workflow](#4.2).

Sources: [`.github/workflows/portability.yml:1-150]()

---

## 4.3 CodeQL Static Analysis

Static code analysis is integrated to maintain code security and quality standards across the repository. Automated workflows trigger analysis scans using GitHub's security-and-quality query suites, ensuring that both Python and C code contributions adhere to safety guidelines.

For configuration triggers, permissions, and build steps, see [CodeQL Static Analysis](#4.3).

---

## Architecture and CI Pipeline Overview

The following diagram illustrates the relationship between the CI testing matrix, static analysis workflows, and the native C compilation pipeline:

```mermaid
graph TD
    subgraph CI_Workflows ["CI Workflows"]
        portability["portability.yml"] --> matrixTest["Matrix OS: Ubuntu/macOS"]
        portability --> pythonVersions["Runtimes: CPython/PyPy/GraalPy/Py2.4"]
        portability --> testCJob["test-C Job"]
        codeql["codeql.yml"] --> securitySuite["Security and Quality Suite"]
    end

    subgraph Native_C_Engine ["Native C Engine"]
        gccBuild["gcc -O3 -o cpu_rec cpu_rec.c -lm"] --> cBinary["cpu_rec Executable"]
        cBinary --> parseCorpus["read_corpus() /tmp/cpu_rec_corpus"]
        parseCorpus --> computeStats["count_ngrams() & KLdivergence()"]
    end

    testCJob --> gccBuild
```
Sources: [`.github/workflows/portability.yml:1-150](), [`cpu_rec.c:1-143`]()

---

