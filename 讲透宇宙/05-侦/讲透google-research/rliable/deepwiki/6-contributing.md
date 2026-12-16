<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/rliable · page 6 Contributing · fetched 2026-11-24 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)

</details>



This page provides comprehensive guidelines for contributing to the rliable project. The rliable library welcomes contributions from developers, researchers, and users who are interested in improving the tools for reliable evaluation of reinforcement learning and machine learning benchmarks.

## Overview of Contributing to rliable

rliable is an open-source project licensed under the Apache License 2.0. Contributions can come in many forms, including bug reports, feature requests, documentation improvements, and code contributions.

```mermaid
flowchart TD
    subgraph "Contribution Types"
        A["Bug Reports"] 
        B["Feature Requests"]
        C["Code Contributions"]
        D["Documentation Improvements"]
    end

    subgraph "Contribution Process"
        E["Fork Repository"]
        F["Make Changes"]
        G["Submit Pull Request"]
        H["Code Review"]
        I["CLA Signing"]
        J["Merge"]
    end

    A & B & C & D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
```

Sources: [CONTRIBUTING.md:1-14]()

## Issue Reporting

Before submitting code contributions, you may want to report issues or propose new features through GitHub issues.

### Guidelines for Issue Reporting

When reporting issues in the rliable repository, please:

1. Tag your issue with the appropriate label:
   - `bug` for reporting functionality problems
   - `feature request` for suggesting new capabilities
   - `question` for general inquiries

2. Include version information by running `pip list | grep rliable`

3. Provide the complete command line you ran and the resulting log output

4. Describe the expected behavior and how it differs from what you observed

This information helps maintainers quickly understand and address your concerns.

Sources: [CONTRIBUTING.md:3-9]()

## Development Workflow

The following diagram illustrates the typical workflow for contributing code to rliable:

```mermaid
sequenceDiagram
    participant C as Contributor
    participant F as Forked Repo
    participant O as Original Repo
    
    C->>O: Fork repository
    O->>F: Create fork
    C->>F: Clone locally
    Note over C: Set up development environment
    C->>F: Make changes
    Note over C: Run tests
    C->>F: Commit changes
    C->>F: Push to fork
    C->>O: Create pull request
    Note over O: Code review
    Note over C: Sign CLA if not already done
    Note over C,O: Address review feedback
    O->>O: Merge contribution
```

Sources: [CONTRIBUTING.md:11-14](), [CONTRIBUTING.md:28-33]()

## Setting Up Development Environment

To contribute code to rliable, you need to set up your development environment:

1. Fork the repository on GitHub
2. Clone your fork locally
3. Install development dependencies
4. Make your changes
5. Run tests to ensure your changes don't break existing functionality
6. Commit and push your changes to your fork
7. Submit a pull request

When working with the code, it's helpful to understand the project structure and how different components relate to each other.

## Contributor License Agreement

All contributions to rliable must be accompanied by a Contributor License Agreement (CLA). This gives Google permission to use and redistribute your contributions as part of the project while you retain the copyright to your contribution.

To sign the CLA:

1. Go to https://cla.developers.google.com/
2. Sign in with your GitHub account
3. Follow the instructions to sign the CLA

You generally only need to submit a CLA once, so if you've already submitted one (even for a different Google project), you likely don't need to do it again.

Sources: [CONTRIBUTING.md:16-26]()

## Code Review Process

All submissions to rliable require code review, including submissions by project members. Code reviews are conducted through GitHub pull requests.

The review process typically includes:

1. Technical review of the code
2. Verification of test coverage
3. Documentation review
4. Consistency with project style and standards

```mermaid
flowchart LR
    A["Submit PR"] --> B["Initial Review"]
    B --> C{"Changes Needed?"}
    C -->|Yes| D["Implement Feedback"]
    D --> B
    C -->|No| E["CLA Check"]
    E --> F{"CLA Signed?"}
    F -->|No| G["Sign CLA"]
    G --> F
    F -->|Yes| H["Merge PR"]
```

Sources: [CONTRIBUTING.md:28-33]()

## Project Components and Contribution Areas

When contributing to rliable, it's helpful to understand how different components relate to potential contribution areas:

```mermaid
flowchart TD
    subgraph "rliable Components"
        A["library module"] --- A1["Bootstrap Methods"]
        A --- A2["Interval Estimates"]
        A --- A3["Performance Profiles"]
        
        B["metrics module"] --- B1["Aggregate Metrics"]
        B --- B2["Probability Functions"]
        
        C["plot_utils module"] --- C1["Visualization Functions"]
        C --- C2["Plot Decorations"]
    end
    
    subgraph "Contribution Areas"
        D["Statistical Improvements"]
        E["New Metrics"]
        F["Visualization Enhancements"]
        G["Performance Optimizations"]
        H["Documentation"]
        I["Bug Fixes"]
    end
    
    D --> A
    E --> B
    F --> C
    G --> A & B & C
    H --> A & B & C
    I --> A & B & C
```

This diagram maps the core components of rliable to potential areas for contribution, helping you identify where your contributions might best fit.

## Best Practices for Contributions

To ensure your contributions are accepted smoothly:

1. **Follow the existing code style** - Maintain consistency with the current codebase

2. **Add tests** - Include tests for new functionality or to verify bug fixes

3. **Update documentation** - Add or modify documentation to reflect your changes

4. **Keep pull requests focused** - Address one issue or feature per pull request

5. **Be responsive to feedback** - Address review comments promptly

6. **Verify compatibility** - Ensure your changes work across supported environments

## License Considerations

rliable is licensed under the Apache License 2.0. When you contribute to the project:

- You must include the appropriate license headers in new files
- Your contributions will be released under the same license
- You retain copyright to your contributions, but grant the necessary rights for the project to use and distribute your code

Sources: [LICENSE:1-201]()

## Getting Help

If you have questions about contributing to rliable that aren't answered here, you can:

1. Open an issue with the `question` tag
2. Check existing issues and pull requests for similar questions
3. Review the documentation for relevant information

Your contributions help make rliable more robust, reliable, and useful for the reinforcement learning research community!