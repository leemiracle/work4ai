<!-- source: DeepWiki mcp.deepwiki.com · repo platomav/MCExtractor · page 8 Licensing and Contribution · fetched 2026-11-16 -->

# Licensing and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document outlines the licensing terms under which MCExtractor is distributed and provides guidelines for those interested in contributing to the project. For information about the technical architecture of MCExtractor, see [System Architecture](#2).

## License Overview

MCExtractor is an open-source project distributed under a permissive BSD-style license with patent provisions. This section explains the key terms of the license and what they mean for users and contributors.

### License Terms

The MCExtractor project uses a BSD-style license with additional patent provisions. The key aspects of this license include:

- **Copyright Holder**: Plato Mavropoulos (2019-2025)
- **Redistribution Rights**: Users may redistribute and use MCExtractor in source and binary forms
- **Required Conditions**: 
  - Source code redistributions must retain the copyright notice, conditions list, and disclaimer
  - Binary redistributions must reproduce the copyright notice, conditions list, and disclaimer in documentation
- **Patent License**: Copyright holders grant recipients a patent license for patents that are necessarily infringed by their contributions
- **Disclaimer**: The software is provided "as is" with no warranties or guarantees

The full license text can be found in the LICENSE file at the project root.

Sources: [LICENSE:1-19]()

### License Implications

This licensing model means that:

1. You can freely use MCExtractor for personal or commercial purposes
2. You can modify the source code and redistribute your modifications
3. You must maintain the copyright notices and disclaimers
4. You receive some protection from patent claims related to the software

```mermaid
flowchart LR
    A["License Terms"] --> B["Use Rights"]
    A --> C["Modification Rights"]
    A --> D["Redistribution Requirements"]
    A --> E["Patent Provisions"]
    
    B --> B1["Personal Use"]
    B --> B2["Commercial Use"]
    
    C --> C1["Code Modifications"]
    C --> C2["Derivative Works"]
    
    D --> D1["Retain Copyright Notices"]
    D --> D2["Include Disclaimers"]
    
    E --> E1["Protection from\nContributor Patents"]
```

Sources: [LICENSE:3-15](), [README.md:38]()

## Contributing to MCExtractor

MCExtractor welcomes contributions from the community. This section outlines the general process and guidelines for contributing to the project.

### Contribution Process

The standard contribution workflow for MCExtractor follows common open-source practices:

1. **Fork the Repository**: Create your own fork of the [MCExtractor repository](https://github.com/platomav/MCExtractor)
2. **Make Changes**: Implement your changes or additions
3. **Test Thoroughly**: Ensure your changes work correctly
4. **Submit Pull Request**: Create a pull request to the main repository
5. **Code Review**: Await feedback and address any requested changes
6. **Merge**: Once approved, your changes will be merged into the main codebase

```mermaid
sequenceDiagram
    participant Contributor
    participant Fork as "Forked Repository"
    participant Main as "Main Repository"
    participant Maintainer
    
    Contributor->>Main: Fork repository
    Main->>Fork: Create fork
    Contributor->>Fork: Make changes
    Contributor->>Fork: Test changes
    Contributor->>Main: Submit pull request
    Maintainer->>Main: Review pull request
    alt Changes need improvement
        Maintainer->>Contributor: Request changes
        Contributor->>Fork: Address feedback
        Contributor->>Main: Update pull request
    else Changes approved
        Maintainer->>Main: Merge changes
    end
    Main->>Contributor: Contribution completed
```

Sources: Common open-source contribution practices

### Contribution Guidelines

While the repository does not contain explicit contribution guidelines, the following best practices are recommended:

1. **Code Style**: Follow the existing code style and conventions used in the project
2. **Documentation**: Include appropriate comments and documentation for new features
3. **Testing**: Thoroughly test your changes before submitting
4. **Commit Messages**: Write clear, descriptive commit messages
5. **Issue Tracking**: Reference relevant issues in your pull requests
6. **License Compliance**: Ensure your contributions comply with the project's license

### Reporting Issues

If you encounter issues with MCExtractor or have feature suggestions:

1. Check the [GitHub Issues](https://github.com/platomav/MCExtractor/issues) page to see if the issue has already been reported
2. If not, create a new issue with a clear description and reproduction steps
3. For discussions, consider using the [MC Extractor Discussion Topic](https://winraid.level1techs.com/t/mc-extractor-intel-amd-via-freescale-microcode-extraction-tool-discussion/31555) mentioned in the README

Sources: [README.md:6]()

## MCExtractor Database Contributions

MCExtractor relies on a database (MCE.db) that contains entries for known microcode binaries. Contributing to this database is particularly valuable to the project.

### Importance of Database Contributions

The database is crucial for MCExtractor's ability to:
1. Check if a microcode is up-to-date
2. Identify new microcode releases
3. Properly categorize microcodes by vendor and type

```mermaid
graph TD
    A["MCE.db Database"] --> B["Microcode Status\nChecking"]
    A --> C["New Microcode\nDetection"]
    A --> D["Microcode\nCategorization"]
    
    subgraph "Contribution Impact"
        B --> E["Improved\nAccuracy"]
        C --> F["Expanded\nCoverage"]
        D --> G["Better\nOrganization"]
    end
```

Sources: [README.md:40-42]()

### How to Contribute to the Database

If you discover a new microcode that is not in the database:

1. Use the `-add` parameter to add the microcode to your local database
2. Report the new microcode to the community through the [Intel, AMD, VIA & Freescale CPU Microcode Repositories Discussion](https://winraid.level1techs.com/t/intel-amd-via-freescale-cpu-microcode-repositories-discussion/32301) thread
3. Alternatively, consider contributing directly to the [CPU Microcodes repository](https://github.com/platomav/CPUMicrocodes) which serves as a collection point for microcode binaries

```mermaid
flowchart LR
    A["Discover New\nMicrocode"] --> B["Use -add\nParameter"]
    B --> C["Local Database\nUpdate"]
    A --> D["Report to\nCommunity"]
    D --> E["CPU Microcodes\nRepository"]
    D --> F["Discussion\nForum"]
    
    subgraph "MCExtractor System"
        C -.-> G["Future MCE.db\nReleases"]
    end
```

Sources: [README.md:65](), [README.md:42]()

## Intellectual Property Considerations

### Copyright

The MCExtractor tool is Copyright (c) 2019-2025 Plato Mavropoulos. When using, modifying, or redistributing MCExtractor, you must respect this copyright.

### Patents

The license includes specific provisions regarding patents:

1. **Patent Grant**: Contributors grant a patent license for patents they hold that are necessarily infringed by their contributions
2. **Scope Limitation**: The patent license applies only to the contribution alone or in combination with the work to which it was added
3. **No Implied Rights**: No other patent rights are granted beyond those explicitly stated

This provides some protection to users of MCExtractor from patent claims by contributors related to the contributed code.

Sources: [LICENSE:9-15]()

## License Compliance

### Requirements for Redistributors

If you redistribute MCExtractor, either in source or binary form, you must:

1. **For Source Code**:
   - Retain the original copyright notice
   - Retain the list of conditions
   - Retain the disclaimer

2. **For Binary Form**:
   - Reproduce the copyright notice in documentation
   - Reproduce the list of conditions in documentation
   - Reproduce the disclaimer in documentation

### Disclaimer of Warranty

It's important to note that MCExtractor comes with a standard disclaimer of warranty, stating that the software is provided "as is" without warranties of any kind. Users accept all risks associated with using the software.

This includes no warranties regarding:
- Merchantability
- Fitness for a particular purpose
- Non-infringement

Additionally, copyright holders and contributors are not liable for damages arising from the use of the software.

Sources: [LICENSE:17-19]()

## Related Resources

For more information on using MCExtractor, refer to these related wiki sections:

- [MCExtractor Overview](#1) - For an introduction to the tool and its features
- [Command Line Interface](#4) - For details on the command-line parameters, including those related to database management
- [Repository Management](#5) - For information on building microcode repositories
- [Version History](#7) - For a chronological record of the project's development