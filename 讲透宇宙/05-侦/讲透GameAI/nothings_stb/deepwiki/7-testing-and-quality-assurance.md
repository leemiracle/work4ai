<!-- source: DeepWiki mcp.deepwiki.com · repo nothings/stb · page 7 Testing and Quality Assurance · fetched 2026-11-12 -->

# Testing and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .travis.yml
- tests/Makefile
- tests/image_write_test.c
- tests/stb.dsp
- tests/test_c_compilation.c
- tests/test_truetype.c

</details>



The STB libraries employ a multi-faceted approach to quality assurance, balancing legacy compatibility with modern automated testing [tests/Makefile:1-12](), [tests/stb.dsp:1-3](). The infrastructure includes a comprehensive suite of individual library tests, cross-compiler validation (C and C++), and deep integration with automated fuzzing platforms to ensure robustness against malformed input [tests/Makefile:8-12]().

## Test Suite Organization

The testing infrastructure is primarily located within the `tests/` directory [tests/Makefile:1-12](). It is designed to validate the libraries across different build environments, including Linux-based GCC/Clang systems and legacy Windows environments using Visual Studio [tests/stb.dsp:1-3]().

Build automation is handled via a central `Makefile` executing `make all` [tests/Makefile:8-9](), which is integrated with CI pipelines such as Travis CI across `AMD64` and `ppc64le` architectures [.travis.yml:1-8](). For Windows developers, legacy Visual Studio project files (`stb.dsp`) are maintained [tests/stb.dsp:1-3](). Compilation tests like `test_c_compilation.c` and `test_cpp_compilation.cpp` ensure single-header implementations link correctly without symbol collisions [tests/test_c_compilation.c:1-32](), [tests/Makefile:10]().

For details, see [Test Suite Organization](#7.1).

Title: Testing Infrastructure Mapping
```mermaid
graph TD
    subgraph "Build_Systems"
        MAKE["tests/Makefile"]
        DSP["tests/stb.dsp"]
        TRAVIS[".travis.yml"]
    end

    subgraph "Compilation_Tests"
        C_COMP["test_c_compilation.c"]
        CPP_COMP["test_cpp_compilation.cpp"]
    end

    subgraph "Feature_Tests"
        IMG_TEST["test_image.c"]
        WR_TEST["image_write_test.c"]
        DS_TEST["test_ds.c"]
        VORB_TEST["test_vorbis.c"]
        TT_TEST_C["test_truetype.c"]
    end

    TRAVIS -->|"executes"| MAKE
    MAKE --> C_COMP
    MAKE --> CPP_COMP
    DSP -->|"defines"| VORBIS_MACRO["VORBIS_TEST"]
    DSP -->|"defines"| TT_MACRO["TT_TEST"]
    VORBIS_MACRO --> VORB_TEST
    TT_MACRO --> TT_TEST_C
    TT_TEST_C -->|"calls"| TT_INIT["stbtt_InitFont"]
```
Sources: [tests/Makefile:1-12](), [tests/stb.dsp:45-69](), [tests/test_c_compilation.c:1-32](), [.travis.yml:1-8](), [tests/test_truetype.c:49-49]()

---

## Fuzzing and Security Testing

Given that many STB libraries process untrusted data from the internet, security testing is a high priority. The test suite integrates with OSS-Fuzz and provides dedicated harnesses like `stbi_read_fuzzer.c` paired with `fuzz_main.c` to test image decoding robustness [tests/Makefile:12]().

Additional regression suites such as `image_write_test.c` validate channel order preservation and serialization accuracy across output formats like PNG, BMP, TGA, and HDR [tests/image_write_test.c:20-52](). AddressSanitizer integration (`-fsanitize=address`) is supported via the build configuration for local debugging [tests/Makefile:5-6]().

For details, see [Fuzzing and Security Testing](#7.2).

Title: Fuzzing and Security Data Flow
```mermaid
graph LR
    subgraph "Fuzzing_Drivers"
        FUZZ_MAIN["fuzz_main.c"]
        STBI_FUZZ["stbi_read_fuzzer.c"]
    end

    subgraph "Library_Entry_Points"
        STBI_LOAD["stbi_load_from_memory"]
        STBI_INFO["stbi_info_from_memory"]
    end

    subgraph "Security_Monitoring"
        ASAN["-fsanitize=address"]
    end

    FUZZ_MAIN --> STBI_FUZZ
    STBI_FUZZ --> STBI_LOAD
    STBI_FUZZ --> STBI_INFO
    STBI_LOAD --> ASAN
```
Sources: [tests/Makefile:6-12](), [tests/test_image.c:7]()

---

## Summary of Testing Files

| Category | Files | Purpose |
| :--- | :--- | :--- |
| **Project Files** | `stb.dsp` | Visual Studio 6.0 compatibility [tests/stb.dsp:1-3]() |
| **Automation** | `Makefile`, `.travis.yml` | Linux/CI build and execution [tests/Makefile:1-12](), [.travis.yml:1-8]() |
| **Compilation** | `test_c_compilation.c`, `test_cpp_compilation.cpp` | Verify C/C++ compatibility [tests/test_c_compilation.c:1-32](), [tests/Makefile:10]() |
| **Fuzzing** | `stbi_read_fuzzer.c`, `fuzz_main.c` | Robustness against malformed inputs [tests/Makefile:12]() |
| **Unit Tests** | `test_ds.c`, `test_sprintf.c`, `test_vorbis.c` | Individual library validation [tests/stb.dsp:197-234]() |

Sources: [tests/stb.dsp:1-244](), [tests/Makefile:1-12](), [.travis.yml:1-8]()

---

