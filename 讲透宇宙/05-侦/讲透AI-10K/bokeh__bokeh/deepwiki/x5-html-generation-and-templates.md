<!-- source: DeepWiki mcp.deepwiki.com · repo bokeh/bokeh · extra page HTML Generation and Templates · fetched 2026-11-19 -->

# HTML Generation and Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/unit/bokeh/core/test_templates.py](tests/unit/bokeh/core/test_templates.py)

</details>



## Purpose and Scope

This document details the Jinja2-based template system that generates HTML output for Bokeh visualizations. It covers the core `file_html` function, the template files in `bokeh/core/_templates/`, and how templates coordinate with the Resources system to embed BokehJS code and plot data into various output formats.

For information about how Resources controls BokehJS loading modes (inline, CDN, server, absolute), see [Resource Management](#3.5.2). For the broader output API (output_file, output_notebook, show, save), see [Embedding and Output](#3.5).

---

## Template System Architecture

Bokeh uses Jinja2 templates located in `bokeh/core/_templates/` to generate HTML documents and JavaScript fragments. The template system supports multiple output targets:

- **Standalone HTML files** - Complete HTML documents with embedded visualizations
- **Plot divs** - HTML fragments containing only the plot container
- **Autoload scripts** - JavaScript that loads plots dynamically
- **Notebook integration** - Scripts for embedding in Jupyter environments

```mermaid
graph TB
    subgraph "Template Files"
        file_html_tpl["file.html<br/>(Complete page)"]
        plot_div_tpl["plot_div.html<br/>(Container only)"]
        doc_js_tpl["doc_js.js.jinja<br/>(Document serialization)"]
        autoload_js_tpl["autoload_js.js.jinja<br/>(Lazy loading)"]
        autoload_nb_tpl["autoload_nb_js.js.jinja<br/>(Notebook integration)"]
        js_resources_tpl["js_resources.html<br/>(Script tags)"]
        css_resources_tpl["css_resources.html<br/>(Style tags)"]
    end
    
    subgraph "Template Orchestration"
        templates_module["bokeh.core.templates"]
        env["Jinja2 Environment"]
        get_template["get_template()"]
    end
    
    subgraph "Usage Points"
        file_html_func["file_html()"]
        components_func["components()"]
        autoload_static["autoload_static()"]
        notebook_div["notebook_div()"]
    end
    
    templates_module --> env
    env --> get_template
    get_template --> file_html_tpl
    get_template --> plot_div_tpl
    get_template --> doc_js_tpl
    get_template --> autoload_js_tpl
    get_template --> autoload_nb_tpl
    get_template --> js_resources_tpl
    get_template --> css_resources_tpl
    
    file_html_func --> file_html_tpl
    components_func --> plot_div_tpl
    autoload_static --> autoload_js_tpl
    notebook_div --> autoload_nb_tpl
    
    file_html_tpl --> plot_div_tpl
    file_html_tpl --> js_resources_tpl
    file_html_tpl --> css_resources_tpl
    file_html_tpl --> doc_js_tpl
```

**Sources:** [bokeh/core/templates.py](), [bokeh/core/_templates/]()

---

## The `file_html` Function

The `file_html` function in `bokeh/embed.py` is the central orchestrator for HTML generation. It coordinates template rendering, resource management, and document serialization.

```mermaid
graph LR
    subgraph "Input"
        models["Plot/Layout models"]
        resources["Resources object"]
        title["Title string"]
        template["Template string/file"]
    end
    
    subgraph "file_html Processing"
        validate["Validate models"]
        serialize["Serialize document<br/>to JSON"]
        render_resources["Render js_resources.html<br/>css_resources.html"]
        render_doc["Render doc_js.js.jinja"]
        render_main["Render file.html or<br/>custom template"]
    end
    
    subgraph "Output"
        html_doc["Complete HTML string"]
    end
    
    models --> file_html
    resources --> file_html
    title --> file_html
    template --> file_html
    
    file_html --> validate
    validate --> serialize
    serialize --> render_resources
    render_resources --> render_doc
    render_doc --> render_main
    render_main --> html_doc
```

The function signature and key behavior:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `models` | Model or Sequence[Model] | Plot(s) or layout(s) to embed |
| `resources` | Resources | Controls BokehJS loading mode |
| `title` | str | HTML document title |
| `template` | str or Template | Custom template (optional) |
| `template_variables` | dict | Additional variables for template |

**Sources:** [bokeh/embed.py](), [tests/unit/bokeh/core/test_templates.py:59-63]()

---

## Key Template Files

### file.html

The main template for complete HTML documents. It includes DOCTYPE, HTML structure, head section with resources, and body with plot container.

**Template composition:**
- Includes `js_resources.html` in `<head>`
- Includes `css_resources.html` in `<head>`
- Includes `plot_div.html` in `<body>`
- Includes `doc_js.js.jinja` as inline script

**Variables received:**
- `title` - Document title
- `bokeh_js` - Rendered JavaScript resources
- `bokeh_css` - Rendered CSS resources
- `plot_div` - Rendered plot container
- `docs_json` - Serialized document JSON
- `base` - Base URL for relative resources

### plot_div.html

Generates the HTML container element for a plot. Creates a `<div>` with appropriate Bokeh-specific classes and data attributes.

**Output structure:**
```html
<div class="bk-root" id="<plot-id>"></div>
```

### doc_js.js.jinja

Generates JavaScript that deserializes the document JSON and renders the visualization into the DOM.

**Key responsibilities:**
1. Parse document JSON
2. Call `Bokeh.embed.embed_item(docs_json, render_item)`
3. Handle rendering into specific container IDs

### autoload_js.js.jinja

Creates a JavaScript snippet for lazy-loading plots from external URLs. Used by `autoload_static()` and `autoload_server()` functions.

**Mechanism:**
- Dynamically creates script tags for BokehJS resources
- Fetches plot JSON from specified URL
- Embeds plot once resources are loaded

### autoload_nb_js.js.jinja

**Critical template for Jupyter notebook integration.** This template has special integrity protection due to its importance for notebook functionality.

```mermaid
graph TB
    subgraph "Notebook Integration Flow"
        output_notebook["output_notebook()"]
        notebook_div["notebook_div()"]
        render_tpl["Render autoload_nb_js.js.jinja"]
        display["IPython.display.HTML()"]
    end
    
    subgraph "Template Output"
        check_bokeh["Check if Bokeh.embed exists"]
        load_resources["Load BokehJS if needed"]
        render_plot["Render plot into cell"]
        element_id["Generate unique element ID"]
    end
    
    output_notebook --> notebook_div
    notebook_div --> render_tpl
    render_tpl --> check_bokeh
    check_bokeh --> load_resources
    load_resources --> render_plot
    render_plot --> display
    
    element_id --> render_plot
```

**Special considerations:**
- Must handle multiple plots in same notebook
- Must detect if BokehJS already loaded
- Must work with notebook_load.html resource loading
- Cannot use `document.write()` (breaks in notebooks)

**Sources:** [bokeh/core/_templates/autoload_nb_js.js.jinja](), [tests/unit/bokeh/core/test_templates.py:67-79]()

### js_resources.html and css_resources.html

These templates generate `<script>` and `<link>` tags for BokehJS resources based on the ResourcesMode.

**js_resources.html behavior by mode:**

| Mode | Output |
|------|--------|
| `inline` | `<script>` tags with full BokehJS code inline |
| `cdn` | `<script src="https://cdn.bokeh.org/...">` tags |
| `server` | `<script src="/static/js/bokeh.js">` tags |
| `absolute` | `<script src="file:///path/to/bokeh.js">` tags |
| `relative` | `<script src="../bokeh.js">` tags |

**css_resources.html** follows similar pattern for CSS files.

**Sources:** [bokeh/core/_templates/js_resources.html](), [bokeh/core/_templates/css_resources.html]()

---

## Template Rendering Process

```mermaid
graph TD
    subgraph "Python API Call"
        show_call["show(plot)"]
        save_call["save(plot, 'file.html')"]
        file_html_call["file_html(plot, resources)"]
    end
    
    subgraph "Document Preparation"
        get_doc["Get or create Document"]
        add_models["Add models to document"]
        serialize_doc["Serialize to JSON<br/>(util/serialization.py)"]
    end
    
    subgraph "Resource Processing"
        res_obj["Resources object"]
        determine_mode["Determine ResourcesMode"]
        get_urls["Get JS/CSS URLs or content"]
    end
    
    subgraph "Template Rendering"
        load_tpl["Load Jinja2 template"]
        render_resources["Render js_resources.html<br/>css_resources.html"]
        render_plot_div["Render plot_div.html"]
        render_doc_js["Render doc_js.js.jinja"]
        render_file["Render file.html"]
    end
    
    subgraph "Output"
        html_string["HTML string"]
        write_file["Write to file"]
        open_browser["Open in browser"]
    end
    
    show_call --> file_html_call
    save_call --> file_html_call
    
    file_html_call --> get_doc
    get_doc --> add_models
    add_models --> serialize_doc
    
    file_html_call --> res_obj
    res_obj --> determine_mode
    determine_mode --> get_urls
    
    serialize_doc --> load_tpl
    get_urls --> render_resources
    render_resources --> render_plot_div
    serialize_doc --> render_doc_js
    
    render_resources --> render_file
    render_plot_div --> render_file
    render_doc_js --> render_file
    
    render_file --> html_string
    html_string --> write_file
    html_string --> open_browser
```

**Template variable flow:**

1. **Document serialization** - `util/serialization.py` converts Python models to JSON
2. **Resource rendering** - `Resources.render()` generates script/link tags
3. **Plot div generation** - Creates container with unique IDs
4. **Document JavaScript** - Embeds JSON and rendering code
5. **Final composition** - Assembles all parts into complete HTML

**Sources:** [bokeh/embed.py](), [bokeh/util/serialization.py](), [bokeh/resources.py]()

---

## Template Data Context

Each template receives specific context variables during rendering:

### file.html Context

```
{
    "title": str,
    "bokeh_js": str,        # Rendered js_resources.html
    "bokeh_css": str,       # Rendered css_resources.html
    "plot_div": str,        # Rendered plot_div.html
    "docs_json": str,       # JSON.stringify(docs)
    "render_items": list,   # Plot render specifications
    "base": str,            # Base URL for relative paths
}
```

### autoload_nb_js.js.jinja Context

```
{
    "docs_json": str,       # Serialized document
    "render_items": list,   # What to render where
    "element_id": str,      # Target DOM element
}
```

### js_resources.html Context

```
{
    "js_raw": list,         # Inline JavaScript content (inline mode)
    "js_files": list,       # JavaScript URLs (CDN/server/absolute modes)
}
```

**Sources:** [bokeh/core/templates.py](), [bokeh/embed.py]()

---

## Notebook Integration and Template Integrity

The `autoload_nb_js.js.jinja` template requires special protection because changes can break Jupyter notebook integration. The test suite includes SHA256 hash verification:

```mermaid
graph LR
    subgraph "Template Change Detection"
        template_file["autoload_nb_js.js.jinja"]
        compute_hash["Compute SHA256 hash"]
        pinned_hash["Pinned hash in test"]
        compare["Compare hashes"]
    end
    
    subgraph "Test Outcome"
        match["Hashes match<br/>✓ Test passes"]
        mismatch["Hashes differ<br/>✗ Test fails with warning"]
    end
    
    template_file --> compute_hash
    compute_hash --> compare
    pinned_hash --> compare
    
    compare --> match
    compare --> mismatch
```

**Protection mechanism:**

[tests/unit/bokeh/core/test_templates.py:65-79]() defines:
- `pinned_template_sha256` - Expected hash of template
- `test_autoload_template_has_changed()` - Verification test

**Purpose of protection:**
1. Prevents accidental breaking changes to notebook integration
2. Forces developer awareness when modifying this template
3. Ensures proper testing before template updates
4. Documents that this template is critical infrastructure

**When hash mismatch occurs:**
1. Verify notebook integration still works
2. Test in multiple Jupyter environments (classic, JupyterLab)
3. Update pinned hash in test file
4. Document changes in commit message

**Sources:** [tests/unit/bokeh/core/test_templates.py:65-79](), [bokeh/core/_templates/autoload_nb_js.js.jinja]()

---

## Template Testing

The test suite includes multiple validation strategies for templates:

### Formatting Tests

**No whitespace at top of HTML:**
[tests/unit/bokeh/core/test_templates.py:81-84]() ensures generated HTML starts immediately with `<!DOCTYPE>`, not whitespace. This prevents rendering quirks in some browsers.

**Script tag placement:**
[tests/unit/bokeh/core/test_templates.py:91-95]() verifies that opening and closing script tags never appear on the same line with the closing tag before the opening tag. This prevents JavaScript parsing errors.

```python
def test_dont_start_script_on_same_line_after_another_ends(mode):
    lines = get_html_lines(mode)
    for line in lines:
        if "<script" in line and "</script" in line:
            assert line.rfind("<script") < line.rfind("</script")
```

### Resource Mode Testing

Tests run against all ResourcesMode values to ensure templates handle each mode correctly:

| Mode | Test Coverage |
|------|---------------|
| `inline` | Full BokehJS embedded |
| `cdn` | External CDN links |
| `server` | Bokeh server paths |
| `absolute` | Absolute file paths |
| `relative` | Relative paths (non-Windows) |

**Test execution:**
[tests/unit/bokeh/core/test_templates.py:86-95]() parametrizes tests across modes using `pytest.mark.parametrize("mode", MODES)`.

### Template Integrity Testing

As discussed above, critical templates have hash-based integrity checks to prevent accidental breaking changes.

**Sources:** [tests/unit/bokeh/core/test_templates.py]()

---

## Template Locations and Organization

```
bokeh/core/_templates/
├── file.html                    # Main HTML document template
├── plot_div.html                # Plot container div
├── doc_js.js.jinja              # Document deserialization JS
├── autoload_js.js.jinja         # Dynamic plot loading
├── autoload_nb_js.js.jinja      # Jupyter notebook integration (PROTECTED)
├── notebook_load.html           # Notebook BokehJS loading
├── js_resources.html            # JavaScript resource tags
├── css_resources.html           # CSS resource tags
└── macros.html                  # Shared Jinja2 macros
```

**Template selection logic:**
1. `file_html()` uses `file.html` by default
2. Custom templates can be passed via `template` parameter
3. Component functions use specific templates (e.g., `components()` uses `plot_div.html`)
4. Template extension allows customization of headers, footers, etc.

**Sources:** [bokeh/core/_templates/](), [bokeh/core/templates.py]()

---

## Summary

The template system provides flexible HTML generation through:

| Component | Purpose | Critical? |
|-----------|---------|-----------|
| `file_html()` | Main orchestration function | High |
| `file.html` | Complete HTML document structure | High |
| `autoload_nb_js.js.jinja` | Notebook integration | **Critical** (hash-protected) |
| `doc_js.js.jinja` | Document deserialization | High |
| `js_resources.html` | BokehJS loading tags | High |
| `plot_div.html` | Plot container generation | Medium |
| Template tests | Prevent regressions | High |

The system coordinates with the Resources module ([see Resource Management](#3.5.2)) to support multiple deployment scenarios while maintaining a consistent API for users.

---

