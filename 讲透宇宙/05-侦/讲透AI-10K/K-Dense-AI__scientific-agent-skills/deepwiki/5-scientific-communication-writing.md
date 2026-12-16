<!-- source: DeepWiki mcp.deepwiki.com · repo K-Dense-AI/scientific-agent-skills · page 5 Scientific Communication & Writing · fetched 2026-11-19 -->

# Scientific Communication & Writing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/citation-management.png](docs/images/citation-management.png)
- [skills/citation-management/SKILL.md](skills/citation-management/SKILL.md)
- [skills/citation-management/references/citation_validation.md](skills/citation-management/references/citation_validation.md)
- [skills/citation-management/references/core_workflow.md](skills/citation-management/references/core_workflow.md)
- [skills/citation-management/references/example_workflows.md](skills/citation-management/references/example_workflows.md)
- [skills/citation-management/references/google_scholar_search.md](skills/citation-management/references/google_scholar_search.md)
- [skills/citation-management/references/script_reference.md](skills/citation-management/references/script_reference.md)
- [skills/scientific-visualization/SKILL.md](skills/scientific-visualization/SKILL.md)
- [skills/scientific-visualization/assets/color_palettes.py](skills/scientific-visualization/assets/color_palettes.py)
- [skills/scientific-visualization/assets/nature.mplstyle](skills/scientific-visualization/assets/nature.mplstyle)
- [skills/scientific-visualization/assets/presentation.mplstyle](skills/scientific-visualization/assets/presentation.mplstyle)
- [skills/scientific-visualization/assets/publication.mplstyle](skills/scientific-visualization/assets/publication.mplstyle)
- [skills/scientific-visualization/assets/publisher_profiles.json](skills/scientific-visualization/assets/publisher_profiles.json)
- [skills/scientific-visualization/references/color_palettes.md](skills/scientific-visualization/references/color_palettes.md)
- [skills/scientific-visualization/references/journal_requirements.md](skills/scientific-visualization/references/journal_requirements.md)
- [skills/scientific-visualization/references/matplotlib_examples.md](skills/scientific-visualization/references/matplotlib_examples.md)
- [skills/scientific-visualization/references/publication_guidelines.md](skills/scientific-visualization/references/publication_guidelines.md)
- [skills/scientific-visualization/references/sources.md](skills/scientific-visualization/references/sources.md)

</details>



The **Scientific Communication & Writing** suite provides a comprehensive set of skills for translating research data into professional, publication-ready outputs. This domain encompasses everything from high-level manuscript drafting and grant proposal writing to automated slide generation, reference management, and interactive data visualization.

---

### System Architecture Overview

The communication pipeline bridges raw research data and literature with standardized document formats such as PDF, LaTeX, PPTX, and HTML. Core writing skills interact with visualization tools, external research data, and reference management to produce coherent scientific products.

**Scientific Communication Workflow**
```mermaid
graph TD
    subgraph "Natural Language & Research Space"
        [user_prompt] --> [research-lookup]
        [research-lookup] --> [scientific-writing]
        [research-lookup] --> [research-grants]
        [pyzotero] --> [citation-management]
        [paperzilla] --> [paper-lookup]
    end

    subgraph "Visualization & Schematic Space"
        [scientific-writing] --> [scientific-schematics]
        [research-grants] --> [scientific-schematics]
        [scientific-schematics] --> [NanoBananaPro]
        [NanoBananaPro] --> [generate_schematic.py]
    end

    subgraph "Output & Presentation Space"
        [scientific-writing] --> [venue-templates]
        [scientific-schematics] --> [latex-posters]
        [scientific-schematics] --> [scientific-slides]
        [scientific-slides] --> [generate_slide_image.py]
        [latex-posters] --> [pdflatex]
    end

    style [research-lookup] stroke-dasharray: 5 5
```

This schematic maps the flow from the user prompt in natural language through research discovery (`research-lookup`) feeding into writing and grants subskills, which both interface with schematic figure generation. These visuals then integrate downstream into slides, posters, and final publishing templates.

Sources:  
- skills/scientific-writing/SKILL.md:14-18  
- skills/scientific-slides/SKILL.md:40-52  
- skills/latex-posters/SKILL.md:27-33  
- skills/paperzilla/SKILL.md:9-11  

---

### 5.1 Scientific Writing & Literature

This skill area addresses the rigorous creation and management of scientific documents, critical for effective research dissemination and grant applications.

- **Manuscript Construction**: Supports drafting scientific papers with structured IMRAD format (Introduction, Methods, Results, and Discussion) ensuring clarity and compliance with journal expectations [skills/scientific-writing/SKILL.md:130-138]().
  
- **Literature Discovery & Review**: Integrates systematic search techniques via tools like `paperzilla` and `paper-lookup` for comprehensive literature review essential to scientific writing [skills/paperzilla/SKILL.md:118-124]().
  
- **Citation Management**: Provides robust pipelines for managing references, including BibTeX generation, metadata extraction from PubMed, CrossRef, OpenAlex, and validation tools to guarantee citation quality and formatting consistency [skills/citation-management/SKILL.md:25-155]().

- **Grant Proposal Writing**: Specialized modules for grant construction following major agencies’ guidelines, including NSF, NIH, DOE, DARPA, and Taiwan's NSTC (CM03 form) [skills/research-grants/SKILL.md:70-126](). 

For detailed technical workflows and examples, see [Scientific Writing & Literature](#5.1).

Sources:  
- skills/scientific-writing/SKILL.md:130-138  
- skills/research-grants/SKILL.md:70-126  
- skills/paperzilla/SKILL.md:118-124  
- skills/citation-management/SKILL.md:25-155  

---

### 5.2 Visualization & Diagramming Skills

Visualization is essential in scientific communication, creating intuitive and publication-compliant figures that enhance comprehension.

- **Scientific Schematics**: The `scientific-schematics` skill leverages AI-assisted workflows to produce detailed graphical abstracts, flowcharts, biological pathways, and neural network architectures with iterative refinement to reach publication standards [skills/scientific-schematics/SKILL.md:14-22]().
  
- **Figure Production Standards**: Emphasizes principles such as data integrity (no data manipulation), proper uncertainty representation, and accessibility compliance (color vision deficiencies, contrast ratios) [skills/scientific-visualization/SKILL.md:14-56]().

- **Plotting Tools**: Supports Matplotlib, Seaborn, and Plotly, with styled templates aligned to publisher profiles (e.g., Nature, IEEE) and provides scripts for exporting figures with rigorous provenance metadata [skills/scientific-visualization/references/matplotlib_examples.md](), [skills/scientific-visualization/assets/nature.mplstyle]().

- **Graphical Abstract Mandate**: Every scientific paper should include at least one graphical abstract and 1–2 figures that summarize key results to comply with publishing conventions [skills/scientific-writing/SKILL.md:36-41]().

For detailed visualization protocols, see [Visualization & Diagramming Skills](#5.2).

Sources:  
- skills/scientific-schematics/SKILL.md:14-22  
- skills/scientific-visualization/SKILL.md:14-56  
- skills/scientific-visualization/references/matplotlib_examples.md  
- skills/scientific-visualization/assets/nature.mplstyle  
- skills/scientific-writing/SKILL.md:36-41  

---

### 5.3 Document Processing & Presentation Tools

The final step in scientific communication involves converting and packaging content into user-friendly and venue-compatible formats.

- **Presentation Automation**: The `scientific-slides` skill automates slide deck generation by creating individual slide images (`generate_slide_image.py`) which are then collated into polished PDFs or other slide formats [skills/scientific-slides/SKILL.md:44-52]().
  
- **Poster Preparation**: Offers LaTeX-class-based poster templates (e.g., beamerposter, tikzposter, baposter) with strict typography and layout rules to maintain readability at large viewing distances [skills/latex-posters/SKILL.md:39-48]().
  
- **Venue Templates**: Supports over 50 publication and conference templates (Nature, Science, IEEE, NeurIPS, ICML) ensuring compliance with formatting rules and submission requirements [skills/venue-templates/SKILL.md:66-112]().
  
- **Reference Management Integration**: Seamlessly integrates with PyZotero and `citation-management` for bibliography generation and insertion within documents.

- **Clinical Decision Support**: Supports specialized reporting workflows for clinical contexts, like patient-cohort analyses, employing GRADE evidence grading with ready LaTeX/PDF outputs [skills/clinical-decision-support/SKILL.md:14-19]().

For details on document processing pipelines and presentation assets, see [Document Processing & Presentation Tools](#5.3).

**Communication Tool & Code Entity Matrix**

| Output Type         | Primary Skill           | Key Code Entity / Template          |
|---------------------|------------------------|------------------------------------|
| Journal Paper       | `scientific-writing`     | `references/imrad_structure.md`    |
| Grant (NSTC)        | `research-grants`        | `CM03` Form / `nstc_guidelines.md` |
| Slide Deck          | `scientific-slides`      | `generate_slide_image.py`           |
| LaTeX Poster        | `latex-posters`          | `beamerposter` / `tikzposter`       |
| Clinical CDS        | `clinical-decision-support` | `GRADE` Evidence Grading            |
| Paper Search        | `paperzilla`             | `pz` CLI                          |

Sources:  
- skills/scientific-slides/SKILL.md:40-52,81-83  
- skills/latex-posters/SKILL.md:39-48,104-108,140-144  
- skills/research-grants/SKILL.md:121  
- skills/clinical-decision-support/SKILL.md:14-19,41-43  
- skills/venue-templates/SKILL.md:66-112  
- skills/paperzilla/SKILL.md:27-29  

---

This parent page serves as the high-level overview of scientific communication tools within the codebase. Each subsection is expanded into dedicated child pages that provide detailed workflows, usage examples, scripts, and best practices for communication and writing in the scientific context. For in-depth information, refer to the respective linked child pages:

- [Scientific Writing & Literature](#5.1)  
- [Visualization & Diagramming Skills](#5.2)  
- [Document Processing & Presentation Tools](#5.3)

---

