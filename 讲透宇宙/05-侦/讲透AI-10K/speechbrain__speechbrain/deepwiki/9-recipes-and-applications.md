<!-- source: DeepWiki mcp.deepwiki.com · repo speechbrain/speechbrain · page 9 Recipes and Applications · fetched 2026-11-19 -->

# Recipes and Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PERFORMANCE.md](PERFORMANCE.md)
- [README.md](README.md)
- [recipes/AISHELL-1/ASR/transformer/README.md](recipes/AISHELL-1/ASR/transformer/README.md)
- [recipes/CommonVoice/ASR/CTC/README.md](recipes/CommonVoice/ASR/CTC/README.md)
- [recipes/CommonVoice/ASR/seq2seq/README.md](recipes/CommonVoice/ASR/seq2seq/README.md)
- [recipes/CommonVoice/ASR/transducer/README.md](recipes/CommonVoice/ASR/transducer/README.md)
- [recipes/CommonVoice/ASR/transformer/README.md](recipes/CommonVoice/ASR/transformer/README.md)
- [recipes/CommonVoice/ASR/transformer/train_with_whisper.py](recipes/CommonVoice/ASR/transformer/train_with_whisper.py)
- [recipes/LibriSpeech/ASR/transducer/README.md](recipes/LibriSpeech/ASR/transducer/README.md)
- [recipes/TIMIT/ASR/CTC/README.md](recipes/TIMIT/ASR/CTC/README.md)
- [recipes/TIMIT/ASR/seq2seq/README.md](recipes/TIMIT/ASR/seq2seq/README.md)
- [recipes/TIMIT/ASR/transducer/README.md](recipes/TIMIT/ASR/transducer/README.md)
- [recipes/TIMIT/Alignment/README.md](recipes/TIMIT/Alignment/README.md)
- [recipes/WHAMandWHAMR/enhancement/README.md](recipes/WHAMandWHAMR/enhancement/README.md)

</details>



This page serves as the parent overview for SpeechBrain's recipe system and example applications. SpeechBrain provides over 200 competitive training recipes across more than 40 datasets and 20 conversational AI tasks, uniting data preparation scripts, hyperparameter files (`hyperpyyaml`), and training orchestration logic [README.md:32-46](). 

As a parent page, this section introduces the high-level architecture of the recipe ecosystem and provides entry points into task-specific child pages.

Sources: [README.md:32-46]()

---

## Overview of the Recipe Ecosystem

The SpeechBrain recipe framework bridges natural language experiment goals and concrete execution code through a consistent three-level directory hierarchy (`dataset/task/method`) [README.md:32-46](). Every experiment is driven by a unified command-line invocation pointing to a YAML configuration file managed by `hyperpyyaml` [README.md:38-43]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NS1[""LibriSpeech ASR Transformer Experiment""]
        NS2[""VoxCeleb Speaker Verification""]
        NS3[""WSJ0Mix Speech Separation""]
    end
    
    subgraph "CodeEntitySpace"
        CE1[""recipes/LibriSpeech/ASR/transformer/train.py""]
        CE2[""recipes/VoxCeleb/SpeakerRec/hparams/train_ecapa_tdnn.yaml""]
        CE3[""speechbrain.core.Brain""]
        CE4[""speechbrain.utils.parameter_transfer.Pretrainer""]
    end
    
    NS1 --> CE1
    NS2 --> CE2
    CE1 --> CE3
    CE2 --> CE4
```
**Diagram 1: Bridging Experiment Descriptions to Code Entities**

Sources: [README.md:38-43](), [README.md:127-133]()

---

## 9.1 Recipe System Structure

The recipe system standardizes experiment structures into modular components: data preparation scripts (`*_prepare.py`), training scripts (`train.py`), and hyperparameter configuration files (`*.yaml`) [README.md:38-43](). These files integrate tightly with `DynamicItemDataset` for pipeline-based data loading and the `Brain` class for managing training loops, logging, and distributed execution.

For detailed information on recipe organization, YAML configuration mechanics, data preparation utilities, and performance tracking, see [Recipe System Structure](#9.1).

Sources: [README.md:38-46](), [recipes/CommonVoice/ASR/transformer/train_with_whisper.py:161-170]()

---

## 9.2 ASR Recipes

SpeechBrain offers a comprehensive survey of Automatic Speech Recognition (ASR) recipes spanning major benchmarks such as LibriSpeech, CommonVoice, AISHELL-1, GigaSpeech, Switchboard, and TIMIT [README.md:32-36](). These recipes cover Connectionist Temporal Classification (CTC), sequence-to-sequence attention models, RNN-Transducers, Transformer/Conformer architectures, and fine-tuning pipelines for self-supervised models like Wav2Vec2, HuBERT, WavLM, and Whisper [README.md:32-36]().

```mermaid
graph TB
    subgraph "ASREcosystem"
        A1[""CommonVoice ASRExperiment""]
        A2[""LibriSpeech TransducerRecipe""]
    end
    
    subgraph "ASRCodeEntities"
        B1[""speechbrain.inference.EncoderDecoderASR""]
        B2[""speechbrain.inference.ASR.StreamingASR""]
        B3[""ASR(sb.Brain)""]
    end
    
    A1 --> B3
    A2 --> B2
    B3 --> B1
```
**Diagram 2: ASR Tasks to Inference Classes**

For detailed exploration of ASR model configurations, decoding strategies, and results across datasets, see [ASR Recipes](#9.2).

Sources: [README.md:32-36](), [recipes/CommonVoice/ASR/transformer/train_with_whisper.py:30-66](), [recipes/LibriSpeech/ASR/transducer/README.md:62-72]()

---

## 9.3 Speech Separation and Enhancement

Speech separation and enhancement recipes implement advanced neural architectures for monaural and multi-microphone tasks. Supported datasets include WSJ0Mix, WHAM/WHAMR, LibriMix, Aishell1Mix, and Binaural datasets [PERFORMANCE.md:16-37](). The underlying models feature dual-path processing blocks, SepFormer, ConvTasNet, and DPRNN, alongside dynamic mixing utilities and Voicebank enhancement pipelines [recipes/WHAMandWHAMR/enhancement/README.md:4-41]().

For detailed documentation on separation models, loss functions like Scale-Invariant Source-to-Noise Ratio (SI-SNR) with Permutation Invariant Training (PIT), and dereverberation recipes, see [Speech Separation and Enhancement](#9.3).

Sources: [PERFORMANCE.md:16-37](), [recipes/WHAMandWHAMR/enhancement/README.md:4-41]()

---

## 9.4 Text-to-Speech and Vocoders

The Text-to-Speech (TTS) and vocoder module provides pipelines for generating waveform audio from text sequences. It encompasses architectures such as Tacotron2, Multi-Speaker Tacotron2, FastSpeech2, DiffWave diffusion models, and HiFi-GAN vocoders, supported by text processing utilities (`text_to_sequence`), Grapheme-to-Phoneme (G2P) models, and benchmark recipes on LJSpeech and LibriTTS.

For detailed instructions on acoustic model training, duration predictors, vocoder distillation, and inference pipelines, see [Text-to-Speech and Vocoders](#9.4).

Sources: [README.md:26-26]()

---

## 9.5 Speaker Recognition and Diarization

Speaker recognition recipes implement robust embedding extractors such as ECAPA-TDNN, x-vectors, ResNet, and PLDA scoring backends evaluated on VoxCeleb verification benchmarks [PERFORMANCE.md:54](). For speaker diarization, SpeechBrain provides the AMI pipeline combining acoustic embeddings with clustering backends (e.g., spectral clustering) and Diarization Error Rate (DER) evaluation [PERFORMANCE.md:54]().

For detailed configuration guides on speaker verification, embedding extraction, and diarization scoring systems, see [Speaker Recognition and Diarization](#9.5).

Sources: [PERFORMANCE.md:54]()

---

## 9.6 Classification, SLU and Translation Tasks

SpeechBrain extends beyond traditional ASR and enhancement into broad conversational AI tasks. This includes language identification (CommonLanguage, VoxLingua107), emotion recognition (IEMOCAP), sound classification (ESC50, UrbanSound8k, Google Speech Commands, SEP-28k), Spoken Language Understanding (SLURP, MEDIA, fluent-speech-commands), Voice Activity Detection (LibriParty), and end-to-end speech translation (Fisher-Callhome, IWSLT22, CoVoST, CVSS) [PERFORMANCE.md:41-55]().

For detailed coverage of classification networks, SLU pipelines, interpretability tools (L2I/PIQ), and translation setups, see [Classification, SLU and Translation Tasks](#9.6).

Sources: [PERFORMANCE.md:41-55]()

---

