<!-- source: DeepWiki mcp.deepwiki.com · repo bitdefender/bddisasm · page 5 Build System and Development · fetched 2026-11-16 -->

# Build System and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [bddisasm.pc.in](bddisasm.pc.in)
- [bddisasmConfig.cmake](bddisasmConfig.cmake)
- [disasmtool/CMakeLists.txt](disasmtool/CMakeLists.txt)
- [inc/bddisasm_types.h](inc/bddisasm_types.h)
- [inc/bdshemu_x86.h](inc/bdshemu_x86.h)
- [isagenerator/CMakeLists.txt](isagenerator/CMakeLists.txt)

</details>



This section covers the build configuration, CI/CD pipeline, and development workflows for the bddisasm project. It provides comprehensive information for developers working on the codebase, including compilation options, automated testing, and release processes.

For information about using the build outputs and tools, see [Tools and Applications](#3). For details about testing frameworks and fuzzing infrastructure, see [Testing and Quality Assurance](#5.3).

## Build System Architecture

The bddisasm project uses CMake as its primary build system, supporting multiple platforms and configurations through a modular design.

### CMake Build Target Hierarchy

```mermaid
graph TB
    subgraph "Root CMakeLists.txt"
        project[bddisasm_project]
        main_cmake[CMakeLists.txt]
    end
    
    subgraph "Core Library Targets"
        bddisasm_lib[bddisasm]
        bdshemu_lib[bdshemu]
        bddisasm_alias["bddisasm::bddisasm"]
        bdshemu_alias["bddisasm::bdshemu"]
    end
    
    subgraph "Tool Targets"
        disasmtool_exe[disasmtool]
        disasm_cmake[disasmtool/CMakeLists.txt]
    end
    
    subgraph "Code Generation Targets"
        isagen_target[isagenerator_x86]
        isagen_cmake[isagenerator/CMakeLists.txt]
        generate_py[generate_tables.py]
    end
    
    subgraph "Test Targets"
        test_target[test]
        python_tests[tests/main.py]
    end
    
    subgraph "Installation Targets"
        install_libs[install_libraries]
        install_headers[install_headers]
        install_cmake[install_cmake_config]
        pkg_config[bddisasm.pc]
        cpack[CPack_packaging]
    end
    
    main_cmake --> bddisasm_lib
    main_cmake --> bdshemu_lib
    bddisasm_lib --> bddisasm_alias
    bdshemu_lib --> bdshemu_alias
    
    main_cmake --> disasm_cmake
    disasm_cmake --> disasmtool_exe
    bddisasm_lib --> disasmtool_exe
    bdshemu_lib --> disasmtool_exe
    
    main_cmake --> isagen_cmake
    isagen_cmake --> isagen_target
    isagen_target --> generate_py
    
    disasm_cmake --> test_target
    test_target --> python_tests
    test_target --> disasmtool_exe
    
    main_cmake --> install_libs
    main_cmake --> install_headers
    main_cmake --> install_cmake
    main_cmake --> pkg_config
    main_cmake --> cpack
    
    style bddisasm_lib fill:#e1f5fe
    style bdshemu_lib fill:#f3e5f5
    style disasmtool_exe fill:#e8f5e8
```

**CMake Target Dependencies and Build Flow**

Sources: [CMakeLists.txt:124-145](), [CMakeLists.txt:208-214](), [disasmtool/CMakeLists.txt:24-25]()

### Build Configuration Options

The build system provides extensive configuration through CMake options:

| Option | Default | Purpose | Code Reference |
|--------|---------|---------|----------------|
| `BDD_INCLUDE_TOOL` | ON | Build `disasmtool` executable | [CMakeLists.txt:3]() |
| `BDD_INCLUDE_ISAGENERATOR_X86` | ON | Build instruction table generator | [CMakeLists.txt:4]() |
| `BDD_INCLUDE_TESTS` | OFF | Enable test targets | [CMakeLists.txt:5]() |
| `BDD_INCLUDE_FUZZERS` | OFF | Build `bdshemu_fuzz` target | [CMakeLists.txt:6]() |
| `BDD_USE_EXTERNAL_VSNPRINTF` | OFF | Expect external `nd_vsnprintf_s` | [CMakeLists.txt:7]() |
| `BDD_USE_EXTERNAL_MEMSET` | OFF | Expect external `nd_memset` | [CMakeLists.txt:8]() |
| `BDD_NO_MNEMONIC` | OFF | Exclude mnemonics, sets `BDDISASM_NO_FORMAT` | [CMakeLists.txt:9]() |
| `BDD_ASAN` | OFF | Build with AddressSanitizer | [CMakeLists.txt:10]() |
| `BDD_UBSAN` | OFF | Build with UndefinedBehaviorSanitizer | [CMakeLists.txt:11]() |
| `BDD_LTO` | OFF | Enable Link Time Optimization | [CMakeLists.txt:12]() |

Sources: [CMakeLists.txt:3-12](), [CMakeLists.txt:147-170](), [CMakeLists.txt:190-202]()

## CI/CD Pipeline Architecture

The project uses GitHub Actions for continuous integration across multiple platforms and configurations.

### CI/CD Workflow Matrix

```mermaid
graph TB
    subgraph "GitHub Actions Workflow"
        ci_yml[".github/workflows/ci.yml"]
        triggers[Push_to_master_or_PR]
    end
    
    subgraph "Linux Build Matrix"
        linux_job[Linux-build]
        debug_sanitizers[preset_debug-sanitizers]
        no_mnemonic[preset_no-mnemonic]
        release[preset_release]
        cmake_preset[cmake_--preset]
        make_build[make_-j_nproc]
        python_test[tests/main.py]
    end
    
    subgraph "Windows Build Jobs"
        windows_msb[Windows-msbuild]
        windows_cmake[Windows-cmake-build]
        windows_clang[Windows-clang-build]
        msbuild_cmd[MSBuild_bddisasm.sln]
        ninja_build[ninja_bddisasm_bdshemu]
    end
    
    subgraph "macOS Build"
        macos_job[Macos-build]
        macos_cmake[cmake_ASAN_UBSAN]
        macos_test[python3_tests/main.py]
    end
    
    subgraph "Quality Assurance"
        code_checks[Code-checks]
        cppcheck[cppcheck_--error-exitcode=1]
        static_analysis[--enable=all_--suppress=*]
    end
    
    subgraph "Release Automation"
        package_creation[make_package]
        deb_packages[*.deb_artifacts]
        zip_binaries[tar.exe_-acf_*-windows-release.zip]
        attestation[actions/attest-build-provenance]
        upload_release[AButler/upload-release-assets]
    end
    
    triggers --> linux_job
    triggers --> windows_msb
    triggers --> windows_cmake
    triggers --> windows_clang
    triggers --> macos_job
    triggers --> code_checks
    
    linux_job --> debug_sanitizers
    linux_job --> no_mnemonic
    linux_job --> release
    cmake_preset --> make_build
    make_build --> python_test
    
    windows_msb --> msbuild_cmd
    windows_cmake --> ninja_build
    windows_clang --> ninja_build
    
    macos_job --> macos_cmake
    macos_cmake --> macos_test
    
    code_checks --> cppcheck
    cppcheck --> static_analysis
    
    release --> package_creation
    package_creation --> deb_packages
    msbuild_cmd --> zip_binaries
    package_creation --> attestation
    deb_packages --> upload_release
    zip_binaries --> upload_release
    
    style linux_job fill:#e1f5fe
    style windows_msb fill:#f3e5f5
    style code_checks fill:#fff3e0
    style package_creation fill:#e8f5e8
```

**CI/CD Pipeline Execution Flow and Job Dependencies**

Sources: [.github/workflows/ci.yml:22-86](), [.github/workflows/ci.yml:87-141](), [.github/workflows/ci.yml:180-197](), [.github/workflows/ci.yml:199-213]()

### Platform Support Matrix

The CI system validates builds across multiple platforms and toolchains:

| Platform | Toolchain | Architectures | Test Execution |
|----------|-----------|---------------|----------------|
| Ubuntu Latest | GCC/Clang | x64 | `python3 tests/main.py` |
| Windows Latest | MSVC 2022 | Win32, x64 | `python3 tests\main.py` |
| Windows Latest | CMake + Ninja | x64 | Build only |
| Windows Latest | Clang | x64 | Build libraries only |
| macOS Latest | Clang | x64 | `python3 tests/main.py` |

Sources: [.github/workflows/ci.yml:25](), [.github/workflows/ci.yml:89](), [.github/workflows/ci.yml:142](), [.github/workflows/ci.yml:161](), [.github/workflows/ci.yml:182]()

## Build Process and Code Generation

The build system incorporates a code generation phase that produces instruction lookup tables from specification files.

### Code Generation Integration

```mermaid
graph LR
    subgraph "Code Generation Phase"
        dat_files[isagenerator/*.dat]
        generate_script[generate_tables.py]
        generated_headers[bddisasm/include/bdx86_*.h]
    end
    
    subgraph "Library Compilation"
        bdd_sources[bddisasm/*.c]
        bdd_headers[bddisasm/include/*.h]
        bdd_target[libbddisasm.a]
    end
    
    subgraph "Tool Compilation"
        tool_sources[disasmtool/*.c]
        tool_target[disasmtool]
    end
    
    subgraph "Python Integration"
        python_interp[Python3::Interpreter]
        custom_target[isagenerator_x86]
    end
    
    dat_files --> generate_script
    python_interp --> generate_script
    generate_script --> custom_target
    custom_target --> generated_headers
    
    generated_headers --> bdd_headers
    bdd_sources --> bdd_target
    bdd_headers --> bdd_target
    
    bdd_target --> tool_sources
    tool_sources --> tool_target
    
    style generate_script fill:#fff3e0
    style bdd_target fill:#e1f5fe
    style tool_target fill:#e8f5e8
```

**Code Generation and Compilation Dependencies**

Sources: [isagenerator/CMakeLists.txt:9-14](), [CMakeLists.txt:258-260](), [CMakeLists.txt:124-145]()

## Development Workflow

### Local Development Setup

Developers can use several build configurations depending on their needs:

1. **Debug Build with Sanitizers**
   ```bash
   cmake --preset debug-sanitizers -DCMAKE_INSTALL_PREFIX=/usr
   cd build/debug-sanitizers && make -j$(nproc)
   ```

2. **Release Build**
   ```bash
   cmake --preset release -DCMAKE_INSTALL_PREFIX=/usr
   cd build/release && make -j$(nproc)
   ```

3. **Minimal Build (No Mnemonics)**
   ```bash
   cmake --preset no-mnemonic -DCMAKE_INSTALL_PREFIX=/usr
   cd build/no-mnemonic && make -j$(nproc)
   ```

Sources: [.github/workflows/ci.yml:39-45]()

### Testing Integration

The build system integrates with the Python test framework:

- **bddisasm tests**: `python3 tests/main.py --disasm ./build/release/disasmtool/disasmtool --conf bddisasm_test/conf-x86.json`
- **bdshemu tests**: `python3 tests/main.py --disasm ./build/release/disasmtool/disasmtool --conf bdshemu_test/conf-x86.json`

Sources: [.github/workflows/ci.yml:46-51](), [disasmtool/CMakeLists.txt:28-35]()

## Package Distribution

### Installation and Packaging

The build system supports multiple distribution formats:

1. **System Installation**
   - Libraries: `${CMAKE_INSTALL_LIBDIR}` 
   - Headers: `${BDDISASM_INSTALL_INCLUDE_DIR}`
   - CMake config: `${CMAKE_INSTALL_LIBDIR}/cmake/bddisasm`
   - pkg-config: `${CMAKE_INSTALL_LIBDIR}/pkgconfig`

2. **Package Generation**
   - Linux: Debian packages (`.deb`)
   - Windows: ZIP archives with binaries
   - Cross-platform: CMake export targets

Sources: [CMakeLists.txt:281-324](), [CMakeLists.txt:325-341](), [.github/workflows/ci.yml:66-85](), [.github/workflows/ci.yml:117-140]()

The `bddisasm.pc.in` template provides pkg-config integration for downstream projects, while `bddisasmConfig.cmake` enables CMake `find_package()` support.

Sources: [bddisasm.pc.in:1-20](), [bddisasmConfig.cmake:1-2]()

---

