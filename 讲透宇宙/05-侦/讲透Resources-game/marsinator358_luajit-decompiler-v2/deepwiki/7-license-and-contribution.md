<!-- source: DeepWiki mcp.deepwiki.com · repo marsinator358/luajit-decompiler-v2 · page 7 License and Contribution · fetched 2026-11-16 -->

# License and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document outlines the licensing terms under which the LuaJIT Decompiler v2 is distributed and provides guidance on how to contribute to the project. For information about using the decompiler, see [Usage Guide](#6).

## License Information

The LuaJIT Decompiler v2 is released under the MIT License, which is a permissive open-source license that allows for almost unrestricted use, modification, and distribution of the software.

### License Overview

```mermaid
flowchart TD
    subgraph "MIT License"
        Rights["Rights Granted:
        - Use
        - Copy
        - Modify
        - Merge
        - Publish
        - Distribute
        - Sublicense
        - Sell"]
        
        Conditions["Conditions:
        - License notice must be included
        - Copyright notice must be preserved"]
        
        Disclaimer["Disclaimer:
        - No warranty
        - No liability"]
    end
    
    subgraph "Copyright Holders"
        Main["LuaJIT Decompiler v2
        Copyright (C) 2023 marsinator358"]
        
        LuaJIT["LuaJIT
        Copyright (C) 2005-2023 Mike Pall"]
        
        Lua["Lua
        Copyright (C) 1994-2023 Lua.org, PUC-Rio"]
    end
    
    Main --- Rights
    LuaJIT --- Rights
    Lua --- Rights
```

The MIT License is one of the most permissive open-source licenses available, granting users extensive rights while imposing minimal obligations. The full license text can be found in the LICENSE file in the project repository.

Sources: [LICENSE:1-28]()

### Key License Terms

| Permission | Description |
|------------|-------------|
| Use | You can use the software for any purpose, including commercial applications |
| Modify | You can modify the source code to suit your needs |
| Distribute | You can distribute original or modified versions of the software |
| Sublicense | You can apply a different license to your own versions |

| Requirement | Description |
|-------------|-------------|
| License Notice | The MIT license notice must be included in all copies or substantial portions of the software |
| Copyright Notice | The copyright notices must be preserved |

| Limitation | Description |
|------------|-------------|
| No Warranty | The software is provided "as is" without any warranty |
| No Liability | The authors are not liable for any damages arising from the use of the software |

Sources: [LICENSE:12-28]()

## How to Contribute

The LuaJIT Decompiler v2 welcomes contributions from the community. Here's how you can participate in the project's development.

### Contribution Workflow

```mermaid
graph TD
    User["User/Developer"] --> Issue["Report an Issue"]
    User --> Feature["Suggest a Feature"]
    User --> Code["Contribute Code"]
    
    Issue --> GitHub["GitHub Issue Tracker"]
    Feature --> GitHub
    
    Code --> Fork["Fork Repository"]
    Fork --> Implement["Implement Changes"]
    Implement --> Test["Test Changes"]
    Test --> PR["Create Pull Request"]
    PR --> Review["Code Review"]
    Review --> Merge["Merge to Main"]
    
    subgraph "Project Repository"
        GitHub
        Review
        Merge
    end
    
    subgraph "Contributor Environment"
        Fork
        Implement
        Test
        PR
    end
```

Sources: [README.md:15-15]()

### Reporting Issues

If you encounter a problem with the decompiler or have a suggestion for improvement, you can report it through the GitHub issue tracker. The project maintainers encourage users to provide:

1. A clear description of the issue
2. Steps to reproduce the problem
3. Information about your environment (OS, version of the decompiler)
4. Sample bytecode files that demonstrate the issue (if applicable)

To report an issue, use the link provided in the README: [report any issues](https://github.com/marsinator358/luajit-decompiler-v2/issues/new).

Sources: [README.md:15-15]()

### Contributing Code

While no explicit contributing guidelines are provided in the repository, the standard open-source contribution process can be followed:

1. Fork the repository
2. Create a branch for your changes
3. Implement and test your changes
4. Submit a pull request

When contributing code, it's good practice to:

- Follow the existing code style
- Add appropriate comments
- Test your changes thoroughly
- Provide a clear description of what your change accomplishes

```mermaid
sequenceDiagram
    participant "Contributor" as C
    participant "GitHub" as G
    participant "Project Maintainer" as P
    
    C->>G: Fork repository
    C->>C: Create branch
    C->>C: Make changes
    C->>C: Test changes
    C->>G: Push changes
    C->>G: Create pull request
    G->>P: Notify of pull request
    P->>G: Review code
    P->>G: Request changes or approve
    alt Changes requested
        G->>C: Notify of requested changes
        C->>C: Make additional changes
        C->>G: Update pull request
        G->>P: Review again
    end
    P->>G: Merge pull request
    G->>C: Notify of merge
```

Sources: [.gitignore:1-402](), [.gitattributes:1-3]()

## Future Development

The project has several planned improvements identified in the README's TODO section:

### Current TODO Items

- Bytecode big endian support
- Improved decompilation logic for conditional assignments

These areas present good opportunities for contributors who want to help advance the project.

Sources: [README.md:17-21]()

## Technical References

The project documentation acknowledges the use of a boolean expression decompilation algorithm based on an academic paper:

"This project uses a boolean expression decompilation algorithm that is based on this paper: [www.cse.iitd.ac.in/~sak/reports/isec2016-paper.pdf](https://www.cse.iitd.ac.in/~sak/reports/isec2016-paper.pdf)"

When contributing to the condition building aspects of the decompiler, it may be helpful to review this academic reference.

Sources: [README.md:24-25]()

## Development Environment

The repository includes standard configuration files for Git and Visual Studio, indicating that the project is primarily developed using Visual Studio on Windows. Contributors should set up their development environment accordingly.

```mermaid
graph LR
    subgraph "Development Setup"
        VS["Visual Studio"] --> Project["LuaJIT Decompiler v2 Project"]
        Git["Git"] --> Project
    end
    
    subgraph "Version Control"
        Project --> GitIgnore[".gitignore
        (Standard VS/C++ exclusions)"]
        Project --> GitAttr[".gitattributes
        (Line ending normalization)"]
    end
    
    Project --> Build["Build Process"]
    Build --> Output["Decompiler Executable"]
```

Sources: [.gitignore:1-402](), [.gitattributes:1-3]()

## Relationship to Original Works

The LuaJIT Decompiler v2 is built upon the work of multiple projects, including:

1. LuaJIT - A Just-In-Time Compiler for Lua
2. Lua - The programming language

The copyright of these original works is acknowledged in the license, and the decompiler itself is designed to work with bytecode generated by LuaJIT.

```mermaid
graph TD
    Lua["Lua
    (Programming Language)"] --> LuaJIT["LuaJIT
    (JIT Compiler)"]
    
    LuaJIT --> Bytecode["LuaJIT Bytecode Files"]
    
    Bytecode --> Decompiler["LuaJIT Decompiler v2"]
    
    Decompiler --> Output["Decompiled Lua Source Code"]
```

Sources: [LICENSE:6-10](), [README.md:3-5]()