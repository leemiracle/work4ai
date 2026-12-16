<!-- source: DeepWiki mcp.deepwiki.com · repo google/brax · page 5 I/O and Visualization · fetched 2026-11-13 -->

# I/O and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [brax/__init__.py](brax/__init__.py)
- [brax/base.py](brax/base.py)
- [brax/io/html.py](brax/io/html.py)
- [brax/io/json.py](brax/io/json.py)
- [brax/io/mjcf.py](brax/io/mjcf.py)
- [brax/kinematics.py](brax/kinematics.py)
- [brax/kinematics_test.py](brax/kinematics_test.py)
- [brax/math.py](brax/math.py)
- [brax/positional/collisions.py](brax/positional/collisions.py)
- [docs/release-notes/v0.12.1.md](docs/release-notes/v0.12.1.md)

</details>



The I/O and Visualization system in Brax provides capabilities for serializing simulation data and creating interactive visual representations of physics simulations. This page documents the key components that enable data export and visualization functionality.

The system consists of two primary modules: JSON serialization for data export and HTML rendering for interactive 3D visualization. These tools allow you to save simulation trajectories, share results, and create web-based visualizations of robot behaviors.

## System Overview

```mermaid
graph TD
    subgraph "Core Data Structures"
        System["brax.base.System<br/>Physics System Definition"]
        State["brax.base.State<br/>Simulation State"]
    end
    
    subgraph "I/O Module (brax.io)" 
        json_mod["json.py<br/>JSON Serialization"]
        html_mod["html.py<br/>HTML Visualization"]
    end
    
    subgraph "Output Formats"
        JSON["JSON Files<br/>Structured Data"]
        HTML["HTML Files<br/>Interactive 3D Viewer"]
    end
    
    System --> json_mod
    State --> json_mod
    json_mod --> JSON
    
    System --> html_mod
    State --> html_mod
    html_mod --> HTML
    
    json_mod --> html_mod
```

The I/O and Visualization system provides the following key functionalities:

1. **JSON serialization** of system configurations and simulation trajectories
2. **HTML visualization** through interactive 3D renderers
3. **Data export** for analysis and sharing
4. **Web-based simulation playback** with embedded viewers

Sources: [brax/io/json.py](), [brax/io/html.py]()

## JSON Serialization

The `brax.io.json` module provides functionality to serialize Brax systems and simulation states to JSON format for data export, storage, and interchange.

### JSON Serialization Process

```mermaid
flowchart TD
    subgraph "Input Data"
        sys["brax.base.System"]
        states["List[brax.base.State]"]
    end
    
    subgraph "json.py Processing"
        to_dict["_to_dict()<br/>Convert Objects"]
        encode_fields["_ENCODE_FIELDS<br/>Filter Fields"]
        process_geoms["Process Geometries"]
        extract_mesh["_get_mesh()<br/>Extract Mesh Data"]
    end
    
    subgraph "Output"
        json_str["JSON String"]
        json_file["JSON File"]
    end
    
    sys --> to_dict
    states --> to_dict
    to_dict --> encode_fields
    encode_fields --> process_geoms
    process_geoms --> extract_mesh
    extract_mesh --> json_str
    json_str --> json_file
```

### Core Functions

The module provides two main functions:

| Function | Description | Parameters |
|----------|-------------|------------|
| `dumps(sys, states)` | Creates JSON string representation | `sys`: System object, `states`: List of State objects |
| `save(path, sys, states)` | Saves JSON to file | `path`: Output file path, `sys`: System, `states`: States |

### Data Processing Pipeline

The serialization process involves several key steps:

1. **Object Conversion**: The `_to_dict()` function converts Python objects to JSON-encodeable format [brax/io/json.py:59-79]()
2. **Field Filtering**: Only fields listed in `_ENCODE_FIELDS` are included in the output [brax/io/json.py:28-46]()
3. **Geometry Processing**: Geometries are organized by link and include mesh data [brax/io/json.py:126-151]()
4. **State Extraction**: Only position and rotation data (`x`) from states is preserved [brax/io/json.py:154]()

### Geometry Handling

The system handles different geometry types through `_GEOM_TYPE_NAMES` mapping:

```python
# Supported geometry types
_GEOM_TYPE_NAMES = {
    0: 'Plane',
    2: 'Sphere', 
    3: 'Capsule',
    5: 'Cylinder',
    6: 'Box',
    7: 'Mesh',
}
```

For mesh geometries, the `_get_mesh()` function extracts vertex and face data from the MuJoCo model [brax/io/json.py:82-93]().

Sources: [brax/io/json.py:96-162](), [brax/io/json.py:28-79]()

## HTML Visualization

The `brax.io.html` module creates interactive 3D visualizations of Brax simulations using web-based rendering technology.

### HTML Visualization Architecture

```mermaid
flowchart TD
    subgraph "Input Data"
        sys["brax.base.System"]
        states["List[brax.base.State]"]
        json_data["JSON String"]
    end
    
    subgraph "html.py Processing"
        render_func["render()<br/>Main Render Function"]
        render_json["render_from_json()<br/>JSON Renderer"]
        template["jinja2.Template<br/>HTML Template"]
        compress["zlib.compress()<br/>Data Compression"]
        encode["base64.b64encode()<br/>Data Encoding"]
    end
    
    subgraph "Output"
        html_str["HTML String"]
        html_file["HTML File"]
        viewer["Interactive 3D Viewer"]
    end
    
    sys --> render_func
    states --> render_func
    render_func --> json_data
    json_data --> render_json
    render_json --> template
    template --> compress
    compress --> encode
    encode --> html_str
    html_str --> html_file
    html_file --> viewer
```

### Core Functions

The module provides the following key functions:

| Function | Description | Parameters |
|----------|-------------|------------|
| `render(sys, states, height, colab, base_url)` | Main rendering function | System, states list, display options |
| `render_from_json(sys_json, height, colab, base_url)` | Render from JSON string | JSON data, display options |
| `save(path, sys, states)` | Save HTML to file | File path, system, states |

### Rendering Process

The HTML generation process follows these steps:

1. **Data Conversion**: System and states are converted to JSON using `brax.io.json.dumps()` [brax/io/html.py:76]()
2. **Data Compression**: JSON data is compressed using `zlib.compress()` [brax/io/html.py:49]()
3. **Base64 Encoding**: Compressed data is encoded for embedding [brax/io/html.py:49]()
4. **Template Rendering**: HTML template is populated using Jinja2 [brax/io/html.py:42-52]()

### Customization Options

The renderer accepts several configuration parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `height` | `Union[int, str]` | `480` | Viewer height in pixels |
| `colab` | `bool` | `True` | Use Colab-compatible CSS styles |
| `base_url` | `Optional[str]` | `None` | CDN URL for viewer assets |

### Viewer Assets

The HTML viewer loads JavaScript assets from a CDN. The default URL pattern is:
```
https://cdn.jsdelivr.net/gh/google/brax@v{version}/brax/visualizer/js/viewer.js
```

The `base_url` parameter allows customization of asset loading for offline use or custom deployments [brax/io/html.py:44-47]().

Sources: [brax/io/html.py:29-76](), [brax/io/html.py:37-53]()

## Usage Examples

### Basic JSON Export

Export simulation data to JSON format:

```python
import brax
from brax import envs
from brax.io import json

# Create environment and collect states
env = envs.get_environment('ant')
state = env.reset(rng_key)
states = [state.pipeline_state]

for _ in range(100):
    action = policy(state.obs)  # Your policy function
    state = env.step(state, action)
    states.append(state.pipeline_state)

# Export to JSON
json_data = json.dumps(env.sys, states)
json.save("simulation_data.json", env.sys, states)
```

### HTML Visualization Creation

Create interactive HTML visualizations:

```python
from brax.io import html

# Create HTML visualization
html_content = html.render(
    sys=env.sys,
    states=states,
    height=600,
    colab=False,  # For standalone HTML
    base_url=None  # Use default CDN
)

# Save to file
html.save("ant_simulation.html", env.sys, states)
```

### Custom Visualization Settings

Configure visualization parameters:

```python
# Custom height and Colab compatibility
html_content = html.render(
    sys=env.sys,
    states=states,
    height="100vh",  # Full viewport height
    colab=True,      # Colab-compatible styles
    base_url="https://custom-cdn.com/brax"  # Custom asset URL
)
```

Sources: [brax/io/html.py:56-76](), [brax/io/json.py:96-162]()

## Data Format Specifications

### JSON Output Structure

The JSON serialization produces a structured format containing:

```json
{
  "geoms": {
    "link_name": [
      {
        "name": "Box|Sphere|Capsule|Mesh|etc",
        "link_idx": 0,
        "pos": [x, y, z],
        "rot": [qx, qy, qz, qw],
        "rgba": [r, g, b, a],
        "size": [sx, sy, sz],
        "vert": [...],  // For mesh geometries
        "face": [...]   // For mesh geometries
      }
    ]
  },
  "states": {
    "x": [
      {
        "pos": [[x, y, z], ...],  // Per-link positions
        "rot": [[qx, qy, qz, qw], ...]  // Per-link rotations
      }
    ]
  }
}
```

### Field Encoding Rules

Only specific fields are included in JSON output, defined by `_ENCODE_FIELDS`:

| Field | Description |
|-------|-------------|
| `opt` | Optimization settings |
| `timestep` | Simulation timestep |
| `face`, `vert` | Mesh geometry data |
| `pos`, `rot` | Position and rotation data |
| `rgba`, `size` | Visual properties |
| `states`, `transform` | State and transform data |

### Data Type Handling

The serialization handles various data types:
- JAX arrays → Python lists [brax/io/json.py:65-66]()
- NumPy arrays → Python lists [brax/io/json.py:71-72]()
- NaN/Inf floats → String representations [brax/io/json.py:77-78]()
- Custom objects → Dictionary representations [brax/io/json.py:67-70]()

Sources: [brax/io/json.py:28-79](), [brax/io/json.py:117-156]()

## Integration with Brax Ecosystem

### Environment Integration

The I/O system works seamlessly with Brax environments:

```python
import brax
from brax import envs
from brax.io import html, json

# Any Brax environment can be visualized
env = envs.create('humanoid')
state = env.reset(jax.random.PRNGKey(0))

# Collect trajectory
trajectory = []
for _ in range(200):
    action = env.action_space.sample(jax.random.PRNGKey(0))
    state = env.step(state, action)
    trajectory.append(state.pipeline_state)

# Export and visualize
json.save('humanoid_trajectory.json', env.sys, trajectory)
html.save('humanoid_visualization.html', env.sys, trajectory)
```

### Notebook Integration

The HTML visualization is designed for Jupyter notebooks and Colab:

```python
from IPython.display import HTML
from brax.io import html

# Display directly in notebook
html_viz = html.render(env.sys, states, colab=True)
HTML(html_viz)
```

The `colab=True` parameter optimizes CSS styling for notebook environments [brax/io/html.py:60]().

Sources: [brax/io/html.py:56-76](), [README.md:46-51]()

## API Reference

### MJCF Module

- `mjcf.load(path)`: Load a Brax system from a file path
- `mjcf.loads(xml)`: Load a Brax system from an XML string
- `mjcf.load_model(mj)`: Create a Brax system from a MuJoCo model
- `mjcf.validate_model(mj)`: Check if a MuJoCo model is compatible with Brax

### JSON Module

- `json.dumps(sys, states)`: Create a JSON string of the system config and states
- `json.save(path, sys, states)`: Save the system config and trajectory to a file

### HTML Module

- `html.render(sys, states, height, colab, base_url)`: Return an HTML string for visualization
- `html.render_from_json(sys_json, height, colab, base_url)`: Render from a JSON string
- `html.save(path, sys, states)`: Save the visualization as an HTML file

Sources: [brax/io/mjcf.py](), [brax/io/json.py](), [brax/io/html.py]()

---

