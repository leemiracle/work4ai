<!-- source: DeepWiki mcp.deepwiki.com · repo spencermountain/compromise · page 1 Overview · fetched 2026-11-19 -->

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

