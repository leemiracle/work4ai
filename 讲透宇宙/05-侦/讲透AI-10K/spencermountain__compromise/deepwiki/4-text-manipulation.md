<!-- source: DeepWiki mcp.deepwiki.com · repo spencermountain/compromise · page 4 Text Manipulation · fetched 2026-11-19 -->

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

