<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/TRELLIS.2 · page 9 Legal · fetched 2026-11-19 -->

# Legal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [SECURITY.md](SECURITY.md)

</details>



This page provides an overview of the legal and security framework governing TRELLIS.2. The repository is released under the MIT License by Microsoft Corporation and follows Microsoft's standard security practices for vulnerability reporting.

For detailed license terms, see [License](#9.1). For security vulnerability reporting procedures, see [Security Policy](#9.2).

**Sources:** LICENSE, SECURITY.md

---

## Overview

TRELLIS.2 is governed by two primary legal documents:

| Document | Location | Purpose |
|----------|----------|---------|
| `LICENSE` | [LICENSE:1-21]() | Defines usage rights and copyright terms |
| `SECURITY.md` | [SECURITY.md:1-14]() | Establishes vulnerability reporting procedures |

The MIT License provides permissive terms for use, modification, and distribution, while the security policy directs users to report vulnerabilities through private channels rather than public GitHub issues.

```mermaid
graph TB
    subgraph "Legal Framework"
        LICENSE["LICENSE<br/>(MIT License)"]
        SECURITYMD["SECURITY.md<br/>(Security Policy)"]
    end
    
    subgraph "Repository Components"
        AppPy["app.py"]
        AppTexPy["app_texturing.py"]
        SetupSh["setup.sh"]
        RenderUtils["render_utils/"]
        Assets["assets/"]
        HDRI["assets/hdri_*.png"]
    end
    
    subgraph "External Dependencies"
        Eigen["eigen/<br/>(submodule)"]
        PyTorch["PyTorch"]
        NvDiff["nvdiffrast<br/>nvdiffrec"]
    end
    
    subgraph "Distribution & Usage"
        Users["End Users"]
        Developers["Developers"]
        Commercial["Commercial Use"]
    end
    
    LICENSE --> AppPy
    LICENSE --> AppTexPy
    LICENSE --> SetupSh
    LICENSE --> RenderUtils
    LICENSE --> Assets
    LICENSE --> HDRI
    
    LICENSE --> Users
    LICENSE --> Developers
    LICENSE --> Commercial
    
    SECURITYMD --> AppPy
    SECURITYMD --> PyTorch
    SECURITYMD --> NvDiff
    
    Eigen -.separate license.-> Developers
    PyTorch -.separate license.-> Developers
    NvDiff -.separate license.-> Developers
```

**Diagram: Legal Framework and Repository Components**

This diagram shows how the MIT License covers TRELLIS.2's code and assets, while third-party dependencies maintain separate licenses. The security policy applies to all components including external dependencies.

**Sources:** LICENSE, SECURITY.md, .gitmodules

---

## MIT License Summary

TRELLIS.2 is released under the MIT License, one of the most permissive open-source licenses. Copyright is held by Microsoft Corporation [LICENSE:3]().

### Key Permissions

The MIT License grants unrestricted rights to [LICENSE:5-10]():

- Use, copy, modify, merge, publish, distribute, sublicense, and sell the software
- Applies to all repository code, assets, and configuration files

### Requirements

Users must include the copyright notice and license text in all copies or substantial portions of the software [LICENSE:12-13]().

### Warranty Disclaimer

The software is provided "AS IS" without warranty of any kind. Microsoft is not liable for any claims or damages arising from use [LICENSE:15-21]().

For complete license terms and conditions, see [License](#9.1).

**Sources:** LICENSE:1-21

---

## Security Vulnerability Reporting

Microsoft follows a responsible disclosure policy for security vulnerabilities. The security framework is defined in [SECURITY.md:1-14]().

### Reporting Channels

| Channel | Status | Purpose |
|---------|--------|---------|
| `https://aka.ms/SECURITY.md` | ✓ Approved | Official Microsoft security guidance |
| GitHub Issues | ✗ Prohibited | Public disclosure not allowed |
| GitHub Discussions | ✗ Prohibited | Public disclosure not allowed |

**Critical Rule:** Do not report security vulnerabilities through public GitHub issues [SECURITY.md:8]().

### Scope

The security policy covers:

- Python applications: `app.py`, `app_texturing.py`
- Installation scripts: `setup.sh`
- Rendering utilities: `render_utils/`
- Asset processing: HDRI loading, image preprocessing
- External dependencies: PyTorch, nvdiffrast, nvdiffrec, Gradio

For detailed security reporting procedures and responsible disclosure guidelines, see [Security Policy](#9.2).

**Sources:** SECURITY.md:1-14

---

## Repository Components Coverage

```mermaid
graph TB
    subgraph "MIT Licensed Components"
        subgraph "Applications"
            AppPy["app.py"]
            AppTexPy["app_texturing.py"]
        end
        
        subgraph "Utilities"
            RenderUtils["render_utils/__init__.py"]
            RenderUtilsRendering["render_utils/rendering.py"]
            RenderUtilsVideo["render_utils/video.py"]
        end
        
        subgraph "Configuration"
            SetupSh["setup.sh"]
            Gitignore[".gitignore"]
            Gitmodules[".gitmodules"]
        end
        
        subgraph "Assets"
            HDRIForest["assets/hdri_forest.png"]
            HDRISunset["assets/hdri_sunset.png"]
            HDRICourtyard["assets/hdri_courtyard.png"]
            UIAssets["assets/normal.png<br/>assets/clay.png<br/>assets/basecolor.png"]
            Examples["assets/*.webp"]
        end
    end
    
    subgraph "Third-Party Dependencies"
        Eigen["eigen/ submodule<br/>(MPL2/LGPL3)"]
        PyTorchDep["PyTorch<br/>(BSD-3-Clause)"]
        NvDiffDep["nvdiffrast<br/>nvdiffrec<br/>(Nvidia License)"]
        GradioDep["gradio<br/>(Apache 2.0)"]
    end
    
    LICENSE["LICENSE<br/>(MIT)"]
    SECURITYMD["SECURITY.md"]
    
    LICENSE --> AppPy
    LICENSE --> AppTexPy
    LICENSE --> RenderUtils
    LICENSE --> RenderUtilsRendering
    LICENSE --> RenderUtilsVideo
    LICENSE --> SetupSh
    LICENSE --> Gitignore
    LICENSE --> Gitmodules
    LICENSE --> HDRIForest
    LICENSE --> HDRISunset
    LICENSE --> HDRICourtyard
    LICENSE --> UIAssets
    LICENSE --> Examples
    
    SECURITYMD -.applies to.-> AppPy
    SECURITYMD -.applies to.-> AppTexPy
    SECURITYMD -.applies to.-> PyTorchDep
    SECURITYMD -.applies to.-> NvDiffDep
    SECURITYMD -.applies to.-> GradioDep
    
    AppPy --> PyTorchDep
    AppPy --> GradioDep
    RenderUtils --> NvDiffDep
```

**Diagram: License and Security Coverage of Repository Files**

This diagram maps specific files and directories to their legal framework. MIT License covers all TRELLIS.2 code and assets, while third-party dependencies maintain separate licenses. Security policy applies to all components.

**Sources:** LICENSE, SECURITY.md, .gitmodules, app.py, app_texturing.py, render_utils/, assets/

---

## Compliance Requirements

When using TRELLIS.2, users must comply with:

| Requirement | Applies To | Reference |
|-------------|-----------|-----------|
| Include MIT License text | All distributions | [LICENSE:12-13]() |
| Include copyright notice | All distributions | [LICENSE:12-13]() |
| Report vulnerabilities privately | Security issues | [SECURITY.md:8]() |
| Comply with third-party licenses | Dependencies | `.gitmodules`, `setup.sh` |
| Accept "AS IS" warranty disclaimer | All usage | [LICENSE:15-21]() |

**Sources:** LICENSE:1-21, SECURITY.md:1-14, .gitmodules

---

## Summary

TRELLIS.2 is released under the permissive MIT License by Microsoft Corporation, allowing unrestricted use, modification, and distribution with attribution. Security vulnerabilities must be reported through Microsoft's official security channels at https://aka.ms/SECURITY.md, not through public GitHub issues. Users are responsible for complying with license terms and understanding the "AS IS" warranty disclaimer when deploying TRELLIS.2 in production environments.

**Sources:** LICENSE:1-21, SECURITY.md:1-14

---

