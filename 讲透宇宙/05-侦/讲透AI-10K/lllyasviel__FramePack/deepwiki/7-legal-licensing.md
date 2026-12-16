<!-- source: DeepWiki mcp.deepwiki.com · repo lllyasviel/FramePack · page 7 Legal & Licensing · fetched 2026-11-19 -->

# Legal & Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)

</details>



This page provides comprehensive information about the licensing terms, legal considerations, and compliance requirements for the FramePack system. It covers the primary software license, third-party dependencies, model licensing, and distribution requirements.

For technical implementation details, see [Architecture](#2). For installation procedures, see [Installation & Setup](#3).

## Primary Software License

FramePack is distributed under the **Apache License 2.0**, a permissive open-source license that allows for both commercial and non-commercial use, modification, and distribution.

### Key Permissions

The Apache 2.0 license grants users the following permissions:

| Permission | Description |
|------------|-------------|
| **Commercial Use** | Software may be used for commercial purposes |
| **Modification** | Software may be modified |
| **Distribution** | Software may be distributed |
| **Patent Use** | License provides express grant of patent rights from contributors |
| **Private Use** | Software may be used and modified in private |

### Key Obligations

Users must comply with the following requirements:

| Obligation | Description |
|------------|-------------|
| **License Inclusion** | Must include copy of license with distributions |
| **Copyright Notice** | Must retain copyright notices |
| **State Changes** | Must indicate significant changes made to software |
| **Attribution** | Must provide attribution to original authors |

### License Text Location

The complete Apache 2.0 license text is located in [LICENSE:1-202]().

**Sources:** [LICENSE:1-202]()

## Licensing Architecture

The following diagram illustrates the licensing structure of FramePack and its dependencies:

### FramePack Licensing Structure

```mermaid
graph TB
    subgraph "FramePack Core"
        FP["FramePack System<br/>Apache 2.0"]
        UI["Gradio Interface<br/>demo_gradio.py"]
        Engine["Core Engine<br/>framepack modules"]
        Utils["Utility Functions<br/>utils modules"]
    end
    
    subgraph "Third-Party Dependencies"
        Torch["PyTorch<br/>BSD License"]
        HF["HuggingFace<br/>Apache 2.0"]
        Gradio["Gradio<br/>Apache 2.0"]
        Numpy["NumPy<br/>BSD License"]
        PIL["Pillow<br/>HPND License"]
    end
    
    subgraph "AI Models"
        HunyuanModel["HunyuanVideo Models<br/>Custom License"]
        VAEModel["VAE Models<br/>Custom License"]
        TextModel["Text Encoders<br/>Custom License"]
    end
    
    subgraph "Distribution Packages"
        WinPkg["Windows Package<br/>framepack_cu126_torch26.7z"]
        LinuxPkg["Linux Installation<br/>pip + requirements.txt"]
    end
    
    FP --> UI
    FP --> Engine
    FP --> Utils
    
    FP --> Torch
    FP --> HF
    FP --> Gradio
    FP --> Numpy
    FP --> PIL
    
    FP --> HunyuanModel
    FP --> VAEModel
    FP --> TextModel
    
    FP --> WinPkg
    FP --> LinuxPkg
```

**Sources:** [LICENSE:1-202](), [.gitignore:1-179]()

## Third-Party Dependencies

FramePack relies on several third-party libraries, each with their own licensing terms:

### Core Dependencies

| Library | License | Usage in FramePack |
|---------|---------|-------------------|
| **PyTorch** | BSD-3-Clause | Core tensor operations and neural network framework |
| **HuggingFace Transformers** | Apache 2.0 | Model loading and inference pipeline |
| **Gradio** | Apache 2.0 | Web interface implementation |
| **NumPy** | BSD-3-Clause | Numerical computations |
| **Pillow (PIL)** | HPND License | Image processing operations |

### Optional Dependencies

| Library | License | Usage in FramePack |
|---------|---------|-------------------|
| **Flash Attention** | BSD-3-Clause | Optimized attention mechanisms |
| **xformers** | BSD-3-Clause | Memory-efficient attention operations |
| **k-diffusion** | MIT License | Diffusion sampling algorithms |

### License Compatibility

All third-party dependencies use licenses that are compatible with Apache 2.0, ensuring no licensing conflicts in distribution or usage.

**Sources:** [.gitignore:1-179]()

## Model Licensing Considerations

FramePack utilizes large AI models from HuggingFace Hub, which have their own licensing terms separate from the FramePack software license.

### Model License Hierarchy

```mermaid
graph TB
    subgraph "FramePack Software"
        FPCode["FramePack Code<br/>Apache 2.0"]
        ModelLoader["Model Loading Logic<br/>Apache 2.0"]
    end
    
    subgraph "HuggingFace Models"
        HunyuanVideo["HunyuanVideo Models<br/>Custom Commercial License"]
        VAEModels["VAE Models<br/>Varies by Model"]
        TextEncoders["Text Encoders<br/>Varies by Model"]
    end
    
    subgraph "Usage Scenarios"
        Research["Research Use<br/>Generally Permitted"]
        Commercial["Commercial Use<br/>Requires Model License Review"]
        Distribution["Model Distribution<br/>Subject to Model Terms"]
    end
    
    FPCode --> ModelLoader
    ModelLoader --> HunyuanVideo
    ModelLoader --> VAEModels
    ModelLoader --> TextEncoders
    
    HunyuanVideo --> Research
    HunyuanVideo --> Commercial
    HunyuanVideo --> Distribution
```

### Model License Requirements

| Model Category | License Type | Key Restrictions |
|----------------|--------------|------------------|
| **HunyuanVideo** | Custom License | May require separate commercial licensing |
| **VAE Models** | Varies | Check individual model cards on HuggingFace |
| **Text Encoders** | Varies | LLaMA models have specific usage restrictions |

### Compliance Responsibilities

Users must:
1. Review individual model licenses before use
2. Ensure compliance with model-specific terms
3. Obtain commercial licenses where required
4. Attribute models according to their license terms

**Sources:** [.gitignore:1-179]()

## Distribution and Redistribution

### Permitted Distribution Forms

FramePack may be distributed in the following forms under Apache 2.0:

| Distribution Type | Requirements |
|-------------------|--------------|
| **Source Code** | Include LICENSE file and copyright notices |
| **Binary Packages** | Include LICENSE file and attribution |
| **Modified Versions** | Mark changes and include original license |
| **Compiled Applications** | Include license in documentation or about dialog |

### FramePack Distribution Packages

The project provides official distribution packages:

```mermaid
graph LR
    subgraph "Distribution Channels"
        GitHub["GitHub Repository<br/>Source Code"]
        WinPkg["Windows Package<br/>framepack_cu126_torch26.7z"]
        PyPI["PyPI Package<br/>pip install (future)"]
    end
    
    subgraph "Package Contents"
        SourceCode["Source Code<br/>Apache 2.0"]
        Dependencies["Bundled Dependencies<br/>Various Licenses"]
        Documentation["Documentation<br/>Apache 2.0"]
        LicenseFile["LICENSE File<br/>Required"]
    end
    
    GitHub --> SourceCode
    WinPkg --> Dependencies
    PyPI --> Documentation
    
    SourceCode --> LicenseFile
    Dependencies --> LicenseFile
    Documentation --> LicenseFile
```

### Redistribution Requirements

When redistributing FramePack:

1. **Include License**: Always include the [LICENSE:1-202]() file
2. **Preserve Copyright**: Maintain all copyright notices
3. **Document Changes**: If modified, clearly indicate changes made
4. **Third-Party Licenses**: Include licenses for bundled dependencies
5. **Model Licensing**: Ensure model licenses are properly documented

**Sources:** [LICENSE:89-128](), [.gitignore:1-179]()

## Compliance Requirements

### For End Users

| Use Case | Compliance Requirements |
|----------|------------------------|
| **Personal Use** | No additional requirements beyond license acknowledgment |
| **Research Use** | Cite FramePack and review model licenses |
| **Commercial Use** | Review model licenses; may require separate commercial agreements |
| **Educational Use** | Include attribution in course materials |

### For Developers

| Activity | Compliance Requirements |
|----------|------------------------|
| **Code Contributions** | Contributions licensed under Apache 2.0 |
| **Fork/Modification** | Maintain license headers and attribution |
| **Integration** | Ensure license compatibility with target project |
| **Packaging** | Include all required license files |

### For Distributors

| Distribution Method | Compliance Requirements |
|--------------------|------------------------|
| **Binary Distribution** | Include LICENSE file and copyright notices |
| **Source Distribution** | Preserve all license headers and files |
| **Cloud Deployment** | Provide license information to end users |
| **Commercial Packaging** | Review model licensing for commercial use |

**Sources:** [LICENSE:89-128](), [LICENSE:143-174]()

## Legal Disclaimers and Limitations

### Warranty Disclaimer

As stated in the Apache 2.0 license, FramePack is provided "AS IS" without warranties of any kind. Key disclaimers include:

- **No Warranty**: No express or implied warranties
- **No Liability**: Limited liability for damages
- **User Responsibility**: Users assume risks of use
- **No Support Guarantee**: No obligation to provide support

### Patent Considerations

The Apache 2.0 license includes patent grant provisions:

- **Patent Grant**: Contributors grant patent rights for their contributions
- **Patent Termination**: Patent rights terminate if user initiates patent litigation
- **Defensive Termination**: Protects against patent trolling

### Export Control

Users should be aware of potential export control restrictions:

- AI models may be subject to export control regulations
- Commercial use may require compliance with local laws
- International distribution may have additional requirements

**Sources:** [LICENSE:143-174]()

## Compliance Checklist

### Before Using FramePack

- [ ] Review Apache 2.0 license terms
- [ ] Understand model licensing requirements
- [ ] Verify intended use is permitted
- [ ] Plan for attribution requirements

### Before Distributing

- [ ] Include LICENSE file
- [ ] Preserve copyright notices
- [ ] Document any modifications
- [ ] Review model distribution rights
- [ ] Test compliance with target environment

### For Commercial Use

- [ ] Review model commercial licensing
- [ ] Obtain necessary model licenses
- [ ] Implement proper attribution
- [ ] Consult legal counsel if needed

**Sources:** [LICENSE:1-202]()

---

*This page provides general information about licensing and legal considerations. For specific legal questions, consult qualified legal counsel.*