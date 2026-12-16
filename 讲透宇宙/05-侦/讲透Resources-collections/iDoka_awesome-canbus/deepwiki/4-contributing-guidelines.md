<!-- source: DeepWiki mcp.deepwiki.com · repo iDoka/awesome-canbus · page 4 Contributing Guidelines · fetched 2026-11-16 -->

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [contributing.md](contributing.md)

</details>



This document outlines the process and requirements for contributing to the Awesome CAN Bus repository. It explains how to submit new resources for inclusion, the pull request workflow, and how to address reviewer feedback. For information about the Code of Conduct that governs participation in this project, see [Code of Conduct](#4.1).

## Overview of the Contribution Process

The Awesome CAN Bus repository maintains a curated list of resources related to CAN bus technology. Contributions that add valuable tools, libraries, documentation, and other resources are welcomed from the community. All contributions must adhere to quality standards and follow the established process.

```mermaid
flowchart LR
    subgraph "Contribution Workflow"
        A["Create GitHub Account"] --> B["Fork Repository"]
        B --> C["Edit README.md"]
        C --> D["Propose Changes"]
        D --> E["Submit Pull Request"]
        E --> F["CI Checks"]
        F --> G["Maintainer Review"]
        G --> H["Address Feedback"]
        H --> I["Changes Merged"]
    end
```

Sources: [contributing.md:7-16]()

## Prerequisites for Contributing

Before submitting a contribution, ensure you have:

1. A [GitHub account](https://github.com/join)
2. Familiarity with the existing content in the repository
3. Understanding of [GitHub Flavored Markdown](https://help.github.com/articles/github-flavored-markdown/)
4. Read and agreed to abide by the [Contributor Code of Conduct](code-of-conduct.md)

Sources: [contributing.md:3-9]()

## Step-by-Step Contribution Guide

Follow these steps to contribute a new resource to the Awesome CAN Bus repository:

```mermaid
flowchart TD
    subgraph "Detailed Contribution Steps"
        A["Access Repository<br>github.com/iDoka/awesome-canbus"] --> B["Navigate to README.md"]
        B --> C["Click Edit Icon"]
        C --> D["Make Changes<br>Following Guidelines"]
        D --> E["Explain Changes<br>in Commit Message"]
        E --> F["Submit Pull Request"]
    end
```

1. **Access the repository**: Navigate to the Awesome CAN Bus GitHub page at https://github.com/iDoka/awesome-canbus
2. **Open the README file**: Click on the `README.md` file in the repository
3. **Edit the file**: Click the edit icon (pencil) in the top right corner of the file view
4. **Make your changes**: Add your resource in the appropriate category, following the formatting of existing entries
5. **Propose changes**: Add a descriptive comment explaining your addition and click "Propose file change"
6. **Submit the pull request**: Complete the pull request form with detailed information about your contribution

Sources: [contributing.md:11-16]()

## Automated Validation and CI Process

All contributions undergo automated validation through the CI workflow. Understanding this process helps ensure your submission passes these checks on the first attempt.

```mermaid
flowchart TD
    subgraph "CI Validation Process"
        A["Pull Request Submitted"] --> B["GitHub Actions<br>Workflow Triggered"]
        B --> C["Checkout Repository"]
        C --> D["Run awesome-lint"]
        D --> E{"Checks Pass?"}
        E -->|"Yes"| F["Ready for<br>Maintainer Review"]
        E -->|"No"| G["CI Failure<br>Notification"]
        G --> H["Fix Issues<br>and Update PR"]
        H --> B
    end
```

The repository uses `awesome-lint` to ensure all contributions meet the quality standards of the awesome list ecosystem. The CI checks:

- Proper formatting and structure
- Appropriate descriptions
- Valid links
- Consistency with awesome list guidelines

Sources: [.github/workflows/main.yml:1-14]()

## Updating Your Pull Request

Sometimes, maintainers may request changes to your pull request before it can be merged. Here's how to address feedback:

1. Review maintainer comments carefully
2. Make the requested changes to your branch
3. Push the changes to update your pull request
4. Respond to the feedback indicating the changes have been made

Common reasons for requested changes include:
- Spelling or formatting errors
- Placement in a more appropriate category
- Need for a better description
- Failing CI checks

For detailed guidance on modifying pull requests, refer to [this guide](https://github.com/RichardLitt/knowledge/blob/master/github/amending-a-commit-guide.md) on amending commits.

Sources: [contributing.md:18-22]()

## Contribution Requirements

For a successful contribution, ensure your submission meets these requirements:

| Requirement | Description |
|-------------|-------------|
| Relevance | Resource must be directly related to CAN bus technology |
| Quality | High-quality resources that provide value to the community |
| Description | Clear, concise description of the resource |
| Category | Placed in the appropriate section of the README |
| Formatting | Follows existing formatting conventions |
| Validation | Passes the automated awesome-lint checks |

The best contributions add unique value to the list and avoid duplicating existing entries.

Sources: [contributing.md:5-7]()

## Repository Structure and Contribution Targets

The primary target for contributions is the `README.md` file, which contains the curated list of resources organized by category:

```mermaid
graph TD
    subgraph "README Structure"
        ROOT["README.md<br>Main Resource List"] 
        
        ROOT --> HACKING["Hacking & Reverse<br>Engineering Tools"]
        ROOT --> TEST["Test Equipment<br>& Simulators"]
        ROOT --> PROTOCOLS["Protocol-Specific<br>Tools"]
        ROOT --> UTILS["Utilities &<br>Libraries"]
        ROOT --> DB["CAN Databases &<br>Signal Definitions"]
        ROOT --> HW["Hardware<br>Interfaces"]
        
        PROTOCOLS --> OBD["OBD-II Tools"]
        PROTOCOLS --> UDS["UDS Tools"]
        PROTOCOLS --> ISOTP["ISO-TP Tools"]
        PROTOCOLS --> J1939["J1939 Tools"]
        PROTOCOLS --> J2534["J2534 Tools"]
    end
```

When adding a new resource, carefully consider which category is most appropriate for your contribution. If none of the existing categories seem suitable, you may propose a new category, but provide a clear rationale for why it's needed.

Sources: [contributing.md:11-16]()

## Best Practices for Contributions

To ensure your contribution is accepted with minimal revisions:

1. **Research first**: Check if the resource already exists in the list
2. **Follow the format**: Match the style of existing entries
3. **Be concise**: Provide a clear, brief description of the resource
4. **Be specific**: Explain what makes this resource valuable
5. **Validate your submission**: Ensure links work and descriptions are accurate
6. **Explain your changes**: Provide context in your PR description

Following these practices increases the likelihood of your contribution being accepted quickly.

Sources: [contributing.md:7-22]()

## Conclusion

Contributing to the Awesome CAN Bus repository helps build a valuable resource for the CAN bus community. By following these guidelines, you ensure your contributions are high-quality and aligned with the repository's goals.

For questions about the contribution process not covered in this guide, please open an issue in the repository.

For related information, see:
- [Code of Conduct](#4.1)
- [Security Policy](#4.2)
- [Repository Maintenance](#5)

---

