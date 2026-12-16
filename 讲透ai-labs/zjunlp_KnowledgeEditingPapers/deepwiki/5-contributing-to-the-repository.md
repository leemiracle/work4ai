<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/KnowledgeEditingPapers · page 5 Contributing to the Repository · fetched 2026-11-19 -->

# Contributing to the Repository

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides guidelines for contributing to the Knowledge Editing Papers repository. The repository aims to maintain a comprehensive collection of papers, benchmarks, and tools related to knowledge editing for large language models (LLMs). Your contributions help keep this resource up-to-date with the latest advancements in the field.

For information about knowledge editing methods themselves, see [Knowledge Editing Methods](#2). For details about evaluation approaches, see [Benchmarks and Evaluation](#3).

## Repository Structure

The repository centers around the README.md file, which contains the organized paper list, benchmarks, and tools. Understanding its structure is essential for making effective contributions.

### Repository Organization

```mermaid
flowchart TD
    ROOT["Repository Root"] --> README["README.md: Main Paper List"]
    ROOT --> IMG["img/: Diagram Images"]
    ROOT --> GITIGNORE[".gitignore"]
    
    README --> NEWS["News Section: Lines 10-37"]
    README --> CONTENTS["Contents Section: Lines 41-65"]
    README --> WHY["Why Knowledge Editing: Lines 69-79"]
    README --> PAPERS["Papers Section: Lines 86-535"]
    README --> RESOURCES["Resources Section: Lines 578-606"]
    README --> CONTRIB["Contribution Section: Lines 650-660"]
    README --> CITATION["Citation Section: Lines 608-649"]
    
    PAPERS --> OVERVIEW["Overview Papers: Lines 90-115"]
    PAPERS --> METHODS["Method Papers: Lines 117-353"]
    PAPERS --> ANALYSIS["Analysis Papers: Lines 475-557"]
    
    METHODS --> PRESERVE["Preserve Parameters: Lines 119-218"]
    METHODS --> MODIFY["Modify Parameters: Lines 226-353"]
    METHODS --> RELATED["More Related Papers: Lines 354-473"]
    
    PRESERVE --> MEMORY["Memory-Based: Lines 120-184"]
    PRESERVE --> ADDPARAM["Additional Parameters: Lines 185-218"]
    
    MODIFY --> FINETUNE["Finetuning: Lines 227-241"]
    MODIFY --> METALRN["Meta-learning: Lines 245-260"]
    MODIFY --> LOCATEDIT["Locate and Edit: Lines 262-353"]
```

Sources: [README.md:1-660]()

## Contribution Workflow

The process for contributing to this repository follows the standard GitHub workflow:

```mermaid
flowchart LR
    A["1. Fork Repository"] --> B["2. Clone Locally"]
    B --> C["3. Create Branch"]
    C --> D["4. Edit README.md"]
    D --> E["5. Commit Changes"]
    E --> F["6. Push to Fork"]
    F --> G["7. Create Pull Request"]
    G --> H["8. Address Reviews"]
    H --> I["9. Merged by Maintainers"]
    
    D --> D1["Add Paper to Section"]
    D --> D2["Add Benchmark/Tool"]
    D --> D3["Update News Section"]
    D --> D4["Fix Errors"]
```

Sources: [README.md:656-660]()

## Paper Addition Guidelines

When adding a new paper, you need to determine the correct category, format the entry properly, and place it in the appropriate section of README.md.

### Paper Categorization System

```mermaid
flowchart TD
    KE["Knowledge Editing Papers"] --> OV["Overview: Surveys & Reviews"]
    KE --> ME["Methods: Technical Approaches"]
    KE --> AN["Analysis: Evaluations & Comparisons"]
    
    ME --> PP["Preserve Parameters"]
    ME --> MP["Modify Parameters"]
    ME --> MR["More Related Papers"]
    
    PP --> MB["Memory-Based"]
    PP --> AP["Additional Parameters"]
    PP --> CR["Change Representation"]
    
    MP --> FT["Finetuning"]
    MP --> ML["Meta-learning"]
    MP --> LE["Locate and Edit"]

    MB --> MB1["SERAC, MemPrompt, etc."]
    AP --> AP1["CaliNet, MELO, MEMoE, etc."]
    ML --> ML1["KnowledgeEditor, MEND, etc."]
    LE --> LE1["ROME, MEMIT, SAKE, etc."]
```

Sources: [README.md:42-61](), [README.md:119-353]()

### Paper Entry Format

Papers should be formatted according to the following templates:

For conference papers:
```
**Paper Title** (Conference Year) <br />
Author1, Author2, Author3.
[[paper](link-to-paper)] [[code](link-to-code-if-available)] [[page](project-page-if-available)] [[video](video-link-if-available)]
```

For papers without conference information:
```
**Paper Title** <br />
Author1, Author2, Author3.
[[paper](link-to-paper)] [[code](link-to-code-if-available)]
```

Sources: [README.md:122-124](), [README.md:245-251]()

### Example Paper Entries

Memory-based method paper:
```
**Memory-Based Model Editing at Scale** (ICML 2022) <br />
Eric Mitchell, Charles Lin, Antoine Bosselut, Christopher D. Manning, Chelsea Finn.
  [[paper](https://arxiv.org/abs/2206.06520)] [[code](https://github.com/eric-mitchell/serac)] [[demo](https://sites.google.com/view/serac-editing)]
```

Meta-learning method paper:
```
**Fast Model Editing at Scale**. (ICLR 2022) <br />
Eric Mitchell, Charles Lin, Antoine Bosselut, Chelsea Finn, Christopher D. Manning.
 [[paper](https://arxiv.org/abs/2110.11309)] [[code](https://github.com/eric-mitchell/mend)] [[page](https://sites.google.com/view/mend-editing)]
```

Sources: [README.md:122-124](), [README.md:249-251]()

## Adding Benchmarks and Tools

### Benchmarks

Benchmarks are added to the table in the Benchmarks and Tasks section:

```
| Edit Type | Benchmarks & Datasets |
| --------- | --------------------- |
| **Fact Knowledge** | [ZSRE](https://github.com/nicola-decao/KnowledgeEditor), [CounterFact](https://rome.baulab.info/) |
```

Add new benchmarks to the appropriate category based on the type of knowledge being edited (factual, multilingual, sentiment, etc.).

Sources: [README.md:580-596]()

### Tools

Tools are added to the Tools section with a brief description:

```
[EasyEdit](https://github.com/zjunlp/EasyEdit): An Easy-to-use Knowledge Editing Framework for Large Language Models.
```

Sources: [README.md:603-606]()

## Adding News Items

The News section at the top of README.md is regularly updated with announcements about papers, resources, and events:

1. Use the existing format with a date prefix
2. Place newer items at the top of the list
3. Keep descriptions concise but informative

Example format:
```
- **YYYY-MM-DD Our paper: "[Paper Title](paper_link)" has been accepted by Conference Name.**
```

Sources: [README.md:10-37]()

## Review and Recognition Process

After submitting a pull request:

1. Repository maintainers will review your submission
2. You may need to make revisions based on feedback
3. Once approved, your contribution will be merged
4. Your GitHub profile will be added to the contributors list

Contributors are visually recognized in the README.md file:

```
<a href="https://github.com/zjunlp/ModelEditingPapers/graphs/contributors">
  <img src="https://contrib.rocks/image?repo=zjunlp/ModelEditingPapers" />
</a>
```

Sources: [README.md:650-655]()

## Contribution Best Practices

1. **Check for duplicates**: Ensure the paper or resource is not already in the repository
2. **Follow existing format**: Maintain consistency with the current organization
3. **Provide complete information**: Include all relevant links and details
4. **Cross-category papers**: For papers that could fit multiple categories, choose the most relevant primary category
5. **Clear pull requests**: Describe your additions or changes with sufficient detail

Sources: [README.md:656-660]()

## Citation Guidelines

When adding significant papers, consider if they should also be added to the Citation section. The repository uses BibTeX format:

```bibtex
@article{author2023title,
  title={Paper Title},
  author={Author, First and Author, Second},
  journal={Journal or arXiv preprint},
  year={2023}
}
```

Sources: [README.md:607-649]()

## Common Contribution Types

| Contribution Type | Description | Where to Make Changes |
|-------------------|-------------|------------------------|
| New paper | Add recently published paper on knowledge editing | Appropriate method section in README.md |
| New benchmark | Add new dataset for evaluating knowledge editing | Benchmarks table in Resources section |
| New tool | Add new framework or implementation | Tools list in Resources section |
| News update | Add acceptance of papers at conferences | News section at top of README.md |
| Error correction | Fix broken links, typos, or other issues | Any affected section |
| Survey/analysis | Add analytical papers comparing methods | Analysis section |

Sources: [README.md:10-606]()

## Special Considerations

- When adding papers that span multiple categories (e.g., a paper that discusses both memory-based and meta-learning approaches), place it in the section that best represents its primary contribution
- For papers with significant impact or from the repository maintainers, consider adding an entry to both the paper list and the News section
- When adding papers to the Analysis section, ensure they focus on evaluating, comparing, or analyzing knowledge editing methods rather than proposing new ones

Sources: [README.md:475-557](), [README.md:10-37]()