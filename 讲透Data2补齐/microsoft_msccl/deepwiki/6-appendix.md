<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/msccl · page 6 Appendix · fetched 2026-11-22 -->

# Appendix

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/debian/copyright](pkg/debian/copyright)

</details>



This appendix provides legal documentation, licensing information, copyright attributions, and acknowledgments for the MSCCL (Microsoft Collective Communication Library) project. This includes license terms, third-party component attributions, and funding acknowledgments that govern the use and distribution of the codebase.

For information about the main MSCCL architecture and systems, see [MSCCL Overview](#1). For build system information, see [Build System](#5).

## License Information

The MSCCL project is distributed under a BSD-style license originally established by NVIDIA Corporation. The license permits both source and binary redistribution with specific attribution requirements.

### Primary License Terms

The software is governed by a three-clause BSD license that provides the following permissions and restrictions:

| Permission | Requirement |
|------------|-------------|
| Source redistribution | Must retain copyright notice, conditions, and disclaimer |
| Binary redistribution | Must include copyright notice, conditions, and disclaimer in documentation |
| Commercial use | Permitted without endorsement restrictions |
| Modification | Permitted with proper attribution |

The license explicitly prohibits the use of contributor names (NVIDIA CORPORATION, Lawrence Berkeley National Laboratory, U.S. Department of Energy) for endorsement or promotion without written permission.

**License Structure Diagram**

```mermaid
graph TD
    MSCCLProject["MSCCL Project"] --> PrimaryLicense["BSD 3-Clause License"]
    MSCCLProject --> ThirdPartyComponents["Third-party Components"]
    
    PrimaryLicense --> SourceRedist["Source Redistribution"]
    PrimaryLicense --> BinaryRedist["Binary Redistribution"]
    PrimaryLicense --> CommercialUse["Commercial Use"]
    
    SourceRedist --> RetainCopyright["Retain Copyright Notice"]
    SourceRedist --> RetainConditions["Retain License Conditions"]
    SourceRedist --> RetainDisclaimer["Retain Disclaimer"]
    
    BinaryRedist --> IncludeNotice["Include Notice in Documentation"]
    BinaryRedist --> IncludeConditions["Include Conditions"]
    BinaryRedist --> IncludeDisclaimer["Include Disclaimer"]
    
    ThirdPartyComponents --> NVTXProject["NVIDIA Tools Extension SDK"]
    NVTXProject --> NVTXLicense["Separate NVTX License"]
```

Sources: [pkg/debian/copyright:1-40]()

## Copyright Attribution

### Primary Copyright Holders

The MSCCL codebase contains copyright attributions to multiple entities reflecting its development history and funding sources.

**Copyright Hierarchy**

```mermaid
graph TB
    MSCCLCopyright["MSCCL Copyright Structure"] --> NVIDIACopyright["NVIDIA CORPORATION"]
    MSCCLCopyright --> LBNLAttribution["Lawrence Berkeley National Laboratory"]
    MSCCLCopyright --> DOEAttribution["U.S. Department of Energy"]
    
    NVIDIACopyright --> CopyrightPeriod["2015-2020"]
    NVIDIACopyright --> AllRightsReserved["All Rights Reserved"]
    
    LBNLAttribution --> SubcontractWork["Subcontract 7078610"]
    DOEAttribution --> FundingSource["Development Funding"]
    SubcontractWork --> LBNLAttribution
    FundingSource --> LBNLAttribution
    
    MSCCLCopyright --> MicrosoftContrib["Microsoft Contributions"]
    MicrosoftContrib --> MSCCLExtensions["MSCCL-specific Extensions"]
```

### Attribution Requirements

The copyright notice must be preserved in the following format for any redistribution:

- Copyright holder: NVIDIA CORPORATION
- Copyright period: 2015-2020  
- Rights statement: All rights reserved
- Additional attributions: Lawrence Berkeley National Laboratory, U.S. Department of Energy

Sources: [pkg/debian/copyright:2]()

## Third-party Components

### NVIDIA Tools Extension SDK

The codebase incorporates components from the NVIDIA Tools Extension SDK (NVTX) project, which provides profiling and debugging capabilities.

| Component | Source | License Location |
|-----------|--------|------------------|
| NVTX SDK | https://github.com/NVIDIA/NVTX | Separate license terms |
| Integration files | Embedded in MSCCL | See NVTX repository |

**Third-party Integration Structure**

```mermaid
graph LR
    MSCCLCodebase["MSCCL Codebase"] --> CoreMSCCL["Core MSCCL Code"]
    MSCCLCodebase --> NVTXComponents["NVTX Components"]
    
    CoreMSCCL --> BSDLicense["BSD License"]
    NVTXComponents --> NVTXLicense["NVTX License"]
    
    NVTXComponents --> ProfilingSupport["Profiling Support"]
    NVTXComponents --> DebuggingTools["Debugging Tools"]
    NVTXComponents --> TracingCapabilities["Tracing Capabilities"]
    
    NVTXLicense --> NVTXRepository["github.com/NVIDIA/NVTX"]
    NVTXRepository --> SeparateTerms["Separate License Terms"]
```

Users must consult the NVTX repository for specific license terms governing the embedded NVTX components.

Sources: [pkg/debian/copyright:33-39]()

## Funding Acknowledgments

### U.S. Department of Energy

The development of MSCCL was funded by the U.S. Department of Energy under a specific subcontract arrangement with Lawrence Berkeley National Laboratory.

**Funding Structure**

```mermaid
graph TD
    DOEFunding["U.S. Department of Energy"] --> Subcontract["Subcontract 7078610"]
    Subcontract --> LBNL["Lawrence Berkeley National Laboratory"]
    LBNL --> MSCCLDevelopment["MSCCL Development"]
    
    DOEFunding --> FederalFunding["Federal Research Funding"]
    FederalFunding --> PublicBenefit["Public Benefit Research"]
    
    MSCCLDevelopment --> OpenSource["Open Source Release"]
    MSCCLDevelopment --> CommunityBenefit["Community Benefit"]
```

### Funding Details

- **Funding Agency**: U.S. Department of Energy
- **Subcontract Number**: 7078610
- **Recipient Institution**: Lawrence Berkeley National Laboratory
- **Purpose**: Software development for collective communication libraries

This funding acknowledgment must be preserved in any derivative works or redistributions of the software.

Sources: [pkg/debian/copyright:29-31]()

## Legal Disclaimers

### Warranty Disclaimer

The software is provided "AS IS" without warranties of any kind, including but not limited to:

- Merchantability
- Fitness for a particular purpose
- Non-infringement
- Accuracy or completeness

### Liability Limitations

Contributors and copyright holders are not liable for:

- Direct damages
- Indirect damages  
- Incidental damages
- Special damages
- Exemplary damages
- Consequential damages

This includes but is not limited to procurement of substitute goods or services, loss of use, data, or profits, or business interruption.

### Legal Theory Coverage

The liability limitations apply regardless of the legal theory under which claims are brought:

- Contract law
- Strict liability
- Tort (including negligence)

Sources: [pkg/debian/copyright:17-27]()

## Compliance Requirements

### Distribution Requirements

Any redistribution of MSCCL in source or binary form must:

1. **Include complete copyright notice** from [pkg/debian/copyright:2]()
2. **Preserve license conditions** as specified in [pkg/debian/copyright:4-15]()
3. **Include warranty disclaimer** from [pkg/debian/copyright:17-27]()
4. **Acknowledge funding sources** per [pkg/debian/copyright:29-31]()
5. **Reference third-party components** as noted in [pkg/debian/copyright:33-39]()

### Endorsement Restrictions

The names of copyright holders and contributors may not be used to endorse or promote products derived from this software without specific prior written permission.

Sources: [pkg/debian/copyright:12-15]()