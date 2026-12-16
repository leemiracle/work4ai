<!-- source: DeepWiki mcp.deepwiki.com · repo fastai/fastai · extra page Text Data Processing · fetched 2026-11-19 -->

# Text Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastai/text/core.py](fastai/text/core.py)
- [fastai/text/data.py](fastai/text/data.py)
- [nbs/30_text.core.ipynb](nbs/30_text.core.ipynb)
- [nbs/31_text.data.ipynb](nbs/31_text.data.ipynb)

</details>



This document explains how fastai processes text data for natural language processing (NLP) tasks. It covers the complete pipeline from raw text preprocessing to creating model-ready tensors, including tokenization, numericalization, and data loading mechanisms. For information about language modeling and text classification models, see [Natural Language Processing](#3.2).

## Overview of Text Data Processing

Text data processing in fastai follows a structured pipeline that transforms raw text into numerical representations suitable for deep learning models. This process involves several key steps implemented across core and data modules.

```mermaid
flowchart LR
    raw["Raw Text"] --> preprocess["Text Preprocessing\n(defaults.text_proc_rules)"]
    preprocess --> tokenize["Tokenization\n(TokenizeWithRules / SpacyTokenizer)"]
    tokenize --> numericaliz["Numericalization\n(Numericalize / make_vocab)"]
    numericaliz --> batch["Batching & Padding\n(LMDataLoader / SortedDL / Pad_Input)"]
    batch --> model["Model-Ready Tensors\n(TensorText / LMTensorText)"]
```
Sources: [fastai/text/data.py:1-149](), [fastai/text/core.py:1-110]()

## Text Preprocessing and Special Tokens

### Special Tokens

Fastai defines several special tokens (`UNK`, `PAD`, `BOS`, `EOS`, `FLD`, `TK_REP`, `TK_WREP`, `TK_UP`, `TK_MAJ`) in `fastai/text/core.py` that serve specific control and tokenization roles:

```python
UNK, PAD, BOS, EOS, FLD, TK_REP, TK_WREP, TK_UP, TK_MAJ = "xxunk xxpad xxbos xxeos xxfld xxrep xxwrep xxup xxmaj".split()
```

- `UNK` (`xxunk`) - Unknown token for words not in the vocabulary
- `PAD` (`xxpad`) - Padding token for uniform sequence length
- `BOS` (`xxbos`) - Beginning of sequence marker
- `EOS` (`xxeos`) - End of sequence marker
- `FLD` (`xxfld`) - Field separator for multi-field texts
- `TK_REP` (`xxrep`) - Token for repeated characters
- `TK_WREP` (`xxwrep`) - Token for repeated words
- `TK_UP` (`xxup`) - Token marking uppercase text
- `TK_MAJ` (`xxmaj`) - Token marking capitalized text

Sources: [nbs/30_text.core.ipynb:95-98](), [fastai/text/core.py:24-25]()

### Preprocessing Rules

The library includes several preprocessing functions applied to texts before tokenization, stored in `defaults.text_proc_rules`:

- `fix_html` - Cleans HTML entities and special characters [fastai/text/core.py:66-71]()
- `replace_rep` - Replaces character repetitions with tokens [fastai/text/core.py:47-52]()
- `replace_wrep` - Replaces word repetitions with tokens [fastai/text/core.py:58-63]()
- `spec_add_spaces` - Adds spaces around special characters (`/`, `#`, `\`) [fastai/text/core.py:33-35]()
- `rm_useless_spaces` - Removes redundant spaces [fastai/text/core.py:40-42]()
- `replace_all_caps` - Handles ALL CAPS text [fastai/text/core.py:77-82]()
- `replace_maj` - Handles Capitalized text [fastai/text/core.py:88-93]()
- `lowercase` - Converts text to lowercase and adds sequence markers [fastai/text/core.py:96-98]()

Sources: [nbs/30_text.core.ipynb:106-110](), [fastai/text/core.py:106-110]()

## Tokenization

Tokenization is the process of splitting text into individual tokens. Fastai wraps tokenizers using `TokenizeWithRules` [fastai/text/core.py:135-144]().

### Tokenizer Types and Code Entities

```mermaid
classDiagram
    class Transform {
        +encodes()
        +decodes()
    }
    
    class Tokenizer {
        +from_df(text_cols)
        +from_folder(path)
        +setups(dsets)
        +encodes(o)
        +decodes(o)
        +get_lengths(items)
    }
    
    class BaseTokenizer {
        +__init__(split_char)
        +__call__(items)
    }
    
    class SpacyTokenizer {
        +__init__(lang, special_toks, buf_sz)
        +__call__(items)
    }
    
    class SentencePieceTokenizer {
        +__init__(lang, special_toks, sp_model)
        +train(raw_text_path)
        +setup(items, rules)
        +__call__(items)
    }
    
    class TokenizeWithRules {
        +__init__(tok, rules, post_rules)
        +__call__(batch)
    }
    
    Transform <|-- Tokenizer
    Tokenizer ..> BaseTokenizer: uses
    Tokenizer ..> SpacyTokenizer: uses
    Tokenizer ..> SentencePieceTokenizer: uses
    TokenizeWithRules --> BaseTokenizer: wraps
    TokenizeWithRules --> SpacyTokenizer: wraps
    TokenizeWithRules --> SentencePieceTokenizer: wraps
    
    note for SpacyTokenizer "Aliased as WordTokenizer"
    note for SentencePieceTokenizer "Aliased as SubwordTokenizer"
```
Sources: [fastai/text/core.py:112-144](), [fastai/text/core.py:118-132]()

#### Base Tokenizer and SpacyTokenizer

- `BaseTokenizer`: The simplest tokenizer that splits text on spaces [fastai/text/core.py:112-115]().
- `SpacyTokenizer` (aliased as `WordTokenizer`): Uses spaCy for language-specific word-level tokenization [fastai/text/core.py:118-132]().

Sources: [fastai/text/core.py:112-132]()

#### TokenizeWithRules

`TokenizeWithRules` wraps a tokenizer instance, applying `rules` before tokenization and `post_rules` afterwards [fastai/text/core.py:135-144]().

Sources: [fastai/text/core.py:135-144]()

## Numericalization

After tokenization, tokens are converted to integers via the vocabulary mapping.

### Vocabulary Building

The `make_vocab` function creates a vocabulary from token `Counter` objects [fastai/text/data.py:20-28]():

```python
def make_vocab(count, min_freq=3, max_vocab=60000, special_toks=None):
    "Create a vocab of `max_vocab` size from `Counter` `count` with items present more than `min_freq`"
    vocab = [o for o,c in count.most_common(max_vocab) if c >= min_freq]
    special_toks = ifnone(special_toks, defaults.text_spec_tok)
    for o in reversed(special_toks): #Make sure all special tokens are in the vocab
        if o in vocab: vocab.remove(o)
        vocab.insert(0, o)
    vocab = vocab[:max_vocab]
    return vocab + [f'xxfake' for i in range(0, 8-len(vocab)%8)]
```
The resulting vocabulary size is always a multiple of 8 (padded with `xxfake`) for performance optimization with mixed precision training [nbs/31_text.data.ipynb:135-139]().

Sources: [fastai/text/data.py:20-28](), [nbs/31_text.data.ipynb:135-139]()

### Numericalize Transform

The `Numericalize` transform maps token strings to integer IDs and vice versa [fastai/text/data.py:38-54]():

```python
class Numericalize(Transform):
    "Reversible transform of tokenized texts to numericalized ids"
    def __init__(self, vocab=None, min_freq=3, max_vocab=60000, special_toks=None):
        store_attr('vocab,min_freq,max_vocab,special_toks')
        self.o2i = None if vocab is None else defaultdict(int, {v:k for k,v in enumerate(vocab)})

    def setups(self, dsets):
        if dsets is None: return
        if self.vocab is None:
            count = dsets.counter if getattr(dsets, 'counter', None) is not None else Counter(p for o in dsets for p in o)
            if self.special_toks is None and hasattr(dsets, 'special_toks'):
                self.special_toks = dsets.special_toks
            self.vocab = make_vocab(count, min_freq=self.min_freq, max_vocab=self.max_vocab, special_toks=self.special_toks)
            self.o2i = defaultdict(int, {v:k for k,v in enumerate(self.vocab) if v != 'xxfake'})

    def encodes(self, o): return TensorText(tensor([self.o2i[o_] for o_ in o]))
    def decodes(self, o): return L(self.vocab[o_] for o_ in o)
```
Encodes outputs into `TensorText` semantic tensor types [fastai/text/data.py:31-35]().

Sources: [fastai/text/data.py:38-54]()

## Data Loading for Text Models

Fastai provides specialized data loaders and tensor subclasses for NLP tasks.

### Types of Text Data Loaders and Tensor Classes

```mermaid
flowchart TD
    TfmdDL["TfmdDL"] --> LMDataLoader["LMDataLoader"]
    TfmdDL --> SortedDL["SortedDL"]
    
    subgraph "Language Modeling"
        LMDataLoader -- "Uses" --> LMTensorText["LMTensorText"]
    end
    
    subgraph "Text Classification"
        SortedDL -- "Uses" --> TensorText["TensorText"]
        Pad_Input["Pad_Input / pad_input"] -- "Pads batch items" --> SortedDL
    end
```
Sources: [fastai/text/data.py:31-35](), [fastai/text/data.py:76-112](), [fastai/text/data.py:129-148]()

### Language Modeling DataLoader

`LMDataLoader` prepares continuous streams of tokens for language models [fastai/text/data.py:76-112]():

```python
class LMDataLoader(TfmdDL):
    "A `DataLoader` suitable for language modeling"
    def __init__(self, dataset, lens=None, cache=2, bs=64, seq_len=72, num_workers=0, **kwargs):
        # Implementation chunks corpus into batch streams
```
It organizes texts into batch streams of size `bs` and sequence length `seq_len`, returning `txt[:-1]` as inputs and `txt[1:]` as targets [fastai/text/data.py:99-105]().

Sources: [fastai/text/data.py:76-112]()

### Padding Mechanisms

`Pad_Input` handles padding variable-length sequences for classification tasks [fastai/text/data.py:129-148](). It pads fields up to the maximum length in the batch using `pad_idx` (default `1`, corresponding to `PAD`).

Sources: [fastai/text/data.py:129-148]()

## Complete Text Processing Pipeline

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        raw[Raw Documents]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        rules[defaults.text_proc_rules]
        tok[SpacyTokenizer / TokenizeWithRules]
        vocab[make_vocab]
        num[Numericalize]
        tensor[TensorText / LMTensorText]
        dl[LMDataLoader / SortedDL]
    end

    raw --> rules
    rules --> tok
    tok --> vocab
    vocab --> num
    num --> tensor
    tensor --> dl
```
Sources: [fastai/text/core.py:106-110](), [fastai/text/core.py:118-144](), [fastai/text/data.py:20-54](), [fastai/text/data.py:76-112]()

---

