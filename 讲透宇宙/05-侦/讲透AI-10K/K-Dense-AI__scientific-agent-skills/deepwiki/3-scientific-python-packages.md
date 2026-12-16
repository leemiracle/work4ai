<!-- source: DeepWiki mcp.deepwiki.com · repo K-Dense-AI/scientific-agent-skills · page 3 Scientific Python Packages · fetched 2026-11-19 -->

# Scientific Python Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/rdkit/references/api_reference.md](skills/rdkit/references/api_reference.md)
- [skills/rdkit/scripts/molecular_properties.py](skills/rdkit/scripts/molecular_properties.py)
- [skills/scanpy/SKILL.md](skills/scanpy/SKILL.md)
- [skills/scanpy/assets/celltype_mapping.json](skills/scanpy/assets/celltype_mapping.json)
- [skills/scanpy/assets/gene_signatures.json](skills/scanpy/assets/gene_signatures.json)
- [skills/scanpy/assets/pipeline_config.json](skills/scanpy/assets/pipeline_config.json)
- [skills/scanpy/references/r_interop.md](skills/scanpy/references/r_interop.md)
- [skills/scanpy/scripts/_common.py](skills/scanpy/scripts/_common.py)
- [skills/scanpy/scripts/annotate.py](skills/scanpy/scripts/annotate.py)
- [skills/scanpy/scripts/batch_correct.py](skills/scanpy/scripts/batch_correct.py)
- [skills/scanpy/scripts/cluster.py](skills/scanpy/scripts/cluster.py)
- [skills/scanpy/scripts/convert.py](skills/scanpy/scripts/convert.py)
- [skills/scanpy/scripts/find_markers.py](skills/scanpy/scripts/find_markers.py)
- [skills/scanpy/scripts/inspect_data.py](skills/scanpy/scripts/inspect_data.py)

</details>



This section provides an overview of the 70+ optimized Python package skills integrated into the Scientific Agent Skills ecosystem. These skills are organized by scientific domain, ranging from core bioinformatics and cheminformatics to advanced machine learning and specialized physics/engineering packages.

## Overview of Package Skills

The repository provides a standardized interface for interacting with complex scientific libraries. Each skill includes a `SKILL.md` file that defines its metadata, installation procedures, and core capabilities [skills/scanpy/SKILL.md:1-7](). These skills allow AI agents to perform high-level tasks—such as single-cell RNA sequencing analysis, molecular docking, or quantum circuit simulation—using optimized, domain-specific code patterns [skills/scanpy/SKILL.md:50-52]().

### Skill Interoperability

The ecosystem is designed for multi-skill workflows. For example, an agent might use `scanpy` to process single-cell data [skills/scanpy/SKILL.md:14-14](), but drop down to `anndata` for specific I/O details [skills/scanpy/SKILL.md:36-36](). Similarly, molecular analysis might start with `rdkit` for property calculation [skills/rdkit/scripts/molecular_properties.py:25-26]() and then use `deepchem` for toxicity prediction.

### High-Level Skill Categories

| Category | Primary Packages | Key Applications |
| :--- | :--- | :--- |
| **Bioinformatics** | `scanpy`, `anndata`, `biopython`, `gget` | Genomics, Proteomics, Single-cell analysis |
| **Cheminformatics** | `rdkit`, `datamol`, `deepchem`, `matchms` | Drug discovery, Metabolomics, Molecular modeling |
| **Machine Learning** | `pytorch-lightning`, `scikit-learn`, `shap` | Deep learning, Statistical modeling, Interpretability |
| **Data Processing** | `polars`, `dask`, `umap-learn`, `zarr` | Large-scale ETL, Dimensionality reduction |
| **Specialized Science** | `astropy`, `qiskit`, `cobrapy`, `pymatgen` | Astronomy, Quantum computing, Metabolic modeling |

**Sources**: [skills/scanpy/SKILL.md:1-14](), [skills/rdkit/references/api_reference.md:5-7](), [skills/rdkit/scripts/molecular_properties.py:17-22]().

---

## Bioinformatics & Genomics Packages
Skills in this domain focus on the "scverse" ecosystem and sequence analysis.
*   **Single-Cell Analysis**: `scanpy` provides a full pipeline from QC to trajectory inference [skills/scanpy/SKILL.md:14-14](). It handles data loading via `load_anndata` across formats like `.h5ad`, 10x HDF5, and `.mtx` [skills/scanpy/scripts/_common.py:53-63]().
*   **R Interoperability**: The `r_interop.md` guide provides instructions for converting Seurat or SingleCellExperiment objects into `.h5ad` using `zellkonverter` and `Seurat::as.SingleCellExperiment` [skills/scanpy/references/r_interop.md:153-155]().
*   **Genomic Operations**: Skills cover sequence analysis (BioPython), differential expression (PyDESeq2), and pathway enrichment (gseapy).

For details, see [Bioinformatics & Genomics Packages](#3.1).

**Sources**: [skills/scanpy/SKILL.md:1-97](), [skills/scanpy/scripts/_common.py:1-127](), [skills/scanpy/references/r_interop.md:1-206]().

---

## Cheminformatics & Drug Discovery Packages
These skills facilitate molecular modeling and chemical property prediction.
*   **Core Chemistry**: `rdkit` is the primary engine for molecule I/O (`Chem.MolFromSmiles`), sanitization, and substructure searching [skills/rdkit/references/api_reference.md:13-85]().
*   **Property Prediction**: The `molecular_properties.py` script calculates MW, LogP, TPSA, and drug-likeness metrics like QED and Lipinski's Rule of Five [skills/rdkit/scripts/molecular_properties.py:30-81]().
*   **3D Modeling**: `AllChem` entities support 3D conformer generation (`EmbedMolecule`) and force field optimization using UFF or MMFF [skills/rdkit/references/api_reference.md:138-152]().

For details, see [Cheminformatics & Drug Discovery Packages](#3.2).

**Sources**: [skills/rdkit/references/api_reference.md:1-163](), [skills/rdkit/scripts/molecular_properties.py:1-204]().

---

## Machine Learning & AI Packages
This section covers general-purpose and scientific-specific AI tools.
*   **Deep Learning**: Integration with `pytorch-lightning` and HuggingFace `transformers` for model training and deployment.
*   **Scientific ML**: Specialized tools like `TorchGeometric` for Graph Neural Networks (GNNs) and `BioMNI` for multi-agent scientific reasoning.
*   **Interpretability**: `shap` for explaining model predictions and `statsmodels` for rigorous statistical inference.

For details, see [Machine Learning & AI Packages](#3.3).

**Sources**: [skills/scanpy/SKILL.md:3-3]().

---

## Data Processing & Statistics Packages
High-performance data manipulation is critical for scientific workflows.
*   **Large-scale Data**: `polars` and `dask` handle high-velocity and out-of-memory datasets [skills/scanpy/SKILL.md:26-32]().
*   **Forecasting**: `timesfm-forecasting` for zero-shot time-series analysis and `aeon` for time-series classification.
*   **Symbolic Math**: `sympy` for exact mathematical derivations and `pint` for physical unit tracking.

For details, see [Time Series, Statistics & Data Processing Packages](#3.4).

**Sources**: [skills/scanpy/SKILL.md:26-32]().

---

## Specialized Science Packages
Domain-specific packages for physics, astronomy, and engineering.
*   **Metabolic Modeling**: `cobrapy` for constraint-based reconstruction and analysis.
*   **Quantum Computing**: `qiskit`, `pennylane`, and `quTip` for quantum simulation.
*   **Materials Science**: `pymatgen` for crystallography and materials analysis.

For details, see [Specialized Science Packages](#3.5).

---

## Natural Language to Code Entity Mapping

The following diagrams illustrate how natural language research intents are mapped to specific code entities and package structures within the skills.

### Intent to Bioinformatics Entity Mapping
Research intents are resolved to specific scripts and methods within the `scanpy` skill.

```mermaid
graph TD
    "User Intent" -->|"Run scRNA Pipeline"| Pipeline["scripts/run_pipeline.py"]
    "User Intent" -->|"Find Markers"| Markers["scripts/find_markers.py"]
    "User Intent" -->|"Batch Correct"| Batch["scripts/batch_correct.py"]
    
    Pipeline -->|"Call"| SC_PP["scanpy.pp"]
    Markers -->|"Rank Genes"| SC_TL_RG["scanpy.tl.rank_genes_groups"]
    Batch -->|"Integrate"| Harmony["scanpy.external.pp.harmony_integrate"]

    subgraph "Code Entity Space"
    SC_PP
    SC_TL_RG
    Harmony
    end
```
**Sources**: [skills/scanpy/SKILL.md:58-66](), [skills/scanpy/scripts/find_markers.py:46-47](), [skills/scanpy/scripts/batch_correct.py:43-43]().

### Intent to Cheminformatics Entity Mapping
Mapping chemical research tasks to `rdkit` API entities.

```mermaid
graph TD
    "Research Task" -->|"Parse SMILES"| MolFromSmi["rdkit.Chem.MolFromSmiles"]
    "Research Task" -->|"Calc LogP"| Descriptors["rdkit.Chem.Descriptors.MolLogP"]
    "Research Task" -->|"Gen 3D"| Embed["rdkit.Chem.AllChem.EmbedMolecule"]

    MolFromSmi -->|"Returns"| MolObj["rdkit.Chem.Mol"]
    Descriptors -->|"Input"| MolObj
    Embed -->|"Input"| MolObj

    subgraph "Package Logic"
    MolObj
    end
```
**Sources**: [skills/rdkit/references/api_reference.md:13-13](), [skills/rdkit/scripts/molecular_properties.py:40-40](), [skills/rdkit/references/api_reference.md:141-141]().

---

