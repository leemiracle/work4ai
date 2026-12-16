<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA-NeMo/Speech · page 9 Tools and Utilities · fetched 2026-11-19 -->

# Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nemo/collections/asr/parts/utils/wfst_utils.py](nemo/collections/asr/parts/utils/wfst_utils.py)

</details>



The NeMo Speech collection includes several standalone tools and utilities designed to facilitate data exploration, dataset preparation, and post-processing. These tools bridge the gap between raw audio data and the structured formats required for training and evaluating state-of-the-art speech models.

### System Overview: Tools to Code Mapping

The following diagram maps high-level tool functionalities to their primary entry points and core utility modules within the `tools/` directory, bridging natural language capability descriptions to explicit codebase entities.

**Tool Entry Points and Utilities**
```mermaid
graph TD
    subgraph "Data Exploration"
        SDE["SpeechDataExplorer"] --> SDE_APP["tools/speech_data_explorer/data_explorer.py"]
        SDE_APP --> SDE_REQ["tools/speech_data_explorer/requirements.txt"]
    end

    subgraph "Alignment and Segmentation"
        NFA["NeMoForcedAligner"] --> NFA_ALIGN["tools/nemo_forced_aligner/align.py"]
        NFA_ALIGN --> NFA_DP["tools/nemo_forced_aligner/utils/data_prep.py"]
        NFA_ALIGN --> NFA_CTM["tools/nemo_forced_aligner/utils/make_ctm_files.py"]
        NFA_ALIGN --> NFA_ASS["tools/nemo_forced_aligner/utils/make_ass_files.py"]
        
        SEG["CTCSegmentation"] --> SEG_RUN["tools/ctc_segmentation/run_ctc_segmentation.py"]
    end

    subgraph "Simulation and Evaluation"
        SIM["DataSimulator"] --> SIM_CORE["tools/multispeaker_simulator.py"]
        EVAL["ASREvaluator"] --> EVAL_CORE["tools/asr_evaluator.py"]
    end

    SDE_APP --> MANIFEST[".json Manifest"]
    NFA_ALIGN --> MANIFEST
    SEG_RUN --> MANIFEST
```
Sources: [tools/speech_data_explorer/data_explorer.py:1-44](), [tools/nemo_forced_aligner/align.py:1-54](), [tools/nemo_forced_aligner/utils/data_prep.py:1-19]()

---

### 9.1 Speech Data Explorer
The **Speech Data Explorer (SDE)** is a Dash-based web application for interactive exploration of ASR and TTS datasets. It allows users to visualize global statistics (alphabet distribution, vocabulary, duration histograms) and perform deep-dive error analysis on individual utterances. It supports reading manifests and audio directly from S3-compatible storage, including NVIDIA AIStore (AIS) using `AISClient` [tools/speech_data_explorer/data_explorer.py:173-194]().

Key features include:
*   **Audio Inspection**: Integrated player with waveform and spectrogram views [tools/speech_data_explorer/README.md:9-9]().
*   **Error Analysis**: Automatic calculation of WER, CER, and Word Match Rate [tools/speech_data_explorer/README.md:10-10]().
*   **Sharded Data Support**: Efficiently handles sharded paths using `_OP_/_CL_` syntax for large-scale datasets [tools/speech_data_explorer/README.md:46-58]().
*   **Model Comparison**: Side-by-side comparison of two ASR models using word-level accuracy plots via the `-nc` flag [docs/source/tools/comparison_tool.rst:4-13]().

For details, see [Speech Data Explorer](#9.1).

Sources: [tools/speech_data_explorer/data_explorer.py:173-194](), [tools/speech_data_explorer/README.md:9-58](), [docs/source/tools/comparison_tool.rst:4-13]()

---

### 9.2 NeMo Forced Aligner
The **NeMo Forced Aligner (NFA)** is a tool for generating token-, word-, and segment-level timestamps for speech audio using CTC-based models. It utilizes `viterbi_decoding` to align transcripts with audio log-probs [tools/nemo_forced_aligner/align.py:42-46](). It is designed to handle long audio files (1+ hours) and supports 14+ languages.

NFA generates several output formats:
*   **CTM Files**: Standard Time-Marked conversation files for tokens, words, and segments, generated via `make_ctm_files` [tools/nemo_forced_aligner/utils/make_ctm_files.py:23-66]().
*   **ASS Subtitles**: Advanced Substation Alpha files for visual subtitle generation with word-level highlighting, configured via `ASSFileConfig` [tools/nemo_forced_aligner/utils/make_ass_files.py:121-132]().
*   **Enhanced Manifests**: Updated JSON manifests containing paths to the generated alignment files [tools/nemo_forced_aligner/align.py:56-60]().

For details, see [NeMo Forced Aligner](#9.2).

Sources: [tools/nemo_forced_aligner/align.py:42-60](), [tools/nemo_forced_aligner/utils/make_ctm_files.py:23-66](), [tools/nemo_forced_aligner/utils/make_ass_files.py:121-132]()

---

### 9.3 CTC Segmentation Tool
The **CTC Segmentation Tool** provides a pipeline for aligning long unsegmented audio with corresponding text transcripts. This is particularly useful for creating training datasets from audiobooks or long-form recordings. The tool utilizes CTC-based models to find the most likely alignment between the audio signal and the text, subsequently cutting the audio into smaller, manageable segments.

The pipeline includes helper scripts for data preparation (`prepare_data.py`), execution (`run_ctc_segmentation.py`), and validation (`verify_segments.py`).

For details, see [CTC Segmentation Tool](#9.3).

Sources: [tools/nemo_forced_aligner/README.md:11-23]()

---

### 9.4 Speech Data Simulator and Other Tools
This section covers various utility scripts for data augmentation, simulation, and rigorous evaluation.

*   **Multispeaker Data Simulator**: Tools like `multispeaker_simulator.py` allow for the creation of synthetic multispeaker datasets by mixing single-speaker audio with various Room Impulse Responses (RIRs) and background noise.
*   **ASR Evaluator**: The `asr_evaluator.py` tool provides detailed performance metrics (WER/CER) broken down by metadata slices (e.g., speaker ID, gender, or audio quality tags).
*   **RIR Corpus Generator**: Utilities for generating or formatting Room Impulse Response datasets for training robust far-field ASR models.

For details, see [Speech Data Simulator and Other Tools](#9.4).

Sources: [tools/speech_data_explorer/README.md:6-13]()

---

### Tooling Workflow Diagram
The following diagram illustrates how these tools typically interact during a model development lifecycle, linking conceptual stages to specific source execution targets.

**Speech Tooling Lifecycle**
```mermaid
flowchart LR
    Raw["RawAudioAndText"] --> CTCSeg["tools/ctc_segmentation/run_ctc_segmentation.py"]
    CTCSeg --> InitManifest["ProcessedJSONManifest"]
    InitManifest --> SDE["tools/speech_data_explorer/data_explorer.py"]
    SDE --> Sim["tools/multispeaker_simulator.py"]
    Sim --> Train["ModelTrainingLoop"]
    Train --> NFA["tools/nemo_forced_aligner/align.py"]
    NFA --> Eval["tools/asr_evaluator.py"]
```
Sources: [tools/nemo_forced_aligner/README.md:11-23](), [tools/speech_data_explorer/README.md:6-13]()

---

