<!-- source: DeepWiki mcp.deepwiki.com · repo Owl4444/jsdeob-workbench · extra page Built-in Transforms · fetched 2026-11-16 -->

# Built-in Transforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/transforms/builtins/Beautify.js](server/transforms/builtins/Beautify.js)
- [server/transforms/builtins/ConstantFolding.js](server/transforms/builtins/ConstantFolding.js)
- [server/transforms/builtins/DecodeStrings.js](server/transforms/builtins/DecodeStrings.js)
- [server/transforms/builtins/InlineArrayValues.js](server/transforms/builtins/InlineArrayValues.js)
- [server/transforms/builtins/InlineStringArray.js](server/transforms/builtins/InlineStringArray.js)
- [server/transforms/builtins/OpaquePredicateRemoval.js](server/transforms/builtins/OpaquePredicateRemoval.js)
- [server/transforms/builtins/RemoveComments.js](server/transforms/builtins/RemoveComments.js)
- [server/transforms/builtins/RemoveIIFE.js](server/transforms/builtins/RemoveIIFE.js)
- [server/transforms/builtins/RemoveUnusedCode.js](server/transforms/builtins/RemoveUnusedCode.js)
- [server/transforms/builtins/SimplifyLiterals.js](server/transforms/builtins/SimplifyLiterals.js)
- [server/transforms/index.js](server/transforms/index.js)

</details>



## Purpose and Scope

This page provides a technical catalog of the built-in deobfuscation passes included in `jsdeob-workbench`. It details how each built-in transform is loaded, its structural categorization, configuration options, and implementation specifics via Babel AST visitors. All built-in transforms reside under `server/transforms/builtins/` and are automatically scanned and registered by `server/transforms/index.js` [server/transforms/index.js:31-98]().

Sources: `server/transforms/index.js:31-98`

---

## Transform Loading and Registry Architecture

The workbench initializes its built-in transform suite at startup through `loadAllTransforms()` in `server/transforms/index.js` [server/transforms/index.js:91-98](). The module scans the `server/transforms/builtins/` directory, dynamically requires each `.js` file, clears the `require.cache` to support hot-reloading [server/transforms/index.js:61-63](), and maps filenames to camelCase identifiers [server/transforms/index.js:67-73]().

```mermaid
graph TD
    A["loadAllTransforms()"] --> B["loadTransformsFromDir()"]
    B --> C["fs.readdirSync(BUILTINS_DIR)"]
    C --> D["Transform File .js"]
    D --> E["delete require.cache"]
    E --> F["require(filePath)"]
    F --> G["TransformMap ID Mapping"]
    G --> H["filePathMap Record"]

    style A fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for transform initialization.*

Sources: `server/transforms/index.js:31-113`

---

## Catalog of Built-in Passes

Built-in transforms are grouped into four functional categories: **Formatting**, **Simplification**, **Deobfuscation**, and **Cleanup**.

### 1. Formatting Category

#### Beautify (`Beautify.js`)
* **Description**: Parses and regenerates code through Babel's AST for consistent formatting [server/transforms/builtins/Beautify.js:10-16]().
* **Implementation**: The transform itself performs no direct AST mutations; formatting consistency is handled entirely by Babel's code generator during AST-to-code conversion [server/transforms/builtins/Beautify.js:18-30]().

Sources: `server/transforms/builtins/Beautify.js:1-31`

---

### 2. Simplification Category

#### ConstantFolding (`ConstantFolding.js`)
* **Description**: Greedily folds constant expressions using Babel path evaluation (`path.evaluate()`) [server/transforms/builtins/ConstantFolding.js:10-23]().
* **Configuration**: Supports toggling `foldStrings`, `foldMath`, `foldLogical`, `foldComparisons`, `foldArrays`, `foldTemplateLiterals`, along with `maxStringLength`, `maxArrayLength`, and `maxPasses` [server/transforms/builtins/ConstantFolding.js:13-22]().
* **Implementation**: Uses helper functions like `canConvertToNode(value)` and `valueToNode(value)` to safely convert evaluated JavaScript primitives back into valid Babel AST literal nodes [server/transforms/builtins/ConstantFolding.js:122-176]().

#### SimplifyLiterals (`SimplifyLiterals.js`)
* **Description**: Simplifies obfuscated literal idioms such as `!0` to `true`, `!1` to `false`, `void 0` to `undefined`, and normalizes hex numeric literals [server/transforms/builtins/SimplifyLiterals.js:20-32]().
* **Configuration**: `simplifyBooleans`, `simplifyVoid`, `simplifyHex`, `simplifyInfinity`, `simplifyNaN`, `simplifyTypeof`, and `convertToIdentifier` [server/transforms/builtins/SimplifyLiterals.js:24-32]().
* **Implementation**: Traverses `UnaryExpression` nodes to inspect operators and arguments, matching falsy/truthy patterns and replacing them with literal or identifier nodes [server/transforms/builtins/SimplifyLiterals.js:105-178]().

Sources: 
- `server/transforms/builtins/ConstantFolding.js:1-176`
- `server/transforms/builtins/SimplifyLiterals.js:1-178`

---

### 3. Deobfuscation Category

#### DecodeStrings (`DecodeStrings.js`)
* **Description**: Decodes multiple string obfuscation vectors including hex escapes, unicode escapes, base64 data (`atob()`, `Buffer.from`), `String.fromCharCode()`, charAt access, reversed strings, and `split().join()` patterns [server/transforms/builtins/DecodeStrings.js:22-38]().
* **Configuration**: Global `all` toggle alongside individual feature switches (`decodeHex`, `decodeUnicode`, `decodeBase64`, `decodeCharCode`, `decodeCharAt`, `decodeReverse`, `decodeSplit`, `decodeReplace`) and `maxStringLength` [server/transforms/builtins/DecodeStrings.js:27-38]().
* **Implementation**: Inspects raw string extra metadata (`node.extra.raw`) to parse escape sequences and inline decoded plain text [server/transforms/builtins/DecodeStrings.js:139-177]().

#### InlineArrayValues (`InlineArrayValues.js`)
* **Description**: Finds constant arrays and replaces member access expressions (e.g., `arr[0]`) with actual literal values [server/transforms/builtins/InlineArrayValues.js:8-17]().
* **Configuration**: `removeArray`, `maxArraySize`, `onlyStringArrays`, and `inlineObjects` [server/transforms/builtins/InlineArrayValues.js:12-16]().
* **Implementation**: Rebuilds scope bindings via `path.scope.crawl()` [server/transforms/builtins/InlineArrayValues.js:120-124](), tracks references on variable bindings, and verifies that arrays remain unmodified before inlining elements [server/transforms/builtins/InlineArrayValues.js:153-171]().

#### InlineStringArray (`InlineStringArray.js`)
* **Description**: Resolves string array rotation/lookup patterns (commonly seen in commercial obfuscators like `jsfuck` or custom array-shufflers using `_0x...` naming conventions) [server/transforms/builtins/InlineStringArray.js:19-30]().
* **Configuration**: `removeArray`, `minArraySize`, `maxArraySize`, and `onlyObfuscatedNames` [server/transforms/builtins/InlineStringArray.js:24-28]().
* **Implementation**: Scans for array declarations matching literal patterns, evaluates index expressions (including binary expressions and hex literals), and replaces member references [server/transforms/builtins/InlineStringArray.js:84-154]().

#### OpaquePredicateRemoval (`OpaquePredicateRemoval.js`)
* **Description**: Evaluates conditional statements, ternary expressions, and logical operators to remove dead branches where conditions evaluate unconditionally to true or false [server/transforms/builtins/OpaquePredicateRemoval.js:7-18]().
* **Configuration**: `removeDeadElse`, `removeDeadIf`, `foldTernary`, `foldLogical`, and `unwrapBlocks` [server/transforms/builtins/OpaquePredicateRemoval.js:12-17]().
* **Implementation**: Invokes `test.evaluate()` on `IfStatement` paths [server/transforms/builtins/OpaquePredicateRemoval.js:128-135](); when confident, it unwraps or removes consequent/alternate blocks based on constant evaluation results [server/transforms/builtins/OpaquePredicateRemoval.js:137-178]().

#### RemoveIIFE (`RemoveIIFE.js`)
* **Description**: Unwraps Immediately Invoked Function Expressions (IIFEs) matching configurable safety criteria [server/transforms/builtins/RemoveIIFE.js:6-18]().
* **Configuration**: `removeNoArgs`, `removeWithArgs`, `preserveThis`, `preserveArguments`, `preserveReturn`, and `unwrapSingleStatement` [server/transforms/builtins/RemoveIIFE.js:11-17]().
* **Implementation**: Inspects function bodies for `this` expressions (`usesThis`), `arguments` usage (`usesArguments`), return value usage (`returnValueUsed`), and return values (`hasReturnValue`) to ensure safety prior to unwrap [server/transforms/builtins/RemoveIIFE.js:87-166]().

Sources:
- `server/transforms/builtins/DecodeStrings.js:1-177`
- `server/transforms/builtins/InlineArrayValues.js:1-171`
- `server/transforms/builtins/InlineStringArray.js:1-179`
- `server/transforms/builtins/OpaquePredicateRemoval.js:1-178`
- `server/transforms/builtins/RemoveIIFE.js:1-166`

---

### 4. Cleanup Category

#### RemoveComments (`RemoveComments.js`)
* **Description**: Strips single-line (`//`) and block (`/* */`) comments from AST nodes [server/transforms/builtins/RemoveComments.js:5-15]().
* **Configuration**: `removeLineComments`, `removeBlockComments`, `preserveJSDoc`, and `preservePatterns` [server/transforms/builtins/RemoveComments.js:10-14]().
* **Implementation**: Traverses all nodes, inspecting `leadingComments`, `trailingComments`, and `innerComments` arrays through `filterComments()` [server/transforms/builtins/RemoveComments.js:65-106]().

#### RemoveUnusedCode (`RemoveUnusedCode.js`)
* **Description**: Removes unused variables, function declarations, class declarations, and imports with zero references [server/transforms/builtins/RemoveUnusedCode.js:7-22]().
* **Configuration**: `removeVariables`, `removeFunctions`, `removeClasses`, `removeParams`, `removeImports`, `preservePatterns`, `preserveExports`, `maxPasses`, and `removeSideEffectFree` [server/transforms/builtins/RemoveUnusedCode.js:12-21]().
* **Implementation**: Leverages Babel scope binding analysis to check reference counts and evaluates initializers for side effects (`hasSideEffects`) before removal [server/transforms/builtins/RemoveUnusedCode.js:122-167]().

Sources:
- `server/transforms/builtins/RemoveComments.js:1-128`
- `server/transforms/builtins/RemoveUnusedCode.js:1-167`

---

## Transform Execution Flow

```mermaid
graph TD
    A["Client/API Request"] --> B["runTransform Pipeline"]
    B --> C["loadAllTransforms()"]
    C --> D["Selected Built-in Transform Fn"]
    D --> E["Babel traverse(ast, visitors)"]
    E --> F["AST Mutation & Stats Accumulation"]
    F --> G["Return { stats }"]

    style A fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
```
*Diagram 2: Execution pipeline mapping transformation execution requests to AST visitor modifications.*

Sources: `server/transforms/index.js:91-105`

---

