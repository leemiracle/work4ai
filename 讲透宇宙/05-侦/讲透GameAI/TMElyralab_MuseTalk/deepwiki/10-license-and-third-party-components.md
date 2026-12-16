<!-- source: DeepWiki mcp.deepwiki.com · repo TMElyralab/MuseTalk · page 10 License and Third-party Components · fetched 2026-11-12 -->

# License and Third-party Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md

</details>



This page provides comprehensive information about the licensing structure of the MuseTalk repository and details about the third-party components integrated within the system. For information about the overall system architecture, please see [Overview](#1).

## 1. License Structure

MuseTalk's licensing structure is divided into four distinct categories:

1. **Code**: The entire codebase is released under the MIT License, allowing for both academic and commercial usage without restrictions.
2. **Model**: The trained models are available for any purpose, including commercial applications.
3. **Third-party Components**: Each third-party component must comply with its own license terms (detailed in section 3).
4. **Test Data**: Sample data provided in the repository is collected from the internet and is available for non-commercial research purposes only.

Sources: [LICENSE:1-24](), [README.md:539-544]()

```mermaid
flowchart TD
    subgraph "MuseTalk License Structure"
        A["MuseTalk Repository"] --> B["Code<br>(MIT License)"]
        A --> C["Models<br>(Free for Any Use)"]
        A --> D["Third-party Components<br>(Various Licenses)"]
        A --> E["Test Data<br>(Non-commercial Only)"]
        
        D --> F["MIT Licensed<br>Components"]
        D --> G["Apache 2.0 Licensed<br>Components"]
        D --> H["BSD 3-Clause Licensed<br>Components"]
        
        F --> F1["sd-vae-ft-mse"]
        F --> F2["whisper"]
        F --> F3["face-parsing.PyTorch"]
        G --> G1["DWPose"]
        H --> H1["face-alignment"]
    end
    
    classDef default stroke-width:1px;
```

Sources: [LICENSE:1-24](), [LICENSE:25-153](), [README.md:539-544]()

## 2. MIT License (MuseTalk Core)

The core MuseTalk code is released under the MIT License, with Tencent Music Entertainment Group as the copyright holder. This permissive license allows:

- Free use, modification, and distribution
- Commercial and private use
- No warranty provided
- Copyright notice and license must be included in all copies

The complete MIT License text can be found in the [LICENSE]() file in the repository.

Sources: [LICENSE:1-24]()

## 3. Third-party Components

MuseTalk integrates multiple third-party components, each with its own license. These components are grouped below by license type:

### 3.1 MIT Licensed Components

| Component | Source | Copyright | Function in MuseTalk |
|-----------|--------|-----------|----------------------|
| sd-vae-ft-mse | [Stability AI](https://huggingface.co/stabilityai/sd-vae-ft-mse/tree/main) | Stability AI | Image encoding/decoding in latent space |
| whisper | [OpenAI](https://github.com/openai/whisper) | 2022 OpenAI | Audio processing and feature extraction |
| face-parsing.PyTorch | [zll](https://github.com/zllrunning/face-parsing.PyTorch) | 2019 zll | Face parsing for blending masks |
| LatentSync | [ByteDance](https://huggingface.co/ByteDance/LatentSync/tree/main) | ByteDance | Audio-visual synchronization |

Sources: [LICENSE:28-46](), [README.md:515-518]()

### 3.2 Apache 2.0 Licensed Components

| Component | Source | Function in MuseTalk |
|-----------|--------|----------------------|
| DWPose | [IDEA-Research](https://huggingface.co/yzd-v/DWPose/tree/main) | Pose detection for accurate face alignment |

Sources: [LICENSE:49-114](), [README.md:515-518]()

### 3.3 BSD 3-Clause Licensed Components

| Component | Source | Copyright | Function in MuseTalk |
|-----------|--------|-----------|----------------------|
| face-alignment | [Adrian Bulat](https://github.com/1adrianb/face-alignment/tree/master) | 2017 Adrian Bulat | Facial landmark detection |

Sources: [LICENSE:118-153](), [README.md:515-518]()

### 3.4 Other Components

| Component | Source | Function in MuseTalk |
|-----------|--------|----------------------|
| S3FD.pytorch | [yxlijun](https://github.com/yxlijun/S3FD.pytorch) | Face detection |
| HDTF dataset | [MRzzm](https://github.com/MRzzm/HDTF) | Training data |
| diffusers | [HuggingFace](https://github.com/huggingface/diffusers) | Reference for model structure |

Sources: [LICENSE:156-160](), [README.md:515-518]()

## 4. Component Integration Architecture

The following diagram illustrates how third-party components are integrated into the MuseTalk architecture:

```mermaid
graph TD
    subgraph "MuseTalk System"
        M["MuseTalk Core<br>(MIT License)"]
    end
    
    subgraph "Input Processing"
        FD["Face Detection<br>(S3FD.pytorch)"]
        FA["Face Alignment<br>(face-alignment)"]
        AP["Audio Processing<br>(whisper)"]
    end
    
    subgraph "Model Components"
        VAE["Image Encoding/Decoding<br>(sd-vae-ft-mse)"]
        UNET["MuseTalk UNet<br>(Core Component)"]
    end
    
    subgraph "Post-Processing"
        FP["Face Parsing<br>(face-parsing.PyTorch)"]
        PD["Pose Detection<br>(DWPose)"]
        SN["Synchronization<br>(LatentSync)"]
    end
    
    M --> FD
    M --> FA
    M --> AP
    M --> VAE
    M --> UNET
    M --> FP
    M --> PD
    M --> SN
    
    AP --> UNET
    VAE --> UNET
    
    classDef default stroke-width:1px;
```

Sources: [README.md:47-49](), [README.md:515-518]()

## 5. Code to License Relationship

This diagram illustrates the mapping between code modules and their respective licenses:

```mermaid
graph TD
    subgraph "MIT License"
        A["MuseTalk Core<br>(scripts/, model/)"]
        B["Whisper Integration<br>(whisper_processor.py)"]
        C["VAE Encoding/Decoding<br>(vae.py)"]
        D["Face Parsing<br>(face_parsing.py)"]
    end
    
    subgraph "Apache 2.0"
        E["Pose Estimation<br>(dwpose/)"]
    end
    
    subgraph "BSD 3-Clause"
        F["Facial Landmark Detection<br>(face_alignment/)"]
    end
    
    subgraph "Mixed / External"
        G["S3FD Face Detection<br>(s3fd/)"]
        H["Model Integration Code<br>(inference.py)"]
    end
    
    H --> A
    H --> B
    H --> C
    H --> D
    H --> E
    H --> F
    H --> G
    
    classDef default stroke-width:1px;
```

Sources: [README.md:47-49](), [README.md:515-518](), [LICENSE:25-160]()

## 6. Usage Guidelines

### 6.1 Commercial Use

- **MuseTalk Core Code**: Permitted under MIT License
- **MuseTalk Models**: Permitted for any purpose
- **Third-party Components**: Follow respective licenses
- **Test Data**: Not permitted for commercial use

### 6.2 Required Attributions

When using MuseTalk, proper attribution must include:

1. MIT License copyright notice for MuseTalk
2. Appropriate attributions for third-party components as required by their respective licenses
3. Citation of the MuseTalk paper when used in academic or research contexts:

```
@article{musetalk,
  title={MuseTalk: Real-Time High-Fidelity Video Dubbing via Spatio-Temporal Sampling},
  author={Zhang, Yue and Zhong, Zhizhou and Liu, Minhao and Chen, Zhaokang and Wu, Bin and Zeng, Yubin and Zhan, Chao and He, Yingjie and Huang, Junxin and Zhou, Wenjiang},
  journal={arxiv},
  year={2025}
}
```

Sources: [README.md:530-538](), [README.md:539-544]()

### 6.3 AIGC Content Disclaimer

As stated in the repository's disclaimer, MuseTalk is intended to positively impact AI-driven video generation. Users have freedom to create videos using this tool but must:

1. Comply with local laws
2. Use the technology responsibly
3. Understand that the developers do not assume responsibility for potential misuse

Sources: [README.md:544-544]()

## 7. Third-Party Integrations

The MuseTalk team acknowledges community contributions that make installation and usage more convenient, including:

- [ComfyUI](https://github.com/chaojie/ComfyUI-MuseTalk) - A third-party integration for ComfyUI

Note that third-party integrations are not verified, maintained, or updated by the MuseTalk team. Users should refer to the official MuseTalk repository for authoritative results.

Sources: [README.md:141-145]()

## 8. License FAQs

**Q: Can I use MuseTalk for commercial applications?**  
A: Yes, the code and models are available for commercial use. However, the test data included in the repository is for non-commercial research only.

**Q: Do I need to open-source my application if I use MuseTalk?**  
A: No, the MIT License doesn't require derivative works to be open-sourced.

**Q: What attribution is required when using MuseTalk?**  
A: You must include the copyright notice and MIT License text in your distributions. For academic use, cite the MuseTalk paper.

**Q: Are there any usage limitations?**  
A: The technology should be used responsibly and in compliance with local laws. The test data is limited to non-commercial research.

Sources: [LICENSE:1-24](), [README.md:539-544]()