<!-- source: DeepWiki mcp.deepwiki.com · repo Mininglamp-AI/Mano-P · page 7 Contributing, Citation, and Licensing · fetched 2026-11-16 -->

# Contributing, Citation, and Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



This page provides a high-level overview of how to engage with the Mano-P project, how to cite the technical research behind the models, and the legal framework governing the software. Mano-P is an open-source GUI-VLA agent project designed for edge devices, released by Mininglamp-AI [README.md:34-40]().

### Community and Contribution

Mano-P follows a phased open-source roadmap, starting with the `mano-cua` skills and progressing toward full training methodologies [README.md:41-41](). We welcome contributions from the community to enhance the ecosystem.

*   **Contribution Workflow**: We utilize a standard fork-and-pull-request model. Developers are encouraged to create feature branches for specific enhancements.
*   **Key Areas**: Contributions are sought in five primary areas: bug fixes, documentation improvements, new feature development, test case expansion, and the creation of new demo scenarios.
*   **Academic Collaboration**: We actively seek partnerships with academic institutions. Interested parties can contact the team at `model@mininglamp.com` [README_CN.md:20-20]().

For a detailed step-by-step guide on the workflow and contact information, see [Contributing to Mano-P](#7.1).

### Technical Papers and Citation

The Mano-P project is backed by extensive research into GUI perception and action reinforcement learning. If you use this codebase or the associated models in your research, please cite the following works [README.md:16-16]():

**Mano Technical Report**
```bibtex
@article{mano2025technical,
  title={Mano: A Holistic Framework for GUI-Aware Agents},
  author={Mano Team, Mininglamp-AI},
  journal={arXiv preprint arXiv:2509.17336},
  year={2025}
}
```

**WebRetriever Benchmark**
```bibtex
@article{webretriever2025,
  title={WebRetriever: A Benchmark for Web Navigation and Information Retrieval},
  author={Mininglamp-AI},
  journal={GitHub Repository},
  year={2025}
}
```

### Licensing and Legal Terms

Mano-P is released under the **Apache License 2.0** [LICENSE:2-5](). This permissive license allows for wide redistribution and modification while providing a clear grant of patent rights from contributors to users [LICENSE:74-88]().

*   **Redistribution**: You may reproduce and distribute the work provided you include a copy of the license and retain all copyright notices [LICENSE:90-106]().
*   **Warranty**: The software is provided "AS IS", without warranties or conditions of any kind [LICENSE:148-156]().
*   **Auditability**: The open-source nature of the project serves as a guarantee for user privacy, allowing the community to audit the local-first execution model [README.md:41-41]().

For more information on the specific legal obligations and the privacy model, see [License and Legal](#7.2).

### System Contribution and Legal Mapping

The following diagrams illustrate the relationship between the contribution/licensing concepts and the physical code structure.

#### Diagram 1: Contribution Flow to Code Entities
This diagram maps the contribution process to the project's phased release components.

```mermaid
graph TD
    "Contributor" -- "Fork/PR" --> "GitHub_Repo[Mininglamp-AI/Mano-P]"
    subgraph "Contribution_Targets"
        "GitHub_Repo" --> "Phase_1[mano-cua_Skills]"
        "GitHub_Repo" --> "Phase_2[Local_SDK_Mano-SDK]"
        "GitHub_Repo" --> "Phase_3[Training_Methods]"
    end
    "Phase_1" -.-> "File_CUA[README.md:41-41]"
    "Phase_2" -.-> "File_SDK[README.md:41-41]"
    "Phase_3" -.-> "File_Train[README.md:41-41]"
```
**Sources:** [README.md:41-41]()

#### Diagram 2: Licensing and Attribution Mapping
This diagram shows how the Apache 2.0 license governs the various artifacts in the repository.

```mermaid
graph LR
    subgraph "Legal_Framework"
        "Apache_2.0[LICENSE:2-5]"
    end
    "Apache_2.0" -- "Governs" --> "Source_Code[Python/Markdown/Shell]"
    "Apache_2.0" -- "Governs" --> "Documentation[README_CN.md/README.md]"
    "Source_Code" -- "Requires_Citation" --> "BibTeX[README.md:16-16]"
    "BibTeX" -- "References" --> "arXiv_2509.17336[Technical_Report]"
```
**Sources:** [LICENSE:2-5](), [README.md:16-16](), [README.md:34-40]()

| Feature | Description | Reference |
| :--- | :--- | :--- |
| **License Type** | Apache License 2.0 | [LICENSE:2-5]() |
| **Copyright Holder** | Mininglamp-AI | [README.md:34-36]() |
| **Primary Paper** | Mano Technical Report (arXiv:2509.17336) | [README.md:16-16]() |
| **Collaboration** | model@mininglamp.com | [README_CN.md:20-20]() |

**Sources:** [README.md:16-16](), [README.md:34-40](), [README_CN.md:20-20](), [LICENSE:2-5]()

---

