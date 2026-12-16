<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/ChatDev · page 12 Contributing and Community · fetched 2026-11-19 -->

# Contributing and Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-zh.md](README-zh.md)
- [README.md](README.md)

</details>



ChatDev 2.0 is an open-source project maintained by OpenBMB, and we welcome contributions from the community. This page provides information on how to contribute to the project, the licensing terms, community resources, and learning materials.

Sources: [README.md:1-308](), [README-zh.md:1-306]()

## Overview

ChatDev 2.0 accepts contributions in multiple forms:

1.  **Code Contributions** - Improvements to the core platform, frontend, backend, or runtime systems
2.  **Workflow Templates** - New YAML workflow configurations for different use cases
3.  **Custom Tools** - Domain-specific functions in the `functions/` directory
4.  **Documentation** - Enhancements to guides, tutorials, and API references
5.  **Bug Reports** - Issue reports and fixes
6.  **Use Cases** - Sharing successful applications built with ChatDev 2.0

For details on how to contribute, see [Contributing Guidelines](#12.1).

Sources: [README.md:224-228]()

## Contributing Guidelines

This section provides an overview of how to contribute to ChatDev 2.0. For detailed instructions, please refer to the [Contributing Guidelines](#12.1) child page.

### Types of Contributions

The following diagram illustrates the main contribution pathways in ChatDev 2.0:

```mermaid
graph TB
    subgraph "Core Platform Contributions"
        CoreCode["Core Code<br/>server/, runtime/, workflow/, entity/"]
        Frontend["Frontend<br/>frontend/ (Vue 3)"]
        Backend["Backend<br/>server_main.py (FastAPI)"]
    end
    
    subgraph "Extension Contributions"
        Workflows["Workflow Templates<br/>yaml_instance/*.yaml"]
        Tools["Custom Tools<br/>functions/*.py"]
        Providers["LLM Providers<br/>runtime/providers/"]
        Nodes["Custom Nodes<br/>workflow/node_types/"]
    end
    
    subgraph "Documentation Contributions"
        UserGuides["User Guides<br/>docs/user_guide/"]
        APIRef["API Reference<br/>Code documentation"]
        Examples["Examples & Tutorials"]
    end
    
    subgraph "Community Contributions"
        Issues["Bug Reports<br/>GitHub Issues"]
        UseCases["Use Case Sharing<br/>Successful workflows"]
        Discussions["Discussions<br/>Feature requests"]
    end
    
    CoreCode --> PR["Pull Request"]
    Frontend --> PR
    Backend --> PR
    Workflows --> PR
    Tools --> PR
    Providers --> PR
    Nodes --> PR
    UserGuides --> PR
    APIRef --> PR
    Examples --> PR
    Issues --> PR
    UseCases --> PR
    Discussions --> PR
    
    PR --> Review["Code Review"]
    Review --> Merge["Merge to main"]
```

Sources: [README.md:224-228](), project directory structure

### Code Contributions

To contribute code improvements to ChatDev 2.0, you typically fork the repository, create a branch, make your changes, test them, and then submit a Pull Request. Key areas for code contributions include the runtime system, workflow engine, backend API, frontend, and entity system.

For detailed steps and best practices, see [Contributing Guidelines](#12.1).

Sources: [README.md:182-195](), project directory structure

### Workflow Template Contributions

You can contribute new workflow templates for specific domains or use cases by creating YAML files in the `yaml_instance/` directory. These contributions help expand the platform's capabilities for various scenarios like data analysis, 3D generation, and software development.

For more information on structuring and submitting workflow templates, see [Contributing Guidelines](#12.1).

Sources: [README.md:198-220](), [yaml_instance/]() directory structure

### Custom Tool Contributions

Custom tools extend ChatDev's capabilities for domain-specific tasks. You can implement new tools in the `functions/` directory using the `@tool` decorator. These tools should have clear docstrings, input validation, and ideally, unit tests.

For a guide on creating and contributing custom tools, see [Contributing Guidelines](#12.1).

Sources: Project structure, [functions/]() directory

### Documentation Contributions

Improvements to documentation are always welcome. This includes user guides, API references, wiki pages, and usage examples. Clear, concise language, code examples, and diagrams are encouraged.

For details on how to contribute to documentation, see [Contributing Guidelines](#12.1).

Sources: [README.md:194-195](), project documentation structure

### Issue Reporting

When reporting bugs or requesting features, it's important to provide clear and comprehensive information. This includes searching existing issues, providing steps to reproduce, environment details, relevant files, and describing expected vs. actual behavior.

For a detailed guide on reporting issues effectively, see [Contributing Guidelines](#12.1).

Sources: GitHub issue best practices

### Contribution Recognition

Contributors are recognized in the project. The primary contributors are the core team members who have made substantial contributions, while community contributors include others who have helped with features, bug fixes, and documentation.

For a list of contributors, see [Contributing Guidelines](#12.1).

Sources: [README.md:232-249](), [README-zh.md:232-247]()

## License

ChatDev 2.0 is licensed under the **Apache License 2.0**, which provides permissive terms for use, modification, and redistribution. This section provides a high-level overview of the license. For full details, see the [License](#12.2) child page.

### Key License Terms

The Apache 2.0 license permits commercial use, modification, distribution, and private use. It also includes an express grant of patent rights from contributors.

**Conditions:**
-   **License Notice** - Include copy of Apache 2.0 license
-   **State Changes** - Document modifications to files
-   **Preserve Notices** - Keep copyright, patent, trademark notices

**Limitations:**
-   **No Liability** - Software provided "AS IS" without warranty
-   **No Trademark Use** - License does not grant trademark rights

For a comprehensive understanding of the license, see [License](#12.2).

Sources: [LICENSE:1-201]()

### Copyright Notice

The project includes a standard Apache 2.0 copyright notice:

```
Copyright 2025 OpenBMB

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
```

Sources: [LICENSE:189-201]()

### Implications for Contributors

When you contribute to ChatDev, your contributions become part of the Apache 2.0 licensed codebase. You grant OpenBMB and all users the rights under Apache 2.0, including an express patent license for your contributions, and you are credited in the contributors list.

For more details on the legal implications of contributing, see [License](#12.2).

Sources: [LICENSE:48-64](), [LICENSE:130-136]()

## Community Resources

This section outlines the various community resources available for ChatDev 2.0 users and contributors. For a complete list and direct links, see the [Community Resources](#12.3) child page.

### Official Channels

Official channels include the GitHub repository for source code, issues, and pull requests, as well as official announcements and contact information.

For direct links and more information, see [Community Resources](#12.3).

Sources: [README.md:305-307](), [README.md:26]()

### Research Papers

ChatDev is backed by peer-reviewed research. Key publications cover the original ChatDev 1.0, Experiential Co-Learning, MacNet, and Puppeteer. These papers provide the theoretical foundation for the platform's multi-agent orchestration capabilities.

For a detailed list of research papers and their citations, see [Community Resources](#12.3).

Sources: [README.md:263-302](), [README-zh.md:261-300]()

### Related Projects

OpenBMB maintains several projects related to ChatDev, including other multi-agent systems like AgentVerse, MacNet, and Puppeteer, as well as development tools like RepoAgent and AppCopilot, and educational platforms.

For a comprehensive overview of related projects, see [Community Resources](#12.3).

Sources: [README.md:251-259](), [README-zh.md:249-257]()

## E-book and Tutorials

This section provides an overview of the learning resources available for ChatDev 2.0. For detailed access and content, see the [E-book and Tutorials](#12.4) child page.

### Multi-Agent Collaboration E-book

The ChatDev team has curated a comprehensive, open-source e-book on multi-agent collaboration. It features a collection of seminal papers in the field, presented in an interactive format.

For access to the e-book website, paper list, and source code, see [E-book and Tutorials](#12.4).

Sources: [README.md:39-42](), [README-zh.md:38-41]()

### Official Documentation

The official documentation includes user guides in both English and Chinese, covering topics such as getting started, workflow authoring, memory systems, and tooling.

For direct links to the user guides, see [E-book and Tutorials](#12.4).

Sources: [README.md:192-195](), [README-zh.md:190-193]()

### Tutorial Videos and Blog Posts

The Web Console features an integrated tutorial system for guided onboarding. Additionally, quick start examples using the Python SDK are available to help users get started with programmatic workflow execution.

For more information on tutorials and examples, see [E-book and Tutorials](#12.4).

Sources: [README.md:146-177](), [README-zh.md:144-175]()

### Learning Path

A structured learning path is provided for new users, developers, and contributors. This path guides individuals through the documentation, examples, and core concepts of ChatDev 2.0 to facilitate effective learning and contribution.

For a detailed learning path, see [E-book and Tutorials](#12.4).

Sources: Table of contents, [README.md:102-177]()

---

