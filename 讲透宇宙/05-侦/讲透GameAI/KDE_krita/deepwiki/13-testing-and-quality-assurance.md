<!-- source: DeepWiki mcp.deepwiki.com · repo KDE/krita · page 13 Testing and Quality Assurance · fetched 2026-11-12 -->

# Testing and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .clang-format
- .clang-tidy
- .lgtm.yml

</details>



Krita maintains high software quality through a multi-layered approach involving automated unit testing, performance benchmarking, and rigorous static analysis. The infrastructure is designed to handle complex graphical operations, multi-threaded rendering, and cross-platform compatibility.

### Testing Strategy Overview

The testing environment is integrated into the CMake build system and executed via `CTest`. It spans from low-level mathematical utilities in `pigment` to high-level UI interactions.

| Component | Responsibility | Key Code Entities |
| :--- | :--- | :--- |
| **Unit Tests** | Validating individual class logic and image processing results. | `sdk/tests`, `kistest.h` |
| **Benchmarks** | Measuring performance of rendering pipelines and interpolators. | `benchmarks/` |
| **Static Analysis** | Automated code smell detection and style enforcement. | `.clang-tidy`, `.clang-format` |
| **CI Integration** | Automated builds and analysis on remote servers. | `.lgtm.yml` |

## Test Infrastructure

The foundation of Krita's testing is the `sdk/tests` directory, which provides shared utilities to simplify the creation of complex test cases involving images and strokes.

*   **Core Utilities**: Krita uses `kistest.h` and `testutil.h` to wrap standard Qt testing functionality with Krita-specific assertions.
*   **Image Validation**: For testing rendering output, `qimage_based_test` and `filestest` allow developers to compare generated images against reference "gold" images.
*   **Library-Specific Frameworks**: Specific sub-systems have dedicated test patterns, such as `testimage.h` for core image logic and `testpigment.h` for color space math.

For details on writing and running unit tests, see [Test Infrastructure](#13.1).

### Test Infrastructure Mapping

The following diagram bridges the testing concepts to their implementation headers and utility classes.

```mermaid
graph TD
    subgraph "Testing Framework"
        A["kistest.h"] --> B["Test Macros"]
        C["testutil.h"] --> D["Utility Helpers"]
    end

    subgraph "Specialized Testing"
        E["qimage_based_test.h"] --> F["Image Comparison"]
        G["stroke_testing_utils.h"] --> H["Stroke Simulation"]
        I["testpigment.h"] --> J["Color Space Validation"]
    end

    B & D & F & H & J --> K["CTest Execution"]
```

**Sources:**
- `sdk/tests` directory structure and utility headers.

## Benchmarks and Static Analysis

Performance is critical for a professional painting application. Krita includes a dedicated suite of benchmarks to prevent regressions in high-load areas like animation rendering and transform workers.

*   **Benchmarks**: Located in the `benchmarks/` directory, these tests use real-world data like `.kpp` (Krita Paintop Presets) and `.kra` files to measure execution time of components like `KisLiquifyTransformWorkerBenchmark`.
*   **Static Analysis**: The codebase is governed by a strict `.clang-format` configuration based on the WebKit style but customized for Krita's needs (e.g., 120-character column limit) [ .clang-format:32-33 ]().
*   **Code Quality**: `.clang-tidy` is used to enforce modern C++ standards (C++14) and catch common bugs related to memory management and performance [ .clang-tidy:6-13 ]().
*   **Security and CI**: The `.lgtm.yml` file configures CodeQL analysis, ensuring that security vulnerabilities and logic errors are flagged during the continuous integration process [ .lgtm.yml:1-7 ]().

For details on performance suites and linting rules, see [Benchmarks and Static Analysis](#13.2).

### Static Analysis Tooling

This diagram illustrates how configuration files drive the quality assurance tools.

```mermaid
graph LR
    subgraph "Configuration Files"
        CF[".clang-format"]
        CT[".clang-tidy"]
        LG[".lgtm.yml"]
    end

    subgraph "Quality Engines"
        CF --> Style["Style Enforcement (120 Col)"]
        CT --> Linter["Modernize/Bugprone Checks"]
        LG --> CodeQL["Security Analysis"]
    end

    Style & Linter & CodeQL --> Report["Quality Report"]
```

**Sources:**
- [ .clang-format:26-33 ]()
- [ .clang-tidy:6-35 ]()
- [ .lgtm.yml:4-9 ]()

---

