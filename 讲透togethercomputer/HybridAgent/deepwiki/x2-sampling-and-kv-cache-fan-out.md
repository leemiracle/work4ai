<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/HybridAgent · extra page Sampling and KV-Cache Fan-out · fetched 2026-12-02 -->

# Sampling and KV-Cache Fan-out

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hybrid_agent/sampling.py](hybrid_agent/sampling.py)

</details>



This page details the implementation of batched decoding primitives in `hybrid_agent/sampling.py`, which supports the hybrid generation engine [hybrid_agent/sampling.py:1-4](). The module handles KV-cache replication (fan-out) from a single prefilled context to multiple parallel generation rows, executes lockstep language model forward passes with custom attention masks and positional IDs, applies mode-dependent token masks, and computes filtered sampling probabilities (temperature, top-$k$, top-$p$, and repetition penalty blocks).

---

## 1. KV-Cache Fan-Out Architecture

During hybrid generation, a single prompt is prefilled to produce a batch-1 KV-cache. To explore multiple paths or evaluate parallel hypotheses, the generation engine fans out this cache to a batch size of $B$ rows in place [hybrid_agent/sampling.py:26-37]().

### Cache Layer Introspection and Expansion
The helper functions `_cache_layers` [hybrid_agent/sampling.py:10-15]() and `_layer_tensor_attrs` [hybrid_agent/sampling.py:17-24]() inspect the cache object to locate layer containers and tensor attributes containing a batch dimension. `expand_cache_batch` [hybrid_agent/sampling.py:26-37]() then performs `repeat_interleave` across the batch dimension.

```mermaid
graph TD
    A["Input KV-Cache (Batch 1)"] --> B["_cache_layers(past_kv)"]
    B --> C["_layer_tensor_attrs(layer)"]
    C --> D{"Tensor shape[0] == 1?"}
    D -- "Yes" --> E["tensor.repeat_interleave(batch_size, dim=0).contiguous()"]
    D -- "No / Match" --> F["Skip or Raise ValueError"]
    E --> G["Updated In-Place KV-Cache (Batch B)"]
    F --> G

    sub:Bridge["Natural Language to Code Bridge"]
    H["Conceptual Fan-out"] -.->|Implemented by| E
    I["Cache Layers"] -.->|Introspected by| B
```
*Figure 1: KV-Cache Fan-Out Data Flow and Code Mapping.*

**Sources:** `hybrid_agent/sampling.py:10-37`

---

## 2. Lockstep Forward Passes

Once the KV-cache is expanded, the generation engine runs lockstep forward passes where all $B$ rows advance by a single token simultaneously [hybrid_agent/sampling.py:39-63](). 

The function `forward_step` [hybrid_agent/sampling.py:39-63]() takes embedding inputs of shape `[B, 1, D]`, the shared `past_key_values`, attention masks of shape `[B, L_total]`, position IDs, and cache positions, querying the underlying language model `lm` with `use_cache=True` and `output_hidden_states=True` [hybrid_agent/sampling.py:49-58]().

```mermaid
graph TD
    A["Generation Engine Loop"] -->|inputs_embeds [B, 1, D]| B["forward_step(...)"]
    B --> C["lm(...)"]
    C --> D["outputs.past_key_values"]
    C --> E["outputs.logits[:, -1, :] [B, V]"]
    C --> F["outputs.hidden_states[-1][:, -1, :] [B, D]"]

    sub:Code["Code Entities"]
    B -.->|"Calls"| C
    E -.->|"Next Logits"| G["token_log_probs(...)"]
```
*Figure 2: Lockstep Forward Pass Execution.*

**Sources:** `hybrid_agent/sampling.py:39-63`

---

## 3. Mode-Dependent Token Masks & Log-Probability Computation

After logits are extracted, `token_log_probs` [hybrid_agent/sampling.py:66-97]() computes filtered log-probabilities across the vocabulary space for each row, incorporating blocked tokens, temperature scaling, top-$k$ filtering, and top-$p$ (nucleus) sampling [hybrid_agent/sampling.py:73-74]().

### Transformation Pipeline Table

| Step | Operation | Code Implementation |
| :--- | :--- | :--- |
| **1. Masking** | Fill blocked tokens (e.g., disallowed modes or punctuation) with $-\infty$. | `x = logits.float().masked_fill(blocked_rows, float("-inf"))` [hybrid_agent/sampling.py:75]() |
| **2. Temperature** | Scale logits by $T$, or take argmax if $T = 0$. | `scaled = x / max(temperature, 1e-5)` [hybrid_agent/sampling.py:82]() |
| **3. Top-$k$** | Zero out tokens outside the top $k$ highest scores. | `kth = torch.topk(scaled, top_k, dim=-1).values[..., -1, None]` [hybrid_agent/sampling.py:84]() |
| **4. Softmax** | Convert filtered logits to probabilities. | `probs = torch.softmax(scaled, dim=-1)` [hybrid_agent/sampling.py:86]() |
| **5. Top-$p$ (Nucleus)**| Retain cumulative probability mass up to threshold $p$. | `keep = (cumulative - sorted_probs) <= top_p` [hybrid_agent/sampling.py:91]() |
| **6. Renormalization** | Normalize remaining probabilities and return log-probabilities. | `torch.log(probs.clamp_min(1e-45))` [hybrid_agent/sampling.py:97]() |

**Sources:** `hybrid_agent/sampling.py:66-98`

---

## 4. Row Sampling

The function `sample_rows` [hybrid_agent/sampling.py:100-110]() draws discrete token IDs for specified active rows using multinomial sampling over exponentiated log-probabilities [hybrid_agent/sampling.py:108-109](), consuming the provided PyTorch random number generator in ascending row order [hybrid_agent/sampling.py:107]().

```mermaid
graph TD
    A["log_probs [B, V]"] --> B["sample_rows(...)"]
    B --> C["Sort active rows ascending"]
    C --> D["Extract row log_probs and exponentiate"]
    D --> E["torch.multinomial(probs, 1, generator=rng)"]
    E --> F["Return dict[int, int] mapping row -> token_id"]
```
*Figure 3: Row Sampling Flow.*

**Sources:** `hybrid_agent/sampling.py:100-111`

---

