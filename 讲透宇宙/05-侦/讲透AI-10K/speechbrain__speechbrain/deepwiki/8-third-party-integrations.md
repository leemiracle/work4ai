<!-- source: DeepWiki mcp.deepwiki.com · repo speechbrain/speechbrain · page 8 Third-Party Integrations · fetched 2026-11-19 -->

# Third-Party Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conftest.py](conftest.py)
- [docs/conf.py](docs/conf.py)
- [docs/coverage.md](docs/coverage.md)
- [docs/docs-requirements.txt](docs/docs-requirements.txt)
- [docs/index.rst](docs/index.rst)
- [speechbrain/__init__.py](speechbrain/__init__.py)
- [speechbrain/integrations/README.md](speechbrain/integrations/README.md)
- [speechbrain/integrations/__init__.py](speechbrain/integrations/__init__.py)
- [speechbrain/integrations/alignment/__init__.py](speechbrain/integrations/alignment/__init__.py)
- [speechbrain/integrations/alignment/ctc_seg.py](speechbrain/integrations/alignment/ctc_seg.py)
- [speechbrain/integrations/audio_tokenizers/__init__.py](speechbrain/integrations/audio_tokenizers/__init__.py)
- [speechbrain/integrations/decoders/__init__.py](speechbrain/integrations/decoders/__init__.py)
- [speechbrain/integrations/huggingface/__init__.py](speechbrain/integrations/huggingface/__init__.py)
- [speechbrain/integrations/models/__init__.py](speechbrain/integrations/models/__init__.py)
- [speechbrain/integrations/numba/README.md](speechbrain/integrations/numba/README.md)
- [speechbrain/integrations/numba/__init__.py](speechbrain/integrations/numba/__init__.py)
- [speechbrain/integrations/numba/transducer_loss.py](speechbrain/integrations/numba/transducer_loss.py)
- [speechbrain/nnet/loss/__init__.py](speechbrain/nnet/loss/__init__.py)
- [tests/.run-doctests.sh](tests/.run-doctests.sh)

</details>



## Purpose and Scope

The `speechbrain/integrations` package isolates optional-dependency wrappers and external library interfaces within SpeechBrain. Because complex toolkits such as HuggingFace Transformers, k2, Numba, and various audio tokenizers or NLP metrics require specialized or heavy external libraries, SpeechBrain encapsulates them under `speechbrain.integrations` [speechbrain/__init__.py:30-36](). This modular design ensures that core training loops, tensor operations, and standard recipes remain lightweight and functional even when optional third-party packages are absent.

This page serves as a high-level parent overview of the third-party integration infrastructure. For detailed API specifications, internal wrapper logic, and advanced configuration, please consult the respective child pages.

Sources: [speechbrain/__init__.py:30-36](), [conftest.py:13-14]()

---

## Integration Ecosystem Architecture

The following diagram maps the natural language domains of third-party dependencies to their corresponding code entities within `speechbrain/integrations`.

```mermaid
flowchart TB
    subgraph NaturalLanguageSpace["Natural Language Integration Domains"]
        HFDomain["HuggingFace Transformers & LLMs"]
        SSLDomain["Self-Supervised Pretraining"]
        TokenizerDomain["Audio Tokenizers & Codecs"]
        GraphDomain["k2 FSA & Lattice Decoding"]
        NumbaDomain["Numba CUDA Transducer Loss"]
        NLPDir["NLP Metrics & Embeddings"]
    end

    subgraph CodeEntitySpace["Code Entity Space (speechbrain/integrations)"]
        HFInterface["speechbrain.integrations.huggingface<br/>HFTransformersInterface"]
        Wav2Vec2Mod["speechbrain.integrations.huggingface.wav2vec2<br/>Wav2Vec2, Wav2Vec2Pretrain"]
        AudioTok["speechbrain.integrations.audio_tokenizers<br/>SpeechTokenizer, WavTokenizer"]
        K2FSA["speechbrain.integrations.k2_fsa<br/>Graph compiler & lattice decoders"]
        NumbaLoss["speechbrain.integrations.numba.transducer_loss<br/>cu_kernel_forward()"]
        NLPMetrics["speechbrain.integrations.nlp<br/>BLEU, BERTScore, SemDist"]
    end

    HFDomain --> HFInterface
    SSLDomain --> Wav2Vec2Mod
    TokenizerDomain --> AudioTok
    GraphDomain --> K2FSA
    NumbaDomain --> NumbaLoss
    NLPDir --> NLPMetrics
```

Sources: [speechbrain/__init__.py:30-67](), [speechbrain/integrations/numba/transducer_loss.py:40-115]()

---

## 8.1 HuggingFace Model Wrappers

SpeechBrain provides unified integration wrappers for HuggingFace Transformers, enabling seamless loading, freezing, and fine-tuning of pretrained models such as `wav2vec2`, `HuBERT`, `WavLM`, `Whisper`, `w2v-BERT`, `mBART`, `NLLB`, `LLaMA`, `GPT`, `LaBSE`, and word embedding models. 

The base interface `HFTransformersInterface` handles automatic source detection, configuration overrides, and state dictionary adaptation between HuggingFace format and SpeechBrain conventions.

For detailed information, code structures, and configuration examples, see [HuggingFace Model Wrappers](#8.1).

Sources: [speechbrain/__init__.py:30-36](), [speechbrain/integrations/huggingface/__init__.py:1-5]()

---

## 8.2 Self-Supervised Models and Pretraining

The self-supervised learning (SSL) integration package contains pretraining lobes, contrastive loss utilities, quantisers, and wrapper classes for frameworks like fairseq. These components support training speech representations from scratch or fine-tuning existing self-supervised checkpoints.

Key modules include wav2vec2 and BEST-RQ pretraining lobes, weighted SSL aggregators, and specialized SSL training recipes.

For detailed information, see [Self-Supervised Models and Pretraining](#8.2).

Sources: [conftest.py:21-22](), [speechbrain/integrations/models/__init__.py:1-3]()

---

## 8.3 Discrete Audio Tokenizers and Codecs

SpeechBrain integrates discrete audio tokenization and neural audio compression packages, including `SpeechTokenizer`, `WavTokenizer`, `DAC`, `EnCodec`, `Vocos`, and `FocalCodec`. These tools convert continuous speech waveforms into discrete token sequences or compressed representations suitable for generative modeling, speech synthesis, and neural codecs.

For detailed information regarding quantization pipelines and tokenizer wrappers, see [Discrete Audio Tokenizers and Codecs](#8.3).

Sources: [conftest.py:17](), [speechbrain/integrations/audio_tokenizers/__init__.py:1-3]()

---

## 8.4 k2 FSA, NLP and Other Integrations

Advanced graph compilation, decoding, and evaluation utilities are isolated in specialized integration modules:
- **k2 FSA**: Integrates the `k2` graph compiler for advanced finite-state automaton operations, lattice decoding, and lexicon compilation [conftest.py:13]().
- **Numba Transducer Loss**: Provides CUDA-accelerated forward-backward kernels for Transducer loss via Numba [speechbrain/integrations/numba/transducer_loss.py:40-117]().
- **NLP Metrics**: Includes evaluation wrappers for BLEU, BERTScore, SemDist, and bgeM3 embeddings.
- **HDF5 Caching**: Streamlines cached feature loading and large-scale data storage.

For detailed information on these advanced tools, see [k2 FSA, NLP and Other Integrations](#8.4).

Sources: [speechbrain/__init__.py:58-66](), [speechbrain/integrations/numba/transducer_loss.py:40-117](), [conftest.py:13]()

---

