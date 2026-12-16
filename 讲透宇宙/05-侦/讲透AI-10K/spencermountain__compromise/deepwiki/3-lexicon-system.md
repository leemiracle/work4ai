<!-- source: DeepWiki mcp.deepwiki.com · repo spencermountain/compromise · page 3 Lexicon System · fetched 2026-11-19 -->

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

