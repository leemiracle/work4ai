<!-- source: DeepWiki mcp.deepwiki.com · repo jixiaozhong/Sonic · page 8 License and Usage Restrictions · fetched 2026-11-12 -->

# License and Usage Restrictions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md

</details>



This document outlines the licensing terms and usage restrictions that apply to the Sonic audio-driven portrait animation system. Understanding these terms is essential for all users to ensure proper and legal use of the software.

## 1. License Overview

Sonic is released under the **Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International (CC BY-NC-SA 4.0)** license. This is a relatively permissive license for non-commercial use, but imposes significant restrictions on commercial applications.

```mermaid
flowchart TD
    A["Sonic License Model"]
    B["CC BY-NC-SA 4.0"]
    C["Attribution Required"]
    D["Non-Commercial Use Only"]
    E["Share-Alike Condition"]
    F["Commercial Option: Tencent Cloud VCLM API"]
    
    A --> B
    B --> C
    B --> D
    B --> E
    A -.-> F
```

Sources: [README.md:13-14](), [LICENSE:1-107]()

## 2. License Terms Explained

The CC BY-NC-SA 4.0 license includes the following key elements:

| License Element | Description |
|-----------------|-------------|
| Attribution (BY) | You must give appropriate credit to the original creators, provide a link to the license, and indicate if changes were made. |
| NonCommercial (NC) | You may not use the material for commercial purposes or monetary compensation. |
| ShareAlike (SA) | If you remix, transform, or build upon the material, you must distribute your contributions under the same license as the original. |

The full license text is available in the LICENSE file in the repository root directory.

Sources: [LICENSE:16-33](), [README.md:13-14]()

## 3. Permitted Uses

Under the terms of the CC BY-NC-SA 4.0 license, you are permitted to:

```mermaid
graph TD
    subgraph "Permitted Uses"
        research["Research Applications"]
        academic["Academic Projects"]
        personal["Personal Projects"]
        education["Educational Purposes"]
        modification["Modify the Code"]
        share["Share Your Modifications"]
    end
    
    subgraph "Requirements"
        attribution["Include Attribution"]
        nc["Non-Commercial Context"]
        sa["Share Under Same License"]
    end
    
    research --> attribution & nc
    academic --> attribution & nc
    personal --> attribution & nc
    education --> attribution & nc
    modification --> attribution & nc & sa
    share --> attribution & nc & sa
```

Sources: [LICENSE:34-54](), [LICENSE:55-72]()

## 4. Usage Restrictions

The license explicitly prohibits certain uses:

### 4.1 Commercial Restriction

The most significant restriction is the prohibition on commercial use. According to the license, "NonCommercial means not primarily intended for or directed towards commercial advantage or monetary compensation" ([LICENSE:29-30]()).

This restricts:
- Selling products or services that incorporate Sonic
- Using Sonic in a commercial product or service
- Charging fees for access to applications built with Sonic
- Using Sonic to generate content for commercial purposes

### 4.2 Other Restrictions

Additional restrictions include:

- You cannot apply additional restrictions to derivatives of Sonic
- You cannot apply technological measures that legally restrict others from doing anything the license permits
- Patent and trademark rights are not licensed under this license

Sources: [LICENSE:36-39](), [LICENSE:47-50](), [README.md:29]()

## 5. Commercial Use Option

As stated in the README file, the developers have provided a specific pathway for commercial use:

> If commercialization is required, please use Tencent Cloud Video Creation Large Model (VCLM)

This service is available through:
- [Tencent Cloud VCLM Introduction](https://cloud.tencent.com/product/vclm)
- [API documentation](https://cloud.tencent.com/document/api/1616/109378)

This represents the only officially sanctioned commercial use option for the technology behind Sonic.

```mermaid
flowchart LR
    A["User Needs"]
    B["Non-Commercial Use"]
    C["Commercial Use"]
    D["Sonic Open Source"]
    E["Tencent Cloud VCLM API"]
    
    A --> B & C
    B --> D
    C --> E
```

Sources: [README.md:29-29]()

## 6. Attribution Requirements

When using Sonic, you must provide appropriate attribution following these guidelines:

1. Include the names of the creators
2. Cite the original paper: "Sonic: Shifting Focus to Global Audio Perception in Portrait Animation, CVPR 2025"
3. Include a link to the original repository: https://github.com/jixiaozhong/Sonic
4. State that the material is licensed under CC BY-NC-SA 4.0
5. Indicate if changes were made to the original

The license recommends including this information in any reasonable manner based on the medium and context.

Sources: [LICENSE:55-67](), [README.md:109-121]()

## 7. ShareAlike Requirement

If you create derivative works based on Sonic:

1. You must distribute your contributions under the same CC BY-NC-SA 4.0 license
2. You must include the text of, or link to, the license
3. You cannot add additional restrictions to your derivative work

This ensures that all derivatives of Sonic remain freely available for non-commercial use.

Sources: [LICENSE:68-72]()

## 8. Community Contributions

Community contributions to Sonic, such as the ComfyUI version mentioned in the README, must also adhere to the same license terms. These contributions extend the functionality of Sonic but do not change its licensing terms.

```mermaid
graph TD
    sonic["Sonic Core Repository"]
    comfy["ComfyUI_Sonic"]
    huggingface["HuggingFace Spaces Demo"]
    future["Future Community Contributions"]
    
    sonic --> |"Same License Terms"| comfy
    sonic --> |"Same License Terms"| huggingface
    sonic --> |"Same License Terms"| future
```

Sources: [README.md:47-50](), [README.md:26-27]()

## 9. License Scope

The license applies to:

- All code in the Sonic repository
- Model weights and checkpoints
- Examples and documentation

It's important to note that while the code includes references to external models (like Stable Video Diffusion), these external models may have their own licenses that must be respected independently.

Sources: [LICENSE:26-28]()

## 10. Academic Citation

While not a license requirement, the README requests appropriate academic citation when Sonic is used in research contexts:

```
@article{ji2024sonic,
  title={Sonic: Shifting Focus to Global Audio Perception in Portrait Animation},
  author={Ji, Xiaozhong and Hu, Xiaobin and Xu, Zhihong and Zhu, Junwei and Lin, Chuming and He, Qingdong and Zhang, Jiangning and Luo, Donghao and Chen, Yi and Lin, Qin and others},
  journal={arXiv preprint arXiv:2411.16331},
  year={2024}
}
```

Sources: [README.md:109-121]()

## 11. License Duration and Termination

The license remains in effect for the duration of the copyright protection. However, it automatically terminates if you fail to comply with its terms. The license can be reinstated if you correct violations within 30 days of discovery.

Sources: [LICENSE:85-95]()

## 12. Disclaimer of Warranties

The license includes a standard disclaimer of warranties, indicating that the software is provided "as-is" without any warranties of any kind, including merchantability or fitness for a particular purpose.

Sources: [LICENSE:80-84]()