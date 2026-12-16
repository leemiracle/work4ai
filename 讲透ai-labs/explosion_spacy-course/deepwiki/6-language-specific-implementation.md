<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/spacy-course · page 6 Language-Specific Implementation · fetched 2026-11-19 -->

# Language-Specific Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binder/requirements.txt](binder/requirements.txt)
- [chapters/es/chapter1.md](chapters/es/chapter1.md)
- [chapters/es/slides/chapter1_01_introduction-to-spacy.md](chapters/es/slides/chapter1_01_introduction-to-spacy.md)
- [chapters/es/slides/chapter1_02_statistical-models.md](chapters/es/slides/chapter1_02_statistical-models.md)
- [chapters/es/slides/chapter1_03_rule-based-matching.md](chapters/es/slides/chapter1_03_rule-based-matching.md)
- [chapters/fr/chapter2.md](chapters/fr/chapter2.md)
- [chapters/fr/slides/chapter2_01_data-structures-1.md](chapters/fr/slides/chapter2_01_data-structures-1.md)
- [chapters/fr/slides/chapter2_02_data-structures-2.md](chapters/fr/slides/chapter2_02_data-structures-2.md)
- [chapters/fr/slides/chapter2_03_word-vectors-similarity.md](chapters/fr/slides/chapter2_03_word-vectors-similarity.md)
- [chapters/fr/slides/chapter2_04_models-rules.md](chapters/fr/slides/chapter2_04_models-rules.md)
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
- [exercises/de/exc_01_09.py](exercises/de/exc_01_09.py)
- [exercises/de/solution_01_09.py](exercises/de/solution_01_09.py)
- [exercises/de/test_01_09.py](exercises/de/test_01_09.py)
- [exercises/de/test_03_06.py](exercises/de/test_03_06.py)
- [exercises/de/test_03_11.py](exercises/de/test_03_11.py)
- [exercises/de/test_general.py](exercises/de/test_general.py)
- [exercises/fr/exc_02_13.py](exercises/fr/exc_02_13.py)
- [exercises/fr/solution_02_13.py](exercises/fr/solution_02_13.py)
- [exercises/fr/test_02_13.py](exercises/fr/test_02_13.py)
- [exercises/ja/test_03_11.py](exercises/ja/test_03_11.py)
- [static/vocab_stringstore_fr.png](static/vocab_stringstore_fr.png)

</details>



This page documents how the spaCy course handles multiple languages, detailing the language-specific models, content organization, and processing differences across supported languages. For information about the overall course architecture, see [Course Platform Architecture](#2).

## Supported Languages

The spaCy course supports seven languages with dedicated content and language-specific models:

| Language   | Language Code | Small Model       | Medium Model      |
|------------|--------------|-------------------|-------------------|
| English    | en           | en_core_web_sm    | en_core_web_md    |
| Spanish    | es           | es_core_news_sm   | es_core_news_md   |
| German     | de           | de_core_news_sm   | -                 |
| French     | fr           | fr_core_news_sm   | fr_core_news_md   |
| Japanese   | ja           | ja_core_news_sm   | ja_core_news_md   |
| Chinese    | zh           | zh_core_web_sm    | zh_core_web_md    |
| Portuguese | pt           | pt_core_news_sm   | pt_core_news_md   |

All language models are loaded from spaCy's model repository and installed as part of the course setup.

Sources: [binder/requirements.txt:8-20]()

## Language Model Architecture

```mermaid
flowchart TD
    subgraph "Language Models"
        LangModels["spaCy Language Models"]
        
        LangModels --> EnModels["English Models"]
        LangModels --> EsModels["Spanish Models"]
        LangModels --> DeModels["German Models"]
        LangModels --> FrModels["French Models"]
        LangModels --> JaModels["Japanese Models"]
        LangModels --> ZhModels["Chinese Models"]
        LangModels --> PtModels["Portuguese Models"]
        
        EnModels --> en_sm["en_core_web_sm"]
        EnModels --> en_md["en_core_web_md"]
        
        EsModels --> es_sm["es_core_news_sm"]
        EsModels --> es_md["es_core_news_md"]
        
        DeModels --> de_sm["de_core_news_sm"]
        
        FrModels --> fr_sm["fr_core_news_sm"]
        FrModels --> fr_md["fr_core_news_md"]
        
        JaModels --> ja_sm["ja_core_news_sm"]
        JaModels --> ja_md["ja_core_news_md"]
        
        ZhModels --> zh_sm["zh_core_web_sm"]
        ZhModels --> zh_md["zh_core_web_md"]
        
        PtModels --> pt_sm["pt_core_news_sm"]
        PtModels --> pt_md["pt_core_news_md"]
    end
    
    subgraph "Model Capabilities"
        ModelTypes["Model Types"]
        
        ModelTypes --> Tokenization["Tokenization"]
        ModelTypes --> Tagging["Part-of-Speech Tagging"]
        ModelTypes --> Dependency["Dependency Parsing"]
        ModelTypes --> NER["Named Entity Recognition"]
        
        Tokenization --> LatinRules["Latin Script Rules"]
        Tokenization --> NonLatinRules["Non-Latin Script Rules"]
        NonLatinRules --> JaTokenization["Japanese Character-based"]
        NonLatinRules --> ZhTokenization["Chinese Character-based"]
        
        NER --> ENT_TYPES["Entity Types"]
        ENT_TYPES --> PERSON["PERSON"]
        ENT_TYPES --> ORG["ORG"]
        ENT_TYPES --> GPE["GPE (Geopolitical)"]
        ENT_TYPES --> LANG_SPECIFIC["Language-Specific Types"]
    end
```

Sources: [binder/requirements.txt:8-20](), [chapters/ja/slides/chapter3_01_processing-pipelines.md:32-52]()

## Content Organization by Language

The course content is organized in parallel directories for each supported language:

```mermaid
flowchart TD
    Root["Repository Root"] --> Chapters["chapters/"]
    Root --> Exercises["exercises/"]
    
    Chapters --> C_EN["en/"]
    Chapters --> C_ES["es/"]
    Chapters --> C_DE["de/"]
    Chapters --> C_FR["fr/"]
    Chapters --> C_JA["ja/"]
    Chapters --> C_ZH["zh/"]
    Chapters --> C_PT["pt/"]
    
    Exercises --> E_EN["en/"]
    Exercises --> E_ES["es/"]
    Exercises --> E_DE["de/"]
    Exercises --> E_FR["fr/"]
    Exercises --> E_JA["ja/"]
    Exercises --> E_ZH["zh/"]
    Exercises --> E_PT["pt/"]
    
    C_EN --> Chapter_md["Chapter Content (*.md)"]
    C_EN --> Slides_md["Slides (*.md)"]
    
    E_EN --> Ex_py["Exercise Files (*.py)"]
    E_EN --> Solutions["Solution Files (solution_*.py)"]
    E_EN --> Tests["Test Files (test_*.py)"]
```

Each language folder contains translated versions of the same course content, but with language-specific examples and adaptations.

Sources: [chapters/es/chapter1.md:1-13](), [chapters/ja/chapter1.md:1-10](), [chapters/fr/chapter2.md:1-13]()

## Language Initialization

In spaCy, language-specific pipelines are initialized using the language code. The course teaches students to work with different languages by creating language objects:

```python
# Creating language-specific nlp objects
nlp_en = spacy.blank("en")  # English
nlp_es = spacy.blank("es")  # Spanish
nlp_de = spacy.blank("de")  # German
nlp_ja = spacy.blank("ja")  # Japanese
```

For more advanced functionality, pre-trained language models are loaded:

```python
# Loading language-specific trained pipelines
nlp_en = spacy.load("en_core_web_sm")
nlp_es = spacy.load("es_core_news_sm")
nlp_ja = spacy.load("ja_core_news_sm")
```

Sources: [chapters/ja/chapter1.md:25-49](), [chapters/es/chapter1.md:22-47]()

## Language-Specific Processing Differences

### Tokenization

Tokenization varies significantly between languages. While languages with Latin scripts primarily use whitespace and punctuation for tokenization, Japanese and Chinese require different approaches:

| Language Group | Tokenization Approach | Example |
|----------------|----------------------|---------|
| Latin scripts (en, es, de, fr, pt) | Whitespace + rules | "Hello world!" → ["Hello", "world", "!"] |
| Japanese | Character-based + dictionary | "おはようございます!" → ["おはよう", "ござい", "ます", "!"] |
| Chinese | Character-based + dictionary | "你好世界!" → ["你好", "世界", "!"] |

Sources: [chapters/ja/chapter1.md:50-86](), [chapters/ja/slides/chapter1_01_introduction-to-spacy.md:37-53]()

### Named Entity Recognition

Named Entity Recognition models are trained on language-specific data and recognize entities in context:

```python
# Spanish example
doc_es = nlp_es("Apple es la marca que más satisfacción genera en EE.UU.")
for ent in doc_es.ents:
    print(ent.text, ent.label_)
# Output: Apple ORG, EE.UU LOC

# Japanese example
doc_ja = nlp_ja("アップルは今日新しいiPhoneを発表しました。")
for ent in doc_ja.ents:
    print(ent.text, ent.label_)
# Output: アップル ORG
```

Entity labels are consistent across languages (PERSON, ORG, GPE, etc.), but recognition patterns depend on language-specific training data.

Sources: [chapters/es/slides/chapter1_02_statistical-models.md:159-182](), [chapters/ja/chapter1.md:187-218]()

## Language-Specific Examples

The course provides language-specific examples to demonstrate spaCy's functionality in each supported language:

### Spanish Rule-Based Matching Example

```python
# Spanish rule-based matching pattern
pattern = [
    {"LEMMA": "comprar"}, 
    {"POS": "DET", "OP": "?"}, 
    {"POS": "NOUN"}
]
# Matches "compré un smartphone" and "comprando aplicaciones"
```

Sources: [chapters/es/slides/chapter1_03_rule-based-matching.md:186-226]()

### Japanese Lexical Attributes Example

```python
doc = nlp_ja("果汁100%のジュース。")
print("is_alpha:", [token.is_alpha for token in doc])
print("is_punct:", [token.is_punct for token in doc])
print("like_num:", [token.like_num for token in doc])
# Output:
# is_alpha: [True, False, False, True, True, False]
# is_punct: [False, False, True, False, False, True]
# like_num: [False, True, False, False, False, False]
```

Sources: [chapters/ja/slides/chapter1_01_introduction-to-spacy.md:117-140]()

## Language-Specific Model Training

The course covers how to train models for specific languages, with guidance on preparing training data and handling language-specific considerations:

```mermaid
flowchart LR
    subgraph "Language-Specific Model Training"
        Data["Language Data"] --> Annotation["Annotation"]
        Annotation --> DocBin["DocBin Creation"]
        DocBin --> TrainingData["Training Data (.spacy)"]
        DocBin --> EvalData["Evaluation Data (.spacy)"]
        
        Config["config.cfg\n(Language-Specific)"] --> Training["spacy train"]
        TrainingData --> Training
        EvalData --> Training
        
        Training --> LanguageModel["Language-Specific Model"]
        LanguageModel --> Deploy["Deployment"]
    end
    
    subgraph "Language Config Parameters"
        LangConfig["Language Configuration"]
        LangConfig --> LangClass["Language Class (ja, en, es, etc.)"]
        LangConfig --> Tokenizer["Tokenizer Settings"]
        LangConfig --> Components["Component Settings"]
        Components --> NER["NER Settings"]
        Components --> Tagger["Tagger Settings"]
        Components --> Parser["Parser Settings"]
    end
```

When training models, language-specific configuration is essential to ensure optimal performance with each language's unique characteristics.

Sources: [chapters/ja/slides/chapter4_01_training-updating-models.md:131-154](), [chapters/ja/chapter4.md:131-169](), [chapters/ja/slides/chapter4_03_training-best-practices.md:1-102]()

## Best Practices for Language-Specific Implementation

When working with multiple languages in spaCy, the course recommends:

1. **Use language-specific models**: Always use models trained specifically for the target language
   ```python
   nlp = spacy.load("ja_core_news_sm")  # For Japanese
   nlp = spacy.load("es_core_news_sm")  # For Spanish
   ```

2. **Be aware of tokenization differences**: Understand how tokenization differs between languages
   ```python
   # Japanese tokenization creates different token boundaries than Latin languages
   tokens_ja = [token.text for token in nlp_ja("こんにちは世界")]
   tokens_en = [token.text for token in nlp_en("Hello world")]
   ```

3. **Handle vocabulary carefully**: Vocabularies are language-specific and not interchangeable
   ```python
   # This will cause an error if the word doesn't exist in the German vocabulary
   word_id = nlp_en.vocab.strings["apple"]
   word = nlp_de.vocab.strings[word_id]  # Error: hash not in StringStore
   ```

4. **Language-specific training data**: When training models, use high-quality data in the target language
   ```python
   # Creating Japanese training data
   doc_ja = nlp_ja("アップルはiPhone 13を発売した")
   doc_ja.ents = [Span(doc_ja, 0, 1, label="ORG"), Span(doc_ja, 2, 4, label="PRODUCT")]
   ```

Sources: [chapters/ja/chapter2.md:50-87](), [chapters/ja/chapter4.md:70-134]()

## Practical Implementation Examples

### Language Selection in Exercises

The exercises are designed to allow users to experiment with different languages:

```python
# Exercise from chapter1.md
# First working with Spanish
nlp = spacy.blank("es")
doc = nlp("¡Hola Mundo!")

# Then English
nlp = spacy.blank("en") 
doc = nlp("Hello World!")

# Then German
nlp = spacy.blank("de")
doc = nlp("Hallo Welt!")
```

Sources: [chapters/es/chapter1.md:22-47]()

### Language-Specific Pipeline Components

Each language may have slightly different pipeline components, reflecting language-specific processing needs:

```python
# Japanese pipeline components
nlp = spacy.load("ja_core_news_sm")
print(nlp.pipe_names)
# Output: ['tok2vec', 'morphologizer', 'parser', 'attribute_ruler', 'ner']

# Spanish pipeline components
nlp = spacy.load("es_core_news_sm")
print(nlp.pipe_names)
# Output: ['tok2vec', 'tagger', 'parser', 'ner']
```

Sources: [chapters/ja/slides/chapter3_01_processing-pipelines.md:72-94](), [exercises/de/test_03_06.py:12-21]()

## Language-Specific Challenges

Some challenges arise when implementing the course across multiple languages:

1. **Entity labels**: While core entity types are consistent, certain specialized categories may differ between languages
2. **Example adaptation**: Teaching examples must be adapted to be culturally relevant and natural in each language
3. **Linguistic features**: Some features like grammatical gender are relevant in languages like Spanish, German, and French but not in English or Japanese
4. **Word vectors**: Semantic similarity works differently across languages due to linguistic and cultural differences

The course handles these challenges by providing language-specific examples and explanations while maintaining consistent core concepts across all languages.

Sources: [chapters/ja/chapter4.md:217-293](), [chapters/es/slides/chapter1_02_statistical-models.md:138-182]()

---

