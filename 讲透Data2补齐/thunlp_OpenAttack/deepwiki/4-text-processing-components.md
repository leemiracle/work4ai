<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/OpenAttack · page 4 Text Processing Components · fetched 2026-11-22 -->

# Text Processing Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yaml](.github/workflows/test.yaml)
- [OpenAttack/data/glove.py](OpenAttack/data/glove.py)
- [OpenAttack/data/nltk_perceptron_pos_tagger.py](OpenAttack/data/nltk_perceptron_pos_tagger.py)
- [OpenAttack/data/nltk_senttokenizer.py](OpenAttack/data/nltk_senttokenizer.py)
- [OpenAttack/data/nltk_wordnet.py](OpenAttack/data/nltk_wordnet.py)
- [OpenAttack/data/nltk_wordnet_delemma.py](OpenAttack/data/nltk_wordnet_delemma.py)
- [OpenAttack/data/scpn.py](OpenAttack/data/scpn.py)
- [OpenAttack/data/stanford_ner.py](OpenAttack/data/stanford_ner.py)
- [OpenAttack/data/stanford_parser.py](OpenAttack/data/stanford_parser.py)
- [test/run_test.py](test/run_test.py)
- [test/test_default_text_processor.py](test/test_default_text_processor.py)
- [test/test_meta_classifier.py](test/test_meta_classifier.py)

</details>



This document details the text processing subsystems within OpenAttack that are used across different attack strategies. These components provide fundamental natural language processing capabilities crucial for implementing adversarial text attacks. For information about word and character substitution specifically, see [Word and Character Substitution](#4.1). For details on multilingual support, see [Multilingual Support](#4.2).

## Overview

The text processing components in OpenAttack form the foundation for analyzing, transforming, and manipulating text during the attack process. These components bridge the gap between raw text and the structured representations needed by attack algorithms.

```mermaid
graph TD
    subgraph "Text Processing Components"
        direction LR
        Tokenizers["Tokenizers"] --> SentTokenizer["Sentence Tokenizer"]
        Tokenizers --> WordTokenizer["Word Tokenizer (PunctTokenizer)"]
        
        LemmaTools["Lemmatization Tools"] --> Lemmatizer["WordNet Lemmatizer"]
        LemmaTools --> Delemmatizer["Delemmatizer"]
        
        POS["POS Tagging"] --> POSTagger["NLTK Perceptron POS Tagger"]
        
        SyntaxTools["Syntactic Analysis"] --> Parser["Stanford Parser"]
        SyntaxTools --> NER["Stanford NER"]
        
        WordRep["Word Representations"] --> WordVectors["Word Embeddings (GloVe)"]
    end
    
    Attackers["Attack Strategies"] --> Tokenizers
    Attackers --> LemmaTools
    Attackers --> POS
    Attackers --> SyntaxTools
    Attackers --> WordRep
```

Sources: `OpenAttack/data/nltk_senttokenizer.py`, `OpenAttack/data/nltk_wordnet.py`, `OpenAttack/data/nltk_perceptron_pos_tagger.py`, `OpenAttack/data/stanford_parser.py`, `OpenAttack/data/stanford_ner.py`, `OpenAttack/data/glove.py`, `test/test_default_text_processor.py`

## Text Processing Workflow

The text processing components are used at various stages of the attack process, from preprocessing the input text to generating and evaluating adversarial examples.

```mermaid
sequenceDiagram
    participant A as "Attacker"
    participant T as "Text Processing"
    participant V as "Victim Model"
    
    A->>T: Tokenize input text
    T-->>A: Return tokens
    A->>T: Get POS tags
    T-->>A: Return tagged tokens
    A->>T: Obtain word embeddings
    T-->>A: Return word vectors
    
    loop For each potential modification
        A->>T: Generate alternatives (lemmas, synonyms)
        T-->>A: Return candidates
        A->>A: Create modified text
        A->>V: Evaluate modified text
        V-->>A: Return prediction
    end
```

Sources: `test/test_meta_classifier.py`, `test/test_default_text_processor.py`

## Tokenization

Tokenization is a fundamental preprocessing step that splits text into meaningful units (tokens) for further analysis.

### Sentence Tokenization

OpenAttack uses NLTK's Punkt sentence tokenizer to segment text into sentences.

```python
# Example usage of sentence tokenizer
from OpenAttack.data import DataManager
sentence_tokenizer = DataManager.load("TProcess.NLTKSentTokenizer")
sentences = sentence_tokenizer("This is the first sentence. This is the second one.")
# Returns: ["This is the first sentence.", "This is the second one."]
```

Sources: `OpenAttack/data/nltk_senttokenizer.py`

### Word Tokenization

The `PunctTokenizer` class provides word-level tokenization, breaking sentences into words and punctuation.

```python
# Example usage of PunctTokenizer
from OpenAttack.text_process.tokenizer import PunctTokenizer
tokenizer = PunctTokenizer()
tokens = tokenizer.tokenize("This is an apple.")
# Returns a list of token tuples (word, pos)
```

The output of tokenization includes both the token text and its position information, allowing for precise manipulation of specific words.

Sources: `test/test_default_text_processor.py`

## Lemmatization

Lemmatization reduces words to their base or dictionary form, which is useful for word substitution attacks.

### WordNet Lemmatizer

OpenAttack includes a WordNet-based lemmatizer that converts words to their base form based on their part of speech.

```python
# Example usage of WordnetLemmatimer
from OpenAttack.text_process.lemmatizer import WordnetLemmatimer
lemmatizer = WordnetLemmatimer()
base_form = lemmatizer.lemmatize("apples", "noun")  # Returns "apple"
```

### Delemmatization

The framework also provides delemmatization capabilities, which convert base forms back to inflected forms (e.g., singular to plural).

```python
# Example usage of delemmatization
from OpenAttack.text_process.lemmatizer import WordnetLemmatimer
lemmatizer = WordnetLemmatimer()
inflected_form = lemmatizer.delemmatize("apple", "noun")  # Returns "apples"
```

Sources: `OpenAttack/data/nltk_wordnet.py`, `OpenAttack/data/nltk_wordnet_delemma.py`, `test/test_default_text_processor.py`

## Syntactic Analysis

Syntactic analysis tools help understand sentence structure, which is crucial for maintaining grammatical correctness in adversarial examples.

### Part-of-Speech Tagging

The NLTK Perceptron POS Tagger assigns grammatical categories to words:

```python
# Example usage of POS tagger
from OpenAttack.data import DataManager
pos_tagger = DataManager.load("TProcess.NLTKPerceptronPosTagger")
tagged_words = pos_tagger(["I", "love", "apples"])
# Returns: [("I", "PRP"), ("love", "VBP"), ("apples", "NNS")]
```

### Constituency Parsing

For more complex syntactic analysis, OpenAttack includes the Stanford Parser:

```python
# Example usage of Stanford Parser
from OpenAttack.data import DataManager
parser = DataManager.load("TProcess.StanfordParser")
parse_tree = parser("The quick brown fox jumps over a lazy dog.")
```

### Named Entity Recognition

The Stanford NER tagger identifies named entities in text:

```python
# Example usage of Stanford NER
from OpenAttack.data import DataManager
ner_tagger = DataManager.load("TProcess.StanfordNER")
tagged_entities = ner_tagger(["John", "lives", "in", "New", "York"])
```

Sources: `OpenAttack/data/nltk_perceptron_pos_tagger.py`, `OpenAttack/data/stanford_parser.py`, `OpenAttack/data/stanford_ner.py`

## Word Representations

Word embeddings provide dense vector representations of words, capturing semantic relationships that are crucial for substitution-based attacks.

### GloVe Word Embeddings

OpenAttack incorporates GloVe (Global Vectors for Word Representation) embeddings:

```python
# Example usage of GloVe embeddings
from OpenAttack.data import DataManager
word_embeddings = DataManager.load("AttackAssist.GloVe")
vector = word_embeddings["apple"]  # Get vector for the word "apple"
similar_words = word_embeddings.nearest_neighbors("apple", 5)  # Find 5 most similar words
```

Sources: `OpenAttack/data/glove.py`

## Component Architecture

The text processing components in OpenAttack follow a modular design, with resources managed through the DataManager system.

```mermaid
classDiagram
    class DataManager {
        +load(name: str)
        +download(name: str)
    }
    
    class TextProcessor {
        <<Interface>>
    }
    
    class Tokenizer {
        +tokenize(text: str)
        +detokenize(tokens: list)
    }
    
    class PunctTokenizer {
        +tokenize(text: str)
        +detokenize(tokens: list)
    }
    
    class Lemmatizer {
        +lemmatize(word: str, pos: str)
        +delemmatize(word: str, pos: str)
    }
    
    class WordnetLemmatimer {
        +lemmatize(word: str, pos: str)
        +delemmatize(word: str, pos: str)
    }
    
    class WordEmbedding {
        +__getitem__(word: str)
        +nearest_neighbors(word: str, k: int)
    }
    
    TextProcessor <|-- Tokenizer
    TextProcessor <|-- Lemmatizer
    Tokenizer <|-- PunctTokenizer
    Lemmatizer <|-- WordnetLemmatimer
    
    DataManager --> TextProcessor: loads
    DataManager --> WordEmbedding: loads
```

Sources: `test/test_default_text_processor.py`, `OpenAttack/data/glove.py`

## Integration with Attack Strategies

Attack strategies use text processing components at various stages of the attack process. Here's how they typically integrate:

1. **Text Analysis**: Attackers first analyze the input text using tokenizers, POS taggers, and parsers to understand its structure.

2. **Importance Scoring**: Many attackers determine which words are most important to modify, often using word embeddings to assess semantic impact.

3. **Candidate Generation**: For substitution-based attacks, lemmatizers and word embeddings help generate candidate replacements that maintain semantic similarity.

4. **Adversarial Example Construction**: The modified text is constructed by carefully replacing tokens while maintaining grammatical correctness.

```mermaid
graph TD
    subgraph "Attack Strategy"
        A1["1. Input Text Analysis"] --> A2["2. Word Importance Ranking"]
        A2 --> A3["3. Candidate Generation"]
        A3 --> A4["4. Adversarial Example Construction"]
    end
    
    subgraph "Text Processing Components"
        T1["Tokenizers"]
        T2["POS Tagger"]
        T3["Parser"]
        T4["Lemmatizer"]
        T5["Word Embeddings"]
    end
    
    A1 --> T1
    A1 --> T2
    A1 --> T3
    
    A2 --> T5
    
    A3 --> T4
    A3 --> T5
    
    A4 --> T1
```

Sources: `test/test_meta_classifier.py`, `test/test_default_text_processor.py`

## Resource Management

Text processing components often require pre-trained models and resources, which are managed through the DataManager system. This provides a consistent interface for downloading and loading resources on demand.

| Component | Resource ID | Size | Description |
|-----------|-------------|------|-------------|
| Sentence Tokenizer | TProcess.NLTKSentTokenizer | 158.351KB | NLTK punkt sentence tokenizer |
| POS Tagger | TProcess.NLTKPerceptronPosTagger | 2.41MB | NLTK perceptron POS tagger model |
| WordNet | TProcess.NLTKWordNet | 10.283MB | WordNet lexical database |
| Delemmatizer | TProcess.NLTKWordNetDelemma | 1.752MB | Dictionary for delemmatization |
| Stanford Parser | TProcess.StanfordParser | 603.979MB | Stanford constituency parser |
| Stanford NER | TProcess.StanfordNER | 21.164MB | Stanford named entity recognizer |
| GloVe | AttackAssist.GloVe | 2.273GB | GloVe word embeddings |

Sources: `OpenAttack/data/nltk_senttokenizer.py`, `OpenAttack/data/nltk_perceptron_pos_tagger.py`, `OpenAttack/data/nltk_wordnet.py`, `OpenAttack/data/nltk_wordnet_delemma.py`, `OpenAttack/data/stanford_parser.py`, `OpenAttack/data/stanford_ner.py`, `OpenAttack/data/glove.py`

## Summary

The text processing components in OpenAttack provide essential NLP capabilities for implementing adversarial attacks. These components handle tokenization, part-of-speech tagging, lemmatization, syntactic analysis, and word representations, enabling attack strategies to understand and manipulate text effectively. The modular design and integration with the DataManager system make these components easy to use and extend.

---

