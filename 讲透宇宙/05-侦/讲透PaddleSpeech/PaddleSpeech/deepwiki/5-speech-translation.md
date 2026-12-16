<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/PaddleSpeech · page 5 Speech Translation · fetched 2026-11-25 -->

# Speech Translation (ST)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/ted_en_zh/st0/README.md](examples/ted_en_zh/st0/README.md)
- [examples/ted_en_zh/st0/conf/transformer_mtl_noam.yaml](examples/ted_en_zh/st0/conf/transformer_mtl_noam.yaml)
- [examples/ted_en_zh/st0/conf/tuning/decode.yaml](examples/ted_en_zh/st0/conf/tuning/decode.yaml)
- [examples/ted_en_zh/st0/local/data.sh](examples/ted_en_zh/st0/local/data.sh)
- [examples/ted_en_zh/st0/local/test.sh](examples/ted_en_zh/st0/local/test.sh)
- [examples/ted_en_zh/st0/run.sh](examples/ted_en_zh/st0/run.sh)
- [examples/ted_en_zh/st1/.gitignore](examples/ted_en_zh/st1/.gitignore)
- [examples/ted_en_zh/st1/README.md](examples/ted_en_zh/st1/README.md)
- [examples/ted_en_zh/st1/RESULTS.md](examples/ted_en_zh/st1/RESULTS.md)
- [examples/ted_en_zh/st1/conf/transformer_mtl_noam.yaml](examples/ted_en_zh/st1/conf/transformer_mtl_noam.yaml)
- [examples/ted_en_zh/st1/conf/tuning/decode.yaml](examples/ted_en_zh/st1/conf/tuning/decode.yaml)
- [examples/ted_en_zh/st1/local/convert_torch_to_paddle.py](examples/ted_en_zh/st1/local/convert_torch_to_paddle.py)
- [examples/ted_en_zh/st1/local/data.sh](examples/ted_en_zh/st1/local/data.sh)
- [examples/ted_en_zh/st1/local/download_pretrain.sh](examples/ted_en_zh/st1/local/download_pretrain.sh)
- [examples/ted_en_zh/st1/local/test.sh](examples/ted_en_zh/st1/local/test.sh)
- [examples/ted_en_zh/st1/path.sh](examples/ted_en_zh/st1/path.sh)
- [examples/ted_en_zh/st1/run.sh](examples/ted_en_zh/st1/run.sh)
- [paddlespeech/audio/utils/tensor_utils.py](paddlespeech/audio/utils/tensor_utils.py)
- [paddlespeech/s2t/exps/u2_kaldi/model.py](paddlespeech/s2t/exps/u2_kaldi/model.py)
- [paddlespeech/s2t/exps/u2_st/bin/test.py](paddlespeech/s2t/exps/u2_st/bin/test.py)
- [paddlespeech/s2t/exps/u2_st/model.py](paddlespeech/s2t/exps/u2_st/model.py)
- [paddlespeech/s2t/frontend/featurizer/text_featurizer.py](paddlespeech/s2t/frontend/featurizer/text_featurizer.py)
- [paddlespeech/s2t/io/converter.py](paddlespeech/s2t/io/converter.py)
- [paddlespeech/s2t/io/dataloader.py](paddlespeech/s2t/io/dataloader.py)
- [paddlespeech/s2t/models/u2_st/u2_st.py](paddlespeech/s2t/models/u2_st/u2_st.py)
- [paddlespeech/s2t/utils/ctc_utils.py](paddlespeech/s2t/utils/ctc_utils.py)
- [utils/avg_model.py](utils/avg_model.py)
- [utils/build_vocab.py](utils/build_vocab.py)
- [utils/compute_mean_std.py](utils/compute_mean_std.py)
- [utils/format_data.py](utils/format_data.py)

</details>



Speech Translation (ST) in PaddleSpeech is a technology that translates audio speech from one language directly into text in another language. This page documents the speech translation capabilities in PaddleSpeech, focusing on the U2ST model architecture, joint ASR-ST training, implementation details, and usage patterns.

## Overview

The Speech Translation system enables direct conversion of spoken content in one language to written text in another language. PaddleSpeech currently supports English-to-Chinese speech translation through its command-line interface and Python API, primarily utilizing the **FAT-ST** (Finetuning Asr Transformer for Speech Translation) approach.

```mermaid
graph LR
    A["Audio in Source Language"] --> B["Speech Translation System"]
    B --> C["Text in Target Language"]
    
    subgraph "Speech Translation Process"
    B
    end
    
    style A fill:white
    style B fill:white
    style C fill:white
```

Sources: `demos/speech_translation/README.md:1-4`, `demos/speech_translation/README_cn.md:1-6`

## Architecture

The Speech Translation component in PaddleSpeech uses the **U2ST** (Unified 2-pass Speech Translation) model, which is based on the Unified Streaming and Non-streaming Two-pass End-to-end architecture. This model enables both end-to-end speech translation and joint training with ASR tasks.

### U2ST Model Architecture

The model implements a hybrid CTC-Attention structure adapted for translation. It can process translation and transcription simultaneously if configured.

```mermaid
graph TD
    subgraph "U2ST Model Architecture [paddlespeech/s2t/models/u2_st/u2_st.py]"
        Input["Audio Input"] --> Encoder["Encoder: ConformerEncoder/TransformerEncoder"]
        Encoder --> ST_Decoder["st_decoder: TransformerDecoder"]
        Encoder --> ASR_Decoder["decoder: TransformerDecoder (Optional)"]
        Encoder --> CTC_Module["ctc: CTCDecoderBase (Optional)"]
        ST_Decoder --> Output["Translation Output"]
        ASR_Decoder --> ASR_Output["Transcription Output"]
        CTC_Module --> CTC_Loss["CTC Loss"]
    end
    
    style Input fill:white
    style Encoder fill:white
    style ST_Decoder fill:white
    style ASR_Decoder fill:white
    style CTC_Module fill:white
    style Output fill:white
    style ASR_Output fill:white
    style CTC_Loss fill:white
```

Sources: `paddlespeech/s2t/models/u2_st/u2_st.py:49-84`, `paddlespeech/s2t/models/u2_st/u2_st.py:85-149`

### Joint ASR-ST Training
The `U2STBaseModel` supports Multi-Task Learning (MTL) by incorporating ASR weights. The total loss is a weighted sum of ST loss and ASR loss (which itself can be a mix of Attention and CTC losses):
- **ST Loss**: Calculated via `_calc_st_loss` using `LabelSmoothingLoss` `[paddlespeech/s2t/models/u2_st/u2_st.py:151-182]()`.
- **ASR Loss**: Calculated via `_calc_att_loss` and `self.ctc` `[paddlespeech/s2t/models/u2_st/u2_st.py:125-146]()`.

## Implementation Details

### U2ST Base Model
The core logic resides in `U2STBaseModel` `[paddlespeech/s2t/models/u2_st/u2_st.py:49-445]()`. It manages the data flow between the encoder and multiple decoders.

| Function | Role | File:Line |
| :--- | :--- | :--- |
| `forward` | Main training pass; computes joint ST/ASR losses | `u2_st.py:85` |
| `_calc_st_loss` | Computes translation loss using `st_decoder` | `u2_st.py:151` |
| `translate` | Inference method using beam search | `u2_st.py:256` |
| `decode` | High-level entry for different decoding strategies | `u2_st.py:370` |

### Training Logic
The `U2STTrainer` handles the optimization loop. It specifically checks if the batch contains both translation and transcription text to enable joint training.

```python
# From paddlespeech/s2t/exps/u2_st/model.py:54-60
if isinstance(text, list) and isinstance(text_len, list):
    # joint training with ASR. Two decoding texts [translation, transcription]
    text, text_transcript = text
    text_len, text_transcript_len = text_len
    loss, st_loss, attention_loss, ctc_loss = self.model(
        audio, audio_len, text, text_len, text_transcript,
        text_transcript_len)
```

Sources: `paddlespeech/s2t/exps/u2_st/model.py:45-120`, `paddlespeech/s2t/models/u2_st/u2_st.py:49-149`

## Dataset Usage: TED-En-Zh

PaddleSpeech provides examples for the **TED-En-Zh** dataset (English speech to Chinese translation). The pipeline includes:

1.  **Data Preparation**: Handled by `local/data.sh`, which performs punctuation removal for English and uses BPE/Character tokenization `[examples/ted_en_zh/st1/local/data.sh:52-101]()`.
2.  **Speed Perturbation**: Generates 0.9x, 1.0x, and 1.1x speed variants to increase robustness `[examples/ted_en_zh/st1/local/data.sh:117-125]()`.
3.  **Feature Extraction**: Computes 80-dimensional log-mel filterbanks (fbank) `[examples/ted_en_zh/st1/local/data.sh:110-115]()`.
4.  **Vocabulary**: Uses `sentencepiece` for English (BPE) and characters for Chinese `[examples/ted_en_zh/st1/local/data.sh:169-173]()`.

### Data Flow for ST Training

```mermaid
graph TD
    subgraph "ST Data Pipeline [paddlespeech/s2t/io/dataloader.py]"
        Manifest["Manifest File (JSONL)"] --> Pipeline["DataPipeline"]
        Pipeline --> Tokenize["audio_tokenize (TextFeaturizer)"]
        Pipeline --> Filter["audio_data_filter"]
        Pipeline --> Fbank["audio_compute_fbank"]
        Pipeline --> SpecAug["audio_spec_aug"]
        Pipeline --> Batch["batched (Batch Size)"]
    end
    
    subgraph "Entities"
        TextFeaturizer["TextFeaturizer [paddlespeech/s2t/frontend/featurizer/text_featurizer.py]"]
        DataLoader["StreamDataLoader [paddlespeech/s2t/io/dataloader.py]"]
    end
    
    style Manifest fill:white
    style Pipeline fill:white
    style Tokenize fill:white
    style Filter fill:white
    style Fbank fill:white
    style SpecAug fill:white
    style Batch fill:white
    style TextFeaturizer fill:white
    style DataLoader fill:white
```

Sources: `paddlespeech/s2t/io/dataloader.py:88-180`, `paddlespeech/s2t/frontend/featurizer/text_featurizer.py:34-104`, `examples/ted_en_zh/st1/local/data.sh:103-167`

## Usage Examples

### Command Line Interface
The `st` subcommand utilizes the `STExecutor`.

```bash
# Basic usage
paddlespeech st --input ./en.wav --model fat_st_ted --src_lang en --tgt_lang zh
```

Sources: `demos/speech_translation/README.md:24-41`

### Python API
Programmatic access via the `STExecutor` class.

```python
import paddle
from paddlespeech.cli.st import STExecutor

st_executor = STExecutor()
result = st_executor(
    model='fat_st_ted',
    audio_file='./en.wav',
    device=paddle.get_device()
)
```

Sources: `demos/speech_translation/README.md:47-68`

## Performance & Benchmarks

The **FAT-ST** model (Finetuning ASR Transformer) shows significant improvements when using joint ASR-ST training and word rewards.

| Configuration | Model Type | BLEU (Char) |
| :--- | :--- | :--- |
| FAT + Transformer + ASR MTL | U2ST | 20.26 |
| FAT + Transformer + ASR MTL (Word Reward) | U2ST | 20.80 |

Sources: `examples/ted_en_zh/st1/RESULTS.md:1-16`, `examples/ted_en_zh/st1/conf/transformer_mtl_noam.yaml:1-50`

### Decoding Parameters
Key tuning parameters found in `conf/tuning/decode.yaml`:
- `beam_size`: 10 `[examples/ted_en_zh/st1/conf/tuning/decode.yaml:2]()`
- `word_reward`: 0.7 `[examples/ted_en_zh/st1/conf/tuning/decode.yaml:4]()`
- `maxlenratio`: 0.3 `[examples/ted_en_zh/st1/conf/tuning/decode.yaml:3]()`

Sources: `examples/ted_en_zh/st1/conf/tuning/decode.yaml:1-12`, `paddlespeech/s2t/models/u2_st/u2_st.py:256-267`

---

