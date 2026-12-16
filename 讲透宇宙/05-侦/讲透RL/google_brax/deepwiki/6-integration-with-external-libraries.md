<!-- source: DeepWiki mcp.deepwiki.com · repo google/brax · page 6 Integration with External Libraries · fetched 2026-11-13 -->

# Integration with External Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brax/envs/wrappers/dm_env.py](brax/envs/wrappers/dm_env.py)
- [brax/envs/wrappers/dm_env_test.py](brax/envs/wrappers/dm_env_test.py)
- [brax/envs/wrappers/gym.py](brax/envs/wrappers/gym.py)
- [brax/envs/wrappers/gym_test.py](brax/envs/wrappers/gym_test.py)
- [brax/generalized/base.py](brax/generalized/base.py)
- [brax/io/mjcf_test.py](brax/io/mjcf_test.py)
- [brax/io/torch.py](brax/io/torch.py)
- [brax/test_data/world_self_collision.xml](brax/test_data/world_self_collision.xml)

</details>



This page covers Brax's compatibility layers that allow it to interoperate with three external frameworks: **PyTorch** (via a JAX tensor bridge), **OpenAI Gym** (via single-env and vectorized wrappers), and **DeepMind dm_env** (via a TimeStep-based wrapper).

These components sit at the boundary of Brax's internal JAX-based system and external consumer code. For documentation on Brax's internal environment abstractions, see [Environment Base Classes](#3.1) and [Environment Wrappers](#3.4). For information on serialization and visualization I/O, see [I/O and Visualization](#5).

---

## Overview

The three integration points map onto two locations in the codebase:

| External Library | Location | Key Symbols |
|---|---|---|
| PyTorch | `brax/io/torch.py` | `torch_to_jax`, `jax_to_torch` |
| OpenAI Gym | `brax/envs/wrappers/gym.py` | `GymWrapper`, `VectorGymWrapper` |
| DeepMind dm_env | `brax/envs/wrappers/dm_env.py` | `DmEnvWrapper` |

**Integration architecture diagram:**

```mermaid
graph TD
    subgraph "brax internals"
        PipelineEnv["PipelineEnv\n(brax/envs/base.py)"]
        JaxArray["jax.Array"]
    end

    subgraph "brax/envs/wrappers/gym.py"
        GymWrapper["GymWrapper\n(gym.Env)"]
        VectorGymWrapper["VectorGymWrapper\n(gym.vector.VectorEnv)"]
    end

    subgraph "brax/envs/wrappers/dm_env.py"
        DmEnvWrapper["DmEnvWrapper\n(dm_env.Environment)"]
    end

    subgraph "brax/io/torch.py"
        torch_to_jax["torch_to_jax()"]
        jax_to_torch["jax_to_torch()"]
    end

    subgraph "external consumers"
        GymConsumer["gym.Env consumer\n(e.g. Stable-Baselines3)"]
        VecGymConsumer["gym.vector.VectorEnv consumer"]
        DmConsumer["dm_env consumer\n(e.g. Acme)"]
        TorchConsumer["PyTorch agent\nor training loop"]
    end

    PipelineEnv --> GymWrapper --> GymConsumer
    PipelineEnv --> VectorGymWrapper --> VecGymConsumer
    PipelineEnv --> DmEnvWrapper --> DmConsumer
    JaxArray --> jax_to_torch --> TorchConsumer
    TorchConsumer --> torch_to_jax --> JaxArray
```

Sources: [brax/io/torch.py:1-102](), [brax/envs/wrappers/gym.py:1-159](), [brax/envs/wrappers/dm_env.py:1-125]()

---

## PyTorch Integration

`brax/io/torch.py` provides two functions for zero-copy conversion between JAX arrays and PyTorch tensors. Both functions use the **DLPack protocol**, which allows shared memory access between frameworks without copying data when the arrays live on the same device.

### Import behavior

The module performs an **eager import** of `torch` at module load time. If PyTorch is not installed, `import brax.io.torch` raises an `ImportError` with a descriptive warning message [brax/io/torch.py:25-34](). There is no optional import or lazy loading.

### `torch_to_jax`

Defined in [brax/io/torch.py:39-63]().

`torch_to_jax` is a `functools.singledispatch` function with two registered implementations:

| Input type | Handler | Behavior |
|---|---|---|
| `torch.Tensor` | `_tensor_to_jax` | Calls `jax_dlpack.from_dlpack(value)` |
| `collections.abc.Mapping` | `_torch_dict_to_jax` | Recursively applies `torch_to_jax` to each value, preserving the mapping type |

The base dispatch (any unregistered type) returns `None` silently.

### `jax_to_torch`

Defined in [brax/io/torch.py:66-101]().

`jax_to_torch` is also a `functools.singledispatch` function:

| Input type | Handler | Behavior |
|---|---|---|
| `jax.Array` | `_jaxarray_to_tensor` | Casts to `float32`, then calls `torch_dlpack.from_dlpack(value)` |
| `collections.abc.Mapping` | `_jax_dict_to_torch` | Recursively applies `jax_to_torch` to each value |

**Important:** `_jaxarray_to_tensor` unconditionally casts the input array to `float32` before conversion [brax/io/torch.py:88](). This means integer or double-precision JAX arrays will be silently truncated to single precision.

The `device` parameter (type `Union[str, torch.device, None]`) is accepted by `jax_to_torch` and propagated through mapping recursion. If provided, `.to(device=device)` is called on the resulting tensor [brax/io/torch.py:89-91]().

**Dispatch and conversion flow diagram:**

```mermaid
flowchart LR
    TorchTensor["torch.Tensor"]
    TorchDict["Mapping\n(e.g. dict of tensors)"]
    JaxArray["jax.Array"]
    JaxDict["Mapping\n(e.g. dict of jax.Array)"]

    torch_to_jax["torch_to_jax()\n@singledispatch"]
    jax_to_torch["jax_to_torch()\n@singledispatch"]

    _tensor_to_jax["_tensor_to_jax()\njax_dlpack.from_dlpack(value)"]
    _torch_dict_to_jax["_torch_dict_to_jax()\nrecurse over values"]
    _jaxarray_to_tensor["_jaxarray_to_tensor()\nvalue.astype('float32')\ntorch_dlpack.from_dlpack()"]
    _jax_dict_to_torch["_jax_dict_to_torch()\nrecurse over values"]

    TorchTensor --> torch_to_jax --> _tensor_to_jax --> JaxArray
    TorchDict --> torch_to_jax --> _torch_dict_to_jax --> JaxDict
    JaxArray --> jax_to_torch --> _jaxarray_to_tensor --> TorchTensor
    JaxDict --> jax_to_torch --> _jax_dict_to_torch --> TorchDict
```

Sources: [brax/io/torch.py:39-101]()

### Using PyTorch agents with Brax environments

A typical pattern for a PyTorch-based agent interacting with a Brax environment:

1. Wrap the Brax environment with `GymWrapper` (see [Gym and DM-Env Compatibility](#6.2) below).
2. Call `env.reset()` / `env.step()` — these return JAX device arrays directly (noted in comments at [brax/envs/wrappers/gym.py:69-70]()).
3. Convert observations to PyTorch tensors with `jax_to_torch(obs)`.
4. Compute actions in PyTorch and convert back with `torch_to_jax(action)` before passing to the environment.

The gym wrappers deliberately return JAX device arrays rather than NumPy arrays to facilitate this pattern.

---

## Gym and DM-Env Compatibility

### GymWrapper

`GymWrapper` [brax/envs/wrappers/gym.py:28-89]() wraps a single `PipelineEnv` instance and implements the `gym.Env` interface.

**Constructor parameters:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `env` | `PipelineEnv` | — | The Brax environment to wrap |
| `seed` | `int` | `0` | Initial RNG seed |
| `backend` | `Optional[str]` | `None` | JAX backend string passed to `jax.jit` |

**Key behaviors:**

- `observation_space`: A `gym.spaces.Box` with bounds `[-inf, inf]` and shape `(env.observation_size,)`, dtype `float32`.
- `action_space`: A `gym.spaces.Box` constructed from `env.sys.actuator.ctrl_range`, with per-actuator lower and upper bounds.
- `_reset` and `_step` are JIT-compiled at construction time via `jax.jit(..., backend=self.backend)`. This incurs a one-time compilation cost on first call.
- `reset()` returns a JAX device array (not a NumPy array), enabling zero-copy handoff to PyTorch.
- `step(action)` returns `(obs, reward, done, info)` where `info` is `{**state.metrics, **state.info}`.
- `render(mode='rgb_array')` delegates to `image.render_array` from `brax/io/image.py`.
- The class variable `_gym_disable_underscore_compat = True` [brax/envs/wrappers/gym.py:33]() prevents `gym.register` from treating the internal `_reset` and `_step` attributes as deprecated API markers.

### VectorGymWrapper

`VectorGymWrapper` [brax/envs/wrappers/gym.py:92-159]() wraps a **batched** `PipelineEnv` (i.e., one already wrapped with `VmapWrapper`) and implements `gym.vector.VectorEnv`.

**Constructor parameters:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `env` | `PipelineEnv` | — | Must have a `batch_size` attribute |
| `seed` | `int` | `0` | Initial RNG seed |
| `backend` | `Optional[str]` | `None` | JAX backend string |

**Key behaviors:**

- Raises `ValueError` if the wrapped environment does not have a `batch_size` attribute [brax/envs/wrappers/gym.py:107-108]().
- `self.num_envs` is set to `env.batch_size`.
- `observation_space` and `action_space` are batched using `gym.vector.utils.batch_space`.
- `render(mode='rgb_array')` renders each environment in the batch individually and stacks them with `np.stack` [brax/envs/wrappers/gym.py:153-156]().

**Constructing a VectorGymWrapper:**

```
# Pseudocode — do not copy as-is
base_env = envs.create('ant')
batched_env = training.VmapWrapper(base_env, batch_size=256)
vec_env = VectorGymWrapper(batched_env, seed=42)
```

This pattern is validated in [brax/envs/wrappers/gym_test.py:38-49]().

### DmEnvWrapper

`DmEnvWrapper` [brax/envs/wrappers/dm_env.py:28-125]() wraps a `PipelineEnv` and implements `dm_env.Environment`.

**Constructor parameters:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `env` | `PipelineEnv` | — | The Brax environment to wrap |
| `seed` | `int` | `0` | Initial RNG seed |
| `backend` | `Optional[str]` | `None` | JAX backend string |

**Specs constructed at initialization:**

| Spec | Type | Source |
|---|---|---|
| `observation_spec` | `specs.BoundedArray` | From `env.observation_spec()` if available, else `[-inf, inf]` box of shape `(observation_size,)` |
| `action_spec` | `specs.BoundedArray` | From `env.action_spec()` if available, else derived from `env.sys.actuator.ctrl_range` |
| `reward_spec` | `specs.Array` | Scalar `float32` |
| `discount_spec` | `specs.BoundedArray` | From `env.discount_spec()` if available, else `[0.0, 1.0]` scalar |

**TimeStep construction:**

- `reset()` returns a `dm_env.TimeStep` with `step_type=dm_env.StepType.FIRST`, `reward=None`, `discount=1.0`.
- `step(action)` returns a `dm_env.TimeStep` with `step_type=dm_env.StepType.MID` when `done` is falsy, or `dm_env.StepType.LAST` when `done` is truthy [brax/envs/wrappers/dm_env.py:95-103]().
- The `info` dict from `state` is not exposed through the TimeStep interface — it is discarded [brax/envs/wrappers/dm_env.py:97]().
- `render()` calls `image.render_array` at fixed 256×256 resolution [brax/envs/wrappers/dm_env.py:124]().

### Wrapper class hierarchy diagram

```mermaid
classDiagram
    class "gym.Env" {
        +reset()
        +step(action)
        +render()
        +seed(seed)
    }
    class "gym.vector.VectorEnv" {
        +reset()
        +step(action)
        +render()
        +seed(seed)
        +num_envs
    }
    class "dm_env.Environment" {
        +reset() TimeStep
        +step(action) TimeStep
        +observation_spec()
        +action_spec()
        +reward_spec()
        +discount_spec()
    }
    class "GymWrapper" {
        +_env: PipelineEnv
        +observation_space: Box
        +action_space: Box
        +_reset: jit-compiled fn
        +_step: jit-compiled fn
        +_gym_disable_underscore_compat: bool
    }
    class "VectorGymWrapper" {
        +_env: PipelineEnv (batched)
        +num_envs: int
        +observation_space: batched Box
        +action_space: batched Box
        +_gym_disable_underscore_compat: bool
    }
    class "DmEnvWrapper" {
        +_env: PipelineEnv
        +_observation_spec: BoundedArray
        +_action_spec: BoundedArray
        +_reward_spec: Array
        +_discount_spec: BoundedArray
        +_reset: jit-compiled fn
        +_step: jit-compiled fn
    }

    "gym.Env" <|-- "GymWrapper"
    "gym.vector.VectorEnv" <|-- "VectorGymWrapper"
    "dm_env.Environment" <|-- "DmEnvWrapper"
```

Sources: [brax/envs/wrappers/gym.py:28-159](), [brax/envs/wrappers/dm_env.py:28-125]()

### Shared design patterns across all three wrappers

All three wrappers share a common internal pattern:

1. **JIT compilation at construction time.** Both `_reset` and `_step` closures are compiled with `jax.jit(..., backend=self.backend)` in `__init__`. First call triggers actual compilation.
2. **Key management.** A `jax.random.PRNGKey` is stored as `self._key` and advanced on each reset by splitting.
3. **Backend forwarding.** The `backend` parameter is passed directly to `jax.jit`, allowing the user to target a specific hardware backend (e.g., `'gpu'`, `'tpu'`, `'cpu'`).
4. **State caching.** The most recent `State` is stored as `self._state` for use in `render()`.

The internal step closure in all wrappers has the same signature and return shape:

```
# From gym.py and dm_env.py — internal JIT closure pattern
def step(state, action):
    state = self._env.step(state, action)
    info = {**state.metrics, **state.info}
    return state, state.obs, state.reward, state.done, info
```

[brax/envs/wrappers/gym.py:60-64](), [brax/envs/wrappers/dm_env.py:79-83]()

---

## Choosing a Wrapper

| Scenario | Recommended wrapper |
|---|---|
| Single Brax env, PyTorch or Gym-based agent | `GymWrapper` |
| Batched Brax env (already vmapped), vectorized Gym consumer | `VectorGymWrapper` |
| DeepMind Acme or other dm_env consumer | `DmEnvWrapper` |
| PyTorch model computing actions from Brax observations | `jax_to_torch` / `torch_to_jax` |

For configuring and composing the training wrappers (`VmapWrapper`, `EpisodeWrapper`, `AutoResetWrapper`) that typically precede the external wrappers in a full training setup, see [Environment Wrappers](#3.4).

---

