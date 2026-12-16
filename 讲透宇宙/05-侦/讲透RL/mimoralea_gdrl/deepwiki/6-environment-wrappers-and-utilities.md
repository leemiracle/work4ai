<!-- source: DeepWiki mcp.deepwiki.com · repo mimoralea/gdrl · page 6 Environment Wrappers and Utilities · fetched 2026-11-13 -->

# Environment Wrappers and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/Dockerfile](docker/Dockerfile)
- [notebooks/chapter_02/chapter-02.ipynb](notebooks/chapter_02/chapter-02.ipynb)
- [notebooks/chapter_03/chapter-03.ipynb](notebooks/chapter_03/chapter-03.ipynb)
- [notebooks/chapter_04/chapter-04.ipynb](notebooks/chapter_04/chapter-04.ipynb)
- [notebooks/chapter_11/chapter-11.ipynb](notebooks/chapter_11/chapter-11.ipynb)
- [notebooks/chapter_12/chapter-12.ipynb](notebooks/chapter_12/chapter-12.ipynb)

</details>



This page documents the environment management infrastructure used across all RL algorithm implementations in the repository. These utilities provide consistent interfaces for environment creation, reward shaping through custom wrappers, and visualization of agent behavior through video recording. For information about specific environments (FrozenLake, GridWorld, etc.), see [MDP Foundations](#3.1). For training loop patterns that use these utilities, see [Training Loop Structure](#7.1).

---

## Overview of Environment Management

The repository uses a factory pattern combined with OpenAI Gym wrappers to provide flexible environment configuration. All algorithm implementations rely on the same core utilities to:

1. Create reproducible environment instances with consistent seeding
2. Apply custom reward transformations through wrapper chains
3. Record and visualize agent demonstrations
4. Support both training and evaluation modes

**Key Design Pattern**: The `get_make_env_fn()` function returns a factory that creates environments on-demand, enabling parallel execution in multi-threaded algorithms like A3C while maintaining isolation between environment instances.

---

## Environment Factory Pattern

### get_make_env_fn

The `get_make_env_fn()` function creates environment factory functions with configurable parameters. This indirection is necessary because:

- Environment objects cannot be safely pickled for multiprocessing
- Different training phases (warmup, training, evaluation) need different configurations
- Video recording requires temporary directories managed per-environment

```mermaid
graph TB
    GetMakeFn["get_make_env_fn(**kargs)"]
    GetMakeFn -->|returns| Factory["make_env_fn(env_name, seed, ...)"]
    
    Factory -->|creates| GymMake["gym.make(env_name)"]
    GymMake -->|optionally unwraps| Unwrapped["env.unwrapped"]
    Unwrapped -->|applies| InnerWrappers["inner_wrappers[]<br/>(DiscountedCartPole, MCCartPole)"]
    InnerWrappers -->|wraps in| Monitor["gym.wrappers.Monitor<br/>(video recording)"]
    Monitor -->|applies| OuterWrappers["outer_wrappers[]<br/>(RenderUint8)"]
    OuterWrappers -->|returns| FinalEnv["Configured Environment"]
    
    Factory -.->|creates| TempDir["tempfile.mkdtemp()<br/>(for recordings)"]
    TempDir -.-> Monitor
```

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:154-181](), [notebooks/chapter_12/chapter-12.ipynb:158-185]()

### Function Signature and Parameters

| Parameter | Type | Purpose |
|-----------|------|---------|
| `env_name` | str | Gym environment ID (e.g., "CartPole-v0") |
| `seed` | int or None | Random seed for reproducibility |
| `render` | bool or str | Rendering mode ('rgb_array', 'human', True) |
| `record` | bool | Whether to record episodes as videos |
| `unwrapped` | bool | Whether to access raw environment (bypassing TimeLimit wrappers) |
| `monitor_mode` | str or None | Monitor mode ('evaluation', 'training', None) |
| `inner_wrappers` | list or None | Wrappers to apply before Monitor (e.g., reward shaping) |
| `outer_wrappers` | list or None | Wrappers to apply after Monitor (e.g., rendering fixes) |

**Usage Pattern** across algorithms:

```python
# In REINFORCE, DDPG, etc. initialization
make_env_fn, make_env_kargs = get_make_env_fn(**some_config)

# During training
env = make_env_fn(**make_env_kargs, seed=self.seed)

# During evaluation with recording
eval_env = make_env_fn(**make_env_kargs, 
                       monitor_mode='evaluation', 
                       render=True, 
                       record=True)
```

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:154-181](), [notebooks/chapter_12/chapter-12.ipynb:158-185]()

---

## Custom Gym Wrappers

The repository implements three custom wrappers that modify environment behavior to match specific algorithmic requirements. All inherit from `gym.Wrapper` and override the `step()` or `render()` methods.

### Wrapper Hierarchy

```mermaid
graph LR
    GymWrapper["gym.Wrapper<br/>(base class)"]
    GymWrapper --> DiscountedCartPole["DiscountedCartPole<br/>(sparse penalty)"]
    GymWrapper --> MCCartPole["MCCartPole<br/>(terminal rewards)"]
    GymWrapper --> RenderUint8["RenderUint8<br/>(render type fix)"]
    
    DiscountedCartPole -.->|used in| REINFORCE["REINFORCE<br/>policy gradient"]
    MCCartPole -.->|used in| MC["Monte Carlo<br/>algorithms"]
    RenderUint8 -.->|used in| DDPG["DDPG/TD3/SAC<br/>(pybullet envs)"]
```

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:287-327](), [notebooks/chapter_12/chapter-12.ipynb:284-292]()

### DiscountedCartPole

Transforms CartPole rewards from `+1` per timestep to a sparse penalty structure:
- Returns `-1` when the pole falls (terminal failure)
- Returns `0` for all other timesteps

This reward structure encourages maximizing episode length through discounted returns rather than accumulating positive rewards.

**Implementation Details**:
- Checks violation of `x_threshold` (cart position bounds)
- Checks violation of `theta_threshold_radians` (pole angle bounds)
- Only penalizes true failures, not time limit truncations

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:287-301]()

### MCCartPole

Transforms CartPole rewards for Monte Carlo learning:
- Returns `0` on terminal failure (pole falls)
- Returns `env._max_episode_steps` on success (episode completes without failure)

This creates a clear success/failure signal at episode termination, which is more suitable for Monte Carlo methods that compute returns from terminal states backward.

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:309-327]()

### RenderUint8

Ensures render output is correctly typed as `uint8` for video encoding:

```python
def render(self, mode='rgb_array'):
    frame = self.env.render(mode=mode)
    return frame.astype(np.uint8)
```

This wrapper is necessary for PyBullet environments (Hopper, Walker2D, HalfCheetah) which may return float arrays from `render()`, causing video encoding errors.

**Sources**: [notebooks/chapter_12/chapter-12.ipynb:284-292]()

### Wrapper Application Order

The wrapper order matters because each modifies the interface seen by the next layer:

```mermaid
graph TB
    Base["Base Environment<br/>(gym.make)"]
    Base -->|wraps| Inner["inner_wrappers<br/>(modify step/reset)"]
    Inner -->|wraps| Monitor["gym.wrappers.Monitor<br/>(record videos)"]
    Monitor -->|wraps| Outer["outer_wrappers<br/>(modify render)"]
    
    Note1["Reward shaping wrappers<br/>applied BEFORE monitoring<br/>so recorded behavior<br/>reflects transformed rewards"]
    Note2["Rendering fixes applied AFTER<br/>monitoring so video encoding<br/>receives correct dtypes"]
    
    Inner -.-> Note1
    Outer -.-> Note2
```

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:169-179](), [notebooks/chapter_12/chapter-12.ipynb:173-183]()

---

## Video Recording and Display

### Recording Configuration

The `gym.wrappers.Monitor` wrapper handles video recording when enabled:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `force=True` | Always | Overwrite existing recordings in temp directory |
| `mode=monitor_mode` | 'evaluation' or 'training' | Affects filename patterns |
| `video_callable=lambda e_idx: record` | Function | Records all episodes when `record=True` |

The Monitor automatically creates `.mp4` files and `.meta.json` metadata files in the temporary directory.

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:172-175](), [notebooks/chapter_12/chapter-12.ipynb:176-179]()

### Video Display Utilities

```mermaid
graph TB
    Videos["env.videos<br/>[(video_path, meta_path), ...]"]
    Videos --> GetVideos["get_videos_html()<br/>(embed MP4 in notebook)"]
    Videos --> GetGif["get_gif_html()<br/>(convert to GIF)"]
    
    GetVideos -->|base64 encode| VideoHTML["HTML with &lt;video&gt; tags"]
    
    GetGif -->|ffmpeg| PPM["PPM image stream"]
    PPM -->|convert| GIF["Optimized GIF"]
    GIF -->|base64 encode| GifHTML["HTML with &lt;img&gt; tags"]
    
    VideoHTML --> Display["IPython.display.HTML"]
    GifHTML --> Display
```

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:189-272](), [notebooks/chapter_12/chapter-12.ipynb:193-276]()

### get_videos_html

Embeds recorded videos directly in Jupyter notebooks as HTML5 video players:

```python
get_videos_html(env_videos, title, max_n_videos=4)
```

**Process**:
1. Selects up to `max_n_videos` episodes via linear spacing across all recordings
2. Reads each `.mp4` file as binary data
3. Base64-encodes the video data
4. Generates HTML `<video>` tags with embedded data URLs
5. Reads metadata to display episode IDs

**Advantages**: Native browser video playback with controls, smaller file sizes than GIFs.

**Disadvantages**: May not render in all output formats (e.g., exported PDFs).

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:189-213](), [notebooks/chapter_12/chapter-12.ipynb:193-217]()

### get_gif_html

Converts videos to animated GIFs for broader compatibility:

```python
get_gif_html(env_videos, title, subtitle_eps=None, max_n_videos=4)
```

**Conversion Pipeline**:
1. Uses `ffmpeg` to decode video to PPM image stream at 7 fps
2. Scales to 512px width to reduce file size
3. Pipes to ImageMagick `convert` command
4. Applies optimization: decoalesce, fuzz, dither, layer optimization
5. Caches the resulting `.gif` file alongside the original video

**Parameters**:
- `subtitle_eps`: Optional list to map episode indices to meaningful labels (used in `demo_progression()`)

**Advantages**: Displays in any environment that supports images, including Markdown viewers.

**Disadvantages**: Larger file sizes, lower quality than video.

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:221-272](), [notebooks/chapter_12/chapter-12.ipynb:225-276]()

### Video Utility Integration

These utilities are called by agent methods `demo_last()` and `demo_progression()`:

```mermaid
graph LR
    DemoLast["agent.demo_last()<br/>(show final performance)"]
    DemoProg["agent.demo_progression()<br/>(show learning curve)"]
    
    DemoLast -->|creates| EvalEnv1["make_env_fn(<br/>monitor_mode='evaluation',<br/>record=True)"]
    DemoProg -->|creates| EvalEnv2["make_env_fn(<br/>monitor_mode='evaluation',<br/>record=True)"]
    
    DemoLast -->|loads| LastCheckpoint["Last checkpoint<br/>model weights"]
    DemoProg -->|loads| AllCheckpoints["All checkpoint<br/>model weights"]
    
    DemoLast -->|runs| NEpisodes["n_episodes<br/>(default 3)"]
    DemoProg -->|runs| OneEach["1 episode per<br/>checkpoint"]
    
    EvalEnv1 --> GetGif1["get_gif_html(env.videos)"]
    EvalEnv2 --> GetGif2["get_gif_html(env.videos,<br/>subtitle_eps=checkpoints)"]
    
    GetGif1 --> HTML1["HTML(data)"]
    GetGif2 --> HTML2["HTML(data)"]
```

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:575-604](), [notebooks/chapter_12/chapter-12.ipynb:783-812]()

---

## System Dependencies

The video utilities require external tools installed in the Docker environment:

| Tool | Purpose | Docker Layer |
|------|---------|--------------|
| `ffmpeg` | Video decoding and frame extraction | System packages ([docker/Dockerfile:22]()) |
| `imagemagick` (convert) | GIF creation and optimization | System packages ([docker/Dockerfile:28]()) |
| `xvfb` | Virtual framebuffer for headless rendering | System packages ([docker/Dockerfile:59]()) |

The startup script wraps the Jupyter server with `xvfb-run` to enable headless rendering:

```bash
xvfb-run -s "-screen 0 1280x720x24" /usr/local/bin/start-notebook.sh
```

This allows environments to render frames even without a physical display, which is essential for remote training and video recording.

**Sources**: [docker/Dockerfile:11-61](), [docker/Dockerfile:249-253]()

---

## Usage Examples Across Algorithms

### REINFORCE with Custom Wrappers

```python
# Chapter 11 example
make_env_fn, make_env_kargs = get_make_env_fn(
    env_name='CartPole-v0',
    inner_wrappers=[MCCartPole]  # Apply MC reward structure
)

agent = REINFORCE(...)
agent.train(make_env_fn, make_env_kargs, seed=12, ...)
```

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:154-181]()

### DDPG with Rendering Fix

```python
# Chapter 12 example for PyBullet environments
make_env_fn, make_env_kargs = get_make_env_fn(
    env_name='HopperBulletEnv-v0',
    outer_wrappers=[RenderUint8]  # Fix render dtype for video recording
)

agent = DDPG(...)
agent.train(make_env_fn, make_env_kargs, seed=12, ...)
```

**Sources**: [notebooks/chapter_12/chapter-12.ipynb:158-185]()

### Video Demonstration Pattern

All agents implement the same demonstration interface:

```python
# Show fully-trained agent
agent.demo_last(title='Trained Agent', n_episodes=3, max_n_videos=3)

# Show learning progression across checkpoints
agent.demo_progression(title='Learning Progression', max_n_videos=5)
```

Both methods return `IPython.display.HTML` objects that render inline in notebooks.

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:575-604](), [notebooks/chapter_12/chapter-12.ipynb:783-812]()

---

## Summary Table

| Utility | Purpose | File Locations | Used By |
|---------|---------|----------------|---------|
| `get_make_env_fn()` | Environment factory creation | [chapter_11:154-181](), [chapter_12:158-185]() | All agents |
| `DiscountedCartPole` | Sparse penalty rewards | [chapter_11:287-301]() | REINFORCE |
| `MCCartPole` | Terminal-only rewards | [chapter_11:309-327]() | Monte Carlo methods |
| `RenderUint8` | Fix render output type | [chapter_12:284-292]() | DDPG, TD3, SAC |
| `get_videos_html()` | MP4 embedding | [chapter_11:189-213](), [chapter_12:193-217]() | Evaluation (rarely used) |
| `get_gif_html()` | GIF conversion & embedding | [chapter_11:221-272](), [chapter_12:225-276]() | `demo_last()`, `demo_progression()` |

---

