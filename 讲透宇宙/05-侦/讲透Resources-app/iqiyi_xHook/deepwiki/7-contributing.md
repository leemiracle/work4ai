<!-- source: DeepWiki mcp.deepwiki.com · repo iqiyi/xHook · page 7 Contributing · fetched 2026-11-16 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [xhookwrapper/build.gradle](xhookwrapper/build.gradle)
- [xhookwrapper/gradle/wrapper/gradle-wrapper.properties](xhookwrapper/gradle/wrapper/gradle-wrapper.properties)

</details>



This page provides comprehensive guidelines for contributing to the xHook project. It outlines the development workflow, coding standards, and procedures for submitting issues and pull requests. For information about building and integrating xHook into your projects, see [Build and Integration](#6).

## Development Workflow

The xHook project follows a specific branch management strategy to maintain code quality and stability.

```mermaid
flowchart TB
    subgraph "Branch Management"
        dev["dev branch<br>(development)"] 
        master["master branch<br>(release)"]
        pr["Pull Requests"]
        tests["Internal Tests"]
        releases["Releases/Tags"]
    end

    pr --> |"Submit PRs to"| dev
    dev --> |"Internal testing"| tests
    tests --> |"Pass"| master
    master --> |"Tagged for"| releases

    style dev fill:white,stroke:black
    style master fill:white,stroke:black
    style pr fill:white,stroke:black
    style tests fill:white,stroke:black
    style releases fill:white,stroke:black
```

The xHook project maintains two main branches:

1. **master branch**: The latest (pre-)release branch used for tags
2. **dev branch**: The stable development branch where all contributions should be submitted

All pull requests should be submitted to the `dev` branch. After internal testing at iQIYI, changes from the `dev` branch are merged into the `master` branch for release.

Sources: [CONTRIBUTING.md:12-27]()

## Reporting Issues

When reporting issues with xHook, follow these guidelines to help maintainers understand and address your concerns efficiently:

1. **Search First**: Check existing issues before creating a new one to avoid duplicates
2. **Clear Description**: Provide a clear, detailed description of the issue
3. **Reproduction Steps**: Include specific instructions to reproduce the problem
4. **Environment Details**: Specify your Android version, device model, and xHook version

Sources: [CONTRIBUTING.md:5-11]()

## Pull Request Process

```mermaid
flowchart LR
    fork["Fork Repository"]
    branch["Create Branch from master"]
    code["Make Code Changes"]
    test["Test Changes"]
    squash["Squash Commits"]
    copyright["Add Copyright Notice"]
    submit["Submit PR to dev branch"]

    fork --> branch
    branch --> code
    code --> test
    test --> copyright
    copyright --> squash
    squash --> submit

    style fork fill:white,stroke:black
    style branch fill:white,stroke:black
    style code fill:white,stroke:black
    style test fill:white,stroke:black
    style squash fill:white,stroke:black
    style copyright fill:white,stroke:black
    style submit fill:white,stroke:black
```

When submitting a pull request to xHook, please ensure the following:

1. **Fork and Branch**: Fork the repository and create your branch from `master`
2. **Copyright Notice**: Add the copyright notice to the top of any new files you've added
3. **Test Your Code**: Thoroughly test your changes to ensure they work as expected
4. **Commit Organization**: Squash all your commits into one meaningful commit with a clear message
5. **Target Branch**: Submit your pull request to the `dev` branch, not `master`

Sources: [CONTRIBUTING.md:29-37]()

## Code Style Guidelines

The xHook project maintains specific code style conventions to ensure consistency across the codebase:

| Aspect | Convention |
|--------|------------|
| Indentation | 4 spaces (no tabs) |
| Naming | Follow existing C code style conventions |
| Line length | Keep reasonable line length for readability |
| Comments | Add comments for complex logic |
| File structure | Maintain consistency with existing files |

Contributors should adhere to these guidelines and follow the C code style already in place throughout the codebase.

Sources: [CONTRIBUTING.md:39-43]()

## Project Structure and Components

Understanding the project's architecture is essential for effective contributions. The following diagram illustrates the main components of xHook that you might work with:

```mermaid
classDiagram
    class xh_core {
        +xh_core_register()
        +xh_core_ignore()
        +xh_core_refresh()
        +xh_core_clear()
        +xh_core_enable_debug()
        +xh_core_enable_sigsegv_protection()
    }
    
    class xh_elf {
        +xh_elf_init()
        +xh_elf_hook()
        +xh_elf_check_elfheader()
    }
    
    class xh_util {
        +xh_util_get_mem_protect()
        +xh_util_set_addr_protect()
        +xh_util_flush_instruction_cache()
    }
    
    class xh_log {
        +XH_LOG_DEBUG()
        +XH_LOG_INFO()
        +XH_LOG_WARN()
        +XH_LOG_ERROR()
    }
    
    class NativeHandler {
        +native int refresh(boolean)
        +native void clear()
        +native void enableDebug(boolean)
        +native void enableSigSegvProtection(boolean)
    }
    
    class XHookJava {
        -boolean inited
        +static getInstance()
        +boolean init(Context)
        +void refresh(boolean)
        +void clear()
        +void enableDebug(boolean)
        +void enableSigSegvProtection(boolean)
    }
    
    xh_core --> xh_elf : uses
    xh_core --> xh_util : uses
    xh_core --> xh_log : uses
    xh_elf --> xh_util : uses
    xh_elf --> xh_log : uses
    xh_util --> xh_log : uses
    NativeHandler --> xh_core : calls
    XHookJava --> NativeHandler : uses
```

When contributing to xHook, you may need to work with one or more of these components:

- **xh_core**: Core implementation of hook management
- **xh_elf**: ELF file parsing and manipulation
- **xh_util**: Memory protection and cache management utilities
- **xh_log**: Logging system
- **NativeHandler**: JNI bridge between Java and native code
- **XHookJava**: Java API wrapper

Understanding these relationships helps when making changes or fixing bugs in specific components.

## Build Configuration and Environment Setup

The project uses Gradle as its build system:

```mermaid
flowchart TB
    subgraph "Build Environment"
        android["Android Gradle Plugin<br>3.3.2"]
        gradle["Gradle<br>4.10.1"]
        repos["Repositories<br>Google & JCenter"]
        build["Build Process"]
    end

    gradle --> build
    android --> build
    repos --> build

    style android fill:white,stroke:black
    style gradle fill:white,stroke:black
    style repos fill:white,stroke:black
    style build fill:white,stroke:black
```

To set up your development environment:

1. Use Gradle 4.10.1 (as specified in the gradle wrapper configuration)
2. The project relies on the Android Gradle Plugin 3.3.2
3. Dependencies are sourced from Google and JCenter repositories

Sources: [xhookwrapper/build.gradle:1-27](), [xhookwrapper/gradle/wrapper/gradle-wrapper.properties:1-7]()

## License

By contributing to xHook, you agree that your contributions will be licensed under its MIT License. Ensure that any new files you add include the appropriate copyright notice at the top.

Sources: [CONTRIBUTING.md:45-47]()

## Additional Resources

For more detailed information about the components you might be working with, refer to:

- [Core Concepts](#2) - For understanding the technical fundamentals
- [System Architecture](#3) - For details on how components interact
- [API Documentation](#4) - For reference when modifying or extending the API

Remember that contributing to xHook not only helps improve the library itself but also benefits the broader community of developers working on Android native code instrumentation and hooking.

---

