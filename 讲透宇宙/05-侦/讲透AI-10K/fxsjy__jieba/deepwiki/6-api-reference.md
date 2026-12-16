<!-- source: DeepWiki mcp.deepwiki.com · repo fxsjy/jieba · page 6 API Reference · fetched 2026-11-19 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jieba/__init__.py](jieba/__init__.py)
- [jieba/analyse/__init__.py](jieba/analyse/__init__.py)
- [jieba/posseg/__init__.py](jieba/posseg/__init__.py)

</details>



This document provides a comprehensive reference to the public interfaces of the jieba Chinese word segmentation library. It covers the core segmentation API, part-of-speech tagging functionality, keyword extraction methods, and tokenization capabilities for getting word positions.

For basic usage instructions and overview, see [Introduction & Overview](#1).

## Contents

- [Core API](#core-api)
- [Part-of-Speech Tagging API](#part-of-speech-tagging-api)
- [Keyword Extraction API](#keyword-extraction-api)
- [Tokenization API](#tokenization-api)
- [Parallel Processing API](#parallel-processing-api)

## Core API

The core API provides functionality for Chinese text segmentation using different modes and dictionary manipulation.

### Segmentation Functions

```mermaid
flowchart LR
    A["Input Text"] --> B["jieba.cut()"]
    B --> C1["cut_all=False (Default)"]
    B --> C2["cut_all=True (Full Mode)"]
    B --> C3["HMM=True/False"]
    B --> C4["use_paddle=True/False"]
    C1 --> D["Segmented Words"]
    C2 --> D
    C3 --> D
    C4 --> D
    E["jieba.cut_for_search()"] --> D
```

- **`jieba.cut(sentence, cut_all=False, HMM=True, use_paddle=False)`**
  - Segments a sentence into words
  - Parameters:
    - `sentence`: String to be segmented
    - `cut_all`: Boolean. If True, use full segmentation mode; if False (default), use accurate mode
    - `HMM`: Boolean. Whether to use Hidden Markov Model for unknown words
    - `use_paddle`: Boolean. Whether to use PaddlePaddle deep learning model for segmentation
  - Returns: A generator yielding segmented words

- **`jieba.lcut(sentence, cut_all=False, HMM=True, use_paddle=False)`**
  - Same as `cut()` but returns a list instead of a generator

- **`jieba.cut_for_search(sentence, HMM=True)`**
  - Provides finer segmentation for search engines
  - Also produces bigrams and trigrams for common words
  - Parameters:
    - `sentence`: String to be segmented
    - `HMM`: Boolean. Whether to use Hidden Markov Model
  - Returns: A generator yielding segmented words

- **`jieba.lcut_for_search(sentence, HMM=True)`**
  - Same as `cut_for_search()` but returns a list

Sources: [jieba/__init__.py:289-363]()

### Dictionary Management

```mermaid
flowchart TD
    A["Dictionary System"] --> B["Default Dictionary"]
    A --> C["User Dictionary"]
    
    B --> D["jieba.set_dictionary()"]
    C --> E["jieba.load_userdict()"]
    
    F["Word Management"] --> G["jieba.add_word()"]
    F --> H["jieba.del_word()"]
    F --> I["jieba.suggest_freq()"]
```

- **`jieba.load_userdict(file_path)`**
  - Loads a user-defined dictionary to improve segmentation accuracy
  - Parameters:
    - `file_path`: Path to user dictionary file or a file-like object
  - Dictionary format: Each line contains `word [frequency] [tag]`, with frequency and tag being optional

- **`jieba.add_word(word, freq=None, tag=None)`**
  - Adds a word to the dictionary
  - Parameters:
    - `word`: Word to add
    - `freq`: Word frequency (optional, calculated automatically if not provided)
    - `tag`: Part-of-speech tag (optional)

- **`jieba.del_word(word)`**
  - Removes a word from the dictionary
  - Parameters:
    - `word`: Word to remove

- **`jieba.suggest_freq(segment, tune=False)`**
  - Suggests word frequency to force the characters to be joined or separated
  - Parameters:
    - `segment`: Word or segment list
    - `tune`: Whether to adjust dictionary (default: False)
  - Returns: Suggested frequency

- **`jieba.set_dictionary(dictionary_path)`**
  - Sets the path of the dictionary
  - Parameters:
    - `dictionary_path`: Path to the new dictionary file

Sources: [jieba/__init__.py:374-516]()

## Part-of-Speech Tagging API

Part-of-speech tagging identifies the grammatical category of words in text.

```mermaid
flowchart LR
    A["Input Text"] --> B["jieba.posseg.cut()"]
    B --> C["HMM=True/False"]
    B --> D["use_paddle=True/False"]
    C --> E["Word/Tag Pairs"]
    D --> E
```

- **`jieba.posseg.cut(sentence, HMM=True, use_paddle=False)`**
  - Segments text and returns word-tag pairs
  - Parameters:
    - `sentence`: String to be segmented
    - `HMM`: Boolean. Whether to use Hidden Markov Model
    - `use_paddle`: Boolean. Whether to use PaddlePaddle model
  - Returns: A generator yielding `pair` objects

- **`jieba.posseg.lcut(sentence, HMM=True, use_paddle=False)`**
  - Same as `posseg.cut()` but returns a list

- **`jieba.posseg.pair`**
  - Class representing a word and its part-of-speech tag
  - Properties:
    - `word`: The word
    - `flag`: The part-of-speech tag
  - Methods:
    - `__str__`: Returns 'word/tag' format

### Common POS Tags

| Tag | Description |
|-----|-------------|
| n | Noun |
| v | Verb |
| a | Adjective |
| d | Adverb |
| m | Number |
| q | Measure word |
| r | Pronoun |
| p | Preposition |
| c | Conjunction |
| x | Non-lexeme character |
| eng | English word |

Sources: [jieba/posseg/__init__.py:44-310]()

## Keyword Extraction API

Keyword extraction identifies important words or terms from text.

```mermaid
flowchart TD
    A["Input Text"] --> B["Keyword Extraction"]
    B --> C1["jieba.analyse.extract_tags()"]
    B --> C2["jieba.analyse.textrank()"]
    C1 --> D["Keywords"]
    C2 --> D
    
    E["Configuration"] --> F1["jieba.analyse.set_stop_words()"]
    E --> F2["jieba.analyse.set_idf_path()"]
```

- **`jieba.analyse.extract_tags(sentence, topK=20, withWeight=False, allowPOS=())`**
  - Extracts keywords using TF-IDF algorithm
  - Parameters:
    - `sentence`: Text for keyword extraction
    - `topK`: Number of keywords to extract (default: 20)
    - `withWeight`: Whether to include weights (default: False)
    - `allowPOS`: Filter by part-of-speech tags
  - Returns: A list of keywords or (keyword, weight) tuples

- **`jieba.analyse.textrank(sentence, topK=20, withWeight=False, allowPOS=('ns', 'n', 'vn', 'v'))`**
  - Extracts keywords using TextRank algorithm
  - Parameters: Same as `extract_tags()`
  - Returns: A list of keywords or (keyword, weight) tuples

- **`jieba.analyse.set_stop_words(stop_words_path)`**
  - Sets stop words to be filtered in keyword extraction
  - Parameters:
    - `stop_words_path`: Path to stop words file

- **`jieba.analyse.set_idf_path(idf_path)`**
  - Sets custom IDF corpus path for TF-IDF
  - Parameters:
    - `idf_path`: Path to IDF file

Sources: [jieba/analyse/__init__.py:1-19]()

## Tokenization API

The tokenization API provides position information of the segmented words.

```mermaid
flowchart LR
    A["Input Text"] --> B["jieba.tokenize()"]
    B --> C1["mode=default"]
    B --> C2["mode=search"]
    C1 --> D["Word, Start, End"]
    C2 --> D
```

- **`jieba.tokenize(sentence, mode='default', HMM=True)`**
  - Segments text and returns position information
  - Parameters:
    - `sentence`: String to be segmented
    - `mode`: 'default' or 'search'
    - `HMM`: Whether to use Hidden Markov Model
  - Returns: A generator yielding (word, start_pos, end_pos) tuples

Example:
```python
# Get position information for each word
for word, start, end in jieba.tokenize("我爱北京天安门"):
    print(word, start, end)
```

Sources: [jieba/__init__.py:476-507]()

## Parallel Processing API

For handling large volumes of text more efficiently with multi-processing.

```mermaid
flowchart TD
    A["Parallel Processing"] --> B["jieba.enable_parallel()"]
    A --> C["jieba.disable_parallel()"]
    B --> D["Multi-threaded Segmentation"]
    C --> E["Single-threaded Segmentation"]
```

- **`jieba.enable_parallel(processnum=None)`**
  - Enables parallel processing for `cut` and `cut_for_search`
  - Parameters:
    - `processnum`: Number of processes to use (default: CPU count)
  - Note: Only works on POSIX systems, not Windows

- **`jieba.disable_parallel()`**
  - Disables parallel processing and returns to single-thread mode

Sources: [jieba/__init__.py:590-619]()

## Tokenizer Class

For advanced users who need custom segmentation instances.

```mermaid
flowchart TD
    A["jieba.Tokenizer"] --> B["Initialize"]
    B --> C["tokenizer = jieba.Tokenizer(dictionary=None)"]
    A --> D["Methods"]
    D --> E["tokenizer.cut()"]
    D --> F["tokenizer.load_userdict()"]
    D --> G["tokenizer.add_word()"]
    D --> H["...other methods"]
```

- **`jieba.Tokenizer(dictionary=None)`**
  - Creates a new tokenizer instance
  - Parameters:
    - `dictionary`: Path to dictionary file (optional)

- **Methods**
  - The Tokenizer class provides the same methods as the global API but works on its instance
  - Useful when you need multiple segmentation instances with different dictionaries

Example:
```python
# Create a custom tokenizer with a specific dictionary
custom_tokenizer = jieba.Tokenizer("path/to/dict.txt")
custom_tokenizer.add_word("自定义词")
words = custom_tokenizer.cut("使用自定义词进行分词")
```

Sources: [jieba/__init__.py:53-516]()

## Usage Examples

Here are some comprehensive examples showing how to use jieba's API:

### Basic Segmentation
```python
import jieba

# Default mode
words = jieba.cut("我来到北京清华大学")
print("Default Mode: " + "/ ".join(words))

# Full mode
words = jieba.cut("我来到北京清华大学", cut_all=True)
print("Full Mode: " + "/ ".join(words))

# Search engine mode
words = jieba.cut_for_search("小明硕士毕业于中国科学院计算所")
print("Search Mode: " + "/ ".join(words))
```

### POS Tagging
```python
import jieba.posseg as pseg

# Segmentation with part-of-speech tags
words = pseg.cut("我爱北京天安门")
for word, flag in words:
    print(f"{word} {flag}")
```

### Keyword Extraction
```python
import jieba.analyse

# Extract keywords using TF-IDF
text = "中华人民共和国是一个多民族国家，中国共产党领导人民建设社会主义现代化国家"
keywords = jieba.analyse.extract_tags(text, topK=5, withWeight=True)
for keyword, weight in keywords:
    print(f"{keyword} {weight:.4f}")

# Extract keywords using TextRank
keywords = jieba.analyse.textrank(text, topK=5, withWeight=True)
for keyword, weight in keywords:
    print(f"{keyword} {weight:.4f}")
```

---

