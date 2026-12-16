<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/google-research · page 4 Translation Quality Evaluation · fetched 2026-11-24 -->

# Translation Quality Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [anthea/README.md](anthea/README.md)
- [anthea/anthea-eval.css](anthea/anthea-eval.css)
- [anthea/anthea-eval.js](anthea/anthea-eval.js)
- [anthea/anthea-help.html](anthea/anthea-help.html)
- [anthea/anthea-lite.html](anthea/anthea-lite.html)
- [anthea/anthea-manager.css](anthea/anthea-manager.css)
- [anthea/anthea-manager.js](anthea/anthea-manager.js)
- [anthea/anthea-staging-lite.html](anthea/anthea-staging-lite.html)
- [anthea/anthea.html](anthea/anthea.html)
- [anthea/template-base.js](anthea/template-base.js)
- [anthea/template-mqm-cd.js](anthea/template-mqm-cd.js)
- [anthea/template-mqm-monolingual.js](anthea/template-mqm-monolingual.js)
- [anthea/template-mqm-quality-score.js](anthea/template-mqm-quality-score.js)
- [anthea/template-mqm-source-media.js](anthea/template-mqm-source-media.js)
- [anthea/template-mqm-sxs.js](anthea/template-mqm-sxs.js)
- [anthea/template-mqm-target-first.js](anthea/template-mqm-target-first.js)
- [anthea/template-mqm-webpage.js](anthea/template-mqm-webpage.js)
- [anthea/template-mqm.js](anthea/template-mqm.js)
- [anthea/test-document-as-segment.js](anthea/test-document-as-segment.js)
- [anthea/test-hotw-pretend.js](anthea/test-hotw-pretend.js)
- [anthea/test-load-prior.js](anthea/test-load-prior.js)
- [anthea/test-missing-target-segment.js](anthea/test-missing-target-segment.js)
- [anthea/test-mqm-ja.js](anthea/test-mqm-ja.js)
- [anthea/test-mqm-monolingual.js](anthea/test-mqm-monolingual.js)
- [anthea/test-mqm-quality-score.js](anthea/test-mqm-quality-score.js)
- [anthea/test-mqm-sxs.js](anthea/test-mqm-sxs.js)
- [anthea/test-mqm-tgt1st.js](anthea/test-mqm-tgt1st.js)
- [anthea/test-mqm.js](anthea/test-mqm.js)
- [anthea/test-paragraph.js](anthea/test-paragraph.js)
- [marot/README.md](marot/README.md)
- [marot/marot-histogram.js](marot/marot-histogram.js)
- [marot/marot-lite.html](marot/marot-lite.html)
- [marot/marot-sigtests.js](marot/marot-sigtests.js)
- [marot/marot-utils-test.html](marot/marot-utils-test.html)
- [marot/marot-utils.js](marot/marot-utils.js)
- [marot/marot.css](marot/marot.css)
- [marot/marot.html](marot/marot.html)
- [marot/marot.js](marot/marot.js)
- [mqm_viewer/README.md](mqm_viewer/README.md)

</details>



This page provides an overview of the translation quality evaluation ecosystem in the `google-research` repository. The system is designed for high-precision human evaluation using the Multidimensional Quality Metrics (MQM) framework and sophisticated automated analysis of the resulting data.

## System Overview

The evaluation pipeline bridges the gap between raw translation outputs and actionable quality insights. It consists of two primary web-based tools that work in tandem:

1.  **Anthea**: A client-side annotation interface where human raters identify and categorize translation errors (e.g., mistranslations, grammatical issues) within specific text spans.
2.  **Marot**: An interactive analysis and visualization dashboard (formerly `mqm_viewer`) that processes annotation files to compute weighted MQM scores, perform significance testing, and visualize error distributions.

### Evaluation Workflow

The following diagram illustrates how translation data moves from the initial project definition through human annotation to final statistical analysis.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        TSV["Project TSV File"]
        JSON_IN["JSON Parameters"]
    end

    subgraph "Code Entity Space: Anthea (Annotation)"
        ADS["AntheaDocSys"]
        AE["AntheaEval"]
        AM["AntheaManager"]
        AC["AntheaCursor"]
    end

    subgraph "Code Entity Space: Marot (Analysis)"
        M["Marot Class"]
        MS["MarotSigtestsMetricData"]
        MH["MarotHistogram"]
    end

    TSV --> ADS
    JSON_IN --> ADS
    ADS -- "srcSegments/tgtSegments" --> AE
    AM -- "manages" --> AE
    AC -- "navigation" --> AE
    AE -- "annotations/metadata" --> M
    M -- "p-values" --> MS
    M -- "visuals" --> MH
```

Sources:
- [anthea/anthea-eval.js:105-119]()
- [anthea/anthea-manager.js:25-49]()
- [marot/marot.js:140-185]()
- [mqm_viewer/README.md:1-10]()

## Anthea Evaluation Interface

Anthea is a flexible, template-driven tool for human translation quality assessment. It supports various evaluation modes, including side-by-side comparison, target-only (monolingual) review, and web-page context evaluation.

### Core Data Structures
The system represents translation data using the `AntheaDocSys` class, which parses TSV files containing source segments, target segments, document names, and system identifiers [anthea/anthea-eval.js:105-152](). Navigation is handled by `AntheaCursor`, which tracks the rater's progress across document segments and "sub-paragraphs" (aligned units of text) [anthea/anthea-eval.js:796-810]().

### Annotation Features
*   **Span Selection**: Raters select specific word spans in the source or target text to anchor an error.
*   **MQM Hierarchy**: Errors are categorized by severity (Major, Minor) and type (Accuracy, Fluency, Style, etc.) based on configurable templates like `template-mqm.js` [anthea/template-mqm.js:20-39]().
*   **Quality Control**: Supports "Hands-on-the-Wheel" (HOTW) test items—deliberate errors injected into the task to monitor rater attentiveness [marot/marot.js:161-166]().

For detailed documentation on the annotation client, see **[Anthea Evaluation Interface](#4.1)**.

Sources:
- [anthea/anthea-eval.js:105-258]()
- [anthea/template-mqm.js:20-137]()
- [anthea/anthea-help.html:22-39]()

## Marot Analysis and Visualization

Marot is the analysis engine used to interpret the results generated by Anthea or automated metrics like BLEURT. It transforms raw error annotations into standardized quality scores.

### Scoring Logic
MQM scores are calculated using a weighted sum of errors. The `mqmDefaultWeights` array defines standard penalties, such as 5.0 for "Major" errors and 1.0 for "Minor" errors [marot/marot.js:35-71](). These scores can be "sliced" into dimensions like **Accuracy** and **Fluency** using regex patterns defined in `mqmDefaultSlices` [marot/marot.js:83-96]().

### Statistical and Visual Tools
*   **Significance Testing**: The `MarotSigtestsMetricData` class facilitates pairwise significance tests between systems or raters, producing p-value matrices to determine if quality differences are statistically meaningful [marot/marot.js:102-135]().
*   **Filtering**: Marot includes a powerful filtering engine that allows users to isolate data by system, rater, or specific error categories using JavaScript expressions [marot/marot.js:190-191]().
*   **Histograms**: Visualizes score distributions to identify outliers or common quality trends across a dataset.

For details on data analysis and visualization, see **[Marot Analysis and Visualization](#4.2)**.

Sources:
- [marot/marot.js:35-135]()
- [marot/README.md:27-33]()
- [marot/marot-histogram.js:33-60]()

## System Component Mapping

The following diagram maps high-level evaluation concepts to the specific code entities that implement them within the `anthea/` and `marot/` directories.

```mermaid
classDiagram
    class HumanAnnotation {
        <<Interface>>
        AntheaEval
        AntheaCursor
    }
    class DataRepresentation {
        <<DataStructure>>
        AntheaDocSys
        AntheaError
    }
    class QualityAnalysis {
        <<Logic>>
        Marot
        MarotSigtestsMetricData
        MarotUtils
    }

    AntheaEval ..> AntheaDocSys : uses parsed segments
    AntheaEval ..> AntheaError : creates annotations
    Marot ..> AntheaError : weights metadata.severity
    Marot ..> MarotSigtestsMetricData : computes p-values
    MarotUtils ..> AntheaEval : provides subpara splitting
```

Sources:
- [anthea/anthea-eval.js:105-119]()
- [marot/marot.js:102-140]()
- [marot/marot-utils.js:19-40]()

---

