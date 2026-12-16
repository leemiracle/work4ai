<!-- source: DeepWiki mcp.deepwiki.com · repo GrammaTech/gtirb · page 6 Development and Contributing · fetched 2026-11-16 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [AuxData.md](AuxData.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [include/gtirb/AuxDataSchema.hpp](include/gtirb/AuxDataSchema.hpp)
- [include/gtirb/version.h.in](include/gtirb/version.h.in)
- [java/com/grammatech/gtirb/AuxDataSchemas.java](java/com/grammatech/gtirb/AuxDataSchemas.java)
- [java/com/grammatech/gtirb/auxdatacodec/ListCodec.java](java/com/grammatech/gtirb/auxdatacodec/ListCodec.java)
- [java/com/grammatech/gtirb/auxdatacodec/MapCodec.java](java/com/grammatech/gtirb/auxdatacodec/MapCodec.java)
- [java/com/grammatech/gtirb/auxdatacodec/SetCodec.java](java/com/grammatech/gtirb/auxdatacodec/SetCodec.java)
- [version.txt](version.txt)

</details>



This document covers guidelines, workflows, and technical requirements for contributing to the GTIRB project. It focuses on development processes, code standards, testing requirements, and version management procedures that ensure code quality and compatibility across the multi-language GTIRB ecosystem.

For information about the overall build system architecture and CI/CD pipeline, see [Build System and CI/CD](#4). For details about individual language APIs and their specific patterns, see [Language APIs](#3).

## Contributing Workflow

The GTIRB project follows a structured contribution process that integrates with automated validation and testing systems.

### Contribution Process Flow

```mermaid
graph TD
    Dev["Developer"]
    CLA["CLA Signed"]
    Fork["Fork Repository"]
    PreCommit["pre-commit Hooks"]
    LocalTest["Local Testing"]
    PR["Pull Request"]
    CI["CI/CD Pipeline"]
    CodeReview["Code Review"]
    Merge["Merge to Main"]

    Dev --> CLA
    CLA --> Fork
    Fork --> PreCommit
    PreCommit --> LocalTest
    LocalTest --> PR
    PR --> CI
    CI --> CodeReview
    CodeReview --> Merge

    PreCommit --> ClangFormat["clang-format"]
    PreCommit --> CMakeFormat["cmake-format"]
    PreCommit --> Black["Black (Python)"]
    PreCommit --> Flake8["flake8 (PEP8)"]

    CI --> BuildImages["build-images"]
    CI --> Prebuild["prebuild"]
    CI --> Build["build"]
    CI --> TestSetup["test-setup"]
    CI --> TestPackages["test-packages"]
```

**Contributor License Agreement**: All contributors must complete the GrammaTech CLA located at [GrammaTech-CLA-GTIRB.pdf](). The completed form should be emailed to `CLA@GrammaTech.com`. Contributors retain copyright but grant GrammaTech unlimited license to their work.

**Pre-commit Integration**: The project uses `pre-commit` for automated code formatting and validation. Install with `pip3 install pre-commit` and run `pre-commit install` in the repository root to enable automatic formatting on each commit.

Sources: [CONTRIBUTING.md:1-71](), [.ci/gitlab-ci.yml]()

## Code Requirements by Language

### C++ Code Standards

The C++ codebase follows strict formatting and design guidelines enforced through automated tooling.

#### Naming Conventions and Style
- **Types**: `UpperCamelCase` for classes, structs, enums
- **Variables/Members**: `UpperCamelCase` 
- **Functions/Methods**: `lowerCamelCase`
- **Enum Members**: `UpperCamelCase`
- **Formatting**: All code formatted with `clang-format` using [.clang-format]() configuration

#### Thread Safety Requirements
- No static variables or globals
- Free functions must not maintain state
- Careful iterator usage to prevent invalidation
- Const-correctness throughout

#### Performance Considerations
- Minimize includes in headers, especially [CFG.hpp]() and [ByteInterval.hpp]() which are expensive
- Forward declare when possible instead of including protobuf headers
- Push boost includes to `.cpp` files when feasible

Sources: [CONTRIBUTING.md:72-141]()

### Python Code Standards

Python code must comply with PEP8 and use automated formatting tools.

#### Formatting and Style Requirements
- **PEP8 Compliance**: Enforced via `flake8`
- **Formatting**: `Black` with 79-character line length
- **Naming**: `UpperCamelCase` for types, `UPPER_CASE` for constants, `snake_case` for other identifiers
- **Compatibility**: Support all Python 3 versions

#### Testing Framework
- Built-in `unittest` framework
- Unit tests limited to 0.5 seconds maximum execution time
- Test files follow standard Python testing patterns

Sources: [CONTRIBUTING.md:171-198]()

### Java and Common Lisp Standards

Both Java and Common Lisp APIs follow their respective language conventions while maintaining compatibility with the GTIRB serialization system through Protocol Buffers integration.

Sources: [java/com/grammatech/gtirb/AuxDataSchemas.java:1-403](), [include/gtirb/AuxDataSchema.hpp:1-161]()

## Testing Architecture

The GTIRB testing system spans multiple languages and platforms with comprehensive validation requirements.

### Multi-Language Testing Pipeline

```mermaid
graph TB
    TestPhase["test-setup Phase"]
    CppTests["C++ Tests (Google Test)"]
    PythonTests["Python Tests (unittest)"]
    JavaTests["Java Tests (JUnit5)"]
    LispTests["Common Lisp Tests"]

    TestPhase --> CppTests
    TestPhase --> PythonTests  
    TestPhase --> JavaTests
    TestPhase --> LispTests

    CppTests --> UnitTests["Unit Tests"]
    CppTests --> SystemTests["System Tests"]
    CppTests --> IntegrationTests["Integration Tests"]

    UnitTests --> GccLinux["GCC/Linux"]
    UnitTests --> ClangLinux["Clang/Linux"]
    UnitTests --> VSWindows["Visual Studio/Windows"]

    PythonTests --> UnittestFramework["unittest Module"]
    JavaTests --> JUnit5["JUnit5 Framework"]

    TestValidation["make check Validation"]
    TestPhase --> TestValidation
```

#### Test Requirements
- **All code must be tested**: Untested code should be removed
- **Performance limits**: No unit test exceeds 0.5 seconds
- **Cross-platform validation**: C++ tested on Linux (GCC/Clang) and Windows (Visual Studio)
- **Test naming**: Prefixed with test type (`Unit_`, `System_`, `Integration_`)

Sources: [CONTRIBUTING.md:15-17](), [CONTRIBUTING.md:142-150](), [CONTRIBUTING.md:192-198]()

## Version Management System

GTIRB uses a dual-version system tracking both API versions and Protocol Buffer schema versions.

### Version Management Architecture

```mermaid
graph LR
    VersionTxt["version.txt"]
    ApiVersion["API Version (X.Y.Z)"]
    ProtoVersion["Protobuf Version"]
    
    VersionTxt --> ApiVersion
    VersionTxt --> ProtoVersion
    
    ApiVersion --> MajorChanges["X: Major Updates"]
    ApiVersion --> BackwardIncompat["Y: Breaking Changes"]  
    ApiVersion --> NewFeatures["Z: New Features"]
    
    ProtoVersion --> ProtoSchema["proto/ Schema Changes"]
    ProtoVersion --> Serialization["Serialized Format Changes"]
    
    ApiVersion --> VersionHeader["include/gtirb/version.h.in"]
    ApiVersion --> ChangelogMd["CHANGELOG.md"]
    
    ProtoSchema --> CrossLangCompat["Cross-Language Compatibility"]
```

#### Versioning Strategy
- **API Versioning**: Modified semantic versioning offset by one due to rapid development
  - `X`: Major updates (rarely incremented)  
  - `Y`: Backwards-incompatible changes
  - `Z`: New feature additions
- **Protobuf Versioning**: Independent versioning for serialization format compatibility
  - Incremented for any protobuf schema changes
  - Ensures cross-language serialization compatibility

#### Current Version Status
- **API Version**: `2.3.1` ([version.txt:1-3]())
- **Protobuf Version**: `4` ([version.txt:4]())

Sources: [CONTRIBUTING.md:25-39](), [version.txt:1-5](), [include/gtirb/version.h.in:1-49]()

## AuxData Schema Development

Contributing new AuxData schemas requires following established patterns for cross-language compatibility.

### Schema Definition Pattern

```mermaid
graph TB
    Schema["AuxData Schema Definition"]
    CppSchema["C++ Schema (AuxDataSchema.hpp)"]
    JavaSchema["Java Schema (AuxDataSchemas.java)"]
    PythonCodec["Python Codec"]
    LispSupport["Common Lisp Support"]
    
    Schema --> CppSchema
    Schema --> JavaSchema
    Schema --> PythonCodec
    Schema --> LispSupport
    
    CppSchema --> SanctionedCpp["Sanctioned Schemas"]
    CppSchema --> ProvisionalCpp["Provisional Schemas"]
    
    JavaSchema --> CodecChain["Codec Chain"]
    CodecChain --> MapCodec["MapCodec"]
    CodecChain --> ListCodec["ListCodec"]
    CodecChain --> SetCodec["SetCodec"]
    
    Registration["Schema Registration"]
    CppSchema --> Registration
    Registration --> AuxDataContainer["AuxDataContainer::registerAuxDataType"]
```

#### Schema Development Process
1. **Define in C++**: Add schema class to [include/gtirb/AuxDataSchema.hpp]()
2. **Implement Java codec**: Create corresponding entry in [java/com/grammatech/gtirb/AuxDataSchemas.java]()
3. **Add Python support**: Implement codec in Python serialization system
4. **Register schema**: Call `AuxDataContainer::registerAuxDataType<T>()` before use
5. **Documentation**: Update [AuxData.md]() with schema definition

#### Sanctioned vs Provisional Schemas
- **Sanctioned**: Stable schemas in `gtirb::schema` namespace, unlikely to change
- **Provisional**: Experimental schemas in `gtirb::provisional_schema`, may be promoted or deprecated

Sources: [include/gtirb/AuxDataSchema.hpp:32-158](), [java/com/grammatech/gtirb/AuxDataSchemas.java:28-402](), [AuxData.md:88-523]()

## Build System Integration

The development process integrates with the CMake build system and multi-stage CI/CD pipeline for comprehensive validation.

### Development Build Validation

```mermaid
graph TD
    DevChanges["Code Changes"]
    LocalBuild["Local CMake Build"]
    MakeCheck["make check"]
    PreCommit["pre-commit run"]
    
    DevChanges --> LocalBuild
    LocalBuild --> MakeCheck
    MakeCheck --> PreCommit
    
    LocalBuild --> CppBuild["C++ API Build"]
    LocalBuild --> PythonBuild["Python API Build"]
    LocalBuild --> JavaBuild["Java API Build"]
    LocalBuild --> LispBuild["Common Lisp Build"]
    
    MakeCheck --> AllTestsPass["All Tests Must Pass"]
    PreCommit --> FormatValidation["Format Validation"]
    
    CITrigger["CI/CD Pipeline"]
    PreCommit --> CITrigger
    
    CITrigger --> BuildImages["Docker Image Creation"]
    CITrigger --> MultiPlatform["Multi-Platform Testing"]
    CITrigger --> PackageGeneration["Package Generation"]
```

#### Local Development Requirements
- **Build validation**: `make check` must pass before submitting changes
- **CMake integration**: All APIs configured through unified CMake system  
- **Format compliance**: `pre-commit` hooks enforce formatting standards
- **Cross-platform testing**: Changes validated on multiple OS/compiler combinations

Sources: [CONTRIBUTING.md:15-17](), [.ci/gitlab-ci.yml]()

---

