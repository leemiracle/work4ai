<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/PaddleSpeech · page 6 Speaker Verification & Audio Tasks · fetched 2026-11-25 -->

# Speaker Verification & Audio Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [audio/paddleaudio/datasets/hey_snips.py](audio/paddleaudio/datasets/hey_snips.py)
- [dataset/librispeech/librispeech.py](dataset/librispeech/librispeech.py)
- [dataset/voxceleb/README.md](dataset/voxceleb/README.md)
- [dataset/voxceleb/voxceleb1.py](dataset/voxceleb/voxceleb1.py)
- [dataset/voxceleb/voxceleb2.py](dataset/voxceleb/voxceleb2.py)
- [demos/audio_content_search/README.md](demos/audio_content_search/README.md)
- [demos/audio_content_search/README_cn.md](demos/audio_content_search/README_cn.md)
- [demos/audio_content_search/acs_clinet.py](demos/audio_content_search/acs_clinet.py)
- [demos/audio_content_search/conf/acs_application.yaml](demos/audio_content_search/conf/acs_application.yaml)
- [demos/audio_content_search/conf/words.txt](demos/audio_content_search/conf/words.txt)
- [demos/audio_content_search/conf/ws_conformer_application.yaml](demos/audio_content_search/conf/ws_conformer_application.yaml)
- [demos/audio_content_search/conf/ws_conformer_wenetspeech_application.yaml](demos/audio_content_search/conf/ws_conformer_wenetspeech_application.yaml)
- [demos/audio_content_search/run.sh](demos/audio_content_search/run.sh)
- [demos/custom_streaming_asr/setup_docker.sh](demos/custom_streaming_asr/setup_docker.sh)
- [demos/keyword_spotting/run.sh](demos/keyword_spotting/run.sh)
- [demos/speaker_verification/README.md](demos/speaker_verification/README.md)
- [demos/speaker_verification/README_cn.md](demos/speaker_verification/README_cn.md)
- [demos/speaker_verification/run.sh](demos/speaker_verification/run.sh)
- [demos/speech_server/asr_client.sh](demos/speech_server/asr_client.sh)
- [demos/speech_server/cls_client.sh](demos/speech_server/cls_client.sh)
- [demos/speech_server/server.sh](demos/speech_server/server.sh)
- [demos/speech_server/sid_client.sh](demos/speech_server/sid_client.sh)
- [demos/speech_server/text_client.sh](demos/speech_server/text_client.sh)
- [demos/speech_server/tts_client.sh](demos/speech_server/tts_client.sh)
- [demos/streaming_asr_server/local/punc_server.py](demos/streaming_asr_server/local/punc_server.py)
- [docs/source/cls/custom_dataset.md](docs/source/cls/custom_dataset.md)
- [docs/source/cls/quick_start.md](docs/source/cls/quick_start.md)
- [examples/ami/sd0/local/ami_prepare.py](examples/ami/sd0/local/ami_prepare.py)
- [examples/hey_snips/README.md](examples/hey_snips/README.md)
- [examples/hey_snips/kws0/README.md](examples/hey_snips/kws0/README.md)
- [examples/hey_snips/kws0/conf/mdtc.yaml](examples/hey_snips/kws0/conf/mdtc.yaml)
- [examples/hey_snips/kws0/local/plot.sh](examples/hey_snips/kws0/local/plot.sh)
- [examples/hey_snips/kws0/local/score.sh](examples/hey_snips/kws0/local/score.sh)
- [examples/hey_snips/kws0/local/train.sh](examples/hey_snips/kws0/local/train.sh)
- [examples/hey_snips/kws0/run.sh](examples/hey_snips/kws0/run.sh)
- [examples/voxceleb/README.md](examples/voxceleb/README.md)
- [examples/voxceleb/sv0/RESULT.md](examples/voxceleb/sv0/RESULT.md)
- [examples/voxceleb/sv0/conf/ecapa_tdnn.yaml](examples/voxceleb/sv0/conf/ecapa_tdnn.yaml)
- [examples/voxceleb/sv0/local/data.sh](examples/voxceleb/sv0/local/data.sh)
- [examples/voxceleb/sv0/local/data_prepare.py](examples/voxceleb/sv0/local/data_prepare.py)
- [examples/voxceleb/sv0/local/make_rirs_noise_csv_dataset_from_json.py](examples/voxceleb/sv0/local/make_rirs_noise_csv_dataset_from_json.py)
- [examples/voxceleb/sv0/local/make_vox_csv_dataset_from_json.py](examples/voxceleb/sv0/local/make_vox_csv_dataset_from_json.py)
- [examples/voxceleb/sv0/path.sh](examples/voxceleb/sv0/path.sh)
- [examples/voxceleb/sv0/run.sh](examples/voxceleb/sv0/run.sh)
- [paddlespeech/audio/datasets/esc50.py](paddlespeech/audio/datasets/esc50.py)
- [paddlespeech/cli/vector/infer.py](paddlespeech/cli/vector/infer.py)
- [paddlespeech/cls/__init__.py](paddlespeech/cls/__init__.py)
- [paddlespeech/cls/exps/panns/deploy/predict.py](paddlespeech/cls/exps/panns/deploy/predict.py)
- [paddlespeech/cls/exps/panns/export_model.py](paddlespeech/cls/exps/panns/export_model.py)
- [paddlespeech/cls/exps/panns/predict.py](paddlespeech/cls/exps/panns/predict.py)
- [paddlespeech/cls/exps/panns/train.py](paddlespeech/cls/exps/panns/train.py)
- [paddlespeech/cls/models/panns/panns.py](paddlespeech/cls/models/panns/panns.py)
- [paddlespeech/kws/__init__.py](paddlespeech/kws/__init__.py)
- [paddlespeech/kws/exps/mdtc/collate.py](paddlespeech/kws/exps/mdtc/collate.py)
- [paddlespeech/kws/exps/mdtc/compute_det.py](paddlespeech/kws/exps/mdtc/compute_det.py)
- [paddlespeech/kws/exps/mdtc/plot_det_curve.py](paddlespeech/kws/exps/mdtc/plot_det_curve.py)
- [paddlespeech/kws/exps/mdtc/score.py](paddlespeech/kws/exps/mdtc/score.py)
- [paddlespeech/kws/exps/mdtc/train.py](paddlespeech/kws/exps/mdtc/train.py)
- [paddlespeech/kws/models/__init__.py](paddlespeech/kws/models/__init__.py)
- [paddlespeech/kws/models/loss.py](paddlespeech/kws/models/loss.py)
- [paddlespeech/kws/models/mdtc.py](paddlespeech/kws/models/mdtc.py)
- [paddlespeech/s2t/decoders/recog_bin.py](paddlespeech/s2t/decoders/recog_bin.py)
- [paddlespeech/s2t/utils/cli_utils.py](paddlespeech/s2t/utils/cli_utils.py)
- [paddlespeech/server/engine/acs/python/acs_engine.py](paddlespeech/server/engine/acs/python/acs_engine.py)
- [paddlespeech/server/restful/acs_api.py](paddlespeech/server/restful/acs_api.py)
- [paddlespeech/utils/__init__.py](paddlespeech/utils/__init__.py)
- [paddlespeech/vector/__init__.py](paddlespeech/vector/__init__.py)
- [paddlespeech/vector/cluster/diarization.py](paddlespeech/vector/cluster/diarization.py)
- [paddlespeech/vector/cluster/plda.py](paddlespeech/vector/cluster/plda.py)
- [paddlespeech/vector/exps/ecapa_tdnn/extract_emb.py](paddlespeech/vector/exps/ecapa_tdnn/extract_emb.py)
- [paddlespeech/vector/exps/ecapa_tdnn/test.py](paddlespeech/vector/exps/ecapa_tdnn/test.py)
- [paddlespeech/vector/exps/ecapa_tdnn/train.py](paddlespeech/vector/exps/ecapa_tdnn/train.py)
- [paddlespeech/vector/io/augment.py](paddlespeech/vector/io/augment.py)
- [paddlespeech/vector/io/batch.py](paddlespeech/vector/io/batch.py)
- [paddlespeech/vector/io/dataset.py](paddlespeech/vector/io/dataset.py)
- [paddlespeech/vector/io/embedding_norm.py](paddlespeech/vector/io/embedding_norm.py)
- [paddlespeech/vector/models/ecapa_tdnn.py](paddlespeech/vector/models/ecapa_tdnn.py)
- [paddlespeech/vector/modules/loss.py](paddlespeech/vector/modules/loss.py)
- [paddlespeech/vector/modules/sid_model.py](paddlespeech/vector/modules/sid_model.py)
- [paddlespeech/vector/utils/time.py](paddlespeech/vector/utils/time.py)
- [paddlespeech/vector/utils/vector_utils.py](paddlespeech/vector/utils/vector_utils.py)
- [tests/unit/tts/test_pwg.py](tests/unit/tts/test_pwg.py)
- [utils/DER.py](utils/DER.py)
- [utils/addjson.py](utils/addjson.py)
- [utils/apply-cmvn.py](utils/apply-cmvn.py)
- [utils/copy-feats.py](utils/copy-feats.py)
- [utils/md-eval.pl](utils/md-eval.pl)
- [utils/merge_scp2json.py](utils/merge_scp2json.py)
- [utils/scp2json.py](utils/scp2json.py)
- [utils/tokenizer.perl](utils/tokenizer.perl)
- [utils/update_json.sh](utils/update_json.sh)

</details>



This page documents the Speaker Verification system and auxiliary audio tasks in PaddleSpeech, including Audio Classification (PANNS), Keyword Spotting (MDTC), Speaker Diarization, and Audio Content Search.

## 1. Speaker Verification

Speaker verification (or voiceprint recognition) extracts speaker-specific embeddings to verify identities. The core implementation relies on the **ECAPA-TDNN** architecture.

### 1.1. System Architecture & Code Entities
The system bridges high-level CLI commands to low-level model implementations through the `VectorExecutor`.

```mermaid
graph TD
    subgraph "CLI/API Layer"
        CLI["paddlespeech vector"] -- calls --> VectorExecutor["VectorExecutor"]
    end

    subgraph "Code Entity Space: paddlespeech.vector"
        VectorExecutor -- uses --> SID["SpeakerIdetification"]
        SID -- wraps --> ECAPA["EcapaTdnn"]
        VectorExecutor -- calls --> Preprocess["feature_normalize"]
    end

    subgraph "Data Flow"
        Audio["WAV Input"] --> Load["soundfile_load"]
        Load --> Mel["melspectrogram"]
        Mel --> ECAPA
        ECAPA --> Embed["192-dim Embedding"]
    end

    style VectorExecutor fill:none,stroke-dasharray: 5 5
    style SID fill:none,stroke-dasharray: 5 5
```

**Key Components:**
*   **VectorExecutor**: The orchestration class for inference tasks like embedding extraction (`spk`) and similarity scoring (`score`) [paddlespeech/cli/vector/infer.py:36-102]().
*   **SpeakerIdetification**: A wrapper class that handles the backbone model and classification heads during training [paddlespeech/vector/modules/sid_model.py:36]().
*   **EcapaTdnn**: The backbone architecture featuring 1D-convolutions, SE-Res2Blocks, and Attentive Statistical Pooling [paddlespeech/vector/models/ecapa_tdnn.py]().

**Sources:**
*   [paddlespeech/cli/vector/infer.py:36-102]()
*   [paddlespeech/vector/modules/sid_model.py:36-82]()
*   [paddlespeech/vector/models/ecapa_tdnn.py]()

### 1.2. Implementation Details
*   **Feature Extraction**: Audio is converted to 80-bin Mel-spectrograms using `melspectrogram` [paddlespeech/cli/vector/infer.py:31]().
*   **Similarity Scoring**: Uses Cosine Similarity to compare two embeddings, returning a score typically in the range [0, 1] [paddlespeech/cli/vector/infer.py:181-183]().
*   **Training**: Employs `LogSoftmaxWrapper` with `AdditiveAngularMargin` (AAM) loss to enhance speaker discriminability [paddlespeech/vector/exps/ecapa_tdnn/train.py:94-96]().
*   **Augmentation**: Uses a pipeline including `DropFreq`, `DropChunk`, and reverberation to improve robustness [paddlespeech/vector/io/augment.py:37-130]().

**Sources:**
*   [paddlespeech/cli/vector/infer.py:181-183]()
*   [paddlespeech/vector/exps/ecapa_tdnn/train.py:94-96]()
*   [paddlespeech/vector/io/augment.py:37-130]()

---

## 2. Speaker Diarization

Speaker Diarization ("who spoke when") involves segmenting audio and clustering segments by speaker identity.

### 2.1. Diarization Pipeline
The process involves extracting embeddings for short segments and applying clustering algorithms.

```mermaid
graph LR
    Input["Audio Stream"] --> VAD["Voice Activity Detection"]
    VAD --> Segments["Audio Segments"]
    Segments --> Embedding["ECAPA-TDNN Embedding"]
    Embedding --> Cluster["Spectral Clustering / PLDA"]
    Cluster --> Output["Speaker Labels + Timestamps"]
```

**Key Functions:**
*   **spectral_embedding**: Computes spectral embeddings from an adjacency matrix for clustering [paddlespeech/vector/cluster/diarization.py:198-202]().
*   **PLDA**: Probabilistic Linear Discriminant Analysis is used for scoring speaker similarity in a latent space [paddlespeech/vector/cluster/plda.py]().

**Sources:**
*   [paddlespeech/vector/cluster/diarization.py:198-202]()
*   [paddlespeech/vector/cluster/plda.py]()

---

## 3. Audio Classification (PANNS)

PaddleSpeech supports Large-Scale Pretrained Audio Neural Networks (PANNs) for audio tagging and classification.

### 3.1. PANNS Implementation
The `Predictor` class in the deployment scripts handles static model inference.

*   **Model**: The `PANNs` model architecture is defined in `paddlespeech/cls/models/panns/panns.py`().
*   **Inference**: The `Predictor.predict` method extracts features via `LogMelSpectrogram` and runs the Paddle Inference engine [paddlespeech/cls/exps/panns/deploy/predict.py:67-136]().
*   **Classes**: Supports standard datasets like ESC-50 for environmental sound classification [paddlespeech/cls/exps/panns/deploy/predict.py:20]().

**Sources:**
*   [paddlespeech/cls/exps/panns/deploy/predict.py:67-136]()
*   [paddlespeech/cls/models/panns/panns.py]()

---

## 4. Keyword Spotting (KWS)

Keyword spotting detects specific "wake words" in a continuous audio stream.

### 4.1. MDTC Model
PaddleSpeech implements the **MDTC** (Multi-scale Depthwise Temporal Convolution) model for KWS.

*   **Architecture**: Defined in `paddlespeech/kws/models/mdtc.py`().
*   **Training**: The training script `paddlespeech/kws/exps/mdtc/train.py` handles the optimization of keyword detection [paddlespeech/kws/exps/mdtc/train.py]().
*   **Evaluation**: Uses Detection Error Trade-off (DET) curves and False Rejection Rate (FRR) / False Alarm Rate (FAR) metrics [paddlespeech/kws/exps/mdtc/compute_det.py]().

**Sources:**
*   [paddlespeech/kws/models/mdtc.py]()
*   [paddlespeech/kws/exps/mdtc/train.py]()

---

## 5. Audio Content Search

This task enables searching for specific audio content within a large database using semantic or acoustic similarity.

### 5.1. Search Flow
The system typically integrates an ASR engine with a vector database (like Milvus).

```mermaid
graph TD
    Query["Audio Query"] --> ASR["ASR Engine"]
    ASR --> Text["Query Text"]
    Text --> Search["AcsEngine (Search)"]
    Search -- queries --> DB["Vector Database / Milvus"]
    DB -- returns --> Results["Audio Matches"]
```

**Key Component:**
*   **AcsEngine**: The `AcsEngine` (Audio Content Search Engine) manages the logic for indexing and searching audio files [paddlespeech/server/engine/acs/python/acs_engine.py]().
*   **Configuration**: Uses YAML files to define ASR models (e.g., Conformer WenetSpeech) and search parameters [demos/audio_content_search/conf/acs_application.yaml]().

**Sources:**
*   [paddlespeech/server/engine/acs/python/acs_engine.py]()
*   [demos/audio_content_search/conf/acs_application.yaml]()

---

## 6. Usage Summary Table

| Task | CLI Command | Model | Default Sample Rate |
| :--- | :--- | :--- | :--- |
| Speaker Verification | `paddlespeech vector` | `ecapatdnn_voxceleb12` | 16000 Hz |
| Audio Classification | `paddlespeech cls` | `panns` | 16000 Hz / 44100 Hz |
| Keyword Spotting | `paddlespeech kws` | `mdtc` | 16000 Hz |

**Sources:**
*   [paddlespeech/cli/vector/infer.py:45-67]()
*   [demos/speaker_verification/README.md:27-52]()

---

