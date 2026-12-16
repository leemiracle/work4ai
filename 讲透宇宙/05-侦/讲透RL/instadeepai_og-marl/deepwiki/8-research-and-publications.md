<!-- source: DeepWiki mcp.deepwiki.com · repo instadeepai/og-marl · page 8 Research and Publications · fetched 2026-12-07 -->

# Research and Publications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/dataset_cards/index.md](docs/dataset_cards/index.md)
- [docs/datasets.md](docs/datasets.md)
- [docs/html_from_dict.py](docs/html_from_dict.py)
- [docs/videos.md](docs/videos.md)
- [examples/download_dataset.py](examples/download_dataset.py)
- [mkdocs.yml](mkdocs.yml)

</details>



This page provides an overview of the research papers associated with OG-MARL, including the main publications that introduced the datasets and baselines, related research that extends the framework, and prior works whose datasets have been integrated into the platform. It also contains detailed citation information for researchers using OG-MARL in their work.

For baseline performance results across different environments and algorithms, see [Baseline Results](#8.1). For video presentations and talks about OG-MARL, see [Videos and Presentations](#8.2).

## Main OG-MARL Publications

### OG-MARL Datasets (AAMAS 2023)

The foundational work introducing the OG-MARL dataset collection was published as an extended abstract at the International Conference on Autonomous Agents and Multiagent Systems (AAMAS) in 2023. This work established the standardized benchmark for offline multi-agent reinforcement learning research.

**Paper**: "Off-the-Grid MARL: Datasets and Baselines for Offline Multi-Agent Reinforcement Learning"  
**Authors**: Claude Formanek, Asad Jeewa, Jonathan Shock, Arnu Pretorius  
**Venue**: AAMAS 2023 Extended Abstract  
**ArXiv**: [https://arxiv.org/abs/2302.00521](https://arxiv.org/abs/2302.00521)

This publication introduced the initial dataset collection with quality levels (`Good`, `Medium`, `Poor`, `Replay`) across multiple environments including SMAC v1, SMAC v2, MAMuJoCo, PettingZoo, and Flatland.

**BibTeX Citation**:
```
@inproceedings{formanek2023ogmarl,
    author = {Formanek, Claude and Jeewa, Asad and Shock, Jonathan and Pretorius, Arnu},
    title = {Off-the-Grid MARL: Datasets and Baselines for Offline Multi-Agent Reinforcement Learning},
    year = {2023},
    publisher = {AAMAS},
    booktitle = {Extended Abstract at the 2023 International Conference on Autonomous Agents and Multiagent Systems},
}
```

Sources: [README.md:196-205]()

### OG-MARL Baselines (NeurIPS 2024)

The comprehensive baseline evaluation study was published at the Neural Information Processing Systems (NeurIPS) conference in 2024. This work systematically evaluated offline MARL algorithms across the standardized datasets and identified common pitfalls in evaluation practices.

**Paper**: "Dispelling the Mirage of Progress in Offline MARL through Standardised Baselines and Evaluation"  
**Authors**: Juan Formanek, Callum R. Tilbury, Louise Beyers, Jonathan Shock, Arnu Pretorius  
**Venue**: NeurIPS 2024 (Advances in Neural Information Processing Systems, Volume 37)  
**Pages**: 139650--139672  
**Video Presentation**: [https://neurips.cc/virtual/2024/poster/97812](https://neurips.cc/virtual/2024/poster/97812)

This publication provides the definitive baseline results for TensorFlow 2 implementations of IDDPG, IQL, MADDPG, and QMIX with various offline learning modifications.

**BibTeX Citation**:
```
@inproceedings{NEURIPS2024_fc6247c3,
 author = {Formanek, Juan and Tilbury, Callum R. and Beyers, Louise and Shock, Jonathan and Pretorius, Arnu},
 booktitle = {Advances in Neural Information Processing Systems},
 pages = {139650--139672},
 publisher = {Curran Associates, Inc.},
 title = {Dispelling the Mirage of Progress in Offline MARL through Standardised Baselines and Evaluation},
 volume = {37},
 year = {2024}
}
```

Sources: [README.md:213-222](), [docs/videos.md:10-14]()

### Technical Report: Prior Works Integration (2024)

A technical report detailing the conversion and benchmarking of datasets from prior offline MARL research was released on ArXiv in 2024. This work ensures compatibility between different dataset formats and provides unified evaluation across all sources.

**Paper**: Technical Report on Converting Prior Works to Vaults  
**ArXiv**: [https://arxiv.org/abs/2406.09068](https://arxiv.org/abs/2406.09068)

This report covers the integration of OMAR, CFCQL, OMIGA, and AlberDICE datasets into the Flashbax Vault format, enabling cross-dataset comparisons.

Sources: [README.md:140]()

## Publications Research Ecosystem

```mermaid
graph TB
    subgraph "Core OG-MARL Publications"
        AAMAS2023["AAMAS 2023<br/>OG-MARL Datasets"]
        NeurIPS2024["NeurIPS 2024<br/>Standardised Baselines"]
        TechReport["Technical Report 2024<br/>Prior Works Integration"]
    end
    
    subgraph "Extended Research"
        Oryx["NeurIPS 2025<br/>Oryx Sequence Model"]
        PolyGames["Coordination Failure<br/>Study"]
        SelectiveReinc["Selective Reincarnation<br/>in MARL"]
    end
    
    subgraph "Prior Works Integrated"
        OMAR["ICML 2022<br/>Pan et al. - OMAR"]
        CFCQL["NeurIPS 2023<br/>Shao et al. - CFCQL"]
        OMIGA["NeurIPS 2023<br/>Wang et al. - OMIGA"]
    end
    
    subgraph "Codebase Components"
        Datasets[("HuggingFace Datasets<br/>InstaDeepAI/og-marl")]
        TF2Baselines["og_marl/baselines/tf2_systems/"]
        JAXBaselines["og_marl/baselines/jax_systems/"]
        VaultUtils["og_marl/vault_utils/"]
    end
    
    AAMAS2023 -->|"introduces"| Datasets
    NeurIPS2024 -->|"evaluates"| TF2Baselines
    TechReport -->|"converts to"| VaultUtils
    
    Oryx -->|"implemented in"| JAXBaselines
    
    OMAR -->|"datasets converted"| Datasets
    CFCQL -->|"datasets converted"| Datasets
    OMIGA -->|"datasets converted"| Datasets
    
    TechReport -->|"documents"| OMAR
    TechReport -->|"documents"| CFCQL
    TechReport -->|"documents"| OMIGA
```

Sources: [README.md:72-92](), [README.md:139-149](), [README.md:193-224](), [mkdocs.yml:42-45]()

## Related Research Published with OG-MARL

### Oryx: Scalable Sequence Model for Many-Agent Coordination (NeurIPS 2025)

Oryx introduces a scalable sequence model architecture for offline MARL that can handle many-agent coordination problems. The implementation is available in the JAX systems.

**Paper**: "Oryx: a Scalable Sequence Model for Many-Agent Coordination in Offline MARL"  
**Authors**: Claude Formanek, Omayma Mahjoub, Louay Ben Nessir, Sasha Abramowitz, Ruan de Kock, Wiem Khlifi, Simon Du Toit, Felix Chalumeau, Daniel Rajaonarivonivelomanantsoa, Arnol Fokam, and others  
**Venue**: NeurIPS 2025 (Advances in Neural Information Processing Systems)  
**ArXiv**: [https://arxiv.org/abs/2505.22151](https://arxiv.org/abs/2505.22151)

**Code Implementations**:
- Discrete action environments: [og_marl/baselines/jax_systems/offline/discrete_oryx.py]()
- Continuous action environments: [og_marl/baselines/jax_systems/offline/cont_oryx.py]()

**Usage Example** (from README):
```bash
# Discrete action environments
python og_marl/baselines/jax_systems/offline/discrete_oryx.py \
    system.source=og_marl system.env_name=smac_v1 \
    system.scenario=3m system.dataset=Good

# Continuous action environments
python og_marl/baselines/jax_systems/offline/cont_oryx.py \
    system.source=omiga system.env_name=mamujoco \
    system.scenario=6halfcheetah system.dataset=Expert
```

**BibTeX Citation**:
```
@inproceedings{formanek2025oryx,
  title={Oryx: a Scalable Sequence Model for Many-Agent Coordination in Offline MARL},
  author={Formanek, Claude and Mahjoub, Omayma and Nessir, Louay Ben and Abramowitz, Sasha and de Kock, Ruan and Khlifi, Wiem and Toit, Simon Du and Chalumeau, Felix and Rajaonarivonivelomanantsoa, Daniel and Fokam, Arnol and others},
  journal={Advances in Neural Information Processing Systems},
  year={2025}
}
```

Sources: [README.md:72-92](), [mkdocs.yml:43]()

### Coordination Failure in Cooperative Offline MARL

Research investigating coordination failure patterns in cooperative offline MARL settings using OG-MARL benchmarks.

**Documentation**: Available at `research/polygames.md` in the documentation site

Sources: [mkdocs.yml:44]()

### Selective Reincarnation in Multi-Agent Reinforcement Learning

Research on selective reincarnation techniques for multi-agent systems evaluated using OG-MARL environments and datasets.

**Documentation**: Available at `research/selective-reincarnation.md` in the documentation site

Sources: [mkdocs.yml:45]()

## Datasets from Prior Works

OG-MARL has integrated datasets from several prior offline MARL research papers, converting them to the standardized Flashbax Vault format for unified access and evaluation.

### Prior Works Dataset Sources

| Paper | Authors | Venue | Environments | Source Code |
|-------|---------|-------|--------------|-------------|
| OMAR: Open-World Multi-Agent Reinforcement Learning | Pan et al. | ICML 2022 | MAMuJoCo (2halfcheetah)<br/>MPE (simple_spread, simple_tag, simple_world) | [github.com/ling-pan/OMAR](https://github.com/ling-pan/OMAR) |
| CFCQL: Counterfactual Conservative Q-Learning | Shao et al. | NeurIPS 2023 | SMAC v1 (5m_vs_6m, 2s3z, 3s_vs_5z, 6h_vs_8z) | [github.com/thu-rllab/CFCQL](https://github.com/thu-rllab/CFCQL) |
| OMIGA: Offline Multi-Agent Reinforcement Learning with Implicit Global-to-Local Value Regularization | Wang et al. | NeurIPS 2023 | SMAC v1 (5m_vs_6m, 6h_vs_8z, 2c_vs_64zg, corridor)<br/>MAMuJoCo (6halfcheetah, 3hopper, 2ant) | [github.com/ZhengYinan-AIR/OMIGA](https://github.com/ZhengYinan-AIR/OMIGA) |

### Dataset Quality Levels from Prior Works

The prior works use different dataset quality nomenclature compared to OG-MARL's original scheme:

| Source | Quality Levels Available |
|--------|--------------------------|
| OG-MARL (original) | Good, Medium, Poor, Replay |
| CFCQL | Expert, Medium, Medium-Replay, Mixed |
| OMIGA | Good, Medium, Poor, Expert, Medium-Expert, Medium-Replay |
| OMAR | Expert, Medium, Medium-Replay, Random |
| AlberDICE | Expert |

These datasets are downloadable through the same unified API as OG-MARL datasets:

```python
from og_marl.vault_utils.download_vault import download_and_unzip_vault

# Download OMAR dataset
download_and_unzip_vault("omar", "mamujoco", "2halfcheetah")

# Download CFCQL dataset
download_and_unzip_vault("cfcql", "smac_v1", "5m_vs_6m")

# Download OMIGA dataset
download_and_unzip_vault("omiga", "mamujoco", "6halfcheetah")
```

Sources: [README.md:139-149](), [docs/dataset_cards/index.md:29-70](), [examples/download_dataset.py:16-26]()

## Code-to-Publication Mapping

```mermaid
graph LR
    subgraph "Dataset Sources"
        HF["HuggingFace<br/>InstaDeepAI/og-marl"]
    end
    
    subgraph "Source-Specific Code Paths"
        OGMARL_DATA["source='og_marl'<br/>AAMAS 2023 datasets"]
        OMAR_DATA["source='omar'<br/>Pan et al. 2022"]
        CFCQL_DATA["source='cfcql'<br/>Shao et al. 2023"]
        OMIGA_DATA["source='omiga'<br/>Wang et al. 2023"]
        ALBERDICE_DATA["source='alberdice'<br/>AlberDICE"]
    end
    
    subgraph "Baseline Implementations"
        TF2["og_marl/baselines/tf2_systems/<br/>NeurIPS 2024 baselines"]
        JAX["og_marl/baselines/jax_systems/<br/>Oryx NeurIPS 2025"]
        PyTorch["og_marl/baselines/pytorch_systems/<br/>PyTorch variants"]
    end
    
    subgraph "Utilities"
        Download["og_marl/vault_utils/download_vault.py<br/>downloads from HuggingFace"]
        Analysis["og_marl/vault_utils/analyse_vault.py<br/>dataset statistics"]
    end
    
    HF -->|"hosts"| OGMARL_DATA
    HF -->|"hosts"| OMAR_DATA
    HF -->|"hosts"| CFCQL_DATA
    HF -->|"hosts"| OMIGA_DATA
    HF -->|"hosts"| ALBERDICE_DATA
    
    Download -->|"fetches"| OGMARL_DATA
    Download -->|"fetches"| OMAR_DATA
    Download -->|"fetches"| CFCQL_DATA
    Download -->|"fetches"| OMIGA_DATA
    Download -->|"fetches"| ALBERDICE_DATA
    
    OGMARL_DATA --> TF2
    OMAR_DATA --> TF2
    CFCQL_DATA --> TF2
    OMIGA_DATA --> TF2
    
    OGMARL_DATA --> JAX
    OMIGA_DATA --> JAX
    
    Analysis -->|"evaluates"| OGMARL_DATA
    Analysis -->|"evaluates"| OMAR_DATA
```

Sources: [og_marl/vault_utils/download_vault.py](), [og_marl/baselines/tf2_systems/](), [og_marl/baselines/jax_systems/]()

## Citation Guidelines

### When to Cite OG-MARL Datasets

If you use any datasets from OG-MARL (including those originally from prior works but accessed through the OG-MARL platform), cite the AAMAS 2023 paper:

```
@inproceedings{formanek2023ogmarl,
    author = {Formanek, Claude and Jeewa, Asad and Shock, Jonathan and Pretorius, Arnu},
    title = {Off-the-Grid MARL: Datasets and Baselines for Offline Multi-Agent Reinforcement Learning},
    year = {2023},
    publisher = {AAMAS},
    booktitle = {Extended Abstract at the 2023 International Conference on Autonomous Agents and Multiagent Systems},
}
```

### When to Cite OG-MARL Baselines

If you use baseline implementations from `og_marl/baselines/tf2_systems/` or compare against OG-MARL baseline results, cite the NeurIPS 2024 paper:

```
@inproceedings{NEURIPS2024_fc6247c3,
 author = {Formanek, Juan and Tilbury, Callum R. and Beyers, Louise and Shock, Jonathan and Pretorius, Arnu},
 booktitle = {Advances in Neural Information Processing Systems},
 pages = {139650--139672},
 publisher = {Curran Associates, Inc.},
 title = {Dispelling the Mirage of Progress in Offline MARL through Standardised Baselines and Evaluation},
 volume = {37},
 year = {2024}
}
```

### When to Cite Oryx

If you use the Oryx implementation from `og_marl/baselines/jax_systems/offline/discrete_oryx.py` or `og_marl/baselines/jax_systems/offline/cont_oryx.py`, cite the NeurIPS 2025 paper:

```
@inproceedings{formanek2025oryx,
  title={Oryx: a Scalable Sequence Model for Many-Agent Coordination in Offline MARL},
  author={Formanek, Claude and Mahjoub, Omayma and Nessir, Louay Ben and Abramowitz, Sasha and de Kock, Ruan and Khlifi, Wiem and Toit, Simon Du and Chalumeau, Felix and Rajaonarivonivelomanantsoa, Daniel and Fokam, Arnol and others},
  journal={Advances in Neural Information Processing Systems},
  year={2025}
}
```

### When to Cite Prior Works

If you specifically use datasets from OMAR, CFCQL, or OMIGA (even when accessed through OG-MARL), also cite the original papers:

**OMAR (Pan et al., 2022)**:
```
@inproceedings{pan22omar,
    title={OMAR: Open-World Multi-Agent Reinforcement Learning},
    author={Pan, Ling and others},
    booktitle={International Conference on Machine Learning},
    year={2022}
}
```

**CFCQL (Shao et al., 2023)**:
```
@inproceedings{shao2023cfcql,
    title={Counterfactual Conservative Q-Learning for Offline Multi-Agent Reinforcement Learning},
    author={Shao, Jian and others},
    booktitle={NeurIPS},
    year={2023}
}
```

**OMIGA (Wang et al., 2023)**:
```
@inproceedings{wang2023omiga,
    title={Offline Multi-Agent Reinforcement Learning with Implicit Global-to-Local Value Regularization},
    author={Wang, Yinan and others},
    booktitle={NeurIPS},
    year={2023}
}
```

Sources: [README.md:193-224](), [README.md:139-149]()

## License and Acknowledgements

OG-MARL is released under the Apache License 2.0. The development of this library was supported with Cloud TPUs from Google's TPU Research Cloud (TRC).

For detailed license terms, see [LICENSE]() in the repository root.

Sources: [README.md:227-230](), [LICENSE:1-202]()

---

