<!-- source: DeepWiki mcp.deepwiki.com · repo zalandoresearch/fashion-mnist · page 7 Contributing to Fashion-MNIST · fetched 2026-11-19 -->

# Contributing to Fashion-MNIST

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [MAINTAINERS](MAINTAINERS)

</details>



This document provides guidelines and instructions for contributing to the Fashion-MNIST project. It covers the contribution process, commit guidelines, and project governance. For information about using the dataset itself, see [Loading and Using the Dataset](#3), and for benchmarking, see [Benchmarking System](#4).

## 1. Contribution Process

The Fashion-MNIST project welcomes various types of contributions, from code improvements to dataset enhancements, visualizations, and benchmark submissions. The project follows a structured process to ensure smooth collaboration.

```mermaid
flowchart TB
    A["Check Existing Issues"] --> B{"Issue Exists?"}
    B -->|"Yes"| C["Comment on Existing Issue"]
    B -->|"No"| D["Open New Issue"]
    C --> E["Discuss Approach"]
    D --> E
    E --> F["Implement Changes"]
    F --> G["Create Pull Request"]
    G --> H["Code Review"]
    H --> I{"Changes Approved?"}
    I -->|"Yes"| J["Merge Pull Request"]
    I -->|"No"| K["Address Feedback"]
    K --> H
```

The contribution process consists of the following steps:

1. Check if there is already an issue for your concern in the project's issue tracker
2. If no issue exists, open a new one to start a discussion
3. Once the approach is agreed upon, implement your changes
4. Submit a pull request following the commit guidelines
5. Address any feedback from code review
6. Changes get merged after approval

Sources: [CONTRIBUTING.md:3-7]()

## 2. Types of Contributions

The Fashion-MNIST project accepts various types of contributions, each with specific requirements and guidelines.

```mermaid
graph TD
    A["Fashion-MNIST Contributions"] --> B["Dataset Improvements"]
    A --> C["Code Contributions"]
    A --> D["Documentation"]
    A --> E["Research Artifacts"]
    
    B --> B1["Quality Improvements"]
    B --> B2["Visualization Examples"]
    
    C --> C1["New Features"]
    C --> C2["Bug Fixes"]
    C --> C3["Refactoring"]
    C --> C4["Tests"]
    
    D --> D1["Documentation Updates"]
    D --> D2["Style Improvements"]
    
    E --> E1["Citations"]
    E --> E2["Benchmarks"]
    
    subgraph "First-Time Contributors"
        F["'Help Wanted' Issues"]
    end
    
    F --> C
    F --> D
```

Newcomers to the project are encouraged to start with issues labeled "help wanted", which are suitable for first-time contributors.

Sources: [CONTRIBUTING.md:9-10]()

## 3. Git Commit Guidelines

The project uses semantic commit messages to maintain a clear and organized commit history. Each commit message should follow a specific format depending on the type of contribution.

| Prefix | Purpose |
|--------|---------|
| citation | Submitting papers/applications that used this dataset |
| visualization | Submitting interesting visualization |
| quality | Improving the quality of the data (images/labels) |
| benchmark | Submitting new benchmark |
| feat | New feature |
| fix | Bug fix |
| docs | Changes to documentation |
| style | Formatting, missing semi colons, etc. (no code change) |
| refactor | Refactoring production code |
| test | Adding missing tests, refactoring tests (no production code change) |
| chore | Updating grunt tasks etc. (no production code change) |

If your commit relates to an existing issue, include the issue number at the start of your commit message.

Example commit message: `#42 citation: I used it in my paper, here is my bibtex`

Sources: [CONTRIBUTING.md:11-29]()

## 4. Development Environment Setup

The Fashion-MNIST project is primarily a dataset project, so the development environment requirements are relatively minimal compared to large software projects.

```mermaid
graph TD
    A["Development Requirements"] --> B["Git"]
    A --> C["Python Environment"]
    A --> D["Optional: ML Frameworks"]
    
    C --> C1["Basic Python Libraries"]
    C --> C2["NumPy"]
    
    D --> D1["TensorFlow"]
    D --> D2["PyTorch"]
    D --> D3["Other ML Libraries"]
    
    E["Repository Structure"] --> F["Dataset Files"]
    E --> G["Benchmark Code"]
    E --> H["Utility Scripts"]
    E --> I["Documentation"]
    
    J["Basic Workflow"] --> K["Fork Repository"]
    J --> L["Clone Repository"]
    J --> M["Create Branch"]
    J --> N["Make Changes"]
    J --> O["Commit Changes"]
    J --> P["Push Changes"]
    J --> Q["Open Pull Request"]
```

To set up a development environment for Fashion-MNIST:

1. Fork and clone the repository from GitHub
2. Set up a Python environment with necessary dependencies
3. Create a branch for your changes
4. Make your changes and test them
5. Commit your changes following the commit guidelines
6. Push your changes and open a pull request

The repository structure is relatively straightforward, with the main components being the dataset files, benchmark code, utility scripts, and documentation.

## 5. Project Governance and Licensing

### 5.1 Project Maintainers

The Fashion-MNIST project is maintained by a small team of maintainers who are responsible for reviewing contributions and making decisions about the project's direction.

Current maintainers:
- Han Xiao (hanhxiao@tencent.com)
- Kashif Rasul (kashif.rasul@zalando.de)

Sources: [MAINTAINERS:1-2]()

### 5.2 Licensing

Fashion-MNIST is licensed under the MIT License, which is a permissive open-source license that allows for reuse, modification, and distribution with minimal restrictions.

```mermaid
graph LR
    A["MIT License"] --> B["Use"]
    A --> C["Modify"]
    A --> D["Distribute"]
    A --> E["Sell"]
    
    F["Requirements"] --> G["Include Original License"]
    F --> H["Include Copyright Notice"]
    
    I["No Warranty/Liability"] --> J["Software Provided 'AS IS'"]
```

Key points of the MIT License:

1. You can freely use, modify, distribute, and sell the software
2. You must include the original copyright notice and license in all copies
3. The software is provided "as is" without warranty of any kind
4. The authors are not liable for any damages or liability

Sources: [LICENSE:1-7]()

## 6. Contribution Examples

Here are some examples of how you might contribute to Fashion-MNIST:

1. **Dataset Quality Improvements**: Identify and correct mislabeled images or quality issues
2. **Visualizations**: Create and submit new visualizations of the dataset using different techniques
3. **Benchmarks**: Implement and submit benchmarks for new models or frameworks
4. **Documentation**: Improve or translate documentation to make the project more accessible
5. **Citations**: Submit papers or projects that have used Fashion-MNIST
6. **Bug fixes**: Fix issues in the dataset loading code or benchmark system

When submitting any contribution, remember to follow the process outlined above and use the appropriate semantic commit message.

---

