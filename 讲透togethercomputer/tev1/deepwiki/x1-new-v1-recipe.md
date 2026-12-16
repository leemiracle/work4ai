<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/tev1 · extra page new-v1 Recipe · fetched 2026-12-02 -->

# new-v1 Recipe

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [build_new_v1.py](build_new_v1.py)

</details>



### Purpose and Scope
This section details the implementation of the `new-v1` dataset recipe, executed via `build_new_v1.py`. The script produces the final merged dataset consisting of **37,840 training examples** and **4,568 development examples** by combining the `v1` and `v2.1` datasets [README.md:22-25](), [build_new_v1.py:1-3](). It performs strict deduplication, partition integrity checks, holdout protection validation, and independent tokenizer-based length and alignment verifications.

Sources: `README.md`, `build_new_v1.py`

---

### Implementation and Data Flow (`build_new_v1.py`)

The orchestration begins in `main()`, which defines the command-line argument parser with a default output directory at `data/new-v1` [build_new_v1.py:6-8](). To prevent accidental data corruption, the script enforces an overwrite protection check and exits immediately if the output directory already exists [build_new_v1.py:8]().

For each dataset split (`train` and `dev`), the script loads corresponding JSONL artifacts from both the `v2.1` and `v1` base directories across three sub-folders: `records`, `instruction`, and `sft` [build_new_v1.py:10-13](). It asserts that all three file formats have matching row counts (`len(rows) == len(raw) == len(chats)`) and verifies file integrity using content digests (`v.digest()`) [build_new_v1.py:14-16]().

```mermaid
graph TD
    subgraph "Natural Language Space"
    A["RawSourceFiles"] --> B["ParsedJSONLRows"]
    end
    subgraph "Code Entity Space"
    C["build_new_v1.py:main()"] --> D["build_v2:read()"]
    D --> E["build_v2:digest()"]
    E --> F["build_v2:messages()"]
    F --> G["build_v2:validate_partitions()"]
    end
    B --> C
    G --> H["data/new-v1/manifest.json"]
    G --> I["data/new-v1/validation.json"]
    G --> J["data/new-v1/membership.json"]
```
Sources: `build_new_v1.py`

---

### Deduplication and Conflict Resolution

Deduplication occurs at the prompt level using cryptographic digest keys generated from the conversation history excluding the final assistant response [build_new_v1.py:17-25](). 

As rows are iterated across versions (`v2.1` taking precedence over `v1`), the pipeline enforces the following invariants:
1. **ID Consistency**: If a record ID already exists in `by_id`, its prompt digest key must match, ensuring that identical identifiers do not map to diverging prompts [build_new_v1.py:20-21]().
2. **Conflicting Duplicate Checks**: If a prompt key already exists in `selected`, the script asserts that both the answer and the instruction payload match exactly (`prior[0]['answer'] == row['answer'] and prior[1] == item`) [build_new_v1.py:22-23](). Conflicting duplicates trigger an assertion failure, while exact duplicates are skipped and logged in `membership` tracking [build_new_v1.py:23-24]().
3. **Random Shuffling**: Unique items are collected, and then deterministically shuffled using a fixed seed (`random.Random(42).shuffle(items)`) [build_new_v1.py:26]().

```mermaid
graph TD
    subgraph "Code Entity Space"
    K["build_new_v1.py:main"] --> L["build_v2:digest"]
    L --> M["DuplicateCheck"]
    M -->|NewKey| N["AddToSelected"]
    M -->|ExistingKey| O{"Conflicting Answer?"}
    O -->|Yes| P["RaiseAssertionError"]
    O -->|No| Q["IncrementDuplicatesAndTrackMembership"]
    end
```
Sources: `build_new_v1.py`

---

### Partition Integrity and Protected Set Exclusion

Following deduplication, partition integrity is validated by calling `v.validate_partitions(parts)` [build_new_v1.py:28](). 

To prevent data leakage into training splits, the builder constructs a `protected` set consisting of state hashes from all non-training splits across prior dataset versions (`v1`, `v2`, `v2.1`, `v3`, `v3.1`) [build_new_v1.py:29-32](). An assertion guarantees that zero training states overlap with any protected evaluation or test states:
```python
assert not {b.statehash(r) for r in parts['train']} & protected
```
[build_new_v1.py:33]()

Sources: `build_new_v1.py`

---

### Manifest, Membership, and Independent Token Verification

Once splits are validated, `build_new_v1.py` serializes the output artifacts into the target directory (`data/new-v1/`):
- **Records, Instruction, and SFT JSONLs**: Written via `v.write_jsonl()` [build_new_v1.py:36-37]().
- **Membership Tracking**: Saved as `membership.json`, mapping prompt keys to their source version and ID lineages [build_new_v1.py:40]().
- **Dataset Manifest**: Serialized to `manifest.json`, containing version metadata, seed configuration (`42`), input hashes, deduplication audit stats, and split token summaries [build_new_v1.py:34, 40]().

Finally, the script performs an independent verification pass using the Hugging Face tokenizer specified in `sources.lock.json` [build_new_v1.py:41-43](). It verifies that:
1. Chat templates align properly with generated instruction prompts and expected answers (`item['prompt'] == expected` and `item['completion'] == row['answer'] + tok.eos_token`) [build_new_v1.py:44-47]().
2. Recomputed token lengths match recorded counts and strictly respect the sequence limit (`token_count <= 2048`) [build_new_v1.py:48]().
3. A validation summary report is written to `validation.json` with status `PASS` [build_new_v1.py:49-50]().

Sources: `build_new_v1.py`, `sources.lock.json`

---

