<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/maskgit · page 7 Contributing · fetched 2026-11-24 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [requirements.txt](requirements.txt)

</details>



This document provides guidance for developers interested in contributing to the MaskGIT project. It covers the setup process, contribution workflow, and important guidelines to follow when submitting code to this repository. For information about using MaskGIT, see [MaskGIT Overview](#1) or the [Quick Start Guide](#1.2).

## Prerequisites and Setup

Before contributing to MaskGIT, ensure your development environment is properly configured with the required dependencies.

### Environment Setup

1. **Clone the repository**:
   ```bash
   git clone https://github.com/google-research/maskgit.git
   cd maskgit
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

The MaskGIT repository requires the following core dependencies:

| Dependency | Version | Purpose |
|------------|---------|---------|
| numpy | ≥1.21.5 | Numerical computing |
| tensorflow | 2.8.0 | Machine learning framework |
| matplotlib | 3.2.2 | Visualization library |
| jax | ≥0.3.4 | High-performance computing |
| flax | ≥0.4.1 | Neural network library |

Sources: [requirements.txt:1-6]()

## Contribution Process

The following diagram outlines the general contribution workflow for the MaskGIT project:

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Setup Development Environment"]
    B --> C["Identify Issue or Feature"]
    C --> D["Create Feature Branch"]
    D --> E["Implement Changes"]
    E --> F["Run Tests"]
    F --> G{Tests Pass?}
    G -- No --> E
    G -- Yes --> H["Create Pull Request"]
    H --> I["Code Review"]
    I --> J{Approved?}
    J -- No --> K["Address Feedback"]
    K --> I
    J -- Yes --> L["Merge to Main Branch"]
```

### Finding Issues to Work On

Before starting work, check the GitHub Issues tab for open issues labeled as "good first issue" or "help wanted." If you have a new feature or bug fix in mind, create a new issue to discuss it before implementation.

### Making and Testing Changes

1. Create a new branch for your changes
2. Implement your feature or fix
3. Add appropriate tests
4. Ensure your code follows the project's style guidelines
5. Verify that all tests pass before submitting a pull request

### Code Style and Documentation

When contributing to MaskGIT, adhere to the coding style used throughout the existing codebase. Key points include:

- Write clear, readable code with meaningful variable names
- Include docstrings for all functions, classes, and modules
- Document complex algorithms with comments
- Add type hints where appropriate

## Legal Requirements

### Contributor License Agreement

As stated in the project guidelines, all contributions must be accompanied by a Contributor License Agreement (CLA):

> Contributions to this project must be accompanied by a Contributor License Agreement (CLA). You (or your employer) retain the copyright to your contribution; this simply gives us permission to use and redistribute your contributions as part of the project.

You can sign the CLA at https://cla.developers.google.com/. Usually, you only need to submit a CLA once, even if you contribute to multiple Google projects.

Sources: [CONTRIBUTING.md:6-17]()

### Code Reviews

All contributions require code review:

> All submissions, including submissions by project members, require review. We use GitHub pull requests for this purpose.

Sources: [CONTRIBUTING.md:19-24]()

### License Compliance

MaskGIT is licensed under the Apache License 2.0. Ensure that your contributions comply with this license. Any new files should include the appropriate license header.

Sources: [LICENSE:1-202]()

## Project Structure for Contributors

The following diagram illustrates the main components of MaskGIT and their relationships, highlighting areas where contributors might focus their efforts:

```mermaid
graph TD
    subgraph "MaskGIT Contribution Areas"
        A["maskgit/architecture"] --> B["maskgit/vqgan"]
        A --> C["maskgit/transformer"]
        A --> D["maskgit/parallel_decode"]
        
        B --> B1["Vector Quantizer"]
        B --> B2["VQVAE Encoder/Decoder"]
        
        C --> C1["MaskGIT Transformer Layers"]
        C --> C2["Masked Token Modeling"]
        
        D --> D1["Mask Scheduling"]
        D --> D2["Token Confidence Scoring"]
        
        E["maskgit/demo"] --> E1["Class-Conditional Generation"]
        E --> E2["Region-Based Image Editing"]
        
        F["Testing & Documentation"] --> F1["Unit Tests"]
        F --> F2["Integration Tests"]
        F --> F3["Demo Notebooks"]
        F --> F4["API Documentation"]
    end
```

### Key Areas for Contribution

1. **VQGAN Tokenizer Improvements**
   - Enhancing the Vector Quantizer component
   - Optimizing the encoder/decoder architecture

2. **Transformer Model Enhancements**
   - Improving the masked token prediction accuracy
   - Optimizing transformer architecture for better performance

3. **Parallel Decoding Optimizations**
   - Creating new mask scheduling algorithms
   - Enhancing the token confidence scoring mechanism

4. **Demo Applications**
   - Developing new examples showcasing MaskGIT capabilities
   - Improving existing demos with better UI/UX

5. **Documentation and Testing**
   - Expanding unit and integration test coverage
   - Enhancing API documentation
   - Creating tutorial content

## Submission Process

The following diagram illustrates the pull request review and merge process:

```mermaid
sequenceDiagram
    participant Contributor
    participant Reviewer
    participant Repository
    
    Contributor->>Repository: Fork Repository
    Contributor->>Contributor: Make Changes
    Contributor->>Repository: Create Pull Request
    Repository->>Reviewer: Notify of New PR
    Reviewer->>Repository: Review Code
    
    alt Changes Requested
        Reviewer->>Contributor: Request Changes
        Contributor->>Contributor: Address Feedback
        Contributor->>Repository: Update Pull Request
        Repository->>Reviewer: Re-review
    else Approved
        Reviewer->>Repository: Approve PR
        Repository->>Repository: Merge Changes
        Repository->>Contributor: Notify of Merge
    end
```

### Pull Request Guidelines

When submitting a pull request:

1. **Provide a clear description** of your changes
2. **Reference any related issues** using GitHub's issue linking
3. **Keep changes focused** - address one concern per pull request
4. **Include tests** demonstrating the functionality of your changes
5. **Update documentation** as needed

## Community Guidelines

As stated in the CONTRIBUTING.md file:

> This project follows [Google's Open Source Community Guidelines](https://opensource.google/conduct/).

Contributors are expected to adhere to these guidelines in all interactions within the project.

Sources: [CONTRIBUTING.md:26-29]()

## Getting Help

If you have questions or need assistance with your contribution, you can:

1. Open an issue on GitHub with your question
2. Ask for clarification in an existing relevant issue
3. Include questions or areas of uncertainty in your pull request description

By following these guidelines, you'll help maintain the quality and consistency of the MaskGIT codebase while making your contribution process smoother.