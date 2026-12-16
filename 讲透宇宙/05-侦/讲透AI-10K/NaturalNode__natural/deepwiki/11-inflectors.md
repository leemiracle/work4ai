<!-- source: DeepWiki mcp.deepwiki.com · repo NaturalNode/natural · page 11 Inflectors · fetched 2026-11-19 -->

# Inflectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/natural/inflectors/fr/count_inflector.js](lib/natural/inflectors/fr/count_inflector.js)
- [lib/natural/inflectors/fr/noun_inflector.js](lib/natural/inflectors/fr/noun_inflector.js)
- [lib/natural/inflectors/ja/noun_inflector.js](lib/natural/inflectors/ja/noun_inflector.js)
- [lib/natural/inflectors/noun_inflector.js](lib/natural/inflectors/noun_inflector.js)
- [lib/natural/inflectors/present_verb_inflector.js](lib/natural/inflectors/present_verb_inflector.js)
- [lib/natural/inflectors/singular_plural_inflector.js](lib/natural/inflectors/singular_plural_inflector.js)

</details>



Inflectors in the natural.js library are modules that handle word form transformations, particularly for converting between singular and plural forms of nouns and verbs across multiple languages. The inflection system provides a programmatic way to transform words according to grammatical rules.

## Architecture Overview

The inflection system in natural.js is based on a hierarchical class structure with a common base class that specialized language and word-type-specific inflectors extend.

```mermaid
classDiagram
    class SingularPluralInflector {
        +addSingular(pattern, replacement)
        +addPlural(pattern, replacement)
        +ize(token, formSet, customForms)
        +pluralize(token)
        +singularize(token)
        +addIrregular(singular, plural)
    }
    
    class NounInflector {
        -ambiguous[]
        -customPluralForms[]
        -customSingularForms[]
        -singularForms
        -pluralForms
        +pluralize(token)
        +singularize(token)
    }
    
    class VerbInflector {
        -ambiguous[]
        -customPluralForms[]
        -customSingularForms[]
        -singularForms
        -pluralForms
        +pluralize(token)
        +singularize(token)
    }
    
    class FrenchNounInflector {
        -ambiguous[]
        -customPluralForms[]
        -customSingularForms[]
        -singularForms
        -pluralForms
        +pluralize(token)
        +singularize(token)
    }
    
    class JapaneseNounInflector {
        -ambiguous[]
        -customPluralForms[]
        -customSingularForms[]
        -singularForms
        -pluralForms
        +pluralize(token)
        +singularize(token)
    }
    
    SingularPluralInflector <|-- NounInflector
    SingularPluralInflector <|-- VerbInflector
    SingularPluralInflector <|-- FrenchNounInflector
    SingularPluralInflector <|-- JapaneseNounInflector
```

Sources: [lib/natural/inflectors/singular_plural_inflector.js:22-108](), [lib/natural/inflectors/noun_inflector.js:23-153](), [lib/natural/inflectors/present_verb_inflector.js:23-61](), [lib/natural/inflectors/fr/noun_inflector.js:22-216](), [lib/natural/inflectors/ja/noun_inflector.js:22-113]()

## Base Inflector: SingularPluralInflector

The `SingularPluralInflector` class serves as the foundation for all inflection operations. It provides:

- Methods for adding custom singular and plural transformations
- Case preservation functionality (maintaining uppercase, lowercase, or capitalized words)
- The core inflection algorithm (`ize` method)

### Inflection Process

```mermaid
flowchart TD
    Word["Input Word"] --> CheckCustom["Check Custom Forms"]
    CheckCustom -->|"Match"| Transform1["Apply Transformation"]
    CheckCustom -->|"No Match"| CheckAmbiguous["Check Ambiguous List"]
    CheckAmbiguous -->|"Match"| ReturnSame["Return Same Word"]
    CheckAmbiguous -->|"No Match"| CheckIrregular["Check Irregular Forms"]
    CheckIrregular -->|"Match"| Transform2["Apply Transformation"]
    CheckIrregular -->|"No Match"| ApplyRegExps["Apply Regular Expressions"]
    ApplyRegExps -->|"Match"| Transform3["Apply Transformation"]
    ApplyRegExps -->|"No Match"| ReturnOriginal["Return Original Word"]
    Transform1 --> RestoreCase["Restore Original Case"]
    Transform2 --> RestoreCase
    Transform3 --> RestoreCase
    ReturnSame --> ReturnWord["Return Final Word"]
    ReturnOriginal --> ReturnWord
    RestoreCase --> ReturnWord
```

Sources: [lib/natural/inflectors/singular_plural_inflector.js:44-48]()

The inflection process follows these steps:
1. Check if the word matches any custom forms defined by the user
2. Check if the word is in the list of ambiguous words that don't change form
3. Check if the word is in the list of irregular forms with special transformations
4. Apply regular expression patterns to identify and transform the word
5. If no patterns match, return the original word

## English Inflectors

### NounInflector

The `NounInflector` class handles English noun inflection, converting between singular and plural forms.

#### Key Features

- Lists of ambiguous nouns that have the same form in singular and plural (e.g., "fish", "sheep")
- Irregular noun mappings (e.g., "child" → "children", "foot" → "feet")
- Regular expression patterns for common pluralization rules

#### Regular Pluralization Rules

```
1. Words ending in vowel + 'y': Add 's' (e.g., "day" → "days")
2. Words ending in consonant + 'y': Change 'y' to 'ies' (e.g., "city" → "cities")
3. Words ending in 'ife': Change to 'ives' (e.g., "life" → "lives")
4. Latin/Greek special cases (e.g., "formula" → "formulae", "radius" → "radii")
5. Words ending in 's', 'x', 'z', 'ch', 'sh': Add 'es' (e.g., "box" → "boxes")
6. Most other words: Add 's'
```

Sources: [lib/natural/inflectors/noun_inflector.js:63-74](), [lib/natural/inflectors/noun_inflector.js:124-143]()

### PresentVerbInflector

The `VerbInflector` class handles English verb inflection for present tense forms.

#### Key Features

- Irregular verb mappings (e.g., "am" → "are", "is" → "are")
- Rules for converting between singular and plural verb forms

Sources: [lib/natural/inflectors/present_verb_inflector.js:40-43](), [lib/natural/inflectors/present_verb_inflector.js:45-59]()

## Language-Specific Inflectors

### French Inflectors

French has unique rules for noun pluralization that differ from English.

#### French NounInflector

Key features include:
- Extensive list of invariant words
- Words ending in 'al' typically change to 'aux' (e.g., "cheval" → "chevaux")
- Words ending in 'au', 'eau', 'eu' typically add 'x' (e.g., "château" → "châteaux")

```
Pluralization rules:
1. Words ending in "al" → "als" with specific exceptions
2. Words ending in "ail" → "aux" with specific exceptions
3. Words ending in "au", "eau", "eu", "œu" → add "x"
4. Most other words → add "s"
```

Sources: [lib/natural/inflectors/fr/noun_inflector.js:175-183](), [lib/natural/inflectors/fr/noun_inflector.js:186-194]()

#### French CountInflector

The `CountInflectorFr` class handles French ordinal numbers:
- 1 → "1er" (first)
- Other numbers → add "e" (e.g., 2 → "2e")

Sources: [lib/natural/inflectors/fr/count_inflector.js:46-60]()

### Japanese NounInflector

Japanese generally doesn't distinguish between singular and plural forms in the same way as Western languages. The Japanese noun inflector handles specific suffixes that indicate plurality:

- Words with suffixes like 'たち', '達', '等'
- Contains exceptions for words where these suffixes are part of the base word

Sources: [lib/natural/inflectors/ja/noun_inflector.js:85-101]()

## Using Inflectors

### Basic Usage

To use the inflectors in your application:

```javascript
// English nouns
const NounInflector = require('natural').NounInflector;
const inflector = new NounInflector();

console.log(inflector.pluralize('radius'));  // 'radii'
console.log(inflector.singularize('people')); // 'person'

// Verb inflection
const VerbInflector = require('natural').PresentVerbInflector;
const verbInflector = new VerbInflector();

console.log(verbInflector.pluralize('runs'));  // 'run'
console.log(verbInflector.singularize('run')); // 'runs'
```

### Adding Custom Rules

You can extend inflector functionality by adding your own rules:

```javascript
// Add a custom plural rule
inflector.addPlural(/(quiz)$/i, '$1zes');

// Add a custom singular rule
inflector.addSingular(/(quiz)zes$/i, '$1');

// Add an irregular form
inflector.addIrregular('octopus', 'octopi');
```

## Implementation Details

### FormSet

The `FormSet` class is used to organize transformation rules. Each inflector contains two `FormSet` instances:
- One for singular → plural transformations
- One for plural → singular transformations

Each `FormSet` contains:
- `regularForms`: An array of regex patterns and replacements
- `irregularForms`: An object mapping irregular words directly

### Rule Application Order

The order of rule application is crucial for correct inflection:
1. Custom forms (user-defined rules)
2. Ambiguous forms (words that don't change)
3. Irregular forms (explicit mappings)
4. Regular expressions (pattern-based rules)

### Case Preservation

All inflectors preserve the case of the original word:
- Uppercase words remain uppercase
- Capitalized words remain capitalized
- Lowercase words remain lowercase

This is implemented in the `restoreCase` method of the base inflector class.

Sources: [lib/natural/inflectors/singular_plural_inflector.js:65-75]()

---

