<!-- source: DeepWiki mcp.deepwiki.com · repo MontrealCorpusTools/Montreal-Forced-Aligner · page 4 Core Processing Systems · fetched 2026-12-09 -->

# Core Processing Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [montreal_forced_aligner/acoustic_modeling/lda.py](montreal_forced_aligner/acoustic_modeling/lda.py)
- [montreal_forced_aligner/acoustic_modeling/monophone.py](montreal_forced_aligner/acoustic_modeling/monophone.py)
- [montreal_forced_aligner/acoustic_modeling/sat.py](montreal_forced_aligner/acoustic_modeling/sat.py)
- [montreal_forced_aligner/acoustic_modeling/triphone.py](montreal_forced_aligner/acoustic_modeling/triphone.py)
- [montreal_forced_aligner/corpus/features.py](montreal_forced_aligner/corpus/features.py)
- [montreal_forced_aligner/corpus/ivector_corpus.py](montreal_forced_aligner/corpus/ivector_corpus.py)
- [montreal_forced_aligner/diarization/multiprocessing.py](montreal_forced_aligner/diarization/multiprocessing.py)
- [montreal_forced_aligner/diarization/speaker_diarizer.py](montreal_forced_aligner/diarization/speaker_diarizer.py)
- [montreal_forced_aligner/transcription/multiprocessing.py](montreal_forced_aligner/transcription/multiprocessing.py)

</details>



The core processing systems in Montreal Forced Aligner (MFA) handle the computational workflows that transform raw audio and text inputs into trained models, alignments, and other linguistic outputs. These systems implement the machine learning algorithms, signal processing pipelines, and statistical modeling techniques that form the foundation of MFA's speech processing capabilities.

This document covers the internal processing architectures and algorithmic components. For user-facing workflows and command-line operations, see [User Guide](#3). For data formats and I/O handling, see [Data Formats and I/O](#5).

## System Architecture Overview

The core processing systems are organized into several interconnected pipelines, each responsible for different aspects of speech processing and model training.

### Core Processing Pipeline Architecture

```mermaid
graph TB
    subgraph "Audio Processing"
        AudioInput["Raw Audio Files"]
        FeatureExtraction["FeatureConfigMixin<br/>MfccFunction<br/>ComputeVadFunction"]
        FeatureStorage["Feature Archives<br/>MFCC + Pitch + VAD"]
    end
    
    subgraph "Text Processing"
        TextInput["Text Transcriptions"]
        Normalization["Text Normalization"]
        Dictionaries["Dictionary Processing"]
    end
    
    subgraph "Acoustic Modeling"
        MonoTraining["MonophoneTrainer<br/>MonoAlignEqualFunction"]
        TriTraining["TriphoneTrainer<br/>TreeStatsFunction"]
        LdaTraining["LdaTrainer<br/>LdaAccStatsFunction"]
        SatTraining["SatTrainer<br/>AccStatsTwoFeatsFunction"]
    end
    
    subgraph "Speaker Processing"
        IvectorExtraction["ExtractIvectorsFunction<br/>IvectorCorpusMixin"]
        PldaTraining["PLDA Training<br/>compute_plda()"]
        SpeakerDiarization["SpeakerDiarizer<br/>cluster_matrix()"]
    end
    
    subgraph "Alignment & Transcription" 
        GraphCompilation["DecodeGraphCompiler<br/>CreateHclgFunction"]
        Decoding["GmmDecoder<br/>DecodeFunction"]
        Alignment["AlignmentEngine"]
    end
    
    AudioInput --> FeatureExtraction
    FeatureExtraction --> FeatureStorage
    TextInput --> Normalization
    Normalization --> Dictionaries
    
    FeatureStorage --> MonoTraining
    Dictionaries --> MonoTraining
    MonoTraining --> TriTraining
    TriTraining --> LdaTraining
    LdaTraining --> SatTraining
    
    FeatureStorage --> IvectorExtraction
    IvectorExtraction --> PldaTraining
    PldaTraining --> SpeakerDiarization
    
    SatTraining --> GraphCompilation
    Dictionaries --> GraphCompilation
    GraphCompilation --> Decoding
    FeatureStorage --> Decoding
    Decoding --> Alignment
```

Sources: [montreal_forced_aligner/corpus/features.py:1-1414](), [montreal_forced_aligner/acoustic_modeling/monophone.py:1-458](), [montreal_forced_aligner/acoustic_modeling/triphone.py:1-458](), [montreal_forced_aligner/acoustic_modeling/lda.py:1-458](), [montreal_forced_aligner/acoustic_modeling/sat.py:1-373]()

## Feature Processing Pipeline

The feature processing pipeline transforms raw audio into mathematical representations suitable for acoustic modeling. This system is implemented through the `FeatureConfigMixin` hierarchy and associated multiprocessing functions.

### Feature Processing Components

```mermaid
graph LR
    subgraph "Audio Input"
        RawAudio["SoundFile.sound_file_path<br/>Segment(path, begin, end, channel)"]
    end
    
    subgraph "Core Feature Extraction"
        MfccComputer["MfccComputer<br/>mfcc_options"]
        PitchComputer["PitchComputer<br/>pitch_options"] 
        MfccFunction["MfccFunction._run()<br/>FeatureArchive"]
    end
    
    subgraph "Voice Activity Detection"
        VadComputer["VadComputer<br/>vad_options"]
        ComputeVadFunction["ComputeVadFunction._run()"]
        VadArchive["VAD Archives<br/>vad.ark"]
    end
    
    subgraph "Advanced Features"
        FmllrComputer["FmllrComputer<br/>CalcFmllrFunction"]
        IvectorExtractor["IvectorExtractor<br/>ExtractIvectorsFunction"]
        TransformArchive["Transform Archives<br/>trans.ark"]
        IvectorArchive["Ivector Archives<br/>ivectors.scp"]
    end
    
    subgraph "Final Features"
        FinalFeatureFunction["FinalFeatureFunction<br/>paste_feats()"]
        CompressedMatrix["CompressedMatrix<br/>feats.ark"]
    end
    
    RawAudio --> MfccFunction
    MfccComputer --> MfccFunction
    PitchComputer --> MfccFunction
    MfccFunction --> ComputeVadFunction
    VadComputer --> ComputeVadFunction
    ComputeVadFunction --> VadArchive
    
    MfccFunction --> FmllrComputer
    FmllrComputer --> TransformArchive
    MfccFunction --> IvectorExtractor
    IvectorExtractor --> IvectorArchive
    
    MfccFunction --> FinalFeatureFunction
    VadArchive --> FinalFeatureFunction
    TransformArchive --> FinalFeatureFunction
    FinalFeatureFunction --> CompressedMatrix
```

The feature extraction process follows this sequence:

1. **MFCC Generation**: `MfccFunction` processes audio segments using `MfccComputer` to generate mel-frequency cepstral coefficients
2. **Pitch Features**: Optional `PitchComputer` extracts fundamental frequency information  
3. **Voice Activity Detection**: `ComputeVadFunction` identifies speech regions using energy thresholds
4. **Speaker Adaptation**: `CalcFmllrFunction` computes feature-space maximum likelihood linear regression transforms
5. **Feature Combination**: `FinalFeatureFunction` concatenates MFCC, pitch, and applies transforms

Sources: [montreal_forced_aligner/corpus/features.py:162-376](), [montreal_forced_aligner/corpus/features.py:379-420](), [montreal_forced_aligner/corpus/features.py:422-549]()

## Acoustic Model Training Pipeline

The acoustic modeling system implements a progressive training pipeline, starting with simple monophone models and advancing through increasingly sophisticated triphone models with context dependency and speaker adaptation.

### Acoustic Training Progression

```mermaid
graph TD
    subgraph "MonophoneTrainer"
        MonoInit["gmm_init_mono()<br/>Initial Model Creation"]
        MonoAlign["MonoAlignEqualFunction<br/>gmm_align_equal()"]
        MonoStats["GmmStatsAccumulator<br/>mle_update()"]
    end
    
    subgraph "TriphoneTrainer"  
        TreeStats["TreeStatsFunction<br/>TreeStatsAccumulator"]
        TreeBuild["build_tree()<br/>automatically_obtain_questions()"]
        TriAlign["convert_alignments()<br/>ConvertAlignmentsFunction"]
    end
    
    subgraph "LdaTrainer"
        LdaStats["LdaAccStatsFunction<br/>LdaStatsAccumulator"] 
        LdaEst["lda.estimate()<br/>LdaEstimateOptions"]
        MlltStats["CalcLdaMlltFunction<br/>MlltStatsAccumulator"]
        MlltUpdate["mllt_accs.update()<br/>compose_transforms()"]
    end
    
    subgraph "SatTrainer"
        FmllrCalc["CalcFmllrFunction<br/>FmllrComputer"]
        TwoFeatsStats["AccStatsTwoFeatsFunction<br/>TwoFeatsStatsAccumulator"]
        AlignModel["create_align_model()<br/>Speaker Independent"]
    end
    
    MonoInit --> MonoAlign
    MonoAlign --> MonoStats
    MonoStats --> TreeStats
    
    TreeStats --> TreeBuild
    TreeBuild --> TriAlign
    
    TriAlign --> LdaStats
    LdaStats --> LdaEst
    LdaEst --> MlltStats
    MlltStats --> MlltUpdate
    
    MlltUpdate --> FmllrCalc
    FmllrCalc --> TwoFeatsStats
    TwoFeatsStats --> AlignModel
```

### Training Components and Responsibilities

| Component | Key Classes | Primary Functions |
|-----------|-------------|-------------------|
| **Monophone Training** | `MonophoneTrainer` | Equal alignment initialization, basic HMM training |
| **Triphone Training** | `TriphoneTrainer` | Context-dependent modeling, decision tree construction |
| **LDA+MLLT Training** | `LdaTrainer` | Linear discriminant analysis, maximum likelihood linear transform |
| **Speaker Adaptation** | `SatTrainer` | Feature-space speaker adaptation, dual-feature training |

Each trainer implements the `AcousticModelTrainingMixin` interface and provides:
- `_trainer_initialization()`: Setup and initial model creation
- `train_iteration()`: Single iteration of EM training  
- `acc_stats()`: Statistics accumulation across jobs
- `align_iteration()`: Forced alignment updates

Sources: [montreal_forced_aligner/acoustic_modeling/monophone.py:142-458](), [montreal_forced_aligner/acoustic_modeling/triphone.py:190-458](), [montreal_forced_aligner/acoustic_modeling/lda.py:183-458](), [montreal_forced_aligner/acoustic_modeling/sat.py:133-373]()

## Speaker Processing Pipeline

The speaker processing pipeline handles speaker identification, clustering, and diarization through iVector/xVector extraction and probabilistic linear discriminant analysis (PLDA).

### Speaker Processing Architecture

```mermaid
graph TB
    subgraph "Feature Extraction"
        Features["Feature Archives<br/>FeatureArchive"]
        IvectorExtraction["ExtractIvectorsFunction<br/>IvectorExtractor.extract()"]
        XvectorExtraction["SpeechbrainEmbeddingFunction<br/>EncoderClassifier"]
    end
    
    subgraph "Training Data Preparation"
        IvectorCollection["collect_utterance_ivectors()<br/>ivector_normalize_length()"]
        SpeakerIvectors["compute_speaker_ivectors()<br/>Speaker means"]
        PldaTraining["compute_plda()<br/>PldaEstimator"]
    end
    
    subgraph "Classification/Clustering"
        PldaClassification["PldaClassificationFunction<br/>PldaScorer.classify_speaker()"]
        SpeechbrainClassification["SpeechbrainClassificationFunction<br/>model.mods.classifier()"]
        ClusterMatrix["cluster_matrix()<br/>sklearn.cluster.*"]
    end
    
    subgraph "Evaluation & Results"
        GroundTruthMapping["map_speakers_to_ground_truth()"]
        EvaluationMetrics["evaluate_clustering()<br/>sklearn.metrics"]
        SpeakerAssignment["Speaker.id assignments"]
    end
    
    Features --> IvectorExtraction
    Features --> XvectorExtraction
    
    IvectorExtraction --> IvectorCollection
    IvectorCollection --> SpeakerIvectors
    SpeakerIvectors --> PldaTraining
    
    PldaTraining --> PldaClassification
    XvectorExtraction --> SpeechbrainClassification
    
    PldaClassification --> ClusterMatrix
    SpeechbrainClassification --> ClusterMatrix
    
    ClusterMatrix --> GroundTruthMapping
    GroundTruthMapping --> EvaluationMetrics
    ClusterMatrix --> SpeakerAssignment
```

### Speaker Processing Components

The `SpeakerDiarizer` class orchestrates the complete speaker processing workflow:

1. **Vector Extraction**: Choice between traditional iVectors (`ExtractIvectorsFunction`) or neural xVectors (`SpeechbrainEmbeddingFunction`)
2. **Statistical Modeling**: PLDA training via `compute_plda()` for probabilistic speaker modeling
3. **Classification/Clustering**: Either supervised classification (`PldaClassificationFunction`) or unsupervised clustering (`cluster_matrix()`)
4. **Evaluation**: Comprehensive metrics through `sklearn.metrics` integration

The system supports multiple clustering algorithms through the `ClusterType` enumeration:
- `HDBSCAN`: Hierarchical density-based clustering
- `AgglomerativeClustering`: Bottom-up hierarchical clustering  
- `DBSCAN`: Density-based spatial clustering
- `KMeans`: K-means clustering with optional PCA preprocessing

Sources: [montreal_forced_aligner/diarization/speaker_diarizer.py:86-1168](), [montreal_forced_aligner/diarization/multiprocessing.py:245-466](), [montreal_forced_aligner/corpus/ivector_corpus.py:53-454]()

## Processing Integration and Data Flow

The core processing systems integrate through shared data structures and coordinated workflows managed by the database layer and job scheduling system.

### Inter-System Data Flow

```mermaid
graph LR
    subgraph "Database Layer"
        UtteranceTable["Utterance<br/>.ivector, .xvector, .plda_vector"]
        SpeakerTable["Speaker<br/>.ivector, .plda_vector"]
        JobTable["Job<br/>.construct_feature_archive()"]
        PhoneTable["Phone<br/>.mapping_id, .phone_type"]
    end
    
    subgraph "Feature Storage"
        FeatureArchives["FeatureArchive<br/>feats.scp, feats.ark"]
        IvectorArchives["IvectorArchive<br/>ivectors.scp"]
        TransformArchives["MatrixArchive<br/>trans.scp"]
        AlignmentArchives["AlignmentArchive<br/>ali.ark"]
    end
    
    subgraph "Model Storage"
        AcousticModels["GMM Models<br/>final.mdl, final.alimdl"]
        TreeModels["Decision Trees<br/>tree"]
        PldaModels["PLDA Models<br/>plda, plda_adapted"]
        LdaModels["Transform Matrices<br/>lda.mat"]
    end
    
    subgraph "Multiprocessing Coordination"
        KaldiFunction["KaldiFunction.session()"]
        JobArguments["*Arguments dataclasses"]
        RunKaldiFunction["run_kaldi_function()"]
    end
    
    UtteranceTable --> FeatureArchives
    FeatureArchives --> JobArguments
    JobArguments --> KaldiFunction
    KaldiFunction --> AlignmentArchives
    AlignmentArchives --> AcousticModels
    
    IvectorArchives --> SpeakerTable
    SpeakerTable --> PldaModels
    AcousticModels --> TransformArchives
```

### Workflow Coordination

The `WorkflowType` enumeration defines processing stages:
- `corpus_loading`: Initial data ingestion and validation
- `acoustic_model_training`: HMM-GMM model training progression  
- `speaker_diarization`: Speaker identification and clustering
- `alignment`: Forced alignment generation
- `transcription`: Speech-to-text decoding

Each processing system implements the `MfaWorker` interface with:
- `setup()`: Initialize processing environment
- `_load_corpus()`: Database population from file system
- `initialize_jobs()`: Parallel processing job creation
- `cleanup()`: Resource deallocation and temporary file management

The `run_kaldi_function()` utility provides distributed processing coordination across the job-based architecture, handling:
- Argument distribution to worker processes
- Progress tracking via callbacks
- Exception propagation and error handling
- Database session management for threaded vs. multiprocess execution

Sources: [montreal_forced_aligner/abc.py:1-500](), [montreal_forced_aligner/utils.py:1-300](), [montreal_forced_aligner/data.py:1-200]()

---

