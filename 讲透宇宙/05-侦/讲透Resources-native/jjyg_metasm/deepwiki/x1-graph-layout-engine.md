<!-- source: DeepWiki mcp.deepwiki.com · repo jjyg/metasm · extra page Graph Layout Engine · fetched 2026-11-16 -->

# Graph Layout Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metasm/gui/cstruct.rb](metasm/gui/cstruct.rb)
- [metasm/gui/dasm_coverage.rb](metasm/gui/dasm_coverage.rb)
- [metasm/gui/dasm_decomp.rb](metasm/gui/dasm_decomp.rb)
- [metasm/gui/dasm_graph.rb](metasm/gui/dasm_graph.rb)
- [metasm/gui/dasm_hex.rb](metasm/gui/dasm_hex.rb)
- [metasm/gui/dasm_listing.rb](metasm/gui/dasm_listing.rb)
- [metasm/gui/dasm_opcodes.rb](metasm/gui/dasm_opcodes.rb)
- [tests/graph_layout.rb](tests/graph_layout.rb)

</details>



## Purpose and Scope
The Graph Layout Engine provides automated box arrangement, hierarchical ordering (`order_graph`, `make_tree`), structural pattern recognition, and edge routing for control-flow graphs within Metasm's graphical user interface subsystems (such as the disassembler graph views). It operates on a graph-box-group abstraction, transforming abstract control-flow edges into cleanly formatted 2D coordinates with minimal edge crossings and non-overlapping arrow routing.

Sources: `metasm/gui/dasm_graph.rb:1-63`, `tests/graph_layout.rb:7-32`

---

## 1. Graph, Box, and Group Model

The layout engine is anchored around two primary classes defined in `Metasm::Gui`: `Graph` and its nested inner class `Box`. A `Graph` instance manages collections of nodes, root entry points (`@root_addrs`), and viewport scaling. Each `Box` encapsulates a layout entity—which can represent an individual basic block, an instruction set, or an aggregated sub-graph cluster.

```mermaid
graph TD
  MetasmGuiGraph[""Metasm::Gui::Graph""] --> BoxArray[""@box (Array of Box)""]
  MetasmGuiGraph --> BoxIdMap[""@box_id (Hash mapping ID to Box)""]
  BoxArray --> MetasmGuiGraphBox[""Metasm::Gui::Graph::Box""]
  MetasmGuiGraphBox --> Coords[""@x, @y, @w, @h (Dimensions)""]
  MetasmGuiGraphBox --> Edges[""@to, @from (Linked Box arrays)""]
  MetasmGuiGraphBox --> Content[""@content (Instructions / Sub-nodes)""]
```
Sources: `metasm/gui/dasm_graph.rb:8-63`

A `Box` tracks its spatial bounding box via attributes `@x`, `@y`, `@w`, and `@h`, alongside explicit adjacency lists (`@to` and `@from`). The `Graph#link_boxes` method establishes directed connections between boxes by ID, ensuring bidirectional synchronization of `@to` and `@from` arrays:

```ruby
# Example conceptual initialization and linking
g = Metasm::Gui::Graph.new(:cfg)
b1 = g.new_box(:block_a, content)
b2 = g.new_box(:block_b, content)
g.link_boxes(:block_a, :block_b)
```
Sources: `metasm/gui/dasm_graph.rb:25-54`

Sources: `metasm/gui/dasm_graph.rb:8-63`

---

## 2. Pattern Layout Passes

To organize complex control-flow graphs without relying on external layout tools like Graphviz, Metasm implements programmatic pattern-matching layout passes. These passes inspect local topological patterns among groups of boxes and apply geometric transformations.

```mermaid
graph TD
  PatternPasses[""Pattern Layout Engine""] --> ColPass[""Metasm::Gui::Graph#pattern_layout_col""]
  PatternPasses --> LinePass[""Metasm::Gui::Graph#pattern_layout_line""]
  ColPass --> MatchCol[""Identify linear chains a -> b -> c""]
  ColPass --> MergeCol[""Collapse into single composite Box""]
  LinePass --> MatchLine[""Identify parallel branches a -> [b, c, d] -> e""]
  LinePass --> Margin[""Metasm::Gui::Graph#group_remove_hz_margin""]
```
Sources: `metasm/gui/dasm_graph.rb:65-218`

### Column Layout Pass (`pattern_layout_col`)
The `pattern_layout_col` method searches for linear sequences of nodes where a node has a single outgoing edge to a node with a single incoming edge (`a -> b -> c -> d`). 
1. It identifies the head of the sequence.
2. It gathers the full linear array (`ar`).
3. It recenters intermediate child boxes relative to their targets by computing horizontal offsets (`dx1`, `dx2`).
4. It compresses the sequence into a unified replacement `Box`, updating incoming and outgoing xref references across the broader graph.

Sources: `metasm/gui/dasm_graph.rb:65-128`

### Line Layout Pass (`pattern_layout_line`)
The `pattern_layout_line` pass targets divergent parallel structures (`a -> [b, c, d] -> e`). 
1. It locates fork/join line patterns.
2. It invokes `group_remove_hz_margin` to strip unnecessary horizontal padding from individual group boxes.
3. It distributes sibling boxes horizontally while adjusting vertical alignment according to incoming/outgoing edge constraints.
4. It checks for overlapping vertical bounding boxes between adjacent elements and shifts them to prevent arrow collisions.

Sources: `metasm/gui/dasm_graph.rb:129-218`

Sources: `metasm/gui/dasm_graph.rb:65-218`

---

## 3. Arrow Routing and Rendering

Once boxes and groups are positioned via layout passes, edges (arrows) must be routed between them. While high-level graph views delegate detailed rendering to widget backends, edge routing relies on slot allocation strategies to prevent visual clutter.

Similar to the listing view's side-channel arrow allocator (`AsmListingWidget#paint_arrows`), graph and listing renderers divide routing channels into distinct coordinate slots.

```mermaid
graph TD
  ArrowRouting[""Arrow Routing Subsystem""] --> SlotAlloc[""Slot Allocation Map""]
  SlotAlloc --> FindFree[""Find non-overlapping vertical/horizontal offset slot""]
  SlotAlloc --> ColAssign[""Assign color (:arrow_dn, :arrow_up, :arrow_hl)""]
  ColAssign --> RenderEdges[""Draw routed paths avoiding box bodies""]
```
Sources: `metasm/gui/dasm_listing.rb:160-218`, `metasm/gui/dasm_graph.rb:1-63`

The slot allocator scans active vertical spans (`[y1, y2]`) and assigns an integer offset slot index (`off`), ensuring that overlapping jump targets (such as loops, conditional branches, and function returns) maintain distinct routing lanes. Highlighted arrows (`:arrow_hl`) are rendered last to ensure they appear on top of standard flow lines.

Sources: `metasm/gui/dasm_listing.rb:160-218`

---

