<!-- source: DeepWiki mcp.deepwiki.com · repo github/copilot-cli · page 8 Legal & Licensing · fetched 2026-11-19 -->

# Legal & Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE.md](LICENSE.md)

</details>



## Purpose and Scope

This page summarizes the license terms for GitHub Copilot CLI, including the grant to install and run the software, limits on redistribution and modification, and the relationship between the software license and third-party service terms. It provides a high-level overview; see the child pages for details. [LICENSE.md:3-20]()

For details on the license grant and redistribution conditions, see [License Terms & Redistribution](#8.1). For prohibited uses, service dependencies, and termination, see [Usage Restrictions & Compliance](#8.2).

Sources: [LICENSE.md:3-20]()

## License Overview

`LICENSE.md` grants a non-exclusive, non-transferable, royalty-free right to install and run the software. It also permits redistribution in limited circumstances, subject to conditions and scope limitations. The license reserves rights not expressly granted. [LICENSE.md:3-4] [LICENSE.md:6-23]()

### License Structure and Scope

This map connects the license’s stated permissions and restrictions to the software they govern. [LICENSE.md:3-20]()

**Entity Mapping: License Terms to Software**

```mermaid
graph LR
    LICENSE_MD["LICENSE.md"] --> SOFTWARE["GitHub Copilot CLI Software"]
    LICENSE_MD --> GRANT["Install and run"]
    LICENSE_MD --> REDISTRIBUTION["Conditional redistribution"]
    SOFTWARE --> RESTRICTIONS["Modification and derivative works restricted"]
    SOFTWARE --> NOTICES["Proprietary notices must be retained"]
```

Sources: [LICENSE.md:3-20]()

## License Grant and Redistribution

Redistribution is allowed only for unmodified copies included as part of an application or service that provides material functionality beyond the software itself. The redistribution conditions also require including the license and retaining applicable notices, and licensing the surrounding application or service independently. [LICENSE.md:6-13]()

For a full breakdown of these conditions and the scope of the grant, see [License Terms & Redistribution](#8.1).

### Redistribution Decision Flow

The diagram summarizes the conditions stated for redistribution; it is not a substitute for the full license terms. [LICENSE.md:6-13]()

```mermaid
graph TD
    START["Redistribution proposed"] --> UNMODIFIED["Software unmodified?"]
    UNMODIFIED -->|"No"| STOP["Not permitted by stated conditions"]
    UNMODIFIED -->|"Yes"| MATERIAL["Part of an application or service with material functionality beyond the software?"]
    MATERIAL -->|"No"| STOP
    MATERIAL -->|"Yes"| STANDALONE["Standalone or primary product?"]
    STANDALONE -->|"Yes"| STOP
    STANDALONE -->|"No"| NOTICES["License and applicable notices included?"]
    NOTICES -->|"No"| STOP
    NOTICES -->|"Yes"| INDEPENDENT["Surrounding application or service licensed independently?"]
    INDEPENDENT -->|"No"| STOP
    INDEPENDENT -->|"Yes"| ALLOWED["Conditions stated in LICENSE.md are met"]
```

Sources: [LICENSE.md:6-13]()

## Usage Restrictions & Compliance

The license does not grant rights to modify, adapt, translate, or create derivative works of the software. It also restricts redistribution outside the stated conditions, removal or alteration of proprietary notices, and use of GitHub branding except as needed to identify the software. [LICENSE.md:15-20]()

For details on these restrictions and the consequences of non-compliance, see [Usage Restrictions & Compliance](#8.2).

### Service Dependency Model

The software license governs rights to use the software; it does not grant access rights to GitHub, Microsoft, or other third-party services. Such access may require separate accounts, subscriptions, licenses, authorizations, or entitlements, and is subject to the applicable service terms and privacy notices. [LICENSE.md:34-36]()

**Entity Mapping: Software License and Service Terms**

```mermaid
graph LR
    SOFTWARE["GitHub Copilot CLI Software"] --> LICENSE_MD["LICENSE.md"]
    SOFTWARE --> SERVICE_ACCESS["Access to third-party services may be enabled"]
    SERVICE_ACCESS --> SERVICE_TERMS["Applicable service terms and privacy notices"]
    SERVICE_ACCESS --> ENTITLEMENT["Separate account, subscription, license, authorization, or entitlement may be required"]
    M365["Microsoft 365 services"] --> PRODUCT_TERMS["Microsoft Product Terms and applicable subscription agreement"]
```

Sources: [LICENSE.md:34-36]()

## Warranty and Liability

The software is provided “AS IS,” without express, implied, or statutory warranties, including warranties of merchantability, fitness for a particular purpose, and non-infringement. The license places the risk arising from use of the software on the user and limits GitHub’s and its licensors’ liability to the maximum extent permitted by law. [LICENSE.md:25-29]()

| Legal category | Summary |
| :--- | :--- |
| Warranty | Software provided “AS IS,” without warranty |
| Risk | Risk arising from use remains with the user |
| Liability | Liability limited to the maximum extent permitted by law |
| Ownership | GitHub and its licensors retain rights not expressly granted |

Sources: [LICENSE.md:22-29]()

## Termination

The license terminates automatically if its terms are not followed. Upon termination, the user must cease all use and distribution of the software. [LICENSE.md:31-32]()

For details on compliance and termination, see [Usage Restrictions & Compliance](#8.2).

Sources: [LICENSE.md:31-32]()

---

