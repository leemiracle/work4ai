<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/Detours · page 7 Contributing · fetched 2026-11-16 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report.md](.github/ISSUE_TEMPLATE/bug-report.md)
- [.github/ISSUE_TEMPLATE/question.md](.github/ISSUE_TEMPLATE/question.md)
- [.github/PULL_REQUEST_TEMPLATE/pull_request_template.md](.github/PULL_REQUEST_TEMPLATE/pull_request_template.md)
- [README.md](README.md)
- [samples/syelog/syelog.cpp](samples/syelog/syelog.cpp)
- [samples/tryman/tstman.cpp](samples/tryman/tstman.cpp)

</details>



This document outlines how to contribute to the Microsoft Detours project. Whether you're interested in reporting bugs, improving documentation, or contributing code, this guide will help you understand the process and best practices for effectively participating in the project.

Sources: [README.md:18-36]()

## Ways to Contribute

There are several ways you can contribute to the Microsoft Detours project:

1. **Answer questions**: Help other users by answering questions in the [GitHub Issues](https://github.com/microsoft/detours/issues) or [Discussions](https://github.com/microsoft/detours/discussions) sections.

2. **Improve documentation**: Enhance the Wiki with better explanations, examples, or clarifications.

3. **Submit bugs**: Report bugs and help verify fixes as they are implemented.

4. **Review code**: Provide feedback on pending pull requests.

5. **Contribute code**: Implement new features or fix existing issues.

```mermaid
flowchart TD
    subgraph "Contribution Areas"
        A["Potential Contributor"] --> B["Answer Questions"]
        A --> C["Improve Documentation"]
        A --> D["Submit Bugs"]
        A --> E["Review Code"]
        A --> F["Contribute Code"]
    end
    
    subgraph "Project Components"
        G["Core API\n(detours.h/detours.cpp)"]
        H["Disassembly Engine\n(disasm*.cpp)"]
        I["Module Management\n(modules.cpp)"]
        J["Process Creation\n(creatwth.cpp)"]
        K["Import Tables\n(uimports.cpp)"]
        L["Samples\n(samples/*)"]
        M["Build System\n(*.mak)"]
    end
    
    B -.-> N["GitHub Issues/Discussions"]
    C -.-> O["Wiki Pages"]
    D -.-> P["Bug Tracker"]
    E -.-> Q["Pull Requests"]
    F -.-> Q
    
    P -.-> G
    P -.-> H
    P -.-> I
    P -.-> J
    P -.-> K
    P -.-> L
    P -.-> M
    
    Q -.-> G
    Q -.-> H
    Q -.-> I
    Q -.-> J
    Q -.-> K
    Q -.-> L
    Q -.-> M
```

Sources: [README.md:18-27]()

## Contributing Process

The general process for contributing to the Detours project follows these steps:

```mermaid
flowchart TD
    A["Identify Issue/Feature"] --> B["Check Documentation\n(Wiki/FAQ)"]
    B --> C["Create GitHub Issue"]
    C --> D["Discuss with Maintainers"]
    D --> E["Fork Repository"]
    E --> F["Implement Solution"]
    F --> G["Test Across Platforms\n(x86, x64, ARM, ARM64)"]
    G --> H["Submit Pull Request"]
    H --> I["CLA Verification"]
    I --> J["Code Review"]
    J --> K{"Changes Required?"}
    K -- "Yes" --> F
    K -- "No" --> L["PR Merged"]
```

Sources: [README.md:18-36](), [.github/PULL_REQUEST_TEMPLATE/pull_request_template.md:1-13]()

## Reporting Issues

When reporting issues with Detours, it's important to provide clear, concise information that helps maintainers understand and reproduce the problem.

### Bug Report Guidelines

1. **Check existing issues**: Before reporting, search existing issues to avoid duplicates.

2. **Include a minimal test case**: Create a small, self-contained test program that demonstrates the issue.

3. **Provide compilation commands**: Include the exact commands used to compile your test case.

4. **Specify Detours version**: Indicate which version of Detours you're using.

5. **Describe expected behavior**: Clearly state what you expected to happen versus what actually happened.

Example bug report format:

```
Description:
[Clear description of the issue]

Test Case:
[Minimal code demonstrating the problem]

Compilation:
[Command used to compile the test]

Output:
[Actual output/error messages]

Expected Output:
[What was expected to happen]

Detours Version: 4.0.1
```

Sources: [.github/ISSUE_TEMPLATE/bug-report.md:1-73]()

### Questions and Discussions

For general questions about using Detours:

1. First check the [Wiki](https://github.com/microsoft/Detours/wiki) and [FAQ](https://github.com/microsoft/Detours/wiki/FAQ).

2. Use [GitHub Discussions](https://github.com/microsoft/Detours/discussions) rather than filing an issue for questions.

Sources: [.github/ISSUE_TEMPLATE/question.md:1-18]()

## Pull Request Guidelines

When submitting code changes to Detours, follow these guidelines to ensure your contribution can be efficiently reviewed and merged:

### Before Submitting

1. **Maintain API Compatibility**: Ensure your changes don't break existing APIs by changing return types, function parameters, or renaming functions.

2. **Test Thoroughly**: All changes must be tested across supported platforms and architectures.

3. **Original Work**: Your contributions should be written from scratch. If derived from other projects, you must disclose this.

### Technical Implementation Guidelines

When implementing your changes, consider these technical aspects of the Detours codebase:

1. **Preserve cross-platform support**: Detours supports multiple Windows architectures (x86, x64, ARM, ARM64, IA64).

2. **Maintain build system compatibility**: Changes should build with the existing makefiles.

3. **Consider backward compatibility**: Detours is used in many production environments, so backward compatibility is critical.

```mermaid
flowchart LR
    subgraph "Pull Request Workflow"
        A["Fork Repository"] --> B["Create Branch"]
        B --> C["Make Changes"]
        C --> D["Test Changes"]
        D --> E["Submit PR"]
        E --> F["Address Feedback"]
        F --> G["PR Merged"]
    end
    
    subgraph "Testing Requirements"
        H["Test on x86"]
        I["Test on x64"]
        J["Test on ARM/ARM64\n(if applicable)"]
        K["Verify Sample Applications"]
    end
    
    D --- H
    D --- I
    D --- J
    D --- K
```

Sources: [.github/PULL_REQUEST_TEMPLATE/pull_request_template.md:1-13]()

## Contributor License Agreement

Most contributions to the Detours project require signing a Contributor License Agreement (CLA) declaring that you have the right to, and actually do, grant Microsoft the rights to use your contribution.

### CLA Process

1. When you submit a pull request, a CLA bot will automatically determine whether you need to provide a CLA.

2. The bot will decorate the PR appropriately (e.g., with a status check or comment) with instructions.

3. Follow the instructions provided by the bot to complete the CLA process.

4. You only need to complete the CLA once for all Microsoft open-source projects.

Sources: [README.md:28-34]()

## Code of Conduct

The Detours project has adopted the [Microsoft Open Source Code of Conduct](https://opensource.microsoft.com/codeofconduct/). By participating in this project, you agree to abide by its terms.

Sources: [README.md:36]()

## Detours Codebase Organization

Understanding the structure of the Detours codebase will help you contribute more effectively. The codebase is organized into several key components:

```mermaid
graph TD
    subgraph "Core Components"
        A["detours.h"] --- B["detours.cpp"]
        B --- C["disasm.cpp"]
        C --- C1["disolx86.cpp"]
        C --- C2["disolx64.cpp"]
        C --- C3["disolarm.cpp"]
        C --- C4["disolarm64.cpp"]
        C --- C5["disolia64.cpp"]
        B --- D["modules.cpp"]
        B --- E["creatwth.cpp"]
        B --- F["uimports.cpp"]
    end
    
    subgraph "Build System"
        G["Makefiles"]
        G1["system.mak"]
        G2["common.mak"]
        G --- G1
        G --- G2
    end
    
    subgraph "Samples and Tests"
        H["Sample Applications"]
        I["Test Suite"]
    end
    
    A -.-> H
    B -.-> I
```

When contributing code, focus on the specific component you're modifying, and ensure that your changes are consistent with the architectural patterns used throughout that component.

Sources: System Architecture Overview diagrams

## Common Contribution Scenarios

Here are some common scenarios for contributing to Detours:

### Documentation Improvements

1. Identify unclear or missing documentation in the Wiki
2. Create a pull request with improved documentation
3. Ensure explanations are technically accurate and easy to understand

### Bug Fixes

1. Create a minimal test case that reproduces the issue
2. Locate the relevant component in the codebase
3. Implement a fix that addresses the root cause
4. Test the fix across all supported platforms
5. Submit a pull request with the fix

### New Features

1. Discuss the proposed feature in a GitHub issue first
2. Get feedback from maintainers on the design
3. Implement the feature with consideration for compatibility
4. Add appropriate tests and documentation
5. Submit a pull request

Sources: [README.md:18-36](), System Architecture Overview diagrams

## Getting Help

If you have questions about contributing to Detours:

1. Check the [Detours Wiki](https://github.com/microsoft/Detours/wiki)
2. Ask in [GitHub Discussions](https://github.com/microsoft/Detours/discussions)
3. Reach out via the appropriate channels listed in the README

You can also subscribe to the detours-announce mailing list for important announcements about the project by sending an email to listserv@lists.research.microsoft.com with a message body containing only the text `SUBSCRIBE DETOURS-ANNOUNCE`.

Sources: [README.md:42-49]()

---

