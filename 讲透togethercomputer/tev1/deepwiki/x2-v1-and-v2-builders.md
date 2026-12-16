<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/tev1 · extra page v1 and v2 Builders · fetched 2026-12-02 -->

# v1 and v2 Builders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build_dataset.py](build_dataset.py)
- [build_v2.py](build_v2.py)

</details>



This page documents the implementation and orchestration details of `build_dataset.py` (v1 builder) and `build_v2.py` (v2 builder). These scripts generate pinned, reproducible decision datasets, handling source dataset conversion, option permutations, dataset splits, and synthetic executable policy/routing supervision without requiring paid APIs or live model inferences.

---

## 1. v1 Dataset Builder (`build_dataset.py`)

The v1 builder (`build_dataset.py`) processes public natural language understanding benchmarks (`mnli`, `boolq`, `banking77`, `ag_news`, `sst5`) and internal policy datasets into standardized multiple-choice and decision records.

### Key Functions and Data Flow
- **Environment & Seeding**: Sets deterministic random seeds (`SEED = 20260920`) [build_dataset.py:19]() and isolates Hugging Face caching `[build_dataset.py:17-18]()`.
- **Row Preparation**: `prepare_rows()` standardizes raw Hugging Face dataset items into a common dictionary containing raw inputs, text states, and gold labels `[build_dataset.py:99-121]()`.
- **Balancing**: `balanced_take()` samples records evenly across gold label buckets using deterministic pseudo-random shuffles `[build_dataset.py:78-96]()`.
- **Finalization & Permutation**: `finalize()` accepts candidate options, shuffles categorical options (`kind != "score"`), maps options to letter labels (`LABELS = "ABCDEFGH"`), identifies the gold answer index, and structures metadata provenance `[build_dataset.py:62-75]`.

### Diagram: v1 Record Processing Pipeline
The diagram below bridges the natural language processing space to the underlying code entities in `build_dataset.py`.

```mermaid
graph TD
    RawData["RawHFDatasetRow"] -->|prepare_rows| Prep["PreparedItemDict"]
    Prep -->|public_record| Rec["TaskSpecificRecord"]
    Rec -->|finalize| Fin["StandardizedChoiceRecord"]
    Fin -->|write_jsonl| Out["DatasetJSONL"]

    sub-graph Code_Entities
        Prep -.-> A["prepare_rows(name, dataset, split, source)"]
        Rec -.-> B["public_record(name, item, split, source)"]
        Fin -.-> C["finalize(source, record_id, state, question, options, gold, split, provenance, kind, group)"]
        Out -.-> D["write_jsonl(path, rows)"]
    end
```
*Sources: [build_dataset.py:46-51](), [build_dataset.py:62-76](), [build_dataset.py:99-121](), [build_dataset.py:124-125]()*

Sources: [build_dataset.py:46-166]()

---

## 2. v2 Dataset Builder (`build_v2.py`)

The v2 builder (`build_v2.py`) introduces executable policy and routing supervision. It combines fresh policy verification scenarios, replay data from v1, and domain transfer splits across structured business domains.

### Key Architectural Components
- **Domain Definitions**: `DOMAINS` defines schemas and categorical/numeric attributes across domains like `equipment_returns`, `event_admission`, and `subscription_perks` [build_v2.py:20-29](). `TRAIN_DOMAINS` and `TRANSFER_DOMAINS` separate in-distribution from zero-shot transfer domains `[build_v2.py:30-31]()`.
- **Logic Trees & Evaluation**: `random_tree()` generates random boolean expression trees (`and`, `or`, `not`, `atleast`, `exactly`) `[build_v2.py:61-68]()`. `evaluate()` computes truth values recursively against fact dictionaries `[build_v2.py:39-47]()`.
- **Bitset Mask Compilation**: `compile_mask()` provides an independent bitset compiler over truth tables to verify logical satisfiability without relying on generator labels `[build_v2.py:95-110]()`. `independent_label()` resolves partial assignments against compiled masks `[build_v2.py:111-117]()`.
- **Attribute Generation**: `atoms_for()` binds domain attributes to generated numeric/boolean/categorical constraints [build_v2.py:119-133](), while `check_atom()` executes individual assertions [build_v2.py:135-142]().

### Diagram: v2 Policy Tree Evaluation and Labeling
This diagram bridges the abstract policy logic space to the functions executing rule compilation and labeling in `build_v2.py`.

```mermaid
graph TD
    DomainSpec["DomainSchemaFields"] -->|atoms_for| Attrs["AttributeConstraints"]
    Attrs -->|random_tree| LogicTree["BooleanLogicTree"]
    LogicTree -->|compile_mask| Mask["BitsetMask"]
    Mask -->|independent_label| Label["ResolvedPolicyDecision"]
    Label -->|write_jsonl| SFTOut["V2SFTOutput"]

    sub-graph Code_Entities
        Attrs -.-> E["atoms_for(r, domain, names)"]
        LogicTree -.-> F["random_tree(r, names)"]
        Mask -.-> G["compile_mask(t, names)"]
        Label -.-> H["independent_label(trees, names, partial, routing)"]
        SFTOut -.-> I["v1.write_jsonl(path, rows)"]
    end
```
*Sources: [build_dataset.py:46-51](), [build_v2.py:61-68](), [build_v2.py:95-110](), [build_v2.py:111-117](), [build_v2.py:119-133]()*

Sources: [build_v2.py:20-142]()

---

## 3. Instruction Outputs, Option Permutation, and Splits

Both builders serialize outputs into standardized instruction format JSONL files containing system prompts, user payloads (containing `state`, `question`, and permuted `options`), and assistant outputs.

- **Option Permutation**: Categorical options are shuffled using deterministic PRNG instances keyed by record identifiers (`rng_for()`) [build_dataset.py:37-38](), ensuring that the correct answer key does not correlate with option position (e.g., always being option `A`).
- **Splits**: Records are partitioned into distinct train, validation, and evaluation splits to prevent data leakage across domains and source tasks.

Sources: [build_dataset.py:37-75](), [build_dataset.py:99-121]()

---

