<!-- source: DeepWiki mcp.deepwiki.com · repo Hexorg/Ouroboros · page 9 License · fetched 2026-11-16 -->

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE-APACHE](LICENSE-APACHE)
- [LICENSE-MIT](LICENSE-MIT)

</details>



This document provides licensing information for the Ouroboros decompiler project, including the dual-license structure and the terms that govern the use, modification, and distribution of the software.

## Dual License Structure

The Ouroboros project is released under a dual-license arrangement, allowing users to choose between two popular open-source licenses:

- **MIT License** - A permissive license with minimal restrictions
- **Apache License 2.0** - A permissive license with additional patent protections

This dual-licensing approach is common in Rust ecosystem projects and provides maximum flexibility for different use cases and legal requirements.

### License Application Diagram

```mermaid
graph TB
    subgraph "Ouroboros Codebase"
        SRC["Source Code"]
        DOCS["Documentation"]
        BUILD["Build Scripts"]
        TESTS["Test Files"]
    end
    
    subgraph "License Options"
        MIT["MIT License<br/>LICENSE-MIT"]
        APACHE["Apache 2.0<br/>LICENSE-APACHE"]
    end
    
    subgraph "Usage Scenarios"
        PERSONAL["Personal Use"]
        COMMERCIAL["Commercial Use"]
        DERIVATIVE["Derivative Works"]
        DISTRIBUTION["Distribution"]
    end
    
    SRC --> MIT
    SRC --> APACHE
    DOCS --> MIT
    DOCS --> APACHE
    BUILD --> MIT
    BUILD --> APACHE
    TESTS --> MIT
    TESTS --> APACHE
    
    MIT --> PERSONAL
    MIT --> COMMERCIAL
    MIT --> DERIVATIVE
    MIT --> DISTRIBUTION
    
    APACHE --> PERSONAL
    APACHE --> COMMERCIAL
    APACHE --> DERIVATIVE
    APACHE --> DISTRIBUTION
```

Sources: [LICENSE-MIT:1-20](), [LICENSE-APACHE:1-177]()

## MIT License

The MIT License is located in [LICENSE-MIT:1-20]() and provides a simple, permissive licensing approach. Key characteristics include:

- **Minimal Restrictions**: Allows use, modification, and distribution with minimal constraints
- **Attribution Requirement**: Requires inclusion of the copyright notice and license text
- **No Warranty**: Explicitly disclaims warranties and liability

### MIT License Terms Summary

| Permissions | Conditions | Limitations |
|-------------|------------|-------------|
| Commercial use | Include copyright | No liability |
| Distribution | Include license text | No warranty |
| Modification | | |
| Private use | | |

Sources: [LICENSE-MIT:1-20]()

## Apache License 2.0

The Apache License 2.0 is located in [LICENSE-APACHE:1-177]() and provides additional protections and terms beyond the MIT license:

### Key Apache License Features

```mermaid
graph LR
    subgraph "Apache License 2.0 Features"
        PATENT["Patent Grant<br/>Section 3"]
        CONTRIB["Contribution Terms<br/>Section 5"]
        REDISTRIB["Redistribution Rules<br/>Section 4"]
        TRADEMARK["Trademark Restrictions<br/>Section 6"]
        WARRANTY["Warranty Disclaimer<br/>Section 7"]
        LIABILITY["Liability Limitation<br/>Section 8"]
    end
    
    subgraph "Protection Mechanisms"
        DEFENSIVE["Defensive Patent<br/>Termination"]
        NOTICE["NOTICE File<br/>Requirements"]
        MODIFIED["Modified File<br/>Notifications"]
    end
    
    PATENT --> DEFENSIVE
    REDISTRIB --> NOTICE
    REDISTRIB --> MODIFIED
```

Sources: [LICENSE-APACHE:73-87](), [LICENSE-APACHE:89-128](), [LICENSE-APACHE:130-136]()

### Apache License Sections

| Section | Purpose | Key Requirements |
|---------|---------|------------------|
| Copyright License | Grant broad usage rights | Retain copyright notices |
| Patent License | Protection against patent claims | Terminate if patent litigation filed |
| Redistribution | Rules for sharing modified code | Include license, mark changes |
| Contributions | Terms for submitted code | Default to same license terms |

Sources: [LICENSE-APACHE:66-72](), [LICENSE-APACHE:73-87](), [LICENSE-APACHE:89-128](), [LICENSE-APACHE:130-136]()

## License Choice for Users

Users and organizations can choose either license based on their needs:

### When to Choose MIT
- Simpler license terms preferred
- Minimal legal complexity desired
- Standard attribution acceptable

### When to Choose Apache 2.0
- Patent protection important
- Corporate compliance requirements
- Contributing back to project
- Need explicit patent grants

### Contributor License Implications

```mermaid
graph TB
    subgraph "Contribution Process"
        CONTRIB["New Contribution"]
        SUBMIT["Submit to Project"]
    end
    
    subgraph "License Application"
        MIT_TERMS["MIT Terms Apply"]
        APACHE_TERMS["Apache Terms Apply"]
    end
    
    subgraph "Contributor Rights"
        RETAIN["Retain Copyright"]
        GRANT_MIT["Grant MIT Rights"]
        GRANT_APACHE["Grant Apache Rights"]
        PATENT_GRANT["Grant Patent License"]
    end
    
    CONTRIB --> SUBMIT
    SUBMIT --> MIT_TERMS
    SUBMIT --> APACHE_TERMS
    
    MIT_TERMS --> RETAIN
    MIT_TERMS --> GRANT_MIT
    
    APACHE_TERMS --> RETAIN
    APACHE_TERMS --> GRANT_APACHE
    APACHE_TERMS --> PATENT_GRANT
```

Sources: [LICENSE-MIT:3-8](), [LICENSE-APACHE:130-136](), [LICENSE-APACHE:73-87]()

## File Locations

The license files are located at the project root:

- `LICENSE-MIT` - Complete MIT License text
- `LICENSE-APACHE` - Complete Apache License 2.0 text

Both files should be included when redistributing the software, regardless of which license terms you choose to operate under.

## Legal Notice

The software is provided under both licenses simultaneously. Users may choose to operate under either license according to their needs and requirements. This documentation does not constitute legal advice; consult appropriate legal counsel for specific licensing questions.

Sources: [LICENSE-MIT:1-20](), [LICENSE-APACHE:1-177]()