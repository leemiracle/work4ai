<!-- source: DeepWiki mcp.deepwiki.com · repo numandev1/react-native-decompiler · page 6 Decompiler Plugins · fetched 2026-11-16 -->

# Decompiler Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/decompilers/decompilerList.ts](src/decompilers/decompilerList.ts)

</details>



The **Decompiler Phase** is the final and most complex stage of the transformation pipeline. While the Tagger phase identifies modules and the Editor phase performs initial structural normalization, the Decompiler phase focuses on reconstructing high-level JavaScript and React patterns from minified, transpiled, and bundled code.

This phase is governed by the `decompilerList` [src/decompilers/decompilerList.ts:35-56](), which orchestrates a sequence of plugins across four distinct passes. These passes are designed to ensure that simple syntax expansions (like converting `!0` to `true`) occur before complex structural reconstructions (like converting `React.createElement` to JSX).

### Pipeline Execution Flow

The decompiler phase transitions the Abstract Syntax Tree (AST) from "Machine-Optimized" to "Human-Readable" through a series of progressive transformations. The `Router` executes these plugins based on their assigned `pass` property.

#### Decompiler Pass Architecture

The following diagram illustrates how the `decompilerList` maps specific code entities to the transformation passes.

**Decompiler Entity Mapping**
```mermaid
graph TD
    subgraph "Pass 1: Normalization & Mapping"
        [RequireMapper] --> "require(123) -> require('./Module')"
        [VoidZeroToUndefined] --> "void 0 -> undefined"
        [LongBooleans] --> "!0 -> true"
        [PowCleaner] --> "Math.pow(a, b) -> a ** b"
    end

    subgraph "Pass 2: Module System Conversion"
        [ExportsToEs6] --> "module.exports -> export"
        [ImportsToEs6] --> "require() -> import"
    end

    subgraph "Pass 3: Structural Reconstruction"
        [BabelClassEvaluator] --> "ES5 Prototype -> ES6 Class"
        [JSXConverter] --> "React.createElement -> <JSX />"
        [ToConsumableArrayCleaner] --> "_toConsumableArray -> [...arr]"
    end

    subgraph "Pass 4: Refinement"
        [SetStateRenamer] --> "Rename obfuscated React state setters"
    end

    "Pass 1" --> "Pass 2"
    "Pass 2" --> "Pass 3"
    "Pass 3" --> "Pass 4"
```
Sources: [src/decompilers/decompilerList.ts:35-56]()

### Plugin Categories

The decompiler plugins are categorized by the type of transformation they perform. Each category addresses a specific artifact of the build process (minification, Babel transpilation, or bundling).

#### Code Cleaners & Longhanders
These plugins reverse minifier optimizations. They convert compact, "short" syntax back into "long" syntax that is standard in source code. Examples include converting `!0` to `true` or unwrapping hanging `if-else` statements.
For details, see [Code Cleaners & Longhanders](#6.1).

#### Evaluators & Mappers
These plugins handle the core logic of the bundle structure. The `RequireMapper` is critical here, as it replaces numerical module IDs with actual file paths determined during the parsing phase. Other evaluators handle array destructuring and spread syntax reconstruction.
For details, see [Evaluators & Mappers](#6.2).

#### Babel-Specific Decompilers
Babel transforms modern ES6+ features into ES5 for compatibility. These plugins detect common Babel helper patterns (like `_classCallCheck` or `_toConsumableArray`) and reverse them to restore classes and modern array operations.
For details, see [Babel-Specific Decompilers](#6.3).

#### ES6 Module Conversion
When the `--es6` flag is provided to the CLI, these plugins attempt to convert CommonJS `require` and `module.exports` syntax into standard ES6 `import` and `export` statements. This process relies on detecting the `__esModule` flag and analyzing binding usage.
For details, see [ES6 Module Conversion](#6.4).

#### React-Specific Decompilers
These plugins target React-specific patterns. The most significant is the `JSXConverter`, which transforms `React.createElement` calls back into JSX syntax. It also tags modules with the `jsx` tag, ensuring they are saved with a `.jsx` or `.tsx` extension.
For details, see [React-Specific Decompilers](#6.5).

### Pass Ordering Rationale

The order of plugins in `decompilerList` is strictly controlled to prevent transformation conflicts:

1.  **Pass 1 (Normalization):** Cleans up basic minification. It is essential that `RequireMapper` [src/decompilers/decompilerList.ts:38-38]() runs early so that subsequent plugins can identify dependencies by name rather than ID.
2.  **Pass 2 (Module System):** Converts the module syntax [src/decompilers/decompilerList.ts:48-49](). This is done before Pass 3 because structural reconstructions (like classes) often involve imported components.
3.  **Pass 3 (High-Level Syntax):** Reconstructs complex structures like Classes and JSX [src/decompilers/decompilerList.ts:51-53](). These plugins require a "clean" AST where imports and basic expressions are already normalized.
4.  **Pass 4 (Refinement):** Final naming adjustments, such as `SetStateRenamer` [src/decompilers/decompilerList.ts:55-55](), which rely on the full context of the reconstructed component.

**Decompiler Pipeline Summary**
| Plugin | Pass | Target Artifact |
| :--- | :--- | :--- |
| `VoidZeroToUndefined` | 1 | Minification (`void 0`) |
| `RequireMapper` | 1 | Bundler (Module IDs) |
| `ImportsToEs6` | 2 | CommonJS Syntax |
| `BabelClassEvaluator` | 3 | Babel ES5 Transpilation |
| `JSXConverter` | 3 | React Transpilation |
| `SetStateRenamer` | 4 | Minified React Code |

Sources: [src/decompilers/decompilerList.ts:16-56]()

---

