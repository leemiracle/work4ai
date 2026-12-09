<!-- source: DeepWiki mcp.deepwiki.com · repo MontrealCorpusTools/Montreal-Forced-Aligner · page 2 System Architecture · fetched 2026-12-09 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [montreal_forced_aligner/__init__.py](montreal_forced_aligner/__init__.py)
- [montreal_forced_aligner/abc.py](montreal_forced_aligner/abc.py)
- [montreal_forced_aligner/acoustic_modeling/trainer.py](montreal_forced_aligner/acoustic_modeling/trainer.py)
- [montreal_forced_aligner/alignment/base.py](montreal_forced_aligner/alignment/base.py)
- [montreal_forced_aligner/alignment/multiprocessing.py](montreal_forced_aligner/alignment/multiprocessing.py)
- [montreal_forced_aligner/command_line/train_acoustic_model.py](montreal_forced_aligner/command_line/train_acoustic_model.py)
- [montreal_forced_aligner/corpus/acoustic_corpus.py](montreal_forced_aligner/corpus/acoustic_corpus.py)
- [montreal_forced_aligner/corpus/base.py](montreal_forced_aligner/corpus/base.py)
- [montreal_forced_aligner/db.py](montreal_forced_aligner/db.py)
- [montreal_forced_aligner/models.py](montreal_forced_aligner/models.py)
- [tests/test_alignment_pretrained.py](tests/test_alignment_pretrained.py)

</details>



This document provides a comprehensive overview of the Montreal Forced Aligner (MFA) system architecture, focusing on the core components, data flow, and relationships between major subsystems. MFA is designed as a modular speech-text alignment system built on Kaldi functionality with a Python interface.

For information about specific processing workflows, see [Processing Pipeline](#2.3). For details about the database schema, see [Database Schema](#2.2). For component-specific implementation details, see [Core Components](#2.1).

## High-Level Architecture Overview

MFA follows a layered architecture pattern with clear separation between user interfaces, core processing logic, data persistence, and external dependencies.

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["Command Line Interface"]
        CONFIG["Configuration System"]
    end
    
    subgraph "Core Processing Layer"
        CORPUS["CorpusMixin"]
        ACOUSTIC["AcousticCorpusMixin"] 
        ALIGNER["CorpusAligner"]
        TRAINER["TrainableAligner"]
        MIXINS["Processing Mixins"]
    end
    
    subgraph "Model Management Layer"
        ACOUSTIC_MODEL["AcousticModel"]
        G2P_MODEL["G2PModel"]
        DICT_MODEL["DictionaryModel"]
        LM_MODEL["LanguageModel"]
    end
    
    subgraph "Data Persistence Layer"
        DATABASE["MfaSqlBase Schema"]
        FILESYSTEM["File System Storage"]
        TEMP_DIR["Temporary Directories"]
    end
    
    subgraph "Multiprocessing Layer"
        KALDI_FUNCS["KaldiFunction Classes"]
        MP_WORKERS["Multiprocessing Workers"]
        FEATURE_EXTRACT["Feature Extraction"]
    end
    
    subgraph "External Dependencies"
        KALDI["Kaldi Toolkit"]
        POSTGRES["PostgreSQL/SQLite"]
        KALPY["Kalpy Library"]
    end
    
    CLI --> CORPUS
    CLI --> ALIGNER
    CLI --> TRAINER
    
    CORPUS --> ACOUSTIC
    ACOUSTIC --> ALIGNER
    ALIGNER --> MIXINS
    
    ALIGNER --> ACOUSTIC_MODEL
    ALIGNER --> DICT_MODEL
    TRAINER --> ACOUSTIC_MODEL
    
    CORPUS --> DATABASE
    ALIGNER --> DATABASE
    TRAINER --> DATABASE
    
    MIXINS --> KALDI_FUNCS
    KALDI_FUNCS --> MP_WORKERS
    MP_WORKERS --> FEATURE_EXTRACT
    
    DATABASE --> POSTGRES
    KALDI_FUNCS --> KALDI
    FEATURE_EXTRACT --> KALPY
    
    ACOUSTIC_MODEL --> FILESYSTEM
    DICT_MODEL --> FILESYSTEM
    ALIGNER --> TEMP_DIR
```

**Sources:** [montreal_forced_aligner/__init__.py:1-38](), [montreal_forced_aligner/abc.py:1-700](), [montreal_forced_aligner/corpus/base.py:1-100]()

## Database-Centric Data Flow

The system centers around a comprehensive database schema that tracks all processing state and results.

```mermaid
graph LR
    subgraph "Input Processing"
        AUDIO_FILES["Audio Files"]
        TEXT_FILES["Text Files"]
        DICT_FILES["Dictionary Files"]
    end
    
    subgraph "Database Core"
        CORPUS_TBL["Corpus"]
        SPEAKER_TBL["Speaker"] 
        FILE_TBL["File"]
        UTTERANCE_TBL["Utterance"]
        WORD_TBL["Word"]
        PHONE_TBL["Phone"]
        INTERVALS["Interval Tables"]
    end
    
    subgraph "Processing Workers"
        PARSER["CorpusProcessWorker"]
        NORMALIZER["NormalizeTextFunction"]
        ALIGNER_FUNC["AlignFunction"]
        EXTRACTOR["AlignmentExtractionFunction"]
    end
    
    subgraph "Output Generation"
        TEXTGRIDS["TextGrid Files"]
        ALIGNMENTS["Alignment Results"]
        MODELS_OUT["Trained Models"]
    end
    
    AUDIO_FILES --> PARSER
    TEXT_FILES --> PARSER
    DICT_FILES --> PARSER
    
    PARSER --> CORPUS_TBL
    PARSER --> SPEAKER_TBL
    PARSER --> FILE_TBL
    PARSER --> UTTERANCE_TBL
    
    NORMALIZER --> WORD_TBL
    NORMALIZER --> PHONE_TBL
    
    ALIGNER_FUNC --> INTERVALS
    EXTRACTOR --> INTERVALS
    
    INTERVALS --> TEXTGRIDS
    INTERVALS --> ALIGNMENTS
    CORPUS_TBL --> MODELS_OUT
```

**Sources:** [montreal_forced_aligner/db.py:1-200](), [montreal_forced_aligner/corpus/multiprocessing.py:1-100](), [montreal_forced_aligner/alignment/multiprocessing.py:1-200]()

## Core Component Relationships

The system is built around several key mixin classes that provide specific functionality through composition.

```mermaid
graph TB
    subgraph "Abstract Base Classes"
        MFA_WORKER["MfaWorker"]
        DATABASE_MIXIN["DatabaseMixin"]
        TEMP_DIR_MIXIN["TemporaryDirectoryMixin"]
        MODEL_EXPORTER["ModelExporterMixin"]
    end
    
    subgraph "Core Mixins"
        CORPUS_MIXIN["CorpusMixin"]
        ACOUSTIC_MIXIN["AcousticCorpusMixin"]
        DICT_MIXIN["DictionaryMixin"]
        ALIGN_MIXIN["AlignMixin"]
        FEATURE_MIXIN["FeatureConfigMixin"]
    end
    
    subgraph "Concrete Workers"
        CORPUS_ALIGNER["CorpusAligner"]
        TRAINABLE_ALIGNER["TrainableAligner"]
        PRETRAINED_ALIGNER["PretrainedAligner"]
    end
    
    subgraph "Specialized Components"
        TRANSCRIBER["TranscriberMixin"]
        G2P_TRAINER["G2PTrainer"]
        LM_TRAINER["LanguageModelTrainer"]
    end
    
    MFA_WORKER --> CORPUS_MIXIN
    DATABASE_MIXIN --> CORPUS_MIXIN
    TEMP_DIR_MIXIN --> DATABASE_MIXIN
    
    CORPUS_MIXIN --> ACOUSTIC_MIXIN
    FEATURE_MIXIN --> ACOUSTIC_MIXIN
    
    ACOUSTIC_MIXIN --> CORPUS_ALIGNER
    DICT_MIXIN --> CORPUS_ALIGNER
    ALIGN_MIXIN --> CORPUS_ALIGNER
    
    CORPUS_ALIGNER --> PRETRAINED_ALIGNER
    CORPUS_ALIGNER --> TRAINABLE_ALIGNER
    MODEL_EXPORTER --> TRAINABLE_ALIGNER
    TRANSCRIBER --> TRAINABLE_ALIGNER
    
    CORPUS_ALIGNER --> TRANSCRIBER
    TRANSCRIBER --> G2P_TRAINER
    TRANSCRIBER --> LM_TRAINER
```

**Sources:** [montreal_forced_aligner/abc.py:439-500](), [montreal_forced_aligner/corpus/base.py:59-100](), [montreal_forced_aligner/alignment/base.py:95-108](), [montreal_forced_aligner/acoustic_modeling/trainer.py:117-150]()

## Multiprocessing and Job Distribution

MFA uses a sophisticated job distribution system to parallelize processing across multiple workers.

```mermaid
graph TB
    subgraph "Job Management"
        CORPUS_OBJ["Corpus Object"]
        JOB_TBL["Job Table"] 
        DICT2JOB["Dictionary2Job"]
        SPEAKER_ORDERING["SpeakerOrdering"]
    end
    
    subgraph "Processing Functions"
        KALDI_FUNC["KaldiFunction"]
        ALIGN_FUNC["AlignFunction"]
        FEATURE_FUNC["MfccFunction"]
        EXTRACT_FUNC["AlignmentExtractionFunction"]
        EXPORT_FUNC["ExportTextGridProcessWorker"]
    end
    
    subgraph "Arguments Classes"
        ALIGN_ARGS["AlignArguments"]
        FEATURE_ARGS["MfccArguments"]
        EXTRACT_ARGS["AlignmentExtractionArguments"]
        EXPORT_ARGS["ExportTextGridArguments"]
    end
    
    subgraph "Execution Framework"
        RUN_KALDI["run_kaldi_function"]
        MP_POOL["ThreadPool"]
        CALLBACK["Callback System"]
    end
    
    CORPUS_OBJ --> JOB_TBL
    JOB_TBL --> DICT2JOB
    JOB_TBL --> SPEAKER_ORDERING
    
    JOB_TBL --> ALIGN_ARGS
    JOB_TBL --> FEATURE_ARGS
    JOB_TBL --> EXTRACT_ARGS
    JOB_TBL --> EXPORT_ARGS
    
    ALIGN_ARGS --> ALIGN_FUNC
    FEATURE_ARGS --> FEATURE_FUNC
    EXTRACT_ARGS --> EXTRACT_FUNC
    EXPORT_ARGS --> EXPORT_FUNC
    
    KALDI_FUNC --> ALIGN_FUNC
    KALDI_FUNC --> FEATURE_FUNC
    KALDI_FUNC --> EXTRACT_FUNC
    
    RUN_KALDI --> MP_POOL
    MP_POOL --> CALLBACK
    CALLBACK --> KALDI_FUNC
```

**Sources:** [montreal_forced_aligner/alignment/multiprocessing.py:385-890](), [montreal_forced_aligner/abc.py:70-133](), [montreal_forced_aligner/utils.py:1-50](), [montreal_forced_aligner/db.py:180-194]()

## Model Management Architecture

The system provides a unified interface for managing different types of models used in speech processing.

```mermaid
graph TB
    subgraph "Model Base Classes"
        MFA_MODEL["MfaModel"]
        ARCHIVE["Archive"]
    end
    
    subgraph "Concrete Model Types"
        ACOUSTIC_MODEL["AcousticModel"]
        G2P_MODEL["G2PModel"] 
        DICT_MODEL["DictionaryModel"]
        LM_MODEL["LanguageModel"]
        IVECTOR_MODEL["IvectorExtractorModel"]
        TOKENIZER_MODEL["TokenizerModel"]
    end
    
    subgraph "Model Components"
        TRANSITION_MODEL["TransitionModel"]
        GMM_MODEL["AmDiagGmm"]
        LEXICON_COMPILER["LexiconCompiler"]
        MFCC_COMPUTER["MfccComputer"]
        PITCH_COMPUTER["PitchComputer"]
    end
    
    subgraph "Model Storage"
        MODEL_MANAGER["ModelManager"]
        MODEL_PATHS["Model File Paths"]
        META_JSON["meta.json"]
        PRETRAINED_REPO["Pretrained Repository"]
    end
    
    MFA_MODEL --> ARCHIVE
    ARCHIVE --> ACOUSTIC_MODEL
    ARCHIVE --> G2P_MODEL
    ARCHIVE --> DICT_MODEL
    ARCHIVE --> LM_MODEL
    ARCHIVE --> IVECTOR_MODEL
    ARCHIVE --> TOKENIZER_MODEL
    
    ACOUSTIC_MODEL --> TRANSITION_MODEL
    ACOUSTIC_MODEL --> GMM_MODEL
    ACOUSTIC_MODEL --> MFCC_COMPUTER
    ACOUSTIC_MODEL --> PITCH_COMPUTER
    
    DICT_MODEL --> LEXICON_COMPILER
    
    MODEL_MANAGER --> MODEL_PATHS
    MODEL_MANAGER --> PRETRAINED_REPO
    ARCHIVE --> META_JSON
```

**Sources:** [montreal_forced_aligner/models.py:97-360](), [montreal_forced_aligner/models.py:360-550](), [montreal_forced_aligner/abc.py:600-700]()

## Configuration and Workflow Management

MFA uses a workflow-based system to track processing state and support resumable operations.

```mermaid
graph LR
    subgraph "Configuration System"
        CONFIG_FILES["YAML Config Files"]
        CLI_ARGS["Command Line Arguments"]
        ENV_VARS["Environment Variables"]
        PROFILES["User Profiles"]
    end
    
    subgraph "Workflow Management"
        CORPUS_WORKFLOW["CorpusWorkflow"]
        WORKFLOW_TYPE["WorkflowType Enum"]
        CURRENT_FLAG["current: bool"]
        WORKING_DIR["working_directory"]
    end
    
    subgraph "Processing States"
        IMPORTED["imported: bool"]
        FEATURES_GEN["features_generated: bool"]
        ALIGN_DONE["alignment_done: bool"]
        TRANSCR_DONE["transcription_done: bool"]
        DIRTY_FLAG["dirty: bool"]
    end
    
    subgraph "Directory Structure"
        OUTPUT_DIR["output_directory"]
        SPLIT_DIR["split_directory"]
        LOG_DIR["log_directory"]
        TEMP_MODELS["temp_models"]
    end
    
    CONFIG_FILES --> WORKFLOW_TYPE
    CLI_ARGS --> WORKFLOW_TYPE
    ENV_VARS --> PROFILES
    
    WORKFLOW_TYPE --> CORPUS_WORKFLOW
    CURRENT_FLAG --> CORPUS_WORKFLOW
    WORKING_DIR --> CORPUS_WORKFLOW
    
    CORPUS_WORKFLOW --> IMPORTED
    CORPUS_WORKFLOW --> FEATURES_GEN
    CORPUS_WORKFLOW --> ALIGN_DONE
    CORPUS_WORKFLOW --> TRANSCR_DONE
    CORPUS_WORKFLOW --> DIRTY_FLAG
    
    WORKING_DIR --> OUTPUT_DIR
    OUTPUT_DIR --> SPLIT_DIR
    OUTPUT_DIR --> LOG_DIR
    OUTPUT_DIR --> TEMP_MODELS
```

**Sources:** [montreal_forced_aligner/db.py:800-850](), [montreal_forced_aligner/abc.py:327-373](), [montreal_forced_aligner/data.py:1-100](), [montreal_forced_aligner/config.py:1-100]()

## Key Database Tables and Relationships

The database schema captures the complete state of corpus processing and alignment results.

| Table | Purpose | Key Relationships |
|-------|---------|------------------|
| `Corpus` | Top-level corpus metadata | Links to `Job` table |
| `Speaker` | Speaker information | Links to `Dictionary`, `Utterance` |
| `File` | Audio/text file pairs | Links to `SoundFile`, `TextFile`, `Utterance` |
| `Utterance` | Individual speech segments | Links to `Speaker`, `File`, interval tables |
| `Word` | Dictionary words | Links to `Dictionary`, `Pronunciation`, `WordInterval` |
| `Phone` | Phone symbols | Links to `PhoneInterval` |
| `PhoneInterval` | Phone-level alignments | Links to `Phone`, `Utterance`, `CorpusWorkflow` |
| `WordInterval` | Word-level alignments | Links to `Word`, `Utterance`, `CorpusWorkflow` |
| `Job` | Processing job definitions | Links to `Corpus`, `Dictionary` via `Dictionary2Job` |
| `CorpusWorkflow` | Processing workflow state | Links to interval tables |

**Sources:** [montreal_forced_aligner/db.py:210-300](), [montreal_forced_aligner/db.py:632-750](), [montreal_forced_aligner/db.py:1200-1400]()

## Processing Pipeline Data Flow

The alignment process follows a structured pipeline with clear dependencies between stages.

```mermaid
graph TD
    subgraph "Input Validation"
        LOAD_CORPUS["load_corpus()"]
        VALIDATE_DICT["validate_dictionary()"]
        INSPECT_DB["inspect_database()"]
    end
    
    subgraph "Feature Processing"
        GENERATE_FEATURES["generate_features()"]
        CALC_CMVN["calculate_cmvn()"]
        NORMALIZE_TEXT["normalize_text()"]
    end
    
    subgraph "Alignment Pipeline"
        COMPILE_GRAPHS["compile_train_graphs()"]
        ALIGN_UTTS["align_utterances()"]
        CALC_FMLLR["calc_fmllr()"]
        COLLECT_ALIGN["collect_alignments()"]
    end
    
    subgraph "Output Generation"
        EXTRACT_ALIGN["extract_alignments()"]
        EXPORT_TEXTGRIDS["export_textgrids()"]
        EXPORT_MODELS["export_model()"]
    end
    
    LOAD_CORPUS --> VALIDATE_DICT
    VALIDATE_DICT --> INSPECT_DB
    INSPECT_DB --> GENERATE_FEATURES
    
    GENERATE_FEATURES --> CALC_CMVN
    CALC_CMVN --> NORMALIZE_TEXT
    NORMALIZE_TEXT --> COMPILE_GRAPHS
    
    COMPILE_GRAPHS --> ALIGN_UTTS
    ALIGN_UTTS --> CALC_FMLLR
    CALC_FMLLR --> COLLECT_ALIGN
    
    COLLECT_ALIGN --> EXTRACT_ALIGN
    EXTRACT_ALIGN --> EXPORT_TEXTGRIDS
    EXTRACT_ALIGN --> EXPORT_MODELS
```

**Sources:** [montreal_forced_aligner/alignment/base.py:344-410](), [montreal_forced_aligner/corpus/acoustic_corpus.py:500-700](), [montreal_forced_aligner/acoustic_modeling/trainer.py:500-600]()

---

