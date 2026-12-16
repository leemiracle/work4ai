<!-- source: DeepWiki mcp.deepwiki.com · repo hankcs/HanLP · page 5 Pre-trained Models · fetched 2026-11-19 -->

# Pre-trained Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/hanlp/pretrained/word2vec.md](docs/api/hanlp/pretrained/word2vec.md)
- [docs/references.bib](docs/references.bib)
- [hanlp/components/amr/seq2seq/evaluation.py](hanlp/components/amr/seq2seq/evaluation.py)
- [hanlp/layers/embeddings/fast_text.py](hanlp/layers/embeddings/fast_text.py)
- [hanlp/layers/embeddings/util.py](hanlp/layers/embeddings/util.py)
- [hanlp/layers/embeddings/word2vec.py](hanlp/layers/embeddings/word2vec.py)
- [hanlp/pretrained/amr.py](hanlp/pretrained/amr.py)
- [hanlp/pretrained/ner.py](hanlp/pretrained/ner.py)
- [hanlp/pretrained/pos.py](hanlp/pretrained/pos.py)
- [hanlp/pretrained/sdp.py](hanlp/pretrained/sdp.py)
- [hanlp/pretrained/srl.py](hanlp/pretrained/srl.py)
- [hanlp/pretrained/tok.py](hanlp/pretrained/tok.py)
- [hanlp/pretrained/word2vec.py](hanlp/pretrained/word2vec.py)
- [hanlp/utils/component_util.py](hanlp/utils/component_util.py)
- [plugins/hanlp_demo/hanlp_demo/zh/demo_amr.py](plugins/hanlp_demo/hanlp_demo/zh/demo_amr.py)
- [plugins/hanlp_demo/hanlp_demo/zh/demo_word2vec.py](plugins/hanlp_demo/hanlp_demo/zh/demo_word2vec.py)
- [plugins/hanlp_demo/hanlp_demo/zh/tf/demo_fasttext.py](plugins/hanlp_demo/hanlp_demo/zh/tf/demo_fasttext.py)

</details>



HanLP provides a comprehensive collection of pre-trained models for various NLP tasks across multiple languages, with a focus on Chinese and English. This page documents the available models and explains how to use them with the HanLP framework. For information about the component architecture that powers these models, see [Core Architecture](#2) and [Component System](#2.1).

## Model Management System

HanLP implements a sophisticated system for managing, distributing, and loading pre-trained models. When you call `hanlp.load()` with a model identifier, the system:

1. Resolves the model identifier to a URL or local path
2. Downloads the model if needed and caches it locally
3. Loads the model's metadata (from `meta.json` or `config.json`)
4. Instantiates the appropriate component class
5. Initializes the model with its pre-trained weights

```mermaid
graph TD
    subgraph "User Interface"
        HanLPLoad["hanlp.load(id)"]
    end
    
    subgraph "Model Resolution & Loading"
        ComponentUtil["component_util.py"]
        MetaFile["meta.json/config.json"]
        MetaFile -- "specifies" --> ComponentClass["Component Class"]
        PretrainedURLs["Pretrained Model URLs"]
    end
    
    subgraph "Resource Management"
        IOUtil["IO Utilities"]
        ResourceCache["Local Cache (~/.hanlp)"]
        RemoteResources["Remote Resources"]
    end
    
    HanLPLoad --> ComponentUtil
    ComponentUtil --> MetaFile
    ComponentUtil --> PretrainedURLs
    PretrainedURLs --> IOUtil
    IOUtil --> ResourceCache
    IOUtil --> RemoteResources
    
    ComponentUtil --> ComponentClass
    ComponentClass --> ModelInstance["Pre-trained Model"]
    
    ModelInstance --> UserApplication["User Application"]
```

Sources: [hanlp/utils/component_util.py:15-186]()

The model loading system is implemented in `component_util.py`, with the `load_from_meta_file` function handling the loading process. Models are stored in a remote repository and automatically downloaded when needed.

## Categories of Pre-trained Models

HanLP provides models for various NLP tasks, organized by their function:

```mermaid
graph TD
    subgraph "Pre-trained Models"
        WordEmbeddings["Word Embeddings"]
        TokenizationModels["Tokenization Models"]
        POSModels["POS Tagging Models"]
        NERModels["NER Models"]
        SDP["Semantic Dependency Parsing"]
        SRL["Semantic Role Labeling"]
        AMR["Abstract Meaning Representation"]
    end
    
    WordEmbeddings --> Word2Vec["Word2Vec Models"]
    WordEmbeddings --> FastText["FastText Models"]
    
    TokenizationModels --> ConvModels["Convolutional Models"]
    TokenizationModels --> TransformerModels["Transformer Models"]
    
    TransformerModels --> BERT["BERT-based"]
    TransformerModels --> ALBERT["ALBERT-based"]
    TransformerModels --> ELECTRA["ELECTRA-based"]
    TransformerModels --> MiniLM["MiniLM-based"]
    
    NERModels --> NERBERT["BERT-based NER"]
    NERModels --> NERALBERT["ALBERT-based NER"]
    NERModels --> NERELECTRA["ELECTRA-based NER"]
```

Sources: [hanlp/pretrained/tok.py](), [hanlp/pretrained/pos.py](), [hanlp/pretrained/ner.py](), [hanlp/pretrained/sdp.py](), [hanlp/pretrained/word2vec.py](), [hanlp/pretrained/amr.py](), [hanlp/pretrained/srl.py]()

### Word Embeddings

Word embeddings map words to dense vector representations that capture semantic relationships. HanLP provides two types of word embeddings:

#### Word2Vec Models

HanLP supports various Word2Vec models through the `Word2VecEmbeddingComponent` class:

| Model ID | Description |
|----------|-------------|
| `CONVSEG_W2V_NEWS_TENSITE_WORD_PKU` | Word embeddings trained on news corpus for PKU segmentation |
| `CONVSEG_W2V_NEWS_TENSITE_WORD_MSR` | Word embeddings trained on news corpus for MSR segmentation |
| `TENCENT_AILAB_EMBEDDING_SMALL_200` | Tencent AI Lab embeddings (small vocab, 200 dims) |
| `TENCENT_AILAB_EMBEDDING_LARGE_200` | Tencent AI Lab embeddings (large vocab, 200 dims) |
| `MERGE_SGNS_BIGRAM_CHAR_300_ZH` | Skip-Gram with Negative Sampling embeddings (300 dims) |
| `RADICAL_CHAR_EMBEDDING_100` | Character embeddings enhanced with radical information |

Sources: [hanlp/pretrained/word2vec.py](), [hanlp/layers/embeddings/word2vec.py:175-302]()

#### FastText Models

FastText extends Word2Vec by incorporating subword information:

```python
import hanlp
fasttext = hanlp.load('FASTTEXT_EMBEDDINGS_PATH')
vector = fasttext('单词')
```

Sources: [hanlp/layers/embeddings/fast_text.py:90-108]()

### Tokenization Models

HanLP provides various models for word segmentation (tokenization), particularly for Chinese:

| Model ID | Description | Performance |
|----------|-------------|-------------|
| `SIGHAN2005_PKU_CONVSEG` | Conv model trained on SIGHAN2005 PKU dataset | - |
| `SIGHAN2005_MSR_CONVSEG` | Conv model trained on SIGHAN2005 MSR dataset | - |
| `LARGE_ALBERT_BASE` | ALBERT model trained on large corpus | - |
| `COARSE_ELECTRA_SMALL_ZH` | Electra small model (coarse-grained) | P: 98.34% R: 98.38% F1: 98.36% |
| `FINE_ELECTRA_SMALL_ZH` | Electra small model (fine-grained) | P: 98.14% R: 98.07% F1: 98.11% |
| `UD_TOK_MMINILMV2L6` | mMiniLMv2 L6 (130 languages) | P: 94.99% R: 94.74% F1: 94.86% |
| `UD_TOK_MMINILMV2L12` | mMiniLMv2 L12 (130 languages) | P: 95.41% R: 95.25% F1: 95.33% |

Sources: [hanlp/pretrained/tok.py]()

### POS Tagging Models

Part-of-speech tagging models assign grammatical categories to words:

| Model ID | Description | Accuracy |
|----------|-------------|----------|
| `CTB5_POS_RNN` | BiLSTM model trained on CTB5 | - |
| `CTB5_POS_RNN_FASTTEXT_ZH` | BiLSTM with FastText for Chinese | - |
| `CTB9_POS_ALBERT_BASE` | ALBERT model trained on CTB9 | - |
| `CTB9_POS_ELECTRA_SMALL` | Electra small model trained on CTB9 | 96.26% |
| `C863_POS_ELECTRA_SMALL` | Electra small model on Chinese 863 corpus | 95.19% |
| `PKU_POS_ELECTRA_SMALL` | Electra small model on PKU corpus | 97.55% |

Sources: [hanlp/pretrained/pos.py]()

### Named Entity Recognition Models

NER models identify entities such as people, organizations, and locations:

| Model ID | Description | Performance |
|----------|-------------|-------------|
| `MSRA_NER_BERT_BASE_ZH` | BERT model on MSRA (3 entity types) | - |
| `MSRA_NER_ALBERT_BASE_ZH` | ALBERT model on MSRA (3 entity types) | - |
| `MSRA_NER_ELECTRA_SMALL_ZH` | Electra small on MSRA (26 entity types) | F1: 95.16 |
| `CONLL03_NER_BERT_BASE_CASED_EN` | BERT model on CoNLL03 for English | - |

Sources: [hanlp/pretrained/ner.py]()

### Semantic Dependency Parsing Models

SDP models analyze the semantic relationships between words:

| Model ID | Description | Performance |
|----------|-------------|-------------|
| `SEMEVAL16_NEWS_BIAFFINE_ZH` | Biaffine SDP on SemEval16 news | - |
| `SEMEVAL16_TEXT_BIAFFINE_ZH` | Biaffine SDP on SemEval16 text | - |
| `SEMEVAL16_ALL_ELECTRA_SMALL_ZH` | Electra small on SemEval16 | UF: 83.03% LF: 72.58% |
| `SEMEVAL15_PAS_BIAFFINE_EN` | Biaffine SDP on SemEval15 PAS | - |

Sources: [hanlp/pretrained/sdp.py]()

### Semantic Role Labeling Models

SRL models identify semantic roles of arguments in relation to predicates:

| Model ID | Description | Performance |
|----------|-------------|-------------|
| `CPB3_SRL_ELECTRA_SMALL` | Electra small model on CPB3 dataset | P: 75.87% R: 76.24% F1: 76.05% |

Sources: [hanlp/pretrained/srl.py]()

### Abstract Meaning Representation Models

AMR models map sentences to graph-based semantic representations:

| Model ID | Description | Performance |
|----------|-------------|-------------|
| `AMR3_SEQ2SEQ_BART_LARGE` | Seq2seq BART large on AMR 3.0 | Smatch F1: 83.30% |
| `AMR3_GRAPH_PRETRAIN_PARSER` | BART with graph pre-training | Smatch F1: 84.0% |
| `MRP2020_AMR_ENG_ZHO_XLM_BASE` | Multilingual parser (EN/ZH) | - |
| `MRP2020_AMR_ZHO_MENGZI_BASE` | Chinese parser with Mengzi BERT | F1: 84.11% (dev) |

Sources: [hanlp/pretrained/amr.py]()

## Working with Pre-trained Models

### Basic Model Loading and Usage

Pre-trained models are loaded with the `hanlp.load()` function:

```python
import hanlp
model = hanlp.load(hanlp.pretrained.tok.SIGHAN2005_PKU_CONVSEG)
result = model('我爱北京天安门')
```

### Working with Word Embeddings

Word embeddings have special functionalities for similarity computation:

```python
import hanlp
import torch

# Load a pre-trained Word2Vec model
word2vec = hanlp.load(hanlp.pretrained.word2vec.CONVSEG_W2V_NEWS_TENSITE_WORD_PKU)

# Get embedding vector for a word
vec = word2vec('先进')

# Compute similarity between words
similarity = torch.nn.functional.cosine_similarity(word2vec('先进'), word2vec('优秀'), dim=0)
print(similarity)  # High value for similar words

# Find most similar words
similar_words = word2vec.most_similar('上海')

# Handle OOV (out-of-vocabulary) words using doc2vec mode
similar_to_oov = word2vec.most_similar('非常寒冷', doc2vec=True)

# Process short text in doc2vec mode
similar_to_text = word2vec.most_similar('国家图书馆推出2022年春节主题活动', doc2vec=True)
```

Sources: [plugins/hanlp_demo/hanlp_demo/zh/demo_word2vec.py]()

### Multilingual AMR Parsing

AMR models support multiple languages:

```python
import hanlp

# Load multilingual AMR parser
parser = hanlp.load(hanlp.pretrained.amr.MRP2020_AMR_ENG_ZHO_XLM_BASE)

# Parse Chinese sentence
chinese_amr = parser(["男孩", "希望", "女孩", "相信", "他", "。"])

# Parse English sentence (with lemmas for better performance)
english_amr = parser([('The', 'the'), ('boy', 'boy'), ('wants', 'want'), 
                     ('the', 'the'), ('girl', 'girl'), ('to', 'to'),
                     ('believe', 'believe'), ('him', 'he'), ('.', '.')], 
                    language='eng')
```

Sources: [plugins/hanlp_demo/hanlp_demo/zh/demo_amr.py](), [hanlp/components/amr/seq2seq/evaluation.py]()

## Model Resource Management

HanLP's resource management system automatically:

1. Downloads models when first used
2. Caches them locally (typically in `~/.hanlp`)
3. Reuses cached versions in future runs

The implementation in `component_util.py` handles:
- Resolving model identifiers to URLs
- Downloading models from remote repositories
- Loading model configuration from meta files
- Instantiating the appropriate component classes

When version conflicts occur, the system detects them and provides guidance to resolve the issue.

Sources: [hanlp/utils/component_util.py:77-186]()

This overview provides information about the pre-trained models available in HanLP. For task-specific models and their detailed capabilities, refer to the corresponding wiki pages for specific tasks like [Multi-Task Learning](#3) or [Transformer-Based Components](#4).

---

