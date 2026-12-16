<!-- source: DeepWiki mcp.deepwiki.com · repo bokeh/bokeh · extra page Resource Management · fetched 2026-11-19 -->

# Resource Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/unit/bokeh/core/test_templates.py](tests/unit/bokeh/core/test_templates.py)

</details>



## Purpose and Scope

This document explains how Bokeh manages the loading of BokehJS JavaScript and CSS resources in generated HTML output. The `Resources` class and `ResourcesMode` type control how `<script>` and `<link>` tags reference BokehJS assets, supporting different deployment scenarios from self-contained standalone files to server-hosted applications.

For information about the HTML generation process and Jinja2 templates that consume these resources, see [HTML Generation and Templates](#3.5.1). For details about output targets and embedding mechanisms, see [Embedding and Output](#3.5).

## Overview

When Bokeh generates HTML output (via `file_html`, `output_file`, `output_notebook`, etc.), it must include the BokehJS library and CSS styles. The `Resources` class provides a configurable abstraction for specifying **how** these assets should be loaded—whether embedded inline, loaded from a CDN, served by Bokeh server, or referenced via absolute/relative paths.

The choice of resource mode affects:
- **File size**: Inline mode creates large self-contained files; CDN mode creates minimal files
- **Network requirements**: Inline mode works offline; CDN mode requires internet access
- **Deployment complexity**: Different modes suit different hosting environments

## ResourcesMode Options

Bokeh supports five distinct resource loading strategies through the `ResourcesMode` type. Each mode generates different HTML for including BokehJS assets.

### Supported Modes

| Mode | Description | Use Case | Network Required |
|------|-------------|----------|------------------|
| `"inline"` | Embeds full BokehJS code directly in HTML | Self-contained files, offline viewing | No |
| `"cdn"` | References BokehJS via CDN URLs | Web hosting, minimal file size | Yes |
| `"server"` | References BokehJS served by Bokeh server | Bokeh server applications | Local/internal |
| `"absolute"` | References BokehJS via absolute file paths | Local file systems with known paths | No |
| `"relative"` | References BokehJS via relative file paths | Local file systems, portable directories | No |

**Note**: The `"relative"` mode is not available on Windows platforms due to path handling differences ([tests/unit/bokeh/core/test_templates.py:86-88]()).

Sources: [tests/unit/bokeh/core/test_templates.py:86-88]()

### Mode Details

#### Inline Mode

In inline mode, the complete BokehJS JavaScript bundle and CSS are embedded directly in the generated HTML as inline `<script>` and `<style>` tags. This creates a single, self-contained HTML file that can be opened anywhere without network access or external dependencies.

**Advantages**:
- No external dependencies
- Works offline
- Portable across systems

**Disadvantages**:
- Large file size (typically several MB)
- Not suitable for serving multiple plots (each includes full library)
- Slower initial load time

#### CDN Mode

In CDN mode, the HTML references BokehJS assets hosted on the Bokeh CDN (typically via `cdn.bokeh.org`). This generates minimal HTML with external `<script src="...">` tags.

**Advantages**:
- Minimal file size
- Browser caching benefits
- Latest stable versions

**Disadvantages**:
- Requires internet access
- Depends on CDN availability
- Version must match Python package version

#### Server Mode

In server mode, the HTML references BokehJS assets that will be served by the Bokeh server application itself. The server provides routes for serving the required JavaScript and CSS files.

**Advantages**:
- No external dependencies
- Works in isolated networks
- Consistent with server architecture

**Disadvantages**:
- Requires Bokeh server to be running
- Not suitable for static HTML files

#### Absolute Mode

In absolute mode, the HTML uses absolute file paths to reference local BokehJS files. This is typically used for development or testing scenarios where the exact filesystem location is known.

**Advantages**:
- Direct file access
- No server required
- Useful for testing

**Disadvantages**:
- Not portable across systems
- Requires BokehJS files at specified locations

#### Relative Mode

In relative mode, the HTML uses relative file paths to reference BokehJS files in a known directory structure relative to the HTML file location.

**Advantages**:
- Portable directory structures
- No server required

**Disadvantages**:
- Requires careful directory layout
- Not available on Windows ([tests/unit/bokeh/core/test_templates.py:87-88]())

Sources: [tests/unit/bokeh/core/test_templates.py:86-88]()

## Resources Class Architecture

```mermaid
graph TB
    subgraph "Python API Layer"
        output_file["output_file()"]
        output_notebook["output_notebook()"]
        save["save()"]
        show["show()"]
        file_html["file_html()"]
    end
    
    subgraph "Resource Management"
        Resources["Resources class"]
        ResourcesMode["ResourcesMode type"]
        
        Resources --> inline_mode["inline mode"]
        Resources --> cdn_mode["cdn mode"]
        Resources --> server_mode["server mode"]
        Resources --> absolute_mode["absolute mode"]
        Resources --> relative_mode["relative mode"]
    end
    
    subgraph "Template System"
        js_resources["js_resources.html template"]
        css_resources["css_resources.html template"]
        FileTemplate["file.html template"]
    end
    
    subgraph "Generated HTML Output"
        InlineHTML["Inline HTML<br/>Full BokehJS embedded"]
        CDNHTML["CDN HTML<br/>External script tags"]
        ServerHTML["Server HTML<br/>Server-relative paths"]
        AbsoluteHTML["Absolute HTML<br/>Absolute file paths"]
    end
    
    output_file --> file_html
    output_notebook --> file_html
    save --> file_html
    show --> file_html
    
    file_html --> Resources
    Resources --> js_resources
    Resources --> css_resources
    
    js_resources --> FileTemplate
    css_resources --> FileTemplate
    
    inline_mode --> InlineHTML
    cdn_mode --> CDNHTML
    server_mode --> ServerHTML
    absolute_mode --> AbsoluteHTML
    relative_mode --> AbsoluteHTML
    
    FileTemplate --> InlineHTML
    FileTemplate --> CDNHTML
    FileTemplate --> ServerHTML
    FileTemplate --> AbsoluteHTML
```

Sources: [tests/unit/bokeh/core/test_templates.py:26-28](), [tests/unit/bokeh/core/test_templates.py:59-63]()

## Resource Mode Selection

The resource mode is specified when creating a `Resources` object, which is then passed to HTML generation functions:

```python
# Example usage (conceptual, based on test patterns)
from bokeh.resources import Resources, ResourcesMode

# Create resources with specific mode
resources = Resources("inline")  # or "cdn", "server", "absolute", "relative"

# Use in HTML generation
html = file_html(plot, resources=resources)
```

The `file_html` function and related output functions accept a `resources` parameter to control asset loading behavior ([tests/unit/bokeh/core/test_templates.py:62]()).

Sources: [tests/unit/bokeh/core/test_templates.py:62]()

## Resource Loading in Different Contexts

Different output contexts have default or recommended resource modes:

| Output Context | Default/Recommended Mode | Rationale |
|----------------|--------------------------|-----------|
| Standalone HTML files | `inline` | Self-contained, portable |
| Web-hosted static files | `cdn` | Minimal size, browser caching |
| Bokeh server apps | `server` | Consistent with server architecture |
| Jupyter notebooks | `inline` | Self-contained notebook files |
| Development/testing | `absolute` or `relative` | Direct access to built assets |

## HTML Structure Differences

The resource mode affects the structure of generated HTML, particularly the `<head>` section:

```mermaid
graph LR
    subgraph "Inline Mode"
        inline_head["&lt;head&gt;"]
        inline_script["&lt;script&gt;<br/>...BokehJS code...<br/>&lt;/script&gt;"]
        inline_style["&lt;style&gt;<br/>...CSS...<br/>&lt;/style&gt;"]
        inline_head --> inline_script
        inline_head --> inline_style
    end
    
    subgraph "CDN Mode"
        cdn_head["&lt;head&gt;"]
        cdn_script["&lt;script src='cdn.bokeh.org/...'&gt;&lt;/script&gt;"]
        cdn_link["&lt;link rel='stylesheet' href='cdn.bokeh.org/...'&gt;"]
        cdn_head --> cdn_script
        cdn_head --> cdn_link
    end
    
    subgraph "Server Mode"
        server_head["&lt;head&gt;"]
        server_script["&lt;script src='/static/js/bokeh.js'&gt;&lt;/script&gt;"]
        server_link["&lt;link rel='stylesheet' href='/static/css/bokeh.css'&gt;"]
        server_head --> server_script
        server_head --> server_link
    end
```

Sources: [tests/unit/bokeh/core/test_templates.py:59-63]()

## Testing and Validation

### Resource Mode Testing

The test suite validates that all resource modes generate well-formed HTML:

```mermaid
graph TB
    subgraph "Test Coverage"
        test_runner["test_dont_start_script_on_same_line_after_another_ends()"]
        mode_param["@pytest.mark.parametrize<br/>mode parameter"]
        
        test_runner --> mode_param
    end
    
    subgraph "Tested Modes"
        mode_param --> inline["inline"]
        mode_param --> cdn["cdn"]
        mode_param --> server["server"]
        mode_param --> absolute["absolute"]
        mode_param --> relative["relative<br/>(non-Windows only)"]
    end
    
    subgraph "Validation Checks"
        inline --> html_gen["Generate HTML with mode"]
        cdn --> html_gen
        server --> html_gen
        absolute --> html_gen
        relative --> html_gen
        
        html_gen --> parse_lines["Parse HTML lines"]
        parse_lines --> check_script["Check script tag formatting"]
        parse_lines --> check_structure["Check HTML structure"]
    end
```

The test suite validates several HTML quality properties across all resource modes:

1. **No whitespace at top of HTML**: Ensures generated HTML starts with a valid tag ([tests/unit/bokeh/core/test_templates.py:81-84]())
2. **Script tag separation**: Ensures `<script>` opening and closing tags don't appear on the same line after another script closes, preventing parsing issues ([tests/unit/bokeh/core/test_templates.py:91-95]())

Sources: [tests/unit/bokeh/core/test_templates.py:81-95]()

### Platform-Specific Handling

The relative path mode is excluded from testing on Windows platforms due to path handling differences:

```python
MODES: list[ResourcesMode] = ["inline", "cdn", "server", "absolute"]
if sys.platform != "win32":
    MODES.append("relative")
```

This platform check ensures tests only run for supported modes on each operating system ([tests/unit/bokeh/core/test_templates.py:86-88]()).

Sources: [tests/unit/bokeh/core/test_templates.py:86-88]()

## Resource Management Implementation Flow

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant OutputAPI as "output_file/show/save"
    participant FileHTML as "file_html()"
    participant Resources as "Resources"
    participant Templates as "Jinja2 Templates"
    participant Output as "HTML File"
    
    User->>OutputAPI: "Call with plot"
    OutputAPI->>Resources: "Create Resources(mode)"
    OutputAPI->>FileHTML: "file_html(plot, resources)"
    FileHTML->>Resources: "Get JS resources HTML"
    Resources->>Resources: "Determine mode-specific paths/content"
    Resources->>Templates: "Render js_resources.html"
    Templates-->>FileHTML: "Script tags (inline/external)"
    FileHTML->>Resources: "Get CSS resources HTML"
    Resources->>Templates: "Render css_resources.html"
    Templates-->>FileHTML: "Style tags (inline/external)"
    FileHTML->>Templates: "Render file.html with resources"
    Templates-->>Output: "Complete HTML document"
```

Sources: [tests/unit/bokeh/core/test_templates.py:59-63]()

## Best Practices

### Mode Selection Guidelines

1. **For distribution**: Use `inline` mode for maximum portability and offline access
2. **For web hosting**: Use `cdn` mode for minimal file size and browser caching benefits
3. **For Bokeh server**: Use `server` mode for consistency with the server architecture
4. **For development**: Use `absolute` or `relative` mode for direct access to local BokehJS builds
5. **For Jupyter notebooks**: Use `inline` mode to keep notebooks self-contained

### Performance Considerations

- **Inline mode**: Large file size (~2-3 MB per file) but single HTTP request
- **CDN mode**: Minimal file size but requires external network access
- **Server mode**: Medium file size, local network only
- **File path modes**: Fast access but requires filesystem availability

### Security Considerations

- **CDN mode**: Trusts external CDN infrastructure; uses versioned URLs for integrity
- **Server mode**: Assets served by application itself, under application's security model
- **Inline mode**: No external dependencies, suitable for isolated environments

## Integration with Template System

Resource management is tightly integrated with Bokeh's Jinja2 template system. The `Resources` object provides methods that generate HTML fragments for inclusion in templates:

- `js_resources.html` template: Renders `<script>` tags based on resource mode
- `css_resources.html` template: Renders `<link>` or `<style>` tags based on resource mode
- `file.html` template: Includes these resource fragments in the final HTML document

The templates adapt their output based on the resource mode, generating either inline content or external references as appropriate. For details on the template system, see [HTML Generation and Templates](#3.5.1).

Sources: [tests/unit/bokeh/core/test_templates.py:59-63]()

---

