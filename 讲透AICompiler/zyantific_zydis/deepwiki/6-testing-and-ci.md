<!-- source: DeepWiki mcp.deepwiki.com · repo zyantific/zydis · page 6 Testing and CI · fetched 2026-11-17 -->

# Testing and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [Doxyfile.meson.in](Doxyfile.meson.in)
- [assets/version-bump-checklist.txt](assets/version-bump-checklist.txt)
- [dependencies/zycore.wrap](dependencies/zycore.wrap)
- [examples/meson.build](examples/meson.build)
- [man/meson.build](man/meson.build)
- [meson.build](meson.build)
- [meson_options.txt](meson_options.txt)
- [tests/cases/vexc4_025.in](tests/cases/vexc4_025.in)
- [tests/cases/vexc4_025.out](tests/cases/vexc4_025.out)
- [tests/crash_tool.py](tests/crash_tool.py)
- [tests/enc_test_cases.json](tests/enc_test_cases.json)
- [tests/re_enc_test_cases.json](tests/re_enc_test_cases.json)
- [tests/zydis_encoder_types.py](tests/zydis_encoder_types.py)

</details>



This document outlines the testing framework and continuous integration (CI) setup used by the Zydis project to ensure code quality and prevent regressions. It covers test organization, CI configurations, and fuzzing infrastructure used to verify the correct functioning of the x86/x86-64 disassembler and encoder.

## Test Framework Overview

Zydis employs several types of tests to verify the correctness of different components, particularly focusing on the decoder, encoder, and formatter functionality.

```mermaid
flowchart TD
    subgraph "Test Framework"
        DecoderTests["Decoder Tests"]
        EncoderTests["Encoder Tests"]
        ReEncoderTests["Re-encoder Tests"]
        FuzzTargets["Fuzz Targets"]
    end

    subgraph "Test Data"
        TestCases["Test Case Files\n(.in/.out pairs)"]
        EncoderJSON["Encoder Test Cases\n(JSON)"]
        ReEncoderJSON["Re-encoder Test Cases\n(JSON)"]
        CrashFiles["Crash Files"]
    end

    subgraph "Test Utilities"
        CrashTool["crash_tool.py\nConversion Utility"]
    end

    DecoderTests --> TestCases
    EncoderTests --> EncoderJSON
    ReEncoderTests --> ReEncoderJSON
    FuzzTargets --> CrashFiles
    CrashFiles --> CrashTool
    CrashTool --> EncoderJSON
    CrashTool --> ReEncoderJSON
```

Sources: [tests/enc_test_cases.json](), [tests/re_enc_test_cases.json](), [tests/crash_tool.py]()

### Decoder Tests

Decoder tests focus on verifying that Zydis correctly interprets machine code and translates it into the appropriate instruction representation. These tests consist of input/output file pairs:

- `.in` files: Contain raw machine code bytes or hex representation
- `.out` files: Contain the expected disassembler output, including detailed instruction information

Example test case:

| Input (vexc4_025.in) | Output (vexc4_025.out) |
|--------------------|------------------------|
| `-64 C4E25A5EDE` | Detailed disassembly output, including mnemonic (`tdpbsud`), encoding details, operands, etc. |

Sources: [tests/cases/vexc4_025.in](), [tests/cases/vexc4_025.out]()

### Encoder Tests

Encoder tests verify that Zydis can correctly generate machine code from instruction specifications. These tests are stored in a JSON file containing test case objects with the following fields:

- `machine_mode`: CPU mode (e.g., `ZYDIS_MACHINE_MODE_LONG_64`)
- `allowed_encodings`: Encoding types to use
- `mnemonic`: Instruction mnemonic
- `operands`: Array of operand specifications
- Additional instruction properties (prefixes, branch types, etc.)

Sources: [tests/enc_test_cases.json]()

### Re-Encoder Tests

Re-encoder tests verify the round-trip conversion process: decoding machine code to an instruction and then re-encoding it back to machine code. The test cases include:

- `machine_mode`: CPU mode
- `stack_width`: Stack width setting
- `payload`: Hex-encoded machine code bytes
- `description`: Human-readable description of the instruction

Sources: [tests/re_enc_test_cases.json]()

## Test Utilities

Zydis includes specialized utilities to support the testing process, especially for debugging and fuzz test integration.

### Crash Tool

The `crash_tool.py` utility provides bidirectional conversion between binary crash files (produced during fuzzing) and human-readable JSON test cases. This allows developers to:

1. Convert fuzzer-generated crashes into readable test cases for inspection
2. Add new test cases derived from crashes to prevent regressions
3. Convert JSON test specifications back to binary format for testing

```mermaid
flowchart LR
    subgraph "Input Formats"
        CrashFile["Binary Crash File"]
        JSONSpec["JSON Test Specification"]
    end

    subgraph "crash_tool.py"
        direction LR
        EncoderCrashToJSON["convert_enc_crash_to_json()"]
        ReEncoderCrashToJSON["convert_re_enc_crash_to_json()"]
        JSONToCrash["convert_enc_json_to_crash()"]
        ReEncJSONToCrash["convert_re_enc_json_to_crash()"]
    end

    subgraph "Output Formats"
        NewJSONSpec["JSON Test Case"]
        NewCrashFile["Binary Test Input"]
    end

    CrashFile --> EncoderCrashToJSON
    CrashFile --> ReEncoderCrashToJSON
    JSONSpec --> JSONToCrash
    JSONSpec --> ReEncJSONToCrash
    
    EncoderCrashToJSON --> NewJSONSpec
    ReEncoderCrashToJSON --> NewJSONSpec
    JSONToCrash --> NewCrashFile
    ReEncJSONToCrash --> NewCrashFile
```

The tool can be invoked with different parameters to handle both encoder and re-encoder test cases:

```
python crash_tool.py [enc|re-enc] [crash|json] input_file output_file [--zydis-info path] [--extract-single N] [--append]
```

Sources: [tests/crash_tool.py:1-309](), [tests/zydis_encoder_types.py]()

## Continuous Integration

Zydis uses GitHub Actions as its CI platform, with a comprehensive matrix of configurations to ensure compatibility across different platforms, build systems, and feature sets.

```mermaid
flowchart TD
    subgraph "GitHub Actions CI Workflow"
        direction TB
        CheckoutCode["Checkout Code\nwith Submodules"]
        
        subgraph "Build Systems"
            CMakeBuilds["CMake Builds + Tests"]
            MesonBuilds["Meson Builds + Tests"]
            MSBuildBuilds["MSBuild Builds"]
            AmalgamatedBuild["Amalgamated Build"]
        end
        
        subgraph "Platforms"
            Windows["Windows"]
            Ubuntu["Ubuntu"]
            macOS["macOS"]
        end
        
        subgraph "Configurations"
            DefaultBuild["Default Build"]
            NoLibCBuild["No LibC Build"]
            MinimalMode["Minimal Mode"]
            DisabledEncoder["Disabled Encoder"]
            ClangCLBuild["ClangCL Build"]
        end
        
        subgraph "Fuzzing"
            ASan["Address Sanitizer"]
            UBSan["Undefined Behavior Sanitizer"]
            MSan["Memory Sanitizer"]
        end
    end
    
    CheckoutCode --> CMakeBuilds
    CheckoutCode --> MesonBuilds
    CheckoutCode --> MSBuildBuilds
    CheckoutCode --> AmalgamatedBuild
    CheckoutCode --> Fuzzing
    
    Windows --- CMakeBuilds
    Windows --- MesonBuilds
    Windows --- MSBuildBuilds
    Ubuntu --- CMakeBuilds
    Ubuntu --- MesonBuilds
    Ubuntu --- AmalgamatedBuild
    Ubuntu --- Fuzzing
    macOS --- CMakeBuilds
    macOS --- MesonBuilds
    
    DefaultBuild --- CMakeBuilds
    DefaultBuild --- MesonBuilds
    NoLibCBuild --- CMakeBuilds
    NoLibCBuild --- MesonBuilds
    MinimalMode --- CMakeBuilds
    MinimalMode --- MesonBuilds
    DisabledEncoder --- CMakeBuilds
    ClangCLBuild --- CMakeBuilds
    
    Fuzzing --> ASan
    Fuzzing --> UBSan
    Fuzzing --> MSan
```

Sources: [.github/workflows/main.yml:1-169]()

### CMake Build and Tests

This job uses CMake to build Zydis and run the test suite with various configurations:

- Regular builds on Windows, macOS, and Ubuntu
- No-LibC builds (for environments without standard library)
- Minimal mode with disabled encoder
- ClangCL builds on Windows

Command example:
```bash
cmake -B build -DZYDIS_BUILD_TESTS=ON -DZYAN_DEV_MODE=ON [configuration flags] .
cmake --build build --config Release -j2
cd build && ctest -C Release --output-on-failure
```

Sources: [.github/workflows/main.yml:10-53]()

### Meson Build and Tests

This job uses Meson to build Zydis and run tests with various configurations, similar to the CMake builds:

- Debug and release builds
- Default settings and No-LibC builds
- Specialized minimal configuration

Command example:
```bash
meson setup build-[flavor] --buildtype=[flavor] [configuration flags]
meson compile -C build-[flavor]
meson test -C build-[flavor]
```

Sources: [.github/workflows/main.yml:55-107](), [meson.build:1-340]()

### MSBuild Build

Builds Zydis using Visual Studio's build system on Windows:

- User-mode builds
- Kernel-mode builds

Sources: [.github/workflows/main.yml:109-126]()

### Amalgamated Build

Tests the amalgamated distribution, which combines all Zydis source files into a single file for easier integration:

```bash
./assets/amalgamate.py
cd amalgamated-dist
gcc -shared -I. -fPIC -olibzydis.so Zydis.c
```

Sources: [.github/workflows/main.yml:128-142](), [assets/version-bump-checklist.txt]()

## Fuzzing Infrastructure

Zydis uses OSS-Fuzz for continuous fuzzing with multiple sanitizers. The CI runs short fuzzing sessions to quickly catch obvious issues.

```mermaid
flowchart TD
    subgraph "OSS-Fuzz Integration"
        FuzzTargets["Fuzz Targets"]
        BuildFuzzers["Build Fuzzers"]
        RunFuzzers["Run Fuzzers (10 min)"]
    end
    
    subgraph "Sanitizers"
        ASan["Address Sanitizer\nDetects memory errors"]
        UBSan["Undefined Behavior Sanitizer\nDetects undefined behavior"]
        MSan["Memory Sanitizer\nDetects uninitialized reads"]
    end
    
    subgraph "Crash Processing"
        DetectCrash["Detect Crash"]
        UploadArtifact["Upload Crash as Artifact"]
        ConvertCrash["Convert to Test Case\nusing crash_tool.py"]
    end
    
    FuzzTargets --> BuildFuzzers
    BuildFuzzers --> ASan
    BuildFuzzers --> UBSan
    BuildFuzzers --> MSan
    
    ASan --> RunFuzzers
    UBSan --> RunFuzzers
    MSan --> RunFuzzers
    
    RunFuzzers --> DetectCrash
    DetectCrash --> UploadArtifact
    UploadArtifact --> ConvertCrash
```

The fuzzing job in CI:
1. Builds fuzzers with different sanitizers (Address, Undefined Behavior, Memory)
2. Runs fuzzers for a limited time (600 seconds)
3. Uploads any crash artifacts found during fuzzing

Sources: [.github/workflows/main.yml:143-169]()

## Test Configuration Options

Zydis provides several build-time options to configure testing, available in both CMake and Meson build systems:

| Option | Description | Default |
|--------|-------------|---------|
| `ZYDIS_BUILD_TESTS` (CMake)<br>`tests` (Meson) | Build test suite | Auto |
| `ZYAN_DEV_MODE` (CMake) | Enable development mode | OFF |
| `ZYDIS_MINIMAL_MODE` | Enable minimal mode | OFF |
| `ZYAN_NO_LIBC`<br>`nolibc` (Meson) | Build without libc dependency | OFF |
| `llvm-fuzz` (Meson) | Enable LLVM libfuzzer mode | OFF |

Sources: [.github/workflows/main.yml:10-53](), [meson_options.txt:69-87](), [meson.build:29-66]()

## Test Suite Structure

The test suite is organized into several components:

1. **Decoder tests**: Test cases that verify the decoder functionality
2. **Encoder tests**: Test cases for the instruction encoder
3. **Re-encoder tests**: Tests that validate the round-trip process
4. **Fuzz targets**: Special-purpose builds for fuzzing

The Meson build system configures tests conditionally based on which features are enabled:

```
if decoder.enabled() and formatter.enabled()
  # Decoder and formatter tests
endif

if encoder.enabled()
  # Encoder tests
endif
```

Sources: [examples/meson.build:1-28]()

## Version Handling

When making version changes, several files need to be updated to maintain consistency:

- CMakeLists (VERSION)
- Doxyfile
- resources/VersionInfo.rc (4 locations)
- include/Zydis/Zydis.h (ZYDIS_VERSION macro)
- Create a tagged release of Zycore
- Sync revision in dependencies/zycore.wrap
- Create a tagged release of Zydis

Sources: [assets/version-bump-checklist.txt:1-8](), [dependencies/zycore.wrap:1-11]()

## Documentation Tests

In addition to functional tests, Zydis also builds documentation as part of CI:

- **API Documentation**: Generated using Doxygen
- **Man Pages**: Generated using Ronn

These ensure that documentation stays up-to-date with code changes.

Sources: [Doxyfile.meson.in:1-26](), [man/meson.build:1-26]()