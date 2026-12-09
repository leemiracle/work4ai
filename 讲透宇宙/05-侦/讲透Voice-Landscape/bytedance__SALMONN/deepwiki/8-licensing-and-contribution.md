<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/SALMONN · page 8 Licensing and Contribution · fetched 2026-12-09 -->

# Licensing and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)

</details>



This document details the licensing terms that govern the SALMONN (Speech Audio Language Music Open Neural Network) project and provides guidelines for contributing to the codebase. For information about the system architecture and components, see [Overview](#1).

## License Overview

SALMONN is licensed under the Apache License, Version 2.0 (the "License"), a permissive free software license written by the Apache Software Foundation.

### License Terms

The project's license grants users the following permissions, subject to certain conditions:

- **Reproduce and distribute**: You may reproduce and distribute copies of the Work or Derivative Works
- **Create derivative works**: You may prepare Derivative Works based on SALMONN
- **Use commercially**: The license allows for commercial use of the software
- **Sublicense**: You may grant sublicenses to others

### License Conditions

When using, modifying, or distributing SALMONN, you must:

1. Include a copy of the License with any distribution
2. Add prominent notices to modified files indicating changes
3. Retain all copyright, patent, trademark, and attribution notices from source code
4. Not use the names, trademarks, or service marks of the Licensor except as required for reasonable and customary use

### Copyright Attribution

The copyright for SALMONN is held by Tsinghua University as specified in the license file.

Sources: [LICENSE:189-201]()

## Contribution Process

Contributing to SALMONN involves the following process:

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Setup Development Environment"]
    B --> C["Make Changes"]
    C --> D["Run Tests"]
    D --> E["Submit Pull Request"]
    E --> F["Code Review"]
    F --> G["Address Feedback"]
    G --> H["PR Merged"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
```

### Development Environment Setup

To contribute to SALMONN, you should first set up your development environment:

1. Fork the repository at https://github.com/bytedance/SALMONN
2. Clone your fork to your local machine
3. Install dependencies as specified in the project documentation
4. Create a new branch for your feature or bug fix

### Code Contribution Guidelines

When contributing code to SALMONN, please follow these guidelines:

1. **Code Style**: Maintain consistent code style with the existing codebase
2. **Documentation**: Add appropriate documentation for new code
3. **Testing**: Include tests for new features and ensure all tests pass
4. **Commit Messages**: Write clear, descriptive commit messages
5. **Python Conventions**: Follow standard Python conventions and PEP 8 guidelines

### File Management

The project uses standard Git file management conventions as specified in the `.gitignore` and `.gitattributes` files. Notable aspects include:

- Python-specific ignores (bytecode files, build directories)
- Environment-specific files (.env, venv/)
- OS-specific files (.DS_Store)
- Line ending normalization rules for cross-platform compatibility

Sources: [.gitignore:1-168](), [.gitattributes:1-45]()

## License Implications for Contributions

```mermaid
graph LR
    A["Contributor"] -->|"Submits Code"| B["Contribution"]
    B -->|"Section 5 of License"| C["Licensed under\nApache 2.0"]
    C -->|"Incorporated into"| D["SALMONN\nProject"]
    E["Apache\nLicense 2.0"] -->|"Governs"| D
    E -->|"Terms apply to"| B
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
```

### Contribution License Terms

According to Section 5 of the Apache License 2.0, any contribution intentionally submitted for inclusion in the SALMONN project is subject to the terms of the same license, without additional terms or conditions, unless explicitly stated otherwise.

This means:

1. By submitting a contribution, you agree to license it under the Apache License 2.0
2. Your contributions become part of the codebase and are subject to the same license terms
3. You retain copyright of your contributions, but grant the project the rights specified in the license

Sources: [LICENSE:130-137]()

### Intellectual Property Rights

When contributing to SALMONN:

1. You should only submit code that you have the right to contribute
2. Do not submit code that infringes on others' intellectual property rights
3. Be aware that your contributions may be used by others as permitted by the Apache License 2.0

## Relationship Between Code Components and License

```mermaid
graph TD
    A["SALMONN Repository"] -->|"Licensed under"| B["Apache License 2.0"]
    A --> C["Core Model Components"]
    A --> D["Evaluation Systems"]
    A --> E["User Interfaces"]
    C --> F["SALMONN Model"]
    C --> G["Video SALMONN"]
    D --> H["Quality Assessment"]
    D --> I["SAVEBench"]
    E --> J["Web Demo"]
    E --> K["CLI Interface"]
    B -->|"Covers"| C
    B -->|"Covers"| D
    B -->|"Covers"| E
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
    style I fill:white,stroke:black
    style J fill:white,stroke:black
    style K fill:white,stroke:black
```

All components of the SALMONN project are covered by the Apache License 2.0, including:

1. Core model components (SALMONN Model, Video SALMONN)
2. Evaluation systems (Quality Assessment, SAVEBench)
3. User interfaces (Web Demo, CLI Interface)
4. Configuration and prompting systems

Any derivative works must comply with the license terms as specified.

Sources: [LICENSE:1-201]()

## Best Practices for Contributors

### Documentation

When contributing to SALMONN, follow these documentation practices:

1. Add docstrings to functions and classes
2. Update relevant documentation to reflect changes
3. Include examples of how to use new features
4. Document any dependencies or requirements

### Versioning and Compatibility

To maintain compatibility:

1. Consider backward compatibility when making changes
2. Document breaking changes clearly
3. Follow semantic versioning principles where applicable

## Legal Disclaimer

The information provided in this document is for general informational purposes only and does not constitute legal advice. For a complete understanding of your rights and obligations, consult the full text of the Apache License 2.0 and, if necessary, a legal professional.

Sources: [LICENSE:143-170]()