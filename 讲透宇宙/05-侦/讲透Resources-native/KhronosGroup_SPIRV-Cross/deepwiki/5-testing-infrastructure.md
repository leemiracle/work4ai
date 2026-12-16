<!-- source: DeepWiki mcp.deepwiki.com · repo KhronosGroup/SPIRV-Cross · page 5 Testing Infrastructure · fetched 2026-11-16 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSES/Apache-2.0.txt](LICENSES/Apache-2.0.txt)
- [LICENSES/CC-BY-4.0.txt](LICENSES/CC-BY-4.0.txt)
- [LICENSES/MIT.txt](LICENSES/MIT.txt)
- [README.md](README.md)
- [build_glslang_spirv_tools.sh](build_glslang_spirv_tools.sh)
- [checkout_glslang_spirv_tools.sh](checkout_glslang_spirv_tools.sh)
- [reference/opt/shaders-msl/asm/frag/lut-promotion-initializer.asm.frag](reference/opt/shaders-msl/asm/frag/lut-promotion-initializer.asm.frag)
- [reference/opt/shaders-msl/comp/composite-array-initialization.comp](reference/opt/shaders-msl/comp/composite-array-initialization.comp)
- [reference/opt/shaders-msl/comp/composite-construct.comp](reference/opt/shaders-msl/comp/composite-construct.comp)
- [reference/opt/shaders-msl/comp/copy-array-of-arrays.comp](reference/opt/shaders-msl/comp/copy-array-of-arrays.comp)
- [reference/opt/shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp](reference/opt/shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp)
- [reference/opt/shaders-msl/frag/constant-array.frag](reference/opt/shaders-msl/frag/constant-array.frag)
- [reference/opt/shaders-msl/frag/constant-composites.frag](reference/opt/shaders-msl/frag/constant-composites.frag)
- [reference/opt/shaders-msl/frag/lut-promotion.frag](reference/opt/shaders-msl/frag/lut-promotion.frag)
- [reference/shaders-hlsl/frag/boolean-mix.frag](reference/shaders-hlsl/frag/boolean-mix.frag)
- [reference/shaders-msl/asm/frag/lut-promotion-initializer.asm.frag](reference/shaders-msl/asm/frag/lut-promotion-initializer.asm.frag)
- [reference/shaders-msl/asm/frag/op-constant-null.asm.frag](reference/shaders-msl/asm/frag/op-constant-null.asm.frag)
- [reference/shaders-msl/comp/composite-array-initialization.comp](reference/shaders-msl/comp/composite-array-initialization.comp)
- [reference/shaders-msl/comp/composite-construct.comp](reference/shaders-msl/comp/composite-construct.comp)
- [reference/shaders-msl/comp/copy-array-of-arrays.comp](reference/shaders-msl/comp/copy-array-of-arrays.comp)
- [reference/shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp](reference/shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp)
- [reference/shaders-msl/frag/constant-array.frag](reference/shaders-msl/frag/constant-array.frag)
- [reference/shaders-msl/frag/constant-composites.frag](reference/shaders-msl/frag/constant-composites.frag)
- [reference/shaders-msl/frag/lut-promotion.frag](reference/shaders-msl/frag/lut-promotion.frag)
- [reference/shaders-msl/frag/mix.frag](reference/shaders-msl/frag/mix.frag)
- [reference/shaders-msl/vert/return-array.vert](reference/shaders-msl/vert/return-array.vert)
- [reference/shaders/asm/frag/undef-variable-store.asm.frag](reference/shaders/asm/frag/undef-variable-store.asm.frag)
- [reference/shaders/comp/cfg.comp](reference/shaders/comp/cfg.comp)
- [reference/shaders/comp/dowhile.comp](reference/shaders/comp/dowhile.comp)
- [reference/shaders/comp/generate_height.comp](reference/shaders/comp/generate_height.comp)
- [reference/shaders/comp/torture-loop.comp](reference/shaders/comp/torture-loop.comp)
- [reference/shaders/desktop-only/comp/fp64.desktop.comp](reference/shaders/desktop-only/comp/fp64.desktop.comp)
- [reference/shaders/desktop-only/comp/int64.desktop.comp](reference/shaders/desktop-only/comp/int64.desktop.comp)
- [reference/shaders/desktop-only/frag/in-block-qualifiers.frag](reference/shaders/desktop-only/frag/in-block-qualifiers.frag)
- [reference/shaders/desktop-only/vert/out-block-qualifiers.vert](reference/shaders/desktop-only/vert/out-block-qualifiers.vert)
- [reference/shaders/frag/constant-array.frag](reference/shaders/frag/constant-array.frag)
- [reference/shaders/frag/for-loop-init.frag](reference/shaders/frag/for-loop-init.frag)
- [reference/shaders/frag/ground.frag](reference/shaders/frag/ground.frag)
- [reference/shaders/frag/mix.frag](reference/shaders/frag/mix.frag)
- [reference/shaders/legacy/fragment/struct-varying.legacy.frag](reference/shaders/legacy/fragment/struct-varying.legacy.frag)
- [reference/shaders/tesc/basic.tesc](reference/shaders/tesc/basic.tesc)
- [reference/shaders/tesc/water_tess.tesc](reference/shaders/tesc/water_tess.tesc)
- [reference/shaders/tese/water_tess.tese](reference/shaders/tese/water_tess.tese)
- [reference/shaders/vert/ground.vert](reference/shaders/vert/ground.vert)
- [reference/shaders/vert/ocean.vert](reference/shaders/vert/ocean.vert)
- [shaders-hlsl/frag/boolean-mix.frag](shaders-hlsl/frag/boolean-mix.frag)
- [shaders-msl/comp/composite-array-initialization.comp](shaders-msl/comp/composite-array-initialization.comp)
- [shaders-msl/comp/composite-construct.comp](shaders-msl/comp/composite-construct.comp)
- [shaders-msl/comp/copy-array-of-arrays.comp](shaders-msl/comp/copy-array-of-arrays.comp)
- [shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp](shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp)
- [shaders/asm/frag/undef-variable-store.asm.frag](shaders/asm/frag/undef-variable-store.asm.frag)
- [shaders/desktop-only/frag/in-block-qualifiers.frag](shaders/desktop-only/frag/in-block-qualifiers.frag)
- [shaders/desktop-only/vert/out-block-qualifiers.vert](shaders/desktop-only/vert/out-block-qualifiers.vert)
- [shaders/frag/for-loop-init.frag](shaders/frag/for-loop-init.frag)
- [shaders/legacy/fragment/struct-varying.legacy.frag](shaders/legacy/fragment/struct-varying.legacy.frag)
- [spirv.h](spirv.h)
- [spirv.hpp](spirv.hpp)
- [test_shaders.sh](test_shaders.sh)
- [update_test_shaders.sh](update_test_shaders.sh)

</details>



This document covers SPIRV-Cross's comprehensive testing system, which validates shader cross-compilation across multiple target languages and optimization levels. The testing infrastructure ensures correctness through reference-based validation and regression testing across desktop and mobile platforms.

For information about the core compilation pipeline being tested, see [Compilation Pipeline](#2.1). For details about target-specific backends, see [Target Language Backends](#3).

## Overview and Architecture

SPIRV-Cross employs a reference-based testing system that compares generated output against known-good reference files. The system tests multiple shader languages (GLSL, MSL, HLSL), optimization levels, and platform-specific variants to ensure consistent cross-compilation behavior.

```mermaid
graph TB
    subgraph "Test Input Sources"
        A["Test Shaders<br/>shaders/"]
        B["MSL-Specific Tests<br/>shaders-msl/"]
        C["HLSL-Specific Tests<br/>shaders-hlsl/"]
        D["No-Opt Tests<br/>shaders-no-opt/"]
    end
    
    subgraph "Test Execution"
        E["test_shaders.sh<br/>Main Test Runner"]
        F["test_shaders.py<br/>Python Test Engine"]
        G["spirv-cross Binary<br/>CLI Tool"]
        H["External Dependencies<br/>glslang, SPIRV-Tools"]
    end
    
    subgraph "Reference Validation"
        I["Reference Files<br/>reference/"]
        J["Optimized References<br/>reference/opt/"]
        K["No-Opt References<br/>reference/no-opt/"]
        L["Platform-Specific<br/>reference/vulkan/"]
    end
    
    subgraph "CI/CD Pipeline"
        M["GitHub Actions<br/>Multi-Platform Testing"]
        N["CMake Integration<br/>ctest Support"]
        O["Travis CI<br/>Legacy Support"]
    end
    
    A --> F
    B --> F
    C --> F
    D --> F
    
    E --> F
    F --> G
    H --> F
    
    F --> I
    F --> J
    F --> K
    F --> L
    
    E --> M
    N --> F
    M --> O
```

**Sources:** [test_shaders.sh:1-32](), [README.md:473-511]()

## Test Organization and Structure

The testing system organizes shaders into categorized directories based on target language, optimization level, and platform requirements. Each category maintains separate reference outputs to validate specific compilation scenarios.

### Test Directory Structure

| Directory | Purpose | Optimization | Platform |
|-----------|---------|--------------|----------|
| `shaders/` | Base GLSL tests | Default + Optimized | Cross-platform |
| `shaders-no-opt/` | GLSL without optimization | None | Cross-platform |
| `shaders-msl/` | Metal Shading Language | Default + Optimized | macOS/iOS |
| `shaders-msl-no-opt/` | MSL without optimization | None | macOS/iOS |
| `shaders-hlsl/` | DirectX HLSL | Default + Optimized | Windows |
| `shaders-hlsl-no-opt/` | HLSL without optimization | None | Windows |
| `shaders-reflection/` | JSON reflection output | N/A | Cross-platform |
| `shaders-ue4/` | Unreal Engine 4 specific | Default + Optimized | Game engines |

### Reference File Organization

```mermaid
graph LR
    subgraph "Reference Structure"
        A["reference/<br/>Base References"]
        B["reference/opt/<br/>Optimized Output"]
        C["reference/no-opt/<br/>Unoptimized Output"]
        D["reference/shaders-msl/<br/>Metal References"]
        E["reference/shaders-hlsl/<br/>HLSL References"]
        F["reference/vulkan/<br/>Vulkan-Specific"]
        G["reference/desktop-only/<br/>Desktop Features"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
```

**Sources:** [test_shaders.sh:18-31](), [README.md:531-548]()

## Test Execution Pipeline

The test execution follows a multi-stage pipeline that builds dependencies, configures the environment, and runs comprehensive validation across all supported configurations.

### Dependency Management

```mermaid
graph TB
    subgraph "External Dependencies"
        A["checkout_glslang_spirv_tools.sh<br/>Fixed Revision Checkout"]
        B["glslang<br/>GLSL to SPIR-V Compiler"]
        C["SPIRV-Tools<br/>SPIR-V Optimization"]
        D["build_glslang_spirv_tools.sh<br/>Dependency Builder"]
    end
    
    subgraph "Environment Setup"
        E["PATH Configuration<br/>./external/glslang-build/output/bin"]
        F["Tool Detection<br/>which glslangValidator"]
        G["SPIRV_CROSS_PATH<br/>Binary Location Override"]
    end
    
    A --> B
    A --> C
    A --> D
    D --> E
    E --> F
    F --> G
```

The system uses fixed revisions of external tools to ensure reproducible test results:

- **glslang**: Converts GLSL source to SPIR-V bytecode
- **SPIRV-Tools**: Provides optimization and validation utilities
- **Fixed Revisions**: Defined in `checkout_glslang_spirv_tools.sh` for consistency

**Sources:** [checkout_glslang_spirv_tools.sh:5-7](), [build_glslang_spirv_tools.sh:15-27](), [test_shaders.sh:13-16]()

### Test Runner Configuration

The main test runner `test_shaders.sh` orchestrates multiple test configurations:

```mermaid
graph TB
    subgraph "Test Configurations"
        A["Standard Tests<br/>shaders --spirv-cross"]
        B["Optimized Tests<br/>shaders --opt --spirv-cross"]
        C["No-Opt Tests<br/>shaders-no-opt --spirv-cross"]
        D["MSL Tests<br/>shaders-msl --msl --spirv-cross"]
        E["MSL Optimized<br/>shaders-msl --msl --opt"]
        F["HLSL Tests<br/>shaders-hlsl --hlsl --spirv-cross"]
        G["Reflection Tests<br/>shaders-reflection --reflect"]
        H["UE4 Tests<br/>shaders-ue4 --msl --spirv-cross"]
    end
    
    subgraph "Validation Process"
        I["Shader Compilation<br/>GLSL → SPIR-V → Target"]
        J["Reference Comparison<br/>diff against expected"]
        K["Regression Detection<br/>Unexpected changes"]
        L["CI Integration<br/>GitHub Actions/Travis"]
    end
    
    A --> I
    B --> I
    C --> I
    D --> I
    E --> I
    F --> I
    G --> I
    H --> I
    
    I --> J
    J --> K
    K --> L
```

**Sources:** [test_shaders.sh:18-30](), [README.md:473-511]()

## Reference Management System

The reference management system maintains known-good output files that serve as the ground truth for validation. These references are versioned alongside the codebase to track legitimate changes versus regressions.

### Reference File Types

```mermaid
graph LR
    subgraph "Reference Categories"
        A["Shader Output<br/>.vert, .frag, .comp"]
        B["MSL Output<br/>.metal files"]
        C["HLSL Output<br/>.hlsl files"]
        D["Reflection Data<br/>.json files"]
        E["Assembly Output<br/>.asm files"]
    end
    
    subgraph "Validation Process"
        F["test_shaders.py<br/>Comparison Engine"]
        G["Diff Detection<br/>Line-by-line comparison"]
        H["Update Mechanism<br/>--update flag"]
        I["Git Integration<br/>Version control"]
    end
    
    A --> F
    B --> F
    C --> F
    D --> F
    E --> F
    
    F --> G
    G --> H
    H --> I
```

### Reference Update Workflow

When legitimate changes occur in the compiler output, references must be updated:

1. **Detection**: `test_shaders.sh` reports mismatches
2. **Validation**: Developer verifies changes are intentional  
3. **Update**: `update_test_shaders.sh` regenerates references
4. **Review**: Updated references included in pull request

**Sources:** [README.md:495-504](), [update_test_shaders.sh:1-6]()

## Platform-Specific Testing

The testing infrastructure accommodates platform-specific features and limitations through targeted test categories and conditional execution.

### Cross-Platform Considerations

```mermaid
graph TB
    subgraph "Desktop Platforms"
        A["Linux<br/>GCC/Clang builds"]
        B["Windows<br/>MSVC/MinGW builds"]
        C["macOS<br/>Xcode builds"]
    end
    
    subgraph "Mobile Platforms"
        D["iOS<br/>Metal backend"]
        E["Android<br/>Vulkan/OpenGL ES"]
        F["tvOS<br/>Metal variant"]
    end
    
    subgraph "Feature Categories"
        G["desktop-only/<br/>Advanced GPU features"]
        H["vulkan/<br/>Vulkan-specific tests"]
        I["legacy/<br/>Older API compatibility"]
    end
    
    A --> G
    B --> G
    C --> D
    D --> F
    E --> H
    
    G --> H
    H --> I
```

### Platform-Specific Test Organization

- **Desktop-only tests**: Advanced features like 64-bit integers, tessellation
- **Vulkan-specific**: Descriptor sets, subgroup operations
- **Legacy compatibility**: Older GLSL versions, ES compatibility
- **Mobile optimizations**: Resource constraints, performance considerations

**Sources:** [README.md:32-54](), [reference/desktop-only/comp/int64.desktop.comp:1-58](), [reference/vulkan/:1]()

## Continuous Integration Pipeline

The CI/CD pipeline ensures comprehensive testing across multiple platforms and configurations before code integration.

### CI Configuration Matrix

```mermaid
graph TB
    subgraph "GitHub Actions"
        A["Linux Builds<br/>GCC/Clang variants"]
        B["Windows Builds<br/>MSVC configurations"]
        C["macOS Builds<br/>Xcode versions"]
    end
    
    subgraph "Test Execution"
        D["CMake Build<br/>cmake --build"]
        E["CTest Integration<br/>ctest execution"]
        F["Manual Test Runner<br/>./test_shaders.sh"]
    end
    
    subgraph "Validation Gates"
        G["Compilation Success<br/>All targets build"]
        H["Test Pass Rate<br/>100% reference match"]
        I["Regression Detection<br/>No unexpected changes"]
        J["License Compliance<br/>REUSE validation"]
    end
    
    A --> D
    B --> D
    C --> D
    
    D --> E
    E --> F
    F --> G
    
    G --> H
    H --> I
    I --> J
```

### Integration Points

- **Pull Request Validation**: All tests must pass before merge
- **Multi-Platform Coverage**: Linux, Windows, macOS, mobile targets
- **Dependency Versioning**: Fixed external tool revisions
- **Performance Regression**: Optional Mali Offline Compiler cycle counting

**Sources:** [README.md:507-511](), [README.md:550-554](), [.github/workflows/:1]()

## Test Categories and Coverage

The test suite covers a comprehensive range of shader features and compilation scenarios to ensure robust cross-platform compatibility.

### Shader Stage Coverage

| Stage | Directory Examples | Coverage |
|-------|-------------------|----------|
| Vertex | `shaders/vert/` | Position transform, attributes |
| Fragment | `shaders/frag/` | Texture sampling, blending |
| Compute | `shaders/comp/` | Work groups, shared memory |
| Tessellation | `shaders/tesc/`, `shaders/tese/` | Control/evaluation shaders |
| Geometry | `shaders/geom/` | Primitive generation |

### Feature-Specific Testing

```mermaid
graph LR
    subgraph "Core Features"
        A["Basic Shader Types<br/>vert, frag, comp"]
        B["Control Flow<br/>loops, conditions"]
        C["Data Structures<br/>arrays, structs"]
    end
    
    subgraph "Advanced Features"
        D["Subgroup Operations<br/>ballot, shuffle"]
        E["Atomic Operations<br/>shared memory"]
        F["Image Operations<br/>texture sampling"]
    end
    
    subgraph "Platform Features"
        G["Metal-Specific<br/>argument buffers"]
        H["HLSL-Specific<br/>semantics mapping"]
        I["Vulkan Extensions<br/>descriptor indexing"]
    end
    
    A --> D
    B --> E
    C --> F
    
    D --> G
    E --> H
    F --> I
```

**Sources:** [reference/shaders/comp/cfg.comp:1-82](), [reference/shaders/tesc/water_tess.tesc:1-117](), [reference/shaders-msl/comp/composite-construct.comp:1-76]()

## Performance and Optimization Testing

The testing infrastructure validates both correctness and performance characteristics through optimization-aware test categories.

### Optimization Test Matrix

```mermaid
graph TB
    subgraph "Optimization Levels"
        A["No Optimization<br/>--no-opt flag"]
        B["Standard Optimization<br/>Default SPIRV-Tools"]
        C["Aggressive Optimization<br/>--opt flag"]
    end
    
    subgraph "Performance Metrics"
        D["Mali Cycle Counts<br/>--malisc flag"]
        E["Instruction Count<br/>Generated code size"]
        F["Register Usage<br/>Target-specific metrics"]
    end
    
    subgraph "Validation Categories"
        G["Functional Correctness<br/>Output equivalence"]
        H["Performance Regression<br/>Cycle count comparison"]
        I["Code Quality<br/>Readability metrics"]
    end
    
    A --> G
    B --> G
    C --> G
    
    G --> H
    H --> I
    
    B --> D
    C --> D
    D --> E
    E --> F
```

### Optimization-Specific Directories

- **Standard tests**: Both optimized and unoptimized variants
- **No-opt specific**: Tests that require unoptimized output
- **Optimization validation**: Ensures correctness across optimization levels
- **Performance tracking**: Optional cycle counting for regression detection

**Sources:** [README.md:550-554](), [test_shaders.sh:19-22](), [reference/opt/:1]()

---

