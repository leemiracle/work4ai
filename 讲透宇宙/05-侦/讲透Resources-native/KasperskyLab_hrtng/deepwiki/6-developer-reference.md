<!-- source: DeepWiki mcp.deepwiki.com · repo KasperskyLab/hrtng · page 6 Developer Reference · fetched 2026-11-16 -->

# Developer Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [src/helpers.h](src/helpers.h)

</details>



This page provides technical documentation for developers interested in extending, modifying, or understanding the internal workings of the HRTNG plugin. It covers the utility functions, compatibility layer, and development patterns used throughout the codebase.

For information about specific features like Microcode Signatures (MSIG), see [Microcode Signatures (MSIG)](#3.3), or for deobfuscation techniques, see [Deobfuscation Techniques](#4).

## Utility Functions and Helpers

HRTNG provides a rich set of utility functions and helper macros for common operations throughout the plugin. These are primarily defined in [src/helpers.h]() and implemented in [src/helpers.cpp](). They cover areas such as name manipulation, type handling, UI interaction, and decompiler integration.

For details, see [Utility Functions and Helpers](#6.1).

## IDA SDK Compatibility Layer

HRTNG maintains compatibility across multiple IDA SDK versions (from 7.3 to 9.4) through a comprehensive compatibility layer. This allows the plugin to work seamlessly across different IDA Pro versions while maintaining a consistent codebase. The compatibility layer uses conditional compilation (`#if IDA_SDK_VERSION < ...`) to adapt to API changes, type definition changes, and listener macro variations.

```mermaid
flowchart TD
    subgraph "IDA SDK Compatibility Layer"
        SDK_VERSION_CHECK["`#if IDA_SDK_VERSION < X`"] --> API_SHIMS["API Shims (e.g., `get_func_start_ea` vs `get_func_start`)"]
        SDK_VERSION_CHECK --> TYPE_ADAPTATIONS["Type Adaptations (e.g., `struc_t` vs `tinfo_t`, `udm_t` vs `udt_member_t`)"]
        SDK_VERSION_CHECK --> LISTENER_MACROS["Listener Macros (`MY_DECLARE_LISTENER`, `HOOK_CB`)"]
        SDK_VERSION_CHECK --> UI_CONSTANTS["UI Widget Constants (e.g., `BWN_TICSR`)"]
    end
    
    subgraph "HRTNG Core"
        HRTNG_CODE["HRTNG Plugin Code"]
    end
    
    HRTNG_CODE --> SDK_VERSION_CHECK
    API_SHIMS --> IDA_API["IDA Pro API"]
    TYPE_ADAPTATIONS --> IDA_API
    LISTENER_MACROS --> IDA_API
    UI_CONSTANTS --> IDA_API
```
Title: "IDA SDK Compatibility Layer Overview"
Sources: [src/helpers.h:25-142]()

The compatibility layer addresses:
*   **Function API changes**: For example, `get_func_cmt_ea` and `decompile_func_94` provide a unified interface for function-related operations across different SDK versions [src/helpers.h:53-70]().
*   **Type system evolution**: Adapting to changes like `struc_t` vs `tinfo_t` and `udt_member_t` vs `udm_t` [src/helpers.h:104-110](), [src/helpers.h:112-120]().
*   **Listener and action macros**: Providing consistent ways to declare and hook event listeners and actions [src/helpers.h:82-92]().
*   **UI widget constants**: Mapping older UI widget identifiers to newer ones [src/helpers.h:72-80](), [src/helpers.h:109]().

For details, see [IDA SDK Compatibility Layer](#6.2).

## Contributing to HRTNG

Contributions to HRTNG are welcome and encouraged. This section outlines the guidelines for submitting bug reports, feature requests, and code contributions, as well as information on licensing and the release process.

```mermaid
graph TD
    A[Contributor] --> B{Issue/Feature Request?};
    B -- "Yes, Bug" --> C[Submit Bug Report];
    B -- "Yes, Feature" --> D[Submit Feature Request];
    B -- "No, Code" --> E[Develop Code];
    C --> F[Use .github/ISSUE_TEMPLATE/bug_report.md];
    D --> G[Use .github/ISSUE_TEMPLATE/feature_request.md];
    E --> H[Follow Coding Standards];
    E --> I[Adhere to GPL-3.0 License];
    H --> J[Submit Pull Request];
    I --> J;
    J --> K[Code Review];
    K --> L[Merge to Main];
    L --> M[Release Process];
```
Title: "HRTNG Contribution Workflow"
Sources: [.github/ISSUE_TEMPLATE/bug_report.md](), [.github/ISSUE_TEMPLATE/feature_request.md](), [src/helpers.h:1-18]()

Key aspects of contributing include:
*   **Issue Templates**: Use the provided templates for bug reports and feature requests to ensure all necessary information is captured [.github/ISSUE_TEMPLATE/bug_report.md](), [.github/ISSUE_TEMPLATE/feature_request.md]().
*   **Changelog Conventions**: Adhere to established conventions for updating the changelog to maintain a clear history of changes.
*   **Licensing**: All contributions must be compatible with the GNU General Public License v3.0 (GPL-3.0) [src/helpers.h:1-18]().
*   **Release Process**: Understand the steps involved in the release cycle, including testing and packaging.

For details, see [Contributing to HRTNG](#6.3).

---

