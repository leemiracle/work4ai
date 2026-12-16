<!-- source: DeepWiki mcp.deepwiki.com · repo VAST-AI-Research/TripoSR · page 7 License and Attribution · fetched 2026-11-12 -->

# License and Attribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- LICENSE
- README.md

</details>



This document outlines the licensing terms, copyright information, and proper attribution guidelines for the TripoSR project. It explains how to legally use, modify, and distribute the software and models, as well as how to properly cite the work in academic contexts.

## License Overview

TripoSR is released under the MIT License, a permissive open-source license that allows for extensive freedom in using and modifying the software. The license covers all components of the project, including:

- Source code
- Pretrained models
- Interactive online demo
- Documentation

```mermaid
graph TD
    A["TripoSR Project"] --> B["MIT License"]
    B --> C["Source Code"]
    B --> D["Pretrained Models"]
    B --> E["Interactive Demo"]
    B --> F["Documentation"]
    
    style A stroke-width:2px
    style B stroke-width:2px
```

Sources: [LICENSE](), [README.md:25-25]()

### License Terms

The MIT License grants users the following rights:

- Use the software for any purpose
- Modify the software
- Distribute the software
- Sublicense the software
- Sell copies of the software

The only requirement is that the original copyright notice and the license text must be included in all copies or substantial portions of the software.

```mermaid
graph LR
    A["MIT License Rights"] --> B["Use"]
    A --> C["Modify"]
    A --> D["Distribute"]
    A --> E["Sublicense"]
    A --> F["Sell"]
    
    G["MIT License Requirement"] --> H["Include Copyright Notice and License Text"]
    
    style A stroke-width:2px
    style G stroke-width:2px
```

Sources: [LICENSE:5-21]()

### Full License Text

The full text of the MIT License as it applies to TripoSR:

```
MIT License

Copyright (c) 2024 Tripo AI & Stability AI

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
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

Sources: [LICENSE:1-21]()

## Copyright Holders

TripoSR is a collaborative project developed by:

1. **Tripo AI** - https://www.tripo3d.ai/
2. **Stability AI** - https://stability.ai/

The copyright is held jointly by these two organizations, as indicated in the license statement.

Sources: [LICENSE:3-3](), [README.md:7-7]()

## Proper Attribution

### When Attribution is Required

According to the MIT License terms, you must include the original copyright notice and license text in any copies or substantial portions of the TripoSR software. This applies to:

- Direct copies of the software
- Modified versions of the software
- Software that includes substantial portions of TripoSR code
- Redistributions in source or binary form

### How to Attribute

To properly attribute TripoSR in your project:

1. Include the full MIT License text (shown above)
2. Maintain the original copyright notice: `Copyright (c) 2024 Tripo AI & Stability AI`
3. Clearly indicate that portions of your work are derived from TripoSR, if applicable

```mermaid
flowchart TD
    A["Attribution Process"] --> B["Include MIT License Text"]
    A --> C["Maintain Copyright Notice"]
    A --> D["Indicate TripoSR as Source"]
    
    B --> E["In License File"]
    C --> F["Copyright (c) 2024 Tripo AI & Stability AI"]
    D --> G["'Based on TripoSR by Tripo AI & Stability AI'"]
    
    style A stroke-width:2px
```

Sources: [LICENSE:10-13]()

## Academic Citation

For academic use or referencing TripoSR in research papers, please use the following citation format:

```
@article{TripoSR2024,
  title={TripoSR: Fast 3D Object Reconstruction from a Single Image},
  author={Tochilkin, Dmitry and Pankratz, David and Liu, Zexiang and Huang, Zixuan and and Letts, Adam and Li, Yangguang and Liang, Ding and Laforte, Christian and Jampani, Varun and Cao, Yan-Pei},
  journal={arXiv preprint arXiv:2403.02151},
  year={2024}
}
```

This citation refers to the technical report detailing the model architecture, training process, and performance comparisons.

Sources: [README.md:69-77]()

## Additional Resources for Attribution

When using TripoSR in your projects, you may also reference the following resources:

| Resource | URL |
|----------|-----|
| Paper | https://arxiv.org/abs/2403.02151 |
| Model Card | https://huggingface.co/stabilityai/TripoSR |
| Demo | https://huggingface.co/spaces/stabilityai/TripoSR |
| GitHub Repository | https://github.com/VAST-AI-Research/TripoSR |

Sources: [README.md:1-1]()

## Dependencies and Third-Party Licenses

TripoSR relies on several open-source dependencies, each with their own licenses. When using TripoSR, you should be aware that these dependencies may have different licensing terms than TripoSR itself.

Key dependencies include:

- PyTorch
- NumPy
- Transformers
- Trimesh
- Torchmcubes
- Xatlas
- ModernGL
- Gradio
- Huggingface-hub

While the TripoSR codebase itself is MIT licensed, please ensure you comply with the licensing terms of any dependencies you use in conjunction with TripoSR.

```mermaid
graph TD
    A["TripoSR Licensing Structure"] --> B["TripoSR Core<br/>(MIT License)"]
    A --> C["Dependencies<br/>(Various Licenses)"]
    
    C --> D["PyTorch"]
    C --> E["NumPy"]
    C --> F["Transformers"]
    C --> G["Trimesh"]
    C --> H["Torchmcubes"]
    C --> I["Other Libraries"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
```

## Disclaimer of Warranty

As stated in the MIT License, TripoSR is provided "as is" without warranty of any kind. The authors and copyright holders cannot be held liable for any claims, damages, or other liabilities arising from the use of the software.

Sources: [LICENSE:14-20]()