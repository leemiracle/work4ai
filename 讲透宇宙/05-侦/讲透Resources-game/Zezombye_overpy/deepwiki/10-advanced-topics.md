<!-- source: DeepWiki mcp.deepwiki.com · repo Zezombye/overpy · page 10 Advanced Topics · fetched 2026-11-16 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo.html](demo.html)
- [generate-the-other-languages-doc.js](generate-the-other-languages-doc.js)
- [out/overpy_standalone.js](out/overpy_standalone.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/compiler/astParser.ts](src/compiler/astParser.ts)
- [src/compiler/astToWorkshop.ts](src/compiler/astToWorkshop.ts)
- [src/compiler/compiler.ts](src/compiler/compiler.ts)
- [src/compiler/parser.ts](src/compiler/parser.ts)
- [src/compiler/tokenizer.ts](src/compiler/tokenizer.ts)
- [src/data/opy/functions.ts](src/data/opy/functions.ts)
- [src/data/opy/preprocessing.ts](src/data/opy/preprocessing.ts)
- [src/globalVars.ts](src/globalVars.ts)
- [src/utils/ast.ts](src/utils/ast.ts)
- [src/utils/file.ts](src/utils/file.ts)

</details>



This page covers advanced techniques and optimization strategies for developing complex Overwatch Workshop modes with OverPy. These topics assume a working knowledge of OverPy's basic syntax and functionality. For information about basic usage, see [Quick Start](#1.2). For debugging specific issues, see [Debugging](#10.1).

## Code Organization for Large Projects

As your OverPy projects grow more complex, proper code organization becomes essential for maintainability and collaborative development.

### Main File and Module System

OverPy supports a main file and module system to help organize larger codebases:

```mermaid
flowchart TD
    Main["Main File (entry point)"] --> Module1["Module 1 (.opy file)"]
    Main --> Module2["Module 2 (.opy file)"]
    Module1 --> Submodule1["Submodule 1.1 (.opy file)"]
    Module2 --> Submodule2["Submodule 2.1 (.opy file)"]
```

To declare a file as a module and specify the main file:

```
#!mainFile "path/to/main.opy"
```

This directive must be placed at the very beginning of the module file. The main file will be used as the entry point for compilation.

Sources: [src/compiler/tokenizer.ts:171-174](), [src/compiler/compiler.ts:82-91]()

### Managing Imports

To include other files in your project:

```
#!include "path/to/file.opy"
```

OverPy prevents circular imports automatically:

```mermaid
flowchart LR
    subgraph "Import Flow"
        direction LR
        file1["File A"] -->|"#!include B"| file2["File B"]
        file2 -->|"#!include C"| file3["File C"]
        file3 -.->|"#!include A (prevented)"| file1
    end
    
    check["Import Tracking"]
```

Sources: [src/utils/file.ts:72-89](), [src/compiler/tokenizer.ts:471-481]()

## Optimization Techniques

The Overwatch Workshop has strict element count limits (32,768 elements). Complex modes can easily approach this limit, making optimization crucial.

### Element Count Management

Element usage is tracked during compilation and warnings are provided when approaching limits:

```mermaid
flowchart TD
    source["OverPy Source Code"] --> parser["Parser"]
    parser --> astParser["AST Parser"]
    astParser --> astToWs["AST to Workshop"]
    astToWs --> elementCounter["Element Counter"]
    elementCounter --> output["Workshop Code + Element Count"]
    
    limitTracker["Current Element Count (nbElements)"] <--> astToWs
    extensions["Extension Points"] --> elementCounter
```

Sources: [src/compiler/compiler.ts:364-379](), [src/globalVars.ts:45-47]()

### Size Optimization Directives

OverPy provides several directives to reduce element count:

1. Enable size optimization:
   ```
   #!optimizeForSize
   ```

2. Replace constants with game values that are always a specific value:
   ```
   #!replace0ByCapturePercentage
   #!replace1ByMatchRound
   #!replaceTeam1ByControlScoringTeam
   ```

These replacements reduce element count by reusing values that are already calculated by the game engine.

Sources: [src/compiler/tokenizer.ts:176-188](), [src/data/opy/preprocessing.ts:58-124]() 

### Function and Action Optimizations

OverPy automatically performs several optimizations:

1. **Dead code elimination**: If conditions always evaluate to false, the body is removed
2. **Constant folding**: Mathematical expressions with constant values are computed at compile time
3. **String optimizations**: Combines consecutive strings to reduce element usage

Sources: [src/utils/ast.ts:134-179]()

## Preprocessing Directives and Macros

OverPy's preprocessing system allows advanced code transformations before compilation.

### The Macro System

Two forms of macros are available:

1. **Text-based macros** using `#!define`:
   ```
   #!define NAME replacement_text
   #!define FUNCTION(arg1, arg2) replacement_using_arg1_and_arg2
   ```

2. **AST-based macros** using the `macro` keyword:
   ```
   macro NAME(arg1, arg2=default_value):
       body_of_macro
   ```

AST-based macros are safer as they operate on the abstract syntax tree rather than performing text substitution.

```mermaid
flowchart TD
    preprocess["Preprocessing Phase"] --> define["Text Macros (#!define)"]
    preprocess --> ast["AST Macros (macro keyword)"]
    
    define --> textSubstitution["Text Substitution"]
    ast --> astTransform["AST Transformation"]
    
    textSubstitution --> parser["Parser"]
    astTransform --> parser
    
    parser --> compilation["Compilation Process"]
```

Sources: [src/compiler/tokenizer.ts:160-303](), [src/compiler/parser.ts:123-146](), [src/compiler/parser.ts:377-457]()

### Class-like Patterns Using Macros

OverPy doesn't have built-in classes, but using macros, you can create class-like patterns:

```
macro MyClass(self, arg1=0):
    self.value = arg1
    self.initialized = true

macro .getValue(self):
    return self.value

macro .increment(self, amount=1):
    self.value += amount
```

This pattern allows object-oriented code structure while maintaining Workshop compatibility.

Sources: [src/compiler/parser.ts:385-398](), [src/compiler/astParser.ts:157-170]()

## Localization and Translation System

OverPy provides robust support for creating multilingual Workshop modes.

### Setting Up Translations

To enable translations for multiple languages:

```
#!translations en fr es zh_cn
```

OverPy manages translations through `.po` files with language codes. These files are automatically generated when you compile a mode with translations enabled.

```mermaid
flowchart LR
    source["Source Code with _() Functions"] --> extractor["String Extraction"]
    extractor --> poFiles["PO Files (one per language)"]
    poFiles --> translator["Translation Process"]
    translator --> compiledStrings["Compiled Translation Strings"]
    compiledStrings --> detection["Language Detection System"]
    detection --> runtime["Runtime Language Selection"]
```

Sources: [src/compiler/tokenizer.ts:191-213](), [src/compiler/compiler.ts:123-166](), [src/compiler/compiler.ts:196-226]()

### Using Translated Strings

Translated strings are marked using the `_()` function or the `t` string modifier:

```
_("Hello, world!")  # Function style
t"Hello, world!"    # String modifier style
_("context", "text")  # With context for disambiguation
```

The system supports string interpolation:

```
_("You have {} points").format(score)
t"Player {name} has joined"
```

Sources: [src/data/opy/functions.ts:32-47](), [src/data/opy/preprocessing.ts:125-144]()

## Texture and Color Tags

The Overwatch Workshop has limited text formatting capabilities, but OverPy makes this easier with the tags system.

### Setting Up Tags

Enable formatting tag support:

```
#!setupTags
```

This directive adds a setup rule that obtains the raw characters needed for formatting.

```mermaid
flowchart TD
    setupTags["#!setupTags Directive"] --> setupRule["Setup Rule"]
    setupRule --> dummyBot["Create Dummy Bot"]
    dummyBot --> extractChar["Extract Special Characters"]
    extractChar --> holygrail["__holygrail__ Variable"]
    holygrail --> useInText["Use in Text Formatting"]
```

Sources: [src/compiler/compiler.ts:229-244](), [src/data/opy/preprocessing.ts:49-53]()

### Using Formatting Tags

With tags enabled, you can use color and texture tags directly in strings:

```
print("<fgFF0000FF>Red text</fg>")  # Red text
print("<TXC0000000002DD21>")  # Mouse cursor texture
```

The system also supports using the `Texture` enum for better code readability:

```
print("<TX{}>".format(Texture.MOUSE_CURSOR))
```

Sources: [src/data/opy/preprocessing.ts:49-53]()

## Data Compression Techniques

The Overwatch Workshop has strict array size limits. OverPy provides advanced compression functions to store more data in fewer elements.

### Array Compression

OverPy offers compression functions to convert arrays of numbers or vectors into strings:

```mermaid
flowchart LR
    array["Array of Numbers/Vectors"] --> compress["compress()"]
    compress --> string["Compressed String (fewer elements)"]
    string --> decompress["decompress()"]
    decompress --> originalArray["Original Array"]
```

Different compression functions are available depending on your needs:

1. **Manual compression/decompression**: 
   - `compress(array)` → compressed string
   - `decompressNumbers(string)` or `decompressVectors(string)` → original array

2. **Automatic compression**:
   - `compressed(array)` → compresses then immediately returns the decompressed array

Compression reduces element count dramatically for large arrays, as strings use fewer elements than arrays.

Sources: [src/data/opy/functions.ts:200-236]()

## Advanced Control Flow

OverPy supports several advanced control flow mechanisms beyond standard loops and conditionals.

### Labels and Gotos

For complex control flow, OverPy supports labels and gotos:

```mermaid
flowchart TD
    code1["Code Block 1"] --> label1["LABEL_1:"]
    label1 --> code2["Code Block 2"]
    code2 --> condition{"Condition"}
    condition -->|"True"| goto["goto LABEL_1"]
    goto --> label1
    condition -->|"False"| code3["Code Block 3"]
```

The system keeps track of label access to ensure correct optimizations and error detection:

```
label_name:
    # Code at this label
    
goto label_name  # Jump to label
```

Variable gotos allow dynamic jumping to different labels:

```
goto label_dict[variable_key]  # Jump to a label based on a variable
```

Sources: [src/globalVars.ts:91-101](), [src/utils/ast.ts:134-179]()

## Workshop Extension Points

Overwatch Workshop has extension points that can be used to add functionality beyond the default limits.

### Managing Extension Points

Enable extensions with the directive:

```
#!extension extension_name
```

Available extensions include:

- `playMoreEffects`: Allows playing more visual effects
- `damageModification`: Enables damage modification
- `projectileSpeed`: Allows modifying projectile speeds
- and others

OverPy tracks extension usage and available points during compilation.

```mermaid
flowchart TD
    extension["#!extension Directive"] --> extensionList["Activated Extensions List"]
    extensionList --> compiler["Compiler"]
    compiler --> counter["Extension Point Counter"]
    counter --> report["Compilation Report"]
```

Sources: [src/compiler/tokenizer.ts:179-186](), [src/compiler/compiler.ts:364-379](), [src/data/opy/preprocessing.ts:153-181]()

## JS Script Integration

For complex calculations or unique algorithms, OverPy allows embedding JavaScript code.

### Embedding JS in Macros

JavaScript can be embedded in text macros:

```
#!define calculateFormula(x, y) __script__("myScript.js")
```

Where `myScript.js` contains the JavaScript code that will be executed during macro expansion.

```mermaid
flowchart LR
    jsFile["JavaScript File"] --> macroDefine["#!define Macro"]
    macroDefine --> macroUse["Macro Usage in Code"]
    macroUse --> interpreter["JS Interpreter"]
    interpreter --> result["Calculated Result"]
    result --> insertion["Inserted into OverPy Code"]
```

JS scripts receive the macro arguments as variables and can use built-in functions like `vect()` for vector operations.

Sources: [src/data/opy/preprocessing.ts:26-30](), [src/globalVars.ts:354-372]()

## Performance Considerations

Creating efficient Workshop code requires understanding how OverPy's optimizations work and when to override them.

### Element Count Tracking

OverPy keeps a running tally of element usage:

```
//Elements: 2759
```

This count appears at the beginning of the compiled code. If you're approaching the limit (32,768), consider:

1. Using more `compress()` for large data arrays
2. Enabling size optimizations
3. Reducing redundant rules or actions
4. Utilizing more macros to reduce repeated code

Sources: [src/compiler/compiler.ts:364-379](), [src/globalVars.ts:168-172]()

### Workshop Optimization

The Overwatch Workshop has its own optimization behaviors that can sometimes be counterintuitive. OverPy's optimizations are designed with these in mind, but you can disable them if needed:

```
#!disableOptimizations
```

Use this directive only for debugging purposes, as it will significantly increase element count.

Sources: [src/compiler/tokenizer.ts:175-178](), [src/data/opy/preprocessing.ts:52-54]()

## Conclusion

OverPy's advanced features allow for creating complex, optimized Workshop modes that would be difficult to create manually. By leveraging the right combination of macros, optimizations, and specialized functions, you can overcome the Workshop's limitations and create sophisticated gameplay experiences.

For specific debugging techniques, see [Debugging](#10.1), and for detailed information about Custom Game Settings, see [Custom Game Settings](#10.2).

---

