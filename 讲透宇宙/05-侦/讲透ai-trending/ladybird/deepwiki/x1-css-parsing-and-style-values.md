<!-- source: DeepWiki mcp.deepwiki.com · repo LadybirdBrowser/ladybird · extra page CSS Parsing and Style Values · fetched 2026-12-07 -->

# CSS Parsing and Style Values

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Libraries/LibWeb/Animations/Animatable.cpp](Libraries/LibWeb/Animations/Animatable.cpp)
- [Libraries/LibWeb/Animations/Animatable.h](Libraries/LibWeb/Animations/Animatable.h)
- [Libraries/LibWeb/Bindings/Rust/src/css/css_style_sheet.rs](Libraries/LibWeb/Bindings/Rust/src/css/css_style_sheet.rs)
- [Libraries/LibWeb/CSS/CSSStyleProperties.cpp](Libraries/LibWeb/CSS/CSSStyleProperties.cpp)
- [Libraries/LibWeb/CSS/CSSStyleProperties.h](Libraries/LibWeb/CSS/CSSStyleProperties.h)
- [Libraries/LibWeb/CSS/FontFaceSet.cpp](Libraries/LibWeb/CSS/FontFaceSet.cpp)
- [Libraries/LibWeb/CSS/Invalidation/MediaQueryInvalidator.cpp](Libraries/LibWeb/CSS/Invalidation/MediaQueryInvalidator.cpp)
- [Libraries/LibWeb/CSS/PseudoElements.json](Libraries/LibWeb/CSS/PseudoElements.json)
- [Libraries/LibWeb/CSS/RustDeclarationBlock.cpp](Libraries/LibWeb/CSS/RustDeclarationBlock.cpp)
- [Libraries/LibWeb/CSS/RustDeclarationBlock.h](Libraries/LibWeb/CSS/RustDeclarationBlock.h)
- [Libraries/LibWeb/CSS/StyleComputer.cpp](Libraries/LibWeb/CSS/StyleComputer.cpp)
- [Libraries/LibWeb/CSS/StyleComputer.h](Libraries/LibWeb/CSS/StyleComputer.h)
- [Libraries/LibWeb/CSS/StyleScope.cpp](Libraries/LibWeb/CSS/StyleScope.cpp)
- [Libraries/LibWeb/CSS/StyleScope.h](Libraries/LibWeb/CSS/StyleScope.h)
- [Libraries/LibWeb/CSS/StyleSheetImport.cpp](Libraries/LibWeb/CSS/StyleSheetImport.cpp)
- [Libraries/LibWeb/CSS/StyleSheetImport.h](Libraries/LibWeb/CSS/StyleSheetImport.h)
- [Libraries/LibWeb/CSS/StyleSheetState.cpp](Libraries/LibWeb/CSS/StyleSheetState.cpp)
- [Libraries/LibWeb/CSS/StyleSheetState.h](Libraries/LibWeb/CSS/StyleSheetState.h)
- [Libraries/LibWeb/DOM/AdoptedStyleSheets.cpp](Libraries/LibWeb/DOM/AdoptedStyleSheets.cpp)
- [Libraries/LibWeb/Rust/src/css/absolutize.rs](Libraries/LibWeb/Rust/src/css/absolutize.rs)
- [Libraries/LibWeb/Rust/src/css/animation.rs](Libraries/LibWeb/Rust/src/css/animation.rs)
- [Libraries/LibWeb/Rust/src/css/calc.rs](Libraries/LibWeb/Rust/src/css/calc.rs)
- [Libraries/LibWeb/Rust/src/css/color_interpolation.rs](Libraries/LibWeb/Rust/src/css/color_interpolation.rs)
- [Libraries/LibWeb/Rust/src/css/color_resolution.rs](Libraries/LibWeb/Rust/src/css/color_resolution.rs)
- [Libraries/LibWeb/Rust/src/css/counter_style.rs](Libraries/LibWeb/Rust/src/css/counter_style.rs)
- [Libraries/LibWeb/Rust/src/css/css_tokenizer.rs](Libraries/LibWeb/Rust/src/css/css_tokenizer.rs)
- [Libraries/LibWeb/Rust/src/css/declaration_block.rs](Libraries/LibWeb/Rust/src/css/declaration_block.rs)
- [Libraries/LibWeb/Rust/src/css/descriptor_block.rs](Libraries/LibWeb/Rust/src/css/descriptor_block.rs)
- [Libraries/LibWeb/Rust/src/css/font_feature_values.rs](Libraries/LibWeb/Rust/src/css/font_feature_values.rs)
- [Libraries/LibWeb/Rust/src/css/media_list.rs](Libraries/LibWeb/Rust/src/css/media_list.rs)
- [Libraries/LibWeb/Rust/src/css/parser/block.rs](Libraries/LibWeb/Rust/src/css/parser/block.rs)
- [Libraries/LibWeb/Rust/src/css/parser/component_value.rs](Libraries/LibWeb/Rust/src/css/parser/component_value.rs)
- [Libraries/LibWeb/Rust/src/css/parser/descriptor_parser.rs](Libraries/LibWeb/Rust/src/css/parser/descriptor_parser.rs)
- [Libraries/LibWeb/Rust/src/css/parser/grid_parser.rs](Libraries/LibWeb/Rust/src/css/parser/grid_parser.rs)
- [Libraries/LibWeb/Rust/src/css/parser/lexer.rs](Libraries/LibWeb/Rust/src/css/parser/lexer.rs)
- [Libraries/LibWeb/Rust/src/css/parser/memory_tests.rs](Libraries/LibWeb/Rust/src/css/parser/memory_tests.rs)
- [Libraries/LibWeb/Rust/src/css/parser/mod.rs](Libraries/LibWeb/Rust/src/css/parser/mod.rs)
- [Libraries/LibWeb/Rust/src/css/parser/positions_shapes_parser.rs](Libraries/LibWeb/Rust/src/css/parser/positions_shapes_parser.rs)
- [Libraries/LibWeb/Rust/src/css/parser/query_parser.rs](Libraries/LibWeb/Rust/src/css/parser/query_parser.rs)
- [Libraries/LibWeb/Rust/src/css/parser/rows.rs](Libraries/LibWeb/Rust/src/css/parser/rows.rs)
- [Libraries/LibWeb/Rust/src/css/parser/syntax.rs](Libraries/LibWeb/Rust/src/css/parser/syntax.rs)
- [Libraries/LibWeb/Rust/src/css/parser/syntax_parser.rs](Libraries/LibWeb/Rust/src/css/parser/syntax_parser.rs)
- [Libraries/LibWeb/Rust/src/css/parser/syntax_parser/ownership_tests.rs](Libraries/LibWeb/Rust/src/css/parser/syntax_parser/ownership_tests.rs)
- [Libraries/LibWeb/Rust/src/css/parser/syntax_parser/shared_rules.rs](Libraries/LibWeb/Rust/src/css/parser/syntax_parser/shared_rules.rs)
- [Libraries/LibWeb/Rust/src/css/parser/syntax_parser/structure.rs](Libraries/LibWeb/Rust/src/css/parser/syntax_parser/structure.rs)
- [Libraries/LibWeb/Rust/src/css/parser/token_stream.rs](Libraries/LibWeb/Rust/src/css/parser/token_stream.rs)
- [Libraries/LibWeb/Rust/src/css/parser/transforms_effects_parser.rs](Libraries/LibWeb/Rust/src/css/parser/transforms_effects_parser.rs)
- [Libraries/LibWeb/Rust/src/css/parser/value_parser.rs](Libraries/LibWeb/Rust/src/css/parser/value_parser.rs)
- [Libraries/LibWeb/Rust/src/css/rule.rs](Libraries/LibWeb/Rust/src/css/rule.rs)
- [Libraries/LibWeb/Rust/src/css/rule/compilation.rs](Libraries/LibWeb/Rust/src/css/rule/compilation.rs)
- [Libraries/LibWeb/Rust/src/css/rule/compilation/publication.rs](Libraries/LibWeb/Rust/src/css/rule/compilation/publication.rs)
- [Libraries/LibWeb/Rust/src/css/rule/cssom.rs](Libraries/LibWeb/Rust/src/css/rule/cssom.rs)
- [Libraries/LibWeb/Rust/src/css/rule/mutation.rs](Libraries/LibWeb/Rust/src/css/rule/mutation.rs)
- [Libraries/LibWeb/Rust/src/css/rule/read.rs](Libraries/LibWeb/Rust/src/css/rule/read.rs)
- [Libraries/LibWeb/Rust/src/css/scope_selectors.rs](Libraries/LibWeb/Rust/src/css/scope_selectors.rs)
- [Libraries/LibWeb/Rust/src/css/selector.rs](Libraries/LibWeb/Rust/src/css/selector.rs)
- [Libraries/LibWeb/Rust/src/css/selector_arena.rs](Libraries/LibWeb/Rust/src/css/selector_arena.rs)
- [Libraries/LibWeb/Rust/src/css/selector_operations.rs](Libraries/LibWeb/Rust/src/css/selector_operations.rs)
- [Libraries/LibWeb/Rust/src/css/selector_parser.rs](Libraries/LibWeb/Rust/src/css/selector_parser.rs)
- [Libraries/LibWeb/Rust/src/css/selector_serialization.rs](Libraries/LibWeb/Rust/src/css/selector_serialization.rs)
- [Libraries/LibWeb/Rust/src/css/selector_tree.rs](Libraries/LibWeb/Rust/src/css/selector_tree.rs)
- [Libraries/LibWeb/Rust/src/css/serialize.rs](Libraries/LibWeb/Rust/src/css/serialize.rs)
- [Libraries/LibWeb/Rust/src/css/style/animations.rs](Libraries/LibWeb/Rust/src/css/style/animations.rs)
- [Libraries/LibWeb/Rust/src/css/style/atoms.rs](Libraries/LibWeb/Rust/src/css/style/atoms.rs)
- [Libraries/LibWeb/Rust/src/css/style/effect_descriptions.rs](Libraries/LibWeb/Rust/src/css/style/effect_descriptions.rs)
- [Libraries/LibWeb/Rust/src/css/style/engine_sample.rs](Libraries/LibWeb/Rust/src/css/style/engine_sample.rs)
- [Libraries/LibWeb/Rust/src/css/style/rule_writes.rs](Libraries/LibWeb/Rust/src/css/style/rule_writes.rs)
- [Libraries/LibWeb/Rust/src/css/style/transition_baselines.rs](Libraries/LibWeb/Rust/src/css/style/transition_baselines.rs)
- [Libraries/LibWeb/Rust/src/css/style_compute.rs](Libraries/LibWeb/Rust/src/css/style_compute.rs)
- [Libraries/LibWeb/Rust/src/css/style_rule.rs](Libraries/LibWeb/Rust/src/css/style_rule.rs)
- [Libraries/LibWeb/Rust/src/css/style_sheet.rs](Libraries/LibWeb/Rust/src/css/style_sheet.rs)
- [Libraries/LibWeb/Rust/src/css/style_value.rs](Libraries/LibWeb/Rust/src/css/style_value.rs)
- [Libraries/LibWeb/Rust/src/css/transition.rs](Libraries/LibWeb/Rust/src/css/transition.rs)
- [Libraries/LibWeb/Rust/src/layout/style_values.rs](Libraries/LibWeb/Rust/src/layout/style_values.rs)
- [Libraries/LibWeb/ServiceWorker/Cache.cpp](Libraries/LibWeb/ServiceWorker/Cache.cpp)
- [Libraries/LibWeb/WebIDL/ObservableArray.cpp](Libraries/LibWeb/WebIDL/ObservableArray.cpp)
- [Libraries/LibWeb/WebIDL/ObservableArray.h](Libraries/LibWeb/WebIDL/ObservableArray.h)
- [Tests/LibWeb/Ref/expected/wpt-import/css/css-highlight-api/custom-highlight-universal-deep-chain-001-ref.html](Tests/LibWeb/Ref/expected/wpt-import/css/css-highlight-api/custom-highlight-universal-deep-chain-001-ref.html)
- [Tests/LibWeb/Ref/expected/wpt-import/css/css-highlight-api/custom-highlight-universal-inheritance-001-ref.html](Tests/LibWeb/Ref/expected/wpt-import/css/css-highlight-api/custom-highlight-universal-inheritance-001-ref.html)
- [Tests/LibWeb/Ref/expected/wpt-import/css/css-highlight-api/custom-highlight-universal-painting-003-ref.html](Tests/LibWeb/Ref/expected/wpt-import/css/css-highlight-api/custom-highlight-universal-painting-003-ref.html)
- [Tests/LibWeb/Ref/input/wpt-import/css/css-highlight-api/custom-highlight-universal-deep-chain-001.html](Tests/LibWeb/Ref/input/wpt-import/css/css-highlight-api/custom-highlight-universal-deep-chain-001.html)
- [Tests/LibWeb/Ref/input/wpt-import/css/css-highlight-api/custom-highlight-universal-inheritance-001.html](Tests/LibWeb/Ref/input/wpt-import/css/css-highlight-api/custom-highlight-universal-inheritance-001.html)
- [Tests/LibWeb/TestCSSSyntaxParser.cpp](Tests/LibWeb/TestCSSSyntaxParser.cpp)
- [Tests/LibWeb/TestStyleEngineBridge.cpp](Tests/LibWeb/TestStyleEngineBridge.cpp)
- [Tests/LibWeb/Text/expected/ServiceWorker/cache-batch-rollback-shared-list.txt](Tests/LibWeb/Text/expected/ServiceWorker/cache-batch-rollback-shared-list.txt)
- [Tests/LibWeb/Text/expected/css/cssstylesheet-replace-without-owner-node.txt](Tests/LibWeb/Text/expected/css/cssstylesheet-replace-without-owner-node.txt)
- [Tests/LibWeb/Text/expected/css/import-cycle-before-a-slow-import.txt](Tests/LibWeb/Text/expected/css/import-cycle-before-a-slow-import.txt)
- [Tests/LibWeb/Text/expected/css/import-cycle-through-redirect.txt](Tests/LibWeb/Text/expected/css/import-cycle-through-redirect.txt)
- [Tests/LibWeb/Text/expected/css/import-cycle.txt](Tests/LibWeb/Text/expected/css/import-cycle.txt)
- [Tests/LibWeb/Text/expected/css/property-syntax-escaped-type-names.txt](Tests/LibWeb/Text/expected/css/property-syntax-escaped-type-names.txt)
- [Tests/LibWeb/Text/expected/css/tokenizer-trailing-carriage-return.txt](Tests/LibWeb/Text/expected/css/tokenizer-trailing-carriage-return.txt)
- [Tests/LibWeb/Text/expected/wpt-import/css/css-color/parsing/color-computed-color-mix-function.txt](Tests/LibWeb/Text/expected/wpt-import/css/css-color/parsing/color-computed-color-mix-function.txt)
- [Tests/LibWeb/Text/expected/wpt-import/css/css-color/parsing/color-computed-hsl.txt](Tests/LibWeb/Text/expected/wpt-import/css/css-color/parsing/color-computed-hsl.txt)
- [Tests/LibWeb/Text/expected/wpt-import/css/css-color/parsing/color-computed-hwb.txt](Tests/LibWeb/Text/expected/wpt-import/css/css-color/parsing/color-computed-hwb.txt)
- [Tests/LibWeb/Text/expected/wpt-import/css/css-color/parsing/color-computed-none.txt](Tests/LibWeb/Text/expected/wpt-import/css/css-color/parsing/color-computed-none.txt)
- [Tests/LibWeb/Text/expected/wpt-import/css/css-color/parsing/color-computed-powerless.txt](Tests/LibWeb/Text/expected/wpt-import/css/css-color/parsing/color-computed-powerless.txt)
- [Tests/LibWeb/Text/expected/wpt-import/css/css-color/parsing/color-computed-relative-color.txt](Tests/LibWeb/Text/expected/wpt-import/css/css-color/parsing/color-computed-relative-color.txt)
- [Tests/LibWeb/Text/expected/wpt-import/css/css-color/parsing/color-computed-rgb.txt](Tests/LibWeb/Text/expected/wpt-import/css/css-color/parsing/color-computed-rgb.txt)
- [Tests/LibWeb/Text/expected/wpt-import/css/css-color/parsing/color-valid-color-mix-function.txt](Tests/LibWeb/Text/expected/wpt-import/css/css-color/parsing/color-valid-color-mix-function.txt)
- [Tests/LibWeb/Text/expected/wpt-import/css/css-color/parsing/color-valid-hsl.txt](Tests/LibWeb/Text/expected/wpt-import/css/css-color/parsing/color-valid-hsl.txt)
- [Tests/LibWeb/Text/expected/wpt-import/css/css-color/parsing/color-valid-hwb.txt](Tests/LibWeb/Text/expected/wpt-import/css/css-color/parsing/color-valid-hwb.txt)
- [Tests/LibWeb/Text/expected/wpt-import/css/css-color/parsing/color-valid-relative-color.txt](Tests/LibWeb/Text/expected/wpt-import/css/css-color/parsing/color-valid-relative-color.txt)
- [Tests/LibWeb/Text/expected/wpt-import/css/css-conditional/js/CSS-supports-L4.txt](Tests/LibWeb/Text/expected/wpt-import/css/css-conditional/js/CSS-supports-L4.txt)
- [Tests/LibWeb/Text/expected/wpt-import/css/css-conditional/js/CSS-supports-selector-detecting-invalid-in-logical-combinations.txt](Tests/LibWeb/Text/expected/wpt-import/css/css-conditional/js/CSS-supports-selector-detecting-invalid-in-logical-combinations.txt)
- [Tests/LibWeb/Text/expected/wpt-import/css/css-properties-values-api/at-property-optional-initial-value.txt](Tests/LibWeb/Text/expected/wpt-import/css/css-properties-values-api/at-property-optional-initial-value.txt)
- [Tests/LibWeb/Text/expected/wpt-import/css/css-properties-values-api/register-property-syntax-parsing.txt](Tests/LibWeb/Text/expected/wpt-import/css/css-properties-values-api/register-property-syntax-parsing.txt)
- [Tests/LibWeb/Text/expected/wpt-import/css/css-typed-om/the-stylepropertymap/properties/grid-area.txt](Tests/LibWeb/Text/expected/wpt-import/css/css-typed-om/the-stylepropertymap/properties/grid-area.txt)
- [Tests/LibWeb/Text/expected/wpt-import/css/cssom/getComputedStyle-pseudo.txt](Tests/LibWeb/Text/expected/wpt-import/css/cssom/getComputedStyle-pseudo.txt)
- [Tests/LibWeb/Text/expected/wpt-import/css/selectors/parsing/parse-is-where.txt](Tests/LibWeb/Text/expected/wpt-import/css/selectors/parsing/parse-is-where.txt)
- [Tests/LibWeb/Text/input/ServiceWorker/cache-batch-rollback-shared-list.html](Tests/LibWeb/Text/input/ServiceWorker/cache-batch-rollback-shared-list.html)
- [Tests/LibWeb/Text/input/ServiceWorker/cache-batch-rollback-shared-list.html.headers](Tests/LibWeb/Text/input/ServiceWorker/cache-batch-rollback-shared-list.html.headers)
- [Tests/LibWeb/Text/input/css/cssstylesheet-replace-without-owner-node.html](Tests/LibWeb/Text/input/css/cssstylesheet-replace-without-owner-node.html)
- [Tests/LibWeb/Text/input/css/import-cycle-before-a-slow-import.html](Tests/LibWeb/Text/input/css/import-cycle-before-a-slow-import.html)
- [Tests/LibWeb/Text/input/css/import-cycle-resources/imports-a.css](Tests/LibWeb/Text/input/css/import-cycle-resources/imports-a.css)
- [Tests/LibWeb/Text/input/css/import-cycle-resources/imports-b.css](Tests/LibWeb/Text/input/css/import-cycle-resources/imports-b.css)
- [Tests/LibWeb/Text/input/css/property-syntax-escaped-type-names.html](Tests/LibWeb/Text/input/css/property-syntax-escaped-type-names.html)
- [Tests/LibWeb/Text/input/css/tokenizer-trailing-carriage-return.html](Tests/LibWeb/Text/input/css/tokenizer-trailing-carriage-return.html)
- [Tests/LibWeb/Text/input/wpt-import/css/css-conditional/js/CSS-supports-L4.html](Tests/LibWeb/Text/input/wpt-import/css/css-conditional/js/CSS-supports-L4.html)
- [Tests/LibWeb/Text/input/wpt-import/css/css-conditional/js/CSS-supports-selector-detecting-invalid-in-logical-combinations.html](Tests/LibWeb/Text/input/wpt-import/css/css-conditional/js/CSS-supports-selector-detecting-invalid-in-logical-combinations.html)
- [Tests/LibWeb/Text/input/wpt-import/css/css-properties-values-api/at-property-optional-initial-value.html](Tests/LibWeb/Text/input/wpt-import/css/css-properties-values-api/at-property-optional-initial-value.html)

</details>



## Purpose and Scope

This page describes CSS parsing and style-value representation in LibWeb, including the Rust tokenizer and parsers, declaration and descriptor data, the `StyleValueData` representation shared with C++, calculations, serialization, and CSSOM integration. The available implementation details show both established Rust parsing code and areas that are still being ported; in particular, the Rust calculation-tree module describes a data model that is not yet constructed. [Libraries/LibWeb/Rust/src/css/style_value.rs:7-12](), [Libraries/LibWeb/Rust/src/css/calc.rs:7-14]()

Sources: [Libraries/LibWeb/Rust/src/css/style_value.rs:7-12](), [Libraries/LibWeb/Rust/src/css/calc.rs:7-14]()

---

## 1. Rust CSS Tokenizer and Component Values

CSS parsing code uses Rust tokenizer input that can represent Latin-1 or UTF-16 text. The value parser imports `tokenize_for_parser` and its source-free variant; the syntax parser also tokenizes input. Parsed component values represent tokens, functions, and simple blocks, allowing later grammar parsers to work with structured input rather than raw text. [Libraries/LibWeb/Rust/src/css/parser/value_parser.rs:17-20](), [Libraries/LibWeb/Rust/src/css/parser/syntax_parser.rs:11-13](), [Libraries/LibWeb/Rust/src/css/style_value.rs:18-24]()

**Diagram: Tokenization and component-value parsing**

```mermaid
flowchart TD
    Input["TokenizerInput: Latin-1 or UTF-16"] --> Tokenizer["tokenize_for_parser"]
    Tokenizer --> Tokens["ParserTokenKind values"]
    Tokens --> Consumer["consume_a_list_of_component_values"]
    Consumer --> Values["ComponentValue: token, function, or simple block"]
```

Sources: [Libraries/LibWeb/Rust/src/css/parser/value_parser.rs:17-20](), [Libraries/LibWeb/Rust/src/css/parser/component_value.rs](), [Libraries/LibWeb/Rust/src/css/style_value.rs:18-24]()

---

## 2. Syntax, Query, Selector, and Value Parsers

The Rust syntax parser coordinates parsing of stylesheets and rules. Its imports show the parser components it uses: descriptor parsing, media/supports/container query parsing, syntax parsing, value parsing, and selector-list parsing. Rules carry context such as `AtMedia`, `AtFontFace`, `AtSupports`, and `AtProperty`, while declarations retain source position, importance, and rule context. [Libraries/LibWeb/Rust/src/css/parser/syntax_parser.rs:14-61](), [Libraries/LibWeb/Rust/src/css/parser/syntax_parser.rs:81-103](), [Libraries/LibWeb/Rust/src/css/parser/syntax_parser.rs:162-189]()

Value parsing receives a `ParseContext` that includes quirks mode, SVG presentation-attribute state, substitution state, namespaces, document and base URLs, optional length-resolution context, and value-parsing contexts. A value context identifies whether parsing is for a property, function, descriptor, or special context. The parser imports specialized parsers for calculations, colors, fonts, grids, images, positions and shapes, and transforms and effects. [Libraries/LibWeb/Rust/src/css/parser/value_parser.rs:23-50](), [Libraries/LibWeb/Rust/src/css/parser/value_parser.rs:103-124](), [Libraries/LibWeb/Rust/src/css/parser/value_parser.rs:145-160]()

The syntax parser also imports query parsing operations for media queries, supports conditions and declarations, container conditions, and query-feature resolution. Selector parsing is connected through `parse_selector_list_from_component_values` and `parse_selector_list_of_rows`. [Libraries/LibWeb/Rust/src/css/parser/syntax_parser.rs:35-39](), [Libraries/LibWeb/Rust/src/css/parser/syntax_parser.rs:53-56]()

**Diagram: Parser responsibilities and Rust entry points**

```mermaid
flowchart LR
    Source["Stylesheet source"] --> SyntaxParser["syntax_parser.rs: Parser"]
    SyntaxParser --> ValueParser["value_parser.rs: parse_css_value_with_utf16_source"]
    SyntaxParser --> QueryParser["query_parser.rs: media, supports, container"]
    SyntaxParser --> SelectorParser["selector_parser.rs: parse_selector_list"]
    SyntaxParser --> DescriptorParser["descriptor_parser.rs: parse_descriptor"]
    ValueParser --> Specialized["calc, color, font, grid, image, position, transform parsers"]
```

Sources: [Libraries/LibWeb/Rust/src/css/parser/syntax_parser.rs:14-61](), [Libraries/LibWeb/Rust/src/css/parser/value_parser.rs:23-50](), [Libraries/LibWeb/Rust/src/css/parser/value_parser.rs:103-160]()

### C++ and Rust parsing boundary

The C++ `StyleComputer` includes the C++ CSS parser interfaces, Rust style-value FFI, and Rust value-parser FFI. Its style-update scope caches a media-environment snapshot for the duration of an update. Rust value parsing accepts a `ParseContext` with borrowed inputs, including value contexts and optional length-resolution data. [Libraries/LibWeb/CSS/StyleComputer.cpp:45-52](), [Libraries/LibWeb/CSS/StyleComputer.cpp:128-151](), [Libraries/LibWeb/Rust/src/css/parser/value_parser.rs:145-160]()

**Diagram: C++ style-computation bridge into Rust parsing**

```mermaid
flowchart LR
    StyleComputer["Web::CSS::StyleComputer"] --> ValueFFI["ValueParserRustFFI"]
    StyleComputer --> MediaEnvironment["ensure_media_environment_for_style_update"]
    ValueFFI --> ParseContext["ParseContext"]
    ParseContext --> RustValueParser["parse_css_value_with_utf16_source"]
    RustValueParser --> StyleValues["StyleValueData"]
```

Sources: [Libraries/LibWeb/CSS/StyleComputer.cpp:45-52](), [Libraries/LibWeb/CSS/StyleComputer.cpp:142-151](), [Libraries/LibWeb/Rust/src/css/parser/value_parser.rs:145-160]()

---

## 3. Declaration and Descriptor Blocks

The Rust syntax parser imports `DeclarationBlock`, `DeclarationBlockBuilder`, and `SharedDeclarationBlock` for declarations, and descriptor-block data types for at-rule descriptors. It also imports descriptor metadata and `parse_descriptor`, connecting descriptor grammar to the stylesheet parser. [Libraries/LibWeb/Rust/src/css/parser/syntax_parser.rs:14-19](), [Libraries/LibWeb/Rust/src/css/parser/syntax_parser.rs:34-35]()

At the C++ CSSOM boundary, `CSSStyleProperties` stores a `RustDeclarationBlock`. Its creation paths distinguish ordinary declarations, resolved computed styles, and element inline styles. The computed-style case is marked computed and read-only; the inline-style case is not read-only and retains an owner element. [Libraries/LibWeb/CSS/CSSStyleProperties.cpp:46-60](), [Libraries/LibWeb/CSS/CSSStyleProperties.cpp:63-87]()

Sources: [Libraries/LibWeb/Rust/src/css/parser/syntax_parser.rs:14-19](), [Libraries/LibWeb/Rust/src/css/parser/syntax_parser.rs:34-35](), [Libraries/LibWeb/CSS/CSSStyleProperties.cpp:46-87]()

---

## 4. StyleValueData and C++ StyleValue Mirror

Rust owns the data for C++ `StyleValue` subclasses. The `StyleValueData` layout is exposed to C++ through cbindgen, so hot accessors can read fields inline rather than making an FFI call for each access. The Rust module imports the shared `StyleValueArc` ownership machinery and defines payload-oriented style-value data. [Libraries/LibWeb/Rust/src/css/style_value.rs:7-15]()

Value parsing uses `StyleValueData`, payload types, and retained values as its output representation. The C++ `StyleComputer` includes the Rust style-value FFI interface alongside C++ style-value subclasses, establishing the bridge between Rust-owned data and the C++ style layer. [Libraries/LibWeb/Rust/src/css/parser/value_parser.rs:53-64](), [Libraries/LibWeb/CSS/StyleComputer.cpp:56-75](), [Libraries/LibWeb/CSS/StyleComputer.cpp:101-102]()

**Diagram: Natural-language value ownership mapped to code entities**

```mermaid
flowchart LR
    CppSubclass["C++ StyleValue subclass"] --> SharedOwner["StyleValueArc"]
    SharedOwner --> RustData["Rust StyleValueData"]
    RustData --> Payloads["StyleValue payload types"]
    CppBridge["StyleValueRustFFI"] --> RustData
```

Sources: [Libraries/LibWeb/Rust/src/css/style_value.rs:7-15](), [Libraries/LibWeb/Rust/src/css/parser/value_parser.rs:53-64](), [Libraries/LibWeb/CSS/StyleComputer.cpp:56-75](), [Libraries/LibWeb/CSS/StyleComputer.cpp:101-102]()

The Rust style-value module also handles unresolved values containing substitutions. It recognizes valid `var()` arguments, separates variable references from surrounding component-value text, and recursively handles functions and simple blocks when reifying unresolved segments. [Libraries/LibWeb/Rust/src/css/style_value.rs:31-37](), [Libraries/LibWeb/Rust/src/css/style_value.rs:78-91](), [Libraries/LibWeb/Rust/src/css/style_value.rs:94-139]()

---

## 5. Calc() Trees and Numeric Types

The Rust `calc.rs` module describes a calculation-tree data model intended to mirror C++ calculation nodes. Its module documentation explicitly says that the Rust model is being introduced alongside the C++ tree and that nothing constructs these nodes yet; FFI construction is to follow with the C++ staging. [Libraries/LibWeb/Rust/src/css/calc.rs:7-14]()

The numeric leaf type, `CalcNumericValue`, represents number, angle, flex, frequency, length, percentage, resolution, and time values. `CalcNumericType` tracks numeric-type exponents for base types and an optional percent hint, and implements typed numeric algebra such as `added_to`. [Libraries/LibWeb/Rust/src/css/calc.rs:31-67](), [Libraries/LibWeb/Rust/src/css/calc.rs:73-84](), [Libraries/LibWeb/Rust/src/css/calc.rs:146-160]()

The value parser imports `parse_a_calc_function_node` and uses style-value calculation payload types, connecting CSS value parsing to calculation parsing and representation. The available code establishes this parser connection, but does not establish that the Rust calculation tree is already constructed by it. [Libraries/LibWeb/Rust/src/css/parser/value_parser.rs:28-29](), [Libraries/LibWeb/Rust/src/css/parser/value_parser.rs:53-57]()

Sources: [Libraries/LibWeb/Rust/src/css/calc.rs:7-14](), [Libraries/LibWeb/Rust/src/css/calc.rs:31-84](), [Libraries/LibWeb/Rust/src/css/calc.rs:146-160](), [Libraries/LibWeb/Rust/src/css/parser/value_parser.rs:28-29]()

---

## 6. Color Parsing, Resolution, and Interpolation

The value parser imports `parse_color_value` and `is_color_function_name` from the Rust color parser, and imports `ColorFunctionPayload` among its style-value payloads. This locates color parsing within the Rust value-parser dispatch and its style-value representation. [Libraries/LibWeb/Rust/src/css/parser/value_parser.rs:28-30](), [Libraries/LibWeb/Rust/src/css/parser/value_parser.rs:53-57]()

The Rust animation module imports color-related payload types, including `ColorFunctionPayload` and `ColorBase`, in its animation-value implementation. The available excerpt establishes that color values participate in the animation subsystem’s style-value data model, but does not expose the color-resolution or interpolation algorithms themselves. [Libraries/LibWeb/Rust/src/css/animation.rs:12-18](), [Libraries/LibWeb/Rust/src/css/animation.rs:23-33]()

Sources: [Libraries/LibWeb/Rust/src/css/parser/value_parser.rs:28-30](), [Libraries/LibWeb/Rust/src/css/parser/value_parser.rs:53-57](), [Libraries/LibWeb/Rust/src/css/animation.rs:12-18](), [Libraries/LibWeb/Rust/src/css/animation.rs:23-33]()

---

## 7. Serialization via TextSink

Rust serialization converts style values to text without crossing the FFI boundary for each component. `TextSink` starts with ASCII byte storage and promotes to UTF-16 when a non-ASCII code unit is appended. It can then produce an `ak::Utf16String` or UTF-16 units. [Libraries/LibWeb/Rust/src/css/serialize.rs:7-11](), [Libraries/LibWeb/Rust/src/css/serialize.rs:104-109](), [Libraries/LibWeb/Rust/src/css/serialize.rs:142-184]()

Serialization supports `Normal`, `ResolvedValue`, and `ResolvedValueForReparse` modes. The latter modes are treated as resolved; `ResolvedValueForReparse` additionally preserves numeric values. The module also exports declaration-block serialization and shorthand-value reconstruction helpers. [Libraries/LibWeb/Rust/src/css/serialize.rs:25-31](), [Libraries/LibWeb/Rust/src/css/serialize.rs:39-64]()

**Diagram: `TextSink` storage promotion and output**

```mermaid
flowchart TD
    Values["StyleValueData or component values"] --> Serializer["serialize.rs"]
    Serializer --> Sink["TextSink"]
    Sink --> Ascii["ASCII Vec<u8>"]
    Ascii -->|"non-ASCII code unit"| Promote["promote_to_utf16"]
    Promote --> Utf16["UTF-16 Vec<u16>"]
    Ascii --> Output["into_utf16_string"]
    Utf16 --> Output
    Output --> String["ak::Utf16String"]
```

Sources: [Libraries/LibWeb/Rust/src/css/serialize.rs:7-11](), [Libraries/LibWeb/Rust/src/css/serialize.rs:104-109](), [Libraries/LibWeb/Rust/src/css/serialize.rs:142-184]()

---

## 8. CSSStyleProperties and CSSOM Integration

`CSSStyleProperties` is the C++ CSSOM declaration object backed by `RustDeclarationBlock`. It has separate factories for declared style, resolved computed style, and an element’s inline style. A resolved style is created with the computed and read-only flags set; an inline style is associated with its owner element. [Libraries/LibWeb/CSS/CSSStyleProperties.cpp:46-60](), [Libraries/LibWeb/CSS/CSSStyleProperties.cpp:63-87]()

For computed custom-property names, `CSSStyleProperties::computed_custom_property_names()` updates style for the owner element, reads its custom-property data, and checks the custom-property registration generation before reusing its cached names. It includes valid values from element custom-property data and registered properties with valid initial values. [Libraries/LibWeb/CSS/CSSStyleProperties.cpp:128-150]()

**Diagram: CSSOM declaration objects and computed-style update path**

```mermaid
flowchart LR
    CSSOM["CSSStyleProperties"] --> DeclarationBlock["RustDeclarationBlock"]
    CSSOM -->|"computed custom-property names"| Owner["owner_node"]
    Owner --> Update["Document::update_style_for_element"]
    Update --> PropertyData["custom_property_data"]
    PropertyData --> Names["computed custom-property name cache"]
```

Sources: [Libraries/LibWeb/CSS/CSSStyleProperties.cpp:46-60](), [Libraries/LibWeb/CSS/CSSStyleProperties.cpp:63-87](), [Libraries/LibWeb/CSS/CSSStyleProperties.cpp:128-150]()

---

