<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/fastcomposer · page 10 License & Credits · fetched 2026-11-22 -->

# License & Credits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document provides licensing information for the FastComposer codebase, citation guidelines for academic use, and acknowledgments of contributors and dependencies. For information about setting up the environment and installing dependencies, see [Getting Started](#2). For details on the model architecture and technical implementation, see [Core Architecture](#3).

---

## License

FastComposer is released under the **MIT License**, which permits free use, modification, and distribution of the software with minimal restrictions.

### MIT License Terms

The complete license is defined in [LICENSE:1-22]():

```
MIT License

Copyright (c) 2023 MIT HAN Lab

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
```

### What the MIT License Allows

| Permission | Description |
|------------|-------------|
| **Commercial Use** | Use the software for commercial purposes |
| **Modification** | Modify the source code |
| **Distribution** | Distribute the original or modified software |
| **Private Use** | Use the software privately without disclosure |
| **Sublicense** | Grant sublicenses to the software |

### License Requirements

When using FastComposer, you must:

1. **Include Copyright Notice**: Include the above copyright notice in all copies or substantial portions of the software
2. **Include License Text**: Include the full MIT License text with distributions
3. **No Warranty**: Understand that the software is provided "as is" without warranty

**Sources:** [LICENSE:1-22]()

---

## Component Licensing Overview

```mermaid
graph TB
    subgraph "FastComposer Codebase (MIT License)"
        CORE["Core Model Implementation<br/>fastcomposer/model.py"]
        PIPE["Pipeline System<br/>demo/pipeline.py"]
        TRAIN["Training Scripts<br/>fastcomposer/train.py"]
        INF["Inference Scripts<br/>fastcomposer/inference.py"]
        DEMO["Demo Applications<br/>demo/run_gradio.py"]
        EVAL["Evaluation Scripts<br/>evaluation/"]
    end
    
    subgraph "Pretrained Model Weights"
        HF_MODEL["HuggingFace Model<br/>mit-han-lab/fastcomposer<br/>pytorch_model.bin"]
        SD_BASE["Stable Diffusion Base<br/>CompVis/stable-diffusion-v1-4"]
    end
    
    subgraph "Third-Party Dependencies"
        DIFFUSERS["diffusers==0.16.1<br/>Apache 2.0"]
        TRANSFORMERS["transformers==4.25.1<br/>Apache 2.0"]
        PYTORCH["PyTorch<br/>BSD-style"]
        XFORMERS["xformers<br/>BSD-3-Clause"]
        ACCELERATE["accelerate<br/>Apache 2.0"]
        GRADIO["gradio<br/>Apache 2.0"]
        CLIP_PKG["clip<br/>MIT"]
        FACENET["facenet-pytorch<br/>MIT"]
    end
    
    CORE --> HF_MODEL
    PIPE --> HF_MODEL
    TRAIN --> SD_BASE
    INF --> HF_MODEL
    
    CORE --> DIFFUSERS
    CORE --> TRANSFORMERS
    CORE --> PYTORCH
    TRAIN --> ACCELERATE
    TRAIN --> XFORMERS
    DEMO --> GRADIO
    CORE --> CLIP_PKG
    DEMO --> FACENET
```

**Diagram: License and Dependency Structure**

The FastComposer codebase itself is MIT licensed, but depends on several third-party libraries with their own licenses. All major dependencies use permissive open-source licenses (Apache 2.0, BSD, MIT).

**Sources:** [LICENSE:1-22](), [README.md:18]()

---

## Citation

If you use FastComposer in your research or applications, please cite the original paper as specified in [README.md:78-86]().

### Academic Citation

```bibtex
@article{xiao2023fastcomposer,
  title={FastComposer: Tuning-Free Multi-Subject Image Generation with Localized Attention},
  author={Xiao, Guangxuan and Yin, Tianwei and Freeman, William T. and Durand, Frédo and Han, Song},
  journal={International Journal of Computer Vision},
  year={2024}
}
```

### Publication Details

| Field | Value |
|-------|-------|
| **Title** | FastComposer: Tuning-Free Multi-Subject Image Generation with Localized Attention |
| **Authors** | Guangxuan Xiao, Tianwei Yin, William T. Freeman, Frédo Durand, Song Han |
| **Journal** | International Journal of Computer Vision |
| **Year** | 2024 |
| **Institution** | MIT HAN Lab |

### When to Cite

```mermaid
graph LR
    USE_CASE["Usage Scenario"]
    
    USE_CASE --> RESEARCH["Research Paper"]
    USE_CASE --> DERIVATIVE["Derivative Work"]
    USE_CASE --> COMPARISON["Benchmark/Comparison"]
    USE_CASE --> COMMERCIAL["Commercial Application"]
    
    RESEARCH --> CITE_REQ["Citation Required"]
    DERIVATIVE --> CITE_REQ
    COMPARISON --> CITE_REQ
    COMMERCIAL --> CITE_OPT["Citation Optional<br/>but Appreciated"]
    
    CITE_REQ --> BIB["Include BibTeX entry<br/>in references"]
    CITE_REQ --> ACK["Acknowledge in paper"]
    
    CITE_OPT --> ATTR["Attribution in<br/>documentation"]
```

**Diagram: Citation Requirements by Use Case**

**Academic Use**: Citation is expected when FastComposer contributes to research, including:
- Using the model for experiments
- Building upon the architecture
- Comparing against FastComposer in benchmarks
- Incorporating FastComposer techniques

**Commercial Use**: While not legally required by the MIT License, citation and acknowledgment are appreciated when:
- Deploying FastComposer in production systems
- Offering services based on FastComposer
- Creating derivative products

**Sources:** [README.md:78-86]()

---

## Authors & Contributors

### Primary Authors

The FastComposer system was developed by researchers at MIT:

| Author | Affiliation | Role |
|--------|-------------|------|
| **Guangxuan Xiao** | MIT | Lead researcher and implementation |
| **Tianwei Yin** | MIT | Research contributor |
| **William T. Freeman** | MIT | Research advisor |
| **Frédo Durand** | MIT | Research advisor |
| **Song Han** | MIT | Principal investigator |

### Organization

**MIT HAN Lab** (MIT Hardware-Aware Neural Design Lab)

The MIT HAN Lab specializes in efficient deep learning, focusing on making neural networks faster and more energy-efficient. FastComposer represents their research in efficient personalized image generation.

- **Website**: [https://fastcomposer.mit.edu/](https://fastcomposer.mit.edu/)
- **Lab**: MIT HAN Lab
- **Repository**: [https://github.com/mit-han-lab/fastcomposer](https://github.com/mit-han-lab/fastcomposer)
- **Model Hub**: [https://huggingface.co/mit-han-lab/fastcomposer](https://huggingface.co/mit-han-lab/fastcomposer)

**Sources:** [README.md:1](), [README.md:81-85](), [LICENSE:3]()

---

## Third-Party Dependencies

FastComposer builds upon several open-source libraries and frameworks. Each dependency has its own license and should be acknowledged when redistributing or modifying FastComposer.

### Core Dependencies

| Package | Version | License | Purpose |
|---------|---------|---------|---------|
| **PyTorch** | Latest | BSD-style | Deep learning framework |
| **transformers** | 4.25.1 | Apache 2.0 | CLIP text/image encoders |
| **diffusers** | 0.16.1 | Apache 2.0 | Stable Diffusion base models |
| **accelerate** | Latest | Apache 2.0 | Distributed training |
| **xformers** | Latest | BSD-3-Clause | Memory-efficient attention |

### UI and Utilities

| Package | Version | License | Purpose |
|---------|---------|---------|---------|
| **gradio** | Latest | Apache 2.0 | Web demo interface |
| **clip** | Latest | MIT | Image preprocessing |
| **facenet-pytorch** | Latest | MIT | Face detection utilities |
| **scipy** | Latest | BSD | Scientific computing |
| **triton** | Latest | MIT | GPU kernel optimization |

### Base Models

FastComposer is built on top of pretrained models that have their own licensing terms:

1. **Stable Diffusion v1.4** (`CompVis/stable-diffusion-v1-4`)
   - Base generative model
   - Subject to CreativeML Open RAIL-M License
   - Used for initialization in training and inference

2. **CLIP ViT-L/14** (OpenAI)
   - Image encoder architecture
   - Used for extracting subject embeddings
   - Integrated via transformers library

**Sources:** [README.md:18]()

---

## Acknowledgments

### Research Foundations

FastComposer builds upon foundational work in diffusion models and personalized generation:

- **Stable Diffusion**: Base architecture for diffusion-based image generation
- **CLIP**: Vision-language embeddings for text-image alignment
- **Diffusers Library**: HuggingFace's implementation of diffusion models
- **LoRA**: Low-rank adaptation techniques for efficient fine-tuning

### Data Sources

Training and evaluation data:

- **FFHQ Dataset**: Flickr-Faces-HQ dataset used for training
  - Available at: `https://huggingface.co/datasets/mit-han-lab/ffhq-fastcomposer`
  - Preprocessed with segmentation maps for localization supervision
  
- **CelebA**: Celebrity faces dataset used for evaluation
  - Single-subject evaluation data in `data/celeba_test_single/`

### Community Contributions

- **Replicate API**: Community deployment at [https://replicate.com/cjwbw/fastcomposer](https://replicate.com/cjwbw/fastcomposer)
- **HuggingFace Hub**: Model hosting and distribution
- **GitHub Community**: Issue reports and feedback

**Sources:** [README.md:1](), [README.md:57-59](), [README.md:47-49]()

---

## Proper Attribution Example

When using FastComposer in your project, consider including attribution in your documentation:

### For Research Papers

```markdown
We use FastComposer (Xiao et al., 2024) for multi-subject image generation.
FastComposer enables tuning-free personalized generation with localized 
attention mechanisms.
```

### For Software Projects

```markdown
# Attribution

This project uses FastComposer for personalized image generation.

FastComposer: Tuning-Free Multi-Subject Image Generation with Localized Attention
Copyright (c) 2023 MIT HAN Lab
Licensed under the MIT License
https://github.com/mit-han-lab/fastcomposer

Please cite:
[BibTeX citation here]
```

### For Commercial Applications

```markdown
Image generation powered by FastComposer (MIT HAN Lab)
https://fastcomposer.mit.edu/
```

**Sources:** [README.md:78-86](), [LICENSE:1-22]()

---

## Summary

| Aspect | Details |
|--------|---------|
| **License Type** | MIT License |
| **Copyright Holder** | MIT HAN Lab (2023) |
| **Usage Rights** | Commercial use, modification, distribution, private use |
| **Requirements** | Include copyright notice and license text |
| **Citation Format** | BibTeX entry provided in README |
| **Repository** | https://github.com/mit-han-lab/fastcomposer |
| **Model Weights** | https://huggingface.co/mit-han-lab/fastcomposer |

FastComposer's permissive MIT License allows broad usage in both academic and commercial contexts. While the license does not legally require citation, academic convention and professional courtesy suggest citing the original paper when FastComposer contributes to your research or product. All third-party dependencies used by FastComposer also employ permissive open-source licenses, ensuring compatibility for most use cases.

**Sources:** [LICENSE:1-22](), [README.md:1-87]()