<!-- source: DeepWiki mcp.deepwiki.com · repo spencermountain/compromise · page 2 Core Architecture · fetched 2026-11-19 -->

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

