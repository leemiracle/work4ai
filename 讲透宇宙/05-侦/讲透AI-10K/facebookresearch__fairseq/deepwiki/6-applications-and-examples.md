<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/fairseq · page 6 Applications and Examples · fetched 2026-11-19 -->

# Applications and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/getting_started.rst](docs/getting_started.rst)
- [examples/backtranslation/README.md](examples/backtranslation/README.md)
- [examples/language_model/README.md](examples/language_model/README.md)
- [examples/language_model/prepare-wikitext-103.sh](examples/language_model/prepare-wikitext-103.sh)
- [examples/speech_recognition/new/decoders/flashlight_decoder.py](examples/speech_recognition/new/decoders/flashlight_decoder.py)
- [examples/speech_recognition/w2l_decoder.py](examples/speech_recognition/w2l_decoder.py)
- [examples/speech_to_text/docs/covost_example.md](examples/speech_to_text/docs/covost_example.md)
- [examples/stories/README.md](examples/stories/README.md)
- [examples/translation/README.md](examples/translation/README.md)
- [examples/translation/prepare-iwslt14.sh](examples/translation/prepare-iwslt14.sh)
- [examples/translation/prepare-wmt14en2de.sh](examples/translation/prepare-wmt14en2de.sh)
- [examples/translation/prepare-wmt14en2fr.sh](examples/translation/prepare-wmt14en2fr.sh)
- [examples/translation_moe/README.md](examples/translation_moe/README.md)
- [examples/translation_moe/score.py](examples/translation_moe/score.py)
- [examples/wav2vec/README.md](examples/wav2vec/README.md)
- [examples/wav2vec/config/pretraining/wav2vec2_conformer_base_librispeech.yaml](examples/wav2vec/config/pretraining/wav2vec2_conformer_base_librispeech.yaml)
- [examples/wav2vec/config/pretraining/wav2vec2_conformer_large_librivox.yaml](examples/wav2vec/config/pretraining/wav2vec2_conformer_large_librivox.yaml)
- [examples/wmt19/README.md](examples/wmt19/README.md)
- [fairseq/config/model/wav2vec/vq_wav2vec_gumbel.yaml](fairseq/config/model/wav2vec/vq_wav2vec_gumbel.yaml)
- [fairseq/criterions/wav2vec_criterion.py](fairseq/criterions/wav2vec_criterion.py)
- [fairseq/data/add_target_dataset.py](fairseq/data/add_target_dataset.py)
- [fairseq/data/audio/raw_audio_dataset.py](fairseq/data/audio/raw_audio_dataset.py)
- [fairseq/data/text_compressor.py](fairseq/data/text_compressor.py)
- [fairseq/file_utils.py](fairseq/file_utils.py)
- [fairseq/models/wav2vec/wav2vec.py](fairseq/models/wav2vec/wav2vec.py)
- [fairseq/models/wav2vec/wav2vec2.py](fairseq/models/wav2vec/wav2vec2.py)
- [fairseq/models/wav2vec/wav2vec2_asr.py](fairseq/models/wav2vec/wav2vec2_asr.py)
- [fairseq/tasks/audio_pretraining.py](fairseq/tasks/audio_pretraining.py)
- [fairseq_cli/score.py](fairseq_cli/score.py)

</details>



This page provides an overview of the practical applications and examples built with Fairseq. It showcases how to use pre-trained models, train new models, and evaluate performance across various NLP and speech processing tasks. For details about specific model architectures, see [Model Architectures](#3), and for information about the core training system, refer to [Core Training System](#2).

## Speech Processing Applications

### Wav2Vec 2.0 for Speech Recognition

Wav2Vec 2.0 is a framework for self-supervised learning of speech representations. It learns speech representations from unlabeled data and can be fine-tuned for downstream tasks like speech recognition.

#### Pre-trained Models

Fairseq offers various pre-trained Wav2Vec 2.0 models:

| Model | Training Data | Fine-tuning | Model Size |
|---|---|---|---|
| Wav2Vec 2.0 Base | LibriSpeech | No fine-tuning | ~95M params |
| Wav2Vec 2.0 Base | LibriSpeech | 10 minutes | ~95M params |
| Wav2Vec 2.0 Base | LibriSpeech | 100 hours | ~95M params |
| Wav2Vec 2.0 Base | LibriSpeech | 960 hours | ~95M params |
| Wav2Vec 2.0 Large | LibriSpeech | No fine-tuning | ~317M params |
| Wav2Vec 2.0 Large | Libri-Light | No fine-tuning | ~317M params |
| XLSR-53 | MLS + CommonVoice + BABEL | No fine-tuning | ~317M params |

#### Example Usage (PyTorch Hub)

```python
import torch
import soundfile as sf
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor

# Load pretrained model
processor = Wav2Vec2Processor.from_pretrained("facebook/wav2vec2-base-960h")
model = Wav2Vec2ForCTC.from_pretrained("facebook/wav2vec2-base-960h")

# Process audio
audio_input, sample_rate = sf.read("audio_file.wav")
input_values = processor(audio_input, sampling_rate=sample_rate, return_tensors="pt").input_values

# Get predictions
logits = model(input_values).logits
predicted_ids = torch.argmax(logits, dim=-1)
transcription = processor.decode(predicted_ids[0])
```

#### Training a New Model

```bash
# Prepare data manifest
python examples/wav2vec/wav2vec_manifest.py /path/to/waves --dest /manifest/path --ext wav

# Train a wav2vec 2.0 base model
fairseq-hydra-train \
    task.data=/path/to/data \
    --config-dir /path/to/fairseq-py/examples/wav2vec/config/pretraining \
    --config-name wav2vec2_base_librispeech
```

#### Fine-tuning for ASR

```bash
fairseq-hydra-train \
    distributed_training.distributed_port=$PORT \
    task.data=/path/to/data \
    model.w2v_path=/path/to/model.pt \
    --config-dir /path/to/fairseq-py/examples/wav2vec/config/finetuning \
    --config-name base_100h
```

#### Model Architecture

```mermaid
flowchart TB
    subgraph "Wav2Vec2 Model Architecture"
        A["Raw Audio"] --> B["Feature Extractor"]
        B --> C["Feature Encoder"]
        C --> D["Transformer/Conformer Encoder"]
        D --> E["Quantizer\n(for pre-training)"]
        D --> F["Final Projection\n(for ASR fine-tuning)"]
        F --> G["CTC Loss"]
    end
```

Sources: [examples/wav2vec/README.md:1-256](). [fairseq/models/wav2vec/wav2vec2.py:1-100](), [fairseq/models/wav2vec/wav2vec2_asr.py:1-100]()

### Massively Multilingual Speech (MMS)

MMS enables speech recognition and synthesis across multiple languages using a unified model. It leverages Wav2Vec 2.0 and XLSR models for multilingual capabilities.

#### Pre-trained Models

XLSR-53 model covers 53 languages from:
- MLS (Multilingual LibriSpeech): 8 languages
- CommonVoice: 36 languages
- Babel: 17 languages

#### Zero-shot Cross-lingual Recognition

Models fine-tuned on CommonVoice and BABEL can recognize phonemes across languages not seen during training:

```mermaid
flowchart LR
    A["XLSR-53 Pre-trained Model"] --> B["Fine-tune on Source Languages"]
    B --> C["Phoneme Recognition"]
    C --> D["Zero-shot Transfer to New Languages"]
```

Sources: [examples/wav2vec/README.md:45-70]()

### Speech-to-Text Translation

Fairseq supports end-to-end speech-to-text translation using the S2T framework, demonstrated with the CoVoST dataset.

#### Example on CoVoST Dataset

```bash
# Data preparation
python examples/speech_to_text/prep_covost_data.py \
  --data-root ${COVOST_ROOT} --vocab-type char \
  --src-lang fr --tgt-lang en

# Training a translation model
fairseq-train ${COVOST_ROOT}/fr \
  --config-yaml config_st_fr_en.yaml --train-subset train_st_fr_en --valid-subset dev_st_fr_en \
  --save-dir ${ST_SAVE_DIR} --num-workers 4 --max-update 30000 --max-tokens 40000 \
  --task speech_to_text --criterion label_smoothed_cross_entropy --label-smoothing 0.1 \
  --arch s2t_transformer_s --optimizer adam --lr 2e-3
```

```mermaid
flowchart TB
    A["Audio Input"] --> B["Feature Extraction"]
    B --> C["S2T Encoder\n(Transformer/Conformer)"]
    C --> D["Decoder"]
    D --> E["Translation Output"]
    
    subgraph "Training Process"
        F["Pre-train Encoder (ASR)"] -.-> C
        G["Speech-Text Parallel Data"] --> H["ST Model Training"]
    end
```

Sources: [examples/speech_to_text/docs/covost_example.md:1-100]()

## Machine Translation Applications

### Neural Machine Translation

Fairseq provides state-of-the-art neural machine translation models, including Transformer and Convolutional architectures.

#### Pre-trained Models

| Model | Architecture | Dataset | BLEU |
|---|---|---|---|
| `transformer.wmt19.en-de` | Transformer | WMT'19 English-German | 42.7 |
| `transformer.wmt19.de-en` | Transformer | WMT'19 German-English | 42.2 |
| `transformer.wmt19.en-ru` | Transformer | WMT'19 English-Russian | 36.4 |
| `transformer.wmt19.ru-en` | Transformer | WMT'19 Russian-English | 40.1 |
| `transformer.wmt16.en-de` | Transformer | WMT'16 English-German | 33.3 |
| `conv.wmt14.en-fr` | Convolutional | WMT'14 English-French | 40.8 |
| `conv.wmt14.en-de` | Convolutional | WMT'14 English-German | 25.3 |

#### Example Usage (PyTorch Hub)

```python
import torch

# Load a pre-trained model
en2de = torch.hub.load('pytorch/fairseq', 'transformer.wmt16.en-de',
                      tokenizer='moses', bpe='subword_nmt')
en2de.eval()  # disable dropout

# Translate
en2de.translate('Hello world!')  # 'Hallo Welt!'
```

#### Data Preprocessing and Training

```bash
# Download and prepare the data
cd examples/translation/
bash prepare-iwslt14.sh
cd ../..

# Preprocess/binarize the data
TEXT=examples/translation/iwslt14.tokenized.de-en
fairseq-preprocess --source-lang de --target-lang en \
    --trainpref $TEXT/train --validpref $TEXT/valid --testpref $TEXT/test \
    --destdir data-bin/iwslt14.tokenized.de-en \
    --workers 20

# Train a Transformer model
fairseq-train data-bin/iwslt14.tokenized.de-en \
    --arch transformer_iwslt_de_en --share-decoder-input-output-embed \
    --optimizer adam --adam-betas '(0.9, 0.98)' --clip-norm 0.0 \
    --lr 5e-4 --lr-scheduler inverse_sqrt --warmup-updates 4000 \
    --criterion label_smoothed_cross_entropy --label-smoothing 0.1 \
    --max-tokens 4096 --eval-bleu
```

```mermaid
flowchart TB
    subgraph "NMT Pipeline"
        A["Raw Text Data"] --> B["Text Tokenization"]
        B --> C["BPE Encoding"]
        C --> D["Data Binarization"]
        D --> E["Model Training"]
        E --> F["Model Evaluation"]
        F --> G["Translation Generation"]
    end
    
    subgraph "Model Components"
        H["Encoder"] --> I["Attention Mechanism"]
        I --> J["Decoder"]
    end
```

Sources: [examples/translation/README.md:1-100](), [docs/getting_started.rst:80-100]()

### Multilingual Translation

Fairseq supports training multilingual translation models that can translate between multiple language pairs using a single model.

#### Example: Multilingual IWSLT'17

```bash
# Prepare data
bash prepare-iwslt17-multilingual.sh

# Train a multilingual model
fairseq-train data-bin/iwslt17.de_fr.en.bpe16k/ \
    --task multilingual_translation --lang-pairs de-en,fr-en \
    --arch multilingual_transformer_iwslt_de_en \
    --share-decoders --share-decoder-input-output-embed \
    --optimizer adam --lr 0.0005 --lr-scheduler inverse_sqrt \
    --max-tokens 4000
```

```mermaid
flowchart TB
    subgraph "Multilingual Translation System"
        A["Source Text\n(Multiple Languages)"] --> B["Shared Encoder"]
        B --> C["Language-specific Attention"]
        C --> D["Shared Decoder"]
        D --> E["Target Text\n(Multiple Languages)"]
    end
    
    subgraph "Language Routing"
        F["Language ID Tokens"] --> G["Language-specific Processing"]
        G --> B
    end
```

Sources: [examples/translation/README.md:225-300]()

### Back-Translation

Fairseq implements back-translation for improved machine translation by leveraging monolingual data.

#### Example: WMT'18 English-German

```bash
# Generate synthetic source data
fairseq-generate data-bin/wmt18_de_mono \
    --path checkpoints/backward_model/checkpoint_best.pt \
    --skip-invalid-size-inputs-valid-test \
    --sampling --beam 1 \
    --gen-subset train

# Train a model with mixed BT and parallel data
fairseq-train data-bin/wmt18_en_de \
    --source-lang en --target-lang de \
    --upsample-primary 1 \
    --arch transformer_wmt_en_de_big \
    --ddp-backend=legacy_ddp \
    --optimizer adam --adam-betas '(0.9, 0.98)' \
    --lr-scheduler inverse_sqrt \
    --warmup-init-lr 1e-07 --warmup-updates 4000 \
    --lr 0.0005 --clip-norm 0.0 \
    --criterion label_smoothed_cross_entropy --label-smoothing 0.1 \
    --max-tokens 3584
```

```mermaid
flowchart LR
    A["Target Monolingual Data"] --> B["Backward MT Model"]
    B --> C["Synthetic Source Data"]
    C --> D["Forward MT Model"]
    E["Parallel Data"] --> D
    D --> F["Improved Translation"]
```

Sources: [examples/backtranslation/README.md:40-100]()

## Language Modeling Applications

### Neural Language Models

Fairseq provides powerful neural language models trained on large corpora, useful for text generation and other NLP tasks.

#### Pre-trained Models

| Model | Architecture | Dataset | Parameters |
|---|---|---|---|
| `transformer_lm.gbw.adaptive_huge` | Transformer | Google Billion Words | 1.03B |
| `transformer_lm.wiki103.adaptive` | Transformer | WikiText-103 | 247M |
| `transformer_lm.wmt19.en` | Transformer | WMT News Crawl (English) | 270M |
| `transformer_lm.wmt19.de` | Transformer | WMT News Crawl (German) | 270M |
| `transformer_lm.wmt19.ru` | Transformer | WMT News Crawl (Russian) | 270M |

#### Example Usage (PyTorch Hub)

```python
import torch

# Load an English language model
en_lm = torch.hub.load('pytorch/fairseq', 'transformer_lm.wmt19.en',
                       tokenizer='moses', bpe='fastbpe')
en_lm.eval()

# Sample from the language model
en_lm.sample('Machine learning is', beam=5)
# Output: "Machine learning is the future of computing..."

# Compute perplexity
perplexity = en_lm.score('Machine learning is advancing rapidly')['positional_scores'].mean().neg().exp()
```

#### Training a Language Model

```bash
# Preprocess data
TEXT=examples/language_model/wikitext-103
fairseq-preprocess \
    --only-source \
    --trainpref $TEXT/wiki.train.tokens \
    --validpref $TEXT/wiki.valid.tokens \
    --testpref $TEXT/wiki.test.tokens \
    --destdir data-bin/wikitext-103 \
    --workers 20

# Train a Transformer LM
fairseq-train --task language_modeling \
  data-bin/wikitext-103 \
  --arch transformer_lm --share-decoder-input-output-embed \
  --dropout 0.1 \
  --optimizer adam --adam-betas '(0.9, 0.98)' --weight-decay 0.01 \
  --lr 0.0005 --lr-scheduler inverse_sqrt --warmup-updates 4000 \
  --tokens-per-sample 512 --sample-break-mode none \
  --max-tokens 2048 --update-freq 16
```

```mermaid
flowchart TB
    subgraph "Language Model Architecture"
        A["Input Tokens"] --> B["Token Embeddings"]
        B --> C["Positional Embeddings"]
        C --> D["Transformer Decoder Layers"]
        D --> E["Output Projection"]
        E --> F["Next Token Probabilities"]
    end
    
    subgraph "Training Process"
        G["Tokenized Text"] --> H["Create Samples"]
        H --> I["Training Loop"]
        I --> J["Validation"]
        J -->|Feedback| I
    end
```

Sources: [examples/language_model/README.md:1-100](), [examples/wmt19/README.md:60-75]()

## Text Generation Applications

### Story Generation

Fairseq implements hierarchical neural story generation based on the WritingPrompts dataset.

#### Pre-trained Models

| Model | Description | Dataset |
|---|---|---|
| Convolutional Seq2Seq | Base story generation model | WritingPrompts |
| Fusion Model | Improved with LM fusion | WritingPrompts |

#### Example Usage

```bash
# Data preparation
export TEXT=examples/stories/writingPrompts
fairseq-preprocess --source-lang wp_source --target-lang wp_target \
    --trainpref $TEXT/train --validpref $TEXT/valid --testpref $TEXT/test \
    --destdir data-bin/writingPrompts --padding-factor 1 --thresholdtgt 10

# Generate stories
fairseq-generate data-bin/writingPrompts \
    --path /path/to/model/checkpoint_best.pt \
    --batch-size 32 --beam 1 --sampling --sampling-topk 10 \
    --temperature 0.8 --nbest 1
```

```mermaid
flowchart TB
    subgraph "Story Generation Process"
        A["Story Prompt"] --> B["Encoder"]
        B --> C["Attention Mechanism"]
        C --> D["Decoder"]
        D --> E["Generated Story"]
    end
    
    subgraph "Generation Methods"
        F["Beam Search"] --> G["Story Output"]
        H["Sampling with Temperature"] --> G
        I["Top-k Sampling"] --> G
    end
```

Sources: [examples/stories/README.md:1-50]()

### Mixture of Experts for Diverse Translation

Fairseq implements mixture of experts (MoE) models for generating diverse translations from a single source sentence.

#### Training an MoE Model

```bash
# Train an MoE model
fairseq-train data-bin/wmt17_en_de \
    --task translation_moe --user-dir examples/translation_moe/translation_moe_src \
    --method hMoElp --mean-pool-gating-network \
    --num-experts 3 \
    --arch transformer_wmt_en_de --share-all-embeddings \
    --optimizer adam --adam-betas '(0.9, 0.98)' --clip-norm 0.0 \
    --lr 0.0007 --dropout 0.1
```

#### Generating Diverse Translations

```bash
# Generate from different experts
for EXPERT in $(seq 0 2); do \
    fairseq-generate data-bin/wmt17_en_de \
        --path checkpoints/checkpoint_best.pt \
        --beam 1 --remove-bpe \
        --task translation_moe --user-dir examples/translation_moe/translation_moe_src \
        --method hMoElp --mean-pool-gating-network \
        --num-experts 3 \
        --gen-expert $EXPERT ; \
done
```

```mermaid
flowchart TB
    subgraph "Mixture of Experts Architecture"
        A["Source Sentence"] --> B["Encoder"]
        B --> C["Expert Router"]
        C --> D1["Expert 1"]
        C --> D2["Expert 2"]
        C --> D3["Expert 3"]
        D1 --> E["Diverse Translation 1"]
        D2 --> F["Diverse Translation 2"]
        D3 --> G["Diverse Translation 3"]
    end
```

Sources: [examples/translation_moe/README.md:1-70]()

## Speech Recognition with CTC

Fairseq supports Connectionist Temporal Classification (CTC) based speech recognition using Wav2Vec 2.0 models.

#### Decoding Options

Fairseq implements multiple decoding methods:
- Viterbi decoding (greedy)
- Beam search with language model integration
- Lexicon-based decoding with KenLM

```bash
# Evaluate with a language model
python examples/speech_recognition/infer.py /path/to/data --task audio_finetuning \
    --nbest 1 --path /path/to/model/checkpoint_best.pt --gen-subset test \
    --results-path /path/to/results --w2l-decoder kenlm \
    --lm-model /path/to/kenlm.bin --lm-weight 2 --word-score -1 \
    --criterion ctc --labels ltr --max-tokens 4000000 \
    --post-process letter
```

```mermaid
flowchart TB
    subgraph "ASR Inference Pipeline"
        A["Audio Signal"] --> B["Feature Extraction"]
        B --> C["Wav2Vec2 Model"]
        C --> D["CTC Output Layer"]
        D --> E1["Viterbi Decoder"]
        D --> E2["KenLM Decoder"]
        E1 --> F1["Greedy Transcription"]
        E2 --> F2["LM-assisted Transcription"]
    end
    
    subgraph "KenLM Components"
        G["Language Model"] --- H["Lexicon"]
        H --- I["Word Trie"]
        I --- J["Decoder"]
    end
```

Sources: [examples/speech_recognition/w2l_decoder.py:1-200](), [examples/speech_recognition/new/decoders/flashlight_decoder.py:1-150]()

## End-to-End Applications

Fairseq supports end-to-end applications that combine different components:

```mermaid
flowchart TB
    subgraph "Fairseq End-to-End Applications"
        A1["Speech Recognition"] -->|ASR Output| B["Machine Translation"]
        A2["Text Input"] --> B
        B --> C1["Text Generation"]
        B --> C2["Language Modeling"]
        A1 --> D["Direct Speech Translation"]
        D --> C1
    end
    
    subgraph "Common Infrastructure"
        E["Data Processing"]
        F["Distributed Training"]
        G["Model Checkpointing"]
        H["Evaluation Metrics"]
    end
```

This diagram shows how different components can be combined to create end-to-end applications, all supported by Fairseq's common infrastructure.

Sources: Combined from multiple files

---

