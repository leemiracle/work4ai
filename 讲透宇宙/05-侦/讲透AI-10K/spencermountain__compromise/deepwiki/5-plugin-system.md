<!-- source: DeepWiki mcp.deepwiki.com · repo spencermountain/compromise · page 5 Plugin System · fetched 2026-11-19 -->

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

