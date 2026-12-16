<!-- source: DeepWiki mcp.deepwiki.com · repo lightpanda-io/browser · page 3 DOM Implementation · fetched 2026-11-19 -->

# DOM Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/browser/Frame.zig](src/browser/Frame.zig)
- [src/browser/webapi/CData.zig](src/browser/webapi/CData.zig)
- [src/browser/webapi/Document.zig](src/browser/webapi/Document.zig)
- [src/browser/webapi/DocumentFragment.zig](src/browser/webapi/DocumentFragment.zig)
- [src/browser/webapi/Element.zig](src/browser/webapi/Element.zig)
- [src/browser/webapi/Node.zig](src/browser/webapi/Node.zig)
- [src/browser/webapi/ShadowRoot.zig](src/browser/webapi/ShadowRoot.zig)
- [src/browser/webapi/cdata/Text.zig](src/browser/webapi/cdata/Text.zig)
- [src/browser/webapi/element/Html.zig](src/browser/webapi/element/Html.zig)

</details>



This document describes the Document Object Model (DOM) implementation in the Lightpanda browser. The DOM serves as the structured representation of HTML and XML documents, enabling programmatic access and manipulation of document content, structure, and style.

## Architecture Overview

The Lightpanda DOM implementation utilizes a high-performance architecture where the core tree structure is managed in Zig, while parsing is handled by a specialized Rust-based integration with `html5ever`. The system provides a comprehensive DOM API that follows web standards and bridges the gap between the low-level memory management and the JavaScript environment.

```mermaid
graph TD
    subgraph "Parsing Layer (Rust/Zig Bridge)"
        H5E["html5ever (Rust)"] -- "Callbacks" --> Parser["Parser.zig"]
        Parser -- "Node Creation" --> Factory["Object Factory"]
    end

    subgraph "Core DOM Hierarchy (Zig)"
        Node["Node.zig"] --> Element["Element.zig"]
        Node --> Document["Document.zig"]
        Node --> CData["CData.zig"]
        Element --> HtmlElement["Html.zig"]
        CData --> Text["Text.zig"]
    end

    subgraph "Memory & Identity"
        Arena["Page Arena"]
        Slab["Slab Allocator"]
        Lookup["Identity Map (Lookup Tables)"]
    end

    subgraph "External Interfaces"
        JS["V8 / JS Bridge"] <--> Node
        CDP["CDP Domain"] --> Node
        Dump["dump.zig (Serialization)"] --> Node
    end

    Factory --> Slab
    Slab --> Node
    Node -.-> Lookup
    Lookup -.-> JS
```

Sources:
- [src/browser/webapi/Node.zig:44-62]()
- [src/browser/webapi/Element.zig:103-111]()
- [src/browser/parser/Parser.zig:83-104]()
- [src/html5ever/lib.rs:35-55]()

## Core DOM Hierarchy

The DOM implementation follows the standard DOM interface inheritance hierarchy. Every DOM object is essentially a `Node`, which itself wraps an `EventTarget`.

| Entity | Role | Source |
| :--- | :--- | :--- |
| `Node` | Base class for all tree members; handles parent/child links and traversal. | [src/browser/webapi/Node.zig:44]() |
| `Element` | Represents an element node; handles attributes and namespaces. | [src/browser/webapi/Element.zig:52]() |
| `Document` | The root container; provides factory methods like `createElement`. | [src/browser/webapi/Document.zig:54]() |
| `CData` | Base for character data nodes like `Text` and `Comment`. | [src/browser/webapi/CData.zig:34]() |
| `Attribute` | Represents a single attribute node (Attr). | [src/browser/webapi/Element.zig:46]() |

For details on the specific properties and relationships between these entities, see [Node, Element, and Document](#3.1).

## Object Lifecycle and Memory

Lightpanda uses a sophisticated memory management strategy to handle the high volume of DOM objects. Instead of standard heap allocation for every node, it utilizes a factory pattern and specialized allocators managed at the `Page` level.

- **Slab Allocation**: DOM nodes are typically allocated in slabs to ensure cache locality and fast allocation/deallocation.
- **Identity Mapping**: The system maintains lookups (e.g., `_attribute_lookup` in [src/browser/webapi/element/Attribute.zig:126]()) to ensure that the same DOM node always maps to the same JavaScript wrapper object.
- **Arena Persistence**: Most DOM data is tied to the `Page` arena, which is cleared when the page is destroyed.

For details on the allocation strategy and the JS-to-Zig object mapping, see [Object Factory and Memory Management](#3.2).

## Parsing and Serialization

The DOM tree is populated via the `Parser`, which acts as a sink for `html5ever`.

### Parsing Flow
The parser receives chunks of HTML/XML and triggers callbacks in Zig to build the tree.
1. `html5ever_parse_document` is called from Zig [src/browser/parser/html5ever.zig:21]().
2. Rust calls `createElementCallback` [src/html5ever/sink.rs:127]().
3. Zig's `Parser` uses the `Page` factory to create the `Node` [src/browser/parser/Parser.zig:182]().

### Serialization
Serialization (e.g., for `innerHTML` or `outerHTML`) is handled in `dump.zig`. It performs a deep traversal of the DOM tree, handling escaping and void elements.

```mermaid
graph LR
    subgraph "Serialization (dump.zig)"
        D_Root["root()"] --> D_Deep["_deep()"]
        D_Deep --> D_Elem["element case"]
        D_Elem --> D_Attr["el.format (attributes)"]
        D_Elem --> D_Children["children()"]
    end
```

Sources:
- [src/browser/dump.zig:76-100]()
- [src/browser/webapi/element/Attribute.zig:49-51]()

## Web Components and Shadow DOM

Lightpanda supports modern Web Components, including Shadow DOM and Custom Elements. This adds complexity to the DOM tree, as nodes can exist in "Shadow Trees" that are hidden from standard traversal but participate in event bubbling and rendering.

- **Shadow Roots**: Managed via `ShadowRootLookup` in `Element` [src/browser/webapi/Element.zig:51]() and implemented by the `ShadowRoot` struct [src/browser/webapi/ShadowRoot.zig:31]().
- **Slots**: Handled during serialization and rendering to project "Light DOM" content into "Shadow DOM" [src/browser/dump.zig:121-125]().

For details on custom element lifecycles and shadow tree encapsulation, see [Custom Elements and Shadow DOM](#3.3).

## Selectors and XPath

The DOM implementation includes robust mechanisms for querying the document structure using CSS selectors and XPath expressions.

- **CSS Selectors**: The `Selector` module [src/browser/webapi/selector/Selector.zig]() provides functionality for parsing and matching CSS selectors against DOM elements. This is used by methods like `querySelector` and `querySelectorAll` on `Document` and `Element` [src/browser/webapi/Document.zig:97-103]().
- **XPath**: A dedicated XPath evaluator is available for more complex tree traversals and data extraction.

For detailed information on selector parsing, matching, and XPath evaluation, see [Selectors and XPath](#3.4).

## Style System and CSSOM

The styling of DOM elements is managed by the `StyleManager` [src/browser/StyleManager.zig]() and exposed through the CSS Object Model (CSSOM).

- **CSSStyleDeclaration**: Represents the style properties of an element.
- **StyleSheets**: Manages the collection of stylesheets applied to a document.
- **Media Queries**: `MediaQueryList` [src/browser/webapi/css/MediaQueryList.zig]() objects track media query states and trigger `change` events on viewport changes [src/browser/Frame.zig:133-134]().

For a comprehensive overview of the style cascade, invalidation, and CSSOM interfaces, see [Style System and CSSOM](#3.5).

## Observers, Ranges, and Layout Geometry

The DOM provides several observer APIs for reacting to changes in the document, as well as mechanisms for defining ranges of content and querying layout information.

- **MutationObserver**: Allows monitoring changes to the DOM tree.
- **IntersectionObserver**: Detects when an element enters or exits the viewport.
- **ResizeObserver**: Reports changes to the dimensions of an element.
- **Range/AbstractRange**: Represents a contiguous portion of a document, used for selection and manipulation [src/browser/webapi/AbstractRange.zig]().
- **Layout Geometry**: Provides information about the size and position of elements, including viewport and screen dimensions.

For detailed information on these APIs and their implementation, see [Observers, Ranges, and Layout Geometry](#3.6).

## Summary of Subsystems

| Subsystem | Description | Detail Link |
| :--- | :--- | :--- |
| **Hierarchy** | Core `Node`, `Element`, and `Document` structs and their inheritance. | [Node, Element, and Document](#3.1) |
| **Memory** | The `ObjectFactory`, slab allocators, and identity mapping. | [Object Factory and Memory Management](#3.2) |
| **Web Components** | Shadow DOM, `<slot>` projection, and Custom Element registries. | [Custom Elements and Shadow DOM](#3.3) |
| **Selectors** | CSS selector parsing, matching, and XPath evaluation. | [Selectors and XPath](#3.4) |
| **Styling** | CSSOM interfaces, style cascade, and media queries. | [Style System and CSSOM](#3.5) |
| **Observers & Geometry** | Mutation, Intersection, Resize Observers, Ranges, and layout information. | [Observers, Ranges, and Layout Geometry](#3.6) |

Sources:
- [src/browser/webapi/Node.zig:1-122]()
- [src/browser/webapi/Element.zig:1-134]()
- [src/browser/webapi/Document.zig:1-188]()
- [src/browser/dump.zig:1-165]()
- [src/browser/webapi/ShadowRoot.zig:1-199]()
- [src/browser/webapi/CData.zig:1-197]()
- [src/browser/webapi/cdata/Text.zig:1-134]()
- [src/browser/Frame.zig:1-166]()

---

