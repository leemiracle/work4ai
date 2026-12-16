<!-- source: DeepWiki mcp.deepwiki.com · repo gnuradio/gnuradio · page 3 GNU Radio Companion (GRC) · fetched 2026-11-19 -->

# GNU Radio Companion (GRC)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gr-blocks/examples/py_snippets_demo.grc](gr-blocks/examples/py_snippets_demo.grc)
- [gr-blocks/grc/blocks_wavfile_source.block.yml](gr-blocks/grc/blocks_wavfile_source.block.yml)
- [grc/blocks/grc.tree.yml](grc/blocks/grc.tree.yml)
- [grc/blocks/json_config.block.yml](grc/blocks/json_config.block.yml)
- [grc/blocks/message.domain.yml](grc/blocks/message.domain.yml)
- [grc/blocks/options.block.yml](grc/blocks/options.block.yml)
- [grc/blocks/parameter.block.yml](grc/blocks/parameter.block.yml)
- [grc/blocks/snippet.block.yml](grc/blocks/snippet.block.yml)
- [grc/blocks/stream.domain.yml](grc/blocks/stream.domain.yml)
- [grc/blocks/variable.block.yml](grc/blocks/variable.block.yml)
- [grc/blocks/variable_function_probe.block.yml](grc/blocks/variable_function_probe.block.yml)
- [grc/blocks/variable_struct.block.yml.py](grc/blocks/variable_struct.block.yml.py)
- [grc/blocks/yaml_config.block.yml](grc/blocks/yaml_config.block.yml)
- [grc/converter/block.py](grc/converter/block.py)
- [grc/converter/main.py](grc/converter/main.py)
- [grc/core/Connection.py](grc/core/Connection.py)
- [grc/core/Constants.py](grc/core/Constants.py)
- [grc/core/FlowGraph.py](grc/core/FlowGraph.py)
- [grc/core/Messages.py](grc/core/Messages.py)
- [grc/core/base.py](grc/core/base.py)
- [grc/core/blocks/__init__.py](grc/core/blocks/__init__.py)
- [grc/core/blocks/_build.py](grc/core/blocks/_build.py)
- [grc/core/blocks/_flags.py](grc/core/blocks/_flags.py)
- [grc/core/blocks/block.py](grc/core/blocks/block.py)
- [grc/core/blocks/dummy.py](grc/core/blocks/dummy.py)
- [grc/core/blocks/embedded_python.py](grc/core/blocks/embedded_python.py)
- [grc/core/blocks/virtual.py](grc/core/blocks/virtual.py)
- [grc/core/cache.py](grc/core/cache.py)
- [grc/core/default_flow_graph.grc](grc/core/default_flow_graph.grc)
- [grc/core/generator/FlowGraphProxy.py](grc/core/generator/FlowGraphProxy.py)
- [grc/core/generator/Generator.py](grc/core/generator/Generator.py)
- [grc/core/io/yaml.py](grc/core/io/yaml.py)
- [grc/core/params/dtypes.py](grc/core/params/dtypes.py)
- [grc/core/params/param.py](grc/core/params/param.py)
- [grc/core/platform.py](grc/core/platform.py)
- [grc/core/ports/port.py](grc/core/ports/port.py)
- [grc/core/schema_checker/block.py](grc/core/schema_checker/block.py)
- [grc/core/utils/__init__.py](grc/core/utils/__init__.py)
- [grc/core/utils/descriptors/evaluated.py](grc/core/utils/descriptors/evaluated.py)
- [grc/core/utils/expr_utils.py](grc/core/utils/expr_utils.py)
- [grc/core/utils/flow_graph_complexity.py](grc/core/utils/flow_graph_complexity.py)
- [grc/core/utils/system.py](grc/core/utils/system.py)
- [grc/gui/Actions.py](grc/gui/Actions.py)
- [grc/gui/Application.py](grc/gui/Application.py)
- [grc/gui/Bars.py](grc/gui/Bars.py)
- [grc/gui/BlockTreeWindow.py](grc/gui/BlockTreeWindow.py)
- [grc/gui/Constants.py](grc/gui/Constants.py)
- [grc/gui/Dialogs.py](grc/gui/Dialogs.py)
- [grc/gui/DrawingArea.py](grc/gui/DrawingArea.py)
- [grc/gui/Executor.py](grc/gui/Executor.py)
- [grc/gui/FileDialogs.py](grc/gui/FileDialogs.py)
- [grc/gui/MainWindow.py](grc/gui/MainWindow.py)
- [grc/gui/ParamWidgets.py](grc/gui/ParamWidgets.py)
- [grc/gui/Platform.py](grc/gui/Platform.py)
- [grc/gui/PropsDialog.py](grc/gui/PropsDialog.py)
- [grc/gui/Utils.py](grc/gui/Utils.py)
- [grc/gui/VariableEditor.py](grc/gui/VariableEditor.py)
- [grc/gui/canvas/__init__.py](grc/gui/canvas/__init__.py)
- [grc/gui/canvas/block.py](grc/gui/canvas/block.py)
- [grc/gui/canvas/colors.py](grc/gui/canvas/colors.py)
- [grc/gui/canvas/connection.py](grc/gui/canvas/connection.py)
- [grc/gui/canvas/drawable.py](grc/gui/canvas/drawable.py)
- [grc/gui/canvas/flowgraph.py](grc/gui/canvas/flowgraph.py)
- [grc/gui/canvas/param.py](grc/gui/canvas/param.py)
- [grc/gui/canvas/port.py](grc/gui/canvas/port.py)
- [grc/gui/external_editor.py](grc/gui/external_editor.py)
- [grc/gui_qt/Constants.py](grc/gui_qt/Constants.py)
- [grc/gui_qt/Platform.py](grc/gui_qt/Platform.py)
- [grc/gui_qt/Utils.py](grc/gui_qt/Utils.py)
- [grc/gui_qt/base.py](grc/gui_qt/base.py)
- [grc/gui_qt/components/block_library.py](grc/gui_qt/components/block_library.py)
- [grc/gui_qt/components/canvas/block.py](grc/gui_qt/components/canvas/block.py)
- [grc/gui_qt/components/canvas/colors.py](grc/gui_qt/components/canvas/colors.py)
- [grc/gui_qt/components/canvas/connection.py](grc/gui_qt/components/canvas/connection.py)
- [grc/gui_qt/components/canvas/flowgraph.py](grc/gui_qt/components/canvas/flowgraph.py)
- [grc/gui_qt/components/canvas/port.py](grc/gui_qt/components/canvas/port.py)
- [grc/gui_qt/components/console.py](grc/gui_qt/components/console.py)
- [grc/gui_qt/components/executor.py](grc/gui_qt/components/executor.py)
- [grc/gui_qt/components/flowgraph_view.py](grc/gui_qt/components/flowgraph_view.py)
- [grc/gui_qt/components/variable_editor.py](grc/gui_qt/components/variable_editor.py)
- [grc/gui_qt/components/wiki_tab.py](grc/gui_qt/components/wiki_tab.py)
- [grc/gui_qt/components/window.py](grc/gui_qt/components/window.py)
- [grc/gui_qt/grc.py](grc/gui_qt/grc.py)
- [grc/gui_qt/resources/available_preferences.yml](grc/gui_qt/resources/available_preferences.yml)
- [grc/main.py](grc/main.py)
- [grc/tests/test_block_flags.py](grc/tests/test_block_flags.py)
- [grc/tests/test_evaled_property.py](grc/tests/test_evaled_property.py)
- [grc/tests/test_qtbot.py](grc/tests/test_qtbot.py)

</details>



GNU Radio Companion (GRC) is the visual flowgraph design tool for GNU Radio. It provides a graphical interface for constructing signal processing flowgraphs by connecting blocks, and generates executable Python or C++ code from these visual designs. This document covers GRC's architecture, including the core data model, GUI implementations, code generation system, and block definition framework.

For information about the GNU Radio runtime that executes the generated code, see [GNU Radio Runtime](#2). For details on signal processing modules and blocks, see [Signal Processing Modules](#4).

## Architecture Overview

GRC follows a layered architecture that separates the core data model from GUI presentation and code generation:

**GRC Architecture Layers**

```mermaid
graph TB
    subgraph "GUI Layer"
        GTK["GTK GUI<br/>grc/gui/Application.py<br/>grc/gui/MainWindow.py"]
        Qt["Qt GUI<br/>grc/gui_qt/grc.py<br/>grc/gui_qt/components/window.py"]
    end
    
    subgraph "Core Platform Layer"
        Platform["Platform<br/>grc/core/platform.py<br/>Block library management"]
        FlowGraph["FlowGraph<br/>grc/core/FlowGraph.py<br/>Data model"]
        Elements["Elements<br/>Block, Param, Port, Connection"]
    end
    
    subgraph "Definition Layer"
        BlockYAML["Block YAML Definitions<br/>*.block.yml"]
        DomainYAML["Domain Definitions<br/>*.domain.yml"]
        Templates["Mako Templates<br/>*.mako files"]
    end
    
    subgraph "Generation Layer"
        Generator["Generator<br/>grc/core/generator/Generator.py"]
        Workflows["Workflow Modules<br/>python_nogui, qt_gui, etc."]
    end
    
    GTK --> Platform
    Qt --> Platform
    Platform --> FlowGraph
    FlowGraph --> Elements
    Platform --> BlockYAML
    Platform --> DomainYAML
    Generator --> Templates
    Generator --> Workflows
    FlowGraph --> Generator
    BlockYAML --> Elements
```

Sources: [grc/gui/Application.py:31-48](), [grc/gui_qt/components/window.py:69-148](), [grc/core/platform.py:34-62](), [grc/core/FlowGraph.py:25-52]()

### Key Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `Application` | [grc/gui/Application.py]() | GTK application entry point, action handler |
| `MainWindow` (GTK) | [grc/gui/MainWindow.py]() | GTK main window with notebook, panels |
| `MainWindow` (Qt) | [grc/gui_qt/components/window.py]() | Qt main window with tab widget, docks |
| `Platform` | [grc/core/platform.py]() | Manages block library, configuration, workflows |
| `FlowGraph` | [grc/core/FlowGraph.py]() | Core data model for flowgraph |
| `Generator` | [grc/core/generator/Generator.py]() | Transforms flowgraph to executable code |
| `Block` | [grc/core/blocks/block.py]() | Block definition and behavior |
| `Param` | [grc/core/params/param.py]() | Parameter definitions and validation |

Sources: [grc/gui/Application.py:31-48](), [grc/main.py:73-99](), [grc/core/platform.py:34-62]()

## Core Data Model

The GRC core data model represents flowgraphs as a hierarchy of elements that can be serialized, validated, and transformed into executable code.

**Core Element Hierarchy**

```mermaid
graph TB
    Element["Element<br/>grc/core/base.py<br/>Base class with validate()"]
    
    FlowGraph["FlowGraph<br/>grc/core/FlowGraph.py<br/>Contains blocks + connections"]
    Block["Block<br/>grc/core/blocks/block.py<br/>Processing element"]
    Connection["Connection<br/>grc/core/Connection.py<br/>Links ports"]
    
    Param["Param<br/>grc/core/params/param.py<br/>Block parameter"]
    Port["Port<br/>grc/core/ports/base.py<br/>Input/output port"]
    
    Element --> FlowGraph
    Element --> Block
    Element --> Connection
    Element --> Param
    Element --> Port
    
    FlowGraph -- "contains" --> Block
    FlowGraph -- "contains" --> Connection
    Block -- "has" --> Param
    Block -- "has" --> Port
    Connection -- "connects" --> Port
```

Sources: [grc/core/FlowGraph.py:25-52](), [grc/core/blocks/block.py:33-90](), [grc/core/Connection.py:16-68](), [grc/core/params/param.py:23-83]()

### FlowGraph Class

The `FlowGraph` class is the top-level container for a complete flowgraph design:

```python
# Key attributes from grc/core/FlowGraph.py
class FlowGraph(Element):
    options_block: Block          # Special block with flowgraph options
    blocks: List[Block]            # All blocks in flowgraph
    connections: Set[Connection]   # All connections
    namespace: dict                # Evaluated namespace for variables
    _eval_cache: dict              # Cache for expression evaluation
```

**Key Methods:**

| Method | Purpose |
|--------|---------|
| `new_block(block_id, **kwargs)` | Create and add a new block |
| `connect(porta, portb, params)` | Create connection between ports |
| `remove_element(element)` | Remove block/connection |
| `get_variables()` | Get all variable blocks sorted by dependency |
| `evaluate(expr, namespace)` | Evaluate expression in flowgraph namespace |
| `export_data()` | Serialize to nested dict for .grc file |
| `import_data(data)` | Deserialize from .grc file data |

Sources: [grc/core/FlowGraph.py:25-194](), [grc/core/FlowGraph.py:325-548]()

### Block Class

The `Block` class represents a signal processing block with parameters and ports:

```python
# Key attributes from grc/core/blocks/block.py
class Block(Element):
    key: str                       # Block type identifier
    label: str                     # Display label
    params: OrderedDict[str, Param]  # Block parameters
    sinks: List[Port]              # Input ports
    sources: List[Port]            # Output ports
    templates: MakoTemplates       # Code generation templates
    states: dict                   # enabled/disabled/bypassed state
```

**Block Lifecycle:**

1. **Instantiation**: Created from YAML definition via `Platform.make_block()`
2. **Rewrite**: Parameters evaluated, ports adjusted for `nports` - [grc/core/blocks/block.py:108-151]()
3. **Validation**: Constraints checked, errors collected - [grc/core/blocks/block.py:234-295]()
4. **Code Generation**: Templates rendered with block state - Used by `Generator`

Sources: [grc/core/blocks/block.py:33-90](), [grc/core/blocks/block.py:108-295]()

### Parameter Types

Parameters are defined with specific data types that determine validation and GUI widgets:

| `dtype` | Purpose | Validator |
|---------|---------|-----------|
| `id` | Block identifier | Must be valid Python identifier - [grc/core/params/dtypes.py:34-66]() |
| `raw` | Python expression | Evaluated as-is |
| `enum` | Enumerated options | One of predefined values |
| `int`, `float`, `complex` | Numeric types | Type-checked |
| `int_vector`, `float_vector` | Numeric lists | Type-checked lists |
| `string` | String value | Quoted automatically |
| `file_open`, `file_save` | File paths | File selection widget |
| `bool` | Boolean | True/False |

Sources: [grc/core/Constants.py:56-65](), [grc/core/params/dtypes.py:31-162]()

### Connection Validation

Connections between ports are validated based on domain and data type compatibility:

```python
# From grc/core/Connection.py
class Connection(Element):
    source_port: Port  # Output port
    sink_port: Port    # Input port
    
    def validate(self):
        # Domain must match
        # Type must be compatible (exact or alias)
        # Sink can only have one connection
```

Type compatibility uses the `ALIASES_OF` mapping defined in [grc/core/Constants.py:128-144]() to allow connections between aliased types (e.g., `complex` and `fc32`).

Sources: [grc/core/Connection.py:16-68](), [grc/core/Connection.py:70-135]()

## Block Definition System

Blocks are defined using YAML files with the `.block.yml` extension. The `Platform` class loads these definitions and constructs `Block` instances.

**Block Definition Loading Flow**

```mermaid
sequenceDiagram
    participant Platform
    participant Cache
    participant BlockLoader
    participant Block
    participant YAML
    
    Platform->>Cache: Check cache_v2.json
    Cache-->>Platform: Cached data or None
    
    alt Cache miss
        Platform->>BlockLoader: Load *.block.yml files
        BlockLoader->>YAML: Parse YAML
        YAML-->>BlockLoader: Block definition dict
        BlockLoader->>Platform: Block data
        Platform->>Cache: Update cache
    end
    
    Platform->>Block: Create Block instance
    Block->>Block: Initialize params, ports
    Block-->>Platform: Block ready
```

Sources: [grc/core/platform.py:124-186]()

### YAML Block Structure

A typical block definition includes:

```yaml
# From block YAML structure
id: block_identifier          # Unique block ID
label: Block Name             # Display name
category: [Category, Subcategory]
flags: [python, cpp]          # Supported languages

parameters:                   # Block parameters
- id: param_id
  label: Parameter Label
  dtype: int
  default: '0'
  hide: ${ 'part' if condition else 'none' }

inputs:                       # Input ports
- label: in
  domain: stream
  dtype: complex
  
outputs:                      # Output ports
- label: out
  domain: stream
  dtype: complex

templates:                    # Code generation
  imports: from gnuradio import blocks
  make: blocks.block_name(${param1}, ${param2})

file_format: 1
```

Sources: [grc/blocks/options.block.yml](), [grc/core/platform.py:196-237]()

### Block Categories

Blocks are organized into categories for display in the block tree. Categories are hierarchical tuples stored in `Block.category`:

```python
# Examples from block definitions
('Core', 'Type Converters')       # In-tree GNU Radio blocks
('Custom', 'My Blocks')           # Custom/OOT blocks
('(no module specified)',)        # Uncategorized blocks
```

The `BlockTreeWindow` (GTK) or `BlockLibraryDock` (Qt) display these as a tree structure.

Sources: [grc/gui/BlockTreeWindow.py:127-177](), [grc/core/blocks/block.py:39-41]()

### Dynamic Block Generation

Some blocks are generated programmatically rather than from static YAML. For example, UHD blocks support multiple channels and motherboards, requiring hundreds of parameters:

```python
# From gr-uhd/grc/gen_uhd_usrp_blocks.py
# Generates uhd_usrp_source.block.yml and uhd_usrp_sink.block.yml
# with parameters for 32 channels, 8 motherboards
```

This script creates comprehensive block definitions with all UHD tuning parameters dynamically.

Sources: Referenced in architecture diagrams, implemented in `gr-uhd` module

## GUI Implementations

GRC provides two complete GUI implementations that share the same core data model:

### GTK GUI Architecture

The GTK implementation uses GTK+ 3 with GObject signals for communication:

**GTK Component Structure**

```mermaid
graph TB
    App["Application<br/>grc/gui/Application.py<br/>Gtk.Application subclass"]
    MainWin["MainWindow<br/>grc/gui/MainWindow.py<br/>Main window container"]
    Notebook["Notebook<br/>grc/gui/Notebook.py<br/>Tab container for flowgraphs"]
    Page["Page<br/>Each flowgraph tab"]
    
    BlockTree["BlockTreeWindow<br/>grc/gui/BlockTreeWindow.py<br/>Block selection panel"]
    Console["Console<br/>grc/gui/Console.py<br/>Output display"]
    VarEditor["VariableEditor<br/>grc/gui/VariableEditor.py<br/>Variable management"]
    
    DrawArea["DrawingArea<br/>grc/gui/DrawingArea.py<br/>Cairo canvas"]
    FlowGraphCanvas["FlowGraph<br/>grc/gui/canvas/flowgraph.py<br/>Drawable flowgraph"]
    
    Actions["Actions<br/>grc/gui/Actions.py<br/>Gio.SimpleAction registry"]
    
    App --> MainWin
    MainWin --> Notebook
    MainWin --> BlockTree
    MainWin --> Console
    MainWin --> VarEditor
    
    Notebook --> Page
    Page --> DrawArea
    DrawArea --> FlowGraphCanvas
    
    App --> Actions
    MainWin --> Actions
```

Sources: [grc/gui/Application.py:31-76](), [grc/gui/MainWindow.py:33-149](), [grc/gui/DrawingArea.py:17-84]()

### Action System

The GTK GUI uses a centralized action system for all user interactions:

```python
# From grc/gui/Actions.py
class Action(Gio.SimpleAction):
    name: str           # Action identifier
    label: str          # Menu label
    tooltip: str        # Tooltip text
    icon_name: str      # Icon identifier
    keypresses: List[str]  # Keyboard shortcuts
    
# Actions are registered globally
FLOW_GRAPH_NEW = actions.register("app.flowgraph.new", 
                                   label='_New',
                                   keypresses=["<Ctrl>n"])
```

All actions are connected to `Application._handle_action()` which dispatches to appropriate handlers. This includes file operations, editing, block manipulation, and code generation.

Sources: [grc/gui/Actions.py:132-230](), [grc/gui/Actions.py:246-742](), [grc/gui/Application.py:107-656]()

### Qt GUI Architecture

The Qt implementation provides equivalent functionality with Qt widgets:

**Qt Component Structure**

```mermaid
graph TB
    QApp["Application<br/>grc/gui_qt/grc.py<br/>QApplication"]
    MainWin["MainWindow<br/>grc/gui_qt/components/window.py<br/>QMainWindow"]
    TabWidget["QTabWidget<br/>Flowgraph tabs"]
    FlowView["FlowgraphView<br/>QGraphicsView"]
    
    BlockLib["BlockLibraryDock<br/>grc/gui_qt/components/block_library.py<br/>Block tree"]
    ConsoleDock["Console dock<br/>Output display"]
    VarDock["VariableEditorDock<br/>grc/gui_qt/components/variable_editor.py<br/>Variable table"]
    
    Scene["FlowgraphScene<br/>grc/gui_qt/components/canvas/flowgraph.py<br/>QGraphicsScene"]
    BlockItem["BlockGraphicsItem<br/>grc/gui_qt/components/canvas/block.py<br/>Visual block"]
    
    QActions["QAction objects<br/>createActions()"]
    
    QApp --> MainWin
    MainWin --> TabWidget
    MainWin --> BlockLib
    MainWin --> ConsoleDock
    MainWin --> VarDock
    
    TabWidget --> FlowView
    FlowView --> Scene
    Scene --> BlockItem
    
    MainWin --> QActions
```

Sources: [grc/gui_qt/components/window.py:69-236](), [grc/gui_qt/components/canvas/flowgraph.py:1-150](), [grc/gui_qt/components/block_library.py:1-50]()

### Canvas Rendering

Both implementations provide a visual canvas for flowgraph design:

**GTK**: Uses Cairo for 2D drawing - [grc/gui/DrawingArea.py:234-251]()
- `DrawingArea` handles mouse/keyboard events
- `FlowGraph` (canvas subclass) renders blocks, connections
- Drawing occurs in `draw()` callback

**Qt**: Uses QGraphicsScene/QGraphicsView framework - [grc/gui_qt/components/canvas/flowgraph.py]()
- `FlowgraphScene` manages graphics items
- `BlockGraphicsItem`, `ConnectionGraphicsItem` render elements
- Uses Qt's automatic scene management

Sources: [grc/gui/DrawingArea.py:17-262](), [grc/gui/canvas/flowgraph.py:45-105](), [grc/gui_qt/components/canvas/flowgraph.py:1-150]()

## Code Generation System

GRC transforms visual flowgraphs into executable Python or C++ code using Mako templates.

**Code Generation Workflow**

```mermaid
sequenceDiagram
    participant User
    participant GUI
    participant FlowGraph
    participant Generator
    participant Templates
    participant File
    participant Executor
    
    User->>GUI: Click Generate (F5)
    GUI->>FlowGraph: validate()
    FlowGraph-->>GUI: is_valid()
    
    alt Valid flowgraph
        GUI->>Generator: Generator(flow_graph, output_dir)
        Generator->>FlowGraph: get_option('generator_module')
        Generator->>Generator: Load workflow module
        
        Generator->>Templates: Render 'imports'
        Templates-->>Generator: Import statements
        
        Generator->>Templates: Render 'variables'
        Templates-->>Generator: Variable definitions
        
        Generator->>Templates: Render 'blocks'
        Templates-->>Generator: Block instantiation
        
        Generator->>Templates: Render 'connections'
        Templates-->>Generator: connect() calls
        
        Generator->>File: Write .py file
        
        alt Execute (F6)
            User->>GUI: Click Execute
            GUI->>Executor: ExecFlowGraphThread()
            Executor->>File: subprocess.Popen(python file)
        end
    end
```

Sources: [grc/core/generator/Generator.py:11-45](), [grc/gui/Application.py:636-665](), [grc/gui/Executor.py:18-66]()

### Generator Class

The `Generator` class is an adapter that loads the appropriate workflow-specific generator:

```python
# From grc/core/generator/Generator.py
class Generator:
    def __init__(self, flow_graph, output_dir):
        self.generator_class_name = flow_graph.get_option('generator_class_name')
        self.generator_module = flow_graph.get_option('generator_module')
        
        generator_module = importlib.import_module(self.generator_module)
        generator_cls = getattr(generator_module, self.generator_class_name)
        self._generator = generator_cls(flow_graph, output_dir)
```

The actual generator implementation is in workflow modules like:
- `gnuradio.grc.core.workflows.python_nogui` - Python without GUI
- `gnuradio.grc.core.workflows.qt_gui` - Python with Qt GUI
- `gnuradio.grc.core.workflows.cpp_nogui` - C++ code generation

Sources: [grc/core/generator/Generator.py:11-45]()

### Template System

Blocks define Mako templates for code generation in their YAML files:

```yaml
templates:
  imports: |
    from gnuradio import blocks
  
  make: |
    blocks.multiply_const_cc(${constant})
  
  callbacks:
  - set_k(${constant})
```

Templates have access to:
- `${}` expressions for parameter substitution
- Block attributes (`${id}`, `${label}`)
- Helper functions for formatting

The `MakoTemplates` class manages template rendering for each block - [grc/core/blocks/_templates.py]().

Sources: [grc/core/blocks/_templates.py](), Referenced in block YAML structure

### Workflow Types

Different workflow types generate different code structures:

| Workflow | Output | GUI | Entry Point |
|----------|--------|-----|-------------|
| `python_nogui` | Python script | None | `if __name__ == '__main__'` |
| `qt_gui` | Python with Qt | Qt GUI | `QApplication.exec_()` |
| `bokeh_gui` | Python with Bokeh | Web UI | Bokeh server |
| `no_gui` | Python module | None | Hier block class |
| `cpp_nogui` | C++ program | None | `main()` function |

The workflow is selected via the "Generate Options" parameter in the Options block.

Sources: Workflow modules in `grc/core/workflows/` directory

## Properties Dialog System

Both GUI implementations provide properties dialogs for editing block parameters:

**Properties Dialog Structure (GTK)**

```mermaid
graph TB
    PropsDialog["PropsDialog<br/>grc/gui/PropsDialog.py<br/>Gtk.Dialog"]
    Notebook["Gtk.Notebook<br/>Parameter tabs"]
    ParamBox["Parameter boxes<br/>Per category"]
    InputWidget["InputParam subclasses<br/>grc/gui/ParamWidgets.py"]
    
    DocsView["Documentation view<br/>SimpleTextDisplay"]
    CodeView["Code preview<br/>Optional"]
    ErrorView["Error messages<br/>SimpleTextDisplay"]
    
    PropsDialog --> Notebook
    PropsDialog --> DocsView
    PropsDialog --> CodeView
    PropsDialog --> ErrorView
    
    Notebook --> ParamBox
    ParamBox --> InputWidget
    
    EntryParam["EntryParam<br/>Single-line entry"]
    MultiLine["MultiLineEntryParam<br/>Multi-line text"]
    EnumParam["EnumParam<br/>Dropdown"]
    FileParam["FileParam<br/>File chooser"]
    
    InputWidget --> EntryParam
    InputWidget --> MultiLine
    InputWidget --> EnumParam
    InputWidget --> FileParam
```

Sources: [grc/gui/PropsDialog.py:17-110](), [grc/gui/ParamWidgets.py:65-230]()

### Parameter Widgets

Different parameter types get different input widgets:

```python
# From grc/gui/ParamWidgets.py
class InputParam(Gtk.HBox):
    """Base class for parameter input"""
    def _mark_changed(self):
        """Mark parameter as modified"""
    def _apply_change(self):
        """Validate and apply new value"""

class EntryParam(InputParam):
    """Single-line text entry"""
    
class EnumParam(InputParam):
    """Dropdown for enumerated options"""
    
class FileParam(InputParam):
    """File chooser button + entry"""
```

Parameter changes trigger:
1. `_mark_changed()` - Immediate visual feedback
2. `_apply_change()` on focus-out - Validation and update
3. `Block.rewrite()` - Re-evaluate block
4. `Block.validate()` - Check constraints

Sources: [grc/gui/ParamWidgets.py:65-444](), [grc/gui/PropsDialog.py:152-211]()

## Flowgraph File Format

Flowgraphs are saved as YAML files with `.grc` extension:

```yaml
options:
  parameters:
    id: my_flowgraph
    title: My Flowgraph
    generate_options: qt_gui
    # ... other options

blocks:
- id: samp_rate
  label: Sample Rate
  parameters:
    value: '32000'
- id: blocks_multiply_const_0
  label: Multiply Const
  parameters:
    const: '2.0'

connections:
- src_blk_id: source_block
  src_port_id: '0'
  snk_blk_id: sink_block
  snk_port_id: '0'
  params: {}

metadata:
  file_format: 2
  grc_version: 3.10.0.0
```

File format versions track compatibility:
- Version 1: Numeric port keys
- Version 2: Dictionary-based connections with parameters

Sources: [grc/core/FlowGraph.py:395-428](), [grc/core/FlowGraph.py:444-548](), [grc/core/Constants.py:33-39]()

### Import/Export Process

```python
# From grc/core/FlowGraph.py
class FlowGraph:
    def export_data(self) -> OrderedDict:
        """Serialize flowgraph to nested dict"""
        return {
            'options': self.options_block.export_data(),
            'blocks': [b.export_data() for b in self.blocks],
            'connections': [c.export_data() for c in self.connections],
            'metadata': {'file_format': 2, 'grc_version': version}
        }
    
    def import_data(self, data) -> bool:
        """Deserialize from dict, returns True if connection errors"""
        # Create blocks
        # Create connections with error handling
        # Validate flowgraph
```

Sources: [grc/core/FlowGraph.py:395-548]()

## Configuration System

GRC configuration is managed through `Config` class and stored in `gnuradio.conf`:

```python
# From grc/core/Config.py
class Config:
    name = 'GNU Radio Companion'
    version: str                    # GNU Radio version
    block_paths: List[str]          # Paths to search for blocks
    hier_block_lib_dir: str         # Hierarchical block output
    xterm_executable: str           # Terminal for execution
    editor: str                     # External editor command
    canvas_default_size: Tuple      # Default canvas size
    
    # Preference methods
    def main_window_size(self, size=None)
    def blocks_window_position(self, pos=None)
    def console_window_position(self, pos=None)
```

Configuration is loaded from:
1. System config: `/etc/gnuradio/conf.d/`
2. User config: `~/.gnuradio/config.conf`
3. Environment variables

Sources: Referenced in [grc/core/platform.py:36-53]()

## Platform and Block Loading

The `Platform` class orchestrates block loading and library management:

**Block Library Loading Process**

```mermaid
graph TB
    Platform["Platform.build_library()"]
    Cache["Cache<br/>cache_v2.json"]
    Scanner["_iter_files_in_block_path()"]
    Loader["load_block_description()"]
    Validator["schema_checker.validate()"]
    BlockClass["Block class creation"]
    Registry["blocks dict"]
    
    Platform --> Cache
    Cache --> Scanner
    Scanner --> Loader
    Loader --> Validator
    Validator --> BlockClass
    BlockClass --> Registry
    
    YAMLFiles["*.block.yml files<br/>From block_paths"]
    DomainFiles["*.domain.yml files"]
    
    Scanner --> YAMLFiles
    Scanner --> DomainFiles
```

Sources: [grc/core/platform.py:124-186]()

### Block Path Resolution

Block definitions are searched in multiple paths:

```python
# Default block paths
[
    '/usr/share/gnuradio/grc/blocks',           # System blocks
    '~/.grc_gnuradio',                          # User blocks
    '<PREFIX>/share/gnuradio/grc/blocks',       # Install prefix
]
```

The platform also supports:
- Hierarchical block libraries
- Out-of-tree (OOT) module blocks
- Dynamic block generation

Sources: [grc/core/platform.py:152-186]()

## Variable and Namespace Management

GRC maintains a namespace for evaluating expressions in parameters:

```python
# From grc/core/FlowGraph.py
class FlowGraph:
    namespace: dict                # Global namespace
    _eval_cache: dict              # Expression cache
    
    def _renew_namespace(self):
        """Rebuild namespace from imports, modules, parameters, variables"""
        namespace = self._reload_imports({})
        namespace = self._reload_modules(namespace)
        namespace = self._reload_parameters(namespace)
        namespace = self._reload_variables(namespace)
```

**Variable Evaluation Order:**
1. **Imports** - Python modules imported by blocks
2. **Modules** - Custom epy_module blocks
3. **Parameters** - Flowgraph parameters (for hier blocks)
4. **Variables** - Variable blocks sorted by dependency

Variables are automatically sorted to resolve dependencies using `expr_utils.sort_objects()`.

Sources: [grc/core/FlowGraph.py:229-308](), [grc/core/FlowGraph.py:63-84]()

This completes the documentation of GNU Radio Companion's architecture, covering the core data model, GUI implementations, code generation, and supporting systems.

---

