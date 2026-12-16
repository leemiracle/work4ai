<!-- source: DeepWiki mcp.deepwiki.com · repo K-Dense-AI/scientific-agent-skills · page 8 Geospatial, Finance & Domain-Specific Skills · fetched 2026-11-19 -->

# Geospatial, Finance & Domain-Specific Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/geopandas/SKILL.md](skills/geopandas/SKILL.md)
- [skills/geopandas/references/crs-management.md](skills/geopandas/references/crs-management.md)
- [skills/geopandas/references/data-io.md](skills/geopandas/references/data-io.md)
- [skills/geopandas/references/data-structures.md](skills/geopandas/references/data-structures.md)
- [skills/geopandas/references/geometric-operations.md](skills/geopandas/references/geometric-operations.md)
- [skills/geopandas/references/spatial-analysis.md](skills/geopandas/references/spatial-analysis.md)
- [skills/geopandas/references/visualization.md](skills/geopandas/references/visualization.md)
- [skills/geopandas/scripts/_common.py](skills/geopandas/scripts/_common.py)
- [skills/geopandas/scripts/crs_reprojection_plan.py](skills/geopandas/scripts/crs_reprojection_plan.py)
- [skills/geopandas/scripts/export_plan.py](skills/geopandas/scripts/export_plan.py)
- [skills/geopandas/scripts/geometry_validity_report.py](skills/geopandas/scripts/geometry_validity_report.py)
- [skills/lab-hardware-cad/SKILL.md](skills/lab-hardware-cad/SKILL.md)
- [skills/lab-hardware-cad/assets/standards.json](skills/lab-hardware-cad/assets/standards.json)
- [skills/lab-hardware-cad/references/build123d-patterns.md](skills/lab-hardware-cad/references/build123d-patterns.md)
- [skills/lab-hardware-cad/references/fabrication-limits.md](skills/lab-hardware-cad/references/fabrication-limits.md)
- [skills/lab-hardware-cad/references/labware-adapters.md](skills/lab-hardware-cad/references/labware-adapters.md)
- [skills/lab-hardware-cad/references/microfluidics.md](skills/lab-hardware-cad/references/microfluidics.md)
- [skills/lab-hardware-cad/references/optomechanics.md](skills/lab-hardware-cad/references/optomechanics.md)
- [skills/lab-hardware-cad/references/validation.md](skills/lab-hardware-cad/references/validation.md)
- [skills/lab-hardware-cad/scripts/_common.py](skills/lab-hardware-cad/scripts/_common.py)
- [skills/lab-hardware-cad/scripts/check.py](skills/lab-hardware-cad/scripts/check.py)
- [skills/lab-hardware-cad/scripts/gen.py](skills/lab-hardware-cad/scripts/gen.py)

</details>



This section covers specialized domain skills that extend the Scientific Agent Skills repository to geospatial science, financial data analysis, protein engineering, numerical computing, lab hardware design, and other specialized scientific tools. These skills serve to translate diverse scientific and industrial data sources into structured insights usable by AI agents in multidisciplinary workflows.

The following child pages provide detailed technical documentation and usage examples for each domain skill cluster:

- [Geospatial Science & Remote Sensing](#8.1)
- [Financial & Economic Data Skills](#8.2)
- [Protein Engineering & Structural Biology](#8.3)
- [Lab Hardware CAD & Physical Science Tools](#8.4)
- [Bioinformatics Workflow & Surveillance Tools](#8.5)

---

## [8.1] Geospatial Science & Remote Sensing

The geospatial skill suite centers on **GeoMaster**, a comprehensive framework for Earth observation, satellite imagery processing, and geographic data analysis. GeoMaster supports querying and manipulation of major public satellite missions such as Sentinel-1/2/3, Landsat, and MODIS, with over 500 worked examples in 8 programming languages including Python, R, Julia, JavaScript, and C++ [scientific-skills/geomaster/README.md:1-106](). 

Supporting libraries include:

- **GeoPandas:** Vector GIS data handling, coordinate reference system (CRS) management, and spatial analysis [scientific-skills/geomaster/SKILL.md:112-121]().

- **Rasterio, xarray, GDAL:** Raster data input/output and processing [scientific-skills/geomaster/SKILL.md:113]()

- **STAC/COG Cloud Integration:** Access to cloud-native satellite imagery repositories using `pystac-client` and Microsoft's Planetary Computer API [scientific-skills/geomaster/SKILL.md:29-35]().

Key functionalities offered encompass:

- CRS transformation and reprojection between geographic (lat/lon) and projected coordinate systems.

- Spectral indices computations such as Normalized Difference Vegetation Index (NDVI), Enhanced Vegetation Index (EVI), and Normalized Difference Water Index (NDWI).

- Spatial machine learning models including Random Forest and Convolutional Neural Networks for land cover classification tasks.

Use of GeoMaster unifies raw satellite data access, GIS vector/raster analyses, and machine learning pipelines, enabling AI agents to embed geospatial intelligence in scientific investigations.

For detailed usage, parameters, and API examples, see the child page [Geospatial Science & Remote Sensing](#8.1).

---

## [8.2] Financial & Economic Data Skills

This skill group enables retrieval and analysis of diverse financial and economic datasets from authoritative sources, integrated seamlessly into AI workflows for quantitative research and decision support.

Data covered include:

- **U.S. Fiscal Data:** 54 datasets and 182 tables from the U.S. Treasury’s open data API, covering comprehensive fiscal metrics such as National Debt ("Debt to the Penny") and Daily Treasury Statements [scientific-skills/usfiscaldata/SKILL.md:3-11]().

- **Alpha Vantage:** Real-time and historical stock prices, forex data, and a range of technical indicators.

- **FRED (Federal Reserve Economic Data):** Access to over 800,000 economic time series.

- **SEC EDGAR:** Retrieval and parsing of SEC filings, including XBRL data for detailed corporate financial analysis.

- **Hedge Fund Monitor:** Monitoring and analytics for hedge fund investments.

This domain skill set streamlines financial time series extraction and technical analytics to augment economic modeling and risk assessment.

For complete details, API methods, and usage examples, see the child page [Financial & Economic Data Skills](#8.2).

---

## [8.3] Protein Engineering & Structural Biology

Advanced computational biology tools are provided here for protein sequence modeling, structural prediction, and experimental design to accelerate molecular bioengineering.

Highlighted technologies:

- **ESM3/ESM-C:** Protein language models enabling generative design and fitness landscape predictions.

- **DiffDock:** Molecular docking approach to predict protein-ligand interactions.

- **Rowan:** Quantum chemistry workflow library for chemical property calculations.

- **Adaptyv Bio:** Cloud-integrated protein optimization experimental platform.

- **Tamarind Bio:** Cloud platform integrating AlphaFold, Boltz, RFdiffusion, and ProteinMPNN for protein structure prediction and design.

- **Molecular Dynamics:** State-of-the-art simulation support with OpenMM and MDAnalysis.

- **Glycoengineering:** Specialized workflows for carbohydrate modifications in proteins.

This skill group supports hypothesis generation, structural refinement, and experimental planning in protein science.

For further information, detailed API references, and examples, see [Protein Engineering & Structural Biology](#8.3).

---

## [8.4] Lab Hardware CAD & Physical Science Tools

This skill cluster equips scientific agents with parametric design tools, numerical computing environments, and symbolic mathematics suited for laboratory hardware development and physical sciences.

Core capabilities:

- **Lab Hardware CAD:** Parametric design using Python and build123d 0.11.1, producing fabrication-ready STEP, STL, and DXF files. Supports microfluidics molds, optomechanics parts, labware adapters, and behavior rig components. Emphasizes precision mating to standards like ANSI/SLAS and optical breadboard grids, plus rigorous pre-fabrication validation [skills/lab-hardware-cad/SKILL.md](), [skills/lab-hardware-cad/references/fabrication-limits.md](), [skills/lab-hardware-cad/references/validation.md]().

- **MATLAB/Octave:** Numerical matrix operations, ordinary differential equations (ODE) solvers (e.g., `ode45`), and data analysis workflows [scientific-skills/matlab/SKILL.md:10-210]().

- **Symbolic Mathematics:** Algebraic manipulation and calculus with `SymPy`.

- **Network Analysis:** Graph modeling and algorithms via NetworkX.

- **Uncertainty and Units:** Tracking physical units and propagating measurement uncertainties using `pint` and Guide to the Expression of Uncertainty in Measurement (GUM) methods.

- **Open Notebook:** A self-hosted research environment providing REST API access to scientific documents and code, enabling reproducible and automated workflows [scientific-skills/open-notebook/SKILL.md:1-216]().

Together, these tools integrate mechanical design, numerical methods, and lab automation into AI-driven scientific workflows.

For exhaustive workflows, validation protocols, and API details, see [Lab Hardware CAD & Physical Science Tools](#8.4).

---

## [8.5] Bioinformatics Workflow & Surveillance Tools

Bioinformatics execution and pathogen surveillance skills include:

- **Nextflow Workflow Management:** Containerized nf-core pipelines, configuration profiles, and HPC cluster integrations (Slurm, LSF).

- **Pacsomatic:** Somatic variant calling pipelines leveraging Nextflow and cluster schedulers.

- **Pathogen Variant Surveillance:** Lineage tracking for SARS-CoV-2, H5N1, and influenza using the GenSpectrum LAPIS API.

- **Ontology Term Resolution:** Access to EBI OLS4 for standard biomedical ontologies (UBERON, CL, MONDO, HPO, EFO).

- **Genomic Coordinates:** Tools for coordinate system conversions and variant normalization.

These skills automate complex sequencing and surveillance data analysis to support genomic epidemiology and clinical bioinformatics.

For full technical descriptions and usage, see [Bioinformatics Workflow & Surveillance Tools](#8.5).

---

## Domain to Code Mapping Diagrams

### Geospatial, Protein Engineering & Numerical Computing Skill Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["User: 'Classify land cover from Sentinel-2 imagery'"]
        NL2["User: 'Predict protein mutation effects'"]
        NL3["User: 'Solve nonlinear ODE system'"]
    end

    subgraph "Agent Skill Space"
        direction TB
        S1["geomaster skill"]
        S2["protein-engineering skill"]
        S3["matlab skill"]
    end

    subgraph "Code Entity Space"
        CE1["rasterio.open()"]
        CE2["geopandas.read_file()"]
        CE3["earthengine-api: ee.ImageCollection"]
        CE4["esm.models.ESM3"]
        CE5["diffdock.inference"]
        CE6["ode45() (MATLAB/Octave)"]
        CE7["matlab.readmatrix()"]
    end

    NL1 --> S1
    NL2 --> S2
    NL3 --> S3

    S1 --> CE1
    S1 --> CE2
    S1 --> CE3

    S2 --> CE4
    S2 --> CE5

    S3 --> CE6
    S3 --> CE7
```

**Sources:**  
[scientific-skills/geomaster/SKILL.md:10-85](),  
[scientific-skills/matlab/SKILL.md:10-220](),  
[scientific-skills/protein-engineering/SKILL.md:5-60]().

---

### Lab Hardware CAD Detailed Workflow Mapping

```mermaid
graph LR
    UserRequest["User Request: 'Design microfluidic chip for cell assay'"]
    GenScript["scripts/gen.py"]
    CheckScript["scripts/check.py"]
    SnapshotScript["scripts/snapshot.py"]
    ModelFile["<part>_model.py"]
    StandardsDB["assets/standards.json"]
    Build123d["build123d (CAD kernel)"]

    UserRequest --> GenScript
    GenScript --> ModelFile
    ModelFile -- build() --> Build123d
    GenScript --> CheckScript
    GenScript --> SnapshotScript
    CheckScript --> StandardsDB
    SnapshotScript --> Build123d
```

This workflow shows how a user request triggers parametric model building via `gen.py` which calls the `build()` function in a model Python file. The 3D CAD kernel `build123d` produces STEP and STL files. The geometry is checked against interface dimensions sourced from a standards database during verification (`check.py`), and snapshots are produced for visual inspection (`snapshot.py`) before fabrication.

**Sources:**  
[skills/lab-hardware-cad/scripts/gen.py:1-168](),  
[skills/lab-hardware-cad/scripts/check.py:1-250](),  
[skills/lab-hardware-cad/SKILL.md:1-230](),  
[skills/lab-hardware-cad/references/fabrication-limits.md:1-100](),  
[skills/lab-hardware-cad/references/validation.md:1-132]().

---

This overview organizes the remaining domain-specific skills covered in this repository into coherent sets, cross-linking to child pages that deliver thorough technical details, code references, and usage examples.

For deeper exploration and exact API documentation of each domain, please follow the corresponding child pages linked at the start of this article.

---

