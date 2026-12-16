<!-- source: DeepWiki mcp.deepwiki.com · repo cyrus-and/gdb-dashboard · page 7 Licensing · fetched 2026-11-16 -->

# Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This page documents the licensing terms of the GDB Dashboard project, including its core components and any dependencies. Understanding the licensing is essential for users who wish to use, modify, or distribute the software.

## Project License

GDB Dashboard is released under the MIT License, one of the most permissive open source licenses available.

### MIT License Terms

The MIT License grants the following permissions to users of GDB Dashboard:

```mermaid
flowchart TD
    License["MIT License"]
    
    subgraph "Rights Granted"
        Use["Right to use<br>without restriction"]
        Modify["Right to modify"]
        Distribute["Right to distribute"]
        Sublicense["Right to sublicense"]
        Sell["Right to sell copies"]
    end
    
    subgraph "Requirements"
        CopyrightNotice["Include copyright notice"]
        Disclaimer["No warranty"]
    end
    
    License --> Use
    License --> Modify
    License --> Distribute
    License --> Sublicense
    License --> Sell
    
    License --> CopyrightNotice
    License --> Disclaimer
```

Sources: [LICENSE:1-19]()

### License Details

The complete license text can be found in the LICENSE file at the root of the project repository. The key components of this license include:

- **Copyright Holder**: Andrea Cardaci (cyrus.and@gmail.com)
- **Copyright Years**: 2015-2024
- **Permissions**: Users are granted permission to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the software.
- **Conditions**: The copyright notice and permission notice must be included in all copies or substantial portions of the software.
- **Disclaimer**: The software is provided "as is" without warranty of any kind.

Sources: [LICENSE:1-19]()

## License Relationship with Components

The following diagram illustrates the license relationship between the GDB Dashboard and its components:

```mermaid
graph TD
    User([User]) --> GDB["GDB<br>(GNU GPL v3)"]
    
    GDB -- loads --> Dashboard["GDB Dashboard<br>(MIT License)"]
    
    Dashboard -- uses --> PythonAPI["GDB Python API<br>(GNU GPL v3)"]
    Dashboard -- optionally uses --> Pygments["Pygments Library<br>(BSD License)"]
    
    Dashboard -- includes --> Modules["Dashboard Modules<br>(MIT License)"]
    
    subgraph "MIT Licensed Components"
        Modules
        Dashboard
    end
```

Sources: [LICENSE:1-19]()

## Third-Party Dependencies

GDB Dashboard has minimal dependencies, but it's important to understand their licensing as well:

| Dependency | License | Requirement |
|------------|---------|-------------|
| GDB | GNU GPL v3 | GDB Dashboard is a GDB extension but doesn't distribute GDB itself |
| Pygments (optional) | BSD License | Optional dependency for syntax highlighting |
| Python | Python Software Foundation License | Required to run GDB Dashboard, but not distributed with it |

### Licensing Compatibility

- The MIT License of GDB Dashboard is compatible with the GNU GPL v3 license of GDB.
- The use of the Pygments library (BSD License) is also compatible with the MIT License.
- While GDB Dashboard connects to GDB through Python API, it remains a separate work under its own MIT License.

Sources: [LICENSE:1-19]()

## Requirements for Redistribution

If you redistribute GDB Dashboard, either modified or unmodified, you must:

1. Include the original copyright notice and MIT License text in your distribution
2. If you've modified GDB Dashboard, clearly indicate the changes you've made
3. Be aware that the MIT License does not grant you copyright to the original code, only permission to use and distribute it

## License Compliance for Users and Contributors

```mermaid
flowchart TD
    User([User]) --> Use["Use GDB Dashboard"]
    User --> Modify["Modify GDB Dashboard"]
    User --> Distribute["Distribute GDB Dashboard"]
    
    Modify --> IncludeLicense["Include original<br>MIT license"]
    Distribute --> IncludeLicense
    
    IncludeLicense --> Compliance["License Compliance"]
    
    subgraph "User Obligations"
        IncludeLicense
    end
    
    subgraph "User Rights"
        Use
        Modify
        Distribute
        CommercialUse["Commercial Use"]
        PrivateUse["Private Use"]
    end
    
    User --> CommercialUse
    User --> PrivateUse
    
    ContributeToDashboard["Contribute to<br>GDB Dashboard"] --> AgreeToMIT["Submit under<br>MIT License"]
    AgreeToMIT --> MaintainerAccepts["Maintainer<br>accepts contribution"]
```

Sources: [LICENSE:1-19]()

## Summary of License Implications

1. **For end users**: You can freely use GDB Dashboard for any purpose, including commercial use, without restrictions.

2. **For developers modifying the code**: You can modify the code for your own use without restrictions, but if you distribute your modifications, you should include the original license.

3. **For redistributors**: If you redistribute GDB Dashboard, you must include the original license and copyright notice.

4. **For commercial users**: Commercial use is permitted without restrictions.

The MIT License's simplicity and permissiveness make GDB Dashboard highly accessible for a wide range of users and use cases, while still providing basic protections for the original author.

Sources: [LICENSE:1-19]()