<!-- source: DeepWiki mcp.deepwiki.com · repo decoderesearch/saelens · page 7 Model Integration · fetched 2026-11-28 -->

# Model Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [benchmark/test_eval_all_loadable_saes.py](benchmark/test_eval_all_loadable_saes.py)
- [pyproject.toml](pyproject.toml)
- [sae_lens/__init__.py](sae_lens/__init__.py)
- [sae_lens/load_model.py](sae_lens/load_model.py)

</details>



## Purpose and Scope

This document describes how SAE Lens integrates with different model frameworks to extract activations for SAE training and evaluation. SAE Lens supports three primary model frameworks: TransformerLens for native integration, HuggingFace Transformers through a proxy wrapper, and optionally Mamba-Lens for state-space models.

For information about using these models in the training pipeline, see [Training Pipeline Overview](#4.1). For details on the activation extraction and storage system, see [Activation Storage](#4.4).

## Model Integration Architecture

SAE Lens abstracts over different model frameworks through a unified interface based on TransformerLens's `HookedRootModule`. All supported model types are loaded via the `load_model()` function and provide hook points for activation extraction.

```mermaid
graph TB
    subgraph "Model Loading Interface"
        load_model["load_model()<br/>sae_lens/load_model.py"]
    end
    
    subgraph "Model Types"
        HT["HookedTransformer<br/>TransformerLens native"]
        HM["HookedMamba<br/>Mamba-Lens"]
        HP["HookedProxyLM<br/>HuggingFace wrapper"]
    end
    
    subgraph "Base Interface"
        HRM["HookedRootModule<br/>TransformerLens base"]
        HookDict["hook_dict<br/>name -> HookPoint"]
    end
    
    subgraph "SAE Lens Components"
        ActStore["ActivationsStore"]
        Evals["run_evals()"]
        Runner["LanguageModelSAETrainingRunner"]
    end
    
    load_model --> HT
    load_model --> HM
    load_model --> HP
    
    HT --> HRM
    HM --> HRM
    HP --> HRM
    
    HRM --> HookDict
    
    HookDict --> ActStore
    HookDict --> Evals
    ActStore --> Runner
```

**Sources:** [sae_lens/load_model.py:17-61]()

The `load_model()` function dispatches to the appropriate loader based on `model_class_name`:

| Model Class Name | Framework | Loader Function | Requirements |
|-----------------|-----------|-----------------|--------------|
| `HookedTransformer` | TransformerLens | `HookedTransformer.from_pretrained_no_processing()` | transformer-lens |
| `HookedMamba` | Mamba-Lens | `HookedMamba.from_pretrained()` | mamba-lens (optional) |
| `AutoModelForCausalLM` | HuggingFace | Wrapped in `HookedProxyLM` | transformers |

**Sources:** [sae_lens/load_model.py:17-61](), [pyproject.toml:22-30]()

## TransformerLens Models

### Native Integration with HookedTransformer

TransformerLens models provide first-class support through the `HookedTransformer` class. This is the most straightforward integration path, as `HookedTransformer` is already a `HookedRootModule` with built-in hook points.

```mermaid
graph LR
    subgraph "Loading"
        load_model["load_model()"]
        from_pretrained["HookedTransformer.from_pretrained_no_processing()"]
    end
    
    subgraph "HookedTransformer Features"
        hooks["Built-in hook_dict"]
        tokens["to_tokens()"]
        forward["forward()<br/>with caching"]
        devices["Multi-device support"]
    end
    
    subgraph "Hook Points"
        hook_embed["hook_embed"]
        hook_pos["hook_pos"]
        hook_resid["blocks.X.hook_resid_pre/mid/post"]
        hook_attn["blocks.X.attn.hook_q/k/v/z"]
        hook_mlp["blocks.X.mlp.hook_pre/post"]
    end
    
    load_model --> from_pretrained
    from_pretrained --> hooks
    from_pretrained --> tokens
    from_pretrained --> forward
    from_pretrained --> devices
    
    hooks --> hook_embed
    hooks --> hook_pos
    hooks --> hook_resid
    hooks --> hook_attn
    hooks --> hook_mlp
```

**Sources:** [sae_lens/load_model.py:34-37]()

### Multi-Device Support

For large models, TransformerLens supports distributing layers across multiple GPUs via the `n_devices` parameter:

```python
model_from_pretrained_kwargs = {"n_devices": 4}
model = load_model(
    model_class_name="HookedTransformer",
    model_name="gpt2-xl",
    device="cuda",
    model_from_pretrained_kwargs=model_from_pretrained_kwargs
)
```

When `n_devices > 1`, the device is automatically set to `"cuda"` and layers are distributed across `cuda:0` to `cuda:n_devices-1`.

**Sources:** [sae_lens/load_model.py:25-32]()

## HuggingFace Models

### HookedProxyLM Wrapper

For models not natively supported by TransformerLens, SAE Lens provides `HookedProxyLM`, which wraps any HuggingFace `AutoModelForCausalLM` model to make it compatible with the `HookedRootModule` interface.

```mermaid
graph TB
    subgraph "HookedProxyLM Construction"
        AutoModel["AutoModelForCausalLM.from_pretrained()"]
        AutoTokenizer["AutoTokenizer.from_pretrained()"]
        Wrapper["HookedProxyLM(model, tokenizer)"]
    end
    
    subgraph "HookedProxyLM Components"
        model["self.model<br/>HF model"]
        tokenizer["self.tokenizer<br/>HF tokenizer"]
        hook_dict["self.hook_dict<br/>name -> HookPoint"]
        mod_dict["self.mod_dict<br/>module access"]
    end
    
    subgraph "Setup Process"
        named_modules["model.named_modules()"]
        create_hooks["Create HookPoint for each module"]
        register_hooks["Register forward hooks"]
    end
    
    subgraph "Key Methods"
        forward["forward(tokens)<br/>Run model"]
        to_tokens["to_tokens(text)<br/>Tokenize"]
        run_with_cache["run_with_cache()<br/>Capture activations"]
    end
    
    AutoModel --> Wrapper
    AutoTokenizer --> Wrapper
    Wrapper --> model
    Wrapper --> tokenizer
    Wrapper --> hook_dict
    Wrapper --> mod_dict
    
    Wrapper --> named_modules
    named_modules --> create_hooks
    create_hooks --> register_hooks
    register_hooks --> hook_dict
    
    hook_dict --> forward
    tokenizer --> to_tokens
    hook_dict --> run_with_cache
```

**Sources:** [sae_lens/load_model.py:52-57](), [sae_lens/load_model.py:63-93]()

### HookedProxyLM Implementation Details

The wrapper creates hook points for every named module in the HuggingFace model:

```python
class HookedProxyLM(HookedRootModule):
    def setup(self):
        self.mod_dict = {}
        self.named_modules_dict = {}
        self.hook_dict: dict[str, HookPoint] = {}
        for name, module in self.model.named_modules():
            if name == "":
                continue
            
            hook_point = HookPoint()
            hook_point.name = name
            
            module.register_forward_hook(get_hook_fn(hook_point))
            
            self.hook_dict[name] = hook_point
            self.mod_dict[name] = hook_point
            self.named_modules_dict[name] = module
```

**Sources:** [sae_lens/load_model.py:78-93]()

### Forward Hook Function

The `get_hook_fn()` helper creates a forward hook that passes activations through the `HookPoint`:

```python
def get_hook_fn(hook_point: HookPoint):
    def hook_fn(module: Any, input: Any, output: Any):
        if isinstance(output, torch.Tensor):
            return hook_point(output)
        if isinstance(output, tuple) and isinstance(output[0], torch.Tensor):
            return (hook_point(output[0]), *output[1:])
        # if this isn't a tensor, just skip the hook entirely
        return output
    return hook_fn
```

This handles both single tensor outputs and tuple outputs (common in HuggingFace models).

**Sources:** [sae_lens/load_model.py:204-213]()

### Supported Forward Pass Features

`HookedProxyLM` implements a subset of `HookedTransformer`'s forward pass interface sufficient for SAE training and evaluation:

| Feature | Support | Notes |
|---------|---------|-------|
| `return_type="logits"` | ✓ | Returns only logits |
| `return_type="both"` | ✓ | Returns `Output(logits, loss)` |
| `loss_per_token` | ✓ | Computes per-token loss |
| `stop_at_layer` | ✓ | Early stopping for efficiency |
| Activation caching | ✓ | Via `run_with_cache()` |

**Sources:** [sae_lens/load_model.py:101-147]()

### Early Stopping Mechanism

When `stop_at_layer` is specified, `HookedProxyLM` uses a `StopManager` to halt execution after extracting activations from the specified layers:

```mermaid
graph LR
    subgraph "StopManager"
        init["__init__(hook_names)"]
        track["Track called hooks"]
        check["Check if all hooks called"]
        raise["Raise StopForward"]
    end
    
    subgraph "Forward Pass"
        register["Register stop hooks"]
        run["Model forward"]
        catch["Catch StopForward"]
        cleanup["Remove hooks"]
    end
    
    init --> track
    track --> check
    check --> raise
    
    register --> run
    run --> catch
    catch --> cleanup
```

This avoids computing unnecessary layers when only early-layer activations are needed.

**Sources:** [sae_lens/load_model.py:119-139](), [sae_lens/load_model.py:216-233]()

### Tokenization

The `to_tokens()` method wraps the HuggingFace tokenizer with constraints matching `ActivationsStore` usage:

- `prepend_bos` must be `False`
- `padding_side` must be `None`
- `truncate` must be `False`
- `move_to_device` must be `False`

If the tokenizer automatically adds BOS tokens, they are manually removed using `get_tokens_with_bos_removed()`.

**Sources:** [sae_lens/load_model.py:149-191]()

## Mamba Models

### Optional Mamba-Lens Support

SAE Lens supports Mamba state-space models through the optional `mamba-lens` package. This is installed via the `mamba` extra:

```bash
pip install sae-lens[mamba]
```

**Sources:** [pyproject.toml:30](), [pyproject.toml:62-63]()

### Loading Mamba Models

When `model_class_name="HookedMamba"`, `load_model()` attempts to import and use `HookedMamba`:

```python
if model_class_name == "HookedMamba":
    try:
        from mamba_lens import HookedMamba
    except ImportError:
        raise ValueError(
            "mamba-lens must be installed to work with mamba models. "
            "This can be added with `pip install sae-lens[mamba]`"
        )
    return cast(
        HookedRootModule,
        HookedMamba.from_pretrained(
            model_name, device=device, **model_from_pretrained_kwargs
        ),
    )
```

Like `HookedTransformer`, `HookedMamba` is already a `HookedRootModule` with built-in hook points, so no wrapper is needed.

**Sources:** [sae_lens/load_model.py:38-51]()

## Hook Points

### Hook Point Concept

Hook points are named locations in the model where activations can be extracted or modified. They are the fundamental mechanism for integrating SAEs with models.

```mermaid
graph TB
    subgraph "Hook Point Structure"
        name["hook_point.name<br/>'blocks.5.hook_resid_post'"]
        module["Registered on module"]
        callbacks["List of hook functions"]
    end
    
    subgraph "Hook Execution"
        forward["Module forward pass"]
        intercept["HookPoint called"]
        transform["Apply hook functions"]
        return["Return transformed activation"]
    end
    
    subgraph "Common Hook Patterns"
        extract["Extract activations"]
        modify["Modify activations"]
        cache["Cache for later use"]
    end
    
    name --> intercept
    module --> forward
    forward --> intercept
    intercept --> callbacks
    callbacks --> transform
    transform --> return
    
    callbacks --> extract
    callbacks --> modify
    callbacks --> cache
```

**Sources:** [sae_lens/load_model.py:86-92]()

### Hook Name Patterns

Hook names follow hierarchical patterns that identify specific locations in the model:

| Hook Name Pattern | Location | Common Use |
|------------------|----------|-----------|
| `hook_embed` | Token embeddings | Input representation |
| `hook_pos` | Positional embeddings | Position information |
| `blocks.{layer}.hook_resid_pre` | Before attention | Pre-attention residual |
| `blocks.{layer}.hook_resid_mid` | After attention | Pre-MLP residual |
| `blocks.{layer}.hook_resid_post` | After MLP | Post-layer residual |
| `blocks.{layer}.attn.hook_q` | Attention queries | Attention mechanism |
| `blocks.{layer}.attn.hook_k` | Attention keys | Attention mechanism |
| `blocks.{layer}.attn.hook_v` | Attention values | Attention mechanism |
| `blocks.{layer}.attn.hook_z` | Attention output | Attention result |
| `blocks.{layer}.mlp.hook_pre` | MLP input | MLP activations |
| `blocks.{layer}.mlp.hook_post` | MLP output | MLP result |

For HuggingFace models via `HookedProxyLM`, hook names correspond directly to the module names in the model (e.g., `model.layers.5.self_attn.o_proj`).

**Sources:** [sae_lens/load_model.py:78-93]()

### Using Hook Points in ActivationsStore

The `ActivationsStore` uses hook points to extract activations during training:

```python
# Hook name specified in SAE config
hook_name = "blocks.10.hook_resid_post"

# Extract activations at this hook point
with model.hooks(fwd_hooks=[(hook_name, store_hook_fn)]):
    logits = model(tokens)
```

The hook name is stored in the SAE configuration and determines which layer's activations are used for training.

**Sources:** Referenced implicitly through the overall system architecture

### Hook Point Access in HookedProxyLM

For HuggingFace models, `HookedProxyLM` provides direct access to hook points via `hook_dict`:

```python
# Access a specific hook point
hook_point = model.hook_dict["model.layers.10.self_attn.o_proj"]

# Register a hook function
def my_hook(activations):
    print(f"Shape: {activations.shape}")
    return activations

hook_point.add_hook(my_hook)
```

This allows the same hook-based activation extraction to work regardless of the underlying model framework.

**Sources:** [sae_lens/load_model.py:81]()

## Model Loading Configuration

### Configuration Parameters

The `load_model()` function accepts configuration through `model_from_pretrained_kwargs`:

```python
def load_model(
    model_class_name: str,              # "HookedTransformer", "HookedMamba", "AutoModelForCausalLM"
    model_name: str,                     # Model identifier (HF repo or TLens name)
    device: str | torch.device | None,  # Target device
    model_from_pretrained_kwargs: dict[str, Any] | None  # Framework-specific args
) -> HookedRootModule
```

Common `model_from_pretrained_kwargs`:

| Parameter | Framework | Description |
|-----------|-----------|-------------|
| `n_devices` | TransformerLens | Number of GPUs for model parallelism |
| `dtype` | All | Model precision (e.g., `torch.float16`) |
| `torch_dtype` | HuggingFace | Alternative to `dtype` |
| `load_in_8bit` | HuggingFace | Enable 8-bit quantization |
| `trust_remote_code` | HuggingFace | Allow custom model code |

**Sources:** [sae_lens/load_model.py:17-24]()

### Integration with Training Configuration

Model loading is typically invoked from `LanguageModelSAETrainingRunner` using configuration from `LanguageModelSAERunnerConfig`:

```python
model = load_model(
    model_class_name=cfg.model_class_name,
    model_name=cfg.model_name,
    device=cfg.device,
    model_from_pretrained_kwargs=cfg.model_from_pretrained_kwargs
)
```

The loaded model is then passed to `ActivationsStore` for activation extraction during training.

**Sources:** Referenced through system architecture - specific usage in training runner

### Testing Model Loading

The test suite validates that all models load correctly and support the required operations:

```python
# Test basic loading
sae = SAE.from_pretrained(release, sae_name, device=device)

# Test forward pass
sae_in = torch.randn(1, sae.cfg.d_in).to(device)
sae_out = sae(sae_in)
assert sae_out.shape == sae_in.shape

# Test with activation store
activation_store = ActivationsStore.from_sae(
    model=model,
    sae=sae,
    dataset=dataset,
    device=device,
)
```

**Sources:** [benchmark/test_eval_all_loadable_saes.py:89-127]()

---

