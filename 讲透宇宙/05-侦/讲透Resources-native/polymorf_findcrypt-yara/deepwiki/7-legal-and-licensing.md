<!-- source: DeepWiki mcp.deepwiki.com · repo polymorf/findcrypt-yara · page 7 Legal and Licensing · fetched 2026-11-16 -->

# Legal and Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This document covers the legal terms, licensing information, and usage rights for the findcrypt-yara project. It explains the BSD 3-Clause License under which the software is distributed and outlines the rights and obligations for users, contributors, and distributors.

For information about contributing code or extending the plugin, see [Development and Contribution](#6).

## License Overview

The findcrypt-yara project is distributed under the BSD 3-Clause License, a permissive open-source license that allows broad usage rights while maintaining copyright attribution requirements. The complete license text is contained in [LICENSE:1-30]().

### License Structure

```mermaid
graph TB
    A["BSD 3-Clause License"] --> B["Copyright Notice"]
    A --> C["Permitted Uses"]
    A --> D["Conditions"]
    A --> E["Disclaimers"]
    
    B --> B1["Copyright (c) 2019, BERARD David"]
    
    C --> C1["Use in source form"]
    C --> C2["Use in binary form"]
    C --> C3["Modification"]
    C --> C4["Distribution"]
    C --> C5["Private use"]
    C --> C6["Commercial use"]
    
    D --> D1["Retain copyright notice"]
    D --> D2["Retain license text"]
    D --> D3["Retain disclaimer"]
    D --> D4["No endorsement using contributor names"]
    
    E --> E1["No warranty"]
    E --> E2["Limited liability"]
    E --> E3["AS IS provision"]
```

Sources: [LICENSE:1-30]()

## Copyright Information

The findcrypt-yara project is copyrighted by BERARD David as of 2019, as specified in [LICENSE:3](). All rights are reserved to the copyright holder, subject to the permissions granted under the BSD 3-Clause License terms.

### Copyright Holder Details

| Field | Value |
|-------|--------|
| Copyright Holder | BERARD David |
| Copyright Year | 2019 |
| License Type | BSD 3-Clause |
| All Rights Reserved | Yes (subject to license permissions) |

Sources: [LICENSE:3-4]()

## Permitted Uses

The BSD 3-Clause License grants broad permissions for both source and binary forms of the software, as outlined in [LICENSE:6-7]().

### Usage Rights Matrix

```mermaid
graph LR
    A["findcrypt-yara"] --> B["Source Code Use"]
    A --> C["Binary Distribution"]
    A --> D["Modification"]
    A --> E["Commercial Use"]
    
    B --> B1["✓ Permitted"]
    C --> C1["✓ Permitted"]  
    D --> D1["✓ Permitted"]
    E --> E1["✓ Permitted"]
    
    B1 --> F["With Conditions"]
    C1 --> F
    D1 --> F
    E1 --> F
    
    F --> G["Retain Copyright Notice"]
    F --> H["Include License Text"]
    F --> I["Include Disclaimer"]
    F --> J["No Endorsement Claims"]
```

Sources: [LICENSE:6-18]()

## Redistribution Requirements

### Source Code Redistribution

When redistributing the plugin in source code form, the following elements must be retained as specified in [LICENSE:9-10]():

- Copyright notice
- List of conditions
- Disclaimer text

### Binary Redistribution

For binary form distributions, the requirements from [LICENSE:12-14]() include:

- Reproduce copyright notice in documentation
- Include list of conditions in documentation  
- Include disclaimer in documentation or materials

### Attribution Requirements

The license explicitly prohibits using the copyright holder's name or contributor names to endorse or promote derivative products without written permission, as stated in [LICENSE:16-18]().

Sources: [LICENSE:9-18]()

## Warranty Disclaimers and Liability Limitations

### No Warranty Provision

The software is provided "AS IS" without any warranties, as explicitly stated in [LICENSE:20-23](). This includes but is not limited to:

- No implied warranties of merchantability
- No fitness for particular purpose guarantees
- No express warranties of any kind

### Liability Limitations

The license contains comprehensive liability limitations outlined in [LICENSE:24-29](), protecting copyright holders and contributors from:

| Damage Type | Coverage |
|-------------|----------|
| Direct damages | Limited |
| Indirect damages | Limited |
| Incidental damages | Limited |
| Special damages | Limited |
| Exemplary damages | Limited |
| Consequential damages | Limited |

This includes damages for:
- Procurement of substitute goods or services
- Loss of use, data, or profits
- Business interruption

### Theories of Liability

The limitation applies regardless of the legal theory, including:
- Contract claims
- Strict liability
- Tort (including negligence)

Sources: [LICENSE:20-29]()

## Usage Scenarios and Compliance

### End User Compliance

```mermaid
graph TD
    A["End User"] --> B["Download Plugin"]
    B --> C["Install in IDA Pro"]
    C --> D["Use for Analysis"]
    
    D --> E["Personal Use"]
    D --> F["Commercial Use"]
    
    E --> G["No Additional Requirements"]
    F --> G
    
    G --> H["Comply with IDA Pro License"]
    G --> I["Acknowledge findcrypt-yara License"]
```

### Distributor Compliance

For parties redistributing the plugin, compliance requirements vary by distribution method:

| Distribution Type | Requirements |
|------------------|--------------|
| Source code packages | Include [LICENSE:1-30]() file |
| Binary distributions | Include copyright and license in documentation |
| Modified versions | Retain original copyright, add modification notices |
| Commercial products | Include attribution, cannot claim endorsement |

### Integration Compliance

When integrating findcrypt-yara into larger systems:

1. Retain the complete license text from [LICENSE:1-30]()
2. Maintain copyright attribution to BERARD David
3. Include disclaimers in end-user documentation
4. Avoid claiming endorsement by original authors

Sources: [LICENSE:1-30]()

## Third-Party Dependencies

While the findcrypt-yara license covers the plugin code itself, users must also comply with licenses for:

- IDA Pro (commercial license required)
- YARA Python bindings (Apache License 2.0)
- Python runtime (Python Software Foundation License)

The BSD 3-Clause License of findcrypt-yara is compatible with these dependencies, allowing combined usage in most scenarios.

Sources: [LICENSE:1-30]()