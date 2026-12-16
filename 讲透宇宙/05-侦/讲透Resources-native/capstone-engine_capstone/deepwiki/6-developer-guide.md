<!-- source: DeepWiki mcp.deepwiki.com · repo capstone-engine/capstone · page 6 Developer Guide · fetched 2026-11-16 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/labeler.yml](.github/labeler.yml)
- [.github/workflows/CITest.yml](.github/workflows/CITest.yml)
- [.github/workflows/CrossBuilds.yml](.github/workflows/CrossBuilds.yml)
- [.github/workflows/auto-sync.yml](.github/workflows/auto-sync.yml)
- [.github/workflows/build-wheels-publish.yml](.github/workflows/build-wheels-publish.yml)
- [.github/workflows/build_release.yml](.github/workflows/build_release.yml)
- [.github/workflows/clang-format.yml](.github/workflows/clang-format.yml)
- [.github/workflows/clang-tidy.yml](.github/workflows/clang-tidy.yml)
- [.github/workflows/coverity.yml](.github/workflows/coverity.yml)
- [.github/workflows/fuzz.yml](.github/workflows/fuzz.yml)
- [.github/workflows/labeler.yml](.github/workflows/labeler.yml)
- [ChangeLog](ChangeLog)
- [bindings/java/capstone/M680x_const.java](bindings/java/capstone/M680x_const.java)
- [bindings/java/capstone/M68k_const.java](bindings/java/capstone/M68k_const.java)
- [bindings/java/capstone/Sparc_const.java](bindings/java/capstone/Sparc_const.java)
- [bindings/ocaml/m680x_const.ml](bindings/ocaml/m680x_const.ml)
- [bindings/ocaml/m68k_const.ml](bindings/ocaml/m68k_const.ml)
- [bindings/ocaml/sparc_const.ml](bindings/ocaml/sparc_const.ml)
- [bindings/python/capstone/m68k_const.py](bindings/python/capstone/m68k_const.py)
- [bindings/python/capstone/sparc_const.py](bindings/python/capstone/sparc_const.py)
- [bindings/python/capstone/xtensa_const.py](bindings/python/capstone/xtensa_const.py)
- [pkgconfig.mk](pkgconfig.mk)

</details>



This guide provides detailed information for developers who want to contribute to, extend, or modify the Capstone Disassembly Engine. It explains the architecture of the codebase, build systems, and development workflows. For user-focused documentation on how to use Capstone, see [Core API](#2).

## Architecture Overview

Capstone is designed with a modular architecture that separates core functionality from architecture-specific implementations. This design allows for easy extension to support new CPU architectures.

```mermaid
graph TD
    A["Core Engine"] --> B["Architecture Modules"]
    A --> C["API Layer"]
    A --> D["Memory Management"]
    
    B --> B1["X86 Module"]
    B --> B2["ARM Module"]
    B --> B3["MIPS Module"]
    B --> B4["Other Architectures..."]
    
    C --> E["Public API"]
    C --> F["Language Bindings"]
    
    D --> D1["System Memory"]
    D --> D2["Custom Memory"]
    
    E --> G["User Applications"]
    F --> G
```

The core components of Capstone include:

1.  **Core Engine**: Handles initialization, cleanup, and dispatching to architecture-specific modules
2.  **Architecture Modules**: Implement disassembly for specific CPU architectures
3.  **API Layer**: Provides a consistent interface for all supported architectures
4.  **Memory Management**: Allows using system memory functions or custom allocators

Sources: [cs.c:1-476](), [cs_priv.h:1-43]()

### Disassembly Process Flow

The following diagram illustrates the disassembly process from raw machine code to assembly output:

```mermaid
flowchart TD
    A["Raw Machine Code"] --> B["cs_disasm()"]
    B --> C{"Architecture Selection"}
    
    C --> D1["X86 Disassembler"]
    C --> D2["ARM Disassembler"]
    C --> D3["Other Disassemblers..."]
    
    D1 --> E["MCInst Structure"]
    D2 --> E
    D3 --> E
    
    E --> F["Instruction Printer"]
    F --> G["Assembly Output"]
    
    subgraph "Detail Generation"
        E --> H["Register Access"]
        E --> I["Instruction Groups"]
        E --> J["Operand Details"]
    end
    
    H --> K["cs_detail Structure"]
    I --> K
    J --> K
    K --> G
```

Key steps in the disassembly process:

1.  Client provides machine code to `cs_disasm()`
2.  Code is routed to the appropriate architecture-specific disassembler
3.  Disassembler decodes instructions into MCInst internal representation
4.  Instruction printer converts MCInst to human-readable assembly
5.  Optional detail information is generated when detail mode is enabled
6.  Results are returned to the client

Sources: [cs.c:1208-1326](), [arch/X86/X86Disassembler.c:76-74]()

## Build System

Capstone supports both CMake and Make build systems, allowing developers to choose their preferred workflow.

### Makefile Build System

The Makefile build system provides a simple way to build Capstone with various options:

```mermaid
graph LR
    A["make.sh"] --> B["config.mk"]
    A --> C["Makefile"]
    
    B --> D["Architecture Selection"]
    B --> E["Build Options"]
    
    D --> F["CAPSTONE_ARCHS"]
    E --> G["CAPSTONE_DIET"]
    E --> H["CAPSTONE_X86_REDUCE"]
    E --> I["CAPSTONE_USE_SYS_DYN_MEM"]
    
    C --> J["Library Output"]
    J --> J1["libcapstone.so"]
    J --> J2["libcapstone.a"]
```

Key build options:

-   **CAPSTONE_ARCHS**: Controls which architectures to include
-   **CAPSTONE_DIET**: Reduces library size by removing detailed information
-   **CAPSTONE_X86_REDUCE**: Removes non-critical X86 instruction sets
-   **CAPSTONE_USE_SYS_DYN_MEM**: Uses system memory functions vs. custom allocators

Example build commands:

```bash
# Default build
./make.sh

# Build with only X86 and ARM support
CAPSTONE_ARCHS="x86 arm" ./make.sh

# Build in diet mode to reduce size
CAPSTONE_DIET=yes ./make.sh
```

Sources: [Makefile:1-70](), [config.mk:1-56](), [make.sh:1-145]()

### CMake Build System

CMake provides a more flexible build system with cross-platform support:

```mermaid
graph TD
    A["CMakeLists.txt"] --> B["Configuration Options"]
    B --> C["Build Target Generation"]
    C --> D["Library Output"]
    
    B --> B1["CAPSTONE_BUILD_SHARED_LIBS"]
    B --> B2["CAPSTONE_BUILD_STATIC_LIBS"]
    B --> B3["CAPSTONE_BUILD_DIET"]
    B --> B4["CAPSTONE_X86_REDUCE"]
    B --> B5["CAPSTONE_ARCHITECTURE_DEFAULT"]
    
    D --> D1["libcapstone.so/dll"]
    D --> D2["libcapstone.a/lib"]
```

Example CMake build commands:

```bash
# Configure and build
mkdir build && cd build
cmake ..
cmake --build .

# Configure with specific options
cmake -DCAPSTONE_BUILD_DIET=ON -DCAPSTONE_X86_REDUCE=ON ..
```

Sources: [CMakeLists.txt:1-101](), [.github/workflows/CITest.yml:86-95]()

## Extending Capstone

Capstone's modular design makes it relatively straightforward to add support for new architectures or extend existing ones. This process often involves leveraging LLVM TableGen-generated files and the Auto-Sync framework. For details, see [Extending Capstone](#6.1).

### Architecture Module Structure

Each architecture module needs to implement several key components:

```mermaid
graph TD
    A["Architecture Module"] --> B["Disassembler"]
    A --> C["Instruction Printer"]
    A --> D["Mapping"]
    A --> E["Module Interface"]
    
    B --> B1["Instruction Decoder"]
    B --> B2["Operand Extractor"]
    
    C --> C1["Mnemonic Generator"]
    C --> C2["Operand Formatter"]
    
    D --> D1["Register Mapping"]
    D --> D2["Instruction Group Mapping"]
    
    E --> E1["Initialization Function"]
    E --> E2["Option Handler"]
```

Key files required for a new architecture:

1.  **XXXDisassembler**: Implements disassembly logic for the architecture
2.  **XXXInstPrinter**: Handles formatting of instructions and operands
3.  **XXXMapping**: Maps internal representations to public API structures
4.  **XXXModule**: Provides the interface between the core and architecture-specific code

Sources: [arch/X86/X86Disassembler.c:1-74](), [arch/X86/X86IntelInstPrinter.c:1-60](), [arch/X86/X86Mapping.c:1-87](), [cs.c:77-173]()

### Adding a New Architecture

To add support for a new architecture:

1.  Create a new directory under `arch/` for your architecture
2.  Implement the required components (disassembler, printer, mapping, module)
3.  Register your architecture in `cs.c` by:
    -   Adding a new architecture ID in `capstone.h`
    -   Creating a new architecture configuration in `cs.c`
    -   Updating the `all_arch` bitmask

```mermaid
flowchart TD
    A["New Architecture"] --> B["Create Directory Structure"]
    B --> C["Implement Core Components"]
    C --> D["Register in cs.c"]
    D --> E["Update Build System"]
    E --> F["Add Tests"]
    
    C --> C1["XXXDisassembler"]
    C --> C2["XXXInstPrinter"]
    C --> C3["XXXMapping"]
    C --> C4["XXXModule"]
    
    D --> D1["Add to cs_arch enum"]
    D --> D2["Create CS_ARCH_CONFIG_XXX"]
    D --> D3["Update all_arch bitmask"]
    
    E --> E1["Update Makefile"]
    E --> E2["Update CMakeLists.txt"]
```

Sources: [cs.c:77-173](), [cs.c:477-526](), [include/capstone/capstone.h:75-108]()

## Development Workflow

### Environment Setup

1.  **Clone the repository**:
    ```bash
    git clone https://github.com/capstone-engine/capstone.git
    cd capstone
    ```

2.  **Build the library**:
    ```bash
    # Using Make
    make
    
    # Or using CMake
    mkdir build && cd build
    cmake ..
    cmake --build .
    ```

3.  **Run tests**:
    ```bash
    make test      # For Make build
    # Or
    cd build && ctest    # For CMake build
    ```

### Contribution Guidelines

Capstone encourages community contributions. The development workflow involves adhering to coding standards, utilizing GitHub features for collaboration, and ensuring code quality through automated tests. For details, see [Contributing](#6.2).

1.  **Code Style**: Follow the existing code style. Capstone uses `clang-format` for code formatting and `clang-tidy` for static analysis. These are enforced via GitHub Actions [`.github/workflows/clang-format.yml`]() and [`.github/workflows/clang-tidy.yml`]().
2.  **Testing**: Add tests for any new functionality.
3.  **Documentation**: Document public APIs and any complex logic.
4.  **Pull Requests**: Submit PRs against the main branch. GitHub's `labeler.yml` [`.github/labeler.yml`]() automatically categorizes changes based on file paths.

## Testing

Capstone uses several testing mechanisms to ensure quality:

```mermaid
graph TD
    A["Testing"] --> B["Unit Tests"]
    A --> C["Regression Tests"]
    A --> D["Fuzzing"]
    A --> E["Cross-Compilation Tests"]
    A --> F["Static Analysis"]
    
    B --> B1["Test Individual Components"]
    C --> C1["Test against Known Instructions"]
    D --> D1["Test with Randomized Inputs"]
    E --> E1["Test on Different Architectures/OS"]
    F --> F1["Code Quality Checks"]
    
    B1 --> G["cstest Tool"]
    C1 --> H["test_* Programs"]
    D1 --> I["Fuzzing Corpus"]
    E1 --> J["QEMU Emulation"]
    F1 --> K["clang-tidy"]
```

### Running Tests

The CI pipeline runs multiple test configurations, including unit tests, integration tests, and sanitizer checks [`.github/workflows/CITest.yml`](). Cross-compilation tests are also performed for various targets [`.github/workflows/CrossBuilds.yml`]().

1.  **Unit tests**: Test basic functionality.
2.  **Regression tests**: Ensure existing features work correctly.
3.  **Fuzzing**: Test with random inputs to find edge cases [`.github/workflows/fuzz.yml`]().
4.  **Sanitizer tests**: Detect memory errors and undefined behavior.
5.  **Cross-compilation tests**: Verify builds and basic functionality on different target architectures and operating systems.

You can run the same tests locally:

```bash
# Run basic tests
make test

# Run fuzzing tests
make checkfuzz
```

Sources: [.github/workflows/CITest.yml:101-102](), [Makefile:600-619](), [.github/workflows/CrossBuilds.yml:1-201](), [.github/workflows/fuzz.yml:1-24]()

### Adding Tests

When adding a new feature or fixing a bug:

1.  Add test cases to `suite/test_*.c` to verify the functionality.
2.  For architecture-specific features, add tests to the appropriate architecture test file.
3.  For fuzzing, consider adding new samples to the fuzzing corpus.

## Release Process

Capstone follows a versioning scheme defined in `pkgconfig.mk` [pkgconfig.mk:4-13]() and `capstone.h`. The `ChangeLog` file [ChangeLog:1-80]() tracks all changes for each release. For details, see [Maintenance and Release Process](#6.3).

```mermaid
graph LR
    A["Version Components"] --> B["API Version"]
    A --> C["Package Version"]
    
    B --> B1["CS_API_MAJOR"]
    B --> B2["CS_API_MINOR"]
    
    C --> C1["PKG_MAJOR"]
    C --> C2["PKG_MINOR"]
    C --> C3["PKG_EXTRA"]
    C --> C4["PKG_TAG"]
```

The release process involves:

1.  Updating version numbers in `pkgconfig.mk` [pkgconfig.mk:4-13]() and header files.
2.  Creating a changelog of new features, improvements, and bug fixes in `ChangeLog` [ChangeLog:1-80]().
3.  Creating release packages (source tarball, binaries) via GitHub Actions [`.github/workflows/build_release.yml`]().
4.  Publishing Python wheels to PyPI [`.github/workflows/build-wheels-publish.yml`]().
5.  Updating documentation.

Sources: [include/capstone/capstone.h:51-62](), [CMakeLists.txt:22-37](), [pkgconfig.mk:4-13](), [ChangeLog:1-80](), [`.github/workflows/build_release.yml:1-152`](), [`.github/workflows/build-wheels-publish.yml:1-176`]()

---

This Developer Guide provides an overview of Capstone's architecture and development processes. For more detailed information on specific topics, refer to the appropriate child pages:

*   [Extending Capstone](#6.1)
*   [Contributing](#6.2)
*   [Maintenance and Release Process](#6.3)

---

