<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/spacy-course · page 4 spaCy NLP Framework · fetched 2026-11-19 -->

# spaCy NLP Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapters/es/chapter1.md](chapters/es/chapter1.md)
- [chapters/es/slides/chapter1_01_introduction-to-spacy.md](chapters/es/slides/chapter1_01_introduction-to-spacy.md)
- [chapters/es/slides/chapter1_02_statistical-models.md](chapters/es/slides/chapter1_02_statistical-models.md)
- [chapters/es/slides/chapter1_03_rule-based-matching.md](chapters/es/slides/chapter1_03_rule-based-matching.md)
- [chapters/ja/chapter1.md](chapters/ja/chapter1.md)
- [chapters/ja/chapter2.md](chapters/ja/chapter2.md)
- [chapters/ja/chapter3.md](chapters/ja/chapter3.md)
- [chapters/ja/chapter4.md](chapters/ja/chapter4.md)
- [chapters/ja/slides/chapter1_01_introduction-to-spacy.md](chapters/ja/slides/chapter1_01_introduction-to-spacy.md)
- [chapters/ja/slides/chapter3_01_processing-pipelines.md](chapters/ja/slides/chapter3_01_processing-pipelines.md)
- [chapters/ja/slides/chapter3_02_custom-pipeline-components.md](chapters/ja/slides/chapter3_02_custom-pipeline-components.md)
- [chapters/ja/slides/chapter3_03_extension-attributes.md](chapters/ja/slides/chapter3_03_extension-attributes.md)
- [chapters/ja/slides/chapter3_04_scaling-performance.md](chapters/ja/slides/chapter3_04_scaling-performance.md)
- [chapters/ja/slides/chapter4_01_training-updating-models.md](chapters/ja/slides/chapter4_01_training-updating-models.md)
- [chapters/ja/slides/chapter4_03_training-best-practices.md](chapters/ja/slides/chapter4_03_training-best-practices.md)
- [chapters/ja/slides/chapter4_04_wrapping-up.md](chapters/ja/slides/chapter4_04_wrapping-up.md)

</details>



This document provides an overview of the spaCy Natural Language Processing (NLP) framework, its core components, and architecture as used throughout this course. For detailed information about how the course platform implements spaCy, see [Course Platform Architecture](#2).

## Introduction

spaCy is a production-ready library for advanced Natural Language Processing in Python. It provides a comprehensive suite of tools for extracting information from text, including tokenization, part-of-speech tagging, dependency parsing, named entity recognition, and rule-based matching.

The framework is designed to be efficient, accurate, and easy to use, with a focus on real-world applications rather than research experimentation.

## Core Architecture

### Processing Pipeline

spaCy's processing is built around a pipeline architecture that transforms raw text into structured linguistic data.

```mermaid
flowchart LR
    Text["Text Input"] --> nlp["nlp object"]
    nlp --> Doc["Doc Object"]
    
    subgraph "Pipeline Components"
        direction LR
        Doc --> Tokenizer["Tokenizer"]
        Tokenizer --> Tagger["Tagger"]
        Tagger --> Parser["Parser"]
        Parser --> NER["Named Entity Recognizer"]
        NER --> Custom["Custom Components"]
    end
    
    Doc --> Tokens["Tokens"]
    Doc --> Spans["Spans"]
    Doc --> Ents["Named Entities"]
```

When you call the `nlp` object on a string of text:
1. The tokenizer converts the string into a `Doc` object
2. Each pipeline component processes the `Doc` in sequence
3. Components add linguistic annotations to the `Doc` and its tokens
4. The fully processed `Doc` is returned

Sources: [chapters/ja/slides/chapter3_01_processing-pipelines.md:1-109](). [chapters/es/slides/chapter1_01_introduction-to-spacy.md:1-177]()

### Built-in Pipeline Components

spaCy includes several built-in pipeline components that perform specific NLP tasks:

| Component | Description | Attributes Set |
|-----------|-------------|----------------|
| **tagger** | Part-of-speech tagging | `Token.tag_`, `Token.pos_` |
| **parser** | Dependency parsing | `Token.dep_`, `Token.head`, `Doc.sents`, `Doc.noun_chunks` |
| **ner** | Named entity recognition | `Doc.ents`, `Token.ent_iob_`, `Token.ent_type_` |
| **textcat** | Text classification | `Doc.cats` |

Components can be enabled or disabled as needed, and custom components can be added to the pipeline.

Sources: [chapters/ja/slides/chapter3_01_processing-pipelines.md:31-103]()

### Core Data Structures

```mermaid
flowchart TD
    subgraph "Data Structures"
        direction TB
        Doc["Doc\n(Document)"] --- Vocab["Vocab\n(Shared vocabulary)"]
        Token["Token\n(Word/punctuation)"] --- Vocab
        Span["Span\n(Slice of Doc)"] --- Doc
        
        Doc --- Sentence["Sentence\n(Span with sent_)"]
        Doc --- Entity["Named Entity\n(Span with label_)"]
    end
```

spaCy's core data structures are:

- **Doc**: Container for accessing linguistic annotations
- **Token**: Individual token (word, punctuation) with linguistic features
- **Span**: Slice of a document consisting of one or more tokens
- **Vocab**: Shared vocabulary object that stores common string data
- **Lexeme**: Entry in the vocabulary, storing context-independent data about a word

Sources: [chapters/ja/chapter1.md:37-86](). [chapters/es/slides/chapter1_01_introduction-to-spacy.md:46-131]()

## Statistical Models

spaCy's capabilities are powered by statistical models that make predictions based on context.

### Model Packages

```mermaid
flowchart LR
    spacy.load["spacy.load()"] --> Model["Language Model"]
    Model --> Pipeline["Processing Pipeline"]
    Pipeline --> Predictions["Linguistic Predictions"]
    
    subgraph "Model Package Contents"
        direction TB
        Weights["Binary weights"]
        Vocab["Vocabulary"]
        Meta["Metadata"]
        Config["config.cfg"]
    end
```

spaCy's models are distributed as packages that can be installed with `pip` and loaded with `spacy.load()`.

Model packages include:
- Binary weights for making predictions
- Vocabulary data and string-to-hash mappings
- Language-specific metadata
- Configuration file defining the pipeline components

Sources: [chapters/es/slides/chapter1_02_statistical-models.md:36-70]()

### Linguistic Predictions

Statistical models allow spaCy to predict various linguistic features:

1. **Part-of-speech tags**: What type of word is this? (noun, verb, adjective, etc.)
   ```python
   doc = nlp("Ella comió pizza")
   for token in doc:
       print(token.text, token.pos_)
   # Ella PRON
   # comió VERB
   # pizza NOUN
   ```

2. **Syntactic dependencies**: What is the grammatical relationship between words?
   ```python
   for token in doc:
       print(token.text, token.dep_, token.head.text)
   # Ella nsubj comió
   # comió ROOT comió
   # pizza obj comió
   ```

3. **Named entities**: What real-world objects are mentioned? (people, organizations, locations)
   ```python
   doc = nlp("Apple es la marca que más satisfacción genera en EE.UU.")
   for ent in doc.ents:
       print(ent.text, ent.label_)
   # Apple ORG
   # EE.UU LOC
   ```

Sources: [chapters/es/slides/chapter1_02_statistical-models.md:71-196]()

## Rule-Based Matching

In addition to statistical models, spaCy provides tools for rule-based pattern matching.

```mermaid
flowchart LR
    subgraph "Matcher System"
        direction LR
        Pattern["Token Patterns"] --> Matcher["Matcher"]
        Doc["Doc Object"] --> Matcher
        Matcher --> Matches["[(match_id, start, end)]"]
        
        Phrases["Phrase Patterns"] --> PhraseMatcher["PhraseMatcher"]
        Doc --> PhraseMatcher
        PhraseMatcher --> Matches
    end
    
    Matches --> ResultSpans["Matched Spans"]
```

### Token Matcher

The `Matcher` allows you to find sequences of tokens based on pattern dictionaries:

```python
from spacy.matcher import Matcher
matcher = Matcher(nlp.vocab)

# Add pattern for two tokens: "iPhone" followed by "X"
pattern = [{"TEXT": "iPhone"}, {"TEXT": "X"}]
matcher.add("IPHONE_PATTERN", [pattern])

# Find matches in text
matches = matcher(doc)
for match_id, start, end in matches:
    matched_span = doc[start:end]
    print(matched_span.text)  # "iPhone X"
```

Patterns can match on lexical attributes, POS tags, and other token features:

```python
# Match a token with lemma "comprar" followed by a noun
pattern = [{"LEMMA": "comprar"}, {"POS": "NOUN"}]
```

Operators can be used to match tokens with varying frequencies:

| Operator | Description |
|----------|-------------|
| `!` | Negation: match 0 times |
| `?` | Optional: match 0 or 1 times |
| `+` | Match 1 or more times |
| `*` | Match 0 or more times |

Sources: [chapters/es/slides/chapter1_03_rule-based-matching.md:1-266]()

### Phrase Matcher

The `PhraseMatcher` is more efficient for matching large numbers of phrases:

```python
from spacy.matcher import PhraseMatcher
matcher = PhraseMatcher(nlp.vocab)

# Add patterns for country names
patterns = [nlp(country) for country in COUNTRIES]
matcher.add("COUNTRIES", patterns)

# Find matches in text
matches = matcher(doc)
```

Sources: [chapters/ja/chapter2.md:353-368]()

## Custom Components and Extensions

spaCy allows for extensive customization through pipeline components and extensions.

### Custom Pipeline Components

Custom components can be added to the pipeline to perform additional processing on `Doc` objects:

```python
@Language.component("custom_component")
def custom_component_function(doc):
    # Process the doc here
    # ...
    return doc

nlp.add_pipe("custom_component", before="ner")
```

Components can be added at different positions in the pipeline using `first=True`, `last=True`, `before`, or `after` parameters.

Sources: [chapters/ja/slides/chapter3_02_custom-pipeline-components.md:1-167]()

### Extension Attributes

spaCy allows adding custom attributes to `Doc`, `Token`, and `Span` objects:

```python
# Import extension classes
from spacy.tokens import Doc, Token, Span

# Set extensions
Token.set_extension("is_country", default=False)
Doc.set_extension("has_country", getter=get_has_country)
Span.set_extension("to_html", method=to_html)

# Access extensions
token._.is_country = True
has_country = doc._.has_country
html = span._.to_html("strong")
```

Three types of extensions are available:
1. **Attribute extensions**: Simple attributes with default values
2. **Property extensions**: Dynamic values computed by getter functions
3. **Method extensions**: Functions that can take arguments

Sources: [chapters/ja/slides/chapter3_03_extension-attributes.md:1-194]()

## Training and Updating Models

spaCy supports training and updating models with custom data.

```mermaid
flowchart TD
    Training["Training Data\n(.spacy format)"] --> Config["config.cfg"]
    Config --> CLI["spacy train"]
    CLI --> Model["Trained Model"]
    
    subgraph "Training Process"
        direction LR
        Initialize["Initialize weights"]
        Predict["Make predictions"]
        Compare["Compare to gold data"]
        Update["Update weights"]
        
        Initialize --> Predict
        Predict --> Compare
        Compare --> Update
        Update --> Predict
    end
```

The training process involves:
1. Collecting labeled examples
2. Converting them to spaCy's format
3. Creating a configuration file
4. Running the training process
5. Evaluating the model's performance

Sources: [chapters/ja/slides/chapter4_01_training-updating-models.md:1-268]()

### Training Data Format

Training data includes examples of what you want the model to predict:

```python
# Example for named entity recognition
doc = nlp("iPhone Xが発売される")
doc.ents = [Span(doc, 0, 2, label="GADGET")]
```

Data is split into training and evaluation sets, and converted to binary format using `DocBin`:

```python
train_docbin = DocBin(docs=train_docs)
train_docbin.to_disk("./train.spacy")
```

Sources: [chapters/ja/slides/chapter4_01_training-updating-models.md:87-246]()

## Performance and Scaling

spaCy includes features for efficiently processing large volumes of text:

```python
# Process multiple texts efficiently
docs = list(nlp.pipe(LOTS_OF_TEXTS))

# Process texts with context
for doc, context in nlp.pipe(data, as_tuples=True):
    doc._.metadata = context

# Use only the tokenizer
doc = nlp.make_doc("Hello world")

# Disable specific components
with nlp.select_pipes(disable=["parser"]):
    docs = list(nlp.pipe(texts))
```

Sources: [chapters/ja/slides/chapter3_04_scaling-performance.md:1-159]()

## Best Practices

When working with spaCy, consider these best practices:

1. **Data Structure Handling**: Work with native Token attributes instead of extracting strings prematurely
2. **Pipeline Management**: Disable components you don't need for better performance
3. **Training Models**:
   - Include examples of all relevant categories to prevent "catastrophic forgetting"
   - Design consistent and contextually distinguishable label schemes
   - Focus on training entity types that reflect local context
4. **Rule-Based Matching**: Use PhraseMatcher for large sets of exact phrases

Sources: [chapters/ja/slides/chapter4_03_training-best-practices.md:1-103]()

## Conclusion

spaCy provides a comprehensive framework for natural language processing, with a powerful combination of statistical models and rule-based approaches. Its well-designed data structures, customizable pipeline, and efficient processing capabilities make it suitable for a wide range of NLP tasks in production environments.

Sources: [chapters/ja/slides/chapter4_04_wrapping-up.md:1-95]()

---

