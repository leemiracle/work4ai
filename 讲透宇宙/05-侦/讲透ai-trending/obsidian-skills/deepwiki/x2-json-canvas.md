<!-- source: DeepWiki mcp.deepwiki.com · repo obsidianmd/obsidian-skills · extra page json-canvas · fetched 2026-12-07 -->

# json-canvas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/obsidian/skills/json-canvas/SKILL.md](plugins/obsidian/skills/json-canvas/SKILL.md)
- [plugins/obsidian/skills/json-canvas/references/EXAMPLES.md](plugins/obsidian/skills/json-canvas/references/EXAMPLES.md)
- [plugins/obsidian/skills/knap/SKILL.md](plugins/obsidian/skills/knap/SKILL.md)
- [plugins/obsidian/skills/obsidian-bases/references/FUNCTIONS_REFERENCE.md](plugins/obsidian/skills/obsidian-bases/references/FUNCTIONS_REFERENCE.md)

</details>



This page details the JSON Canvas format (`.canvas`) implemented in the `obsidian-skills` codebase. It covers nodes, edges, groups, connection mechanics, common formatting pitfalls, and complete structural examples based on the JSON Canvas Spec 1.0.

## Overview and Scope

The `json-canvas` skill (`plugins/obsidian/skills/json-canvas/SKILL.md`) instructs AI agents on how to programmatically create and edit `.canvas` files within Obsidian vaults [plugins/obsidian/skills/json-canvas/SKILL.md:1-4](). A canvas file is structured around two top-level arrays—`nodes` and `edges`—conforming to the JSON Canvas specification [plugins/obsidian/skills/json-canvas/SKILL.md:10-17]().

```mermaid
graph TD
    A["Agent Input / Prompt"] -->|Coerces via skill| B["plugins/obsidian/skills/json-canvas/SKILL.md"]
    B -->|Generates JSON structure| C["Top-Level Canvas Object"]
    C -->|Nodes Array| D["nodes: text, file, link, group"]
    C -->|Edges Array| E["edges: fromNode, toNode, side, label"]
    D -->|Writes directly| F["Vault .canvas File"]
    E -->|Writes directly| F

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
Sources: `plugins/obsidian/skills/json-canvas/SKILL.md`

## File Structure and Schema

A canvas file requires valid JSON containing optional `nodes` and `edges` arrays [plugins/obsidian/skills/json-canvas/SKILL.md:10-20]().

- **`nodes`**: Array of node objects representing text cards, files, web links, or visual groups [plugins/obsidian/skills/json-canvas/SKILL.md:19](). Array order determines z-index (first = bottom layer, last = top layer) [plugins/obsidian/skills/json-canvas/SKILL.md:61]().
- **`edges`**: Array of edge objects connecting nodes using unique references [plugins/obsidian/skills/json-canvas/SKILL.md:20]()

### Generic Node Attributes

Every node shares a set of required or optional baseline properties:

| Attribute | Required | Type | Description |
|-----------|----------|------|-------------|
| `id` | Yes | string | Unique 16-character hex identifier (e.g., `"6f0ad84f44ce9c17"`) [plugins/obsidian/skills/json-canvas/SKILL.md:27,67]() |
| `type` | Yes | string | `text`, `file`, `link`, or `group` [plugins/obsidian/skills/json-canvas/SKILL.md:68]() |
| `x` | Yes | integer | X position in pixels [plugins/obsidian/skills/json-canvas/SKILL.md:69]() |
| `y` | Yes | integer | Y position in pixels [plugins/obsidian/skills/json-canvas/SKILL.md:70]() |
| `width` | Yes | integer | Width in pixels [plugins/obsidian/skills/json-canvas/SKILL.md:71]() |
| `height` | Yes | integer | Height in pixels [plugins/obsidian/skills/json-canvas/SKILL.md:72]() |
| `color` | No | canvasColor | Preset `"1"`-`"6"` or hex string (e.g., `"#FF0000"`) [plugins/obsidian/skills/json-canvas/SKILL.md:73]() |

Sources: `plugins/obsidian/skills/json-canvas/SKILL.md`

## Node Types

### Text Nodes
Text nodes contain Markdown-formatted strings [plugins/obsidian/skills/json-canvas/SKILL.md:79]().

```json
{
  "id": "6f0ad84f44ce9c17",
  "type": "text",
  "x": 0,
  "y": 0,
  "width": 400,
  "height": 200,
  "text": "# Hello World\n\nThis is **Markdown** content."
}
```
Sources: `plugins/obsidian/skills/json-canvas/SKILL.md:81-91`

#### Critical Formatting Pitfalls
1. **Newlines**: Use explicit `\n` for line breaks within JSON strings. Never use literal `\\n` (which Obsidian renders as literal backslash-n characters) [plugins/obsidian/skills/json-canvas/SKILL.md:93]().
2. **Quote Escaping**: Double quotes inside `text` or file properties must be escaped as `\"`. For example, `公司的"外交官"` must be stored as `"text": "公司的\"外交官\""` [plugins/obsidian/skills/json-canvas/SKILL.md:95]().
3. **Direct File Writing**: Write `.canvas` files directly via file-writing tools rather than CLI creation wrappers (such as `obsidian create content=`), which can transform `\n` sequences into raw platform newlines and corrupt JSON structure [plugins/obsidian/skills/json-canvas/SKILL.md:97]().

### File Nodes
File nodes embed local vault assets or other documents [plugins/obsidian/skills/json-canvas/SKILL.md:103]().

| Attribute | Required | Type | Description |
|-----------|----------|------|-------------|
| `file` | Yes | string | Path to file within the vault [plugins/obsidian/skills/json-canvas/SKILL.md:103]() |
| `subpath` | No | string | Link to heading or block (starting with `#`) [plugins/obsidian/skills/json-canvas/SKILL.md:104]() |

```json
{
  "id": "a1b2c3d4e5f67890",
  "type": "file",
  "x": 500,
  "y": 0,
  "width": 400,
  "height": 300,
  "file": "Attachments/diagram.png"
}
```
Sources: `plugins/obsidian/skills/json-canvas/SKILL.md:100-118`

### Link Nodes
Link nodes display external URLs [plugins/obsidian/skills/json-canvas/SKILL.md:124]().

```json
{
  "id": "c3d4e5f678901234",
  "type": "link",
  "x": 1000,
  "y": 0,
  "width": 400,
  "height": 200,
  "url": "https://obsidian.md"
}
```
Sources: `plugins/obsidian/skills/json-canvas/SKILL.md:120-136`

### Group Nodes
Group nodes act as visual containers. Child nodes are positioned logically inside their spatial boundaries [plugins/obsidian/skills/json-canvas/SKILL.md:140]().

| Attribute | Required | Type | Description |
|-----------|----------|------|-------------|
| `label` | No | string | Text label for the group [plugins/obsidian/skills/json-canvas/SKILL.md:144]() |
| `background` | No | string | Path to background image [plugins/obsidian/skills/json-canvas/SKILL.md:145]() |
| `backgroundStyle` | No | string | `cover`, `ratio`, or `repeat` [plugins/obsidian/skills/json-canvas/SKILL.md:146]() |

```json
{
  "id": "d4e5f6789012345a",
  "type": "group",
  "x": -50,
  "y": -50,
  "width": 1000,
  "height": 600,
  "label": "Project Overview",
  "color": "4"
}
```
Sources: `plugins/obsidian/skills/json-canvas/SKILL.md:138-159`

## Edges and Connections

Edges link two nodes using their `id` properties [plugins/obsidian/skills/json-canvas/SKILL.md:163]().

| Attribute | Required | Type | Default | Description |
|-----------|----------|------|---------|-------------|
| `id` | Yes | string | - | Unique identifier [plugins/obsidian/skills/json-canvas/SKILL.md:167]() |
| `fromNode` | Yes | string | - | Source node ID [plugins/obsidian/skills/json-canvas/SKILL.md:168]() |
| `fromSide` | No | string | - | `top`, `right`, `bottom`, or `left` [plugins/obsidian/skills/json-canvas/SKILL.md:169]() |
| `fromEnd` | No | string | `none` | `none` or `arrow` [plugins/obsidian/skills/json-canvas/SKILL.md:170]() |
| `toNode` | Yes | string | - | Target node ID [plugins/obsidian/skills/json-canvas/SKILL.md:171]() |
| `toSide` | No | string | - | `top`, `right`, `bottom`, or `left` [plugins/obsidian/skills/json-canvas/SKILL.md:172]() |
| `toEnd` | No | string | `arrow` | `none` or `arrow` [plugins/obsidian/skills/json-canvas/SKILL.md:173]() |
| `color` | No | canvasColor | - | Line color [plugins/obsidian/skills/json-canvas/SKILL.md:174]() |
| `label` | No | string | - | Text label on the edge [plugins/obsidian/skills/json-canvas/SKILL.md:175]() |

```json
{
  "id": "0123456789abcdef",
  "fromNode": "6f0ad84f44ce9c17",
  "fromSide": "right",
  "toNode": "a1b2c3d4e5f67890",
  "toSide": "left",
  "toEnd": "arrow",
  "label": "leads to"
}
```
Sources: `plugins/obsidian/skills/json-canvas/SKILL.md:161-187`

## Color Presets

The `canvasColor` type accepts a literal hex code or one of six predefined preset strings [plugins/obsidian/skills/json-canvas/SKILL.md:191](). Preset aesthetic values remain intentionally abstracted so client applications can map them to native theme palettes [plugins/obsidian/skills/json-canvas/SKILL.md:202]().

| Preset | Color |
|--------|-------|
| `"1"` | Red [plugins/obsidian/skills/json-canvas/SKILL.md:195]() |
| `"2"` | Orange [plugins/obsidian/skills/json-canvas/SKILL.md:196]() |
| `"3"` | Yellow [plugins/obsidian/skills/json-canvas/SKILL.md:197]() |
| `"4"` | Green [plugins/obsidian/skills/json-canvas/SKILL.md:198]() |
| `"5"` | Cyan [plugins/obsidian/skills/json-canvas/SKILL.md:199]() |
| `"6"` | Purple [plugins/obsidian/skills/json-canvas/SKILL.md:200]() |

Sources: `plugins/obsidian/skills/json-canvas/SKILL.md:189-202`

## Examples Reference

Complete layout examples—including hierarchical trees, kanban project boards, file research maps, and decision flowcharts—are maintained in the skill's reference suite (`plugins/obsidian/skills/json-canvas/references/EXAMPLES.md`) [plugins/obsidian/skills/json-canvas/references/EXAMPLES.md:1-329]().

Sources: `plugins/obsidian/skills/json-canvas/SKILL.md`, `plugins/obsidian/skills/json-canvas/references/EXAMPLES.md`

---

