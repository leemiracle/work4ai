# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [builds/compromise.js](builds/compromise.js)
- [builds/one/compromise-one.cjs](builds/one/compromise-one.cjs)
- [builds/one/compromise-one.mjs](builds/one/compromise-one.mjs)
- [builds/three/compromise-three.cjs](builds/three/compromise-three.cjs)
- [builds/three/compromise-three.mjs](builds/three/compromise-three.mjs)
- [builds/two/compromise-two.cjs](builds/two/compromise-two.cjs)
- [builds/two/compromise-two.mjs](builds/two/compromise-two.mjs)
- [changelog.md](changelog.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/_version.js](src/_version.js)

</details>



Compromise is a modest natural language processing (NLP) library for JavaScript that provides text analysis and manipulation capabilities without requiring heavy infrastructure. It allows developers to parse, analyze, and transform text with a simple, chainable API.

## Purpose and Scope

Compromise aims to bridge the gap between simple string operations and full-scale NLP systems by providing an accessible toolkit for common text processing tasks. It balances performance, size, and accuracy to be "good-enough" for many practical applications. The library is designed to be:

- Lightweight (~250kb minified)
- Fast enough for client-side use
- Accurate for common English language patterns
- Flexible and extensible through plugins

This overview introduces the fundamental concepts of the Compromise library. For deeper information about specific components like the document model, refer to [Core Architecture](#2), lexicon details in [Lexicon System](#3), or how to manipulate text in [Text Manipulation](#4).

## Progressive Architecture

Compromise is organized into three progressive layers, each building upon the previous to add more capabilities:

```mermaid
flowchart TD
    subgraph "User Entry Points"
        nlp["nlp()"] --> one
        nlp -->|"default"| three
        tokenize["nlp.tokenize()"] --> one
    end
    
    subgraph "Core Modules"
        one["compromise/one<br>Tokenization"]
        two["compromise/two<br>POS Tagging"]
        three["compromise/three<br>Phrase Analysis"]
        
        one --> two
        two --> three
    end
    
    subgraph "Capabilities"
        one -.- tokenize_cap["- Split text into words<br>- Basic sentence detection<br>- Whitespace handling"]
        two -.- tagging_cap["- Part-of-speech tags<br>- Word disambiguation<br>- Grammar patterns"]
        three -.- phrase_cap["- Noun & verb phrases<br>- Text transformations<br>- Entity recognition"]
    end
```

Each layer provides specific functionality:

1. **compromise/one**: Tokenizes text into words and sentences, handling whitespace and punctuation
2. **compromise/two**: Adds part-of-speech tagging and grammar understanding
3. **compromise/three**: Provides higher-level analysis and text manipulation tools

This modular approach allows you to use only the functionality you need, keeping the library as lightweight as possible for your use case.

Sources: [README.md:281-327](), [package.json:12-75]()

## Document Processing Model

The core of Compromise is built around a simple document model that processes text through a pipeline:

```mermaid
flowchart LR
    input["Text Input"] --> tokenizer["Tokenizer"]
    tokenizer --> terms["Term Objects"]
    terms --> tagger["POS Tagger"]
    tagger --> document["Document"]
    document --> view["View Object"]
    
    view --> match["match()"]
    view --> transform["transform()"]
    match & transform --> output["Text/JSON Output"]
    
    lexicon["Lexicon"] -.-> tagger
    tagRules["Tag Rules"] -.-> tagger
    plugins["Plugins"] -.-> view
```

Text flows through this pipeline:

1. **Text Input**: Raw string is provided to the `nlp()` function
2. **Tokenization**: Text is split into sentences and words
3. **Tagging**: Words are assigned part-of-speech tags based on the lexicon and context
4. **Document**: A formal document structure is created
5. **View**: The API interface is constructed, allowing method chaining operations
6. **Processing**: Methods like `match()`, `replace()` and others manipulate the document
7. **Output**: Results are returned as text or structured data

This pipeline design allows for flexible text processing where each stage builds upon the previous one.

Sources: [builds/compromise.js:1-200](), [README.md:80-187]()

## Document Structure and View Abstraction

Compromise uses a View abstraction to provide an interface to the underlying document structure:

```mermaid
classDiagram
    class View {
        document: Array
        ptrs: Array
        _groups: Object
        world: Object
        match()
        text()
        json()
        compute()
    }
    
    class Document {
        Array~Sentence~
    }
    
    class Sentence {
        Array~Term~
    }
    
    class Term {
        text: String
        normal: String
        tags: Set
        pre: String
        post: String
        id: String
    }
    
    View --> Document: references
    Document o-- Sentence: contains
    Sentence o-- Term: contains
```

Key components:

- **View**: The public API that users interact with, containing pointers to the document
- **Document**: An array of sentences representing the parsed text
- **Sentence**: An array of terms representing a single sentence
- **Term**: A single word/token with associated metadata and tags

The View object enables selective access to the document through pointers, allowing operations on specific parts of the text without manipulating the entire document directly.

Sources: [builds/compromise.js:35-192]()

## Plugin System

Compromise provides an extensible plugin architecture that allows adding specialized functionality:

```mermaid
graph TB
    core["compromise Core"]
    
    core --> plugin["nlp.plugin(plugin)"]
    
    plugin --> dates["compromise-dates"]
    plugin --> numbers["compromise-numbers"]
    plugin --> speech["compromise-speech"]
    
    subgraph "Integration Points"
        methods["API Methods"]
        tags["Custom Tags"]
        compute["Compute Functions"]
        models["Language Models"]
    end
    
    dates --> methods
    dates --> tags
    dates --> compute
    
    numbers --> methods
    numbers --> tags
    
    speech --> methods
    speech --> compute
    
    dates -.-> datesAPI[".dates()<br>.durations()<br>.times()"]
    numbers -.-> numbersAPI[".numbers()<br>.money()<br>.fractions()"]
    speech -.-> speechAPI[".syllables()<br>.soundsLike()"]
```

The plugin system allows:

- Adding new methods to the API
- Introducing new tags for categorizing words
- Implementing new compute functions for analysis
- Extending the lexicon with domain-specific vocabulary

This extensibility enables Compromise to remain focused on core NLP functionality while allowing specialized tools to be added as needed.

Sources: [README.md:231-256](), [package.json:12-75]()

## Key Features

Compromise provides a range of NLP capabilities through its chainable API:

| Feature | Description | Example Method |
|---------|-------------|----------------|
| Pattern Matching | Find text patterns using various match syntaxes | `.match('hello #Adjective')` |
| Text Transformation | Modify text with context awareness | `.verbs().toPastTense()` |
| Entity Recognition | Identify and extract named entities | `.people()`, `.places()` |
| Word Forms | Handle different forms of words | `.nouns().toPlural()` |
| Normalization | Standardize text in various ways | `.normalize()` |
| Sentence Analysis | Work with sentence structures | `.sentences().isQuestion()` |
| Numerical Analysis | Work with numbers and values | `.numbers().add(5)` |

The library supports both analysis (understanding text) and synthesis (generating text) through these features, making it a versatile tool for text processing tasks.

Sources: [README.md:80-228]()

## Usage Examples

Here are some basic examples of how to use Compromise:

```javascript
// Basic parsing and manipulation
let doc = nlp('she sells seashells by the seashore.')
doc.verbs().toPastTense()
// 'she sold seashells by the seashore.'

// Pattern matching
if (doc.has('simon says #Verb')) {
  return true
}

// Transformation
let doc = nlp('the quick brown fox')
doc.match('#Adjective').append('and slow')
// 'the quick and slow brown fox'

// Numerical manipulation
let doc = nlp('ninety five thousand and fifty two')
doc.numbers().add(20)
// 'ninety five thousand and seventy two'
```

These examples demonstrate the intuitive API that makes Compromise accessible for developers without deep NLP expertise.

Sources: [README.md:80-206]()

## Structure Overview

Compromise is built around a carefully designed architecture that balances flexibility, performance, and ease of use:

```mermaid
graph TD
    subgraph "API Layer"
        nlp["nlp()"]
        nlp.extend["nlp.extend()"]
        nlp.plugin["nlp.plugin()"]
        tokenize["nlp.tokenize()"]
    end
    
    subgraph "Core Modules"
        one["compromise/one"]
        two["compromise/two"]
        three["compromise/three"]
    end
    
    subgraph "Document Components"
        view["View"]
        document["Document"]
        term["Term"]
    end
    
    subgraph "Processing Systems"
        match["Match System"]
        tagger["Tagger System"]
        transform["Transform System"]
        lexicon["Lexicon System"]
    end
    
    nlp --> three
    tokenize --> one
    nlp.extend & nlp.plugin --> plugin["Plugin System"]
    
    three --> two
    two --> one
    
    one & two & three --> view
    view --> document
    document --> term
    
    view --> match & transform
    two --> tagger
    tagger --> lexicon
```

This architecture enables the lightweight yet powerful nature of Compromise, allowing it to handle a wide range of text processing tasks without requiring significant computational resources.

For more detailed information about specific aspects of the library, refer to the other wiki pages such as [Core Architecture](#2), [Lexicon System](#3), [Text Manipulation](#4), and [Plugin System](#5).

Sources: [README.md:281-427](), [package.json:12-75]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [builds/compromise.js](builds/compromise.js)
- [builds/one/compromise-one.cjs](builds/one/compromise-one.cjs)
- [builds/one/compromise-one.mjs](builds/one/compromise-one.mjs)
- [builds/three/compromise-three.cjs](builds/three/compromise-three.cjs)
- [builds/three/compromise-three.mjs](builds/three/compromise-three.mjs)
- [builds/two/compromise-two.cjs](builds/two/compromise-two.cjs)
- [builds/two/compromise-two.mjs](builds/two/compromise-two.mjs)
- [changelog.md](changelog.md)
- [data/lexicon/adjectives/adjectives.js](data/lexicon/adjectives/adjectives.js)
- [data/lexicon/nouns/singulars.js](data/lexicon/nouns/singulars.js)
- [data/lexicon/nouns/uncountables.js](data/lexicon/nouns/uncountables.js)
- [data/lexicon/switches/adj-gerund.js](data/lexicon/switches/adj-gerund.js)
- [data/lexicon/switches/adj-noun.js](data/lexicon/switches/adj-noun.js)
- [data/lexicon/switches/adj-past.js](data/lexicon/switches/adj-past.js)
- [data/lexicon/switches/noun-verb.js](data/lexicon/switches/noun-verb.js)
- [data/lexicon/verbs/infinitives.js](data/lexicon/verbs/infinitives.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scratch.js](scratch.js)
- [src/2-two/postTagger/model/adjective/adj-gerund.js](src/2-two/postTagger/model/adjective/adj-gerund.js)
- [src/2-two/postTagger/model/adjective/adj-noun.js](src/2-two/postTagger/model/adjective/adj-noun.js)
- [src/2-two/postTagger/model/nouns/nouns.js](src/2-two/postTagger/model/nouns/nouns.js)
- [src/2-two/postTagger/model/verbs/verb-noun.js](src/2-two/postTagger/model/verbs/verb-noun.js)
- [src/2-two/preTagger/model/clues/_noun.js](src/2-two/preTagger/model/clues/_noun.js)
- [src/2-two/preTagger/model/clues/_verb.js](src/2-two/preTagger/model/clues/_verb.js)
- [src/2-two/preTagger/model/clues/noun-verb.js](src/2-two/preTagger/model/clues/noun-verb.js)
- [src/2-two/preTagger/model/lexicon/_data.js](src/2-two/preTagger/model/lexicon/_data.js)
- [src/2-two/preTagger/model/patterns/suffixes.js](src/2-two/preTagger/model/patterns/suffixes.js)
- [src/_version.js](src/_version.js)
- [tests/two/match.test.js](tests/two/match.test.js)
- [tests/two/tagger/_pennSample.js](tests/two/tagger/_pennSample.js)

</details>



This document provides an overview of the compromise library's core architecture, explaining the main components, their relationships, and the design philosophy behind the system. For information about the document model and handling of terms, see [Document Model](#2.1), and for details about text processing flow, see [Processing Pipeline](#2.2).

## System Overview

Compromise is designed with a progressive enhancement approach, organizing functionality into three tiered layers of increasing sophistication. This architecture allows developers to use only what they need, balancing performance with capability.

```mermaid
flowchart TD
    subgraph "User Interface"
        nlp["nlp() Function"]
    end
    
    subgraph "Core Modules" 
        one["compromise/one
        (Tokenization)"]
        two["compromise/two
        (POS Tagging)"]
        three["compromise/three
        (Phrase Analysis)"]
    end
    
    subgraph "Extensions"
        plugins["Plugin System"]
    end
    
    nlp --> one
    one --> two
    two --> three
    plugins --> nlp
    
    subgraph "Internal Model"
        docs["Document[]"]
        lexicon["Lexicon
        (word knowledge)"]
        tagset["TagSet
        (83 tags)"]
    end
    
    one --> docs
    two --> lexicon
    two --> tagset
```

Sources:
- [README.md:280-385]()
- [package.json:1-76]()
- [builds/compromise.js:1-30]()

## Progressive Enhancement Layers

Compromise structures its functionality into three distinct layers that build upon each other:

1. **compromise/one**: Tokenization and basic document representation
2. **compromise/two**: Part-of-speech tagging and grammatical analysis
3. **compromise/three**: Phrase and entity recognition with specialized transformation methods

This layered approach offers several benefits:
- Performance tuning (use only what you need)
- Separated concerns
- Clear development boundaries
- Progressive capability enhancement

Each layer builds upon the previous one, with most users using the full stack (compromise/three).

```mermaid
graph LR
    subgraph "compromise/one"
        tokenize["Tokenizer"]
        doc["Document Model"]
        cache["Caching System"]
    end
    
    subgraph "compromise/two"
        preTagger["PreTagger"]
        lexicon["Lexicon Lookup"]
        postTagger["PostTagger"]
        contractions["Contractions"]
    end
    
    subgraph "compromise/three"
        phrase["Phrase Recognition"]
        transform["Transformations
        (conjugate, inflect)"]
        selections["Specialized Selections
        (.nouns(), .verbs(), etc.)"]
    end
    
    tokenize --> doc
    doc --> preTagger
    preTagger --> lexicon
    lexicon --> postTagger
    postTagger --> phrase
    phrase --> transform
    transform --> selections
    doc --> cache
    contractions --> doc
```

Sources:
- [README.md:276-417]()
- [package.json:12-62]()
- [src/2-two/preTagger/model/lexicon/_data.js:1-29]()
- [src/2-two/postTagger/model/nouns/nouns.js:1-9]()

### compromise/one

This foundational layer handles tokenization and provides a basic API for accessing and modifying the document:

- Splits text into words, sentences, and punctuation
- Creates the document structure with terms
- Provides basic text manipulation methods
- Performance-focused (processes ~1MB of text per second)

### compromise/two

The second layer adds linguistic understanding through part-of-speech tagging:

- Assigns grammatical tags to each term
- Identifies 83 different grammatical categories
- Resolves ambiguities through contextual clues
- Processes contractions and special forms
- Applies lexicon knowledge to recognize word types

### compromise/three

The highest layer provides sophisticated language analysis:

- Groups terms into phrases (nouns, verbs, etc.)
- Provides specialized methods for different term types
- Supports grammatical transformations (conjugation, pluralization)
- Adds metadata extraction capabilities
- Enables complex language manipulation

Sources:
- [README.md:280-430]()
- [src/2-two/preTagger/model/patterns/suffixes.js:1-5]()
- [src/2-two/postTagger/model/verbs/verb-noun.js:1-7]()

## View Abstraction

At the heart of compromise's programming model is the View abstraction, which serves as the primary interface between user code and the internal document structure.

```mermaid
classDiagram
    class View {
        document: Term[][]
        world: World
        ptrs: Pointer[]
        _groups: Object
        _cache: Set[]
        
        docs() Term[][]
        pointer() Pointer[]
        methods() Object
        model() Object
        hooks() Function[]
        
        update(Pointer[]) View
        match(String) View
        text() String
        json() Object
        compute(String) View
        termList() Term[]
    }
    
    class World {
        methods: Object
        model: Object
        compute: Object
        hooks: Function[]
    }
    
    View --> World : references
```

The View class provides:

1. **Immutable Chaining API**: Each method returns a new View without modifying the original
2. **Document Access**: Controlled access to the underlying document structure
3. **Method Organization**: Structured access to text processing capabilities
4. **Component Integration**: Connection between user code and internal processing

This abstraction is critical for maintaining a clean API while allowing complex operations on the parsed text.

Sources:
- [builds/compromise.js:32-214]()
- [builds/two/compromise-two.cjs:32-110]()
- [builds/three/compromise-three.cjs:32-110]()

## Lexicon System

The lexicon system forms the linguistic foundation of compromise, providing word knowledge that enables accurate part-of-speech tagging and text analysis.

```mermaid
graph TD
    subgraph "Lexicon System"
        lexicon["Main Lexicon
        (~14,000 words)"]
        multiWord["Multi-word Phrases"]
        frozen["Frozen Lexicon
        (immutable entries)"]
        
        lexicon --> entryTypes["Entry Types:
        - Part-of-speech Tags
        - Inflections
        - Special Forms"]
        
        multiWord --> phrases["Proper Nouns
        Idioms
        Phrases"]
        
        plugins["Plugin Lexicons"] --> lexicon
    end
    
    subgraph "Special Categories"
        switches["Ambiguous Words
        (noun-verb switches)"]
        irregulars["Irregular Forms"]
        uncountable["Uncountable Nouns"]
    end
    
    lexicon --> switches
    lexicon --> irregulars
    lexicon --> uncountable
```

Key characteristics of the lexicon system:

1. **Modifiable Knowledge Base**: Can be extended with new words and phrases
2. **Ambiguity Handling**: Identifies words that can function as multiple parts of speech
3. **Specialized Categories**: Tracks irregular forms, uncountable nouns, and other special cases
4. **Multi-word Support**: Recognizes phrases and proper nouns that span multiple tokens

The lexicon works in conjunction with suffix rules and contextual clues to properly tag words in context.

Sources:
- [data/lexicon/switches/noun-verb.js:1-14]()
- [data/lexicon/nouns/singulars.js:1-20]()
- [data/lexicon/verbs/infinitives.js:1-40]()
- [data/lexicon/adjectives/adjectives.js:1-12]()
- [data/lexicon/nouns/uncountables.js:1-4]()
- [data/lexicon/switches/adj-noun.js:1-4]()
- [data/lexicon/switches/adj-gerund.js:1-2]()

## Plugin System

Compromise offers an extensible architecture through a robust plugin system that allows core functionality to be enhanced without bloating the main package.

```mermaid
flowchart TD
    subgraph "Core System"
        nlp["nlp() Function"]
        world["World Object
        (internal state)"]
    end
    
    subgraph "Plugin Registration"
        plugin["nlp.plugin(obj)"]
        extend["nlp.extend(obj)"]
    end
    
    subgraph "Integration Points"
        methods["Methods
        (API functions)"]
        model["Model
        (linguistic data)"]
        compute["Compute
        (processing functions)"]
        hooks["Hooks
        (automatic processes)"]
    end
    
    subgraph "Official Plugins"
        dates["compromise-dates"]
        numbers["compromise-numbers"]
        speech["compromise-speech"]
        wikipedia["compromise-wikipedia"]
    end
    
    nlp <--> world
    plugin --> methods & model & compute & hooks
    extend --> plugin
    
    dates & numbers & speech & wikipedia --> plugin
```

The plugin system provides several integration points:

1. **Methods Extension**: Add new API methods to the View prototype
2. **Model Augmentation**: Extend lexicon data and linguistic models
3. **Compute Functions**: Add new text processing capabilities
4. **Hooks Integration**: Register automatic processing steps

This architecture allows compromise to maintain a small core while offering specialized functionality through plugins.

Sources:
- [README.md:430-566]()
- [builds/compromise.js:238-266]()
- [package.json:126-129]()

## Processing Pipeline

Text processing in compromise follows a multi-stage pipeline that transforms raw text into a structured representation with linguistic annotations.

```mermaid
flowchart LR
    input["Text Input"] --> tokenize["Tokenization
    (split text into terms)"]
    
    tokenize --> normalize["Normalization
    (lowercase, alias forms)"]
    
    normalize --> preTagger["PreTagger
    (initial tag assignment)"]
    
    subgraph "Tagging Process"
        preTagger --> lexiconLookup["Lexicon Lookup"]
        lexiconLookup --> suffixRules["Suffix Analysis"]
        suffixRules --> contextual["Contextual Rules"]
        contextual --> postTagger["PostTagger
        (tag refinement)"]
    end
    
    postTagger --> view["View Object Creation"]
    
    view --> compute["Compute Methods
    (optional processing)"]
    
    compute --> output["API Methods
    (match, transform, output)"]
```

The pipeline consists of these key stages:

1. **Tokenization**: Splitting text into terms (words, punctuation)
2. **Normalization**: Converting to canonical forms for analysis
3. **Pre-Tagging**: Initial part-of-speech assignment
4. **Lexicon Application**: Looking up words in the lexicon
5. **Post-Tagging**: Refining tags based on context
6. **View Creation**: Wrapping the document in the View API
7. **Optional Computation**: Running registered compute methods
8. **API Access**: Providing methods for analysis and manipulation

This pipeline architecture allows for flexible processing with opportunities for extension at multiple points.

Sources:
- [tests/two/match.test.js:1-70]()
- [builds/compromise.js:268-400]()
- [src/2-two/postTagger/model/verbs/verb-noun.js:1-7]()

## Component Interactions

The compromise architecture consists of several key components that interact to provide a cohesive natural language processing system.

```mermaid
flowchart TD
    subgraph "External Interface"
        nlp["nlp() Function"]
        plugin["plugin() Function"]
    end
    
    subgraph "Core Components"
        view["View Class"]
        world["World Object"]
        document["Document Structure"]
        terms["Term Objects"]
    end
    
    subgraph "Processing Systems"
        tokenizer["Tokenizer"]
        tagger["Tagger"]
        transforms["Transformations"]
        matching["Pattern Matching"]
    end
    
    nlp --> tokenizer
    tokenizer --> document
    document --> view
    
    view --> world
    world --> tagger & transforms & matching
    
    plugin --> world
    
    document --> terms
    tagger --> terms
```

Key interactions in the system:

1. **nlp() and Tokenizer**: The main function processes input text using the tokenizer to create the initial document structure.

2. **Document and View**: The document structure is wrapped by a View object to provide the API interface.

3. **View and World**: The View references the World object which contains methods, models, and compute functions.

4. **Tagger and Terms**: The tagging system assigns part-of-speech tags to terms based on the lexicon and rules.

5. **Plugin and World**: Plugins extend the World object with new methods, models, and compute functions.

This component architecture provides flexibility while maintaining clear boundaries between different aspects of the system.

Sources:
- [builds/compromise.js:32-214]()
- [builds/compromise.js:238-266]()
- [tests/two/match.test.js:5-20]()

## Conclusion

Compromise's core architecture is designed for progressive enhancement, allowing developers to use just the level of NLP functionality they need. The system is built around a clean document representation paired with the View abstraction for API access, an extensive lexicon for linguistic knowledge, and a plugin system for extensibility.

Key architectural strengths include:

1. **Layered Design**: The three-tiered structure provides a clear separation of concerns
2. **View Abstraction**: The immutable View API offers a clean interface to the document
3. **Lexicon System**: Extensive word knowledge enables accurate language analysis
4. **Plugin Architecture**: Extensibility without bloating the core
5. **Processing Pipeline**: Clear stages of text transformation and analysis

This architecture allows compromise to maintain a balance between performance, capability, and extensibility, making it suitable for a wide range of natural language processing applications.

Sources:
- [README.md:39-62]()
- [package.json:1-76]()
- [src/_version.js:1]()

---

# Page: Document Model

# Document Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [builds/compromise.js](builds/compromise.js)
- [builds/one/compromise-one.cjs](builds/one/compromise-one.cjs)
- [builds/one/compromise-one.mjs](builds/one/compromise-one.mjs)
- [builds/three/compromise-three.cjs](builds/three/compromise-three.cjs)
- [builds/three/compromise-three.mjs](builds/three/compromise-three.mjs)
- [builds/two/compromise-two.cjs](builds/two/compromise-two.cjs)
- [builds/two/compromise-two.mjs](builds/two/compromise-two.mjs)
- [changelog.md](changelog.md)
- [data/lexicon/adjectives/adjectives.js](data/lexicon/adjectives/adjectives.js)
- [data/lexicon/nouns/singulars.js](data/lexicon/nouns/singulars.js)
- [data/lexicon/nouns/uncountables.js](data/lexicon/nouns/uncountables.js)
- [data/lexicon/switches/adj-gerund.js](data/lexicon/switches/adj-gerund.js)
- [data/lexicon/switches/adj-noun.js](data/lexicon/switches/adj-noun.js)
- [data/lexicon/switches/adj-past.js](data/lexicon/switches/adj-past.js)
- [data/lexicon/switches/noun-verb.js](data/lexicon/switches/noun-verb.js)
- [data/lexicon/verbs/infinitives.js](data/lexicon/verbs/infinitives.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scratch.js](scratch.js)
- [src/2-two/postTagger/model/adjective/adj-gerund.js](src/2-two/postTagger/model/adjective/adj-gerund.js)
- [src/2-two/postTagger/model/adjective/adj-noun.js](src/2-two/postTagger/model/adjective/adj-noun.js)
- [src/2-two/postTagger/model/nouns/nouns.js](src/2-two/postTagger/model/nouns/nouns.js)
- [src/2-two/postTagger/model/verbs/verb-noun.js](src/2-two/postTagger/model/verbs/verb-noun.js)
- [src/2-two/preTagger/model/clues/_noun.js](src/2-two/preTagger/model/clues/_noun.js)
- [src/2-two/preTagger/model/clues/_verb.js](src/2-two/preTagger/model/clues/_verb.js)
- [src/2-two/preTagger/model/clues/noun-verb.js](src/2-two/preTagger/model/clues/noun-verb.js)
- [src/2-two/preTagger/model/lexicon/_data.js](src/2-two/preTagger/model/lexicon/_data.js)
- [src/2-two/preTagger/model/patterns/suffixes.js](src/2-two/preTagger/model/patterns/suffixes.js)
- [src/_version.js](src/_version.js)
- [tests/two/match.test.js](tests/two/match.test.js)
- [tests/two/tagger/_pennSample.js](tests/two/tagger/_pennSample.js)

</details>



The Document Model represents how compromise organizes and manipulates text after tokenization and natural language processing. It defines the core data structures that enable all text analysis capabilities in the library, serving as the foundation for the API that users interact with.

For information about processing and tagging the text to create this document structure, see [Processing Pipeline](#2.2).

## Document Structure Overview

The document model in compromise follows a hierarchical structure that organizes processed text into a consistent format that can be efficiently traversed, queried, and manipulated.

```mermaid
classDiagram
    class "Document" {
        Array of Sentences
    }
    class "Sentence" {
        Array of Terms
        index
    }
    class "Term" {
        id: String
        text: String
        normal: String
        pre: String
        post: String
        tags: Set
        index: Array
        implicit: String
        machine: String
        root: String
        alias: Array
        frozen: Boolean
        switch: String
    }
    
    "Document" *-- "Sentence" : contains
    "Sentence" *-- "Term" : contains
```

This hierarchical structure allows compromise to represent text at multiple levels of granularity while maintaining relationships between elements:

1. **Document**: The top-level container, which is an array of sentences
2. **Sentences**: Arrays of terms that represent complete linguistic units
3. **Terms**: Individual tokens with rich metadata including their original text, normalized form, punctuation, and grammatical tags

Sources: 
- [builds/compromise.js:193-224]()
- [src/2-two/preTagger/model/lexicon/_data.js:1-368]()

### Term Objects

The building blocks of the document model are Term objects. Each term represents a token in the text with properties that describe its characteristics:

| Property | Type | Description |
|----------|------|-------------|
| `id` | String | Unique identifier for the term |
| `text` | String | Original text content |
| `normal` | String | Normalized form (lowercase, etc.) |
| `pre` | String | Whitespace or punctuation before the term |
| `post` | String | Whitespace or punctuation after the term |
| `tags` | Set | Collection of grammatical tags (e.g., #Noun, #Verb) |
| `index` | Array | Position reference `[sentenceIndex, termIndex]` |
| `implicit` | String | Hidden/implied text (used in contractions) |
| `machine` | String | Machine-friendly representation |
| `root` | String | Root form of the word |
| `alias` | Array | Alternative forms of the word |
| `frozen` | Boolean | Whether the term is locked for tagging |
| `switch` | String | Special language switching marker |

Terms maintain both their original textual representation and various normalized forms, allowing compromise to preserve the original text while enabling standardized processing.

Sources:
- [builds/compromise.js:9-15]()
- [scratch.js:10-17]()

## The View Class

The `View` class is the primary interface for working with documents. It provides an immutable wrapper around the document structure, enabling method chaining and targeted operations on specific parts of the text.

```mermaid
classDiagram
    class "View" {
        +document: Array
        +world: Object
        +_groups: Object
        +_cache: Array|null
        +ptrs: Array
        +docs: getter
        +pointer: getter
        +methods: getter
        +model: getter
        +hooks: getter
        +fullPointer: getter
        +found: Boolean
        +length: Number
        +update(ptrs): View
        +toView(ptrs): View
        +fromText(text): View
        +clone(): View
        +compute(plugins): View
    }
    
    class "Methods" {
        +terms()
        +match()
        +eq()/get()
        +first()/last()
        +all()
        +none()
        +slice()
        +filter()/map()/forEach()
        +has()/if()/ifNo()
    }
    
    "View" -- "Methods" : implements
```

The View class manages:

1. References to the document data structure
2. Pointers to specific parts of the document
3. Access to the world object containing methods and models
4. Optional caching for performance optimization
5. Group tracking for named capture patterns

Sources:
- [builds/compromise.js:193-265]()
- [package.json:66-74]()

### Document and Pointers

The View doesn't directly modify the underlying document. Instead, it uses a system of pointers to reference specific parts of the document:

```mermaid
flowchart TB
    subgraph "Document Structure"
        Document["Document Array"]
        Sentence0["Sentence 0 Array"]
        Sentence1["Sentence 1 Array"]
        
        Term00["Term [0,0]"]
        Term01["Term [0,1]"]
        Term02["Term [0,2]"]
        
        Term10["Term [1,0]"]
        Term11["Term [1,1]"]
    end
    
    subgraph "Pointer Systems"
        FullDoc["Full Document Pointer: []"]
        SentPointer["Sentence Pointer: [[0]]"]
        TermPointer["Term Range Pointer: [[0,1,3]]"]
    end
    
    Document --> Sentence0
    Document --> Sentence1
    
    Sentence0 --> Term00
    Sentence0 --> Term01
    Sentence0 --> Term02
    
    Sentence1 --> Term10
    Sentence1 --> Term11
    
    FullDoc -.-> Document
    SentPointer -.-> Sentence0
    TermPointer -.-> Term01
    TermPointer -.-> Term02
```

A pointer in compromise is typically represented as an array of arrays, where each inner array contains:
- Sentence index
- Term start index (optional, defaults to 0)
- Term end index (optional, defaults to sentence length)
- Start term ID (optional, for integrity checks)
- End term ID (optional, for integrity checks)

Example: `[[0, 1, 3]]` references sentence 0, from term 1 to term 3.

Sources:
- [builds/compromise.js:219-240]()
- [tests/two/match.test.js:1-110]()

## API Structure

The Document Model serves as the foundation for compromise's fluent API. Methods can be chained together to create powerful and expressive text processing pipelines.

```mermaid
flowchart LR
    subgraph "Core Document API"
        direction LR
        Input["Text Input"] --> Document["Document Model"]
        Document --> Selection["Selection Methods"]
        Selection --> Transformation["Transformation Methods"]
        Transformation --> Output["Output Methods"]
    end
    
    subgraph "Selection Methods"
        match["match()"]
        terms["terms()"]
        first["first()/last()"]
        if["if()/ifNo()"]
    end
    
    subgraph "Transformation Methods"
        replace["replace()"]
        transform["toLowerCase()
        toUpperCase()
        etc..."]
        insert["append()/prepend()"]
    end
    
    subgraph "Output Methods"
        text["text()"]
        json["json()"]
        out["out()"]
    end
```

### View Creation and Manipulation

Creating and manipulating Views is the primary way to interact with processed text:

```javascript
// Create a new document
let doc = nlp('The quick brown fox jumps over the lazy dog')

// Create a view of specific terms
let subject = doc.match('quick brown fox')

// Create a new view through filtering
let adjectives = doc.match('#Adjective')
```

The immutable nature of Views means that operations create new Views rather than modifying existing ones, allowing for safe method chaining:

```javascript
doc.match('fox')
   .append('and wolf')
   .toUpperCase()
   .text() // "FOX AND WOLF"
```

Sources:
- [builds/compromise.js:166-185]()
- [tests/two/match.test.js:64-110]()

## Caching System

For performance optimization, compromise implements a caching system that speeds up repeated operations on the same document:

```mermaid
flowchart TB
    subgraph "Document Operations"
        Doc["Document"]
        Match["match()"]
        Cache["Document Cache"]
        
        Doc --> Match
        Match --> |"cache result"| Cache
        Cache --> |"skip redundant processing"| Match
    end
```

The caching system:
1. Creates a set of all terms' normal forms, tags, and other properties for each sentence
2. Uses these sets to quickly exclude sentences that cannot match certain patterns
3. Avoids reprocessing sentences when the same pattern is applied multiple times

The cache can be explicitly managed with `cache()` and `uncache()` methods.

Sources:
- [builds/compromise.js:23-48]()
- [builds/compromise.js:76-77]()

## Text Manipulation

The Document Model supports sophisticated text manipulation operations that preserve the linguistic structure:

```mermaid
flowchart LR
    subgraph "Text Manipulation Operations"
        original["Original View"]
        replace["replace() / replaceWith()"]
        insert["insert() / append() / prepend()"]
        delete["delete() / remove()"]
        transform["transform() / toLowerCase() / etc."]
        
        original --> replace
        original --> insert
        original --> delete
        original --> transform
    end
```

These operations:
1. Create new Views with modified document content
2. Maintain proper sentence and term boundaries
3. Preserve appropriate whitespace and punctuation
4. Update pointers to reflect changes in document structure

Sources:
- [builds/compromise.js:272-289]()
- [builds/compromise.js:299-332]()

## Integration with the Processing Pipeline

The Document Model connects directly with the parsing and processing pipeline:

```mermaid
flowchart TB
    Text["Text Input"] --> Tokenize["Tokenizer"]
    Tokenize --> Terms["Term Objects"]
    Terms --> Document["Document Structure"]
    Document --> Tagger["Tagging System"]
    Tagger --> |"adds tags"| Terms
    Document --> View["View API"]
    
    subgraph "User Interaction"
        View --> Match["match()"]
        View --> Transform["transform()"]
        View --> Output["output"]
    end
```

This integration enables:
1. Creating document structures from raw text
2. Analyzing and transforming text through the View API
3. Accessing linguistic information through term properties and tags
4. Converting processed text back into various output formats

Sources:
- [builds/compromise.js:123-141]()
- [builds/compromise.js:263-265]()

## Term Identification System

Each term in the document has a unique ID generated to maintain integrity during transformations:

```javascript
// ID generation structure:
// {normalizedText}|{randomUniqueString}
```

This ID system:
1. Ensures terms can be tracked across operations
2. Enables integrity checks when using pointers
3. Helps maintain document consistency during complex manipulations

Sources:
- [builds/compromise.js:146-156]()

## Document Model Usage Example

Here's a simplified example showing the document model in action:

```javascript
// Create a document
let doc = nlp('The quick brown fox jumps over the lazy dog')

// View document structure (internal representation)
/*
[
  [ // Sentence 0
    { text: 'The', normal: 'the', tags: Set(['Determiner']), ... },
    { text: 'quick', normal: 'quick', tags: Set(['Adjective']), ... },
    { text: 'brown', normal: 'brown', tags: Set(['Adjective']), ... },
    // ...more terms
  ]
]
*/

// Create a view of adjectives
let adjectives = doc.match('#Adjective')
// adjectives.pointer = [[0, 1, 2], [0, 7, 8]]
// (points to 'quick' and 'brown' in sentence 0, and 'lazy' in sentence 0)

// Transform the adjectives
let transformed = adjectives.toUpperCase()
// Doesn't modify original document, creates new view with changed terms
```

Sources:
- [tests/two/match.test.js:25-60]()
- [scratch.js:10-17]()

## Summary

The Document Model is the foundational data structure in compromise that enables all text analysis capabilities. It provides:

1. A hierarchical structure for representing text as documents, sentences, and terms
2. Rich term objects with linguistic metadata and tagging
3. An immutable view system for safely manipulating text
4. Pointer-based references for efficient navigation and modification
5. Caching for performance optimization
6. Integration with the processing pipeline for seamless text analysis

Understanding the Document Model is essential for effectively using compromise and extending its functionality through plugins.

Sources:
- [builds/compromise.js:103-119]()
- [package.json:1-14]()

---

# Page: Processing Pipeline

# Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/lexicon/adjectives/adjectives.js](data/lexicon/adjectives/adjectives.js)
- [data/lexicon/nouns/singulars.js](data/lexicon/nouns/singulars.js)
- [data/lexicon/nouns/uncountables.js](data/lexicon/nouns/uncountables.js)
- [data/lexicon/switches/adj-gerund.js](data/lexicon/switches/adj-gerund.js)
- [data/lexicon/switches/adj-noun.js](data/lexicon/switches/adj-noun.js)
- [data/lexicon/switches/adj-past.js](data/lexicon/switches/adj-past.js)
- [data/lexicon/switches/noun-verb.js](data/lexicon/switches/noun-verb.js)
- [data/lexicon/verbs/infinitives.js](data/lexicon/verbs/infinitives.js)
- [plugins/speech/src/compute/soundsLike/transformations.js](plugins/speech/src/compute/soundsLike/transformations.js)
- [scratch.js](scratch.js)
- [src/1-one/lexicon/compute/multi-word.js](src/1-one/lexicon/compute/multi-word.js)
- [src/1-one/lexicon/compute/single-word.js](src/1-one/lexicon/compute/single-word.js)
- [src/1-one/lexicon/lib.js](src/1-one/lexicon/lib.js)
- [src/1-one/lexicon/plugin.js](src/1-one/lexicon/plugin.js)
- [src/1-one/typeahead/compute.js](src/1-one/typeahead/compute.js)
- [src/1-one/typeahead/lib/allPrefixes.js](src/1-one/typeahead/lib/allPrefixes.js)
- [src/1-one/typeahead/lib/index.js](src/1-one/typeahead/lib/index.js)
- [src/1-one/typeahead/plugin.js](src/1-one/typeahead/plugin.js)
- [src/2-two/contraction-two/plugin.js](src/2-two/contraction-two/plugin.js)
- [src/2-two/postTagger/model/adjective/adj-gerund.js](src/2-two/postTagger/model/adjective/adj-gerund.js)
- [src/2-two/postTagger/model/adjective/adj-noun.js](src/2-two/postTagger/model/adjective/adj-noun.js)
- [src/2-two/postTagger/model/adjective/adj-verb.js](src/2-two/postTagger/model/adjective/adj-verb.js)
- [src/2-two/postTagger/model/nouns/nouns.js](src/2-two/postTagger/model/nouns/nouns.js)
- [src/2-two/postTagger/model/verbs/adj-gerund.js](src/2-two/postTagger/model/verbs/adj-gerund.js)
- [src/2-two/postTagger/model/verbs/verb-noun.js](src/2-two/postTagger/model/verbs/verb-noun.js)
- [src/2-two/postTagger/model/verbs/verbs.js](src/2-two/postTagger/model/verbs/verbs.js)
- [src/2-two/preTagger/compute/tagger/2nd-pass/01-case.js](src/2-two/preTagger/compute/tagger/2nd-pass/01-case.js)
- [src/2-two/preTagger/compute/tagger/2nd-pass/02-suffix.js](src/2-two/preTagger/compute/tagger/2nd-pass/02-suffix.js)
- [src/2-two/preTagger/compute/tagger/index.js](src/2-two/preTagger/compute/tagger/index.js)
- [src/2-two/preTagger/model/clues/_adj.js](src/2-two/preTagger/model/clues/_adj.js)
- [src/2-two/preTagger/model/clues/_noun.js](src/2-two/preTagger/model/clues/_noun.js)
- [src/2-two/preTagger/model/clues/_verb.js](src/2-two/preTagger/model/clues/_verb.js)
- [src/2-two/preTagger/model/clues/adj-gerund.js](src/2-two/preTagger/model/clues/adj-gerund.js)
- [src/2-two/preTagger/model/clues/adj-past.js](src/2-two/preTagger/model/clues/adj-past.js)
- [src/2-two/preTagger/model/clues/noun-verb.js](src/2-two/preTagger/model/clues/noun-verb.js)
- [src/2-two/preTagger/model/index.js](src/2-two/preTagger/model/index.js)
- [src/2-two/preTagger/model/lexicon/_data.js](src/2-two/preTagger/model/lexicon/_data.js)
- [src/2-two/preTagger/model/lexicon/frozenLex.js](src/2-two/preTagger/model/lexicon/frozenLex.js)
- [src/2-two/preTagger/model/lexicon/index.js](src/2-two/preTagger/model/lexicon/index.js)
- [src/2-two/preTagger/model/patterns/suffixes.js](src/2-two/preTagger/model/patterns/suffixes.js)
- [src/3-three/numbers/numbers/parse/toNumber/index.js](src/3-three/numbers/numbers/parse/toNumber/index.js)
- [tests/two/freeze/lex.test.js](tests/two/freeze/lex.test.js)
- [tests/two/match.test.js](tests/two/match.test.js)
- [tests/two/tagger/_pennSample.js](tests/two/tagger/_pennSample.js)
- [tests/two/tagger/penn.test.js](tests/two/tagger/penn.test.js)
- [tests/two/variables/gerund.test.js](tests/two/variables/gerund.test.js)

</details>



This document explains how text is processed through the compromise Natural Language Processing (NLP) library, from initial input through tokenization, tagging, and into a usable document object. For information about how to manipulate the processed text, see [Text Manipulation](#4).

## Overview

The compromise library processes text through a multi-stage pipeline that transforms raw text into structured data with linguistic annotations. The pipeline consists of three primary stages:

1. **Tokenization** - Split text into meaningful units (tokens)
2. **Part-of-Speech Tagging** - Assign grammatical categories to tokens
3. **Higher-level Processing** - Apply contextual rules and transformations

```mermaid
flowchart LR
    Input["Text Input"] --> Tokenizer
    Tokenizer --> Terms["Terms"]
    Terms --> PreTagger
    PreTagger --> InitialTags["Initial Tags"]
    
    subgraph "Tag Assignment"
        InitialTags --> LexiconLookup["Lexicon Lookup"]
        InitialTags --> SuffixAnalysis["Suffix Analysis"]
        InitialTags --> ContextualClues["Contextual Rules"]
    end
    
    InitialTags --> PostTagger
    PostTagger --> ResolvedTags["Resolved Tags"]
    ResolvedTags --> View["View Object"]
    
    View --> match["match()"]
    View --> transform["text manipulation"]
    View --> output["text/json output"]
```

Sources:
- [src/1-one/lexicon/compute/multi-word.js]()
- [src/2-two/preTagger/compute/tagger/index.js]()
- [src/2-two/postTagger/model/verbs/verbs.js]()

## Tokenization Stage

Tokenization is the first stage of the processing pipeline, where raw text is split into discrete tokens (words, punctuation, etc.).

### Text to Tokens

The tokenization process includes:
1. Splitting text by whitespace
2. Handling punctuation
3. Recognizing contractions
4. Identifying multi-word terms

```mermaid
flowchart TD
    RawText["Raw Text"] --> Tokenizer
    
    subgraph "Tokenization Process"
        Tokenizer --> Whitespace["Split by Whitespace"]
        Whitespace --> Punctuation["Handle Punctuation"]
        Punctuation --> Contractions["Process Contractions"]
        Contractions --> MultiWord["Identify Multi-word Terms"]
    end
    
    MultiWord --> Tokens["Array of Term Objects"]
```

Multi-word term recognition scans ahead to match phrases like "jack rabbit" or "dive bar" that should be treated as single terms rather than separate words.

Sources:
- [src/1-one/lexicon/compute/multi-word.js]()

## Pre-Tagging Stage

After tokenization, the pre-tagger assigns initial part-of-speech tags to tokens based on the lexicon and simple rules.

### Initial Tag Assignment

The pre-tagger:
1. Looks up words in the lexicon
2. Analyzes word suffixes for clues
3. Uses surrounding context for disambiguation
4. Applies grammar rules

```mermaid
flowchart TD
    Tokens["Array of Term Objects"] --> PreTagger

    subgraph "Pre-Tagging Process"
        PreTagger --> FrozenLex["Frozen Lexicon Lookup"]
        FrozenLex --> SuffixClues["Suffix Analysis"]
        SuffixClues --> Contextual["Contextual Clues"]
        Contextual --> PatternRules["Apply Pattern Rules"]
    end

    PatternRules --> InitialTags["Terms with Initial Tags"]
```

The pre-tagger uses several sources of information:

| Information Source | Description | Example |
|--------------------|-------------|---------|
| Frozen Lexicon | Dictionary of words with known parts of speech | "the" → Determiner |
| Suffix Analysis | Examines word endings for clues | "-ing" → likely Gerund |
| Contextual Clues | Uses surrounding words | After determiner → likely Noun |
| Pattern Rules | Grammar patterns | "would [X]" → X is likely a Verb |

Sources:
- [src/2-two/preTagger/compute/tagger/index.js]()
- [src/2-two/preTagger/model/lexicon/frozenLex.js]()
- [src/2-two/preTagger/model/patterns/suffixes.js]()
- [src/2-two/preTagger/model/clues/_noun.js]()
- [src/2-two/preTagger/model/clues/_verb.js]()

## Tag Disambiguation System

One of the core challenges in NLP is resolving ambiguous words that can function as different parts of speech. Compromise uses several strategies to disambiguate these cases.

### Switch Words

Switch words are terms that can function as different parts of speech depending on context. The system uses special handling for these ambiguous cases.

```mermaid
flowchart TD
    Term["Ambiguous Term"] --> SwitchDetector["Switch Word Detector"]
    
    SwitchDetector --> NounVerb["Noun-Verb Switch"]
    SwitchDetector --> AdjNoun["Adjective-Noun Switch"]
    SwitchDetector --> AdjGerund["Adjective-Gerund Switch"]
    SwitchDetector --> AdjPast["Adjective-Past Switch"]
    
    NounVerb & AdjNoun & AdjGerund & AdjPast --> ContextRules["Apply Context Rules"]
    
    ContextRules --> ResolvedTag["Resolved Part of Speech"]
```

Examples of ambiguous switch words:

| Word Type | Examples | Resolution Strategy |
|-----------|----------|---------------------|
| Noun-Verb | "plan", "hope", "cost" | Context rules like "the [X]" → Noun |
| Adj-Noun | "red", "commercial" | Position relative to determiners |
| Adj-Gerund | "amazing", "stunning" | Before nouns vs. after auxiliaries |
| Adj-Past | "confused", "tired" | Position in sentence |

Sources:
- [data/lexicon/switches/noun-verb.js]()
- [data/lexicon/switches/adj-noun.js]()
- [data/lexicon/switches/adj-gerund.js]()
- [data/lexicon/switches/adj-past.js]()

## Post-Tagging Stage

The post-tagger refines the POS tags assigned by the pre-tagger, applying more sophisticated rules and resolving ambiguities.

### Tag Refinement

The post-tagger:
1. Applies contextual rules
2. Resolves ambiguous tags
3. Handles special cases
4. Corrects likely tagging errors

```mermaid
flowchart TD
    InitialTags["Terms with Initial Tags"] --> PostTagger
    
    subgraph "Post-Tagging Process"
        PostTagger --> NounRules["Noun Rules"]
        NounRules --> VerbRules["Verb Rules"]
        VerbRules --> AdjRules["Adjective Rules"]
        AdjRules --> DisambigRules["Disambiguation Rules"]
    end
    
    DisambigRules --> FinalTags["Terms with Final Tags"]
```

### Verb-Noun Disambiguation

A critical function of the post-tagger is resolving ambiguities between verbs and nouns, which is one of the most common sources of tagging errors.

Examples of verb-noun disambiguation rules:

| Pattern | Example | Resolution |
|---------|---------|------------|
| "the [X]" | "the run" | X → Noun |
| "[X] the" | "run the" | X → Verb |
| "to [X]" | "to walk" | X → Verb (Infinitive) |
| "has [X]ed" | "has walked" | X → Verb (Past Participle) |

Sources:
- [src/2-two/postTagger/model/nouns/nouns.js]()
- [src/2-two/postTagger/model/verbs/verb-noun.js]()
- [src/2-two/postTagger/model/verbs/verbs.js]()
- [src/2-two/postTagger/model/adjective/adj-verb.js]()

## Lexical Resources

The compromise library relies on extensive lexical resources to support its tagging process.

### Lexicon System

The lexicon contains dictionaries of words with their known parts of speech, supporting the tagging process.

```mermaid
flowchart TD
    subgraph "Lexicon System"
        CoreLexicon["Core Lexicon"]
        SwitchWords["Switch Words"]
        Singulars["Singular Nouns"]
        Uncountable["Uncountable Nouns"]
        Infinitives["Verb Infinitives"]
        Adjectives["Adjectives"]
    end
    
    CoreLexicon --> TaggingSystem["Tagging System"]
    SwitchWords --> TaggingSystem
    Singulars --> TaggingSystem
    Uncountable --> TaggingSystem
    Infinitives --> TaggingSystem
    Adjectives --> TaggingSystem
```

Notable lexical resources:

| Lexical Resource | Purpose | Example Words |
|------------------|---------|---------------|
| Singulars | Nouns without regular plural form | "picnic", "tactic", "medic" |
| Uncountables | Mass nouns without plural forms | "anger", "advice", "equipment" |
| Infinitives | Base form verbs | "abandon", "achieve", "become" |
| Adjectives | Descriptive words | "amazing", "perfect", "ultra" |
| Switch Words | Words with multiple POS | "plan", "light", "fire" |

Sources:
- [data/lexicon/nouns/singulars.js]()
- [data/lexicon/nouns/uncountables.js]()
- [data/lexicon/verbs/infinitives.js]()
- [data/lexicon/adjectives/adjectives.js]()
- [data/lexicon/switches/noun-verb.js]()

## Document Model Creation

After tagging is complete, the system creates a document model that represents the processed text.

### View Creation

The final stage of the processing pipeline creates a View object that provides an interface for working with the processed text.

```mermaid
flowchart TD
    FinalTags["Terms with Final Tags"] --> DocumentCreation["Document Creation"]
    
    subgraph "Document Structure"
        DocumentCreation --> Document["Document Object"]
        Document --> Views["View Objects"]
        Views --> Terms["Term Objects"]
        Terms --> Methods["API Methods"]
    end
    
    Methods --> match["match()"]
    Methods --> transform["transform()"]
    Methods --> json["json()"]
    Methods --> text["text()"]
```

The document model provides:
1. Access to the tagged terms
2. Methods for querying and matching patterns
3. Functions for transforming text
4. Output formats (text, JSON)

With this document model, users can perform operations like:
- Finding all nouns: `.nouns()`
- Matching patterns: `.match('the #Adjective #Noun')`
- Transforming text: `.replace('X', 'Y')`

Sources:
- [tests/two/match.test.js]()
- [tests/two/tagger/_pennSample.js]()

## Testing and Accuracy

The compromise library includes extensive tests to verify the accuracy of its processing pipeline.

### Tagging Accuracy

The system is tested against known-correct tagging examples:

```javascript
// Examples from Penn Treebank sample
{
  text: 'Dr. Talcott led a team of researchers from the National Cancer Institute and the medical schools of Harvard University and Boston University.',
  tags: 'NNP, NNP, VBD, DT, NN, IN, NNS, IN, DT, NNP, NNP, NNP, CC, DT, JJ, NNS, IN, NNP, NNP, CC, NNP, NNP',
}
```

Tagging accuracy is continually improved through the addition of new rules and lexical resources.

Sources:
- [tests/two/tagger/_pennSample.js]()
- [tests/two/match.test.js]()

## Conclusion

The compromise processing pipeline transforms raw text into a structured, tagged document that can be queried and manipulated. The pipeline's strength comes from its multi-stage approach:

1. Tokenization breaks text into manageable units
2. Pre-tagging assigns initial POS tags
3. Tag disambiguation resolves ambiguous cases
4. Post-tagging refines and corrects tags
5. Document creation builds an accessible interface

This layered approach allows the library to handle complex natural language while maintaining efficiency and accuracy.

---

# Page: Lexicon System

# Lexicon System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/lexicon/adjectives/adjectives.js](data/lexicon/adjectives/adjectives.js)
- [data/lexicon/index.js](data/lexicon/index.js)
- [data/lexicon/nouns/actors.js](data/lexicon/nouns/actors.js)
- [data/lexicon/nouns/organizations.js](data/lexicon/nouns/organizations.js)
- [data/lexicon/nouns/properNouns.js](data/lexicon/nouns/properNouns.js)
- [data/lexicon/nouns/singulars.js](data/lexicon/nouns/singulars.js)
- [data/lexicon/nouns/sportsTeams.js](data/lexicon/nouns/sportsTeams.js)
- [data/lexicon/nouns/uncountables.js](data/lexicon/nouns/uncountables.js)
- [data/lexicon/people/femaleNames.js](data/lexicon/people/femaleNames.js)
- [data/lexicon/people/lastnames.js](data/lexicon/people/lastnames.js)
- [data/lexicon/people/maleNames.js](data/lexicon/people/maleNames.js)
- [data/lexicon/people/people.js](data/lexicon/people/people.js)
- [data/lexicon/places/cities.js](data/lexicon/places/cities.js)
- [data/lexicon/places/countries.js](data/lexicon/places/countries.js)
- [data/lexicon/places/places.js](data/lexicon/places/places.js)
- [data/lexicon/switches/actor-verb.js](data/lexicon/switches/actor-verb.js)
- [data/lexicon/switches/adj-gerund.js](data/lexicon/switches/adj-gerund.js)
- [data/lexicon/switches/adj-noun.js](data/lexicon/switches/adj-noun.js)
- [data/lexicon/switches/adj-past.js](data/lexicon/switches/adj-past.js)
- [data/lexicon/switches/noun-verb.js](data/lexicon/switches/noun-verb.js)
- [data/lexicon/switches/person-adj.js](data/lexicon/switches/person-adj.js)
- [data/lexicon/switches/person-noun.js](data/lexicon/switches/person-noun.js)
- [data/lexicon/switches/person-place.js](data/lexicon/switches/person-place.js)
- [data/lexicon/switches/person-verb.js](data/lexicon/switches/person-verb.js)
- [data/lexicon/verbs/infinitives.js](data/lexicon/verbs/infinitives.js)
- [scratch.js](scratch.js)
- [src/2-two/postTagger/model/adjective/adj-gerund.js](src/2-two/postTagger/model/adjective/adj-gerund.js)
- [src/2-two/postTagger/model/adjective/adj-noun.js](src/2-two/postTagger/model/adjective/adj-noun.js)
- [src/2-two/postTagger/model/nouns/nouns.js](src/2-two/postTagger/model/nouns/nouns.js)
- [src/2-two/postTagger/model/nouns/organizations.js](src/2-two/postTagger/model/nouns/organizations.js)
- [src/2-two/postTagger/model/nouns/places.js](src/2-two/postTagger/model/nouns/places.js)
- [src/2-two/postTagger/model/person/person-phrase.js](src/2-two/postTagger/model/person/person-phrase.js)
- [src/2-two/postTagger/model/verbs/verb-noun.js](src/2-two/postTagger/model/verbs/verb-noun.js)
- [src/2-two/preTagger/compute/tagger/3rd-pass/04-placeWords.js](src/2-two/preTagger/compute/tagger/3rd-pass/04-placeWords.js)
- [src/2-two/preTagger/compute/tagger/3rd-pass/_adhoc.js](src/2-two/preTagger/compute/tagger/3rd-pass/_adhoc.js)
- [src/2-two/preTagger/methods/looksPlural.js](src/2-two/preTagger/methods/looksPlural.js)
- [src/2-two/preTagger/methods/transform/nouns/toSingular/index.js](src/2-two/preTagger/methods/transform/nouns/toSingular/index.js)
- [src/2-two/preTagger/model/_expand/index.js](src/2-two/preTagger/model/_expand/index.js)
- [src/2-two/preTagger/model/clues/_noun.js](src/2-two/preTagger/model/clues/_noun.js)
- [src/2-two/preTagger/model/clues/_verb.js](src/2-two/preTagger/model/clues/_verb.js)
- [src/2-two/preTagger/model/clues/actor-verb.js](src/2-two/preTagger/model/clues/actor-verb.js)
- [src/2-two/preTagger/model/clues/adj-noun.js](src/2-two/preTagger/model/clues/adj-noun.js)
- [src/2-two/preTagger/model/clues/adj-present.js](src/2-two/preTagger/model/clues/adj-present.js)
- [src/2-two/preTagger/model/clues/index.js](src/2-two/preTagger/model/clues/index.js)
- [src/2-two/preTagger/model/clues/noun-verb.js](src/2-two/preTagger/model/clues/noun-verb.js)
- [src/2-two/preTagger/model/lexicon/_data.js](src/2-two/preTagger/model/lexicon/_data.js)
- [src/2-two/preTagger/model/patterns/suffixes.js](src/2-two/preTagger/model/patterns/suffixes.js)
- [src/2-two/preTagger/model/placeWords.js](src/2-two/preTagger/model/placeWords.js)
- [src/3-three/topics/places/find.js](src/3-three/topics/places/find.js)
- [tests/three/people/people.test.js](tests/three/people/people.test.js)
- [tests/three/places.test.js](tests/three/places.test.js)
- [tests/two/match.test.js](tests/two/match.test.js)
- [tests/two/plugin/addTags.ignore.js](tests/two/plugin/addTags.ignore.js)
- [tests/two/tagger/_pennSample.js](tests/two/tagger/_pennSample.js)
- [tests/two/tagger/actors.test.js](tests/two/tagger/actors.test.js)
- [tests/two/tagger/lexicon.test.js](tests/two/tagger/lexicon.test.js)
- [tests/two/tagger/multi.test.js](tests/two/tagger/multi.test.js)
- [tests/two/variables/person-match.test.js](tests/two/variables/person-match.test.js)

</details>



The Lexicon System is the core knowledge base that powers compromise's language understanding capabilities. It provides the word definitions, part-of-speech information, and linguistic metadata that enables the library to accurately parse and analyze text. This system is a critical component of the middle layer in compromise's three-tier architecture.

For information about how parts of speech are identified and disambiguated, see [Part-of-Speech Tagging](#3.1). For entity recognition, see [Entity Recognition](#3.2).

## Overview

The Lexicon System serves as the linguistic database that compromise uses to recognize and categorize words. It contains information about:

- Word categorization (nouns, verbs, adjectives, etc.)
- Word properties (singular, plural, tenses, etc.)
- Special cases and exceptions
- Words with multiple possible interpretations

The system not only provides static word definitions but also includes mechanisms for handling words not explicitly defined through pattern recognition and transformation rules.

```mermaid
flowchart TD
    subgraph "Lexical Resources"
        LexicalData["Lexical Data Files"]
        SwitchWords["Switch Words"]
    end

    subgraph "Processing"
        PreTagger["PreTagger"]
        PostTagger["PostTagger"]
    end

    LexicalData --> |"Loaded into"| PreTagger
    SwitchWords --> |"Configure"| PreTagger
    PreTagger --> |"Initial Tags"| PostTagger
    PostTagger --> |"Resolved Tags"| TaggedTerms["Tagged Terms"]
```

Sources: [src/2-two/preTagger/model/lexicon/_data.js](), [data/lexicon/index.js]()

## Lexicon Data Structure

The lexicon data is organized into specialized collections that are compressed for efficiency. These collections include word lists categorized by part of speech and other properties.

### Core Lexicon Categories

```mermaid
graph TD
    Lexicon["Lexicon System"]
    Lexicon --> Nouns["Nouns"]
    Lexicon --> Verbs["Verbs"]
    Lexicon --> Adjectives["Adjectives"]
    Lexicon --> SpecialCategories["Special Categories"]
    
    Nouns --> Singular["Singular Nouns"]
    Nouns --> Plural["Plural Nouns"]
    Nouns --> Uncountable["Uncountable Nouns"]
    
    Verbs --> Infinitive["Infinitives"]
    Verbs --> PastTense["Past Tense"]
    Verbs --> PresentTense["Present Tense"]
    Verbs --> Participles["Participles"]
    
    Adjectives --> Base["Base Adjectives"]
    Adjectives --> Comparative["Comparatives"]
    Adjectives --> Superlative["Superlatives"]
    
    SpecialCategories --> Demonyms["Demonyms"]
    SpecialCategories --> ProperNouns["Proper Nouns"]
    SpecialCategories --> Organizations["Organizations"]
    SpecialCategories --> Expressions["Expressions"]
```

Sources: [data/lexicon/nouns/singulars.js](), [data/lexicon/nouns/uncountables.js](), [data/lexicon/verbs/infinitives.js](), [data/lexicon/adjectives/adjectives.js]()

### Lexicon Storage Format

The lexicon data is stored in a compressed format for efficient loading and memory usage. Here's an example of the compressed format for some parts of speech:

```javascript
// From src/2-two/preTagger/model/lexicon/_data.js
export default {
  "Comparative": "true¦bett1f0;arth0ew0in0;er",
  "Superlative": "true¦earlier",
  "PresentTense": "true¦bests,sounds",
  "Condition": "true¦lest,unless",
  "PastTense": "true¦began,came,d4had,kneel3l2m0sa4we1;ea0sg2;nt;eap0i0;ed;id"
  // ... more compressed data
}
```

This compressed format encodes the word lists efficiently while maintaining the ability to quickly check if a word belongs to a specific category.

Sources: [src/2-two/preTagger/model/lexicon/_data.js]()

## Switch Words

One of the core challenges in natural language processing is dealing with words that can function as multiple parts of speech depending on context. The Lexicon System handles these cases through "switch words" - predefined lists of words known to have multiple grammatical functions.

### Types of Switch Words

```mermaid
graph TD
    SwitchWords["Switch Words"]
    SwitchWords --> NounVerb["Noun-Verb"]
    SwitchWords --> AdjNoun["Adjective-Noun"]
    SwitchWords --> AdjGerund["Adjective-Gerund"]
    SwitchWords --> AdjPast["Adjective-Past"]
    SwitchWords --> PersonNoun["Person-Noun"]
    SwitchWords --> ActorVerb["Actor-Verb"]
    
    NounVerb --> Example1["Examples:<br>attempt, care, <br>challenge, control"]
    AdjNoun --> Example2["Examples:<br>adult, classic, <br>commercial, complex"]
    AdjGerund --> Example3["Examples:<br>aging, amazing, <br>concerning, disturbing"]
    AdjPast --> Example4["Examples:<br>abandoned, <br>advanced, aged"]
```

Sources: [data/lexicon/switches/noun-verb.js](), [data/lexicon/switches/adj-noun.js](), [data/lexicon/switches/adj-gerund.js](), [data/lexicon/switches/adj-past.js](), [data/lexicon/switches/adj-noun.js]()

### Example: Noun-Verb Switch Words

The noun-verb ambiguity is one of the most common in English. Here's a snippet from the noun-verb switch words file:

```javascript
// From data/lexicon/switches/noun-verb.js
export default [
  'abuse',
  'access',
  'account',
  'act',
  'address',
  'aim',
  // ... hundreds more words that can be both nouns and verbs
]
```

When the system encounters these words, it uses contextual clues and patterns to determine whether they're functioning as nouns or verbs in the specific context.

Sources: [data/lexicon/switches/noun-verb.js]()

## Lexicon Tagging Process

The Lexicon System operates through a two-stage tagging process:

1. **PreTagger**: Makes initial part-of-speech assignments based on lexicon lookup, suffix patterns, and basic clues
2. **PostTagger**: Refines these tags using contextual rules and resolves ambiguities

```mermaid
sequenceDiagram
    participant Text as "Input Text"
    participant Tokenizer as "Tokenizer"
    participant PreTagger as "PreTagger"
    participant PostTagger as "PostTagger"
    participant Output as "Tagged Output"

    Text->>Tokenizer: Raw text
    Tokenizer->>PreTagger: Tokenized terms
    
    Note over PreTagger: 1. Lexicon lookup<br>2. Apply suffix rules<br>3. Use contextual clues<br>4. Expand unknown words
    
    PreTagger->>PostTagger: Terms with initial tags
    
    Note over PostTagger: 1. Apply contextual rules<br>2. Disambiguate switch words<br>3. Fix common errors<br>4. Handle phrases
    
    PostTagger->>Output: Terms with final tags
```

Sources: [src/2-two/preTagger/model/lexicon/_data.js](), [src/2-two/postTagger/model/nouns/nouns.js](), [src/2-two/postTagger/model/verbs/verb-noun.js]()

### PreTagger Process

The PreTagger is responsible for the initial assignment of part-of-speech tags based on:

1. **Direct Lexicon Lookup**: Checking if a word exists in the lexicon data
2. **Suffix Patterns**: Using word endings to guess part of speech
3. **Basic Contextual Clues**: Using surrounding words for hints
4. **Expansion Mechanisms**: For words not in the lexicon

```javascript
// Example of suffix patterns used by the PreTagger
// From src/2-two/preTagger/model/patterns/suffixes.js
export default [
  null,
  null,
  {
    //2-letter suffixes
    ea: 'Singular',
    ia: 'Noun',
    ic: 'Adjective',
    ly: 'Adverb',
    "'n": 'Verb',
    "'t": 'Verb',
  },
  {
    //3-letter suffixes
    oed: 'PastTense',
    ued: 'PastTense',
    xed: 'PastTense',
    // ... more suffixes
  },
  // ... longer suffixes
]
```

Sources: [src/2-two/preTagger/model/patterns/suffixes.js](), [src/2-two/preTagger/model/clues/_noun.js](), [src/2-two/preTagger/model/clues/_verb.js]()

### PostTagger Process

The PostTagger applies more sophisticated rules to refine and correct the initial tags:

1. **Contextual Rules**: More complex patterns based on word sequences
2. **Disambiguation Logic**: For resolving switch words
3. **Error Correction**: Fixing common tagging mistakes
4. **Phrase Recognition**: Handling multi-word expressions

```javascript
// Example of PostTagger rules for identifying nouns
// From src/2-two/postTagger/model/nouns/nouns.js
export default [
  // do the dance
  { match: '#Infinitive (this|that|the) [#Infinitive]', group: 0, tag: 'Noun', reason: 'do-this-dance' },
  //running-a-show
  { match: '#Gerund #Determiner [#Infinitive]', group: 0, tag: 'Noun', reason: 'running-a-show' },
  // ... many more rules
]
```

Sources: [src/2-two/postTagger/model/nouns/nouns.js](), [src/2-two/postTagger/model/verbs/verb-noun.js]()

## Lexicon Expansion Mechanisms

A key feature of the Lexicon System is its ability to handle words that aren't explicitly defined in its data files. This is achieved through:

1. **Suffix-based Identification**: Recognizing parts of speech based on common endings
2. **Transformation Rules**: Applying known patterns like pluralization and conjugation
3. **Contextual Inference**: Using surrounding words to deduce the likely function

```mermaid
flowchart TD
    Unknown["Unknown Word"]
    Expansion["Expansion System"]
    Suffix["Suffix Analysis"]
    Transform["Transformations"]
    Context["Contextual Clues"]
    Tagged["Tagged Word"]
    
    Unknown --> Expansion
    Expansion --> Suffix
    Expansion --> Transform
    Expansion --> Context
    
    Suffix --> Tagged
    Transform --> Tagged
    Context --> Tagged
    
    subgraph "Transformation Types"
        Pluralize["Pluralization<br>(door → doors)"]
        Conjugate["Conjugation<br>(walk → walked)"]
        Comparative["Comparison<br>(big → bigger)"]
    end
    
    Transform --> Pluralize
    Transform --> Conjugate
    Transform --> Comparative
```

Sources: [src/2-two/preTagger/model/_expand/index.js](), [src/2-two/preTagger/model/_expand/irregulars.js]()

The expansion system allows compromise to handle a much larger vocabulary than what's explicitly defined in its lexicon files, making it more flexible and adaptable to various types of text.

## Testing and Evaluation

The Lexicon System is extensively tested against known-good examples to ensure accurate part-of-speech tagging:

1. **Unit Tests**: Testing individual word tagging
2. **Penn Treebank Samples**: Testing against a standard linguistics corpus
3. **Edge Cases**: Testing specially ambiguous or difficult cases

```javascript
// Example of lexicon tagging tests
// From tests/two/match.test.js
let arr = [
  ['toronto', '#City'],
  ['mexico', '#Country'],
  ['august', '#Month'],
  ['really', '#Adverb'],
  ['each', '#Determiner'],
  // ... many more test cases
]
```

```javascript
// Testing against Penn Treebank samples
// From tests/two/tagger/_pennSample.js
export default [
  {
    text: 'Dr. Talcott led a team of researchers from the National Cancer Institute and the medical schools of Harvard University and Boston University.',
    tags: 'NNP, NNP, VBD, DT, NN, IN, NNS, IN, DT, NNP, NNP, NNP, CC, DT, JJ, NNS, IN, NNP, NNP, CC, NNP, NNP',
  },
  // ... more test cases
]
```

Sources: [tests/two/match.test.js](), [tests/two/tagger/_pennSample.js]()

## Integrating with the Compromise Pipeline

The Lexicon System is a critical component in compromise's overall processing pipeline:

```mermaid
flowchart LR
    Text["Text Input"] --> Tokenizer["Tokenizer<br>(one module)"]
    Tokenizer --> PreTagger["PreTagger<br>(two module)"]
    PreTagger --> PostTagger["PostTagger<br>(two module)"]
    PostTagger --> Parser["Parsing<br>(three module)"]
    Parser --> Output["Final Output"]
    
    subgraph "Lexicon System"
        LexData["Lexical Data"]
        SwitchData["Switch Words"]
        ExpandRules["Expansion Rules"]
    end
    
    LexData --> |"Used by"| PreTagger
    SwitchData --> |"Used by"| PreTagger
    ExpandRules --> |"Used by"| PreTagger
    
    LexData --> |"Used by"| PostTagger
    SwitchData --> |"Used by"| PostTagger
```

Sources: [scratch.js]()

The Lexicon System provides the linguistic knowledge that drives both the initial tagging and subsequent refinement of part-of-speech assignments, forming the foundation for all higher-level text analysis in compromise.

## Conclusion

The Lexicon System in compromise is a sophisticated linguistic knowledge base that:

1. Provides comprehensive word categorization and properties
2. Handles ambiguous words through switch word definitions
3. Expands beyond its explicit vocabulary through transformation rules
4. Uses a two-stage tagging process to achieve accurate results

This system powers compromise's ability to accurately understand and analyze natural language text, serving as the foundation for all higher-level text processing capabilities.

---

# Page: Part-of-Speech Tagging

# Part-of-Speech Tagging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/lexicon/adjectives/adjectives.js](data/lexicon/adjectives/adjectives.js)
- [data/lexicon/nouns/singulars.js](data/lexicon/nouns/singulars.js)
- [data/lexicon/nouns/uncountables.js](data/lexicon/nouns/uncountables.js)
- [data/lexicon/switches/adj-gerund.js](data/lexicon/switches/adj-gerund.js)
- [data/lexicon/switches/adj-noun.js](data/lexicon/switches/adj-noun.js)
- [data/lexicon/switches/adj-past.js](data/lexicon/switches/adj-past.js)
- [data/lexicon/switches/noun-verb.js](data/lexicon/switches/noun-verb.js)
- [data/lexicon/verbs/infinitives.js](data/lexicon/verbs/infinitives.js)
- [plugins/speech/src/compute/soundsLike/transformations.js](plugins/speech/src/compute/soundsLike/transformations.js)
- [scratch.js](scratch.js)
- [src/1-one/lexicon/compute/multi-word.js](src/1-one/lexicon/compute/multi-word.js)
- [src/1-one/lexicon/compute/single-word.js](src/1-one/lexicon/compute/single-word.js)
- [src/1-one/lexicon/lib.js](src/1-one/lexicon/lib.js)
- [src/1-one/lexicon/plugin.js](src/1-one/lexicon/plugin.js)
- [src/1-one/typeahead/compute.js](src/1-one/typeahead/compute.js)
- [src/1-one/typeahead/lib/allPrefixes.js](src/1-one/typeahead/lib/allPrefixes.js)
- [src/1-one/typeahead/lib/index.js](src/1-one/typeahead/lib/index.js)
- [src/1-one/typeahead/plugin.js](src/1-one/typeahead/plugin.js)
- [src/2-two/contraction-two/plugin.js](src/2-two/contraction-two/plugin.js)
- [src/2-two/postTagger/model/adjective/adj-gerund.js](src/2-two/postTagger/model/adjective/adj-gerund.js)
- [src/2-two/postTagger/model/adjective/adj-noun.js](src/2-two/postTagger/model/adjective/adj-noun.js)
- [src/2-two/postTagger/model/adjective/adj-verb.js](src/2-two/postTagger/model/adjective/adj-verb.js)
- [src/2-two/postTagger/model/nouns/nouns.js](src/2-two/postTagger/model/nouns/nouns.js)
- [src/2-two/postTagger/model/verbs/adj-gerund.js](src/2-two/postTagger/model/verbs/adj-gerund.js)
- [src/2-two/postTagger/model/verbs/verb-noun.js](src/2-two/postTagger/model/verbs/verb-noun.js)
- [src/2-two/postTagger/model/verbs/verbs.js](src/2-two/postTagger/model/verbs/verbs.js)
- [src/2-two/preTagger/compute/tagger/2nd-pass/01-case.js](src/2-two/preTagger/compute/tagger/2nd-pass/01-case.js)
- [src/2-two/preTagger/compute/tagger/2nd-pass/02-suffix.js](src/2-two/preTagger/compute/tagger/2nd-pass/02-suffix.js)
- [src/2-two/preTagger/compute/tagger/index.js](src/2-two/preTagger/compute/tagger/index.js)
- [src/2-two/preTagger/model/clues/_adj.js](src/2-two/preTagger/model/clues/_adj.js)
- [src/2-two/preTagger/model/clues/_noun.js](src/2-two/preTagger/model/clues/_noun.js)
- [src/2-two/preTagger/model/clues/_verb.js](src/2-two/preTagger/model/clues/_verb.js)
- [src/2-two/preTagger/model/clues/adj-gerund.js](src/2-two/preTagger/model/clues/adj-gerund.js)
- [src/2-two/preTagger/model/clues/adj-past.js](src/2-two/preTagger/model/clues/adj-past.js)
- [src/2-two/preTagger/model/clues/noun-verb.js](src/2-two/preTagger/model/clues/noun-verb.js)
- [src/2-two/preTagger/model/index.js](src/2-two/preTagger/model/index.js)
- [src/2-two/preTagger/model/lexicon/_data.js](src/2-two/preTagger/model/lexicon/_data.js)
- [src/2-two/preTagger/model/lexicon/frozenLex.js](src/2-two/preTagger/model/lexicon/frozenLex.js)
- [src/2-two/preTagger/model/lexicon/index.js](src/2-two/preTagger/model/lexicon/index.js)
- [src/2-two/preTagger/model/patterns/suffixes.js](src/2-two/preTagger/model/patterns/suffixes.js)
- [src/3-three/numbers/numbers/parse/toNumber/index.js](src/3-three/numbers/numbers/parse/toNumber/index.js)
- [tests/two/freeze/lex.test.js](tests/two/freeze/lex.test.js)
- [tests/two/match.test.js](tests/two/match.test.js)
- [tests/two/tagger/_pennSample.js](tests/two/tagger/_pennSample.js)
- [tests/two/tagger/penn.test.js](tests/two/tagger/penn.test.js)
- [tests/two/variables/gerund.test.js](tests/two/variables/gerund.test.js)

</details>



Part-of-Speech (POS) tagging is a fundamental component in the Compromise natural language processing library. It sits between tokenization and phrase analysis in the processing pipeline, responsible for assigning grammatical categories (such as noun, verb, adjective) to each word in a text.

This document explains how Compromise handles POS tagging, including its lexicon-based approach, how it resolves ambiguities, and how the tagging process flows through the system. For information about tokenization, see [Core Architecture](#2) and [Document Model](#2.1).

## Tagging Process Overview

Compromise's POS tagging system follows a multi-phase approach to achieve high accuracy while maintaining performance.

```mermaid
flowchart LR
    Text["Input Text"] --> Tokenizer["Tokenization\n(one.js)"]
    Tokenizer --> Terms["Terms"]
    Terms --> PreTagger["PreTagger\n(first-pass tagging)"]
    PreTagger --> InitialTags["Terms with\nInitial Tags"]
    
    subgraph "Tag Assignment"
        InitialTags --> LexiconLookup["1. Lexicon Lookup"]
        LexiconLookup --> SuffixRules["2. Suffix Rules"]
        SuffixRules --> ContextClues["3. Context Clues"]
    end
    
    ContextClues --> PostTagger["PostTagger\n(refinement rules)"]
    PostTagger --> FinalTags["Resolved POS Tags"]
    FinalTags --> TaggedDoc["Tagged Document"]
```

The POS tagging process consists of:

1. **PreTagger**: Assigns initial tags based on lexicon lookups and morphological features
2. **Tag Assignment**: Uses multiple techniques to determine the most likely tag
3. **PostTagger**: Applies contextual rules to refine tags and resolve ambiguities

Sources: `src/2-two/preTagger/compute/tagger/index.js`, `src/2-two/postTagger/model/nouns/nouns.js`, `src/2-two/postTagger/model/verbs/verbs.js`

## Lexicon System

Compromise uses a comprehensive lexicon system as the foundation of its tagging process. The lexicon maps words to their appropriate part-of-speech tags.

```mermaid
graph TD
    subgraph "Lexicon System"
        CoreLexicon["Core Lexicon"] --> PartOfSpeech["Part of Speech Categories"]
        PartOfSpeech --> Nouns["Nouns"]
        PartOfSpeech --> Verbs["Verbs"]
        PartOfSpeech --> Adjectives["Adjectives"]
        PartOfSpeech --> Others["Other Categories"]
        
        Nouns --> Singular["Singular\n(bottle, house)"]
        Nouns --> Plural["Plural\n(bottles, houses)"]
        Nouns --> Uncountable["Uncountable\n(water, advice)"]
        
        Verbs --> Infinitive["Infinitive\n(walk, talk)"]
        Verbs --> Present["Present Tense\n(walks, talks)"]
        Verbs --> Past["Past Tense\n(walked, talked)"]
        
        SwitchWords["Switch Words\n(ambiguous words)"] --> NounVerb["Noun-Verb\n(run, walk, charge)"]
        SwitchWords --> AdjNoun["Adjective-Noun\n(novel, mobile)"]
        SwitchWords --> AdjGerund["Adjective-Gerund\n(amusing, boring)"]
    end
```

### Core Lexical Data

The lexicon consists of categorized word lists stored in separate files:

* **Basic Categories**: Words with stable parts of speech
* **Switch Words**: Words that can function as multiple parts of speech
* **Specialized Categories**: Words with unique grammatical properties

### Switch Words

Switch words (words with multiple possible parts of speech) are a significant challenge in POS tagging. Compromise manages these ambiguities through dedicated lexical files:

| Switch Type | Example Words | Description |
|-------------|---------------|-------------|
| Noun-Verb | run, charge, process | Words that can function as either nouns or verbs |
| Adjective-Noun | novel, mobile, commercial | Words that can be either adjectives or nouns |
| Adjective-Gerund | boring, amusing, stunning | Words ending in -ing that can be adjectives or gerunds |
| Adjective-Past | advanced, confused, mixed | Past tense verbs that commonly function as adjectives |

Sources: `data/lexicon/switches/noun-verb.js`, `data/lexicon/switches/adj-noun.js`, `data/lexicon/switches/adj-gerund.js`, `data/lexicon/switches/adj-past.js`

## Tag Assignment Techniques

Compromise employs several techniques to assign and refine part-of-speech tags:

### 1. Lexicon Lookup

The first approach is a direct lookup in the lexicon to find exact matches. This is fast and accurate for unambiguous words.

```
Input: "The cat jumps."
Lookup: 
  "the" → Determiner
  "cat" → Singular
  "jumps" → PresentTense
```

### 2. Suffix Analysis

For unknown words, Compromise analyzes suffixes to determine likely parts of speech.

```mermaid
graph TD
    Word["Unknown Word"] --> SuffixCheck["Check Suffix"]
    SuffixCheck --> Ending["Identify Word Ending"]
    
    Ending --> ING["ends with 'ing'"]
    Ending --> ED["ends with 'ed'"]
    Ending --> LY["ends with 'ly'"]
    Ending --> Other["other endings..."]
    
    ING --> Gerund["Tag as Gerund"]
    ED --> PastTense["Tag as PastTense"]
    LY --> Adverb["Tag as Adverb"]
    Other --> OtherRules["Apply other rules"]
```

Common suffix patterns include:

| Suffix | Likely Tag | Examples |
|--------|------------|----------|
| -ing | Gerund | running, walking |
| -ed | PastTense | walked, jumped |
| -ly | Adverb | quickly, happily |
| -ize, -ify | Infinitive | optimize, simplify |
| -able, -ible | Adjective | readable, visible |
| -tion, -sion | Singular | action, decision |

Sources: `src/2-two/preTagger/model/patterns/suffixes.js`

### 3. Contextual Clues

When lexicon lookup and suffix analysis are insufficient, Compromise uses surrounding words (context) to determine the appropriate tag.

```mermaid
graph TD
    Word["Ambiguous Word"] --> Context["Check Context"]
    Context --> Before["Words Before"]
    Context --> After["Words After"]
    
    Before --> DeterminerBefore["Determiner Before\n(the run)"]
    Before --> PossessiveBefore["Possessive Before\n(her charge)"]
    
    After --> PrepositionAfter["Preposition After\n(run to)"]
    After --> AdverbAfter["Adverb After\n(charge quickly)"]
    
    DeterminerBefore --> NounTag["Tag as Noun"]
    PossessiveBefore --> NounTag
    
    PrepositionAfter --> VerbTag["Tag as Verb"]
    AdverbAfter --> VerbTag
```

Contextual clue examples:

* **For Nouns**:
  * Preceded by determiners: "**the** _walk_"
  * Preceded by adjectives: "**long** _run_"
  * Preceded by possessives: "**my** _charge_"

* **For Verbs**:
  * Preceded by subjects: "**they** _run_"
  * Preceded by modals: "**would** _walk_"
  * Followed by objects: "_charge_ **the battery**"

Sources: `src/2-two/preTagger/model/clues/_noun.js`, `src/2-two/preTagger/model/clues/_verb.js`

## Post-Tagging Refinement

After initial tags are assigned, Compromise applies a series of sophisticated rules to refine the tagging based on broader context patterns.

### Pattern Matching Rules

The post-tagging phase applies pattern-matching rules to catch common syntactic structures and correct initial tagging errors:

```mermaid
graph TD
    InitialTags["Initial Tagged Text"] --> PatternRules["Apply Pattern Rules"]
    
    PatternRules --> DetPluralRule["Determiner + Plural Rule"]
    PatternRules --> VerbPhrasalRule["Verb + Particle Rule"]
    PatternRules --> NounVerbRule["Noun/Verb Disambiguation"]
    PatternRules --> OtherPatterns["Other Pattern Rules"]
    
    DetPluralRule & VerbPhrasalRule & NounVerbRule & OtherPatterns --> RefinedTags["Refined Tags"]
```

Example pattern rules:

1. **Noun-Verb Disambiguation**:
   ```
   "walk the walk" → [Verb, Determiner, Noun]
   ```

2. **Determiners Signal Nouns**:
   ```
   "the commercial market" → [Determiner, Adjective, Noun]
   ```

3. **Verb + Preposition Patterns**:
   ```
   "pick up the book" → [Verb, Particle, Determiner, Noun]
   ```

4. **Possessive + Noun Patterns**:
   ```
   "John's house" → [Person, Possessive, Noun]
   ```

Sources: `src/2-two/postTagger/model/nouns/nouns.js`, `src/2-two/postTagger/model/verbs/verb-noun.js`

### Example Rule Application

Let's look at an example of how post-tagging rules refine initial tags:

Input: "The run was long"

1. **Initial Tagging**:
   - "The" → Determiner (from lexicon)
   - "run" → Infinitive/Noun (ambiguous from lexicon)
   - "was" → Copula (from lexicon)
   - "long" → Adjective (from lexicon)

2. **Rule Application**:
   - Pattern rule: "Determiner + [Infinitive/Noun]" → "Determiner + Noun"
   - "run" is tagged as Noun due to preceding determiner

3. **Final Tags**:
   - "The" → Determiner
   - "run" → Noun
   - "was" → Copula
   - "long" → Adjective

## Tag Set

Compromise uses a rich set of POS tags organized in a hierarchical structure:

```mermaid
graph TD
    subgraph "Tag Hierarchy"
        Noun["Noun"] --> Singular["Singular"]
        Noun --> Plural["Plural"]
        Noun --> ProperNoun["ProperNoun"]
        Noun --> Uncountable["Uncountable"]
        
        Verb["Verb"] --> Infinitive["Infinitive"]
        Verb --> PresentTense["PresentTense"]
        Verb --> PastTense["PastTense"]
        Verb --> Gerund["Gerund"]
        Verb --> Copula["Copula"]
        Verb --> Modal["Modal"]
        
        Adjective["Adjective"] --> Comparative["Comparative"]
        Adjective --> Superlative["Superlative"]
        
        Entity["Entity Types"] --> Person["Person"]
        Entity --> Place["Place"]
        Entity --> Organization["Organization"]
        Entity --> Date["Date"]
    end
```

### Core Tag Categories

| Category | Examples | Description |
|----------|----------|-------------|
| Noun | Singular, Plural, ProperNoun | Words that name people, places, things, concepts |
| Verb | Infinitive, PresentTense, PastTense | Words that express actions or states |
| Adjective | Adjective, Comparative, Superlative | Words that describe nouns |
| Adverb | Adverb | Words that modify verbs, adjectives, or other adverbs |
| Determiner | Determiner | Words that introduce nouns (a, the, this) |
| Preposition | Preposition | Words that show relationships (in, on, under) |
| Conjunction | Conjunction | Words that connect phrases or clauses |
| Pronoun | Pronoun, Possessive, Reflexive | Words that substitute for nouns |

### Named Entity Tags

In addition to basic parts of speech, Compromise also tags named entities:

| Entity Type | Examples |
|-------------|----------|
| Person | John Smith, Barack Obama |
| Place | Paris, Mount Everest |
| Organization | Google, United Nations |
| Date | Tuesday, January 5th |
| Value | 5 dollars, 10 kg |
| Acronym | NASA, FBI |

Sources: `data/lexicon/nouns/singulars.js`, `data/lexicon/verbs/infinitives.js`, `data/lexicon/adjectives/adjectives.js`

## Handling Special Cases

Compromise includes specific handling for several challenging linguistic phenomena:

### Contractions

Contractions like "don't", "I'll", and "she's" are expanded and tagged appropriately:

```
"I'll go" → [Pronoun, Modal, Infinitive]
"don't know" → [Verb, Negative, Infinitive]
"she's happy" → [Pronoun, Copula, Adjective]
```

### Compound Words

Hyphenated and compound words receive special handling:

```
"state-of-the-art" → [Adjective]
"air-traffic-controller" → [Actor]
```

### Phrasal Verbs

Compound verbs consisting of a verb plus a particle or preposition:

```
"look up the answer" → [Verb, Particle, Determiner, Noun]
"turn down the offer" → [Verb, Particle, Determiner, Noun]
```

Sources: `tests/two/match.test.js`

## Performance Considerations

Compromise balances accuracy with speed through several optimizations:

1. **Lexicon Design**: Pre-classified words eliminate runtime computation
2. **Rule Prioritization**: Most common patterns are checked first
3. **Progressive Enhancement**: The three-layer architecture allows users to stop at the tagging level if full parsing isn't needed

The POS tagger aims to be fast enough for client-side use while maintaining accuracy comparable to more resource-intensive statistical models.

## Practical Example

Here's how the tagging system processes a full sentence:

Input: "The quick brown fox jumps over the lazy dog."

```
1. Tokenization:
   ["The", "quick", "brown", "fox", "jumps", "over", "the", "lazy", "dog", "."]

2. Initial Tagging (PreTagger):
   "The" → Determiner (lexicon)
   "quick" → Adjective (lexicon)
   "brown" → Adjective (lexicon)
   "fox" → Singular (lexicon)
   "jumps" → PresentTense (lexicon)
   "over" → Preposition (lexicon)
   "the" → Determiner (lexicon)
   "lazy" → Adjective (lexicon)
   "dog" → Singular (lexicon)
   "." → Punctuation

3. Post-Tagging Refinement:
   [Pattern matching confirms "fox" as Singular due to preceding Adjectives]
   [Pattern matching confirms "jumps" as PresentTense due to preceding Singular subject]

4. Final Tagged Sentence:
   "The/Determiner quick/Adjective brown/Adjective fox/Singular jumps/PresentTense over/Preposition the/Determiner lazy/Adjective dog/Singular ./Punctuation"
```

This reflects the Compromise approach to POS tagging that balances performance with accuracy through a combination of lexicon lookups, suffix analysis, and contextual rules.

---

# Page: Entity Recognition

# Entity Recognition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/lexicon/nouns/organizations.js](data/lexicon/nouns/organizations.js)
- [data/lexicon/nouns/properNouns.js](data/lexicon/nouns/properNouns.js)
- [data/lexicon/nouns/sportsTeams.js](data/lexicon/nouns/sportsTeams.js)
- [data/lexicon/people/femaleNames.js](data/lexicon/people/femaleNames.js)
- [data/lexicon/people/lastnames.js](data/lexicon/people/lastnames.js)
- [data/lexicon/people/maleNames.js](data/lexicon/people/maleNames.js)
- [data/lexicon/people/people.js](data/lexicon/people/people.js)
- [data/lexicon/places/cities.js](data/lexicon/places/cities.js)
- [data/lexicon/places/countries.js](data/lexicon/places/countries.js)
- [data/lexicon/places/places.js](data/lexicon/places/places.js)
- [data/lexicon/switches/actor-verb.js](data/lexicon/switches/actor-verb.js)
- [data/lexicon/switches/person-adj.js](data/lexicon/switches/person-adj.js)
- [data/lexicon/switches/person-noun.js](data/lexicon/switches/person-noun.js)
- [data/lexicon/switches/person-place.js](data/lexicon/switches/person-place.js)
- [data/lexicon/switches/person-verb.js](data/lexicon/switches/person-verb.js)
- [scripts/patterns/manual.js](scripts/patterns/manual.js)
- [src/2-two/postTagger/model/nouns/organizations.js](src/2-two/postTagger/model/nouns/organizations.js)
- [src/2-two/postTagger/model/nouns/places.js](src/2-two/postTagger/model/nouns/places.js)
- [src/2-two/postTagger/model/person/person-phrase.js](src/2-two/postTagger/model/person/person-phrase.js)
- [src/2-two/preTagger/compute/tagger/3rd-pass/04-placeWords.js](src/2-two/preTagger/compute/tagger/3rd-pass/04-placeWords.js)
- [src/2-two/preTagger/methods/looksPlural.js](src/2-two/preTagger/methods/looksPlural.js)
- [src/2-two/preTagger/model/clues/actor-verb.js](src/2-two/preTagger/model/clues/actor-verb.js)
- [src/2-two/preTagger/model/placeWords.js](src/2-two/preTagger/model/placeWords.js)
- [src/3-three/topics/places/find.js](src/3-three/topics/places/find.js)
- [tests/three/people/people.test.js](tests/three/people/people.test.js)
- [tests/three/places.test.js](tests/three/places.test.js)
- [tests/two/tagger/lexicon.test.js](tests/two/tagger/lexicon.test.js)
- [tests/two/tagger/multi.test.js](tests/two/tagger/multi.test.js)
- [tests/two/variables/person-match.test.js](tests/two/variables/person-match.test.js)

</details>



Entity Recognition in compromise identifies and categorizes named entities in text including people, places, and organizations. This capability forms the foundation for advanced text analysis tasks like information extraction, summarization, and content classification. For information about general part-of-speech tagging, see [Part-of-Speech Tagging](#3.1).

## Overview of Entity Recognition System

The entity recognition system in compromise uses a combination of lexicon-based lookups and rule-based pattern matching to identify entities in text. The system builds upon the part-of-speech tagging system but applies additional specialized logic to detect and categorize named entities.

```mermaid
flowchart TB
    subgraph "Entity Recognition Process"
        Text["Input Text"] --> Tokenizer["Tokenizer"]
        Tokenizer --> POS["POS Tagger"]
        POS --> EntityRecognition["Entity Recognition"]
        
        subgraph "Entity Detection Methods"
            Lexicon["Lexicon Lookup"]
            Patterns["Pattern Rules"]
            Context["Contextual Analysis"]
        end
        
        EntityRecognition --> Lexicon
        EntityRecognition --> Patterns
        EntityRecognition --> Context
        
        Lexicon --> Result["Recognized Entities"]
        Patterns --> Result
        Context --> Result
    end

    Result --> Person["People"]
    Result --> Place["Places"] 
    Result --> Org["Organizations"]
```

Sources:
- [src/2-two/postTagger/model/person/person-phrase.js:1-123]()
- [src/2-two/postTagger/model/nouns/places.js:1-43]()
- [src/2-two/postTagger/model/nouns/organizations.js:1-79]()

## Entity Types

Compromise recognizes three main categories of named entities:

| Entity Type | Description | Examples |
|-------------|-------------|----------|
| Person | Names of individuals | "Barack Obama", "John Smith", "Dr. Jane Doe" |
| Place | Geographic locations | "Paris", "Mount Everest", "Atlantic Ocean" |
| Organization | Companies, institutions, teams | "Apple", "United Nations", "Toronto Blue Jays" |

### Person Recognition

Person recognition identifies individual names, including first names, last names, full names, and names with titles or honorifics.

```mermaid
flowchart TD
    PersonRecognition["Person Recognition"] --> FirstNames["First Names"]
    PersonRecognition --> LastNames["Last Names"]
    PersonRecognition --> FullNames["Full Names"]
    PersonRecognition --> PatternNames["Pattern-Based Names"]
    
    FirstNames --> MaleNames["Male Names<br>(aaron, abraham, adam...)"]
    FirstNames --> FemaleNames["Female Names<br>(abbi, abigail, ada...)"]
    
    LastNames --> CommonLastNames["Common Last Names<br>(smith, jones, williams...)"]
    LastNames --> FamousPeople["Famous People<br>(einstein, obama, messi...)"]
    
    PatternNames --> Titles["Names with Titles<br>(Dr. Smith, Mr. Johnson)"]
    PatternNames --> Honorifics["Names with Honorifics<br>(John Smith Jr.)"]
    PatternNames --> NicknamePatterns["Nickname Patterns<br>(John 'The Rock' Johnson)"]
    PatternNames --> MultiPartNames["Multi-Part Names<br>(Jean Claude Van Damme)"]
```

Sources:
- [data/lexicon/people/maleNames.js:1-1327]()
- [data/lexicon/people/femaleNames.js:1-1327]()
- [data/lexicon/people/lastnames.js:1-926]()
- [data/lexicon/people/people.js:1-221]()
- [src/2-two/postTagger/model/person/person-phrase.js:1-123]()

### Place Recognition

Place recognition identifies geographic locations and physical spaces, from countries and cities to natural features and buildings.

```mermaid
flowchart TD
    PlaceRecognition["Place Recognition"] --> Countries["Countries"]
    PlaceRecognition --> Cities["Cities"]
    PlaceRecognition --> Regions["Regions"]
    PlaceRecognition --> NaturalFeatures["Natural Features"]
    PlaceRecognition --> Facilities["Facilities"]
    
    Countries --> CountryList["Country Names<br>(usa, canada, japan...)"]
    Countries --> Demonyms["Demonyms<br>(american, canadian, japanese...)"]
    
    Cities --> CityList["City Names<br>(paris, tokyo, london...)"]
    
    Regions --> States["States/Provinces<br>(california, ontario...)"]
    Regions --> Districts["Districts<br>(brooklyn, midtown...)"]
    
    NaturalFeatures --> Bodies["Bodies of Water<br>(pacific ocean, lake michigan...)"]
    NaturalFeatures --> Landforms["Landforms<br>(mount everest, grand canyon...)"]
    
    Facilities --> Buildings["Buildings<br>(empire state building, taj mahal...)"]
    Facilities --> Addresses["Addresses<br>(123 Main St...)"]
```

Sources:
- [data/lexicon/places/places.js:1-348]()
- [data/lexicon/places/cities.js:1-502]()
- [data/lexicon/places/countries.js:1-251]()
- [src/2-two/preTagger/model/placeWords.js:1-211]()
- [src/2-two/postTagger/model/nouns/places.js:1-43]()

### Organization Recognition

Organization recognition identifies entities like companies, institutions, government bodies, and sports teams.

```mermaid
flowchart TD
    OrgRecognition["Organization Recognition"] --> Companies["Companies"]
    OrgRecognition --> Institutions["Institutions"]
    OrgRecognition --> Teams["Sports Teams"]
    OrgRecognition --> GovernmentBodies["Government Bodies"]
    
    Companies --> TechCompanies["Tech Companies<br>(google, microsoft, apple...)"]
    Companies --> OtherCorporations["Other Corporations<br>(coca cola, ford, boeing...)"]
    
    Institutions --> EducationalInst["Educational Institutions<br>(harvard university...)"]
    Institutions --> MediaOrgs["Media Organizations<br>(new york times, bbc...)"]
    
    Teams --> SportsTeams["Sports Teams<br>(toronto blue jays, manchester united...)"]
    
    GovernmentBodies --> Agencies["Government Agencies<br>(fbi, nasa, epa...)"]
    GovernmentBodies --> International["International Organizations<br>(united nations, nato...)"]
```

Sources:
- [data/lexicon/nouns/organizations.js:1-353]()
- [data/lexicon/nouns/sportsTeams.js:1-145]()
- [src/2-two/postTagger/model/nouns/organizations.js:1-79]()

## Recognition Process

Entity recognition in compromise follows a multi-stage process that combines lexicon lookups with pattern-based rules and contextual analysis.

```mermaid
sequenceDiagram
    participant Text as "Input Text"
    participant Tokenizer as "Tokenizer"
    participant Tagger as "POS Tagger"
    participant PreTagger as "PreTagger"
    participant PostTagger as "PostTagger"
    participant Entities as "Entity Recognition"
    
    Text->>Tokenizer: Raw text
    Tokenizer->>Tagger: Tokens
    Tagger->>PreTagger: Basic tagged terms
    
    Note over PreTagger: Apply lexicon lookups
    PreTagger->>PostTagger: Initial entity tags
    
    Note over PostTagger: Apply pattern rules
    PostTagger->>Entities: Refined entity tags
    
    Note over Entities: Resolve ambiguities
    Entities->>Entities: Contextual analysis
    Entities->>Entities: Final entity classification
```

Sources:
- [src/2-two/preTagger/compute/tagger/3rd-pass/04-placeWords.js:1-98]()
- [src/2-two/postTagger/model/person/person-phrase.js:1-123]()

### Lexicon-Based Recognition

The first approach to entity recognition is through lexicon lookups, where tokens are matched against predefined lists of known entities.

**Person Lexicons:**
- Male first names (aaron, adam, etc.)
- Female first names (abigail, ada, etc.)
- Last names (smith, johnson, etc.)
- Famous people (einstein, obama, etc.)

**Place Lexicons:**
- Countries (usa, canada, japan, etc.)
- Cities (london, paris, tokyo, etc.)
- Natural features (pacific ocean, mount everest, etc.)
- Generic place words (river, mountain, street, etc.)

**Organization Lexicons:**
- Company names (google, microsoft, etc.)
- Sports teams (toronto blue jays, manchester united, etc.)
- Government agencies (fbi, nasa, etc.)

Sources:
- [data/lexicon/people/maleNames.js:1-1327]()
- [data/lexicon/people/femaleNames.js:1-1327]()
- [data/lexicon/people/lastnames.js:1-926]()
- [data/lexicon/places/places.js:1-348]()
- [data/lexicon/places/cities.js:1-502]()
- [data/lexicon/places/countries.js:1-251]()
- [data/lexicon/nouns/organizations.js:1-353]()
- [data/lexicon/nouns/sportsTeams.js:1-145]()

### Pattern-Based Recognition

Beyond simple lexicon lookups, compromise uses pattern-based rules to identify entities based on their structure and context.

**Person Patterns:**
- Title + Name: "Dr. Smith", "Mr. Johnson"
- First Name + Last Name: "John Smith", "Mary Johnson"
- Name + Initial + Last Name: "John K. Smith"
- Name with Honorific: "John Smith Jr.", "Elizabeth II"
- Names with Nicknames: "John 'The Rock' Johnson"

**Place Patterns:**
- Directional + Place: "West Virginia", "North Dakota"
- City + State/Country: "Toronto, Canada", "Paris, France"
- Generic Place Term + Name: "Mount Everest", "Lake Michigan"
- Address Patterns: "123 Main Street"

**Organization Patterns:**
- University of + Place: "University of California"
- Place + Organization Type: "Toronto Symphony Orchestra"
- Organization + Inc/Ltd/Corp: "Apple Inc.", "Microsoft Corp."

Sources:
- [src/2-two/postTagger/model/person/person-phrase.js:1-123]()
- [src/2-two/postTagger/model/nouns/places.js:1-43]()
- [src/2-two/postTagger/model/nouns/organizations.js:1-79]()

### Disambiguation Strategies

Many words can belong to multiple entity types or may not be entities at all depending on context. Compromise uses several strategies to resolve these ambiguities:

```mermaid
flowchart TD
    AmbiguousWord["Ambiguous Word"] --> PersonOrPlace["Person or Place?<br>(Jordan, Victoria)"]
    AmbiguousWord --> PersonOrVerb["Person or Verb?<br>(Mark, Grant)"]
    AmbiguousWord --> PersonOrNoun["Person or Common Noun?<br>(Faith, Lily)"]
    AmbiguousWord --> PersonOrAdj["Person or Adjective?<br>(Dusty, Rich)"]
    
    PersonOrPlace --> checkContext["Check Context"]
    PersonOrVerb --> checkContext
    PersonOrNoun --> checkContext
    PersonOrAdj --> checkContext
    
    checkContext --> checkCapitalization["Check Capitalization"]
    checkCapitalization --> checkPreceding["Check Preceding Words"]
    checkPreceding --> checkFollowing["Check Following Words"]
    
    checkFollowing --> ApplyRules["Apply Disambiguation Rules"]
    ApplyRules --> FinalDecision["Final Entity Classification"]
```

**Disambiguation Examples:**
- "Jordan" → Person or Place? (depends on capitalization and context)
- "Mark" → Person name or verb? (depends on surrounding words)
- "Faith" → Person name or abstract noun? (depends on capitalization and context)

Sources:
- [data/lexicon/switches/person-place.js:1-19]()
- [data/lexicon/switches/person-verb.js:1-39]()
- [data/lexicon/switches/person-noun.js:1-106]()
- [data/lexicon/switches/person-adj.js:1-13]()

## Integration with compromiseJS

Entity recognition is integrated into the compromise API through specialized methods that allow extraction and manipulation of entities.

### API Usage

To extract people, places, and organizations from text:

```javascript
// Find people
let doc = nlp('Barack Obama was elected president in 2008')
let people = doc.people().text()  // Returns: "Barack Obama"

// Find places
doc = nlp('I live in Toronto, Canada near Lake Ontario')
let places = doc.places().text()  // Returns: "Toronto, Canada", "Lake Ontario"

// Find organizations
doc = nlp('Google and Microsoft are tech companies')
let orgs = doc.organizations().text()  // Returns: "Google", "Microsoft"
```

#### Match Patterns with Entities

You can use entity tags in match patterns:

```javascript
// Find sentences about people
let doc = nlp('John visited Paris. Mary works at Google.')
let aboutPeople = doc.match('#Person .').text()  // Returns: "John visited Paris."

// Find people who perform actions
let peopleActions = doc.match('#Person #Verb').text()
```

### Entity Expansion

Compromise's entity recognition can be expanded with custom lexicons:

```javascript
// Add custom entities
let myLexicon = {
  'Acme Corp': 'Organization',
  'Mount Rushmore': 'Place',
  'Jane Doe': 'Person'
}

let doc = nlp('Jane Doe works at Acme Corp near Mount Rushmore', myLexicon)
```

Sources:
- [tests/three/people/people.test.js:1-184]()
- [tests/three/places.test.js:1-130]()

## Implementation Details

The entity recognition system is implemented through a combination of:

1. **Lexicon Data Files**: JavaScript files containing lists of known entities
2. **Pattern Matching Rules**: Objects defining patterns for detecting entities
3. **Disambiguation Logic**: Code for resolving ambiguous entity types

### Person Recognition Implementation

Person recognition uses extensive name lists and contextual pattern matching:

- First names list: Over 1,300 male and female names
- Last names list: Nearly 1,000 common surnames
- Famous people list: Well-known figures that might have unusual names
- Person phrase patterns: Rules for identifying names based on context

Pattern example from [src/2-two/postTagger/model/person/person-phrase.js]():
```javascript
// Match patterns like "John L. Smith"
{ match: '#FirstName #Acronym #ProperNoun', tag: 'Person', reason: 'bill-acronym-title' }
```

Sources:
- [data/lexicon/people/maleNames.js:1-1327]()
- [data/lexicon/people/femaleNames.js:1-1327]()
- [data/lexicon/people/lastnames.js:1-926]()
- [data/lexicon/people/people.js:1-221]()
- [src/2-two/postTagger/model/person/person-phrase.js:1-123]()

### Place Recognition Implementation

Place recognition combines geographic name lists with generic place terms:

- Country list: Over 200 country names
- City list: Over 500 city names
- Generic place list: Words like "river", "mountain", "street"
- Place patterns: Rules for identifying complex place references

Place words detector example from [src/2-two/preTagger/compute/tagger/3rd-pass/04-placeWords.js]():
```javascript
// Detect patterns like "Pacific Ocean" or "Lake Michigan"
if (placeWords[str] === true) {
  for (let n = i - 1; n >= 0; n -= 1) {
    if (isPlace(terms[n], n, yelling)) {
      setTag(terms.slice(n, i + 1), 'Place', world, null, '3-[place-of-foo]')
      continue
    }
    break
  }
}
```

Sources:
- [data/lexicon/places/places.js:1-348]()
- [data/lexicon/places/cities.js:1-502]()
- [data/lexicon/places/countries.js:1-251]()
- [src/2-two/preTagger/model/placeWords.js:1-211]()
- [src/2-two/preTagger/compute/tagger/3rd-pass/04-placeWords.js:1-98]()
- [src/2-two/postTagger/model/nouns/places.js:1-43]()

### Organization Recognition Implementation

Organization recognition integrates company name lists with institutional patterns:

- Company list: Several hundred known company names
- Sports team list: List of major sports teams
- Organization patterns: Rules for identifying institutional structures

Organization pattern example from [src/2-two/postTagger/model/nouns/organizations.js]():
```javascript
// Match patterns like "University of California"
{ match: 'university of #Place', tag: 'Organization', reason: 'university-of-Foo' }
```

Sources:
- [data/lexicon/nouns/organizations.js:1-353]()
- [data/lexicon/nouns/sportsTeams.js:1-145]()
- [src/2-two/postTagger/model/nouns/organizations.js:1-79]()

## Handling Ambiguities

Compromise uses several strategies to handle ambiguous terms that could belong to multiple entity types:

### Contextual Clues

The system examines surrounding words to determine the most likely entity type:

- **Word Order**: "President Smith" vs "Smith Street"
- **Preceding Words**: "Mr. Jordan" (person) vs "visit Jordan" (place)
- **Following Words**: "Paris visited" (person) vs "visited Paris" (place)

### Capitalization

Capitalization provides strong clues for entity detection:
- "mark the spot" (verb) vs "Mark Smith" (person)
- "faith in humanity" (concept) vs "Faith Hill" (person)

### Specialized Lexicons for Ambiguous Terms

Compromise maintains specialized lists of ambiguous terms:

- Person-Place ambiguities: "Jordan", "Victoria", "Sydney"
- Person-Verb ambiguities: "Mark", "Grant", "Chase"
- Person-Noun ambiguities: "Faith", "Hope", "Art"
- Person-Adjective ambiguities: "Rich", "Dusty", "Frank"

Sources:
- [data/lexicon/switches/person-place.js:1-19]()
- [data/lexicon/switches/person-verb.js:1-39]()
- [data/lexicon/switches/person-noun.js:1-106]()
- [data/lexicon/switches/person-adj.js:1-13]()

## Limitations and Edge Cases

While compromise's entity recognition is robust, there are some inherent limitations and edge cases to be aware of:

1. **Ambiguous Entities**: Some names may be hard to classify without broader context
2. **Unknown Entities**: The system may miss entities not in its lexicons
3. **Uncommon Patterns**: Unusual naming patterns might not be recognized
4. **Case Sensitivity**: Improper capitalization can affect recognition accuracy
5. **Multi-word Entities**: Long or complex entity names may be partially recognized

## Future Enhancements

The entity recognition system in compromise could be enhanced in several ways:

1. **Expanded Lexicons**: Adding more comprehensive entity lists
2. **Statistical Models**: Incorporating probability-based approaches
3. **Custom Entity Types**: Supporting user-defined entity categories
4. **Context Window**: Expanding the context considered for disambiguation
5. **Entity Linking**: Connecting recognized entities to knowledge bases

---

# Page: Text Manipulation

# Text Manipulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/patterns/patterns.js](scripts/patterns/patterns.js)
- [scripts/patterns/tester.js](scripts/patterns/tester.js)
- [src/1-one/change/api/insert.js](src/1-one/change/api/insert.js)
- [src/1-one/change/api/lib/insert.js](src/1-one/change/api/lib/insert.js)
- [src/1-one/change/api/remove.js](src/1-one/change/api/remove.js)
- [src/1-one/change/api/replace.js](src/1-one/change/api/replace.js)
- [src/1-one/pointers/methods/getDoc.js](src/1-one/pointers/methods/getDoc.js)
- [src/2-two/preTagger/methods/transform/verbs/toInfinitive/index.js](src/2-two/preTagger/methods/transform/verbs/toInfinitive/index.js)
- [src/2-two/preTagger/model/patterns/endsWith.js](src/2-two/preTagger/model/patterns/endsWith.js)
- [src/3-three/sentences/conjugate/toFuture.js](src/3-three/sentences/conjugate/toFuture.js)
- [src/3-three/sentences/conjugate/toInfinitive.js](src/3-three/sentences/conjugate/toInfinitive.js)
- [src/3-three/sentences/conjugate/toPast.js](src/3-three/sentences/conjugate/toPast.js)
- [src/3-three/sentences/conjugate/toPresent.js](src/3-three/sentences/conjugate/toPresent.js)
- [src/3-three/verbs/api/api.js](src/3-three/verbs/api/api.js)
- [src/3-three/verbs/api/conjugate/toFuture.js](src/3-three/verbs/api/conjugate/toFuture.js)
- [src/3-three/verbs/api/conjugate/toGerund.js](src/3-three/verbs/api/conjugate/toGerund.js)
- [src/3-three/verbs/api/conjugate/toInfinitive.js](src/3-three/verbs/api/conjugate/toInfinitive.js)
- [src/3-three/verbs/api/conjugate/toPast.js](src/3-three/verbs/api/conjugate/toPast.js)
- [src/3-three/verbs/api/conjugate/toPresent.js](src/3-three/verbs/api/conjugate/toPresent.js)
- [src/3-three/verbs/api/lib.js](src/3-three/verbs/api/lib.js)
- [src/3-three/verbs/api/parse/grammar/forms.js](src/3-three/verbs/api/parse/grammar/forms.js)
- [src/3-three/verbs/api/parse/grammar/index.js](src/3-three/verbs/api/parse/grammar/index.js)
- [src/3-three/verbs/api/toJSON.js](src/3-three/verbs/api/toJSON.js)
- [src/API/View.js](src/API/View.js)
- [tests/one/change/insert.test.js](tests/one/change/insert.test.js)
- [tests/one/change/remove.test.js](tests/one/change/remove.test.js)
- [tests/three/redact.test.js](tests/three/redact.test.js)
- [tests/three/sentences/tense.test.js](tests/three/sentences/tense.test.js)
- [tests/three/verbs/imperative.test.js](tests/three/verbs/imperative.test.js)
- [tests/three/verbs/toFuture.test.js](tests/three/verbs/toFuture.test.js)
- [tests/three/verbs/toGerund.test.js](tests/three/verbs/toGerund.test.js)
- [tests/three/verbs/toInfinitive.test.js](tests/three/verbs/toInfinitive.test.js)
- [tests/three/verbs/toPast.test.js](tests/three/verbs/toPast.test.js)
- [tests/three/verbs/toPresent.test.js](tests/three/verbs/toPresent.test.js)
- [tests/two/transform/clone.test.js](tests/two/transform/clone.test.js)
- [tests/two/transform/replace.test.js](tests/two/transform/replace.test.js)
- [types/view/one.d.ts](types/view/one.d.ts)

</details>



This page documents the text manipulation capabilities of the compromise library, which allow you to transform, modify, and restructure text after it has been processed. While [Pattern Matching](#4.1) focuses on how to find and identify patterns in text, this section covers what you can do with those matches once you've found them.

Text manipulation in compromise follows a consistent pattern: match something in your text, then apply one or more transformations to modify it. These operations maintain document integrity while giving you powerful tools to reshape natural language.

## Core Manipulation Operations

Compromise provides several fundamental methods for manipulating text, organized into these categories:

```mermaid
flowchart LR
    Input["Text Document"] --> Match["Pattern Matching"]
    Match --> Manip["Text Manipulation"]
    
    Manip --> Replace["replace()/replaceWith()"]
    Manip --> Remove["remove()/delete()"]
    Manip --> Insert["insert()/append()/prepend()"]
    Manip --> Case["Case Transformation"]
    Manip --> Verb["Verb Conjugation"]
    
    Replace & Remove & Insert & Case & Verb --> Output["Modified Document"]
```

Sources: [src/API/View.js](), [src/1-one/change/api/replace.js](), [src/1-one/change/api/remove.js](), [src/1-one/change/api/insert.js]()

### Replace Operations

The `replace()` and `replaceWith()` methods substitute matched text with new content:

```mermaid
flowchart LR
    A["Original Document"] --> B["Match Pattern"]
    B --> C["Create Replacement Text"]
    C --> D["Insert After Match"]
    D --> E["Remove Original Match"]
    E --> F["Update Pointers"]
    F --> G["Modified Document"]
```

The replacement process:
1. Identifies text to replace through pattern matching
2. Creates new terms from the replacement text
3. Inserts the new terms after the matched ones
4. Removes the original matched terms
5. Updates document pointers to maintain consistency

Key aspects of the replace methods:

| Method | Usage | Description |
|--------|-------|-------------|
| `replace(match, replacement)` | `doc.replace('dog', 'cat')` | Replace occurrences of first arg with second |
| `replace(replacement)` | `doc.match('dog').replace('cat')` | Replace current match with text |
| `replaceWith(replacement)` | `doc.match('dog').replaceWith('cat')` | Direct replacement of current selection |
| `replace(match, function)` | `doc.replace('#Person', m => m.text() + '!')` | Dynamic replacement using a function |

You can preserve properties during replacement with options:

```javascript
// Keep the original case
doc.match('john smith').replaceWith('bob jones', { case: true })
// "John Smith" becomes "Bob Jones"

// Keep possessive form
doc.match('John').replaceWith('Mary', { possessives: true })
// "John's" becomes "Mary's"

// Keep original tags
doc.match('quickly').replaceWith('fast', { tags: true })
// 'fast' inherits tags from 'quickly'
```

Sources: [src/1-one/change/api/replace.js:34-120](), [src/1-one/change/api/replace.js:122-132]()

### Remove Operations

The `remove()` and `delete()` methods (aliases of each other) remove matched text from the document:

```mermaid
flowchart LR
    A["Original Document"] --> B["Match Pattern"]
    B --> C["Identify Terms to Remove"]
    C --> D["Update Document Structure"]
    D --> E["Fix Pointers"]
    E --> F["Modified Document"]
```

Removing text updates both the document's content and its internal pointers:

```javascript
// Remove all adverbs
doc.remove('#Adverb')

// Find then remove
let adverbs = doc.match('#Adverb')
adverbs.remove()

// Remove multiple patterns at once
doc.remove('(very|totally|obviously)')
```

When handling contractions, compromise automatically expands them before removal to maintain grammatical correctness:

```javascript
let doc = nlp("I don't like pizza")
doc.match('not').remove()
// "I do like pizza"  (not "I don't like pizza")
```

Sources: [src/1-one/change/api/remove.js:44-86](), [tests/one/change/remove.test.js:1-343]()

### Insert Operations

Compromise provides methods for adding new text before or after matches:

```mermaid
flowchart LR
    A["Original Document"] --> B["Match Pattern"]
    B --> C["Create New Terms"]
    C --> D["Insert at Position"]
    D --> E["Handle Whitespace/Punctuation"]
    E --> F["Update Document"]
    F --> G["Modified Document"]
```

Key insertion methods:

| Method | Alias | Description |
|--------|-------|-------------|
| `insertBefore(text)` | `prepend(text)` | Add text before match |
| `insertAfter(text)` | `append(text)` | Add text after match |

Examples:

```javascript
// Add 'very' before 'cool'
doc.match('cool').insertBefore('very')
// "that's very cool"

// Add 'indeed' after 'nice'
doc.match('nice').insertAfter('indeed')
// "that's nice indeed"
```

The insertion methods intelligently handle whitespace and punctuation:

```javascript
// Punctuation stays at the end
nlp('before.').insertAfter('after')
// "before after."  (not "before. after")

// Proper spacing is maintained
nlp('first').append('second')
// "first second"  (space automatically added)
```

Sources: [src/1-one/change/api/insert.js:41-85](), [src/1-one/change/api/insert.js:87-98](), [src/1-one/change/api/lib/insert.js:7-105]()

### Case Transformation

Compromise provides methods for changing the case of text:

```javascript
// Convert to lowercase
doc.toLowerCase()
// "The Dog" → "the dog"

// Convert to uppercase
doc.toUpperCase()
// "the dog" → "THE DOG"

// Convert to title case
doc.toTitleCase()
// "the dog" → "The Dog"

// Remove whitespace and use camelCase
doc.toCamelCase()
// "the brown dog" → "theBrownDog"
```

During replacement operations, you can preserve case patterns:

```javascript
// Match and preserve case during replacement
doc.match('John').replaceWith('peter', { case: true })
// "John" becomes "Peter" (not "peter")
```

Sources: [types/view/one.d.ts:141-148]()

## Verb Conjugation

One of compromise's most powerful features is its ability to transform verbs between different tenses and forms. This is handled through the `.verbs()` method which returns a specialized View that provides conjugation methods.

```mermaid
flowchart TD
    A["doc.verbs()"] --> B["Parse Verb Structure"]
    B --> C["Identify Form and Tense"]
    C --> D["Apply Transformation Rules"]
    
    D --> E1["toInfinitive()"]
    D --> E2["toPastTense()"]
    D --> E3["toPresentTense()"]
    D --> E4["toFutureTense()"]
    D --> E5["toGerund()"]
    
    E1 & E2 & E3 & E4 & E5 --> F["Handle Subject Agreement"]
    F --> G["Update Document"]
```

### Basic Tense Transformations

```javascript
// Past tense
nlp('he walks').verbs().toPastTense()      
// → "he walked"

// Present tense
nlp('he walked').verbs().toPresentTense()   
// → "he walks"

// Future tense
nlp('he walked').verbs().toFutureTense()    
// → "he will walk"

// Infinitive form
nlp('he walks').verbs().toInfinitive()     
// → "he walk"

// Gerund form
nlp('he walks').verbs().toGerund()         
// → "he is walking"
```

### Complex Verb Phrase Handling

The conjugation system handles sophisticated verb structures:

```javascript
// Perfect forms
nlp('he has walked').verbs().toPastTense()  
// → "he had walked"

// Progressive forms
nlp('he is walking').verbs().toFutureTense()
// → "he will be walking"

// Passive voice
nlp('the ball was thrown').verbs().toPresentTense()
// → "the ball is thrown"

// Negatives
nlp('he does not walk').verbs().toPastTense()
// → "he did not walk"
```

The conjugation system identifies various verb forms, including:

| Verb Form | Example | Description |
|-----------|---------|-------------|
| Simple | "walks", "walked" | Basic verb forms |
| Progressive | "is walking", "was walking" | Ongoing actions |
| Perfect | "has walked", "had walked" | Completed actions |
| Perfect Progressive | "has been walking" | Ongoing completed actions |
| Passive | "is walked", "was walked" | Subject receives action |
| Modal | "should walk", "could walk" | With modal auxiliaries |
| Negative | "does not walk" | Negated verbs |

### Subject-Verb Agreement

The library maintains proper subject-verb agreement during conjugation:

```javascript
// First person singular
nlp('I walk').verbs().toPresentTense()      
// → "I walk"  (not "I walks")

// Third person singular
nlp('he walk').verbs().toPresentTense()    
// → "he walks"  (not "he walk")

// Plural
nlp('they walk').verbs().toPresentTense()   
// → "they walk"  (not "they walks")
```

This requires analyzing the subject of the verb and applying the correct conjugation rules.

Sources: [src/3-three/verbs/api/api.js:16-171](), [src/3-three/verbs/api/conjugate/toInfinitive.js:1-31](), [src/3-three/verbs/api/conjugate/toPast.js:1-208](), [src/3-three/verbs/api/conjugate/toPresent.js:1-232](), [src/3-three/verbs/api/conjugate/toFuture.js:1-150](), [src/3-three/verbs/api/conjugate/toGerund.js:1-36](), [tests/three/verbs/toInfinitive.test.js:1-469](), [tests/three/verbs/toPresent.test.js:1-557](), [tests/three/verbs/toPast.test.js:1-277]()

## Implementation Details

Understanding how manipulation works internally can help you use these features more effectively.

### Document-View Model

```mermaid
flowchart TD
    Document["Document (Array of Terms)"] --> View["View (References to Document)"]
    View --> Manipulation["Manipulation Methods"]
    Manipulation --> Document
    
    subgraph "Internal Operations"
        ChangeTerm["Create/Change/Remove Terms"]
        UpdatePointers["Update View Pointers"]
        MaintainMeta["Maintain Metadata"]
    end
    
    Manipulation --> ChangeTerm --> UpdatePointers --> MaintainMeta
```

Compromise maintains a document as an array of term objects, with View objects providing references to specific parts of the document. When performing manipulations:

1. Terms are created, modified, or removed from the document
2. View pointers are updated to maintain correct references
3. Metadata like whitespace, punctuation, and case are preserved as needed

### Pointer Management

When text is replaced or removed, compromise must carefully update pointers to ensure they continue to reference the correct positions:

```javascript
// Original document: "the dog played"
let doc = nlp("the dog played")
let match = doc.match("dog")

// Remove 'dog' - pointers must be updated
doc.remove("dog")
// Result: "the played"

// Use the match - still references the right position
match.insertBefore("cat")
// Result: "the cat played"
```

This pointer management happens in [src/1-one/pointers/methods/getDoc.js]() and is critical for maintaining document consistency.

Sources: [src/API/View.js:4-130](), [src/1-one/pointers/methods/getDoc.js:1-82]()

### Verb Conjugation Engine

The verb conjugation system works through a multi-step process:

1. **Parse the verb** - Identify the root verb, auxiliaries, negatives, and adverbs
2. **Determine the verb form** - Analyze the verb structure to identify its current tense and form
3. **Apply transformation rules** - Use form-specific rules to convert to the target tense
4. **Handle subject agreement** - Ensure the verb agrees with its subject
5. **Update the document** - Replace the original verb with the transformed version

This system handles a wide range of irregular verbs and complex structures through pattern matching and transformation rules defined in [src/2-two/preTagger/methods/transform/verbs/toInfinitive/index.js]() and [src/3-three/verbs/api/parse/grammar/forms.js]().

Sources: [src/3-three/verbs/api/parse/grammar/forms.js:1-183](), [src/2-two/preTagger/methods/transform/verbs/toInfinitive/index.js:1-70]()

## Example Workflow

A typical text manipulation workflow combines matching and transformation operations:

```javascript
// Start with a document
let doc = nlp("The big dog quickly chased the small cat yesterday.")

// Find and replace nouns
doc.match('#Noun').replace(match => match.text() + 's')
// → "The big dogs quickly chased the small cats yesterday."

// Change verb tense
doc.verbs().toPresentTense()
// → "The big dogs quickly chase the small cats yesterday."

// Add text
doc.match('small').insertBefore('very')
// → "The big dogs quickly chase the very small cats yesterday."

// Remove adverbs
doc.remove('#Adverb')
// → "The big dogs chase the very small cats yesterday."
```

These operations can be chained together for complex transformations while maintaining grammatical correctness and document structure.

Sources: [tests/two/transform/replace.test.js:1-234](), [tests/three/verbs/toPresent.test.js:1-557](), [tests/one/change/insert.test.js:1-97](), [tests/one/change/remove.test.js:1-343]()

---

# Page: Pattern Matching

# Pattern Matching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/patterns/patterns.js](scripts/patterns/patterns.js)
- [scripts/patterns/tester.js](scripts/patterns/tester.js)

</details>



## Purpose and Scope

This document details Compromise's pattern matching system, which allows users to search for and extract specific information from text using various pattern types. Pattern matching is a core feature that powers many of the library's text analysis and manipulation capabilities.

For information on verb conjugation and transformation, see [Verb Conjugation](#4.2). For text manipulation after matching, see [Text Manipulation](#4).

## Overview

The pattern matching system in Compromise provides a flexible way to identify and work with specific parts of text based on words, phrases, tags, or more complex patterns. It serves as the foundation for text querying, extraction, and transformation.

```mermaid
flowchart LR
    subgraph "Input"
        Text["Text Document"]
    end
    
    subgraph "Pattern Matching System"
        Matcher["match()"]
        
        subgraph "Pattern Types"
            String["String Patterns"]
            Regex["Regular Expressions"]
            Tag["Tag Patterns"]
            Mixed["Mixed Patterns"]
            Nested["Nested Groups"]
        end
    end
    
    subgraph "Output"
        Result["Matched View Object"]
    end
    
    Text --> Matcher
    Matcher --> String & Regex & Tag & Mixed & Nested
    String & Regex & Tag & Mixed & Nested --> Result
```

Sources: Architecture Overview Diagram 3

## Pattern Types

Compromise supports several pattern types, each with different syntax and matching capabilities:

| Pattern Type | Description | Example |
|--------------|-------------|---------|
| String | Exact word or phrase matching | `doc.match('hello world')` |
| Regular Expression | Regex pattern matching | `doc.match('/hello+/')` |
| Tag | Part-of-speech or entity tag matching | `doc.match('#Noun')` |
| Mixed | Combination of different pattern types | `doc.match('the #Adjective #Noun')` |
| Optional | Elements that may or may not be present | `doc.match('the [very] big dog')` |
| OR | Alternative patterns | `doc.match('(dog|cat|bird)')` |
| Nested | Groups of pattern elements | `doc.match('{the #Adjective? #Noun}')` |

Sources: Architecture Overview Diagram 3

## Pattern Matching Architecture

The pattern matching system ties closely with the document model and processing pipeline:

```mermaid
flowchart TB
    subgraph "Document Structure"
        Doc["Document"]
        View["View Object"]
        Terms["Terms"]
    end
    
    subgraph "Pattern Matcher"
        MatchMethod["match()"]
        PatternParser["Pattern Parser"]
        
        subgraph "Matchers"
            StringMatcher["stringMatcher"]
            RegexMatcher["regexMatcher"]
            TagMatcher["tagMatcher"]
            GroupMatcher["groupMatcher"]
            NestedMatcher["nestedMatcher"]
        end
        
        MatchLogic["Matching Logic"]
    end
    
    View --> MatchMethod
    MatchMethod --> PatternParser
    PatternParser --> StringMatcher & RegexMatcher & TagMatcher & GroupMatcher & NestedMatcher
    StringMatcher & RegexMatcher & TagMatcher & GroupMatcher & NestedMatcher --> MatchLogic
    MatchLogic --> MatchResult["New View Object"]
```

Sources: Architecture Overview Diagram, System Architecture Overview Diagram 1 and 3

## Basic Pattern Matching

### String Patterns

The simplest form of pattern matching is using plain text strings:

```javascript
let doc = nlp('The quick brown fox jumps over the lazy dog')
let match = doc.match('quick brown fox')
```

This will match the exact phrase "quick brown fox" in the document.

### Regular Expression Patterns

For more flexible matching, you can use regular expressions:

```javascript
// Match words starting with 'b'
let bWords = doc.match('/b[a-z]+/')
```

Regular expressions in Compromise are indicated by forward slashes.

### Tag Patterns

One of the most powerful features is matching by grammatical or entity tags:

```javascript
// Match all nouns
let nouns = doc.match('#Noun')

// Match proper nouns (names)
let names = doc.match('#ProperNoun')
```

Sources: Architecture Overview Diagram 3

## Advanced Pattern Matching

### Mixed Patterns

Patterns can combine strings, tags, and regular expressions:

```javascript
// Match "the" followed by any adjective and then any noun
let phrases = doc.match('the #Adjective #Noun')
```

### Optional Elements

Square brackets indicate optional elements:

```javascript
// Match "really" optionally followed by "big"
let matches = doc.match('really [big]')
```

### OR Patterns

Parentheses with pipe symbols create OR conditions:

```javascript
// Match either "dog", "cat", or "bird"
let animals = doc.match('(dog|cat|bird)')
```

### Greedy Matching

The `+` symbol indicates one or more matches:

```javascript
// Match one or more adjectives followed by a noun
let descriptiveNouns = doc.match('#Adjective+ #Noun')
```

### Nested Groups

Curly braces create logical groups that can be extracted together:

```javascript
// Group the entire noun phrase together
let nounPhrases = doc.match('{the #Adjective? #Noun}')
```

Sources: Architecture Overview Diagram 3

## Pattern Matching Workflow

```mermaid
sequenceDiagram
    participant User
    participant View as "View Object"
    participant Parser as "Pattern Parser"
    participant Matchers as "Matcher Functions"
    participant NewView as "Result View"
    
    User->>View: .match(pattern)
    View->>Parser: Parse pattern
    Parser->>Matchers: Convert to matcher functions
    Matchers->>View: Traverse document terms
    View->>NewView: Create new View with matches
    NewView->>User: Return matched results
```

Sources: Architecture Overview Diagram 3

## Working with Match Results

Pattern matching returns a new View object containing only the matched terms. This allows for method chaining and further processing:

```javascript
let doc = nlp('The quick brown fox jumps over the lazy dog')

// Match and then transform
doc.match('#Adjective #Noun').toTitleCase()

// Extract values
let adjectives = doc.match('#Adjective').out('array')

// Get text
let result = doc.match('brown fox').text()
```

## Common Pattern Matching Use Cases

1. **Entity extraction**: Identifying specific entities like people, places, or organizations
   ```javascript
   let people = doc.match('#Person')
   let places = doc.match('#Place')
   ```

2. **Phrase analysis**: Finding specific phrase patterns
   ```javascript
   let nounPhrases = doc.match('{the? #Adjective* #Noun+}')
   ```

3. **Text filtering**: Focusing on specific parts of text
   ```javascript
   let questions = doc.match('(who|what|where|when|why|how) (#Pronoun|#Determiner)? #Verb')
   ```

4. **Data extraction**: Pulling structured data from unstructured text
   ```javascript
   let amounts = doc.match('#Value #Currency')
   ```

## Pattern Matching Implementation

The pattern matching system works by parsing the pattern string into a structured representation, then applying matching logic against the document's terms.

```mermaid
flowchart TD
    subgraph "Pattern Parsing"
        PatternString["Pattern String"]
        LexicalAnalysis["Lexical Analysis"]
        PatternTokens["Pattern Tokens"]
        PatternTree["Pattern Tree"]
    end
    
    subgraph "Pattern Matching"
        MatchFn["match() Function"]
        TraverseTerms["Traverse Document Terms"]
        EvaluateMatches["Evaluate Pattern Matches"]
        ConstructResult["Construct Result View"]
    end
    
    PatternString --> LexicalAnalysis
    LexicalAnalysis --> PatternTokens
    PatternTokens --> PatternTree
    PatternTree --> MatchFn
    MatchFn --> TraverseTerms
    TraverseTerms --> EvaluateMatches
    EvaluateMatches --> ConstructResult
```

Sources: Architecture Overview Diagram 3

## Pattern Matching and the Tag System

Pattern matching in Compromise is tightly integrated with the part-of-speech tagging system. Tag patterns (using `#TagName`) leverage the existing POS tagging to enable powerful semantic matching.

```mermaid
flowchart LR
    subgraph "Text Processing Pipeline"
        Text["Raw Text"]
        Tokenizer["Tokenizer"]
        Tagger["POS Tagger"]
        TaggedDoc["Tagged Document"]
    end
    
    subgraph "Pattern Matching"
        TagPattern["#Tag Pattern"]
        Matcher["match() Method"]
        Result["Match Result"]
    end
    
    Text --> Tokenizer
    Tokenizer --> Tagger
    Tagger --> TaggedDoc
    TaggedDoc --> Matcher
    TagPattern --> Matcher
    Matcher --> Result
```

Sources: Architecture Overview Diagrams 1 and 2

## Performance Considerations

Pattern matching operations can be computationally intensive, especially with complex patterns on large texts. Consider these performance tips:

1. Be as specific as possible with patterns
2. Match against smaller document subsets when possible
3. Use simpler patterns before applying more complex ones
4. Prefer tag-based matching when appropriate, as it leverages pre-computed tags

## Related Functionality

Pattern matching powers many other features in the library:

- `.replace()`: Replace matched patterns with new text
- `.before()`, `.after()`: Get text before or after matches
- `.if()`, `.ifNo()`: Conditional processing based on matches
- `.not()`: Inverse matching (everything except the pattern)

For more details on text manipulation using these methods, see [Text Manipulation](#4).

---

# Page: Verb Conjugation

# Verb Conjugation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/pairs/Gerund.js](data/pairs/Gerund.js)
- [data/pairs/PastTense.js](data/pairs/PastTense.js)
- [data/pairs/PresentTense.js](data/pairs/PresentTense.js)
- [src/1-one/change/api/insert.js](src/1-one/change/api/insert.js)
- [src/1-one/change/api/lib/insert.js](src/1-one/change/api/lib/insert.js)
- [src/1-one/change/api/remove.js](src/1-one/change/api/remove.js)
- [src/1-one/change/api/replace.js](src/1-one/change/api/replace.js)
- [src/1-one/pointers/methods/getDoc.js](src/1-one/pointers/methods/getDoc.js)
- [src/2-two/preTagger/methods/transform/verbs/conjugate/index.js](src/2-two/preTagger/methods/transform/verbs/conjugate/index.js)
- [src/2-two/preTagger/methods/transform/verbs/toInfinitive/index.js](src/2-two/preTagger/methods/transform/verbs/toInfinitive/index.js)
- [src/2-two/preTagger/model/models/_data.js](src/2-two/preTagger/model/models/_data.js)
- [src/2-two/preTagger/model/patterns/endsWith.js](src/2-two/preTagger/model/patterns/endsWith.js)
- [src/3-three/sentences/conjugate/toFuture.js](src/3-three/sentences/conjugate/toFuture.js)
- [src/3-three/sentences/conjugate/toInfinitive.js](src/3-three/sentences/conjugate/toInfinitive.js)
- [src/3-three/sentences/conjugate/toPast.js](src/3-three/sentences/conjugate/toPast.js)
- [src/3-three/sentences/conjugate/toPresent.js](src/3-three/sentences/conjugate/toPresent.js)
- [src/3-three/verbs/api/api.js](src/3-three/verbs/api/api.js)
- [src/3-three/verbs/api/conjugate/toFuture.js](src/3-three/verbs/api/conjugate/toFuture.js)
- [src/3-three/verbs/api/conjugate/toGerund.js](src/3-three/verbs/api/conjugate/toGerund.js)
- [src/3-three/verbs/api/conjugate/toInfinitive.js](src/3-three/verbs/api/conjugate/toInfinitive.js)
- [src/3-three/verbs/api/conjugate/toPast.js](src/3-three/verbs/api/conjugate/toPast.js)
- [src/3-three/verbs/api/conjugate/toPresent.js](src/3-three/verbs/api/conjugate/toPresent.js)
- [src/3-three/verbs/api/lib.js](src/3-three/verbs/api/lib.js)
- [src/3-three/verbs/api/parse/grammar/forms.js](src/3-three/verbs/api/parse/grammar/forms.js)
- [src/3-three/verbs/api/parse/grammar/index.js](src/3-three/verbs/api/parse/grammar/index.js)
- [src/3-three/verbs/api/toJSON.js](src/3-three/verbs/api/toJSON.js)
- [src/API/View.js](src/API/View.js)
- [tests/one/change/insert.test.js](tests/one/change/insert.test.js)
- [tests/one/change/remove.test.js](tests/one/change/remove.test.js)
- [tests/three/redact.test.js](tests/three/redact.test.js)
- [tests/three/sentences/tense.test.js](tests/three/sentences/tense.test.js)
- [tests/three/verbs/conjugate.test.js](tests/three/verbs/conjugate.test.js)
- [tests/three/verbs/imperative.test.js](tests/three/verbs/imperative.test.js)
- [tests/three/verbs/toFuture.test.js](tests/three/verbs/toFuture.test.js)
- [tests/three/verbs/toGerund.test.js](tests/three/verbs/toGerund.test.js)
- [tests/three/verbs/toInfinitive.test.js](tests/three/verbs/toInfinitive.test.js)
- [tests/three/verbs/toPast.test.js](tests/three/verbs/toPast.test.js)
- [tests/three/verbs/toPresent.test.js](tests/three/verbs/toPresent.test.js)
- [tests/three/verbs/verb-root.test.js](tests/three/verbs/verb-root.test.js)
- [tests/two/transform/clone.test.js](tests/two/transform/clone.test.js)
- [tests/two/transform/replace.test.js](tests/two/transform/replace.test.js)
- [types/view/one.d.ts](types/view/one.d.ts)

</details>



This document explains the verb conjugation system in compromise, which allows for the identification and transformation of verbs between different forms. The system can convert between infinitives, tenses (past, present, future), gerunds, and participles while preserving grammatical context.

For information about how verbs are initially identified and tagged in text, see [Part-of-Speech Tagging](#3.1).

## System Overview

The verb conjugation system in compromise provides both conjugation (generating all forms of a verb) and targeted conversions (changing a verb to a specific tense or form). The system handles various complexity levels - from simple verbs to complex grammatical constructions with auxiliaries, negations, and modals.

```mermaid
flowchart TD
    subgraph "User API"
        verbs["doc.verbs()"] --> toInf["toInfinitive()"]
        verbs --> toPast["toPastTense()"]
        verbs --> toPresent["toPresentTense()"]
        verbs --> toFuture["toFutureTense()"]
        verbs --> toGerund["toGerund()"]
        verbs --> toPart["toPastParticiple()"]
        verbs --> conj["conjugate()"]
    end
    
    subgraph "Internal Process"
        toInf & toPast & toPresent & toFuture & toGerund & toPart --> parse["parseVerb()"]
        parse --> grammar["getGrammar()"]
        grammar --> formID["Identify Form (e.g., 'present-progressive')"]
        formID --> transform["Apply Transformation"]
        transform --> replace["Replace Text"]
    end
    
    subgraph "Pattern Data"
        transform --> patternData["Pattern Data"]
        patternData --> regular["Regular Rules"]
        patternData --> irregular["Irregular Verbs"]
    end
```

Sources: [src/3-three/verbs/api/api.js:16-172](), [src/3-three/verbs/api/conjugate/toInfinitive.js:1-31](), [src/3-three/verbs/api/parse/grammar/index.js:1-33]()

## Verb API

The main entry point is the `.verbs()` method, which returns a specialized `Verbs` view with conjugation methods:

```javascript
let doc = nlp('he walks quickly')
doc.verbs().toPastTense() // 'he walked quickly'
doc.verbs().toFutureTense() // 'he will walk quickly'
```

### Key Methods

| Method | Purpose | Example Result |
|--------|---------|----------------|
| `toInfinitive()` | Convert to base form | "walk" |
| `toPresentTense()` | Convert to present tense | "walks" |
| `toPastTense()` | Convert to past tense | "walked" |
| `toFutureTense()` | Convert to future tense | "will walk" |
| `toGerund()` | Convert to -ing form | "walking" |
| `toPastParticiple()` | Convert to past participle | "walked" |
| `conjugate()` | Generate all forms | {Infinitive: "walk", PastTense: "walked", ...} |

Sources: [src/3-three/verbs/api/api.js:56-128]()

## Conjugation Process

The verb conjugation process involves several steps:

```mermaid
flowchart LR
    Input["Input Verb"] --> Parse["Parse Verb Structure"]
    Parse --> Components["Extract Components"]
    
    subgraph "Components"
        root["Root Verb"]
        aux["Auxiliaries"]
        neg["Negation"]
        adv["Adverbs"]
    end
    
    Components --> Grammar["Determine Grammar Form"]
    Grammar --> Forms["Match Form Pattern"]
    
    Forms --> Transform["Apply Transformation Rules"]
    Transform --> Output["Output Conjugated Form"]
    
    subgraph "Pattern Data Access"
        Transform --> Data["Verb Pattern Data"]
        Data --> Replace["Apply Replacement"]
    end
```

1. **Parsing**: The verb is parsed to identify its components:
   - Root verb ("walking" in "is walking")
   - Auxiliary verbs ("is" in "is walking")
   - Negation ("not" in "is not walking")
   - Adverbs ("quickly" in "walks quickly")

2. **Grammar Analysis**: The system determines the grammatical form of the verb phrase, such as "simple-present", "present-progressive", or "past-perfect".

3. **Transformation**: Based on the identified form, specific transformation rules are applied to convert the verb to the target form.

4. **Text Replacement**: The original text is replaced while preserving tags, punctuation, and context.

Sources: [src/3-three/verbs/api/conjugate/toPast.js:4-208](), [src/3-three/verbs/api/conjugate/toPresent.js:4-233](), [src/3-three/verbs/api/conjugate/toFuture.js:3-151]()

## Grammatical Forms

The system recognizes and can transform between various grammatical forms:

| Form Category | Form Name | Example | Pattern |
|---------------|-----------|---------|---------|
| Simple | simple-present | "he walks" | `^#PresentTense$` |
| Simple | simple-past | "he walked" | `^#PastTense$` |
| Simple | simple-future | "he will walk" | `^will #Adverb? #Infinitive` |
| Progressive | present-progressive | "he is walking" | `^(is\|are\|am) #Gerund$` |
| Progressive | past-progressive | "he was walking" | `^(was\|were) #Gerund$` |
| Progressive | future-progressive | "he will be walking" | `^will be #Gerund$` |
| Perfect | present-perfect | "he has walked" | `^(has\|have) #PastTense$` |
| Perfect | past-perfect | "he had walked" | `^had #PastTense$` |
| Perfect | future-perfect | "he will have walked" | `^will have #PastTense$` |
| Passive | passive-present | "it is fixed" | `^(is\|are\|am) #Passive` |
| Passive | passive-past | "it was fixed" | `(got\|were\|was) #Passive` |
| Other | auxiliary-past | "he did walk" | `^did #Infinitive$` |
| Other | want-infinitive | "wants to walk" | `^(want\|wants\|wanted) to #Infinitive$` |
| Other | modal-infinitive | "can walk" | `^#Modal #Infinitive$` |

Sources: [src/3-three/verbs/api/parse/grammar/forms.js:19-170]()

## Core Transformation Logic

The core of the conjugation system involves two main components:

1. **Pattern Matching**: Identifying verb forms using patterns
2. **Form-specific Transformation**: Applying rules based on the current form

Each transformation function (like `toPast`, `toPresent`, etc.) contains form-specific handlers that know how to transform verbs from one form to another:

```javascript
// Example from toPast.js (simplified)
const forms = {
  'simple-present': (vb, parsed) => {
    // Convert present tense to past tense
    // e.g., "walks" -> "walked"
  },
  'present-progressive': (vb) => {
    // Convert present progressive to past progressive
    // e.g., "is walking" -> "was walking"
    vb.replace('are', 'were')
    vb.replace('(is|are|am)', 'was')
    return vb
  },
  'future-progressive': (vb, parsed) => {
    // Convert future progressive to past progressive
    // e.g., "will be walking" -> "was walking"
    vb.match(parsed.root).insertBefore('was')
    vb.remove('(will|be)')
    return vb
  },
  // ... many more form handlers
}
```

Sources: [src/3-three/verbs/api/conjugate/toPast.js:70-196](), [src/3-three/verbs/api/conjugate/toPresent.js:55-221](), [src/3-three/verbs/api/conjugate/toFuture.js:38-135]()

## Core Conjugation and Verb Data

The fundamental verb conjugation logic uses pattern-based transformation for both regular and irregular verbs:

```mermaid
flowchart TD
    Infinitive["Infinitive Form"] --> Conjugate["conjugate()"]
    
    Conjugate --> Regular{Is Regular?}
    Regular -->|Yes| RegularRules["Apply Regular Rules"]
    Regular -->|No| IrregularRules["Apply Irregular Patterns"]
    
    RegularRules --> Result["Generated Forms"]
    IrregularRules --> Result
    
    subgraph "Pattern Data Files"
        PastTenseData["PastTense.js"]
        PresentTenseData["PresentTense.js"]
        GerundData["Gerund.js"]
        ParticiplesData["Participle.js"]
    end
    
    RegularRules -.-> PastTenseData & PresentTenseData & GerundData & ParticiplesData
    IrregularRules -.-> PastTenseData & PresentTenseData & GerundData & ParticiplesData
```

The basic conjugation function transforms an infinitive verb to its various forms:

```javascript
// From src/2-two/preTagger/methods/transform/verbs/conjugate/index.js
conjugate('walk', model)
// Returns:
// {
//   Infinitive: 'walk',
//   PastTense: 'walked',
//   PresentTense: 'walks',
//   Gerund: 'walking',
//   FutureTense: 'will walk'
// }
```

### Pattern Data Files

The system uses data patterns for verb transformation:

1. **Regular Patterns**:
   - Add 's' for present tense (walk → walks)
   - Add 'ed' for past tense (walk → walked)
   - Add 'ing' for gerund (walk → walking)

2. **Irregular Patterns**:
   - Stored in pattern files like `PastTense.js` (go → went)
   - Handle special cases like vowel changes (run → ran)
   - Cover patterns for different word endings

Sources: [src/2-two/preTagger/methods/transform/verbs/conjugate/index.js:14-57](), [src/2-two/preTagger/methods/transform/verbs/toInfinitive/index.js:35-67](), [src/2-two/preTagger/model/models/_data.js:1-45](), [data/pairs/PastTense.js:1-10]()

## Text Manipulation

The conjugation system relies on compromise's text manipulation capabilities to make the actual transformations:

1. **Replacement**: The `replace` method replaces terms while preserving context
2. **Insertion**: The `insert` method adds new terms
3. **Removal**: The `remove` method removes terms

These operations preserve document structure, punctuation, whitespace, and tagging.

```javascript
// Example usage within conjugation functions
vb.replace(root, newForm, {tags: true})  // Replace keeping tags
vb.remove(auxiliary)                      // Remove auxiliary verbs
vb.prepend('will')                       // Add 'will' for future tense
```

Sources: [src/1-one/change/api/replace.js:10-133](), [src/1-one/change/api/remove.js:45-86](), [src/1-one/change/api/insert.js:87-99]()

## Examples

Here are examples showing the verb conjugation system in action:

### Simple Tense Conversion

```javascript
// Convert from present to past
nlp('he walks').verbs().toPastTense().text()  // "he walked"

// Convert from past to future
nlp('he walked').verbs().toFutureTense().text()  // "he will walk"

// Convert to infinitive
nlp('he is walking').verbs().toInfinitive().text()  // "he walk"
```

### Complex Grammar Handling

```javascript
// Present progressive to past progressive
nlp('he is walking quickly').verbs().toPastTense().text()  // "he was walking quickly"

// Future perfect to present perfect
nlp('he will have walked').verbs().toPresentTense().text()  // "he has walked"

// Present perfect to infinitive with negation
nlp('he has not walked').verbs().toInfinitive().text()  // "he do not walk"
```

### Full Conjugation

```javascript
// Generate all forms of a verb
nlp('walk').verbs().conjugate()[0]
// {
//   Infinitive: 'walk',
//   PastTense: 'walked',
//   PresentTense: 'walks',
//   Gerund: 'walking',
//   FutureTense: 'will walk'
// }
```

Sources: [tests/three/verbs/toPast.test.js:6-222](), [tests/three/verbs/toPresent.test.js:6-266](), [tests/three/verbs/toFuture.test.js:6-206](), [tests/three/verbs/toInfinitive.test.js:5-477]()

## Extension Points

The verb conjugation system can be extended in several ways:

1. **Adding new verb patterns**: By extending the pattern data files
2. **Supporting new grammatical forms**: By adding patterns to the `forms.js` file
3. **Creating custom transformation rules**: By implementing new form handlers

Sources: [src/3-three/verbs/api/parse/grammar/forms.js:19-170](), [src/2-two/preTagger/model/models/_data.js:1-45]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-and-test.yml](.github/workflows/build-and-test.yml)
- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [builds/compromise.js](builds/compromise.js)
- [builds/one/compromise-one.cjs](builds/one/compromise-one.cjs)
- [builds/one/compromise-one.mjs](builds/one/compromise-one.mjs)
- [builds/three/compromise-three.cjs](builds/three/compromise-three.cjs)
- [builds/three/compromise-three.mjs](builds/three/compromise-three.mjs)
- [builds/two/compromise-two.cjs](builds/two/compromise-two.cjs)
- [builds/two/compromise-two.mjs](builds/two/compromise-two.mjs)
- [changelog.md](changelog.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [plugins/speech/README.md](plugins/speech/README.md)
- [plugins/speech/scratch.js](plugins/speech/scratch.js)
- [plugins/speech/src/api.js](plugins/speech/src/api.js)
- [plugins/speech/src/compute/syllables/index.js](plugins/speech/src/compute/syllables/index.js)
- [plugins/speech/src/plugin.js](plugins/speech/src/plugin.js)
- [plugins/speech/tests/soundsLike.test.js](plugins/speech/tests/soundsLike.test.js)
- [plugins/speech/tests/syllables.test.js](plugins/speech/tests/syllables.test.js)
- [plugins/wikipedia/README.md](plugins/wikipedia/README.md)
- [plugins/wikipedia/src/plugin.js](plugins/wikipedia/src/plugin.js)
- [src/_version.js](src/_version.js)

</details>



The compromise Plugin System provides a structured way to extend the library's functionality through custom modules. This system allows developers to add new methods, tag rules, lexicon entries, computational functions, and more without modifying the core codebase. This page describes the plugin architecture, integration points, and how to create and use plugins.

For information about creating your own plugins, see [Creating Plugins](#6.2).

## Architecture Overview

The plugin system is designed around a well-defined extension mechanism that allows plugins to integrate at multiple points within the compromise architecture.

```mermaid
flowchart TB
    subgraph "Core Library"
        nlp["compromise (nlp)"]
        world["world object"]
        View["View class"]
    end
    
    subgraph "Plugin Integration"
        plugin["nlp.plugin(myPlugin)"]
        plugin --> integrate
        
        subgraph "integrate"
            direction LR
            methods["methods"]
            model["model"]
            compute["compute functions"] 
            api["API methods"]
            hooks["hooks"]
            tags["custom tags"]
            words["lexicon words"]
        end
    end
    
    integrate --> world
    api --> View
```

The plugin system works by merging plugin components into the core library's "world" object, which contains all methods, models, compute functions, and hooks. Additionally, plugins can extend the View class prototype to add new API methods.

Sources: [builds/compromise.js:81-95](), [builds/three/compromise-three.cjs:81-95](), [builds/two/compromise-two.cjs:81-95](), [builds/one/compromise-one.cjs:81-95]()

## Plugin Structure

A plugin is an object with specific properties that the compromise library recognizes and integrates into its core functionality. Here's the standard structure of a plugin:

```mermaid
classDiagram
    class "Plugin Object" {
        api(View) : function
        compute : object
        methods : object
        model : object
        hooks : array
        tags : object
        words : object
        frozen : object
        irregulars : object
        lib : object
        mutate(world, nlp) : function
    }
```

Each property serves a specific purpose in extending the library:

| Property   | Type     | Description                                                  |
|------------|----------|--------------------------------------------------------------|
| `api`      | Function | Adds methods to View.prototype to extend API                 |
| `compute`  | Object   | Custom computation functions for text analysis               |
| `methods`  | Object   | Internal methods grouped by level (one, two, three)          |
| `model`    | Object   | Data models and lexicons                                     |
| `hooks`    | Array    | Named hooks to register with the pipeline                    |
| `tags`     | Object   | Custom tags for the tagger                                   |
| `words`    | Object   | Words to add to the lexicon                                  |
| `frozen`   | Object   | Words with frozen tags to add to lexicon                     |
| `irregulars`| Object  | Irregular word forms for conjugation/inflection               |
| `lib`      | Object   | Helper functions to expose on the main nlp object            |
| `mutate`   | Function | Custom function to modify world or nlp objects after loading |

Sources: [builds/compromise.js:61-95](), [plugins/wikipedia/src/plugin.js:4-18](), [plugins/speech/src/plugin.js:1-7]()

## Integration Process

When a plugin is registered with `nlp.plugin()` or `nlp.extend()`, compromise goes through a systematic integration process:

```mermaid
sequenceDiagram
    participant Developer
    participant nlp as "nlp Object"
    participant world as "world Object"
    participant View as "View Class"
    
    Developer->>nlp: nlp.plugin(myPlugin)
    nlp->>world: Merge plugin.methods into world.methods
    nlp->>world: Merge plugin.model into world.model
    nlp->>world: Add plugin.irregulars to world.model
    nlp->>world: Merge plugin.compute into world.compute
    nlp->>world: Add plugin.hooks to world.hooks
    nlp->>View: Apply plugin.api to View.prototype
    nlp->>nlp: Add plugin.lib methods to nlp
    nlp->>nlp: Register plugin.tags with addTags()
    nlp->>nlp: Register plugin.words with addWords()
    nlp->>nlp: Call plugin.mutate(world, nlp) if provided
```

This process is handled by the internal function that's called from the `plugin` method.

Sources: [builds/compromise.js:61-95](), [builds/three/compromise-three.cjs:61-95]()

## Key Integration Points

### API Extensions

The `api` function allows plugins to add new methods to the View class prototype, extending the chainable API.

```javascript
const plugin = {
  api: function(View) {
    View.prototype.newMethod = function() {
      // Implementation
      return this
    }
  }
}
```

This is the most common way to extend compromise, adding new chainable methods to process or extract information from text.

Example from Wikipedia plugin:

```javascript
api: function (View) {
  View.prototype.wikipedia = function () {
    return this.lookup(this.world.model.wpTree)
  }
}
```

Sources: [plugins/wikipedia/src/plugin.js:4-9](), [plugins/speech/src/api.js:1-32]()

### Compute Functions

The `compute` property adds new computational functions that can be called via the `.compute()` method:

```javascript
const plugin = {
  compute: {
    myComputation: function(view) {
      // Process the view's docs and add metadata
      view.docs.forEach(terms => {
        // Implementation
      })
    }
  }
}
```

Compute functions typically process the document's terms and add metadata that can be used by other methods.

Sources: [plugins/speech/src/compute/syllables/index.js:1-13]()

### Model Extensions

The `model` property allows plugins to add data models to the world object:

```javascript
const plugin = {
  model: {
    one: {
      myData: { /* data */ }
    }
  }
}
```

These models can include lexicons, patterns, or any other data needed by the plugin.

Sources: [builds/compromise.js:61-95]()

### Custom Tags

Plugins can add custom tags to the tagger through the `tags` property:

```javascript
const plugin = {
  tags: {
    'CustomTag': {
      is: 'Noun',
      color: 'blue'
    }
  }
}
```

Sources: [builds/compromise.js:92]()

### Lexicon Extensions

Plugins can add words to the lexicon using the `words` property:

```javascript
const plugin = {
  words: {
    'specialterm': 'CustomTag'
  }
}
```

The `frozen` property works similarly but ensures the tags cannot be changed later.

Sources: [builds/compromise.js:93-94]()

### Custom Mutation

For more complex initialization, plugins can use the `mutate` function:

```javascript
const plugin = {
  mutate: function(world, nlp) {
    // Complex initialization
    world.model.customData = nlp.buildTrie(myWordList)
  }
}
```

This is useful for advanced operations like building tries or other data structures.

Sources: [plugins/wikipedia/src/plugin.js:10-15]()

## Plugin Registration and Usage

To register a plugin with compromise:

```javascript
// Import the plugin
import myPlugin from 'compromise-myplugin'

// Register the plugin
nlp.plugin(myPlugin)
// OR
nlp.extend(myPlugin) // Alias for plugin

// Now use new functionality
let doc = nlp('some text')
doc.newMethod()
```

Internally, the plugin method integrates the plugin with the world object and returns the nlp object for chaining:

```javascript
h.plugin = function(e) {
  return s(e, this._world, View, this), this
}
h.extend = h.plugin // Alias
```

Sources: [builds/compromise.js:81-83](), [builds/three/compromise-three.cjs:81-83]()

## Real-World Plugin Examples

### Wikipedia Plugin

The Wikipedia plugin adds a `.wikipedia()` method to find Wikipedia articles mentioned in text:

```javascript
import plg from 'compromise-wikipedia'
nlp.extend(plg)

let doc = nlp('You could always go to McGill, the Harvard of Canada!')
let m = doc.wikipedia()
m.json()
// Returns matches of Wikipedia articles
```

This plugin demonstrates:
1. Using the `api` function to add a new method
2. Using `mutate` to build a trie for efficient lookup
3. Integrating with compromise's lookup system

Sources: [plugins/wikipedia/src/plugin.js:4-18](), [plugins/wikipedia/README.md:31-39]()

### Speech Plugin

The Speech plugin adds methods for syllable analysis and pronunciation:

```javascript
import plg from 'compromise-speech'
nlp.extend(plg)

let doc = nlp('seventh millenium. white collar')
doc.syllables()
// [ [ 'se', 'venth', 'mil', 'le', 'nium' ], [ 'white', 'col', 'lar' ] ]

doc.soundsLike()
// [ [ 'sefenth', 'milenium' ], [ 'wite', 'kolar' ] ]
```

This plugin demonstrates:
1. Adding multiple API methods
2. Implementing compute functions
3. Processing each term to add metadata

Sources: [plugins/speech/src/api.js:1-32](), [plugins/speech/README.md:24-86]()

## Best Practices for Plugin Development

1. **Focused Functionality**: Keep plugins focused on specific functionalities
2. **Chain-Friendly**: Methods should return `this` for chaining
3. **Computation Efficiency**: Use `.compute()` for expensive operations
4. **Proper Integration**: Use the correct integration points for your functionality
5. **Respect Existing Tags**: When adding tags, follow compromise's naming conventions
6. **Document API**: Provide clear documentation of added methods
7. **Proper Testing**: Include tests for your plugin's functionality

## Conclusion

The compromise plugin system offers a powerful and flexible way to extend the library's functionality. Through well-defined integration points, plugins can add new methods, computational capabilities, custom tags, and more. This architecture makes compromise highly extensible while keeping the core library focused and lightweight.

Sources: [package.json:5](), [builds/compromise.js:77-95]()

---

# Page: Dates Plugin

# Dates Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/dates/README.md](plugins/dates/README.md)
- [plugins/dates/builds/compromise-dates.cjs](plugins/dates/builds/compromise-dates.cjs)
- [plugins/dates/builds/compromise-dates.min.js](plugins/dates/builds/compromise-dates.min.js)
- [plugins/dates/builds/compromise-dates.mjs](plugins/dates/builds/compromise-dates.mjs)
- [plugins/dates/changelog.md](plugins/dates/changelog.md)
- [plugins/dates/index.d.ts](plugins/dates/index.d.ts)
- [plugins/dates/package-lock.json](plugins/dates/package-lock.json)
- [plugins/dates/package.json](plugins/dates/package.json)
- [plugins/dates/scratch.js](plugins/dates/scratch.js)
- [plugins/dates/scripts/version.js](plugins/dates/scripts/version.js)
- [plugins/dates/src/_version.js](plugins/dates/src/_version.js)
- [plugins/dates/src/api/dates.js](plugins/dates/src/api/dates.js)
- [plugins/dates/src/api/durations/index.js](plugins/dates/src/api/durations/index.js)
- [plugins/dates/src/api/durations/parse.js](plugins/dates/src/api/durations/parse.js)
- [plugins/dates/src/api/find/index.js](plugins/dates/src/api/find/index.js)
- [plugins/dates/src/api/find/split.js](plugins/dates/src/api/find/split.js)
- [plugins/dates/src/api/index.js](plugins/dates/src/api/index.js)
- [plugins/dates/src/api/normalize.js](plugins/dates/src/api/normalize.js)
- [plugins/dates/src/api/parse/one/01-tokenize/03-time.js](plugins/dates/src/api/parse/one/01-tokenize/03-time.js)
- [plugins/dates/src/api/parse/one/02-parse/03-next-last.js](plugins/dates/src/api/parse/one/02-parse/03-next-last.js)
- [plugins/dates/src/api/parse/one/02-parse/05-explicit.js](plugins/dates/src/api/parse/one/02-parse/05-explicit.js)
- [plugins/dates/src/api/parse/one/index.js](plugins/dates/src/api/parse/one/index.js)
- [plugins/dates/src/api/parse/one/units/Unit.js](plugins/dates/src/api/parse/one/units/Unit.js)
- [plugins/dates/src/api/parse/one/units/_year.js](plugins/dates/src/api/parse/one/units/_year.js)
- [plugins/dates/src/api/parse/range/02-date-range.js](plugins/dates/src/api/parse/range/02-date-range.js)
- [plugins/dates/src/api/parse/range/intervals/index.js](plugins/dates/src/api/parse/range/intervals/index.js)
- [plugins/dates/src/api/times.js](plugins/dates/src/api/times.js)
- [plugins/dates/src/compute/index.js](plugins/dates/src/compute/index.js)
- [plugins/dates/src/compute/matches.js](plugins/dates/src/compute/matches.js)
- [plugins/dates/src/model/tags.js](plugins/dates/src/model/tags.js)
- [plugins/dates/src/model/words/dates.js](plugins/dates/src/model/words/dates.js)
- [plugins/dates/src/model/words/durations.js](plugins/dates/src/model/words/durations.js)
- [plugins/dates/src/model/words/holidays.js](plugins/dates/src/model/words/holidays.js)
- [plugins/dates/src/model/words/index.js](plugins/dates/src/model/words/index.js)
- [plugins/dates/src/model/words/times.js](plugins/dates/src/model/words/times.js)
- [plugins/dates/src/plugin.js](plugins/dates/src/plugin.js)
- [plugins/dates/tests/backlog/interval.ignore.js](plugins/dates/tests/backlog/interval.ignore.js)
- [plugins/dates/tests/backlog/units.ignore.js](plugins/dates/tests/backlog/units.ignore.js)
- [plugins/dates/tests/before-after.test.js](plugins/dates/tests/before-after.test.js)
- [plugins/dates/tests/chronic.test.js](plugins/dates/tests/chronic.test.js)
- [plugins/dates/tests/day-start.test.js](plugins/dates/tests/day-start.test.js)
- [plugins/dates/tests/dmy.test.js](plugins/dates/tests/dmy.test.js)
- [plugins/dates/tests/duration-range.test.js](plugins/dates/tests/duration-range.test.js)
- [plugins/dates/tests/duration.test.js](plugins/dates/tests/duration.test.js)
- [plugins/dates/tests/durations.test.js](plugins/dates/tests/durations.test.js)
- [plugins/dates/tests/end.test.js](plugins/dates/tests/end.test.js)
- [plugins/dates/tests/equals.test.js](plugins/dates/tests/equals.test.js)
- [plugins/dates/tests/full-iso.test.js](plugins/dates/tests/full-iso.test.js)
- [plugins/dates/tests/fullDates.test.js](plugins/dates/tests/fullDates.test.js)
- [plugins/dates/tests/has-date.test.js](plugins/dates/tests/has-date.test.js)
- [plugins/dates/tests/phrase.test.js](plugins/dates/tests/phrase.test.js)
- [plugins/dates/tests/startDates.test.js](plugins/dates/tests/startDates.test.js)
- [plugins/dates/tests/tagger/ambiguous.test.js](plugins/dates/tests/tagger/ambiguous.test.js)
- [plugins/dates/tests/tagger/date-chunk.test.js](plugins/dates/tests/tagger/date-chunk.test.js)
- [plugins/dates/tests/times.test.js](plugins/dates/tests/times.test.js)
- [plugins/dates/tests/timezone.test.js](plugins/dates/tests/timezone.test.js)
- [plugins/dates/tests/to-iso.test.js](plugins/dates/tests/to-iso.test.js)
- [plugins/dates/tests/tokenizer.test.js](plugins/dates/tests/tokenizer.test.js)

</details>



The Dates Plugin extends the compromise NLP library with comprehensive date parsing, extraction, and manipulation capabilities. It enables extraction of date and time information from natural language text in a wide variety of formats and provides an intuitive API for working with these extracted temporal entities.

## Purpose and Scope

This document covers the architecture, components, and usage of the Dates Plugin. It explains how the plugin recognizes and processes date expressions in text and how to use its API to extract, format, and manipulate dates.

The plugin specifically handles:
- Explicit dates (e.g., "March 2nd, 2020", "2022/03/15")
- Relative dates (e.g., "next Tuesday", "3 days ago")
- Time expressions (e.g., "4:30pm", "noon")
- Date ranges (e.g., "between June and July", "from Monday to Friday")
- Duration expressions (e.g., "for 2 hours", "3 weeks")

For information about the core compromise library and its pattern matching capabilities, see [Core Architecture](#2).

Sources: [plugins/dates/README.md:24-72](), [plugins/dates/package.json:1-15]()

## Architecture Overview

```mermaid
graph TD
    nlp["nlp()"] --> Plugin["Plugin System"]
    Plugin --> DatesPlugin["compromise-dates"]
    DatesPlugin --- Spacetime["spacetime library"]
    DatesPlugin --- SpacetimeHoliday["spacetime-holiday"]
    
    DatesPlugin --> Compute["compute/index.js"]
    DatesPlugin --> API["api/index.js"]
    DatesPlugin --> Model["model/ (tags, words, regex)"]
    
    API --> DatesMethods["doc.dates()"]
    API --> TimesMethods["doc.times()"]
    API --> DurationsMethods["doc.durations()"]
    
    subgraph "Parsing Pipeline"
        Find["find() - Identify dates"]
        Parse["parseDate()"]
        Tokenize["tokenize()"]
        ParseUnit["parse()"]
        Transform["transform()"]
    end
    
    DatesMethods --> Find
    Find --> Parse
    Parse --> Tokenize
    Tokenize --> ParseUnit
    ParseUnit --> Transform
    Transform --> Result["Date Results"]
```

The Dates Plugin integrates with compromise through the plugin system, adding specialized date-related tagging, parsing, and manipulation capabilities. It leverages the spacetime library for timezone handling and date calculations.

Sources: [plugins/dates/src/plugin.js:1-25](), [plugins/dates/package.json:1-45]()

## Date Parsing Pipeline

```mermaid
sequenceDiagram
    participant Text as "Natural Language Text"
    participant Find as "findDate()"
    participant Parse as "parseDate()"
    participant Tokenize as "tokenize()"
    participant Unit as "parse()"
    participant Transform as "transform()"
    participant Result as "Date Result"
    
    Text->>Find: Input text
    Find->>Parse: Date expressions
    Parse->>Tokenize: Extract shifts, time, timezone
    Tokenize->>Unit: Create base date unit
    Unit->>Transform: Apply modifications
    Transform->>Result: Return final date object
```

The date parsing pipeline consists of several stages:

1. **Finding Date Expressions**: Identifies text segments that contain date information using pattern matching
2. **Tokenization**: Breaks down date expressions into components like shifts, times, and timezones
3. **Parsing**: Converts tokenized parts into date structures
4. **Transformation**: Applies modifications and calculations to create final date objects

Sources: [plugins/dates/src/api/parse/one/index.js:1-41](), [plugins/dates/src/api/find/index.js](), [plugins/dates/src/compute/matches.js:1-108]()

## Date Types and Units

The plugin processes various date formats and expressions:

### Explicit Dates
- "March 2nd, 2020"
- "2020-03-02"
- "03/02/2020"

### Relative Dates
- "next Tuesday"
- "3 days ago"
- "last week"

### Named Dates
- "today", "tomorrow"
- "Christmas", "New Year's Eve"

### Time Expressions
- "3pm", "15:30"
- "noon", "midnight"
- "in the morning", "evening"

### Ranges
- "between March and April"
- "from Tuesday to Friday"
- "March 2nd to 5th"

Sources: [plugins/dates/tests/equals.test.js:9-199](), [plugins/dates/README.md:78-158]()

## API Reference

The plugin adds several key methods to compromise documents:

```mermaid
graph LR
    Doc["Document"] --> dates["doc.dates()"]
    Doc --> times["doc.times()"]
    Doc --> durations["doc.durations()"]
    
    dates --> get["get() - Simple results"]
    dates --> json["json() - Detailed results"]
    dates --> format["format() - Format dates"]
    dates --> isBefore["isBefore() - Filter"]
    dates --> isAfter["isAfter() - Filter"]
    dates --> isSame["isSame() - Filter"]
```

### .dates()

The primary method for extracting dates from text:

```javascript
// Basic usage
let doc = nlp('Meet me next Friday at 3pm')
let dates = doc.dates().get()
// [{ start: "2023-07-21T00:00:00.000Z", end: "2023-07-21T23:59:59.999Z" }]
```

With configuration options:

```javascript
doc.dates({
  timezone: 'America/New_York',  // IANA timezone
  today: '2020-02-20',           // Reference date
  punt: { weeks: 2 },            // Default duration
  dayStart: '8:00am',            // Start of workday
  dayEnd: '5:30pm',              // End of workday
  dmy: false                     // Date format parsing preference
})
```

#### Methods

- **get()**: Returns simplified array of date objects with start/end timestamps
- **json()**: Returns detailed date information including metadata
- **format(fmt)**: Formats extracted dates according to a specified format
- **isBefore(iso)**: Filters dates occurring before a given date
- **isAfter(iso)**: Filters dates occurring after a given date
- **isSame(unit, iso)**: Filters dates within a given year, month, or date

### .times()

Extracts and processes time expressions:

```javascript
let doc = nlp('The meeting is at 3:30pm')
let times = doc.times().json()
// Returns time information
```

### .durations()

Extracts and processes duration expressions:

```javascript
let doc = nlp('The trip takes 3 hours')
let durations = doc.durations().json()
// Returns duration information
```

Sources: [plugins/dates/src/api/dates.js:1-105](), [plugins/dates/README.md:187-205](), [plugins/dates/tests/times.test.js:1-123]()

## Implementation Details

### Tokenization

The tokenization process identifies different components of date expressions:

```mermaid
graph TD
    Text["Date Text"] --> Tokenize["tokenize()"]
    Tokenize --> Shift["parseShift() - '2 days before'"]
    Tokenize --> Time["parseTime() - '3:30pm'"]
    Tokenize --> Timezone["parseTimezone() - 'EST'"]
    Tokenize --> Counter["getCounter() - 'first week of'"]
    
    Shift --> ShiftObj["{ days: 2, direction: 'before' }"]
    Time --> TimeObj["{ hour: 15, minute: 30 }"]
    Timezone --> TzObj["{ name: 'America/New_York' }"]
    Counter --> CounterObj["{ unit: 'week', num: 0 }"]
    
    ShiftObj --> Parts["Tokenized Parts"]
    TimeObj --> Parts
    TzObj --> Parts
    CounterObj --> Parts
```

The tokenizer extracts components like:
- Time values (3pm, noon)
- Shifts (2 days ago, next week)
- Timezone information (EST, Pacific Time)
- Counters (first week of, 3rd day in)

Sources: [plugins/dates/src/api/parse/one/01-tokenize/03-time.js:1-109]()

### Date Range Parsing

The plugin has sophisticated capabilities for parsing date ranges:

```mermaid
graph TD
    RangeText["Range Text"] --> RangeParser["Date Range Parser"]
    RangeParser --> ExplicitRange["Explicit Range - 'March 2 to March 5'"]
    RangeParser --> MonthRange["Month Range - 'June to August'"]
    RangeParser --> BetweenRange["Between Range - 'between Monday and Friday'"]
    RangeParser --> DurationRange["Duration Range - 'in 2 to 4 weeks'"]
    
    ExplicitRange --> StartDate["Start Date"]
    ExplicitRange --> EndDate["End Date"]
    
    MonthRange --> StartMonth["Start Month"]
    MonthRange --> EndMonth["End Month"]
    
    BetweenRange --> StartPoint["Start Point"]
    BetweenRange --> EndPoint["End Point"]
    
    DurationRange --> MinDuration["Min Duration"]
    DurationRange --> MaxDuration["Max Duration"]
    
    StartDate --> Range["Date Range Result"]
    EndDate --> Range
    StartMonth --> Range
    EndMonth --> Range
    StartPoint --> Range
    EndPoint --> Range
    MinDuration --> Range
    MaxDuration --> Range
```

The date range parser handles a variety of range formats:
- Explicit ranges: "from March 2nd to March 5th"
- Month ranges: "between June and August"
- Day ranges: "Monday to Friday"
- Duration ranges: "in 2 to 4 weeks", "3-5 days ago"

Sources: [plugins/dates/src/api/parse/range/02-date-range.js:1-255](), [plugins/dates/tests/duration-range.test.js:1-60]()

## Special Considerations

### Date Format Ambiguity

For ambiguous date formats like "01/02/2020", the plugin can be configured to interpret as either MM/DD/YYYY (American) or DD/MM/YYYY (European) using the `dmy` option:

```javascript
// American format (default)
nlp('01/02/2020').dates().get() // January 2, 2020

// European format
nlp('01/02/2020').dates({ dmy: true }).get() // February 1, 2020
```

### Relative Date Interpretation

Relative date expressions like "next Monday" or "last week" are interpreted based on the context date (today by default):

- "next Monday" from a Tuesday refers to the following Monday, not tomorrow
- "last week" refers to the previous week, not the past 7 days
- "this Friday" on a Friday refers to today; on any other day, it refers to the upcoming Friday

### Day Start and End Times

The plugin allows configuration of working day boundaries:

```javascript
doc.dates({ 
  dayStart: '8:00am',
  dayEnd: '6:00pm' 
})
```

When a date without a time is mentioned, these boundaries define the start and end times for that date.

Sources: [plugins/dates/tests/day-start.test.js:1-48](), [plugins/dates/tests/dmy.test.js:1-27](), [plugins/dates/README.md:229-237]()

## Integration with Spacetime

The Dates Plugin uses the spacetime library for handling:

1. **Timezone calculations** - Converting between different timezones
2. **DST handling** - Adjusting for daylight saving time changes
3. **Date arithmetic** - Adding/subtracting time periods
4. **Calendar reckoning** - Determining days of week, month lengths, etc.

This integration allows the plugin to accurately process dates with timezone information and perform calculations across timezone boundaries.

Sources: [plugins/dates/package.json:37-43](), [plugins/dates/README.md:52-64]()

## Usage Examples

### Basic Date Extraction

```javascript
let doc = nlp('Meet me next Friday at 3pm')
let dates = doc.dates().get()
console.log(dates)
// [{ start: "2023-07-21T15:00:00.000Z", end: "2023-07-21T15:00:00.000Z" }]
```

### Working with Date Ranges

```javascript
let doc = nlp('The conference runs from June 3rd to June 5th')
let dates = doc.dates().get()
console.log(dates)
// [{ start: "2023-06-03T00:00:00.000Z", end: "2023-06-05T23:59:59.999Z" }]
```

### Formatting Dates

```javascript
let doc = nlp('Meet me on March 3rd')
doc.dates().format('MM/DD/YYYY')
console.log(doc.text())
// "Meet me on 03/03/2023"
```

### Filtering Dates

```javascript
let doc = nlp('I have meetings on Monday, Wednesday, and Friday')
let futureMeetings = doc.dates().isAfter('2023-07-20')
console.log(futureMeetings.text())
// "Friday"
```

Sources: [plugins/dates/README.md:210-225](), [plugins/dates/src/api/dates.js:71-95]()

## Conclusion

The Dates Plugin significantly extends compromise's capabilities by adding sophisticated date parsing and manipulation. It bridges the gap between natural language date expressions and structured date data, making it possible to extract, interpret, and process dates from unstructured text.

The plugin is actively maintained with regular updates addressing edge cases and improving parsing accuracy, as evidenced by the extensive test suite and version history.

Sources: [plugins/dates/changelog.md:1-92](), [plugins/dates/README.md:159-183]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-and-test.yml](.github/workflows/build-and-test.yml)
- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [builds/compromise.js](builds/compromise.js)
- [builds/one/compromise-one.cjs](builds/one/compromise-one.cjs)
- [builds/one/compromise-one.mjs](builds/one/compromise-one.mjs)
- [builds/three/compromise-three.cjs](builds/three/compromise-three.cjs)
- [builds/three/compromise-three.mjs](builds/three/compromise-three.mjs)
- [builds/two/compromise-two.cjs](builds/two/compromise-two.cjs)
- [builds/two/compromise-two.mjs](builds/two/compromise-two.mjs)
- [changelog.md](changelog.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [plugins/speech/README.md](plugins/speech/README.md)
- [plugins/speech/scratch.js](plugins/speech/scratch.js)
- [plugins/speech/src/api.js](plugins/speech/src/api.js)
- [plugins/speech/src/compute/syllables/index.js](plugins/speech/src/compute/syllables/index.js)
- [plugins/speech/src/plugin.js](plugins/speech/src/plugin.js)
- [plugins/speech/tests/soundsLike.test.js](plugins/speech/tests/soundsLike.test.js)
- [plugins/speech/tests/syllables.test.js](plugins/speech/tests/syllables.test.js)
- [plugins/wikipedia/README.md](plugins/wikipedia/README.md)
- [plugins/wikipedia/src/plugin.js](plugins/wikipedia/src/plugin.js)
- [scripts/pack.js](scripts/pack.js)
- [src/_version.js](src/_version.js)

</details>



This page provides a comprehensive guide for developers who want to build, test, or extend the compromise natural language processing library. It covers the development workflow, project structure, build processes, testing procedures, and plugin creation.

## Setting Up the Development Environment

To get started developing with compromise, you'll need to set up your local environment.

### Prerequisites

- Node.js (version 12.0.0 or higher)
- npm (comes with Node.js)
- Git

### Installation Steps

1. Clone the repository:
   ```bash
   git clone https://github.com/spencermountain/compromise.git
   cd compromise
   ```

2. Install dependencies:
   ```bash
   npm ci
   ```

3. Install plugin dependencies (optional):
   ```bash
   npm run plugins:ci
   ```

4. Build the project:
   ```bash
   npm run build
   ```

Sources: [package.json:28-35](), [.github/workflows/build-and-test.yml:28-41]()

## Project Structure

Compromise is organized into several progressive modules that increase in functionality and complexity. Understanding this structure is essential for development.

```mermaid
graph TD
    subgraph "Core Packages"
        one["compromise/one<br>(Tokenization)"]
        two["compromise/two<br>(POS Tagging)"]
        three["compromise/three<br>(Full Library)"]
        
        one --> two
        two --> three
    end
    
    subgraph "Build Outputs"
        esm["ESM Modules<br>(.mjs files)"]
        cjs["CommonJS<br>(.cjs files)"]
        umd["UMD/Browser<br>(compromise.js)"]
    end
    
    subgraph "Source Organization"
        src["src/"]
        srcOne["src/one.js"]
        srcTwo["src/two.js"]
        srcThree["src/three.js"]
        
        src --> srcOne
        src --> srcTwo
        src --> srcThree
    end
    
    subgraph "Plugin System"
        plugins["plugins/"]
        datesPlugin["compromise-dates"]
        numbersPlugin["compromise-numbers"]
        speechPlugin["compromise-speech"]
        
        plugins --> datesPlugin
        plugins --> numbersPlugin
        plugins --> speechPlugin
    end
    
    three --> esm & cjs & umd
    srcThree --> three
    srcTwo --> two
    srcOne --> one
```

The library is structured into three progressive modules:

- **compromise/one**: Basic tokenization functionality
- **compromise/two**: Parts-of-speech tagging functionality
- **compromise/three**: Full NLP capabilities (the default)

This modular approach allows users to import only what they need, but as a developer, you'll typically work with the full library.

Sources: [package.json:6-74](), [builds/one/compromise-one.mjs](), [builds/two/compromise-two.mjs](), [builds/three/compromise-three.mjs]()

## Building Compromise

The build system creates various distribution formats from the source code.

### Build Process

```mermaid
flowchart LR
    subgraph "Source"
        src["src/*.js"]
    end
    
    subgraph "Build Tools"
        rollup["Rollup"]
        terser["Terser"]
        plugins["Rollup Plugins"]
    end
    
    subgraph "Outputs"
        esm["ESM (.mjs)"]
        cjs["CommonJS (.cjs)"]
        umd["UMD (compromise.js)"]
    end
    
    src --> rollup
    rollup --> |"Node.js formats"| esm & cjs
    rollup --> |"Browser format"| terser
    terser --> umd
    plugins --> rollup
```

### Build Commands

- **Full Build**: Creates all outputs
  ```bash
  npm run build
  ```

- **Watch Mode**: Rebuilds on file changes
  ```bash
  npm run watch
  ```

- **Plugin Builds**: Builds all plugins
  ```bash
  npm run plugins:build
  ```

- **Data Packing**: Compresses lexicon and model data
  ```bash
  npm run pack
  ```

The build process involves compressing lexicons and models to minimize file size, making them suitable for browser use.

Sources: [package.json:84-104](), [scripts/pack.js:1-80]()

## Testing

Compromise has an extensive test suite to ensure reliability across its components.

### Running Tests

```mermaid
flowchart TD
    all["npm run test<br>(All Tests)"]
    
    subgraph "Component Tests"
        one["npm run test:one<br>(Tokenization)"]
        two["npm run test:two<br>(POS Tagging)"]
        three["npm run test:three<br>(Full Library)"]
    end
    
    subgraph "Special Tests"
        smoke["npm run test:smoke<br>(Basic Functionality)"]
        plugins["npm run test:plugins<br>(Plugin Tests)"]
        perf["npm run perf<br>(Performance)"]
    end
    
    all --> one & two & three
    all --> smoke & plugins
```

### Test Commands

- **All Tests**: `npm run test`
- **Component Tests**:
  - Tokenization: `npm run test:one`
  - POS Tagging: `npm run test:two`
  - Full Library: `npm run test:three`
- **Plugin Tests**: `npm run test:plugins`
- **Smoke Tests**: `npm run test:smoke`
- **Performance Tests**: `npm run perf`

### Code Coverage

To generate code coverage reports:

```bash
npm run coverage
```

This generates a coverage report and can send it to codecov.io if configured.

Sources: [package.json:89-101](), [.github/workflows/build-and-test.yml:43-54](), [.github/workflows/coverage.yml:1-30]()

## Creating Plugins

Plugins extend compromise with additional functionality. The codebase includes several plugins in the `/plugins` directory which serve as examples.

### Plugin Structure

```mermaid
graph TD
    subgraph "Plugin Structure"
        root["plugin-root/"]
        src["src/"]
        plugin["src/plugin.js"]
        api["src/api.js"]
        compute["src/compute/"]
        tests["tests/"]
        
        root --> src
        root --> tests
        src --> plugin
        src --> api
        src --> compute
    end
    
    subgraph "Integration Points"
        plgAPI["api() - Add Methods"]
        plgCompute["compute - Add Transformers"]
        plgModel["model - Add Data"]
        plgTags["tags - Add Tags"]
    end
    
    plugin --> plgAPI & plgCompute & plgModel & plgTags
```

### Basic Plugin Template

A typical plugin needs:

1. A main `plugin.js` file that exports the plugin object
2. API extensions (methods to add to compromise)
3. Optional compute functions
4. Optional data models

### Example Plugin

Here's a simplified example of a plugin structure based on the `speech` plugin:

```
speech-plugin/
├── src/
│   ├── plugin.js         # Main plugin definition
│   ├── api.js            # API methods
│   └── compute/          # Compute functions
│       ├── index.js
│       ├── syllables/    # Syllable counting
│       └── soundsLike/   # Pronunciation
├── tests/
│   ├── syllables.test.js
│   └── soundsLike.test.js
└── package.json
```

### Plugin Registration

Plugins are registered using the `nlp.plugin()` method:

```javascript
// In your application
import nlp from 'compromise'
import myPlugin from './my-plugin'

nlp.plugin(myPlugin)
```

Sources: [plugins/speech/src/plugin.js:1-7](), [plugins/speech/src/api.js:1-33](), [plugins/wikipedia/src/plugin.js:1-19]()

## Data Management

Compromise relies heavily on lexicons and models that need to be efficiently packaged for distribution.

### Data Compression

The library uses efficient data compression techniques to minimize bundle size:

```mermaid
flowchart LR
    subgraph "Input Data"
        lexicon["Lexicon JSON"]
        models["Transformation Models"]
    end
    
    subgraph "Compression Tools"
        efrt["efrt Packer"]
        suffixThumb["suffix-thumb"]
    end
    
    subgraph "Output"
        packedLex["Compressed Lexicon"]
        packedModels["Compressed Models"]
        builtFiles["Built JS Files"]
    end
    
    lexicon --> efrt --> packedLex --> builtFiles
    models --> suffixThumb --> packedModels --> builtFiles
```

The `pack.js` script handles this compression, using:
- `efrt` for efficient lexicon compression
- `suffix-thumb` for language model compression

This significantly reduces file size while maintaining lookup performance.

Sources: [scripts/pack.js:1-80](), [package.json:126-130]()

## Continuous Integration and Deployment

Compromise uses GitHub Actions for CI/CD.

### CI Pipeline

```mermaid
flowchart TD
    pr["Pull Request"]
    
    subgraph "Build & Test Workflow"
        checkout["Checkout Code"]
        install["Install Dependencies"]
        lint["Lint Code"]
        build["Build Project"]
        test["Run Tests"]
    end
    
    pr --> checkout --> install --> lint --> build --> test
```

### Release Process

```mermaid
flowchart TD
    release["GitHub Release"]
    
    subgraph "Release Workflow"
        checkout["Checkout Code"]
        install["Install Dependencies"]
        build["Build Project"]
        test["Run Tests"]
        publish["Publish to npm"]
    end
    
    release --> checkout --> install --> build --> test --> publish
```

When a new GitHub release is created, the workflow:
1. Builds the library
2. Runs tests to ensure quality
3. Publishes to npm with provenance

Sources: [.github/workflows/build-and-test.yml:1-55](), [.github/workflows/release.yml:1-62]()

## Version Management

Compromise follows semantic versioning:

- **Major**: Breaking API changes
- **Minor**: Behavior changes (tagging or grammar)
- **Patch**: Non-controversial bugfixes

The current version is stored in `src/_version.js` and reflected in `package.json`.

Sources: [src/_version.js:1](), [package.json:5](), [changelog.md:1-895]()

---

# Page: Building and Testing

# Building and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-and-test.yml](.github/workflows/build-and-test.yml)
- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [builds/compromise.js](builds/compromise.js)
- [builds/one/compromise-one.cjs](builds/one/compromise-one.cjs)
- [builds/one/compromise-one.mjs](builds/one/compromise-one.mjs)
- [builds/three/compromise-three.cjs](builds/three/compromise-three.cjs)
- [builds/three/compromise-three.mjs](builds/three/compromise-three.mjs)
- [builds/two/compromise-two.cjs](builds/two/compromise-two.cjs)
- [builds/two/compromise-two.mjs](builds/two/compromise-two.mjs)
- [changelog.md](changelog.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [plugins/speech/README.md](plugins/speech/README.md)
- [plugins/speech/scratch.js](plugins/speech/scratch.js)
- [plugins/speech/src/api.js](plugins/speech/src/api.js)
- [plugins/speech/src/compute/syllables/index.js](plugins/speech/src/compute/syllables/index.js)
- [plugins/speech/src/plugin.js](plugins/speech/src/plugin.js)
- [plugins/speech/tests/soundsLike.test.js](plugins/speech/tests/soundsLike.test.js)
- [plugins/speech/tests/syllables.test.js](plugins/speech/tests/syllables.test.js)
- [plugins/wikipedia/README.md](plugins/wikipedia/README.md)
- [plugins/wikipedia/src/plugin.js](plugins/wikipedia/src/plugin.js)
- [src/_version.js](src/_version.js)

</details>



This document explains how to build, test, and contribute to the `compromise` natural language processing library. It covers the development workflow, build system configuration, testing framework, and continuous integration setup.

For information about creating plugins to extend compromise's functionality, see [Creating Plugins](#6.2).

## Development Environment Setup

Before you can build and test compromise, you'll need to set up your development environment.

### Prerequisites

- Node.js (v12.0.0 or higher as specified in package.json)
- npm (comes with Node.js)
- Git (for version control)

### Getting the Code

Clone the repository:

```bash
git clone https://github.com/spencermountain/compromise.git
cd compromise
```

### Installing Dependencies

Install all required dependencies:

```bash
npm ci
```

This command will install the dependencies as specified in the package-lock.json file.

Sources: [package.json:76-79](), [package.json:81-83](), [package.json:126-130](), [package.json:131-143]()

## Project Structure

Compromise has a modular architecture with several key directories:

- `src/` - Source code
- `builds/` - Compiled builds in different formats
- `types/` - TypeScript type definitions
- `tests/` - Test files
- `plugins/` - Optional plugins that extend functionality

### Build Outputs

Compromise produces several build outputs for different environments:

| Build | Format | Purpose |
|-------|--------|---------|
| `compromise.js` | UMD | Browser usage via CDN or script tag |
| `compromise-three.cjs` | CommonJS | Node.js require() usage |
| `compromise-three.mjs` | ESM | Modern import usage |
| `compromise-two.cjs/mjs` | Both | Level 2 functionality only |
| `compromise-one.cjs/mjs` | Both | Basic tokenization only |

Sources: [package.json:6-9](), [package.json:12-74](), [package.json:106-114]()

## Building the Library

### Build Process Overview

The build system uses Rollup to bundle the JavaScript modules and create different output formats.

```mermaid
flowchart TD
    subgraph "Build Process"
        Source["Source Code (src/)"] --> Versioning["Version Update (npm run version)"]
        Versioning --> Rollup["Rollup Bundling (rollup -c)"]
        Rollup --> Bundle["Bundle Files (builds/)"]
        
        Bundle --> ESM["ESM Modules (.mjs)"]
        Bundle --> CJS["CommonJS (.cjs)"]
        Bundle --> UMD["UMD (compromise.js)"]
    end
    
    subgraph "Plugin Build"
        PluginSrc["Plugin Source"] --> PluginBuild["Plugin Build"]
        PluginBuild --> PluginOutput["Plugin Builds"]
    end
```

### Build Commands

The main build commands are defined in package.json:

| Command | Purpose |
|---------|---------|
| `npm run build` | Main build command - updates version and runs rollup |
| `npm run pack` | Package for distribution |
| `npm run version` | Updates version number in files |
| `npm run plugins:build` | Builds all plugins |

### Building the Project

To build the project, run:

```bash
npm run build
```

This command does the following:
1. Updates version information in source files
2. Runs rollup with the configuration in rollup.config.js
3. Generates output files in the builds/ directory

Sources: [package.json:84-89](), [package.json:98-104]()

## Testing the Library

Compromise uses a comprehensive testing approach with different test suites for each level of functionality.

### Testing Architecture

```mermaid
flowchart LR
    subgraph "Testing Framework"
        TestFiles["Test Files (.test.js)"] --> Tape["Tape Test Runner"]
        Tape --> TapDancer["tap-dancer (Reporter)"]
        TapDancer --> TestResults["Test Results"]
    end
    
    subgraph "Test Categories"
        One["Level One Tests"]
        Two["Level Two Tests"]
        Three["Level Three Tests"]
        Smoke["Smoke Tests"]
        Plugin["Plugin Tests"]
        
        TestCommand["npm run test"] --> Full["All Main Tests"]
        TestCommand --> One & Two & Three
        TestCommand --> Smoke
        TestCommand --> Plugin
    end
```

### Test Commands

| Command | Purpose |
|---------|---------|
| `npm run test` | Run all main tests |
| `npm run test:one` | Run tests for level one functionality |
| `npm run test:two` | Run tests for level two functionality |
| `npm run test:three` | Run tests for level three functionality |
| `npm run test:smoke` | Run basic smoke tests |
| `npm run test:plugins` | Run plugin tests |
| `npm run testb` | Run tests in production environment |
| `npm run stress` | Run stress tests |

### Running Tests

To run the full test suite:

```bash
npm test
```

To run specific test levels:

```bash
npm run test:one    # For tokenization tests
npm run test:two    # For POS tagging tests
npm run test:three  # For phrase analysis tests
```

To run a quick smoke test:

```bash
npm run test:smoke
```

Sources: [package.json:89-97](), [.github/workflows/build-and-test.yml:43-54]()

## Continuous Integration

Compromise uses GitHub Actions for continuous integration and deployment.

### CI/CD Workflow

```mermaid
flowchart TD
    PR["Pull Request"] --> BuildTest["Build and Test Workflow"]
    BuildTest --> Install["Install Dependencies"]
    Install --> Lint["Lint Code"]
    Lint --> Build["Build Project"]
    Build --> Test["Run Tests"]
    
    Release["Release Creation"] --> ReleaseWorkflow["Release Workflow"]
    ReleaseWorkflow --> ReleaseInstall["Install Dependencies"]
    ReleaseInstall --> ReleaseLint["Lint Code"]
    ReleaseLint --> ReleaseBuild["Build Project"]
    ReleaseBuild --> ReleaseTest["Run Tests"]
    ReleaseTest --> Publish["Publish to npm"]
    
    Publish --> Coverage["Code Coverage"]
    Coverage --> Codecov["Upload to Codecov"]
```

### GitHub Actions

The CI/CD pipeline consists of three main workflows:

1. **Build and Test** - Runs on pull requests
   - Runs on multiple Node.js versions (18.x, 22.x) and operating systems
   - Installs dependencies
   - Performs static code checks (linting)
   - Builds the project
   - Runs all test suites

2. **Release** - Runs when a release is created
   - Similar to Build and Test but only on one Node.js version
   - Publishes the package to npm with provenance

3. **Coverage** - Generates code coverage reports
   - Runs on release creation
   - Generates coverage data
   - Uploads to Codecov

Sources: [.github/workflows/build-and-test.yml:1-55](), [.github/workflows/release.yml:1-62](), [.github/workflows/coverage.yml:1-30]()

## Performance Testing

Compromise includes performance testing utilities to ensure the library maintains its speed and efficiency.

### Performance Commands

| Command | Purpose |
|---------|---------|
| `npm run perf` | Run performance tests |
| `npm run flame` | Generate flame graphs for performance analysis |

Performance tests help identify potential bottlenecks and ensure that changes don't negatively impact performance.

Sources: [package.json:100-101]()

## Version Management

Compromise follows semantic versioning (semver) with a clearly defined versioning strategy.

### Version Types

As explained in the changelog:

- **Major** - Breaking API changes that can cause runtime errors
- **Minor** - Behavior changes like tagging or grammar updates
- **Patch** - Non-controversial bugfixes

### Version Update Process

When preparing a release:

1. Update the version number in package.json
2. Run `npm run version` to propagate the version to source files
3. Document changes in changelog.md
4. Create a release (which triggers the release workflow)

Sources: [changelog.md:1-8](), [package.json:88]()

## Contributing Guidelines

When contributing to compromise, follow these guidelines:

1. Fork the repository and create a feature branch
2. Make your changes following the code style (as enforced by ESLint)
3. Write tests for your changes
4. Ensure all tests pass with `npm test`
5. Submit a pull request

### Code Style

The project uses ESLint for code style enforcement. Before submitting a PR, run:

```bash
npm run lint
```

The project's Prettier configuration in package.json specifies:
- No trailing commas
- 2 space indentation
- No semicolons
- Single quotes
- 120 character line limit

Sources: [package.json:102](), [package.json:118-125](), [package.json:144-149]()

## Debugging

Compromise provides several utilities for debugging:

| Command | Purpose |
|---------|---------|
| `npm run debug` | Run the debug script |
| `npm run match` | Test pattern matching |
| `nlp.verbose(true)` | Enable verbose logging |

The verbose mode can be enabled in code to debug specific aspects:

```javascript
nlp.verbose('tagger')  // For POS tagging debugging
nlp.verbose('match')   // For pattern matching debugging
nlp.verbose('chunks')  // For chunker debugging
```

Sources: [package.json:97-99]()

## Working with Plugins

Compromise has a plugin system that allows extending its functionality. When working with the main repository, you can:

1. Install plugin dependencies:
   ```bash
   npm run plugins:ci
   ```

2. Build all plugins:
   ```bash
   npm run plugins:build
   ```

3. Test plugins:
   ```bash
   npm run test:plugins
   ```

Sources: [package.json:103-104](), [.github/workflows/build-and-test.yml:29-32](), [package.json:95]()

## Troubleshooting Common Issues

### Module Resolution Problems

If you encounter module resolution issues, check:
- Node.js version (should be ≥12.0.0)
- Package.json configuration for proper export paths
- Correct import syntax based on your environment (ESM vs CommonJS)

### Test Failures

If tests are failing:
- Run `npm run test:smoke` to verify basic functionality
- Check for environment-specific issues with `npm run testb`
- Run specific test suites to isolate the problem

### Build Issues

For build problems:
- Ensure all dependencies are installed with `npm ci`
- Check for linting errors with `npm run lint`
- Verify your Node.js version meets requirements

Sources: [package.json:81-83](), [package.json:94]()

---

# Page: Creating Plugins

# Creating Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-and-test.yml](.github/workflows/build-and-test.yml)
- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [plugins/dates/README.md](plugins/dates/README.md)
- [plugins/dates/builds/compromise-dates.cjs](plugins/dates/builds/compromise-dates.cjs)
- [plugins/dates/builds/compromise-dates.min.js](plugins/dates/builds/compromise-dates.min.js)
- [plugins/dates/builds/compromise-dates.mjs](plugins/dates/builds/compromise-dates.mjs)
- [plugins/dates/changelog.md](plugins/dates/changelog.md)
- [plugins/dates/index.d.ts](plugins/dates/index.d.ts)
- [plugins/dates/package-lock.json](plugins/dates/package-lock.json)
- [plugins/dates/package.json](plugins/dates/package.json)
- [plugins/dates/scripts/version.js](plugins/dates/scripts/version.js)
- [plugins/dates/src/_version.js](plugins/dates/src/_version.js)
- [plugins/dates/src/api/dates.js](plugins/dates/src/api/dates.js)
- [plugins/dates/src/api/durations/index.js](plugins/dates/src/api/durations/index.js)
- [plugins/dates/src/api/durations/parse.js](plugins/dates/src/api/durations/parse.js)
- [plugins/dates/src/api/index.js](plugins/dates/src/api/index.js)
- [plugins/dates/src/api/normalize.js](plugins/dates/src/api/normalize.js)
- [plugins/dates/src/api/parse/one/units/Unit.js](plugins/dates/src/api/parse/one/units/Unit.js)
- [plugins/dates/src/api/parse/range/intervals/index.js](plugins/dates/src/api/parse/range/intervals/index.js)
- [plugins/dates/src/api/times.js](plugins/dates/src/api/times.js)
- [plugins/dates/src/model/tags.js](plugins/dates/src/model/tags.js)
- [plugins/dates/src/model/words/dates.js](plugins/dates/src/model/words/dates.js)
- [plugins/dates/src/model/words/durations.js](plugins/dates/src/model/words/durations.js)
- [plugins/dates/src/model/words/holidays.js](plugins/dates/src/model/words/holidays.js)
- [plugins/dates/src/model/words/index.js](plugins/dates/src/model/words/index.js)
- [plugins/dates/src/model/words/times.js](plugins/dates/src/model/words/times.js)
- [plugins/dates/tests/dmy.test.js](plugins/dates/tests/dmy.test.js)
- [plugins/dates/tests/durations.test.js](plugins/dates/tests/durations.test.js)
- [plugins/dates/tests/tagger/ambiguous.test.js](plugins/dates/tests/tagger/ambiguous.test.js)
- [plugins/dates/tests/tagger/date-chunk.test.js](plugins/dates/tests/tagger/date-chunk.test.js)
- [plugins/dates/tests/timezone.test.js](plugins/dates/tests/timezone.test.js)
- [plugins/speech/README.md](plugins/speech/README.md)
- [plugins/speech/scratch.js](plugins/speech/scratch.js)
- [plugins/speech/src/api.js](plugins/speech/src/api.js)
- [plugins/speech/src/compute/syllables/index.js](plugins/speech/src/compute/syllables/index.js)
- [plugins/speech/src/plugin.js](plugins/speech/src/plugin.js)
- [plugins/speech/tests/soundsLike.test.js](plugins/speech/tests/soundsLike.test.js)
- [plugins/speech/tests/syllables.test.js](plugins/speech/tests/syllables.test.js)
- [plugins/wikipedia/README.md](plugins/wikipedia/README.md)
- [plugins/wikipedia/src/plugin.js](plugins/wikipedia/src/plugin.js)

</details>



This page provides a detailed guide for developers looking to extend compromise's natural language processing capabilities through custom plugins. Plugins allow you to add new functionality, methods, data, and processing abilities without modifying the core library. They are the primary extension mechanism in compromise.

## Plugin Architecture Overview

A compromise plugin is a JavaScript module that follows a specific structure to interact with the core library. The plugin system uses a clean, standardized interface allowing developers to extend functionality in predictable ways.

```mermaid
flowchart TD
    subgraph "Compromise Core"
        nlp[["nlp() Function"]]
        View["View Class"]
        World["World Model"]
        Pipeline["Processing Pipeline"]
    end
    
    subgraph "Plugin Components"
        api["api() Function"]
        mutate["mutate() Function"]
        compute["compute Functions"]
        data["Data/Lexicon"]
    end
    
    nlp --> Plugin["plugin() Method"]
    Plugin --> api
    Plugin --> mutate
    Plugin --> compute
    
    api -->|"Extends"| View
    mutate -->|"Modifies"| World
    compute -->|"Enhances"| Pipeline
    data -->|"Augments"| World
```

Sources: [plugins/dates/src/api/index.js](), [plugins/wikipedia/src/plugin.js](), [plugins/speech/src/plugin.js]()

## Plugin Interface

A compromise plugin is an object with one or more of these properties:

```mermaid
classDiagram
    class Plugin {
        api(View) void
        mutate(World, nlp) void
        compute Object~functions~
        tags Object~tagDefinitions~
        words Object~lexiconAdditions~
        hooks Object~pipelineHooks~
    }
    
    class View {
        docs Array~Terms~
        world World
        match(pattern) View
        found Boolean
        text() String
    }
    
    class World {
        model Object
        tags Object
        cache Object
        methods Object
    }
    
    Plugin --> View: extends
    Plugin --> World: modifies
```

Sources: [plugins/dates/src/api/dates.js](), [plugins/dates/src/api/times.js](), [plugins/wikipedia/src/plugin.js]()

### Key Interface Components

1. **api** - A function that receives the View class and extends its prototype with new methods
2. **mutate** - A function that receives the world model and the nlp function, allowing modifications
3. **compute** - An object of functions that add computational capabilities to terms
4. **tags** - An object defining new part-of-speech tags and their relationships
5. **words** - An object of words to add to the lexicon with their tags

## Creating a Basic Plugin

Let's walk through creating a simple plugin:

### Minimum Viable Plugin

The simplest plugin only needs an `api` function that adds a new method to the View prototype:

```javascript
// myPlugin.js
const myPlugin = {
  api: function(View) {
    View.prototype.doSomething = function() {
      // Operate on 'this' (a View instance)
      return this
    }
  }
}

export default myPlugin
```

### Using the Plugin

The plugin is loaded using the `nlp.plugin()` method:

```javascript
import nlp from 'compromise'
import myPlugin from './myPlugin.js'

// Extend nlp with your plugin
nlp.plugin(myPlugin)

// Now you can use your custom method
const doc = nlp('some text')
doc.doSomething()
```

Sources: [plugins/dates/src/api/dates.js](), [plugins/speech/src/api.js]()

## Plugin Components in Detail

Let's explore each component of the plugin interface in more detail.

### The API Function

The API function is where you extend the View prototype with new methods. This is the most common way to add functionality:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Plugin as Plugin
    participant View as View Class
    participant Doc as Document Instance

    Dev->>Plugin: Create plugin with api function
    Plugin->>View: Extend View.prototype
    Dev->>Doc: Call new method
    Doc->>View: Method implemented on prototype
    View->>Doc: Return result
```

Example from dates plugin:

```javascript
View.prototype.dates = function(opts) {
  let m = find(this)
  return new Dates(this.document, m.pointer, null, opts)
}
```

This adds a `.dates()` method to all View instances.

Sources: [plugins/dates/src/api/dates.js:98-101](), [plugins/speech/src/api.js:2-32]()

### Custom View Classes

For more complex plugins, you can create a custom View subclass with specialized methods:

```javascript
class Dates extends View {
  constructor(document, pointer, groups, opts = {}) {
    super(document, pointer, groups)
    this.viewType = 'Dates'
    this.opts = Object.assign({}, opts)
  }
  
  get(n) {
    // Implementation
  }
  
  format(fmt) {
    // Implementation
  }
}
```

Sources: [plugins/dates/src/api/dates.js:15-96](), [plugins/dates/src/api/times.js:26-73]()

### The Mutate Function

The `mutate` function lets you modify the world model, which contains shared data like lexicons and tagsets:

```javascript
mutate: (world, nlp) => {
  // Add data to the world model
  let list = Object.keys(unpack(model))
  world.model.myCustomData = nlp.buildTrie(list)
}
```

This is useful for adding large datasets that methods can reference later.

Sources: [plugins/wikipedia/src/plugin.js:10-15]()

### Compute Functions

Compute functions add new term-level processing capabilities:

```javascript
const syllables = function(view) {
  view.docs.forEach(terms => {
    terms.forEach(term => {
      term.syllables = getSyllables(term.normal || term.text)
    })
  })
}

export default {
  api: apiFunction,
  compute: { syllables }
}
```

These get called when `.compute('syllables')` is invoked on a document.

Sources: [plugins/speech/src/compute/syllables/index.js](), [plugins/speech/src/plugin.js]()

### Tags and Lexicon

Adding new tags and words:

```javascript
const tags = {
  Season: {
    is: 'Date',
  },
  Holiday: {
    is: 'Date',
    also: 'Noun',
  }
}

const words = {
  'summer': 'Season',
  'winter': 'Season',
  'christmas': 'Holiday'
}

export default {
  tags,
  words
}
```

Sources: [plugins/dates/src/model/tags.js](), [plugins/dates/src/model/words/index.js]()

## Building and Packaging Plugins

### Project Structure

A typical plugin project structure:

```
plugin-name/
├── package.json
├── src/
│   ├── plugin.js       # Main entry point
│   ├── api/            # API extensions
│   ├── compute/        # Compute functions
│   └── model/          # Data & tags
├── builds/             # Compiled outputs
└── tests/              # Test files
```

### Package Configuration

Essential package.json settings for a compromise plugin:

```json
{
  "name": "compromise-myplugin",
  "description": "plugin for nlp-compromise",
  "main": "./src/plugin.js",
  "unpkg": "./builds/compromise-myplugin.min.js",
  "module": "./builds/compromise-myplugin.mjs",
  "type": "module",
  "exports": {
    ".": {
      "import": "./src/plugin.js",
      "require": "./builds/compromise-myplugin.cjs",
      "types": "./index.d.ts"
    }
  },
  "peerDependencies": {
    "compromise": ">=14.2.0"
  }
}
```

Sources: [plugins/dates/package.json:1-44]()

### Build Process

Most plugins use a build process with:
- Bundling (Rollup or similar)
- Multiple output formats (ESM, CJS, UMD)
- Minification for browser use

```mermaid
flowchart LR
    src["Source Files (.js)"] --> rollup["Rollup"]
    rollup --> esm["ESM Module (.mjs)"]
    rollup --> cjs["CommonJS (.cjs)"]
    rollup --> umd["UMD (.min.js)"]
    
    esm --> npm["npm Package"]
    cjs --> npm
    umd --> npm
    umd --> cdn["CDN Distribution"]
```

Sources: [.github/workflows/build-and-test.yml:38-42](), [plugins/dates/package.json:24-30]()

## Working with Data in Plugins

Plugins often need to include data, such as lexicons or models. There are several approaches:

### Small Data Sets

Include data directly in the source:

```javascript
const holidays = [
  'christmas',
  'easter',
  'thanksgiving',
  // ...
]

export default holidays
```

Sources: [plugins/dates/src/model/words/holidays.js](), [plugins/dates/src/model/words/times.js]()

### Large Data Sets

For larger datasets, consider:
1. Using compressed formats (like EFRT tries)
2. Splitting data into separate imports
3. Loading data dynamically when needed

```javascript
import { unpack } from 'efrt'
import model from './_model.js'

// Unpack the compressed data
let list = Object.keys(unpack(model))
world.model.dataTree = nlp.buildTrie(list)
```

Sources: [plugins/wikipedia/src/plugin.js:10-15]()

## Testing Plugins

Comprehensive testing ensures your plugin works correctly:

```javascript
// Example test for a dates plugin
import test from 'tape'
import nlp from './lib.js'

test('date parsing', function(t) {
  let doc = nlp('next Friday')
  let dates = doc.dates().get()
  t.equal(dates.length, 1, 'found one date')
  t.ok(dates[0].start, 'has start date')
  t.end()
})
```

The compromise project uses a standard test workflow:

```mermaid
flowchart TD
    code["Plugin Code"] --> lint["ESLint"]
    lint --> build["Build"]
    build --> test["Tests"]
    test --> pass["Pass/Fail"]
    
    subgraph "Tests"
        unit["Unit Tests"]
        integration["Integration Tests"]
        smoke["Smoke Tests"]
    end
```

Sources: [.github/workflows/build-and-test.yml:43-54](), [plugins/dates/tests/durations.test.js]()

## Publishing Your Plugin

Once built and tested, you can publish your plugin to npm:

1. Ensure your package.json is properly configured
2. Build all distribution formats
3. Run all tests
4. Publish to npm with `npm publish`

```mermaid
flowchart LR
    dev["Development"] --> build["Build"]
    build --> test["Test"]
    test --> version["Version Bump"]
    version --> publish["Publish to npm"]
    publish --> docs["Update Documentation"]
```

Sources: [.github/workflows/release.yml:30-61]()

## Real-World Examples

### Dates Plugin

A comprehensive plugin that adds date parsing, formatting, and manipulation:

```mermaid
flowchart TD
    nlp["nlp('next Friday')"] --> dates[".dates()"]
    dates --> get[".get()"]
    dates --> format[".format()"]
    dates --> json[".json()"]
    
    get --> result["[{
      start: '2023-10-20T00:00:00',
      end: '2023-10-20T23:59:59'
    }]"]
```

Sources: [plugins/dates/src/api/dates.js:15-96]()

### Speech Plugin

A plugin that adds syllable counting and phonetic analysis:

```mermaid
flowchart TD
    nlp["nlp('compromise')"] --> compute[".compute('syllables')"]
    compute --> syllables[".syllables()"]
    syllables --> result["[['com', 'pro', 'mise']]"]
    
    nlp --> soundsLike[".soundsLike()"]
    soundsLike --> phonetic["[['kompromis']]"]
```

Sources: [plugins/speech/src/api.js:2-32](), [plugins/speech/src/compute/syllables/index.js]()

## Best Practices

1. **Keep the core functionality separate** from the plugin interface
2. **Follow the existing patterns** for consistency with other plugins
3. **Minimize dependencies** to keep plugin size small
4. **Create TypeScript definitions** for better IDE support
5. **Document your API** thoroughly with examples
6. **Test edge cases** to ensure robust functionality

## Common Pitfalls

1. **Modifying core behavior** - Focus on extension, not modification
2. **Poor performance** - Watch for loops and algorithms that may be slow on large texts
3. **Large data dependencies** - Consider data compression or lazy loading
4. **Not handling all document states** - Ensure your plugin works with empty or null results

## Conclusion

Creating plugins is the primary way to extend compromise with custom functionality. By following the patterns established in existing plugins like dates, speech, and wikipedia, you can create powerful, reusable NLP components that integrate seamlessly with the compromise ecosystem.

Sources: [plugins/dates/package.json](), [plugins/wikipedia/src/plugin.js](), [plugins/speech/src/plugin.js]()