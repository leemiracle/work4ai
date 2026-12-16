<!-- source: DeepWiki mcp.deepwiki.com · repo treeverse/dvc · page 6 Visualization and Metrics · fetched 2026-11-19 -->

# Visualization and Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [dvc/commands/plots.py](dvc/commands/plots.py)
- [dvc/output.py](dvc/output.py)
- [dvc/render/converter/__init__.py](dvc/render/converter/__init__.py)
- [dvc/render/match.py](dvc/render/match.py)
- [dvc/repo/collect.py](dvc/repo/collect.py)
- [dvc/repo/index.py](dvc/repo/index.py)
- [dvc/repo/plots/__init__.py](dvc/repo/plots/__init__.py)
- [dvc/stage/__init__.py](dvc/stage/__init__.py)
- [dvc/utils/plots.py](dvc/utils/plots.py)
- [pyproject.toml](pyproject.toml)
- [tests/func/plots/test_show.py](tests/func/plots/test_show.py)
- [tests/func/test_repo_index.py](tests/func/test_repo_index.py)
- [tests/integration/plots/test_plots.py](tests/integration/plots/test_plots.py)
- [tests/unit/command/test_plots.py](tests/unit/command/test_plots.py)
- [tests/unit/render/test_match.py](tests/unit/render/test_match.py)
- [tests/unit/utils/test_plots.py](tests/unit/utils/test_plots.py)

</details>



## Purpose and Scope

This document covers DVC's visualization and metrics tracking system, which enables tracking, comparing, and visualizing ML experiment results across different revisions. The system handles both structured data plots (JSON, YAML, CSV, TSV) and image-based visualizations (PNG, JPG, SVG).

For information about experiment management and execution, see [Experiment Management](#5). For pipeline definition and execution, see [Pipeline Operations](#4).

## Core Concepts

### Metrics and Plots

DVC distinguishes between two types of output decorations:

| Type | Purpose | Storage | Visualization |
|------|---------|---------|---------------|
| **Metrics** | Scalar/structured performance values | Text files (JSON, YAML) | Tables, comparison views |
| **Plots** | Visual data representations | Data files or images | Interactive charts, images |

Both are defined as properties on `Output` objects and tracked in `.dvc` or `dvc.yaml` files.

**Sources:**
- [dvc/output.py:281-303]()
- [dvc/stage/__init__.py:202-204]()

### Output Decoration Properties

Outputs can be marked with special properties in pipeline definitions:

```yaml
stages:
  train:
    cmd: python train.py
    outs:
      - model.pkl
    metrics:
      - metrics.json
    plots:
      - plots/confusion.json:
          template: confusion
          x: actual
          y: predicted
```

**Sources:**
- [dvc/output.py:287-302]()
- [dvc/repo/plots/__init__.py:569-579]()

## Architecture Overview

```mermaid
graph TB
    subgraph "User Interface"
        CLI["CLI Commands<br/>(CmdPlotsShow, CmdPlotsDiff)"]
        API["Python API<br/>repo.plots"]
    end
    
    subgraph "Collection Layer"
        Plots["Plots Class<br/>dvc/repo/plots/__init__.py"]
        Collect["collect()<br/>Gather definitions & sources"]
        Index["Index<br/>metrics, plots properties"]
    end
    
    subgraph "Data Sources"
        OutputPlots["Plot Outputs<br/>from stages"]
        PipelineDefs["Pipeline Definitions<br/>dvc.yaml plots section"]
        Files["File Targets<br/>ad-hoc files"]
    end
    
    subgraph "Processing Layer"
        PlotsData["PlotsData<br/>Organize by revision"]
        Parse["parse()<br/>Load file data"]
        Converters["Converters<br/>VegaConverter, ImageConverter"]
    end
    
    subgraph "Rendering Layer"
        Match["match_defs_renderers()<br/>Create renderers"]
        Renderers["Renderers<br/>VegaRenderer, ImageRenderer"]
        Output["HTML/JSON Output<br/>dvc_render.render_html()"]
    end
    
    CLI --> Plots
    API --> Plots
    Plots --> Collect
    Collect --> Index
    Collect --> OutputPlots
    Collect --> PipelineDefs
    Collect --> Files
    
    OutputPlots --> PlotsData
    PipelineDefs --> PlotsData
    Files --> Parse
    Parse --> PlotsData
    
    PlotsData --> Match
    Match --> Converters
    Converters --> Renderers
    Renderers --> Output
    
    style Plots fill:#e1f5ff
    style Match fill:#fff4e1
    style Renderers fill:#e1ffe1
```

**Sources:**
- [dvc/repo/plots/__init__.py:70-273]()
- [dvc/commands/plots.py:53-154]()
- [dvc/render/match.py:68-132]()

## Plot Collection System

### Collection Architecture

The `Plots` class coordinates plot collection through a multi-stage process:

```mermaid
graph LR
    subgraph "Stage 1: Collect Definitions"
        CollectDefs["_collect_definitions()"]
        OutputPlotsDef["_collect_output_plots()"]
        PipelineDef["_collect_pipeline_files()"]
    end
    
    subgraph "Stage 2: Resolve Data"
        DataSources["_collect_data_sources()"]
        UnpackDir["unpack_if_dir()"]
        ParseFn["parse() callable"]
    end
    
    subgraph "Stage 3: Load Data"
        Resolve["_resolve_data_sources()"]
        ThreadPool["ThreadPoolExecutor"]
    end
    
    CollectDefs --> OutputPlotsDef
    CollectDefs --> PipelineDef
    CollectDefs --> DataSources
    
    DataSources --> UnpackDir
    DataSources --> ParseFn
    
    ParseFn --> Resolve
    Resolve --> ThreadPool
```

**Sources:**
- [dvc/repo/plots/__init__.py:74-156]()
- [dvc/repo/plots/__init__.py:507-528]()
- [dvc/repo/plots/__init__.py:280-314]()

### Collection Methods

#### From Pipeline Outputs

Plots marked in stage outputs are collected via the `Index`:

```python
# In dvc/repo/plots/__init__.py
for plot in repo.index.plots:
    plot_props = _plot_props(plot)
    dvcfile = plot.stage.dvcfile
    config_path = _relpath(fs, dvcfile.path)
```

**Sources:**
- [dvc/repo/plots/__init__.py:394-411]()
- [dvc/repo/index.py:456-459]()

#### From Pipeline Definitions

Top-level plot definitions in `dvc.yaml`:

```python
# Structure: repo.index._plots = {dvcfile_path: [plot_definitions]}
top_plots = repo.index._plots
for dvcfile, plots_def in top_plots.items():
    dvcfile_defs_dict = {}
    for elem in plots_def:
        if isinstance(elem, str):
            dvcfile_defs_dict[elem] = None
        else:
            k, v = next(iter(elem.items()))
            dvcfile_defs_dict[k] = v
```

**Sources:**
- [dvc/repo/plots/__init__.py:486-504]()
- [dvc/repo/index.py:300-301]()

#### From File Targets

Direct file targets without stage association:

```python
for target in targets:
    if not result or fs.exists(target):
        unpacked = unpack_if_dir(fs, target, props=props, onerror=onerror)
        dpath.merge(result[""], unpacked)
```

**Sources:**
- [dvc/repo/plots/__init__.py:523-526]()
- [dvc/repo/plots/__init__.py:531-544]()

### Data Source Resolution

Plot data is loaded lazily via callable data sources:

```python
res[fs_path] = {
    "props": joined_props,
    "data_source": partial(
        parse,
        fs,
        fs_path,
        props=joined_props,
        onerror=onerror,
    )
}
```

The `parse()` function handles multiple formats:

| Format | Extension | Handler |
|--------|-----------|---------|
| JSON | `.json` | `PARSERS["json"]` |
| YAML | `.yaml`, `.yml` | `PARSERS["yaml"]` |
| CSV | `.csv` | `_load_sv()` with `,` delimiter |
| TSV | `.tsv` | `_load_sv()` with `\t` delimiter |
| Images | `.jpg`, `.png`, `.svg` | Binary read |

**Sources:**
- [dvc/repo/plots/__init__.py:159-187]()
- [dvc/repo/plots/__init__.py:548-566]()
- [dvc/repo/plots/__init__.py:582-592]()

## Metrics Tracking

### Metrics Collection

Metrics are accessed through the `Index` class:

```python
# In Index class
@property
def metrics(self) -> Iterator["Output"]:
    for output in self.outs:
        if output.is_metric:
            yield output
```

The `Index.metric_keys` property provides data index keys for metrics:

```python
@cached_property
def metric_keys(self) -> dict[str, set["DataIndexKey"]]:
    by_workspace = defaultdict(set)
    by_workspace["repo"] = set()
    
    for out in self.outs:
        if not out.metric:
            continue
        workspace, key = out.index_key
        by_workspace[workspace].add(key)
    
    # Also collect top-level metrics not in stages
    for path in _collect_top_level_metrics(self.repo):
        key = self.repo.fs.relparts(path, self.repo.root_dir)
        by_workspace["repo"].add(key)
    
    return dict(by_workspace)
```

**Sources:**
- [dvc/repo/index.py:450-453]()
- [dvc/repo/index.py:498-516]()

### Metric Verification

Outputs marked as metrics undergo validation:

```python
def verify_metric(self):
    if self.fs.protocol != "local":
        raise DvcException(f"verify metric is not supported for {self.protocol}")
    if not self.metric:
        return
    
    if not os.path.exists(self.fs_path):
        return
    
    if os.path.isdir(self.fs_path):
        msg = "directory '%s' cannot be used as %s."
        logger.debug(msg, str(self), "metrics")
        return
    
    if not istextfile(self.fs_path, self.fs):
        raise DvcException(
            f"binary file '{self.fs_path}' cannot be used as metrics."
        )
```

**Sources:**
- [dvc/output.py:893-910]()
- [dvc/output.py:702-703]()

### Metrics vs Plots Output Properties

Both are stored as properties on `Output` objects:

```python
# In Output.__init__()
self.metric = False if self.IS_DEPENDENCY else metric
self.plot = False if self.IS_DEPENDENCY else plot

# In dumpd() - serialization
if self.metric:
    ret[self.PARAM_METRIC] = self.metric

if self.plot:
    ret[self.PARAM_PLOT] = self.plot
```

**Sources:**
- [dvc/output.py:388-389]()
- [dvc/output.py:868-872]()

## Rendering System

### Renderer Matching

The `match_defs_renderers()` function converts collected data into renderers:

```mermaid
graph TB
    PlotsData["PlotsData<br/>Organized by revision"]
    GroupDefs["group_definitions()<br/>Group by plot_id"]
    
    subgraph "Per Plot ID"
        SquashProps["_squash_plots_properties()<br/>Merge properties"]
        InferSources["infer_data_sources()<br/>Determine files"]
        GetData["get_definition_data()<br/>Load from sources"]
        Converter["Converter<br/>VegaConverter or ImageConverter"]
        FlatDP["flat_datapoints()<br/>Format data"]
    end
    
    CreateRenderer["Create Renderer<br/>VegaRenderer or ImageRenderer"]
    RenderWithErrors["RendererWithErrors<br/>(renderer, src_errors, def_errors)"]
    
    PlotsData --> GroupDefs
    GroupDefs --> SquashProps
    GroupDefs --> InferSources
    InferSources --> GetData
    GetData --> Converter
    Converter --> FlatDP
    SquashProps --> CreateRenderer
    FlatDP --> CreateRenderer
    CreateRenderer --> RenderWithErrors
```

**Sources:**
- [dvc/render/match.py:68-132]()
- [dvc/render/match.py:31-60]()
- [dvc/render/match.py:23-28]()

### Renderer Types

DVC uses two primary renderer types from `dvc-render`:

```python
if ImageRenderer.matches(inner_id, None):
    renderer_cls = ImageRenderer
    renderer_id = inner_id
else:
    renderer_cls = VegaRenderer
    renderer_id = plot_id

converter = _get_converter(renderer_cls, inner_id, props, definitions_data)
```

**Image Renderer**: For binary image files (`.jpg`, `.png`, `.svg`)
- Data stored as raw bytes
- No conversion needed
- Displayed directly in HTML

**Vega Renderer**: For structured data files
- Converts data to Vega-Lite specification
- Supports interactive charts
- Uses templates (linear, scatter, confusion matrix, etc.)

**Sources:**
- [dvc/render/match.py:97-104]()
- [dvc/repo/plots/__init__.py:39]()

### Converter System

Converters transform raw data into renderer-compatible formats:

```python
class Converter:
    def __init__(
        self,
        plot_id: str,
        data: Optional[dict[str, Any]] = None,
        properties: Optional[dict] = None,
    ):
        self.plot_id = plot_id
        self.properties = properties or {}
        self.data = data or {}
    
    def flat_datapoints(self, revision: str) -> tuple[list[dict], dict]:
        raise NotImplementedError
```

The `VegaConverter` adds revision and field metadata to datapoints:

```python
plot_datapoints = []
for rev, inner_id, plot_definition in group:
    dps, rev_props = converter.flat_datapoints(rev)
    if dps and rev not in revs:
        revs.append(rev)
    plot_datapoints.extend(dps)
```

**Sources:**
- [dvc/render/converter/__init__.py:4-20]()
- [dvc/render/match.py:111-121]()

### Output Generation

Final output is generated based on user request:

```python
# HTML output
render_html(
    renderers=renderers,
    output_file=output_file,
    html_template=self._html_template_path(),
)

# JSON output
_show_json(renderers_with_errors, self.args.split, errors=errors)

# Vega specification output
renderer = first(filter(lambda r: r.TYPE == "vega", renderers))
if renderer:
    ui.write_json(renderer.get_filled_template())
```

**Sources:**
- [dvc/commands/plots.py:131-138]()
- [dvc/commands/plots.py:112-119]()
- [dvc/commands/plots.py:123-126]()

## CLI Commands

### Command Structure

```mermaid
graph TB
    PlotsCmd["plots<br/>Base command"]
    
    Show["show<br/>CmdPlotsShow"]
    Diff["diff<br/>CmdPlotsDiff"]
    Modify["modify<br/>CmdPlotsModify"]
    Templates["templates<br/>CmdPlotsTemplates"]
    
    ShowFunc["repo.plots.show()"]
    DiffFunc["repo.plots.diff()"]
    ModifyFunc["repo.plots.modify()"]
    
    PlotsCmd --> Show
    PlotsCmd --> Diff
    PlotsCmd --> Modify
    PlotsCmd --> Templates
    
    Show --> ShowFunc
    Diff --> DiffFunc
    Modify --> ModifyFunc
```

**Sources:**
- [dvc/commands/plots.py:206-321]()
- [dvc/commands/plots.py:156-173]()

### Command Details

#### plots show

Visualizes plots from the current workspace:

```python
class CmdPlotsShow(CmdPlots):
    UNINITIALIZED = True
    
    def _func(self, *args, **kwargs):
        return self.repo.plots.show(*args, **kwargs)
```

Options:
- `targets`: Specific files or plot IDs to show
- `-t/--template`: Vega template to use
- `-x/-y`: Field names for axes
- `--title`, `--x-label`, `--y-label`: Display properties
- `--show-vega`: Output Vega spec instead of HTML
- `--json`: Output JSON format

**Sources:**
- [dvc/commands/plots.py:156-160]()
- [dvc/commands/plots.py:222-243]()

#### plots diff

Compares plots across multiple revisions:

```python
class CmdPlotsDiff(CmdPlots):
    UNINITIALIZED = True
    
    def _func(self, *args, **kwargs):
        return self.repo.plots.diff(
            *args,
            revs=self.args.revisions,
            experiment=self.args.experiment,
            **kwargs,
        )
```

Options:
- `revisions`: Git commits or experiment names to compare
- `--targets`: Specific plots to visualize
- All properties options from `show`

**Sources:**
- [dvc/commands/plots.py:163-172]()
- [dvc/commands/plots.py:245-278]()

#### plots modify

Updates plot properties in stage definitions:

```python
def modify(self, path, props=None, unset=None):
    props = props or {}
    template = props.get("template")
    if template:
        get_template(template, self.templates_dir)
    
    (out,) = self.repo.find_outs_by_path(path)
    if not out.plot and unset is not None:
        raise NotAPlotError(out)
    
    if not isinstance(out.plot, dict):
        out.plot = {}
    
    if unset:
        self._unset(out, unset)
    
    out.plot.update(props)
    out.verify_metric()
    out.stage.dump(update_lock=False)
```

**Sources:**
- [dvc/repo/plots/__init__.py:241-267]()
- [dvc/commands/plots.py:175-180]()

#### plots templates

Lists available Vega templates or shows template specification:

```python
class CmdPlotsTemplates(CmdBase):
    def run(self):
        from dvc_render.vega_templates import TEMPLATES
        
        target = self.args.template
        if target:
            for template in TEMPLATES:
                if target == template.DEFAULT_NAME:
                    ui.write_json(template.DEFAULT_CONTENT)
                    return 0
            raise InvalidArgumentError(f"Unexpected template: {target}.")
        
        for template in TEMPLATES:
            ui.write(template.DEFAULT_NAME)
```

**Sources:**
- [dvc/commands/plots.py:183-203]()
- [dvc/commands/plots.py:304-321]()

## Data Flow

### End-to-End Plot Generation Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI as CLI Command
    participant Plots as Plots Class
    participant Index
    participant Collect as Collection
    participant Parse as Parser
    participant Match as Matcher
    participant Renderer
    participant Output as Output Files
    
    User->>CLI: dvc plots show
    CLI->>Plots: plots.show(targets, props)
    
    Plots->>Index: Access repo.index
    Index->>Index: Get plots, metrics properties
    
    Plots->>Collect: collect(targets, revs)
    
    loop For each revision
        Collect->>Index: Get pipeline definitions
        Collect->>Index: Get output plots
        Collect->>Collect: Collect file targets
        
        Collect->>Parse: Create data_source callables
        Note over Parse: Lazy loading via partial()
    end
    
    Collect-->>Plots: Return plot data structure
    
    Plots->>Plots: _resolve_data_sources()
    Plots->>Parse: Execute data_source callables
    Parse-->>Plots: Loaded data
    
    Plots->>Match: match_defs_renderers(data)
    
    loop For each plot_id
        Match->>Match: group_definitions()
        Match->>Match: _squash_plots_properties()
        Match->>Match: infer_data_sources()
        Match->>Match: get_definition_data()
        Match->>Renderer: Create VegaRenderer/ImageRenderer
    end
    
    Match-->>Plots: List of RendererWithErrors
    
    Plots->>Output: render_html(renderers)
    Output-->>User: HTML visualization file
```

**Sources:**
- [dvc/repo/plots/__init__.py:189-223]()
- [dvc/repo/plots/__init__.py:280-314]()
- [dvc/render/match.py:68-132]()
- [dvc/commands/plots.py:75-148]()

### Error Handling

The system tracks errors at multiple levels:

```python
class RendererWithErrors(NamedTuple):
    renderer: "Renderer"
    source_errors: dict[str, dict[str, Exception]]  # {rev: {source: error}}
    definition_errors: dict[str, Exception]          # {rev: error}
```

Errors are collected during:
1. **Data source loading**: File not found, encoding errors, parse errors
2. **Definition processing**: Invalid plot configuration, missing files
3. **Conversion**: Data format mismatches, template errors

**Sources:**
- [dvc/render/match.py:62-66]()
- [dvc/render/match.py:84-117]()
- [dvc/repo/plots/__init__.py:34-36]()

## Index Integration

### Data Keys for Filtering

The `Index` class provides specialized key collections for metrics, plots, and params:

```python
@cached_property
def metric_keys(self) -> dict[str, set["DataIndexKey"]]:
    # Keys for all metric outputs
    
@cached_property
def plot_keys(self) -> dict[str, set["DataIndexKey"]]:
    # Keys for all plot outputs + plot sources
    
@cached_property
def param_keys(self) -> dict[str, set["DataIndexKey"]]:
    # Keys for all param files
```

These are used for filtered views and targeted operations:

```python
def _types_filter(self, types, out):
    ws, okey = out.index_key
    for typ in types:
        if typ == "plots":
            keys = self.plot_keys
        elif typ == "metrics":
            keys = self.metric_keys
        elif typ == "params":
            keys = self.param_keys
```

**Sources:**
- [dvc/repo/index.py:498-553]()
- [dvc/repo/index.py:653-671]()

### Plot Sources Collection

Plot sources are collected from pipeline definitions:

```python
@cached_property
def _plot_sources(self) -> list[str]:
    from dvc.repo.plots import _collect_pipeline_files
    
    sources: list[str] = []
    for data in _collect_pipeline_files(self.repo, [], {}).values():
        for plot_id, props in data.get("data", {}).items():
            if isinstance(props.get("y"), dict):
                sources.extend(props["y"])
                if isinstance(props.get("x"), dict):
                    sources.extend(props["x"])
            else:
                sources.append(plot_id)
    return sources
```

**Sources:**
- [dvc/repo/index.py:467-479]()
- [dvc/repo/index.py:537-552]()

---

