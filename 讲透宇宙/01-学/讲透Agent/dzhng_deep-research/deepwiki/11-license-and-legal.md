<!-- source: DeepWiki mcp.deepwiki.com · repo dzhng/deep-research · page 11 License and Legal · fetched 2026-11-13 -->

# License and Legal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This document provides comprehensive licensing information and legal terms for the Deep Research system. It covers the primary software license, copyright details, usage rights, and legal considerations for both personal and commercial usage.

For information about system configuration and environment setup, see [System Configuration](#5). For deployment options and distribution considerations, see [Deployment Options](#6).

## Software License

The Deep Research system is licensed under the MIT License, one of the most permissive open source licenses available. This license grants broad usage rights while maintaining minimal restrictions.

### MIT License Terms

The complete license text is contained in [LICENSE:1-22](). The key provisions include:

| License Aspect | Details |
|----------------|---------|
| **License Type** | MIT License |
| **Copyright Holder** | David Zhang |
| **Copyright Year** | 2025 |
| **Permissions** | Use, modify, publish, distribute, sublicense, sell |
| **Conditions** | Include copyright notice and license text |
| **Limitations** | No warranty, no liability |

The MIT License grants the following permissions without charge:
- **Use**: Run the software for any purpose
- **Modify**: Make changes to the source code
- **Distribute**: Share copies with others
- **Sublicense**: Apply different license terms to derivative works
- **Sell**: Use in commercial products and services

Sources: [LICENSE:1-22]()

### License Requirements

The only requirement imposed by the MIT License is that the copyright notice and license text must be included in all copies or substantial portions of the software, as specified in [LICENSE:12-13]().

```
The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.
```

This requirement applies to:
- **Source Code Distribution**: When sharing the original source code
- **Binary Distribution**: When distributing compiled or packaged versions
- **Derivative Works**: When creating modified versions or incorporating into larger systems
- **Commercial Products**: When using the software in commercial applications

Sources: [LICENSE:10-13]()

## Copyright Information

The software copyright is held by David Zhang, with the copyright year of 2025 as specified in [LICENSE:3]().

### Licensing Structure

```mermaid
graph TB
    subgraph "Deep Research System"
        DeepResearchCore["Deep Research Core<br/>src/deep-research.ts"]
        CLIInterface["CLI Interface<br/>src/run.ts"]
        APIInterface["HTTP API<br/>src/api.ts"]
        AIProviders["AI Integration<br/>src/ai/providers.ts"]
        TextProcessing["Text Processing<br/>src/ai/text-splitter.ts"]
        Configuration["Configuration<br/>Environment Variables"]
    end
    
    subgraph "MIT License Terms"
        Copyright["Copyright (c) 2025 David Zhang"]
        Permissions["Use, Modify, Distribute, Sublicense, Sell"]
        Conditions["Include Copyright Notice"]
        NoWarranty["No Warranty - As Is"]
    end
    
    subgraph "External Dependencies"
        NodeModules["Node.js Packages<br/>package.json dependencies"]
        AIServices["AI Service APIs<br/>OpenAI, Fireworks"]
        WebServices["Web Scraping APIs<br/>Firecrawl"]
    End
    
    DeepResearchCore --> Copyright
    CLIInterface --> Copyright
    APIInterface --> Copyright
    AIProviders --> Copyright
    TextProcessing --> Copyright
    Configuration --> Copyright
    
    Copyright --> Permissions
    Copyright --> Conditions
    Copyright --> NoWarranty
    
    NodeModules -.-> Copyright
    AIServices -.-> Copyright
    WebServices -.-> Copyright
```

Sources: [LICENSE:1-22]()

## Warranty and Liability Disclaimers

The MIT License includes explicit disclaimers regarding warranty and liability as outlined in [LICENSE:15-21]():

### No Warranty Clause

The software is provided "AS IS" without warranty of any kind, including:
- **Express Warranties**: No explicit guarantees about functionality
- **Implied Warranties**: No implied merchantability or fitness for purpose
- **Performance Guarantees**: No assurance of specific performance levels
- **Bug-Free Operation**: No guarantee that the software will be error-free

### Limitation of Liability

The license explicitly limits liability for:
- **Direct Damages**: Claims arising directly from software use
- **Indirect Damages**: Consequential damages from software failures  
- **Contract Claims**: Breach of contract allegations
- **Tort Claims**: Negligence or other tort-based claims
- **Other Liabilities**: Any other form of legal claim

Sources: [LICENSE:15-21]()

## Third-Party Dependencies and Licensing

The Deep Research system incorporates various third-party components, each with their own licensing terms:

### Dependency Categories

```mermaid
flowchart LR
    subgraph "Deep Research MIT License"
        CoreSystem["Core System<br/>MIT Licensed"]
    end
    
    subgraph "Runtime Dependencies"
        NodeJS["Node.js Runtime<br/>Various Licenses"]
        NPMPackages["NPM Dependencies<br/>package.json"]
    end
    
    subgraph "External API Services"
        OpenAIAPI["OpenAI API<br/>Commercial Terms"]
        FireworksAPI["Fireworks AI<br/>Commercial Terms"]
        FirecrawlAPI["Firecrawl API<br/>Commercial Terms"]
    end
    
    subgraph "Development Tools"
        TypeScript["TypeScript<br/>Apache 2.0"]
        ESLint["Code Quality Tools<br/>Various Licenses"]
        Docker["Container Runtime<br/>Apache 2.0"]
    end
    
    CoreSystem --> NodeJS
    CoreSystem --> NPMPackages
    CoreSystem --> OpenAIAPI
    CoreSystem --> FireworksAPI
    CoreSystem --> FirecrawlAPI
    
    CoreSystem -.-> TypeScript
    CoreSystem -.-> ESLint
    CoreSystem -.-> Docker
```

### License Compatibility

The MIT License is highly compatible with most other open source licenses, allowing integration with:
- **Apache 2.0 Licensed** components
- **BSD Licensed** components  
- **ISC Licensed** components
- **Permissive Commercial** licenses

However, users should verify compatibility when:
- Integrating with GPL-licensed components
- Using in projects with copyleft requirements
- Distributing under different license terms

Sources: [LICENSE:1-22]()

## Commercial Usage Rights

The MIT License explicitly permits commercial usage through the rights granted in [LICENSE:5-9]():

### Commercial Applications

The license permits:
- **Commercial Distribution**: Selling the software or products containing it
- **Service Integration**: Using in commercial web services or APIs
- **Enterprise Deployment**: Internal use within commercial organizations
- **SaaS Applications**: Hosting as a commercial service
- **Derivative Products**: Creating commercial products based on the software

### Revenue Generation

Users may:
- Charge fees for software distribution
- Offer commercial support services
- Create proprietary extensions
- Bundle with commercial products
- Monetize derivative works

The only requirement is maintaining the copyright notice and license text in distributed software.

Sources: [LICENSE:5-10]()

## Legal Considerations

### Distribution Requirements

When distributing the Deep Research system or derivative works:

| Distribution Method | Copyright Requirement |
|--------------------|-----------------------|
| **Source Code** | Include LICENSE file in root directory |
| **Binary/Executable** | Include license text in documentation or about dialog |
| **Docker Images** | Include LICENSE file in container filesystem |
| **API Services** | Provide license information in service documentation |
| **Modified Versions** | Maintain original copyright notice plus modifications |

### Compliance Best Practices

For organizations using the Deep Research system:

1. **Maintain Documentation**: Keep records of license compliance
2. **Include Notices**: Ensure copyright notices appear in distributions
3. **Review Dependencies**: Audit third-party component licenses
4. **Legal Review**: Have legal counsel review commercial usage plans
5. **Attribution**: Provide appropriate credit in documentation

Sources: [LICENSE:12-13]()

## Contact and Attribution

For licensing questions or commercial partnerships, contact the copyright holder David Zhang as indicated in [LICENSE:3]().

When attributing the software, use:
```
Deep Research System
Copyright (c) 2025 David Zhang
Licensed under the MIT License
```

This attribution should appear in:
- Software documentation
- About dialogs or help systems
- Distribution packages
- Commercial product acknowledgments

Sources: [LICENSE:1-22]()