<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/OmniParser · page 8 Legal and Security · fetched 2026-11-19 -->

# Legal and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)

</details>



## Purpose and Scope

This document covers the licensing terms, security policies, and compliance requirements for the OmniParser repository. It addresses both the source code license (Creative Commons Attribution 4.0 International) and the distinct licensing of model weights distributed via HuggingFace Hub. This page also documents the security vulnerability reporting process managed by Microsoft Security Response Center (MSRC).

For information about model weight distribution and download procedures, see [Model Weight Management](#4.4). For API usage terms when deploying OmniParser as a service, see [OmniParser Server API](#7.1).

---

## Repository License

The OmniParser repository is licensed under **Creative Commons Attribution 4.0 International (CC BY 4.0)**, as specified in [LICENSE:1-395](). This license applies to all source code, documentation, configuration files, and other materials in the repository except where explicitly noted.

### Key Terms

The CC BY 4.0 license permits:
- **Reproduction and sharing** of the licensed material in whole or in part
- **Production and sharing of adapted material** (derivatives)
- **Commercial and non-commercial use**
- **Distribution in any medium or format**

The license requires:
- **Attribution** to the original creators as specified in [LICENSE:215-259]()
- **Indication of modifications** if you alter the licensed material
- **License notice** included with any distribution
- **No additional restrictions** that limit others' rights under the license

### Disclaimer of Warranties

The license includes comprehensive warranty disclaimers and liability limitations as specified in [LICENSE:284-310](). The material is provided "AS-IS" with no warranties of merchantability, fitness for purpose, or non-infringement.

**Sources:** [LICENSE:1-395](), [README.md:9]()

---

## Model Weights Licensing

Model weights distributed on HuggingFace Hub have **separate licenses** from the repository code. Each model checkpoint has distinct licensing terms inherited from the underlying model architectures.

### License Summary by Model

| Model Component | License | Rationale | HuggingFace Path |
|----------------|---------|-----------|------------------|
| `icon_detect_v3` | **MIT** | Based on MIT-licensed YOLOv9 implementation | `microsoft/OmniParser-v2.0/icon_detect_v3/` |
| `icon_detect` (earlier versions) | **AGPL-3.0** | Inherited from Ultralytics-based YOLO | `microsoft/OmniParser-v2.0/icon_detect/` |
| `icon_caption_florence` | **MIT** | Florence2 base model license | `microsoft/OmniParser-v2.0/icon_caption/` |
| `icon_caption_blip2` | **MIT** | BLIP2 base model license | `microsoft/OmniParser/icon_caption_blip2/` |

**Sources:** [README.md:70-71]()

### MIT License Implications for `icon_detect_v3`

The `icon_detect_v3` model, introduced in OmniParser V2, is based on an MIT-licensed YOLOv9 implementation [README.md:70](). This is a change from earlier versions of `icon_detect` which were AGPL-licensed. The MIT license is permissive and allows:
- Commercial and private use
- Modification and distribution
- Sublicensing

The MIT License only requires:
- Preservation of copyright notice
- Inclusion of license text in distributions

### AGPL License Implications for Earlier `icon_detect` Versions

Earlier `icon_detect` models (not `v3`) are licensed under the **GNU Affero General Public License v3.0 (AGPL-3.0)** due to their inheritance from the Ultralytics YOLO architecture [README.md:70](). This license has specific requirements:

- **Source code disclosure**: If you deploy an AGPL-licensed `icon_detect` as a network service, you must make the complete source code available to users.
- **Copyleft**: Derivative works must also be licensed under AGPL-3.0.
- **Network use clause**: The AGPL's "network use" provision extends GPL requirements to software accessed over a network.

**Compliance Note**: If you deploy the OmniParser Server (FastAPI service at `:8000`) using an AGPL-licensed `icon_detect` model, you are providing software over a network and must comply with AGPL Section 13 requirements for source code availability.

### MIT License for Caption Models

The `icon_caption_florence` and `icon_caption_blip2` models use the **MIT License**, which is permissive and allows:
- Commercial and private use
- Modification and distribution
- Sublicensing

The MIT License only requires:
- Preservation of copyright notice
- Inclusion of license text in distributions

**Sources:** [README.md:70-71]()

---

## License Compliance Architecture

The following diagram shows how different licenses apply to different components when deploying OmniParser:

```mermaid
graph TB
    subgraph "Repository Code - CC BY 4.0"
        SourceCode["Source Code<br/>(Python files, configs)"]
        DemoNotebook["demo.ipynb"]
        GradioDemo["gradio_demo.py"]
        FastAPIServer["omniparser_server.py"]
        UtilCode["util/utils.py<br/>util/box_annotator.py"]
    end
    
    subgraph "Model Weights - Separate Licenses"
        IconDetectV3["weights/icon_detect_v3/<br/>MIT"]
        IconDetectOld["weights/icon_detect/<br/>AGPL-3.0"]
        IconCaptionFlorence["weights/icon_caption_florence/<br/>MIT"]
        IconCaptionBLIP["weights/icon_caption_blip2/<br/>MIT"]
    end
    
    subgraph "Deployment Scenarios"
        LocalUse["Local Use<br/>(demo.ipynb, gradio_demo.py)"]
        NetworkService["Network Service<br/>(OmniParser Server :8000)"]
    end
    
    subgraph "License Requirements"
        CCAttribution["CC BY 4.0:<br/>Attribution required"]
        AGPLCompliance["AGPL-3.0:<br/>Source disclosure for network use<br/>(if using old icon_detect)"]
        MITCompliance["MIT:<br/>Copyright notice preserved"]
    end
    
    SourceCode --> LocalUse
    SourceCode --> NetworkService
    IconDetectV3 --> LocalUse
    IconDetectV3 --> NetworkService
    IconDetectOld --> LocalUse
    IconDetectOld --> NetworkService
    IconCaptionFlorence --> LocalUse
    IconCaptionFlorence --> NetworkService
    IconCaptionBLIP --> LocalUse
    IconCaptionBLIP --> NetworkService
    
    LocalUse --> CCAttribution
    LocalUse --> MITCompliance
    
    NetworkService --> CCAttribution
    NetworkService --> MITCompliance
    NetworkService -- "If using IconDetectOld" --> AGPLCompliance
    
    style IconDetectOld fill:#ffe6e6
    style AGPLCompliance fill:#ffe6e6
```

**Sources:** [README.md:70-71](), [LICENSE:1-395]()

---

## Model Distribution and License Tracking

The following diagram shows how licenses are associated with models through the distribution pipeline:

```mermaid
graph TB
    subgraph "Upstream Sources"
        YOLOv9Repo["YOLOv9 Implementation<br/>MIT"]
        UltralyticsYOLO["Ultralytics YOLO<br/>AGPL-3.0"]
        Florence2Repo["Florence2 Model<br/>Microsoft<br/>MIT"]
    end
    
    subgraph "HuggingFace Hub"
        HFRepoV2["microsoft/OmniParser-v2.0"]
        HFRepoV1["microsoft/OmniParser"]
        DetectV3License["icon_detect_v3/LICENSE<br/>MIT text"]
        DetectOldLicense["icon_detect/LICENSE<br/>AGPL-3.0 text"]
        CaptionLicense["icon_caption/LICENSE<br/>MIT text"]
    end
    
    subgraph "Local Deployment"
        LocalWeights["weights/ directory"]
        DetectV3Local["weights/icon_detect_v3/model.pt"]
        DetectOldLocal["weights/icon_detect/model.pt"]
        CaptionLocal["weights/icon_caption_florence/"]
        LicenseFiles["LICENSE files copied"]
    end
    
    subgraph "Code References"
        ParseModel["parse.py:get_som_labeled_img()"]
        LoadDetect["Loads icon_detect model"]
        LoadCaption["Loads icon_caption model"]
    end
    
    YOLOv9Repo --> HFRepoV2
    UltralyticsYOLO --> HFRepoV1
    Florence2Repo --> HFRepoV2
    
    HFRepoV2 --> DetectV3License
    HFRepoV1 --> DetectOldLicense
    HFRepoV2 --> CaptionLicense
    
    HFRepoV2 -->|"huggingface-cli download<br/>(v3)"| LocalWeights
    HFRepoV1 -->|"huggingface-cli download<br/>(old)"| LocalWeights
    DetectV3License --> LicenseFiles
    DetectOldLicense --> LicenseFiles
    CaptionLicense --> LicenseFiles
    
    DetectV3Local --> LoadDetect
    DetectOldLocal --> LoadDetect
    CaptionLocal --> LoadCaption
    LoadDetect --> ParseModel
    LoadCaption --> ParseModel
    
    style DetectOldLicense fill:#ffe6e6
    style DetectOldLocal fill:#ffe6e6
```

**Sources:** [README.md:36-41](), [README.md:70-71]()

---

## Security Policy

OmniParser follows Microsoft's standard security policies for open source projects, as documented in [SECURITY.md:1-41](). Microsoft takes security seriously across all repositories managed through its GitHub organizations.

### Reporting Security Vulnerabilities

**DO NOT** report security vulnerabilities through public GitHub issues as stated in [SECURITY.md:11]().

Instead, follow this process:

1. **Primary Method**: Report to Microsoft Security Response Center (MSRC) at https://msrc.microsoft.com/create-report
2. **Alternative Method**: Email secure@microsoft.com (optionally encrypted with [MSRC PGP key](https://aka.ms/security.md/msrc/pgp))
3. **Expected Response**: Within 24 hours as specified in [SECURITY.md:17]()

### Required Information for Vulnerability Reports

When reporting a security issue, include as stated in [SECURITY.md:19-29]():

- **Issue type** (e.g., buffer overflow, SQL injection, cross-site scripting)
- **Full paths** of source files related to the issue
- **Location** of affected source code (tag/branch/commit or direct URL)
- **Special configuration** required to reproduce
- **Step-by-step reproduction instructions**
- **Proof-of-concept or exploit code** (if possible)
- **Impact assessment** including how an attacker might exploit the issue

### Security Response Workflow

```mermaid
graph LR
    Reporter["Security<br/>Researcher"]
    PublicIssue["GitHub Issue<br/>(DO NOT USE)"]
    MSRC["Microsoft Security<br/>Response Center"]
    Triage["Security Team<br/>Triage"]
    Response["Response within<br/>24 hours"]
    Investigation["Investigation<br/>& Patching"]
    CVD["Coordinated<br/>Vulnerability<br/>Disclosure"]
    
    Reporter -->|"INCORRECT"| PublicIssue
    Reporter -->|"CORRECT"| MSRC
    MSRC --> Triage
    Triage --> Response
    Response --> Investigation
    Investigation --> CVD
    
    PublicIssue -.->|"Redirected"| MSRC
    
    style PublicIssue fill:#ffe6e6
    style MSRC fill:#e6ffe6
```

**Sources:** [SECURITY.md:1-41]()

### Coordinated Vulnerability Disclosure

Microsoft follows the principle of **Coordinated Vulnerability Disclosure (CVD)** as stated in [SECURITY.md:39](). This means:
- Security researchers work with Microsoft to resolve issues before public disclosure
- Patches are developed and released in coordination with researchers
- Public disclosure occurs after fixes are available

### Bug Bounty Program

Complete vulnerability reports may be eligible for Microsoft Bug Bounty Program awards. Details available at https://aka.ms/security.md/msrc/bounty as referenced in [SECURITY.md:31]().

**Sources:** [SECURITY.md:9-40]()

---

## Security Considerations for Deployment

When deploying OmniParser components, consider the following security implications:

### OmniParser Server (FastAPI)

The FastAPI server at [omniparser_server.py:1-100]() exposes HTTP endpoints for screen parsing:
- **Authentication**: No built-in authentication in default configuration
- **Input validation**: Accepts arbitrary image files via POST requests
- **Network exposure**: Listens on `:8000` by default
- **Resource consumption**: Model inference can be resource-intensive

**Recommendation**: Deploy behind authentication layer and rate limiting when exposed to untrusted networks.

### OmniBox Windows VM

The Docker-containerized Windows 11 VM presents unique security considerations:
- **Network services**: Flask server (`:5000`), VNC (`:8006`), RDP (`:3389`)
- **Privileged operations**: VM has full Windows API access for automation
- **Data persistence**: `win11storage/` volume persists across container restarts
- **Isolation**: Container provides process isolation but not full VM security

**Recommendation**: Run on isolated networks with firewall rules restricting access to trusted sources.

### Gradio Applications

Both `app.py` and `app_new.py` expose web interfaces that:
- Accept arbitrary user inputs and task descriptions
- Execute actions on the Windows VM through the agent
- Display live VNC streams of the desktop
- Store API keys in session state

**Recommendation**: Do not expose to public internet without authentication and consider implications of allowing arbitrary task execution.

**Sources:** [omniparser_server.py](), [app.py](), [app_new.py](), [omnibox_windows11/]()

---

## Third-Party Dependencies

OmniParser relies on numerous third-party Python packages specified in `requirements.txt`. Each dependency has its own license:

### Major Dependencies and Their Licenses

| Package | License | Usage in OmniParser |
|---------|---------|---------------------|
| `torch` | BSD-3-Clause | Deep learning framework for models |
| `transformers` | Apache-2.0 | HuggingFace model loading |
| `ultralytics` | AGPL-3.0 | YOLO model implementation |
| `gradio` | Apache-2.0 | Web UI framework |
| `fastapi` | MIT | API server framework |
| `anthropic` | MIT | Claude API client |
| `openai` | Apache-2.0 | OpenAI API client |
| `pillow` | HPND | Image processing |
| `easyocr` | Apache-2.0 | OCR functionality |
| `paddleocr` | Apache-2.0 | Alternative OCR backend |

**Note**: The `ultralytics` package (AGPL-3.0) is a dependency of earlier `icon_detect` models and extends AGPL requirements to any system using it. If using `icon_detect_v3`, the `ultralytics` dependency is still present but the `icon_detect_v3` model itself is MIT-licensed.

### Dependency License Compliance

```mermaid
graph TB
    subgraph "Permissive Licenses"
        MIT["MIT<br/>fastapi, pillow, anthropic"]
        Apache["Apache-2.0<br/>transformers, gradio,<br/>openai, easyocr, paddleocr"]
        BSD["BSD-3-Clause<br/>torch"]
    end
    
    subgraph "Copyleft Licenses"
        AGPL["AGPL-3.0<br/>ultralytics"]
    end
    
    subgraph "OmniParser Components"
        IconDetectCode["icon_detect model<br/>loading code"]
        OtherCode["Other components"]
    end
    
    AGPL --> IconDetectCode
    MIT --> OtherCode
    Apache --> OtherCode
    BSD --> OtherCode
    
    IconDetectCode -->|"Copyleft propagation<br/>(if using AGPL icon_detect)"| DeploymentReq["Network deployment<br/>requires source<br/>disclosure"]
    
    style AGPL fill:#ffe6e6
    style DeploymentReq fill:#ffe6e6
```

**Sources:** [requirements.txt]()

---

## Attribution and Citation

The CC BY 4.0 license requires proper attribution when using OmniParser. Microsoft provides a standard citation format in [README.md:73-86]():

```bibtex
@misc{lu2024omniparserpurevisionbased,
      title={OmniParser for Pure Vision Based GUI Agent}, 
      author={Yadong Lu and Jianwei Yang and Yelong Shen and Ahmed Awadallah},
      year={2024},
      eprint={2408.00203},
      archivePrefix={arXiv},
      primaryClass={cs.CV},
      url={https://arxiv.org/abs/2408.00203}, 
}
```

### Attribution Requirements

When sharing or adapting OmniParser:
1. **Retain copyright notices** from source files
2. **Include LICENSE file** with distributions
3. **Cite the paper** in research publications
4. **Indicate modifications** if you alter the code
5. **Include license link** in documentation

**Sources:** [README.md:72-86](), [LICENSE:215-259]()

---

## Compliance Decision Tree

Use this decision tree to determine licensing obligations for your use case:

```mermaid
graph TD
    Start["Using OmniParser"]
    
    ModifyCode{"Modifying<br/>source code?"}
    UseDetectV3{"Using icon_detect_v3<br/>(MIT-licensed)?"}
    UseDetectOld{"Using older icon_detect<br/>(AGPL-licensed)?"}
    NetworkDeploy{"Deploying as<br/>network service?"}
    Distribution{"Distributing<br/>to others?"}
    
    CCAttrib["CC BY 4.0:<br/>Include attribution<br/>and license"]
    CCAttribMod["CC BY 4.0:<br/>Include attribution,<br/>indicate modifications"]
    MITOnly["MIT:<br/>Include copyright<br/>notice"]
    AGPLSource["AGPL-3.0:<br/>Provide source code<br/>access to users"]
    AGPLDist["AGPL-3.0:<br/>License derivatives<br/>under AGPL"]
    
    Start --> ModifyCode
    
    ModifyCode -->|"No"| UseDetectV3
    ModifyCode -->|"Yes"| CCAttribMod
    
    CCAttribMod --> UseDetectV3
    
    UseDetectV3 -->|"Yes"| Distribution
    UseDetectV3 -->|"No"| UseDetectOld
    
    UseDetectOld -->|"Yes"| NetworkDeploy
    UseDetectOld -->|"No"| Distribution
    
    NetworkDeploy -->|"Yes"| AGPLSource
    NetworkDeploy -->|"No"| Distribution
    
    Distribution -->|"Yes"| AGPLDist
    Distribution -->|"No"| MITOnly
    
    AGPLSource --> AGPLDist
    
    style AGPLSource fill:#ffe6e6
    style AGPLDist fill:#ffe6e6
```

**Sources:** [LICENSE:1-395](), [README.md:70-71]()

---

## Contact and Legal Resources

### Security Contact
- **Primary**: Microsoft Security Response Center (MSRC) - https://msrc.microsoft.com/create-report
- **Email**: secure@microsoft.com
- **PGP Key**: https://aka.ms/security.md/msrc/pgp

### License Information
- **Repository License**: [LICENSE:1-395]()
- **Model Licenses**: https://huggingface.co/microsoft/OmniParser-v2.0
- **Creative Commons**: https://creativecommons.org/licenses/by/4.0/

### Additional Resources
- **Microsoft Open Source**: https://opensource.microsoft.com/
- **Vulnerability Disclosure Policy**: https://aka.ms/security.md/cvd
- **Bug Bounty Program**: https://aka.ms/security.md/msrc/bounty

**Sources:** [SECURITY.md:13-17](), [README.md:70-71](), [LICENSE:395]()

---

