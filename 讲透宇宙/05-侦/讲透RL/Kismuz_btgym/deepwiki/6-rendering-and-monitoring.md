<!-- source: DeepWiki mcp.deepwiki.com · repo Kismuz/btgym · page 6 Rendering and Monitoring · fetched 2026-12-07 -->

# Rendering and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [btgym/monitor/tensorboard.py](btgym/monitor/tensorboard.py)
- [btgym/rendering/__init__.py](btgym/rendering/__init__.py)
- [btgym/rendering/plotter.py](btgym/rendering/plotter.py)
- [btgym/rendering/renderer.py](btgym/rendering/renderer.py)
- [examples/rendering_howto.ipynb](examples/rendering_howto.ipynb)
- [examples/setting_up_environment_basic.ipynb](examples/setting_up_environment_basic.ipynb)
- [examples/setting_up_environment_full.ipynb](examples/setting_up_environment_full.ipynb)

</details>



This page describes the two observability subsystems in BTgym: the **environment rendering** subsystem (visualizing observations and episode results as RGB images) and the **TensorBoard monitoring** subsystem (logging scalars, images, histograms, and text during training).

For the environment that calls rendering, see [BTgymEnv: Gym Interface](#2.1). For the strategy observers (Reward, Position, NormPnL) whose data appears in episode plots, see [Strategy Observers](#4.2). For how distributed training integrates monitoring, see [Distributed Training: Launcher and Worker](#5.5).

---

## Rendering Subsystem

The rendering subsystem converts environment state observations and Backtrader episode results into RGB numpy arrays. All rendering is driven by either `BTgymRendering` or the drop-in no-op replacement `BTgymNullRendering`, both defined in [btgym/rendering/renderer.py]().

### Render Modes

BTgym supports three categories of render mode:

| Mode name | What it renders | How triggered |
|---|---|---|
| `human` | Raw OHLC price lines for the current step | Via `step_to_render` arg in `render()` |
| Custom (e.g. `agent`, `price_gradients`) | Featurized agent observation state, either as a line plot or image | Via `step_to_render` arg in `render()` |
| `episode` | Full episode Backtrader chart (via `cerebro.plot()`) | Via `cerebro` arg in `render()` |

The available modes are determined at construction time and stored in `BTgymRendering.render_modes`. Each mode has a corresponding slot in `BTgymRendering.rgb_dict`, initialized to a random noise "plug" image via `rgb_empty()`.

### BTgymRendering

**File:** [btgym/rendering/renderer.py:26-463]()

The main renderer class. Constructed with a list of render mode names and optional keyword arguments for plot styling.

**Key class-level defaults:**

```
render_state_as_image = True      # image heatmap vs. line plot for agent state
render_state_channel = 0          # which channel to display for 2D state inputs
render_size_human = (6, 3.5)
render_size_state = (7, 3.5)
render_size_episode = (12, 8)
render_dpi = 75
render_plotstyle = 'seaborn'
render_cmap = 'PRGn'
```

All of these can be overridden at construction via `kwargs`.

**Important requirement:** `initialize_pyplot()` must be called before the first `render()` call. This is expected to happen inside the already-running server process. It sets up the matplotlib backend and creates a `multiprocessing.Pipe` used for episode rendering.

**Diagram: BTgymRendering internal structure**

```mermaid
classDiagram
    class BTgymRendering {
        +rgb_dict: dict
        +render_modes: list
        +params: dict
        +enabled: bool
        +ready: bool
        +plt: module
        +out_pipe, in_pipe: Pipe
        +initialize_pyplot()
        +render(mode_list, cerebro, step_to_render, send_img)
        +parse_response(state, mode, reward, info, done)
        +draw_plot(data, ...)
        +draw_image(data, ...)
        +draw_episode(cerebro)
        +rgb_empty()
        +to_string(dictionary, excluded)
    }
    class BTgymNullRendering {
        +enabled: bool
        +params: dict
        +render_modes: list
        +initialize_pyplot()
        +render(mode_list)
        +draw_plot()
        +draw_image()
        +draw_episode()
    }
    class DrawCerebro {
        +cerebro
        +plotter: BTgymPlotter
        +width, height, dpi: float
        +result_pipe: Connection
        +run()
    }
    class BTgymPlotter {
        +savefig(fig, filename, ...)
    }
    BTgymRendering --> DrawCerebro : "spawns for episode render"
    DrawCerebro --> BTgymPlotter : "uses"
```

Sources: [btgym/rendering/renderer.py:26-503](), [btgym/rendering/plotter.py:1-92]()

---

### render() Method Logic

The `render()` method [btgym/rendering/renderer.py:202-311]() dispatches work based on which optional arguments are supplied:

**Diagram: render() dispatch logic**

```mermaid
flowchart TD
    A["render(mode_list, cerebro, step_to_render)"] --> B{"cerebro\nprovided?"}
    B -- Yes --> C["draw_episode(cerebro)\n→ updates rgb_dict['episode']"]
    B -- No --> D{"step_to_render\nprovided?"}
    D -- Yes --> E{"mode == 'human'?"}
    E -- Yes --> F["parse_response(raw_state)\ndraw_plot()\n→ updates rgb_dict['human']"]
    E -- No --> G{"render_state_as_image?"}
    G -- Yes --> H["parse_response(state, mode)\ndraw_image()\n→ updates rgb_dict[mode]"]
    G -- No --> I["parse_response(state, mode)\ndraw_plot()\n→ updates rgb_dict[mode]"]
    D -- No --> J["Return dict of stored\nrgb_dict entries"]
    F --> K["return rgb_dict"]
    H --> K
    I --> K
```

Sources: [btgym/rendering/renderer.py:202-311]()

---

### parse_response()

`parse_response()` [btgym/rendering/renderer.py:145-200]() converts a raw environment step response into plottable form:

- Accepts `state` (a dict keyed by mode name), `mode`, `reward`, `info`, `done`.
- Handles state tensors of rank ≤ 3. For rank-3 inputs with `shape[1] == 1`, all channels are rendered; otherwise only `render_state_channel` is used.
- Extracts the current step from `info` (falls back to `'--'` if absent).
- Returns `(state_array, title_string, box_text_string)`.

---

### draw_plot() and draw_image()

Both methods produce RGB numpy arrays via matplotlib's Agg canvas.

| Method | Visualization style | Suitable for |
|---|---|---|
| `draw_plot()` | Line chart, one line per column | OHLC prices, 1D feature vectors |
| `draw_image()` | `imshow` heatmap with colorbar | 2D observation tensors |

Each creates a `plt.figure`, draws into it, calls `fig.canvas.draw()`, and extracts bytes via `fig.canvas.tostring_rgb()` before closing the figure. [btgym/rendering/renderer.py:313-430]()

---

### Episode Rendering: DrawCerebro

Because Backtrader's `cerebro.plot()` combined with matplotlib creates memory leaks when called in the main server process, episode rendering is isolated in a separate subprocess.

**File:** [btgym/rendering/plotter.py:48-92]()

`DrawCerebro` is a `multiprocessing.Process` subclass:

1. `BTgymRendering.draw_episode()` creates a `DrawCerebro` instance, passing the `cerebro` object and `in_pipe` end of a pipe.
2. `draw_process.start()` forks the process.
3. Inside `DrawCerebro.run()`, `cerebro.plot()` is called with a `BTgymPlotter` instance, producing a matplotlib `Figure`.
4. The figure is converted to an RGB numpy array and sent over `result_pipe`.
5. The parent process blocks on `out_pipe.recv()`, then terminates the child.

**Diagram: Episode rendering subprocess flow**

```mermaid
sequenceDiagram
    participant R as "BTgymRendering"
    participant P as "DrawCerebro (subprocess)"
    participant C as "cerebro.plot()"
    R->>P: "start() with cerebro + in_pipe"
    P->>C: "cerebro.plot(plotter=BTgymPlotter, ...)"
    C-->>P: "fig (matplotlib Figure)"
    P->>P: "fig.canvas.draw()\nnp.fromstring(tostring_rgb())"
    P->>R: "result_pipe.send(rgb_array)"
    R->>R: "out_pipe.recv() → rgb_array"
    R->>P: "terminate() + join()"
```

Sources: [btgym/rendering/plotter.py:48-92](), [btgym/rendering/renderer.py:432-463]()

`BTgymPlotter` [btgym/rendering/plotter.py:26-46]() extends Backtrader's `Plot_OldSync`. Its `savefig()` override skips file I/O and only sets figure dimensions and calls `fig.canvas.draw()`.

---

### BTgymNullRendering

**File:** [btgym/rendering/renderer.py:466-503]()

A drop-in replacement for `BTgymRendering` that disables all rendering. Used when compute resources are constrained. All render methods return a fixed random noise plug image. `enabled = False` signals downstream consumers that rendering is off.

```python
# Selecting renderer in BTgymEnv (conceptual):
if render_enabled:
    renderer = BTgymRendering(render_modes, **render_kwargs)
else:
    renderer = BTgymNullRendering()
```

---

### Configuring Rendering in BTgymEnv

Rendering parameters are passed as keyword arguments when constructing `BTgymEnv`. Any key matching an entry in `BTgymRendering.params` is forwarded to the renderer.

| Parameter | Default | Effect |
|---|---|---|
| `render_modes` | `['episode', 'human']` | Which modes to initialize |
| `render_state_as_image` | `True` | Use heatmap vs. line plot for agent state |
| `render_state_channel` | `0` | Channel index for 2D state rendering |
| `render_size_human` | `(6, 3.5)` | Figure size for `human` mode |
| `render_size_state` | `(7, 3.5)` | Figure size for agent state modes |
| `render_size_episode` | `(12, 8)` | Figure size for `episode` mode |
| `render_dpi` | `75` | Dots per inch for all figures |
| `render_plotstyle` | `'seaborn'` | Matplotlib style |
| `render_cmap` | `'PRGn'` | Colormap for `draw_image()` |
| `render_ylabel` | `'Value'` | Y-axis label |
| `render_xlabel` | `'Relative timesteps'` | X-axis label |

Sources: [btgym/rendering/renderer.py:36-56](), [examples/setting_up_environment_full.ipynb:556-570]()

Custom render modes (beyond `episode` and `human`) must also have corresponding entries in the strategy's `state_shape`. For example:

```python
env = BTgymEnv(
    render_modes=['episode', 'human', 'price_gradients'],
    render_state_as_image=False,
    render_ylabel='Price Gradient',
    ...
)
```

Sources: [examples/setting_up_environment_full.ipynb:436-456]()

---

### Retrieving Rendered Images

`env.render(mode)` returns an RGB numpy array of shape `[height, width, 3]` with `dtype=uint8`. To display inline in a notebook:

```python
import PIL.Image as Image
import IPython.display as Display

def show_rendered_image(rgb_array):
    Display.display(Image.fromarray(rgb_array))

show_rendered_image(env.render('human'))
show_rendered_image(env.render('episode'))  # after episode ends
```

Sources: [examples/rendering_howto.ipynb:66-80](), [examples/setting_up_environment_basic.ipynb:234-241]()

---

## TensorBoard Monitoring Subsystem

**File:** [btgym/monitor/tensorboard.py]()

Two classes handle TensorBoard integration: `BTgymMonitor` for writing summaries, and `Tensorboard` for managing the TensorBoard server process.

### BTgymMonitor

`BTgymMonitor` [btgym/monitor/tensorboard.py:37-124]() is a thin wrapper around TensorFlow summaries that exposes a dictionary-driven write interface. Requires TensorFlow to be installed.

**Constructor parameters:**

| Parameter | Type | Purpose |
|---|---|---|
| `scalars` | `set` / list of `str` | Names of scalar values to log |
| `images` | `set` / list of `str` | Names of image values to log |
| `histograms` | `set` / list of `str` | Names of histogram values to log |
| `text` | `set` / list of `str` | Names of text values to log |
| `logdir` | `str` | Base TensorBoard log directory |
| `subdir` | `str` | Subdirectory under `logdir` for this monitor |
| `purge_previous` | `bool` | Delete existing logs in `logdir/subdir` on start |

On construction, the monitor:
1. Optionally purges old log files using `psutil`.
2. Resets the TF default graph and opens a `tf.Session`.
3. Creates `tf.placeholder` for each named entry and registers it as a TF summary op.
4. Merges all summaries into a single `self.summary` op.

**Diagram: BTgymMonitor and Tensorboard class relationships**

```mermaid
classDiagram
    class BTgymMonitor {
        +feed_holder: dict
        +summary: tf.Tensor
        +sess: tf.Session
        +writer: tf.summary.FileWriter
        +write(feed_dict, global_step)
        +close()
    }
    class Tensorboard {
        +port: int
        +logdir: str
        +process: Popen
        +start_string: list
        +start()
        +stop()
    }
    BTgymMonitor --> Tensorboard : "owns instance"
    BTgymMonitor --> "tf.summary.FileWriter" : "writes to"
    Tensorboard --> "psutil.Popen" : "manages tensorboard subprocess"
```

Sources: [btgym/monitor/tensorboard.py:37-168]()

---

### write()

`BTgymMonitor.write(feed_dict, global_step)` [btgym/monitor/tensorboard.py:101-121]() logs one time step of data.

- `feed_dict`: a Python dict mapping each registered name (from `scalars`, `images`, etc.) to its value.
- `global_step`: integer step counter, used as the X-axis in TensorBoard.

The method builds a TF feed dict mapping each placeholder to its value, runs `self.summary`, and calls `self.writer.add_summary()` followed by `self.writer.flush()`.

**Required shape for each data type:**

| Category | Placeholder dtype | Expected shape |
|---|---|---|
| scalar | `tf.float32` | scalar |
| image | `tf.uint8` | `[batch, height, width, 3]` |
| histogram | `tf.float32` | `[None, None]` |
| text | `tf.string` | scalar |

---

### Tensorboard

`Tensorboard` [btgym/monitor/tensorboard.py:126-168]() manages the TensorBoard server process.

**Constructor:** accepts `logdir`, `port` (default `6006`), and `reload` (page refresh interval in seconds, default `30`).

**Methods:**

- `start()` — Kills any existing process on the target port via `lsof` + `kill`, then starts TensorBoard as a subprocess using `psutil.Popen`.
- `stop()` — Terminates the TensorBoard subprocess.

`BTgymMonitor.__init__()` automatically creates a `Tensorboard` instance and passes through any extra `kwargs` to it.

---

### Integrating Monitoring with a Training Loop

The following pattern shows how `BTgymMonitor` is used alongside environment steps:

```python
monitor = BTgymMonitor(
    scalars={'reward', 'portfolio_value'},
    images={'observation'},
    logdir='./tb_log',
    subdir='/train',
    purge_previous=True,
    port=6006,
)

for step in range(total_steps):
    obs, reward, done, info = env.step(action)
    monitor.write(
        feed_dict={
            'reward': reward,
            'portfolio_value': info[-1]['broker_value'],
            'observation': obs['raw'][None, ..., None],  # shape [1, H, W, 3]
        },
        global_step=step,
    )

monitor.close()
```

The `Tensorboard` instance inside `BTgymMonitor` can be used directly to control the server:

```python
monitor.tensorboard.start()   # opens localhost:6006
# ... training ...
monitor.tensorboard.stop()
```

Sources: [btgym/monitor/tensorboard.py:37-168]()

---

## Package Layout

```mermaid
graph TD
    subgraph "btgym/rendering/"
        A["__init__.py"]
        B["renderer.py\n(BTgymRendering,\nBTgymNullRendering)"]
        C["plotter.py\n(BTgymPlotter,\nDrawCerebro)"]
    end
    subgraph "btgym/monitor/"
        D["tensorboard.py\n(BTgymMonitor,\nTensorboard)"]
    end
    A --> B
    A --> C
    B --> C
```

Sources: [btgym/rendering/__init__.py](), [btgym/rendering/renderer.py:1-25](), [btgym/rendering/plotter.py:1-25](), [btgym/monitor/tensorboard.py:1-35]()

---

