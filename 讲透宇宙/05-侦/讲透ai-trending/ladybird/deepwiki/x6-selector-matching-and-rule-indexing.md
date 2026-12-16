<!-- source: DeepWiki mcp.deepwiki.com · repo LadybirdBrowser/ladybird · extra page Selector Matching and Rule Indexing · fetched 2026-12-07 -->

# Selector Matching and Rule Indexing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Libraries/LibWeb/CSS/Default.css](Libraries/LibWeb/CSS/Default.css)
- [Libraries/LibWeb/CSS/Invalidation/FormControlInvalidator.cpp](Libraries/LibWeb/CSS/Invalidation/FormControlInvalidator.cpp)
- [Libraries/LibWeb/CSS/Invalidation/FormControlInvalidator.h](Libraries/LibWeb/CSS/Invalidation/FormControlInvalidator.h)
- [Libraries/LibWeb/CSS/PseudoClasses.json](Libraries/LibWeb/CSS/PseudoClasses.json)
- [Libraries/LibWeb/CSS/SelectorMatching.cpp](Libraries/LibWeb/CSS/SelectorMatching.cpp)
- [Libraries/LibWeb/CSS/SelectorMatching.h](Libraries/LibWeb/CSS/SelectorMatching.h)
- [Libraries/LibWeb/DOM/ElementRareData.h](Libraries/LibWeb/DOM/ElementRareData.h)
- [Libraries/LibWeb/DOM/QualifiedName.cpp](Libraries/LibWeb/DOM/QualifiedName.cpp)
- [Libraries/LibWeb/DOM/QualifiedName.h](Libraries/LibWeb/DOM/QualifiedName.h)
- [Libraries/LibWeb/HTML/HTMLDataListElement.cpp](Libraries/LibWeb/HTML/HTMLDataListElement.cpp)
- [Libraries/LibWeb/HTML/HTMLDataListElement.h](Libraries/LibWeb/HTML/HTMLDataListElement.h)
- [Libraries/LibWeb/MathML/Default.css](Libraries/LibWeb/MathML/Default.css)
- [Libraries/LibWeb/Rust/src/css/style/compiler.rs](Libraries/LibWeb/Rust/src/css/style/compiler.rs)
- [Libraries/LibWeb/Rust/src/css/style/component_matching.rs](Libraries/LibWeb/Rust/src/css/style/component_matching.rs)
- [Libraries/LibWeb/Rust/src/css/style/element_host_facts.rs](Libraries/LibWeb/Rust/src/css/style/element_host_facts.rs)
- [Libraries/LibWeb/Rust/src/css/style/index.rs](Libraries/LibWeb/Rust/src/css/style/index.rs)
- [Libraries/LibWeb/Rust/src/css/style/pipeline/pending_inputs.rs](Libraries/LibWeb/Rust/src/css/style/pipeline/pending_inputs.rs)
- [Libraries/LibWeb/Rust/src/css/style/pipeline/projection.rs](Libraries/LibWeb/Rust/src/css/style/pipeline/projection.rs)
- [Libraries/LibWeb/Rust/src/css/style/pipeline/projection/writer.rs](Libraries/LibWeb/Rust/src/css/style/pipeline/projection/writer.rs)
- [Libraries/LibWeb/Rust/src/css/style/projection_writes.rs](Libraries/LibWeb/Rust/src/css/style/projection_writes.rs)
- [Libraries/LibWeb/Rust/src/css/style/selector.rs](Libraries/LibWeb/Rust/src/css/style/selector.rs)
- [Libraries/LibWeb/Rust/src/css/style/selector_evaluation.rs](Libraries/LibWeb/Rust/src/css/style/selector_evaluation.rs)
- [Libraries/LibWeb/Rust/src/painting/hit_test/items.rs](Libraries/LibWeb/Rust/src/painting/hit_test/items.rs)
- [Libraries/LibWeb/Rust/src/painting/paintable_geometry.rs](Libraries/LibWeb/Rust/src/painting/paintable_geometry.rs)
- [Libraries/LibWeb/Rust/src/painting/record/svg_resources.rs](Libraries/LibWeb/Rust/src/painting/record/svg_resources.rs)
- [Tests/LibWeb/Layout/expected/block-input-avoids-floats.txt](Tests/LibWeb/Layout/expected/block-input-avoids-floats.txt)
- [Tests/LibWeb/Layout/expected/css-line-height-zero.txt](Tests/LibWeb/Layout/expected/css-line-height-zero.txt)
- [Tests/LibWeb/Layout/expected/element-use-pseudo-element.txt](Tests/LibWeb/Layout/expected/element-use-pseudo-element.txt)
- [Tests/LibWeb/Layout/expected/form-controls-generate-no-before-and-after.txt](Tests/LibWeb/Layout/expected/form-controls-generate-no-before-and-after.txt)
- [Tests/LibWeb/Layout/expected/input-range-datalist-ticks-attribute-changes.txt](Tests/LibWeb/Layout/expected/input-range-datalist-ticks-attribute-changes.txt)
- [Tests/LibWeb/Layout/expected/input-range-datalist-ticks-option-changes.txt](Tests/LibWeb/Layout/expected/input-range-datalist-ticks-option-changes.txt)
- [Tests/LibWeb/Layout/expected/input-range-datalist-ticks.txt](Tests/LibWeb/Layout/expected/input-range-datalist-ticks.txt)
- [Tests/LibWeb/Layout/expected/input-range-stretch-in-grid.txt](Tests/LibWeb/Layout/expected/input-range-stretch-in-grid.txt)
- [Tests/LibWeb/Layout/expected/input-range.txt](Tests/LibWeb/Layout/expected/input-range.txt)
- [Tests/LibWeb/Layout/expected/range-input-thumb-centered-with-appearance-none.txt](Tests/LibWeb/Layout/expected/range-input-thumb-centered-with-appearance-none.txt)
- [Tests/LibWeb/Layout/expected/tree-builder/svg-text-tspan-textpath.txt](Tests/LibWeb/Layout/expected/tree-builder/svg-text-tspan-textpath.txt)
- [Tests/LibWeb/Layout/expected/tree-builder/whitespace-in-svg-text-and-textpath.txt](Tests/LibWeb/Layout/expected/tree-builder/whitespace-in-svg-text-and-textpath.txt)
- [Tests/LibWeb/Layout/input/block-input-avoids-floats.html](Tests/LibWeb/Layout/input/block-input-avoids-floats.html)
- [Tests/LibWeb/Layout/input/input-range-datalist-ticks-attribute-changes.html](Tests/LibWeb/Layout/input/input-range-datalist-ticks-attribute-changes.html)
- [Tests/LibWeb/Layout/input/input-range-datalist-ticks-option-changes.html](Tests/LibWeb/Layout/input/input-range-datalist-ticks-option-changes.html)
- [Tests/LibWeb/Layout/input/input-range-datalist-ticks.html](Tests/LibWeb/Layout/input/input-range-datalist-ticks.html)
- [Tests/LibWeb/Layout/input/range-input-thumb-centered-with-appearance-none.html](Tests/LibWeb/Layout/input/range-input-thumb-centered-with-appearance-none.html)
- [Tests/LibWeb/Ref/expected/input/range-thumb-under-positioned-overlay-ref.html](Tests/LibWeb/Ref/expected/input/range-thumb-under-positioned-overlay-ref.html)
- [Tests/LibWeb/Ref/expected/svg-text-on-path-tspan-fill-ref.html](Tests/LibWeb/Ref/expected/svg-text-on-path-tspan-fill-ref.html)
- [Tests/LibWeb/Ref/expected/wpt-import/mathml/relations/html5-tree/link-color-001-ref.html](Tests/LibWeb/Ref/expected/wpt-import/mathml/relations/html5-tree/link-color-001-ref.html)
- [Tests/LibWeb/Ref/input/range-thumb-under-positioned-overlay.html](Tests/LibWeb/Ref/input/range-thumb-under-positioned-overlay.html)
- [Tests/LibWeb/Ref/input/svg-text-on-path-tspan-fill.html](Tests/LibWeb/Ref/input/svg-text-on-path-tspan-fill.html)
- [Tests/LibWeb/Ref/input/wpt-import/mathml/relations/html5-tree/link-color-001.html](Tests/LibWeb/Ref/input/wpt-import/mathml/relations/html5-tree/link-color-001.html)
- [Tests/LibWeb/Screenshot/expected/meter.png](Tests/LibWeb/Screenshot/expected/meter.png)
- [Tests/LibWeb/Screenshot/input/meter.html](Tests/LibWeb/Screenshot/input/meter.html)
- [Tests/LibWeb/Text/expected/SVG/text-hit-test-by-character-cells.txt](Tests/LibWeb/Text/expected/SVG/text-hit-test-by-character-cells.txt)
- [Tests/LibWeb/Text/expected/css/has-walk-folds-the-case-of-class-keys-in-quirks-mode.txt](Tests/LibWeb/Text/expected/css/has-walk-folds-the-case-of-class-keys-in-quirks-mode.txt)
- [Tests/LibWeb/Text/expected/css/has-walk-skips-subtrees-that-carry-no-key.txt](Tests/LibWeb/Text/expected/css/has-walk-skips-subtrees-that-carry-no-key.txt)
- [Tests/LibWeb/Text/expected/css/style-engine/live-state-facts.txt](Tests/LibWeb/Text/expected/css/style-engine/live-state-facts.txt)
- [Tests/LibWeb/Text/expected/css/style-memory/bytes-per-animated-element.txt](Tests/LibWeb/Text/expected/css/style-memory/bytes-per-animated-element.txt)
- [Tests/LibWeb/Text/expected/css/style-memory/bytes-per-element-by-owner.txt](Tests/LibWeb/Text/expected/css/style-memory/bytes-per-element-by-owner.txt)
- [Tests/LibWeb/Text/expected/css/style-memory/bytes-per-element-reading-style-text.txt](Tests/LibWeb/Text/expected/css/style-memory/bytes-per-element-reading-style-text.txt)
- [Tests/LibWeb/Text/expected/file-selector-button-own-font.txt](Tests/LibWeb/Text/expected/file-selector-button-own-font.txt)
- [Tests/LibWeb/Text/expected/file-selector-button-states.txt](Tests/LibWeb/Text/expected/file-selector-button-states.txt)
- [Tests/LibWeb/Text/expected/wpt-import/mathml/relations/html5-tree/anchor-visited-privacy.txt](Tests/LibWeb/Text/expected/wpt-import/mathml/relations/html5-tree/anchor-visited-privacy.txt)
- [Tests/LibWeb/Text/expected/wpt-import/mathml/relations/html5-tree/canvas-visited-privacy.txt](Tests/LibWeb/Text/expected/wpt-import/mathml/relations/html5-tree/canvas-visited-privacy.txt)
- [Tests/LibWeb/Text/expected/wpt-import/picture-in-picture/css-selector.txt](Tests/LibWeb/Text/expected/wpt-import/picture-in-picture/css-selector.txt)
- [Tests/LibWeb/Text/expected/wpt-import/picture-in-picture/shadow-dom.txt](Tests/LibWeb/Text/expected/wpt-import/picture-in-picture/shadow-dom.txt)
- [Tests/LibWeb/Text/input/SVG/text-hit-test-by-character-cells.html](Tests/LibWeb/Text/input/SVG/text-hit-test-by-character-cells.html)
- [Tests/LibWeb/Text/input/css/has-walk-folds-the-case-of-class-keys-in-quirks-mode.html](Tests/LibWeb/Text/input/css/has-walk-folds-the-case-of-class-keys-in-quirks-mode.html)
- [Tests/LibWeb/Text/input/css/has-walk-skips-subtrees-that-carry-no-key.html](Tests/LibWeb/Text/input/css/has-walk-skips-subtrees-that-carry-no-key.html)
- [Tests/LibWeb/Text/input/css/style-memory/bytes-per-animated-element.html](Tests/LibWeb/Text/input/css/style-memory/bytes-per-animated-element.html)
- [Tests/LibWeb/Text/input/css/style-memory/bytes-per-element-by-owner.html](Tests/LibWeb/Text/input/css/style-memory/bytes-per-element-by-owner.html)
- [Tests/LibWeb/Text/input/css/style-memory/bytes-per-element-reading-style-text.html](Tests/LibWeb/Text/input/css/style-memory/bytes-per-element-reading-style-text.html)
- [Tests/LibWeb/Text/input/file-selector-button-own-font.html](Tests/LibWeb/Text/input/file-selector-button-own-font.html)
- [Tests/LibWeb/Text/input/file-selector-button-states.html](Tests/LibWeb/Text/input/file-selector-button-states.html)
- [Tests/LibWeb/Text/input/wpt-import/mathml/relations/html5-tree/anchor-visited-privacy.html](Tests/LibWeb/Text/input/wpt-import/mathml/relations/html5-tree/anchor-visited-privacy.html)
- [Tests/LibWeb/Text/input/wpt-import/picture-in-picture/css-selector.html](Tests/LibWeb/Text/input/wpt-import/picture-in-picture/css-selector.html)

</details>



## Purpose and scope

This page describes the selector-matching facilities visible in the supplied code: the Rust style matcher’s scratch state, selector-tree abstraction, feature keys, projected style-node facts, C++ pseudo-class helpers, and the beginning of the user-agent stylesheet. The supplied files do not show the selector parser, compiled rule-index implementation, `SelectorQuery` class, or the rest of `Default.css`; those details are therefore not inferred here.

Sources: [Libraries/LibWeb/Rust/src/css/style/selector.rs:7-19](), [Libraries/LibWeb/Rust/src/css/style/selector_evaluation.rs:7-15](), [Libraries/LibWeb/Rust/src/css/style/index.rs:7-10](), [Libraries/LibWeb/Rust/src/css/style/pipeline/projection.rs:7-28](), [Libraries/LibWeb/CSS/SelectorMatching.cpp:32-34](), [Libraries/LibWeb/CSS/Default.css:1-9]()

---

## Selector representation and matching context

The Rust style matcher represents selector-related state in `css/style/selector.rs` and defines the interface against which selectors are evaluated in `css/style/selector_evaluation.rs`. The evaluator operates on a `SelectorTree` and a `SelectorSubject`: the subject provides the nodes and facts to test, while the tree provides relationships such as parent, sibling, child, and shadow-root links. The module documentation distinguishes the style engine’s subject, which reads its own storage, from a DOM-query subject, which reads the live DOM. It also states that the matching rules reside in the evaluator, so different subjects can provide different storage without changing selector meaning. [Libraries/LibWeb/Rust/src/css/style/selector_evaluation.rs:7-15]()

The supplied excerpts do not include selector parser definitions or the complete selector AST. They do show several structures used during matching:

| Type | Role shown in the supplied code |
|---|---|
| `SelectorTree` | Provides tree relationships, shadow-root and host lookup, and optional pseudo-element backing-element lookup. [Libraries/LibWeb/Rust/src/css/style/selector_evaluation.rs:90-127]() |
| `SelectorSubject` | The evaluator’s subject abstraction; the excerpt identifies it but does not include its full definition. [Libraries/LibWeb/Rust/src/css/style/selector_evaluation.rs:7-8]() |
| `SelectorEvaluator` | The shared evaluator for matching against subjects; the excerpt identifies it but does not include its full definition. [Libraries/LibWeb/Rust/src/css/style/selector_evaluation.rs:7-15]() |
| `StyleNodeID` | A style-tree node identity used by matcher scratch state and feature projection. [Libraries/LibWeb/Rust/src/css/style/selector.rs:17-19](), [Libraries/LibWeb/Rust/src/css/style/index.rs:12-17]() |
| `MatchScratch` | Caller-owned scratch for an evaluator, including sibling geometry and memoized relative-selector answers. [Libraries/LibWeb/Rust/src/css/style/selector.rs:173-182]() |
| `NthPosition` | Encodes an `an+b` positional test using `step`, `offset`, `from_end`, and `of_type`. [Libraries/LibWeb/Rust/src/css/style/selector.rs:22-31]() |
| `RelativeAxis` | Describes the candidate traversal axis for relative selectors such as `:has()`. [Libraries/LibWeb/Rust/src/css/style/selector.rs:33-48]() |
| `Incomplete` | Represents an evaluation that cannot answer exactly because required style-node facts are missing. [Libraries/LibWeb/Rust/src/css/style/selector.rs:50-56]() |

### From DOM/tree facts to selector evaluation

The projection layer presents element facts and tree links to style readers through rows addressed by element slot. Its documentation describes copy-on-write row storage and transaction barriers: readers see the last committed generation, while a transaction retains the prior generation for invalidation comparisons. [Libraries/LibWeb/Rust/src/css/style/pipeline/projection.rs:7-28]()

**Diagram: Selector evaluation, from system concepts to code entities**

```mermaid
flowchart LR
    DOM["DOM query subject reads live DOM"] --> SUBJECT["SelectorSubject"]
    STYLE["Style engine subject reads style storage"] --> SUBJECT
    SUBJECT --> EVALUATOR["SelectorEvaluator"]
    EVALUATOR --> TREE["SelectorTree"]
    TREE --> REL["parent / sibling / child / shadow-root relations"]
    EVALUATOR --> SCRATCH["MatchScratch"]
    SCRATCH --> POSITION["SiblingSequenceGeometry / NthPosition"]
    SCRATCH --> RELANSWER["relative_answers"]
```

Sources: [Libraries/LibWeb/Rust/src/css/style/selector_evaluation.rs:7-15](), [Libraries/LibWeb/Rust/src/css/style/selector_evaluation.rs:90-127](), [Libraries/LibWeb/Rust/src/css/style/selector.rs:22-48](), [Libraries/LibWeb/Rust/src/css/style/selector.rs:120-182]()

---

## Feature keys and selector dispatch facts

`StyleAtomID` is a document-local identity for an interned selector-mentioned feature. `LocalFeatureKey` identifies the local fact being described: the element’s tag name, folded tag name, ID, class membership, shadow part, custom state, emptiness, an attribute, language, directionality, heading level, or part exposure. [Libraries/LibWeb/Rust/src/css/style/index.rs:12-17](), [Libraries/LibWeb/Rust/src/css/style/index.rs:36-77]()

A `FeatureValue` distinguishes absence, presence without an interned payload, a changed value, an interned atom, and a numeric value. The distinction between `Present` and `ChangedValue` allows a value change to remain observable even where the feature is present before and after. [Libraries/LibWeb/Rust/src/css/style/index.rs:79-101]()

`StateSet` packs boolean element or document-state facts into a `u64`; its methods enumerate, test, insert, and remove facts. The source describes it as covering every boolean pseudo-class the parser can produce. [Libraries/LibWeb/Rust/src/css/style/index.rs:104-138]()

`AttributeFact` stores interned name and value atom IDs. `AttributeNameForms` stores the local, folded-name, and folded-local forms used for attribute-name matching. [Libraries/LibWeb/Rust/src/css/style/index.rs:140-170]()

| Fact category | `LocalFeatureKey` variant | Notes |
|---|---|---|
| Element name | `TagName`, `FoldedTagName` | Folded form is recorded when it differs from the original name. [Libraries/LibWeb/Rust/src/css/style/index.rs:41-47]() |
| ID and class | `Id`, `Class(StyleAtomID)` | Class membership is keyed by an atom. [Libraries/LibWeb/Rust/src/css/style/index.rs:48-52]() |
| Shadow/custom state | `Part`, `CustomState(StyleAtomID)`, `PartExposure` | `CustomState` is used by `:state()`; part exposure tracks the outermost host scope that can address the element. [Libraries/LibWeb/Rust/src/css/style/index.rs:53-56](), [Libraries/LibWeb/Rust/src/css/style/index.rs:70-76]() |
| Structure and attributes | `Emptiness`, `Attribute(StyleAtomID)` | Attribute presence and value share one key so a consumer cannot process one while missing the other. [Libraries/LibWeb/Rust/src/css/style/index.rs:36-39](), [Libraries/LibWeb/Rust/src/css/style/index.rs:57-60]() |
| Resolved element characteristics | `Language`, `Directionality`, `HeadingLevel` | These correspond to facts read by `:lang()`, `:dir()`, and `:heading()` respectively. [Libraries/LibWeb/Rust/src/css/style/index.rs:61-69]() |

Sources: [Libraries/LibWeb/Rust/src/css/style/index.rs:12-17](), [Libraries/LibWeb/Rust/src/css/style/index.rs:36-101](), [Libraries/LibWeb/Rust/src/css/style/index.rs:104-170]()

---

## Relative selectors, positional tests, and matcher scratch

`RelativeAxis` names six traversal modes: descendants, children, the next sibling, following siblings, the subtree of the next sibling, and the subtrees of following siblings. The latter two support cases where a relative-selector witness is nested under a sibling rather than being the sibling itself. [Libraries/LibWeb/Rust/src/css/style/selector.rs:33-48]()

`walk_relative_axis` uses these axes to visit candidate witnesses in tree order. Its subtree walk uses `holds_below` to decide whether to descend into a node’s subtree or skip to the next node after that subtree. For sibling-based axes it can inspect only the next sibling or continue across following siblings; for subtree axes it walks within the applicable sibling subtree. [Libraries/LibWeb/Rust/src/css/style/selector_evaluation.rs:26-88]()

Positional matching uses `NthPosition` for `an+b` tests and `SiblingSequenceGeometry` to retain sibling sequences and node membership. `sibling_positions` derives one-based positions from the start and end of a sequence. `PositionalIndexPolicy` distinguishes memoizing all positional answers from indexing only stepped tests without memoization; the comments explain the trade-off between whole-sequence indexing and bounded tests such as `:first-child`. [Libraries/LibWeb/Rust/src/css/style/selector.rs:22-31](), [Libraries/LibWeb/Rust/src/css/style/selector.rs:58-70](), [Libraries/LibWeb/Rust/src/css/style/selector.rs:120-170]()

`MatchScratch` is caller-owned and lent exclusively to one evaluator at a time. The shown fields include sibling geometry, type positions, cached relative answers, and a relative-walk counter. [Libraries/LibWeb/Rust/src/css/style/selector.rs:173-182]()

**Diagram: Relative selector and positional matching operations**

```mermaid
flowchart TD
    REQUEST["Selector asks for a relative or positional test"] --> AXIS["RelativeAxis"]
    AXIS --> WALK["walk_relative_axis"]
    WALK --> TREE["SelectorTree relationships"]
    WALK --> WITNESS["visit candidate witness"]
    WITNESS --> EVAL["SelectorEvaluator checks candidate"]
    REQUEST --> NTH["NthPosition"]
    NTH --> GEOMETRY["SiblingSequenceGeometry"]
    GEOMETRY --> POSITIONS["sibling_positions"]
    EVAL --> SCRATCH["MatchScratch caches reusable answers"]
```

Sources: [Libraries/LibWeb/Rust/src/css/style/selector.rs:22-48](), [Libraries/LibWeb/Rust/src/css/style/selector.rs:120-182](), [Libraries/LibWeb/Rust/src/css/style/selector_evaluation.rs:26-88]()

---

## Projection and incomplete evaluations

The style projection is the representation through which the style engine reads element facts and links. A row contains the local facts and links for one element; rows are held in a `CowColumn`, whose chunks are shared until written, while variable-length row facts use shared `Arc` slices. [Libraries/LibWeb/Rust/src/css/style/pipeline/projection.rs:7-15]()

Writes arrive before the transaction that commits them. At transaction barriers, the projection publishes rows so readers see the facts and links from the committed generation. The previous committed generation remains available while a transaction is taken, allowing invalidation to compare before-and-after facts and relations. [Libraries/LibWeb/Rust/src/css/style/pipeline/projection.rs:17-28]()

Matching can return `Incomplete::MissingFacts(StyleNodeID)` when the fact batch does not cover a style node the evaluation needs to read. The source explicitly says this is not a negative match: the caller must widen the batch or ask a different question. [Libraries/LibWeb/Rust/src/css/style/selector.rs:50-56]()

**Diagram: Projection publication and matching input**

```mermaid
flowchart LR
    WRITES["host writes facts and links"] --> PROJECTION["pipeline::projection"]
    PROJECTION --> BARRIER["transaction barrier"]
    BARRIER --> COMMITTED["committed row generation"]
    COMMITTED --> SUBJECT["style SelectorSubject"]
    SUBJECT --> EVALUATOR["SelectorEvaluator"]
    EVALUATOR --> ANSWER["exact match result"]
    EVALUATOR --> MISSING["Incomplete::MissingFacts"]
    MISSING --> WIDEN["caller widens fact batch or asks another question"]
```

Sources: [Libraries/LibWeb/Rust/src/css/style/pipeline/projection.rs:7-28](), [Libraries/LibWeb/Rust/src/css/style/selector.rs:50-56]()

---

## Pseudo-classes and pseudo-elements

The Rust feature model associates some selector tests with explicit facts: `CustomState` is used by `:state()`, `Language` by `:lang()`, `Directionality` by `:dir()`, and `HeadingLevel` by `:heading()`. The excerpts do not provide a complete inventory of pseudo-class parsing or evaluation. [Libraries/LibWeb/Rust/src/css/style/index.rs:53-69]()

The C++ `SelectorMatching.cpp` contains helpers that evaluate several HTML-facing pseudo-classes against live DOM and element state:

- `matches_hover_pseudo_class` starts from the document’s hovered node, walks flat-tree parents, rejects disconnected nodes, and stops at the document or a rendered top-layer boundary. [Libraries/LibWeb/CSS/SelectorMatching.cpp:34-53]()
- `matches_indeterminate_pseudo_class` handles checkbox inputs that are indeterminate and not switches, and progress elements without a `value` attribute. The code marks the radio-button-group case as a FIXME. [Libraries/LibWeb/CSS/SelectorMatching.cpp:55-76]()
- `matches_read_write_pseudo_class` checks mutable, enabled input and textarea elements and otherwise checks whether the element is editable or an editing host. [Libraries/LibWeb/CSS/SelectorMatching.cpp:78-92]()
- `matches_open_state_pseudo_class` handles open `details` and `dialog` elements, open select drop-downs, and open input pickers. [Libraries/LibWeb/CSS/SelectorMatching.cpp:94-114]()
- `element_is_default` recognizes a form’s default submit button, checked inputs where checkedness applies, and selected options. [Libraries/LibWeb/CSS/SelectorMatching.cpp:116-134]()
- `element_is_modal` checks whether an element is a modal dialog; the implementation notes fullscreen support as a FIXME. [Libraries/LibWeb/CSS/SelectorMatching.cpp:136-141]()

For pseudo-elements, the Rust `SelectorTree` interface has hooks for recognizing whether an element backs a host’s element-backed pseudo-element and for finding the backing element within a shadow tree. The supplied excerpt does not show the full pseudo-element matching implementation. [Libraries/LibWeb/Rust/src/css/style/selector_evaluation.rs:111-127]()

Sources: [Libraries/LibWeb/Rust/src/css/style/index.rs:53-69](), [Libraries/LibWeb/CSS/SelectorMatching.cpp:34-141](), [Libraries/LibWeb/Rust/src/css/style/selector_evaluation.rs:111-127]()

---

## DOM queries and `SelectorQuery`

The supplied Rust evaluator documentation identifies a DOM-query subject that reads the live DOM and states that the same evaluator rules are used for different subjects. This establishes the shared matching abstraction, but the supplied files do not include `SelectorQuery`, its C++ call sites, query caching, or the implementation of `querySelector` and `querySelectorAll`. [Libraries/LibWeb/Rust/src/css/style/selector_evaluation.rs:7-15]()

The `SelectorTree` interface includes the relationship operations a subject needs to support tree traversal, along with shadow-root and host relationships. The excerpt does not establish how a DOM query constructs that subject, compiles query text, or traverses its query root. [Libraries/LibWeb/Rust/src/css/style/selector_evaluation.rs:90-109]()

Sources: [Libraries/LibWeb/Rust/src/css/style/selector_evaluation.rs:7-15](), [Libraries/LibWeb/Rust/src/css/style/selector_evaluation.rs:90-109]()

---

## Compiled rule index and bucketing

The supplied files do not include the compiled rule-index implementation, its data structures, or the code that dispatches candidate rules to elements. The feature-key definitions show the kinds of element facts available for matching and routing, but do not establish how rules are compiled, indexed, or ranked. [Libraries/LibWeb/Rust/src/css/style/index.rs:36-77]()

Sources: [Libraries/LibWeb/Rust/src/css/style/index.rs:36-77]()

---

## Default user-agent stylesheet (`Default.css`)

`Libraries/LibWeb/CSS/Default.css` identifies itself as LibWeb’s default user-agent stylesheet. Its opening comment says that the file begins with ad-hoc custom rules, followed by rules from the HTML specification. It declares an `html` namespace prefix for the XHTML namespace and explains that the declaration is placed before other rules because `@namespace` must come first. [Libraries/LibWeb/CSS/Default.css:1-9]()

The supplied portion defines baseline document and control styling:

| Area | Rules visible in the supplied portion |
|---|---|
| Document defaults | `html` uses a serif font; `body` has an 8px margin; `center` uses `-webkit-center` alignment; `blink` is inline; and `label` uses a default cursor. [Libraries/LibWeb/CSS/Default.css:11-29]() |
| Form-control typography | `input`, `textarea`, `select`, and `button` use a fixed `13.333333px system-ui` font. [Libraries/LibWeb/CSS/Default.css:31-34]() |
| Text-entry controls | The shown selector gives qualifying inputs and textareas an inset border, padding, text cursor, and field colors; a nested `&:disabled` rule changes the text color. [Libraries/LibWeb/CSS/Default.css:36-50]() |
| Textareas | `textarea` receives its own border and padding, inline-block display, overflow handling, monospace family and fixed size, resize behavior, and `overflow-wrap: break-word`. [Libraries/LibWeb/CSS/Default.css:52-63]() |
| Placeholder text | Input and textarea placeholders use `GrayText` and `initial` line height. [Libraries/LibWeb/CSS/Default.css:65-68]() |
| Buttons and select controls | The shown rule sets padding, button-face background, outset border, button text color, and nested hover, active-hover, and disabled states. [Libraries/LibWeb/CSS/Default.css:70-89]() |
| List-box selects | A multiple or larger-size select receives field colors and list-box-specific padding and alignment; hover states retain the field background. [Libraries/LibWeb/CSS/Default.css:91-103]() |
| Color and file controls | The shown rules style file-selector-button states and give color inputs and selects borders and padding; the color input also receives dimensions and shadow-tree swatch styling. [Libraries/LibWeb/CSS/Default.css:105-141]() |
| Range, meter, and progress | The shown rules define custom slider and meter/progress track and fill pseudo-elements, including disabled and value-state styling. [Libraries/LibWeb/CSS/Default.css:151-248]() |
| Progress animation | The excerpt defines `-ua-progress-indeterminate` and animates the fill from `translateX(0)` to `translateX(400%)`. [Libraries/LibWeb/CSS/Default.css:242-257]() |

The provided stylesheet excerpt ends at line 259, where a comment begins the “Hidden elements” section. Its rules are not included in the supplied content and are not described here. [Libraries/LibWeb/CSS/Default.css:259-259]()

**Diagram: Visible stylesheet rules and control pseudo-elements**

```mermaid
flowchart TD
    DEFAULT["Default.css"] --> BASE["html / body / center / blink / label"]
    DEFAULT --> CONTROLS["input / textarea / select / button"]
    CONTROLS --> STATES[":hover / :active:hover / :disabled"]
    CONTROLS --> PLACEHOLDER["::placeholder"]
    CONTROLS --> FILE["::file-selector-button"]
    CONTROLS --> RANGE["input[type=range]"]
    RANGE --> SLIDER["::slider-track / ::slider-fill / ::slider-thumb"]
    DEFAULT --> METER["meter"]
    METER --> METERPARTS["::slider-track / ::slider-fill"]
    DEFAULT --> PROGRESS["progress"]
    PROGRESS --> PROGRESSPARTS["::slider-track / ::slider-fill"]
    PROGRESSPARTS --> ANIMATION["-ua-progress-indeterminate"]
```

Sources: [Libraries/LibWeb/CSS/Default.css:1-9](), [Libraries/LibWeb/CSS/Default.css:11-89](), [Libraries/LibWeb/CSS/Default.css:91-141](), [Libraries/LibWeb/CSS/Default.css:151-257]()

---

