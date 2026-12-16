<!-- source: DeepWiki mcp.deepwiki.com · repo Tencent-Hunyuan/HunyuanVideo · page 6 Community and Support · fetched 2026-11-19 -->

# Community and Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/WECHAT.md](assets/WECHAT.md)

</details>



This document provides information about community resources, support channels, and external integrations available for HunyuanVideo. It covers official communication channels, third-party contributions, resource repositories, and guidelines for engaging with the project community.

For installation and setup instructions, see [Installation and Setup](#3). For usage examples and API documentation, see [Basic Usage](#4).

---

## Official Communication Channels

HunyuanVideo maintains two primary communication channels for community discussion and support:

### Discord Server

The official Discord server provides real-time community support and discussion. Users can join at: `https://discord.gg/tv7FkG4Nwf`

### WeChat Group

For Chinese-speaking users, a WeChat discussion group is available. To join, scan the QR code provided in [assets/WECHAT.md:1-8](). The group is titled "Hunyuan Video 交流群" (Hunyuan Video Discussion Group) and provides a platform for users to share experiences, ask questions, and discuss the model's capabilities.

```mermaid
graph LR
    subgraph "Official Channels"
        Discord["Discord Server<br/>discord.gg/tv7FkG4Nwf"]
        WeChat["WeChat Group<br/>QR code in assets/WECHAT.md"]
    end
    
    subgraph "User Activities"
        Questions["Technical Questions"]
        Discussion["Model Discussion"]
        Sharing["Experience Sharing"]
        Support["Community Support"]
    end
    
    Discord --> Questions
    Discord --> Discussion
    WeChat --> Questions
    WeChat --> Sharing
    Questions --> Support
    Discussion --> Support
    Sharing --> Support
```

**Sources:** [README.md:30](), [assets/WECHAT.md:1-8]()

---

## Community Contributions and Integrations

The HunyuanVideo ecosystem includes numerous third-party contributions that extend functionality, improve performance, and integrate with other platforms. The official repository tracks these contributions in the Community Contributions section.

### ComfyUI Integrations

| Integration | Maintainer | Key Features |
|-------------|------------|--------------|
| **ComfyUI-HunyuanVideoWrapper** | [Kijai](https://github.com/kijai) | FP8 inference, V2V generation, IP2V generation |
| **ComfyUI-HunyuanVideo (Native)** | [ComfyUI Official](https://github.com/comfyanonymous/ComfyUI) | Native support with official examples |

The native ComfyUI support provides workflow integration accessible at: `https://comfyanonymous.github.io/ComfyUI_examples/hunyuan_video/`

### Performance Optimization Projects

| Project | Organization | Capability |
|---------|--------------|-----------|
| **FastVideo** | [Hao AI Lab](https://hao-ai-lab.github.io/) | Consistency distillation and sliding tile attention |
| **TeaCache** | [Feng Liu](https://github.com/LiewFeng) | Cache-based acceleration |
| **HunyuanVideoGP** | [DeepBeepMeep](https://github.com/deepbeepmeep) | GPU-poor optimized version |
| **Sparse-VideoGen** | [UC Berkeley](https://svg-project.github.io/) | High pixel-level fidelity with acceleration |
| **Jenga** | [DV Lab](https://github.com/dvlab-research) | Training-free efficient generation via dynamic token carving |

### Research Extensions

| Extension | Institution | Focus |
|-----------|-------------|-------|
| **Enhance-A-Video** | [NUS HPC AI Lab](https://ai.comp.nus.edu.sg/) | Video quality enhancement |
| **RIFLEx** | [Tsinghua University](https://riflex-video.github.io/) | Video length extrapolation |
| **FramePack** | [Lvmin Zhang](https://github.com/lllyasviel) | Input frame context packing for next-frame prediction |
| **DCM** | [Vchitect](https://github.com/Vchitect/DCM) | Dual-expert consistency model for efficient generation |

### Format and Model Variants

- **HunyuanVideo-gguf** by [city96](https://huggingface.co/city96): GGUF format conversion and quantization variants
- **hunyuan-video-keyframe-control-lora** by [dashtoon](https://github.com/dashtoon): Keyframe control capabilities

```mermaid
graph TB
    subgraph "HunyuanVideo Core"
        CoreModel["HunyuanVideo<br/>github.com/Tencent-Hunyuan/HunyuanVideo"]
    end
    
    subgraph "Workflow Integrations"
        ComfyKijai["ComfyUI-HunyuanVideoWrapper<br/>FP8/V2V/IP2V support"]
        ComfyNative["ComfyUI Native Support<br/>comfyanonymous.github.io"]
    end
    
    subgraph "Performance Extensions"
        FastVideo["FastVideo<br/>Consistency distillation"]
        TeaCache["TeaCache<br/>Cache acceleration"]
        HVGP["HunyuanVideoGP<br/>Low-memory optimization"]
        Sparse["Sparse-VideoGen<br/>Pixel-level fidelity"]
        Jenga["Jenga<br/>Dynamic token carving"]
    end
    
    subgraph "Research Extensions"
        Enhance["Enhance-A-Video<br/>Quality enhancement"]
        RIFLEx["RIFLEx<br/>Length extrapolation"]
        FramePack["FramePack<br/>Frame context packing"]
        DCM["DCM<br/>Dual-expert consistency"]
    end
    
    subgraph "Format Variants"
        GGUF["HunyuanVideo-gguf<br/>Quantized formats"]
        Keyframe["keyframe-control-lora<br/>Keyframe control"]
    end
    
    CoreModel --> ComfyKijai
    CoreModel --> ComfyNative
    CoreModel --> FastVideo
    CoreModel --> TeaCache
    CoreModel --> HVGP
    CoreModel --> Sparse
    CoreModel --> Jenga
    CoreModel --> Enhance
    CoreModel --> RIFLEx
    CoreModel --> FramePack
    CoreModel --> DCM
    CoreModel --> GGUF
    CoreModel --> Keyframe
```

**Sources:** [README.md:62-80]()

---

## Resource Repositories and Documentation

HunyuanVideo provides multiple resource repositories and documentation sources across different platforms.

### Primary Repositories

| Platform | Resource | URL Pattern | Purpose |
|----------|----------|-------------|---------|
| **GitHub** | Main Repository | `github.com/Tencent-Hunyuan/HunyuanVideo` | Source code and documentation |
| **HuggingFace** | Model Weights | `huggingface.co/tencent/HunyuanVideo` | Pre-trained model checkpoints |
| **HuggingFace** | Prompt Rewrite | `huggingface.co/tencent/HunyuanVideo-PromptRewrite` | Prompt rewrite model weights |
| **HuggingFace** | Diffusers Integration | `huggingface.co/docs/diffusers/main/api/pipelines/hunyuan_video` | Pipeline API documentation |
| **Replicate** | Cloud API | `replicate.com/zsxkib/hunyuan-video` | Cloud-based inference API |

### Official Documentation

| Resource | Access Point | Content |
|----------|--------------|---------|
| **Project Page** | `aivideo.hunyuan.tencent.com` | Visual demonstrations and overview |
| **Playground** | `video.hunyuan.tencent.com` | Interactive web interface |
| **Technical Report** | `arxiv.org/abs/2412.03603` | Academic paper |
| **High-Quality Report** | `aivideo.hunyuan.tencent.com/hunyuanvideo.pdf` | Enhanced version (~350MB) |

### Related Projects

HunyuanVideo is part of the broader Hunyuan ecosystem:

- **HunyuanVideo-Avatar**: Audio-driven human animation model at `github.com/Tencent-Hunyuan/HunyuanVideo-Avatar`
- **HunyuanCustom**: Multimodal-driven customized video generation at `github.com/Tencent-Hunyuan/HunyuanCustom`
- **HunyuanVideo-I2V**: Image-to-video model at `github.com/Tencent/HunyuanVideo-I2V`

```mermaid
graph TB
    subgraph "Code and Development"
        GitHub["GitHub Repository<br/>github.com/Tencent-Hunyuan/HunyuanVideo"]
    end
    
    subgraph "Model Weights"
        HF_Main["HuggingFace Models<br/>huggingface.co/tencent/HunyuanVideo"]
        HF_PR["HuggingFace Prompt Rewrite<br/>tencent/HunyuanVideo-PromptRewrite"]
    end
    
    subgraph "API Integrations"
        Diffusers["Diffusers Pipeline<br/>huggingface.co/docs/diffusers"]
        Replicate["Replicate Cloud API<br/>replicate.com/zsxkib/hunyuan-video"]
    end
    
    subgraph "Documentation"
        ProjectPage["Project Page<br/>aivideo.hunyuan.tencent.com"]
        Playground["Interactive Playground<br/>video.hunyuan.tencent.com"]
        ArXiv["Technical Report<br/>arxiv.org/abs/2412.03603"]
    end
    
    subgraph "Extended Ecosystem"
        Avatar["HunyuanVideo-Avatar<br/>Audio-driven animation"]
        Custom["HunyuanCustom<br/>Customized generation"]
        I2V["HunyuanVideo-I2V<br/>Image-to-video"]
    end
    
    GitHub --> HF_Main
    GitHub --> HF_PR
    HF_Main --> Diffusers
    HF_Main --> Replicate
    ProjectPage --> Playground
    ProjectPage --> ArXiv
    GitHub --> Avatar
    GitHub --> Custom
    GitHub --> I2V
```

**Sources:** [README.md:12-26](), [README.md:44-51]()

---

## Development and Contribution

### Open Source Roadmap

The project maintains a public roadmap of completed and planned features:

**Completed Features:**
- ✅ Inference code and checkpoints
- ✅ Multi-GPU sequence parallel inference
- ✅ Web demo (Gradio)
- ✅ Diffusers integration
- ✅ FP8 quantized weights
- ✅ Penguin Video Benchmark
- ✅ ComfyUI integration
- ✅ Image-to-video model inference and checkpoints

**Related Model Releases:**
- [HunyuanVideo-I2V](#) - Released March 6, 2025
- [HunyuanCustom](#) - Released May 9, 2025
- [HunyuanVideo-Avatar](#) - Released May 28, 2025

### Issue Tracking

For bug reports, feature requests, and technical issues, users should utilize the GitHub Issues system at the main repository. When submitting issues, provide:

- System configuration (GPU type, CUDA version, memory)
- Complete error messages and stack traces
- Minimal reproducible examples
- Relevant configuration parameters

### Contributing Community Extensions

Developers creating extensions or integrations are encouraged to notify the team through GitHub Issues or community channels. Contributions that enhance functionality, improve performance, or provide platform integrations may be featured in the Community Contributions section of [README.md:62-80]().

**Sources:** [README.md:82-96]()

---

## Citation and Academic Use

### BibTeX Citation

For academic papers and research utilizing HunyuanVideo, use the following citation format as specified in [README.md:476-487]():

```bibtex
@article{kong2024hunyuanvideo,
  title={Hunyuanvideo: A systematic framework for large video generative models},
  author={Kong, Weijie and Tian, Qi and Zhang, Zijian and Min, Rox and Dai, Zuozhuo and Zhou, Jin and Xiong, Jiangfeng and Li, Xin and Wu, Bo and Zhang, Jianwei and others},
  journal={arXiv preprint arXiv:2412.03603},
  year={2024}
}
```

### Acknowledgements

HunyuanVideo builds upon several foundational open-source projects. The team acknowledges contributions from:

| Project | Area | Repository |
|---------|------|------------|
| **SD3** | Diffusion architecture | `huggingface.co/stabilityai/stable-diffusion-3-medium` |
| **FLUX** | Model design patterns | `github.com/black-forest-labs/flux` |
| **Llama** | Language model foundations | `github.com/meta-llama/llama` |
| **LLaVA** | Multimodal encoding | `github.com/haotian-liu/LLaVA` |
| **Xtuner** | Fine-tuning framework | `github.com/InternLM/xtuner` |
| **Diffusers** | Pipeline infrastructure | `github.com/huggingface/diffusers` |
| **HuggingFace** | Model hosting | `huggingface.co` |

Additional acknowledgement is extended to the Tencent Hunyuan Multimodal team for their contributions to the text encoder components.

**Sources:** [README.md:476-495]()

---

## Licensing and Usage Terms

HunyuanVideo is released under the **Tencent Hunyuan Community License Agreement**. For complete licensing details, acceptable use policies, and territorial restrictions, refer to [Licensing](#1.2).

Users integrating HunyuanVideo into commercial or research applications should review the license terms to ensure compliance with usage restrictions and attribution requirements.

**Sources:** [README.md:1-8]()

---

## Monitoring Project Activity

The project maintains public visibility into development activity and community engagement:

### GitHub Statistics

The repository includes a Star History chart showing growth in community interest over time, accessible at: `star-history.com/#Tencent-Hunyuan/HunyuanVideo&Date`

### Release Announcements

Major updates and releases are announced through:
- GitHub repository README updates
- Community channels (Discord, WeChat)
- Project website news sections
- Academic paper revisions

Users should monitor the News section in [README.md:42-51]() for announcements of new capabilities, model variants, and benchmark releases.

**Sources:** [README.md:497-504](), [README.md:42-51]()