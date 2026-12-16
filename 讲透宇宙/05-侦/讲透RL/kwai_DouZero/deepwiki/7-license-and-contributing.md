<!-- source: DeepWiki mcp.deepwiki.com · repo kwai/DouZero · page 7 License and Contributing · fetched 2026-11-13 -->

# License and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document outlines the licensing terms for the DouZero project and provides guidelines for those interested in contributing to its development. For information about the DouZero system architecture and components, please refer to the [System Architecture](#3) page.

## License Information

### Apache License 2.0

DouZero is released under the Apache License 2.0, a permissive free software license that allows users to use, modify, and distribute the software under certain conditions.

```mermaid
flowchart TD
    A["Apache License 2.0"]
    B["User Rights"]
    C["User Obligations"]
    
    A --> B
    A --> C
    
    B1["Use the software freely"]
    B2["Modify the software"]
    B3["Distribute original or modified versions"]
    B4["Use for commercial purposes"]
    
    C1["Include original license"]
    C2["State changes to files"]
    C3["Include copyright notices"]
    C4["Include NOTICE file if present"]
    
    B --> B1
    B --> B2
    B --> B3
    B --> B4
    
    C --> C1
    C --> C2
    C --> C3
    C --> C4
```

The full text of the license can be found in the [LICENSE](LICENSE) file in the project repository.

Sources: [LICENSE:1-201](), [README.md:8-8]()

### Key License Provisions

Under the Apache License 2.0, you are permitted to:

- Use the software for any purpose
- Modify the source code
- Distribute the original or modified versions
- Use the software in commercial products

When distributing DouZero or derivative works, you must:

1. Include a copy of the Apache License 2.0
2. Clearly state any significant changes made to the files
3. Retain all copyright, patent, trademark, and attribution notices
4. Include any NOTICE file with attributions if present

Sources: [LICENSE:66-128]()

### Citing DouZero

If you use DouZero in academic research, please cite the following paper:

```
Zha, Daochen et al. "DouZero: Mastering DouDizhu with Self-Play Deep Reinforcement Learning." ICML (2021).
```

BibTeX format:

```bibtex
@InProceedings{pmlr-v139-zha21a,
  title = 	 {DouZero: Mastering DouDizhu with Self-Play Deep Reinforcement Learning},
  author =       {Zha, Daochen and Xie, Jingru and Ma, Wenye and Zhang, Sheng and Lian, Xiangru and Hu, Xia and Liu, Ji},
  booktitle = 	 {Proceedings of the 38th International Conference on Machine Learning},
  pages = 	 {12333--12344},
  year = 	 {2021},
  editor = 	 {Meila, Marina and Zhang, Tong},
  volume = 	 {139},
  series = 	 {Proceedings of Machine Learning Research},
  month = 	 {18--24 Jul},
  publisher =    {PMLR}
}
```

Sources: [README.md:44-65]()

## Contributing to DouZero

The DouZero project welcomes contributions from the community. This section outlines how you can contribute and the resources available to help you.

```mermaid
flowchart LR
    A["Ways to Contribute to DouZero"]
    B["Code Contributions"]
    C["Issue Reporting"]
    D["Documentation"]
    E["Community Support"]
    
    A --> B
    A --> C
    A --> D
    A --> E
    
    B1["Bug fixes"]
    B2["Feature enhancements"]
    B3["Performance improvements"]
    B4["Model improvements"]
    
    B --> B1
    B --> B2
    B --> B3
    B --> B4
    
    C1["Bug reports"]
    C2["Feature requests"]
    
    C --> C1
    C --> C2
    
    D1["Code documentation"]
    D2["Wiki contributions"]
    D3["Tutorials"]
    
    D --> D1
    D --> D2
    D --> D3
    
    E1["Answer questions"]
    E2["Share experiences"]
    
    E --> E1
    E --> E2
```

Sources: [README.md:29-37](), [README.md:211-213]()

### Getting Started with Contributions

To contribute to DouZero:

1. Fork the repository on GitHub
2. Clone your fork to your local machine
3. Create a new branch for your changes
4. Make your changes following the coding conventions
5. Test your changes
6. Submit a pull request with a clear description of the changes

For significant changes, it's recommended to discuss your ideas in the community channels before starting implementation.

### Coding Guidelines

When contributing code to DouZero, please adhere to the following guidelines:

- Follow the existing code style and structure
- Provide appropriate comments for new functionality
- Include tests for new features or bug fixes
- Update documentation to reflect your changes

### Issue Reporting

If you find a bug or have a feature request, please submit an issue on the GitHub repository with:

- A clear title and description
- Steps to reproduce the issue (for bugs)
- Expected and actual behavior (for bugs)
- Any relevant logs or screenshots
- Suggestions for implementation (for feature requests)

### Community Channels

DouZero has several community channels where you can discuss issues, ask questions, and interact with other contributors:

#### Slack
Join the discussions in the [DouZero Slack channel](https://join.slack.com/t/douzero/shared_invite/zt-rg3rygcw-ouxxDk5o4O0bPZ23vpdwxA).

#### QQ Groups
Several QQ groups are available for Chinese-speaking users:
- Group 1: 819204202
- Group 2: 954183174
- Group 3: 834954839
- Group 4: 211434658
- Group 5: 189203636

The password for all groups is: douzeroqqgroup

Sources: [README.md:29-37]()

## Community Projects and Extensions

The DouZero community has created several extensions and improvements to the original project. These can provide inspiration or starting points for your own contributions.

### Notable Community Projects

| Project | Description | Link |
|---------|-------------|------|
| DouZero ResNet | An improved version of DouZero using ResNet architecture | [GitHub Repository](https://github.com/Vincentzyx/Douzero_Resnet) |
| DouZero FullAuto | A fully automated version of DouZero | [GitHub Repository](https://github.com/Vincentzyx/DouZero_For_HLDDZ_FullAuto) |

### Development Tools and Resources

DouZero development leverages several key repositories and tools:

```mermaid
graph TD
    A["DouZero Development Resources"]
    B["Code Repositories"]
    C["Demo Systems"]
    D["Related Projects"]
    
    A --> B
    A --> C
    A --> D
    
    B1["DouZero Main Repository<br>github.com/kwai/DouZero"]
    B2["DouZero Colab<br>daochenzha/douzero-colab"]
    
    B --> B1
    B --> B2
    
    C1["Online Demo<br>douzero.org"]
    C2["RLCard Showdown<br>Local Demo System"]
    
    C --> C1
    C --> C2
    
    D1["RLCard Project"]
    D2["Awesome-Game-AI"]
    
    D --> D1
    D --> D2
```

Sources: [README.md:15-24](), [README.md:211-217]()

## Core Team and Acknowledgments

### Core Team Members

The following individuals are part of the core team responsible for developing DouZero:

- **Algorithm**: Daochen Zha, Jingru Xie, Wenye Ma, Sheng Zhang, Xiangru Lian, Xia Hu, Ji Liu
- **GUI Demo**: Songyi Huang
- **Community contributors**: Vincentzyx

### Acknowledgments

DouZero acknowledges the following projects and resources:

- The demo is largely based on [RLCard-Showdown](https://github.com/datamllab/rlcard-showdown)
- Code implementation is inspired by [TorchBeast](https://github.com/facebookresearch/torchbeast)

Sources: [README.md:210-217]()