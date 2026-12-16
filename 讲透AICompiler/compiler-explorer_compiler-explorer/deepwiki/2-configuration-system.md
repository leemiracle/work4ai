<!-- source: DeepWiki mcp.deepwiki.com · repo compiler-explorer/compiler-explorer · page 2 Configuration System · fetched 2026-11-17 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etc/config/ada.amazon.properties](etc/config/ada.amazon.properties)
- [etc/config/c++.amazon.properties](etc/config/c++.amazon.properties)
- [etc/config/c.amazon.properties](etc/config/c.amazon.properties)
- [etc/config/clean.amazon.properties](etc/config/clean.amazon.properties)
- [etc/config/compiler-explorer.amazon.properties](etc/config/compiler-explorer.amazon.properties)
- [etc/config/compiler-explorer.defaults.properties](etc/config/compiler-explorer.defaults.properties)
- [etc/config/cppx.amazon.properties](etc/config/cppx.amazon.properties)
- [etc/config/d.amazon.properties](etc/config/d.amazon.properties)
- [etc/config/fortran.amazon.properties](etc/config/fortran.amazon.properties)
- [etc/config/gimple.amazon.properties](etc/config/gimple.amazon.properties)
- [etc/config/go.amazon.properties](etc/config/go.amazon.properties)
- [etc/config/haskell.amazon.properties](etc/config/haskell.amazon.properties)
- [etc/config/ispc.amazon.properties](etc/config/ispc.amazon.properties)
- [etc/config/llvm.amazon.properties](etc/config/llvm.amazon.properties)
- [etc/config/modula2.amazon.properties](etc/config/modula2.amazon.properties)
- [etc/config/objc++.amazon.properties](etc/config/objc++.amazon.properties)
- [etc/config/objc.amazon.properties](etc/config/objc.amazon.properties)
- [etc/config/pascal.amazon.properties](etc/config/pascal.amazon.properties)
- [etc/config/rust.amazon.properties](etc/config/rust.amazon.properties)
- [etc/config/swift.amazon.properties](etc/config/swift.amazon.properties)
- [etc/config/zig.amazon.properties](etc/config/zig.amazon.properties)

</details>



The Configuration System in Compiler Explorer is responsible for managing compiler definitions, language settings, and environment configurations through a hierarchical properties system. This system allows for efficient definition and organization of the large number of compilers (over 1,000) and languages (over 50) supported by the platform.

For information about how to add a new compiler configuration, see [Compiler Configurations](#2.1). For environment-specific settings, see [Environment Configurations](#2.2).

## Configuration File Structure and Hierarchy

The configuration files in Compiler Explorer follow a hierarchical inheritance model, allowing for defaults to be overridden by more specific configurations. Files are located in the `etc/config` directory with the following structure:

```mermaid
graph TD
    A["compiler-explorer.defaults.properties"] -->|Base defaults| D[Merged Configuration]
    B["<language>.amazon.properties"] -->|Language settings| D
    C["compiler-explorer.amazon.properties"] -->|Environment overrides| D
```

Sources: [etc/config/compiler-explorer.defaults.properties](), [etc/config/c++.amazon.properties](), [etc/config/compiler-explorer.amazon.properties]()

The configuration load order ensures more specific settings override general ones:

1. **Default Settings** (`compiler-explorer.defaults.properties`) - Global defaults
2. **Language Settings** (e.g., `c++.amazon.properties`) - Language-specific configurations
3. **Environment Settings** (`compiler-explorer.amazon.properties`) - Environment overrides

## Configuration Syntax

Configuration files use a key-value pair syntax with several specialized features:

### Simple Properties
Basic key-value assignments:
```
defaultCompiler=g142
demangler=/opt/compiler-explorer/clang-trunk/bin/llvm-cxxfilt
```

### Group References
Groups are referenced using the `&` prefix:
```
compilers=&gcc86:&icc:&clang:&clangx86trunk
```

### Variable Substitution
Values can reference other configuration variables:
```
ldPath=${exePath}/../lib|${exePath}/../lib64
```

### Hierarchical Properties
Properties can be organized hierarchically using dot notation:
```
group.gcc86.compilers=g121:g122:g123
group.gcc86.groupName=GCC x86-64
```

Sources: [etc/config/c++.amazon.properties:1-10](), [etc/config/compiler-explorer.defaults.properties:39-40]()

## Compiler Definitions

Compilers are defined with properties that specify their executable, version, and capabilities:

```mermaid
graph LR
    A["compiler.g142"] -->|"exe"| B["/opt/compiler-explorer/gcc-14.2.0/bin/g++"]
    A -->|"semver"| C["14.2"]
    A -->|"supportsBinary"| D["true"]
    A -->|"supportsExecute"| E["true"]
    A -->|"demangler"| F["/opt/compiler-explorer/gcc-snapshot/bin/c++filt"]
```

For example, a GCC compiler definition might look like:

```
compiler.g142.exe=/opt/compiler-explorer/gcc-14.2.0/bin/g++
compiler.g142.semver=14.2
```

Sources: [etc/config/c++.amazon.properties:179-181]()

## Compiler Groups

Compilers are organized into logical groups to simplify management and reference:

```mermaid
graph TD
    GCC["group.gcc86"] -->|"compilers"| CompilerList["g141, g142, gsnapshot, etc."]
    GCC -->|"groupName"| Name["GCC x86-64"]
    GCC -->|"baseName"| BaseName["x86-64 gcc"]
    GCC -->|"isSemVer"| SemVer["true"]
    GCC -->|"unwiseOptions"| Unwise["-march=native"]
```

A typical group definition includes:

```
group.gcc86.compilers=g141:g142:gsnapshot
group.gcc86.groupName=GCC x86-64
group.gcc86.instructionSet=amd64
group.gcc86.baseName=x86-64 gcc
group.gcc86.isSemVer=true
```

Groups can also reference other groups using the `&` prefix:

```
group.gccarm.compilers=&gccarm32:&gccarm64
```

Sources: [etc/config/c++.amazon.properties:20-33](), [etc/config/c.amazon.properties:17-28]()

## Core Application Settings

The configuration system defines essential application settings:

### Compilation Settings
```
compileTimeoutMs=20000
maxConcurrentCompiles=2
maxUploadSize=16mb
```

### Cache Configuration
```
cacheConfig=InMemory(25);S3(storage.godbolt.org,cache,us-east-1)
executableCacheConfig=S3(storage.godbolt.org,cache,us-east-1)
compilerCacheConfig=S3(storage.godbolt.org,compiler-info-cache,us-east-1)
```

### Security and Domain Settings
```
cookieDomainRe=godbolt\.org|compiler-explorer\.com|godbo\.lt
cookiePolicyEnabled=true
privacyPolicyEnabled=true
```

Sources: [etc/config/compiler-explorer.amazon.properties:1-15](), [etc/config/compiler-explorer.defaults.properties:1-15]()

## Environment-Specific Configuration

The system supports environment-specific overrides to adapt to different deployment scenarios:

```mermaid
graph TD
    DefaultSettings["Default Settings"] --> MergedConfig[Merged Configuration]
    LanguageSettings["Language Settings"] --> MergedConfig
    EnvironmentSettings["Environment Settings"] --> MergedConfig
    MergedConfig --> App["Application"]
```

For example, AWS-specific settings override defaults:

```
staticUrl=https://static.ce-cdn.net/
sentryEnvironment=prod
sentrySlowRequestMs=30000
```

Sources: [etc/config/compiler-explorer.amazon.properties:30-32]()

## Language-Specific Configuration

Each supported language has its own configuration file that defines:

1. Available compilers and compiler groups
2. Default compiler for the language
3. Language-specific tools (demanglers, objdumpers)
4. Special language options

Example from C++ configuration:
```
compilers=&gcc86:&icc:&clang:&clangx86trunk
defaultCompiler=g142
demangler=/opt/compiler-explorer/clang-trunk/bin/llvm-cxxfilt
objdumper=/opt/compiler-explorer/gcc-14.2.0/bin/objdump
```

Sources: [etc/config/c++.amazon.properties:1-9](), [etc/config/rust.amazon.properties:1-7](), [etc/config/go.amazon.properties:1-4]()

## Extending the Configuration System

### Adding a New Compiler

To add a new compiler:

1. Define the compiler with required properties:
   ```
   compiler.newcompiler.exe=/path/to/compiler
   compiler.newcompiler.semver=1.2.3
   ```

2. Add it to an appropriate group:
   ```
   group.existinggroup.compilers=compiler1:compiler2:newcompiler
   ```

### Adding a New Language

To add a new language:

1. Create a new language properties file (e.g., `newlang.amazon.properties`)
2. Define compilers and groups for the language
3. Specify the default compiler and language-specific settings
4. Integrate with the main system by referencing the new language file

Sources: [etc/config/c++.amazon.properties](), [etc/config/rust.amazon.properties](), [etc/config/fortran.amazon.properties]()

## Property File Techniques

### Compiler Families and Versions

The configuration system makes it easy to organize compiler families and versions:

```
group.clang.compilers=clang30:clang31:...:clang1810:clang1910:clang2010
compiler.clang30.exe=/opt/compiler-explorer/clang+llvm-3.0-x86_64-linux-Ubuntu-11_10/bin/clang++
compiler.clang30.semver=3.0.0
compiler.clang1910.exe=/opt/compiler-explorer/clang-19.1.0/bin/clang++
compiler.clang1910.semver=19.1.0
```

### Conditional Features

Compilers can define specific capabilities and options:
```
compiler.gccgo494.exe=/opt/compiler-explorer/gcc-4.9.4/bin/gccgo
compiler.gccgo494.semver=4.9.4
compiler.gccgo494.supportsBinary=false
compiler.gccgo494.supportsExecute=false
```

This comprehensive configuration system enables Compiler Explorer to manage its extensive collection of compilers and languages in a flexible, maintainable way.

Sources: [etc/config/c++.amazon.properties:279-386](), [etc/config/go.amazon.properties:5-84]()

---

