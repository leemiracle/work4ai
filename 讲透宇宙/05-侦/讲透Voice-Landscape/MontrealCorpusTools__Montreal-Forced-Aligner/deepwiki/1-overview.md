<!-- source: DeepWiki mcp.deepwiki.com · repo MontrealCorpusTools/Montreal-Forced-Aligner · page 1 Overview · fetched 2026-12-09 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/installation.rst](docs/source/installation.rst)
- [montreal_forced_aligner/__init__.py](montreal_forced_aligner/__init__.py)
- [montreal_forced_aligner/alignment/mixins.py](montreal_forced_aligner/alignment/mixins.py)

</details>



The Montreal Forced Aligner (MFA) is a command-line tool for performing forced alignment of speech datasets, enabling researchers to automatically generate time-aligned phonetic transcriptions from audio recordings and their corresponding text transcripts. MFA leverages the Kaldi automatic speech recognition toolkit to align speech audio with phonetic representations at the phone and word level, producing TextGrid files compatible with acoustic analysis software like Praat.

For installation procedures, see [Installation and Setup](#1.1). For basic usage examples, see [Quick Start Guide](#1.2). For detailed command reference, see [Command Line Interface](#3.1).

## Core Capabilities

MFA provides several primary workflows through its command-line interface:

| Capability | CLI Command | Purpose |
|------------|-------------|---------|
| **Speech-Text Alignment** | `mfa align` | Align pre-existing transcripts with audio to generate time-aligned annotations |
| **Acoustic Model Training** | `mfa train` | Train custom acoustic models from speech corpora |
| **Speech Transcription** | `mfa transcribe` | Generate transcripts from audio using acoustic and language models |
| **Corpus Validation** | `mfa validate` | Validate corpus structure and pronunciation coverage |
| **G2P Model Training** | `mfa train_g2p` | Train grapheme-to-phoneme models for pronunciation generation |
| **Speaker Diarization** | `mfa diarize` | Classify and cluster speakers in audio recordings |

**Sources:** [README.md:9-11](), [montreal_forced_aligner/__init__.py:1-37]()

## System Architecture

MFA follows a layered architecture with distinct separation between user interface, core processing, and data persistence layers:

```mermaid
graph TB
    subgraph "CLI_Layer" ["Command Line Interface Layer"]
        mfa_cli["mfa CLI Entry Point"]
        align_corpus_cli["align_corpus_cli"]
        train_acoustic_model_cli["train_acoustic_model_cli"]
        validate_corpus_cli["validate_corpus_cli"]
        transcribe_corpus_cli["transcribe_corpus_cli"]
        g2p_cli["g2p_cli"]
    end
    
    subgraph "Core_Processing" ["Core Processing Layer"]
        CorpusAligner["CorpusAligner"]
        TrainableAligner["TrainableAligner"] 
        Transcriber["Transcriber"]
        PyniniGenerator["PyniniGenerator"]
        AlignMixin["AlignMixin"]
        CorpusMixin["CorpusMixin"]
    end
    
    subgraph "Data_Models" ["Data Management Layer"]
        DatabaseMixin["DatabaseMixin"]
        MultispeakerDictionary["MultispeakerDictionary"]
        AcousticModel["AcousticModel"]
        G2PModel["G2PModel"]
        LanguageModel["LanguageModel"]
    end
    
    subgraph "External_Dependencies" ["External Dependencies"]
        kaldi_toolkit["Kaldi ASR Toolkit"]
        speechbrain_lib["SpeechBrain"]
        sqlalchemy_orm["SQLAlchemy ORM"]
        postgresql_db["PostgreSQL/SQLite"]
    end
    
    mfa_cli --> align_corpus_cli
    mfa_cli --> train_acoustic_model_cli
    mfa_cli --> validate_corpus_cli
    mfa_cli --> transcribe_corpus_cli
    mfa_cli --> g2p_cli
    
    align_corpus_cli --> CorpusAligner
    train_acoustic_model_cli --> TrainableAligner
    transcribe_corpus_cli --> Transcriber
    g2p_cli --> PyniniGenerator
    
    CorpusAligner --> AlignMixin
    TrainableAligner --> AlignMixin
    AlignMixin --> CorpusMixin
    CorpusMixin --> DatabaseMixin
    
    CorpusAligner --> MultispeakerDictionary
    CorpusAligner --> AcousticModel
    TrainableAligner --> G2PModel
    Transcriber --> LanguageModel
    
    DatabaseMixin --> sqlalchemy_orm
    sqlalchemy_orm --> postgresql_db
    AlignMixin --> kaldi_toolkit
    PyniniGenerator --> speechbrain_lib
```

**Sources:** [montreal_forced_aligner/__init__.py:4-17](), [montreal_forced_aligner/alignment/mixins.py:34-94]()

## Data Processing Pipeline

MFA processes speech data through a standardized pipeline that transforms raw audio and text inputs into time-aligned annotations:

```mermaid
graph LR
    subgraph "Input_Data" ["Input Data"]
        audio_files["Audio Files (.wav, .flac)"]
        text_transcripts["Text Transcripts (.lab, .txt)"]
        pronunciation_dict["Pronunciation Dictionary (.dict)"]
        pretrained_models["Pretrained Models"]
    end
    
    subgraph "Corpus_Processing" ["Corpus Processing"]
        CorpusMixin_load["CorpusMixin.load_corpus()"]
        multiprocessing_corpus["multiprocessing.corpus functions"]
        text_normalization["Text Normalization"]
        utterance_segmentation["Utterance Segmentation"]
    end
    
    subgraph "Feature_Extraction" ["Feature Extraction"]
        mfcc_generation["MFCC Generation"]
        vad_detection["Voice Activity Detection"]
        ivector_extraction["iVector Extraction"]
        fmllr_adaptation["fMLLR Speaker Adaptation"]
    end
    
    subgraph "Alignment_Engine" ["Alignment Engine"]
        CompileTrainGraphsFunction["CompileTrainGraphsFunction"]
        AlignFunction["AlignFunction"]
        PhoneConfidenceFunction["PhoneConfidenceFunction"]
    end
    
    subgraph "Output_Generation" ["Output Generation"]
        textgrid_export["TextGrid Export"]
        alignment_analysis["Alignment Analysis"]
        model_output["Trained Model Output"]
    end
    
    audio_files --> CorpusMixin_load
    text_transcripts --> CorpusMixin_load
    pronunciation_dict --> CorpusMixin_load
    
    CorpusMixin_load --> multiprocessing_corpus
    multiprocessing_corpus --> text_normalization
    text_normalization --> utterance_segmentation
    
    utterance_segmentation --> mfcc_generation
    mfcc_generation --> vad_detection
    vad_detection --> ivector_extraction
    ivector_extraction --> fmllr_adaptation
    
    fmllr_adaptation --> CompileTrainGraphsFunction
    CompileTrainGraphsFunction --> AlignFunction
    AlignFunction --> PhoneConfidenceFunction
    
    PhoneConfidenceFunction --> textgrid_export
    PhoneConfidenceFunction --> alignment_analysis
    PhoneConfidenceFunction --> model_output
```

**Sources:** [montreal_forced_aligner/alignment/mixins.py:107-134](), [montreal_forced_aligner/alignment/mixins.py:221-243](), [montreal_forced_aligner/alignment/mixins.py:263-329]()

## Core Component Architecture

The system's core processing components are organized around mixins that provide specialized functionality through composition:

```mermaid
graph TB
    subgraph "Mixin_Hierarchy" ["Mixin Class Hierarchy"]
        MfaWorker["MfaWorker (Base)"]
        DatabaseMixin["DatabaseMixin"]
        CorpusMixin["CorpusMixin"]
        DictionaryMixin["DictionaryMixin"]
        AcousticCorpusMixin["AcousticCorpusMixin"]
        AlignMixin["AlignMixin"]
        MultispeakerDictionaryMixin["MultispeakerDictionaryMixin"]
    end
    
    subgraph "Concrete_Classes" ["Main Processing Classes"]
        CorpusAligner["CorpusAligner"]
        TrainableAligner["TrainableAligner"]
        Transcriber["Transcriber"]
        CorpusValidator["CorpusValidator"]
        DictionaryValidator["DictionaryValidator"]
    end
    
    subgraph "Model_Classes" ["Model Management"]
        AcousticModel["AcousticModel"]
        G2PModel["G2PModel"]
        LanguageModel["LanguageModel"]
        IvectorExtractorModel["IvectorExtractorModel"]
        TokenizerModel["TokenizerModel"]
    end
    
    MfaWorker --> DatabaseMixin
    DatabaseMixin --> CorpusMixin
    CorpusMixin --> DictionaryMixin
    DictionaryMixin --> MultispeakerDictionaryMixin
    CorpusMixin --> AcousticCorpusMixin
    AcousticCorpusMixin --> AlignMixin
    
    AlignMixin --> CorpusAligner
    AlignMixin --> TrainableAligner
    CorpusMixin --> Transcriber
    CorpusMixin --> CorpusValidator
    DictionaryMixin --> DictionaryValidator
    
    CorpusAligner -.-> AcousticModel
    TrainableAligner -.-> G2PModel
    Transcriber -.-> LanguageModel
    CorpusAligner -.-> IvectorExtractorModel
    CorpusValidator -.-> TokenizerModel
```

**Sources:** [montreal_forced_aligner/alignment/mixins.py:34-360]()

## Database Schema and ORM Integration

MFA uses SQLAlchemy ORM for data persistence, with a relational schema that captures corpus structure and alignment results:

| Table | Purpose | Key Relationships |
|-------|---------|------------------|
| `Corpus` | Top-level corpus metadata | Contains `Speaker` and `File` records |
| `Speaker` | Speaker information and clustering | Links to `Utterance` records |
| `File` | Audio file metadata | Contains `Utterance` records |
| `Utterance` | Individual utterance segments | Contains `WordInterval` and `PhoneInterval` |
| `Word` | Lexical items and pronunciations | Links to `WordInterval` via `Pronunciation` |
| `Phone` | Phonetic segments | Links to `PhoneInterval` records |
| `WordInterval` | Time-aligned word boundaries | References `Word` and `Utterance` |
| `PhoneInterval` | Time-aligned phone boundaries | References `Phone` and `Utterance` |

The `DatabaseMixin` class provides the core database connectivity and session management, while specialized mixins like `CorpusMixin` and `AlignMixin` provide domain-specific database operations.

**Sources:** [montreal_forced_aligner/alignment/mixins.py:22-25]()

## External Integration Points

MFA integrates with several external systems to provide its core functionality:

- **Kaldi ASR Toolkit**: Provides acoustic modeling, feature extraction, and alignment algorithms through command-line utilities
- **SpeechBrain**: Used for advanced neural network-based speech processing features
- **Pynini/OpenFst**: Finite state transducer library for G2P model training and pronunciation generation
- **PostgreSQL/SQLite**: Database backends for corpus and alignment data storage
- **Praat TextGrid Format**: Standard output format for time-aligned annotations

The system's modular design allows for easy extension and integration with additional speech processing tools while maintaining a consistent command-line interface.

**Sources:** [docs/source/installation.rst:10-17](), [docs/source/installation.rst:40-49](), [docs/source/installation.rst:147-152]()

---

