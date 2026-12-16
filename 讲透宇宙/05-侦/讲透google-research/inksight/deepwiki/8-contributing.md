<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/inksight · page 8 Contributing · fetched 2026-11-24 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)

</details>



This page outlines the process and guidelines for contributing to the InkSight project. It covers the requirements for contribution, workflow for submitting changes, and the community standards that contributors should adhere to.

## Overview

InkSight is an open-source project that welcomes contributions from the community. Whether you're fixing bugs, improving documentation, or adding new features, your help is appreciated. This guide will help you understand the contribution process.

Sources: [CONTRIBUTING.md:1-4]()

## Contributor License Agreement

Before your contributions can be accepted, you must sign a Contributor License Agreement (CLA). This gives Google permission to use and redistribute your contributions as part of the project.

- Visit https://cla.developers.google.com/ to sign the CLA
- You generally only need to submit a CLA once, even if you contribute to different Google projects
- Both individual contributors and companies need to complete the CLA

```mermaid
flowchart TD
    A["Developer"] -->|"Makes contribution"| B["Pull Request"]
    B -->|"Check CLA"| C{"CLA Signed?"}
    C -->|"No"| D["Sign CLA"]
    D -->|"Complete"| E["Review Process"]
    C -->|"Yes"| E
    E -->|"Approved"| F["Merged into InkSight"]
```

Sources: [CONTRIBUTING.md:6-17]()

## Contribution Workflow

The following diagram illustrates the standard workflow for contributing to InkSight:

```mermaid
flowchart LR
    A["Fork Repository"] --> B["Clone Locally"]
    B --> C["Create Branch"]
    C --> D["Make Changes"]
    D --> E["Test Changes"]
    E --> F["Commit Changes"]
    F --> G["Push to Fork"]
    G --> H["Create Pull Request"]
    H --> I["Code Review"]
    I --> J["Address Feedback"]
    J -->|"If needed"| I
    I -->|"Approved"| K["Merge to main"]
```

### Setting Up Development Environment

1. Fork the InkSight repository on GitHub
2. Clone your fork locally
3. Set up the development environment using the provided configuration:
   ```bash
   # Install dependencies from environment.yml
   conda env create -f environment.yml
   conda activate inksight
   ```

### Making Changes

1. Create a new branch for your changes
2. Make your changes to the codebase
3. Ensure your code follows the project's style guidelines
4. Add appropriate tests for your changes
5. Verify that all tests pass

### Code Structure

When contributing, it's helpful to understand how the codebase is organized:

```mermaid
classDiagram
    class "InkSight Repository" {
        +utils/ (Core utilities)
        +tests/ (Test suite)
        +examples/ (Example usage)
        +docs/ (Documentation)
    }
    
    class "utils" {
        +ink.py (Ink data structures)
        +io.py (Input/output functions)
        +visualize.py (Visualization tools)
    }
    
    "InkSight Repository" -- "utils"
```

Sources: [CONTRIBUTING.md:19-24]()

## Pull Requests and Code Reviews

All submissions, including those from project members, require review. GitHub pull requests are used for this purpose.

### Pull Request Guidelines

1. Create a descriptive title that summarizes your changes
2. Include a detailed description of the changes made
3. Reference any related issues
4. Ensure all tests pass
5. Keep pull requests focused on a single change to make review easier

### Code Review Process

1. Project maintainers will review your code
2. Feedback may be provided on your implementation
3. You may need to make additional changes based on feedback
4. Once approved, a maintainer will merge your changes

Sources: [CONTRIBUTING.md:19-24]()

## Changelog Management

When making significant changes, you should update the changelog following the [Keep a Changelog](https://keepachangelog.com/) format.

### Changelog Structure

The changelog follows specific headers for different types of changes:

- Added: New features
- Changed: Changes to existing functionality
- Deprecated: Features that will be removed in upcoming releases
- Removed: Features that were removed
- Fixed: Bug fixes
- Security: Vulnerability fixes

### Releasing Process

For project maintainers, the release process involves:

1. Create a new header for the version in the format `# [X.Y.Z] - YYYY-MM-DD`
2. Move changes from the "Unreleased" section to the new version section
3. Update the comparison URLs at the bottom of the file

```mermaid
flowchart TD
    A["Contribution Merged"] --> B["Update CHANGELOG.md"]
    B --> C{"Is it release time?"}
    C -->|"No"| D["Add to [Unreleased] section"]
    C -->|"Yes"| E["Create new version section"]
    E --> F["Update version links"]
    F --> G["Create GitHub release"]
```

Sources: [CHANGELOG.md:1-22]()

## Community Guidelines

This project follows [Google's Open Source Community Guidelines](https://opensource.google/conduct/). All contributors are expected to adhere to these guidelines when participating in the project.

Key principles include:
- Be respectful and inclusive
- Be collaborative
- Be pragmatic
- Support others in the community

Sources: [CONTRIBUTING.md:26-29]()

## License Information

InkSight is licensed under the Apache License 2.0. By contributing to the project, you agree that your contributions will be licensed under the same license.

Key points of the Apache License 2.0:
- You can freely use, modify, and distribute the code
- You must include the original license and copyright notice
- You must indicate significant changes made to the code
- Contributions are automatically licensed under the same terms unless explicitly stated otherwise

```mermaid
flowchart LR
    A["Contributor"] -->|"Submits code"| B["InkSight Repository"]
    B -->|"Licensed under"| C["Apache License 2.0"]
    A -->|"Agrees to"| C
    C -->|"Grants rights to"| D["Users of InkSight"]
```

Sources: [LICENSE:1-202](), [CONTRIBUTING.md:131-137]()

## Best Practices for Contributions

When contributing to InkSight, consider these best practices:

1. **Understand the system**: Familiarize yourself with the InkSight architecture before making changes
2. **Start small**: Begin with smaller contributions to get familiar with the codebase
3. **Document your changes**: Add appropriate documentation for new features or changes
4. **Test thoroughly**: Ensure your changes don't break existing functionality
5. **Follow coding conventions**: Maintain the same style as the existing codebase

## Getting Help

If you need assistance with your contribution:

1. Check existing documentation in the wiki
2. Look at the examples in the repository
3. Open an issue on GitHub with specific questions

By following these guidelines, you can make valuable contributions to the InkSight project while maintaining high code quality and consistency.