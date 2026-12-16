<!-- source: DeepWiki mcp.deepwiki.com · repo songshikang0111/awesome-REA-cases · page 4 Case Study Corpus · fetched 2026-11-16 -->

# Case Study Corpus

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cases/craft-anything-agent-study-rebuild-compare-report.md](cases/craft-anything-agent-study-rebuild-compare-report.md)
- [cases/en/craft-anything-agent-study-rebuild-compare-report.md](cases/en/craft-anything-agent-study-rebuild-compare-report.md)
- [cases/en/rea-video-shot-breakdown-rebuild-report.md](cases/en/rea-video-shot-breakdown-rebuild-report.md)
- [cases/rea-video-shot-breakdown-rebuild-report.md](cases/rea-video-shot-breakdown-rebuild-report.md)

</details>



This page provides a high-level overview of the `cases/` directory, which houses the core content of this repository. It describes the structure and volume of the case studies, the common elements found within each case document, and recurring themes in the reverse-engineering methodologies documented. For detailed information on each sub-topic, please refer to the linked child pages.

The `cases/` directory contains 4146 files, organized into bilingual pairs (e.g., `cases/<id>.md` and `cases/en/<id>.md`). These files are generated from the canonical `data/cases.json` file by the build pipeline [scripts/build.py]().

## Anatomy of a Case Document

Each case document in the `cases/` and `cases/en/` directories follows a consistent generated structure. This structure includes a category line, a stage indicator, a detailed description of the case, metadata presented as bullet points, a list of sources, and cross-language footer links for navigation. This standardized format ensures that information is presented uniformly across all case studies, facilitating easier consumption and comparison.

For details, see [Anatomy of a Case Document](#4.1).

Sources:
- [cases/rea-video-shot-breakdown-rebuild-report.md:1-68]()
- [cases/en/rea-video-shot-breakdown-rebuild-report.md:1-68]()

## REA Workflows and Tooling Patterns

The case studies frequently highlight common workflows and tooling patterns employed in AI-assisted reverse engineering (REA). These include the use of REA CLI/MCP (Machine Control Protocol) for orchestrating tasks, bridges to established reverse engineering tools like Ghidra and IDA Pro, and methodologies such as Reader-Builder isolation. The corpus also documents the application of compiler oracles and cleanroom rebuild techniques, which are crucial for verifying reverse-engineered artifacts.

For details, see [REA Workflows and Tooling Patterns](#4.2).

Sources:
- [cases/craft-anything-agent-study-rebuild-compare-report.md:7-11]()
- [cases/en/craft-anything-agent-study-rebuild-compare-report.md:7-11]()

## Multimodal and Prompt Reconstruction Cases

A significant portion of the case studies focuses on multimodal reverse engineering, particularly prompt reconstruction from video and image data. This includes series like Muse and Seedance, shot breakdowns, and exploded-view renders. These cases often involve complex processes to infer the original prompts or creative inputs used to generate the media, along with discussions on the caveats and verification challenges inherent in such reconstructions.

For details, see [Multimodal and Prompt Reconstruction Cases](#4.3).

### Diagram: Multimodal REA Workflow Overview

```mermaid
graph TD
    A["Input Media (Video/Image)"] --> B{{"Feature Extraction"}};
    B --> C["Visual Cues"];
    B --> D["Audio Cues"];
    B --> E["Metadata (if available)"];
    C --> F{"Prompt Inference Engine"};
    D --> F;
    E --> F;
    F --> G["Candidate Prompts"];
    G --> H{"Verification & Refinement"};
    H --> I["Reconstructed Prompt"];
    I --> J["Generated Output (for comparison)"];
    J --> K{"Comparison & Validation"};
    K --> H;
```
Sources:
- [cases/rea-video-shot-breakdown-rebuild-report.md:7-26]()
- [cases/en/rea-video-shot-breakdown-rebuild-report.md:7-26]()

## Legal, Ethical and Disputed Cases

The corpus also documents cases with legal, ethical, or disputed aspects. This includes instances involving cease-and-desist orders, allegations of intellectual property infringement, model refusals, and tests against policy boundaries. These cases provide valuable insights into the real-world implications and challenges of AI-assisted reverse engineering, highlighting the need for careful consideration of legal and ethical frameworks.

For details, see [Legal, Ethical and Disputed Cases](#4.4).

Sources:
- No specific file content provided for this section, but it is a defined child page.

---

