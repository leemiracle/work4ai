<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/thinc · page 5 Configuration System · fetched 2026-11-19 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thinc/about.py](thinc/about.py)
- [thinc/config.py](thinc/config.py)
- [thinc/optimizers.py](thinc/optimizers.py)
- [thinc/tests/test_config.py](thinc/tests/test_config.py)

</details>



This section covers thinc's declarative configuration system: how components are registered, how config files are written and loaded, and how registered functions are resolved into live Python objects. The configuration system is the mechanism that lets entire training setups be described in text files and reconstructed without custom Python glue code.

For details on the specific objects that are registered through this system, see:
- Optimizers — page [7.1](#7.1)
- Loss functions — page [7.2](#7.2)
- Learning rate schedules — page [7.4](#7.4)
- Layers — page [6](#6)

---

## Architecture Overview

Thinc's configuration system is built on two third-party libraries:

| Library | Role |
|---|---|
| `confection` | Base `registry` class, `Config` parser, `ConfigValidationError`, `Promise`, `VARIABLE_RE` |
| `catalogue` | Per-namespace function catalog with optional Python entry point discovery |

Thinc extends these with its own `registry` class defined in [thinc/config.py]() and re-exports the `Config` and related symbols through `thinc.api`.

**Diagram: Configuration System Module Relationships**

```mermaid
graph TD
    A["thinc.api"]
    B["thinc/config.py\nregistry, Config, ConfigValidationError"]
    C["confection\nconfection.registry, Config, Promise"]
    D["catalogue\ncatalogue.create()"]

    A -->|"re-exports"| B
    B -->|"extends"| C
    B -->|"uses"| D

    E["thinc/optimizers.py"]
    F["thinc/schedules.py (rates.py)"]
    G["thinc/layers/"]
    H["thinc/loss.py"]

    E -->|"@registry.optimizers"| B
    F -->|"@registry.schedules"| B
    G -->|"@registry.layers"| B
    H -->|"@registry.losses"| B
```

Sources: [thinc/config.py:1-30]()

---

## The `registry` Class

[thinc/config.py:8-27]() defines the `registry` class as a subclass of `confection.registry`. It does not override the resolution or validation logic — it only adds thinc-specific sub-registries as class-level attributes.

### Built-in Sub-registries

Each sub-registry is created via `catalogue.create()` with `entry_points=True`, meaning registered functions can also be discovered from installed packages that declare the appropriate Python entry points.

| Attribute | `catalogue` namespace | Typical contents |
|---|---|---|
| `registry.optimizers` | `thinc.optimizers` | `Adam.v1`, `RAdam.v1`, `SGD.v1` |
| `registry.schedules` | `thinc.schedules` | `warmup_linear.v1`, `compounding.v1`, etc. |
| `registry.layers` | `thinc.layers` | `Linear.v1`, `Relu.v1`, `chain.v1`, etc. |
| `registry.losses` | `thinc.losses` | `CategoricalCrossentropy.v1`, etc. |
| `registry.initializers` | `thinc.initializers` | `glorot_uniform_init.v1`, etc. |
| `registry.datasets` | `thinc.datasets` | (user-defined) |
| `registry.ops` | `thinc.ops` | Custom `Ops` implementations |

Sources: [thinc/config.py:9-16]()

### Adding Custom Sub-registries

`registry.create()` adds a new attribute to the class at runtime. It raises `ValueError` if the name already exists.

```
registry.create("my_registry", entry_points=False)
# now accessible as registry.my_registry
```

You can also subclass `registry` directly to add custom registries as class attributes, which is the pattern used in the test suite:

[thinc/tests/test_config.py:91-92]()

Sources: [thinc/config.py:19-27](), [thinc/tests/test_config.py:91-92]()

---

## Registering Functions

Functions are registered with a versioned string name using the sub-registry as a decorator. This versioning convention (`Name.v1`, `Name.v2`, …) allows multiple versions of the same component to coexist in the same registry.

**Diagram: Registration Pattern for Optimizers**

```mermaid
graph LR
    decorator["@registry.optimizers(&quot;Adam.v1&quot;)"]
    fn["def Adam(learn_rate, beta1, ...) -> Optimizer"]
    catalog["catalogue store\n&quot;thinc&quot; / &quot;optimizers&quot; / &quot;Adam.v1&quot;"]

    decorator --> fn
    fn -->|"stored in"| catalog
    catalog -->|"resolved by"| resolver["registry.resolve()"]
```

For example, `Adam.v1` is registered in [thinc/optimizers.py:56-78]() and `RAdam.v1` in [thinc/optimizers.py:31-53]().

When a config block references `@optimizers = "Adam.v1"`, the resolver looks up `"Adam.v1"` in the `thinc.optimizers` catalogue namespace, inspects the function signature, maps config keys to arguments, and calls the function.

Sources: [thinc/optimizers.py:31-98](), [thinc/config.py:8-17]()

---

## Config File Format

Config files use a TOML-inspired syntax processed by `confection`. The key concepts are:

### Sections and Subsections

Each `[section]` or `[section.subsection]` block defines a nested dictionary. A block with a `@registry_name` key is treated as a **Promise**: instead of a plain dict, it resolves to the return value of the registered function.

```toml
[optimizer]
@optimizers = "Adam.v1"
beta1 = 0.9
beta2 = 0.999
use_averages = true
```

### Nested Promises

A sub-block of a Promise block becomes an argument to the outer function. In the example below, `learn_rate` receives the return value of `warmup_linear.v1`, not a dict:

```toml
[optimizer]
@optimizers = "Adam.v1"
beta1 = 0.9

[optimizer.learn_rate]
@schedules = "warmup_linear.v1"
initial_rate = 0.1
warmup_steps = 10000
total_steps = 100000
```

Sources: [thinc/tests/test_config.py:23-88]()

### Variable Interpolation

Values can reference other config values with `${section.subsection:key}` syntax. The variable is substituted before the config is resolved.

```toml
[pipeline.parser.model]
@layers = "spacy.ParserModel.v1"
token_vector_width = 128

[pipeline.parser.model.tok2vec]
@layers = "Tok2Vec.v1"
width = ${pipeline.parser.model:token_vector_width}
```

The `VARIABLE_RE` pattern from `confection` defines the interpolation syntax and is re-exported from [thinc/config.py:30]().

Sources: [thinc/tests/test_config.py:48-55]()

### Positional Arguments

For functions that accept `*args`, use a `*` sub-block, where each key under `*` is an ordered positional argument. The order in the config file is preserved:

```toml
[model]
@layers = "chain.v1"

[model.*.layer1]
@layers = "HashEmbed.v1"
nO = 8

[model.*.layer2]
@layers = "expand_window.v1"
window_size = 1
```

Sources: [thinc/tests/test_config.py:206-229]()

---

## Loading and Resolving Configs

**Diagram: Config Resolution Pipeline**

```mermaid
flowchart TD
    A["Config file on disk\n(.cfg / .ini)"]
    B["Config().from_disk(path)\nor Config().from_str(string)"]
    C["Config object\n(nested dict with Promise nodes)"]
    D["registry.resolve(cfg)\nor registry.resolve(cfg, schema=...)"]
    E["Pydantic validation\n(ConfigValidationError on failure)"]
    F["Resolved Python objects\n(Optimizer, Model, schedule, ...)"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

### `Config` Object

`Config` (from `confection`, re-exported by thinc) is a dict subclass that supports:

| Method | Description |
|---|---|
| `Config().from_str(text)` | Parse a config string |
| `Config().from_disk(path)` | Load a config file from disk |
| `Config().to_str()` | Serialize back to string |
| `Config().to_disk(path)` | Write to disk |

### `registry.resolve()`

`registry.resolve(config)` walks the nested config dict, identifies Promise nodes (those with a `@registry_name` key), looks up the registered function, validates arguments against the function signature (and optionally a Pydantic schema), and returns fully instantiated objects.

- On type mismatch or unknown arguments, a `ConfigValidationError` is raised.
- Resolution is recursive: nested Promises are resolved before outer ones.

Sources: [thinc/config.py:1-30](), [thinc/tests/test_config.py:143-229]()

---

## Subclassing `registry` for Custom Namespaces

External projects (such as spaCy) can subclass `registry` to add their own sub-registries while still having access to all thinc built-ins. The test suite demonstrates this pattern:

[thinc/tests/test_config.py:91-93]()

```
class my_registry(thinc.config.registry):
    cats = catalogue.create("thinc", "tests", "cats", entry_points=False)
```

Calling `my_registry.resolve(config)` resolves all standard thinc namespaces **plus** `@cats` references.

Sources: [thinc/tests/test_config.py:91-135]()

---

## Exported Symbols

[thinc/config.py:30]() lists the public exports from this module:

| Symbol | Origin | Purpose |
|---|---|---|
| `Config` | `confection` | Parse, load, and serialize config files |
| `registry` | `thinc/config.py` | Register and resolve thinc components |
| `ConfigValidationError` | `confection` | Raised on schema or type violations |
| `Promise` | `confection` | Represents an unresolved registered component reference |
| `VARIABLE_RE` | `confection` | Regex for `${...}` interpolation expressions |

All five are available directly from `thinc.api`.

Sources: [thinc/config.py:1-30]()

---

