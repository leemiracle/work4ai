<!-- source: DeepWiki mcp.deepwiki.com · repo Comfy-Org/ComfyUI · page 6 Extension and Customization · fetched 2026-11-19 -->

# Extension and Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [custom_nodes/example_node.py.example](custom_nodes/example_node.py.example)

</details>



## Purpose and scope

This section introduces the extension points available to developers and links to focused child pages for their implementation details. The supplied example demonstrates a V3 node built with `ComfyNode`, an extension that returns nodes through `get_node_list()`, an asynchronous `comfy_entrypoint()`, and an optional HTTP route. [custom_nodes/example_node.py.example:3-6](), [custom_nodes/example_node.py.example:112-130]()

Sources: [custom_nodes/example_node.py.example:3-6](), [custom_nodes/example_node.py.example:112-130]()

## Extension architecture overview

An extension can expose node classes through `ComfyExtension.get_node_list()`. Each node describes its interface in `define_schema()` and implements its work in `execute()`. The example also shows lazy inputs controlled by `check_lazy_status()` and an optional `PromptServer` route. [custom_nodes/example_node.py.example:21-64](), [custom_nodes/example_node.py.example:66-94](), [custom_nodes/example_node.py.example:112-130]()

**From extension entry point to node execution**

```mermaid
flowchart LR
    Entry["comfy_entrypoint()"] --> Extension["ExampleExtension"]
    Extension --> NodeList["get_node_list()"]
    NodeList --> Node["Example: ComfyNode"]
    Node --> Schema["define_schema(): io.Schema"]
    Node --> Execute["execute(): io.NodeOutput"]
```

Sources: [custom_nodes/example_node.py.example:3-6](), [custom_nodes/example_node.py.example:21-64](), [custom_nodes/example_node.py.example:84-94](), [custom_nodes/example_node.py.example:121-130]()

The example’s schema connects familiar node concepts—image and scalar inputs, a combo selector, and an image output—to code entities such as `io.Image.Input`, `io.Int.Input`, `io.Combo.Input`, and `io.Image.Output`. For the full range of I/O patterns, see [Advanced Input Types](#6.4). [custom_nodes/example_node.py.example:29-64]()

**Node interface concepts mapped to code entities**

```mermaid
flowchart LR
    UserInput["Image input"] --> ImageInput["io.Image.Input"]
    UserInput --> ScalarInput["io.Int.Input"]
    UserInput --> ChoiceInput["io.Combo.Input"]
    Interface["Node interface"] --> Schema["io.Schema"]
    Schema --> Output["io.Image.Output"]
    Output --> Result["io.NodeOutput"]
```

Sources: [custom_nodes/example_node.py.example:29-64](), [custom_nodes/example_node.py.example:84-94]()

## Extension points

| Extension concern | Example code entity | Further reading |
|---|---|---|
| Defining a node and its interface | `ComfyNode`, `define_schema()`, `execute()` [custom_nodes/example_node.py.example:6-6](), [custom_nodes/example_node.py.example:21-64](), [custom_nodes/example_node.py.example:84-94]() | [Creating Custom Nodes](#6.1) |
| Bundling and exposing nodes | `ComfyExtension`, `get_node_list()`, `comfy_entrypoint()` [custom_nodes/example_node.py.example:121-130]() | [Built-in Extension Nodes](#6.2) |
| Adding an HTTP route | `PromptServer.instance.routes.get()` [custom_nodes/example_node.py.example:112-118]() | [External API Integration](#6.3) |
| Deferring input evaluation | `lazy=True`, `check_lazy_status()` [custom_nodes/example_node.py.example:35-59](), [custom_nodes/example_node.py.example:66-82]() | [Advanced Input Types](#6.4) |
| Extending caching | Not demonstrated in the supplied example | [Cache Provider System](#6.5) |

Sources: [custom_nodes/example_node.py.example:6-6](), [custom_nodes/example_node.py.example:21-64](), [custom_nodes/example_node.py.example:66-94](), [custom_nodes/example_node.py.example:112-130]()

## Child pages

- **[Creating Custom Nodes](#6.1)** — Learn how to define node schemas, implement execution, and register node classes. The example shows `io.Schema`, `io.NodeOutput`, and `get_node_list()`. [custom_nodes/example_node.py.example:21-64](), [custom_nodes/example_node.py.example:84-94](), [custom_nodes/example_node.py.example:121-130]()
- **[Built-in Extension Nodes](#6.2)** — Explore built-in node collections and the blueprints system.
- **[External API Integration](#6.3)** — Explore patterns for connecting nodes to external services; the example illustrates an extension route registered on `PromptServer`. [custom_nodes/example_node.py.example:112-118]()
- **[Advanced Input Types](#6.4)** — Explore richer I/O patterns. The example provides a starting point with typed inputs, configurable options, and lazy evaluation. [custom_nodes/example_node.py.example:29-59](), [custom_nodes/example_node.py.example:66-82]()
- **[Cache Provider System](#6.5)** — Explore the cache-provider interface and integration options.

Sources: [custom_nodes/example_node.py.example:21-64](), [custom_nodes/example_node.py.example:66-82](), [custom_nodes/example_node.py.example:112-130]()

---

