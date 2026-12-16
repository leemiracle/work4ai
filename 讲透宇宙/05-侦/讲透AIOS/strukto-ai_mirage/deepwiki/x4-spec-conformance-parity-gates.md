<!-- source: DeepWiki mcp.deepwiki.com · repo strukto-ai/mirage · extra page Spec & Conformance Parity Gates · fetched 2026-11-16 -->

# Spec & Conformance Parity Gates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conformance/README.md](conformance/README.md)
- [conformance/cases/cat.json](conformance/cases/cat.json)
- [conformance/cases/cmp.json](conformance/cases/cmp.json)
- [conformance/cases/du.json](conformance/cases/du.json)
- [conformance/cases/file.json](conformance/cases/file.json)
- [conformance/cases/find.json](conformance/cases/find.json)
- [conformance/cases/head.json](conformance/cases/head.json)
- [conformance/cases/ls.json](conformance/cases/ls.json)
- [conformance/cases/md5.json](conformance/cases/md5.json)
- [conformance/cases/stat.json](conformance/cases/stat.json)
- [conformance/cases/wc.json](conformance/cases/wc.json)
- [integ/resources/gmail/basic.json](integ/resources/gmail/basic.json)
- [integ/unix/tr/escapes.json](integ/unix/tr/escapes.json)
- [python/mirage/accessor/jaeger.py](python/mirage/accessor/jaeger.py)
- [python/mirage/commands/builtin/github/io.py](python/mirage/commands/builtin/github/io.py)
- [python/mirage/commands/builtin/utils/escapes.py](python/mirage/commands/builtin/utils/escapes.py)
- [python/mirage/core/api/client.py](python/mirage/core/api/client.py)
- [python/mirage/core/api/oauth.py](python/mirage/core/api/oauth.py)
- [python/mirage/core/box/client.py](python/mirage/core/box/client.py)
- [python/mirage/core/box/constants.py](python/mirage/core/box/constants.py)
- [python/mirage/core/dify/client.py](python/mirage/core/dify/client.py)
- [python/mirage/core/discord/client.py](python/mirage/core/discord/client.py)
- [python/mirage/core/dropbox/client.py](python/mirage/core/dropbox/client.py)
- [python/mirage/core/github/client.py](python/mirage/core/github/client.py)
- [python/mirage/runtime/js/base.py](python/mirage/runtime/js/base.py)
- [python/mirage/runtime/language.py](python/mirage/runtime/language.py)
- [python/mirage/runtime/python/monty/osaccess.py](python/mirage/runtime/python/monty/osaccess.py)
- [python/mirage/runtime/python/monty/runtime.py](python/mirage/runtime/python/monty/runtime.py)
- [python/mirage/runtime/vfs.py](python/mirage/runtime/vfs.py)
- [python/mirage/runtime/wasm/vfs.py](python/mirage/runtime/wasm/vfs.py)
- [python/tests/commands/builtin/test_formatting.py](python/tests/commands/builtin/test_formatting.py)
- [python/tests/commands/builtin/utils/test_escapes.py](python/tests/commands/builtin/utils/test_escapes.py)
- [python/tests/conformance/test_conformance.py](python/tests/conformance/test_conformance.py)
- [python/tests/core/api/test_client.py](python/tests/core/api/test_client.py)
- [python/tests/runtime/python/monty/test_osaccess.py](python/tests/runtime/python/monty/test_osaccess.py)
- [python/tests/runtime/python/monty/test_vfs.py](python/tests/runtime/python/monty/test_vfs.py)
- [python/tests/runtime/test_binding.py](python/tests/runtime/test_binding.py)
- [python/tests/runtime/test_conformance.py](python/tests/runtime/test_conformance.py)
- [python/tests/runtime/test_language.py](python/tests/runtime/test_language.py)
- [python/tests/runtime/test_vfs.py](python/tests/runtime/test_vfs.py)
- [python/tests/runtime/wasm/test_vfs.py](python/tests/runtime/wasm/test_vfs.py)
- [scripts/check_layout_parity.py](scripts/check_layout_parity.py)
- [scripts/check_spec_parity.py](scripts/check_spec_parity.py)
- [scripts/gen_specs.py](scripts/gen_specs.py)
- [spec/README.md](spec/README.md)
- [spec/layout_exceptions.json](spec/layout_exceptions.json)
- [spec/parity_exceptions.json](spec/parity_exceptions.json)
- [spec/python/resources.json](spec/python/resources.json)
- [spec/typescript/browser/resources.json](spec/typescript/browser/resources.json)
- [spec/typescript/node/resources.json](spec/typescript/node/resources.json)
- [typescript/packages/core/src/commands/builtin/databricks_volume/io.ts](typescript/packages/core/src/commands/builtin/databricks_volume/io.ts)
- [typescript/packages/core/src/commands/builtin/generic_bind/builders/du.test.ts](typescript/packages/core/src/commands/builtin/generic_bind/builders/du.test.ts)
- [typescript/packages/core/src/commands/builtin/github/index.ts](typescript/packages/core/src/commands/builtin/github/index.ts)
- [typescript/packages/core/src/commands/builtin/gmail/index.ts](typescript/packages/core/src/commands/builtin/gmail/index.ts)
- [typescript/packages/core/src/commands/builtin/s3/io.ts](typescript/packages/core/src/commands/builtin/s3/io.ts)
- [typescript/packages/core/src/commands/builtin/utils/escapes.test.ts](typescript/packages/core/src/commands/builtin/utils/escapes.test.ts)
- [typescript/packages/core/src/commands/builtin/utils/escapes.ts](typescript/packages/core/src/commands/builtin/utils/escapes.ts)
- [typescript/packages/core/src/commands/builtin/utils/utils.test.ts](typescript/packages/core/src/commands/builtin/utils/utils.test.ts)
- [typescript/packages/core/src/context/session_context_fallback.test.ts](typescript/packages/core/src/context/session_context_fallback.test.ts)
- [typescript/packages/core/src/core/api/client.test.ts](typescript/packages/core/src/core/api/client.test.ts)
- [typescript/packages/core/src/core/api/client.ts](typescript/packages/core/src/core/api/client.ts)
- [typescript/packages/core/src/core/api/oauth.ts](typescript/packages/core/src/core/api/oauth.ts)
- [typescript/packages/core/src/core/discord/client.test.ts](typescript/packages/core/src/core/discord/client.test.ts)
- [typescript/packages/core/src/core/google/config.test.ts](typescript/packages/core/src/core/google/config.test.ts)
- [typescript/packages/core/src/core/notion/_oauth.test.ts](typescript/packages/core/src/core/notion/_oauth.test.ts)
- [typescript/packages/core/src/resource/gcal/config.ts](typescript/packages/core/src/resource/gcal/config.ts)
- [typescript/packages/core/src/runtime/binding.test.ts](typescript/packages/core/src/runtime/binding.test.ts)
- [typescript/packages/core/src/runtime/conformance.test.ts](typescript/packages/core/src/runtime/conformance.test.ts)
- [typescript/packages/core/src/runtime/language.ts](typescript/packages/core/src/runtime/language.ts)
- [typescript/packages/core/src/runtime/python/monty/runtime.test.ts](typescript/packages/core/src/runtime/python/monty/runtime.test.ts)
- [typescript/packages/core/src/runtime/python/monty/runtime.ts](typescript/packages/core/src/runtime/python/monty/runtime.ts)
- [typescript/packages/core/src/runtime/python/monty/tree.test.ts](typescript/packages/core/src/runtime/python/monty/tree.test.ts)
- [typescript/packages/core/src/runtime/python/monty/tree.ts](typescript/packages/core/src/runtime/python/monty/tree.ts)
- [typescript/packages/core/src/workspace/dispatcher/lineage.test.ts](typescript/packages/core/src/workspace/dispatcher/lineage.test.ts)
- [typescript/packages/node/src/conformance.test.ts](typescript/packages/node/src/conformance.test.ts)
- [typescript/scripts/gen-specs.ts](typescript/scripts/gen-specs.ts)
- [typescript/scripts/resource_facts.ts](typescript/scripts/resource_facts.ts)

</details>



This page documents the "Spec & Conformance Parity Gates" used in the Mirage codebase to enforce and verify behavioral and surface parity between the Python and TypeScript implementations. The gates serve as crucial quality-control mechanisms that ensure Mirage commands and resources behave consistently across languages and supported backends.

---

## 1. Purpose and Scope

Mirage is a monorepo implementing a virtual filesystem and Unix-like shell interface in both Python and TypeScript. Despite different language ecosystems, Mirage aims for behavioral parity in its commands, resources, and built-in tool implementations.

This parity gate involves:

- Generated **command and resource manifests** that define the command surface exposed by Mirage on both sides.
- Exception lists (`parity_exceptions.json`, `layout_exceptions.json`) to handle deliberate divergences in coverage or implementation.
- Scripts for generating specs (`gen_specs`), checking spec parity (`check_spec_parity`), and normalizing renames (`check_normalize_renames`).
- The **conformance corpus**, a comprehensive case suite running against Mirage builtins, comparing their output to that of real GNU commands.
- Automated validation that these behaviors and command surfaces remain aligned on every CI run.

These gates form a leaf level in the integration battery ensuring Mirage's cross-language correctness and consistency.

---

## 2. Spec/ Generated Command and Resource Manifests

The **spec/** directory holds generated JSON manifests describing:

- The full registry of commands exposed by Mirage builtins, per resource and globally.
- Declared resource capabilities and their properties backed by JSON metadata.

### Key Files

- The command/resource manifest files (JSON) exported from the Mirage registries, listing commands, parameters, aliases, and resource capabilities.

### Usage

- These manifests are generated by a TypeScript script (`typescript/scripts/gen-specs.ts`) which reads the Mirage command registration structures and outputs JSON describing each command's signature and the resources' capabilities.
- The manifests are then consumed by parity checks comparing Python-generated manifests with TypeScript's to detect surface drift.
- They provide a single source of truth documenting Mirage's command surface for tooling and gate enforcement.

---

## 3. Parity Exceptions and Layout Exceptions

Mirage maintains JSON exception lists governing known and intentional coverage asymmetries:

### parity_exceptions.json

- Lists exceptions related to command input/output differences between Python and TS.
- For example, it records resource-specific differences in commands like `grep` for GitHub or aliases where command names differ (`hf_buckets` vs. `hf`).
- Tracks configuration field differences like callback functions (`refreshFn`) that exist only on one side.
- Declares language-only resources like the browser-only `opfs` or Python-only agent frameworks.
- Serves as a reference to avoid false positives in parity gates.

### layout_exceptions.json

- Declares directory and module exceptions for the spec parity layout check.
- Excuses whole subtrees or individual modules without counterparts on the other language side, e.g., Python-only runtime WASI hosts or TypeScript-only Pyodide worker transport.
- Allows for pruning of the parity baseline as parity improves, preventing noisy drift alerts for known unresolved differences.
  
These exception files form the basis for scripted parity filters.

---

## 4. Scripts Enforcing Spec Parity

Three major scripts orchestrate spec parity enforcement:

### 4.1 gen_specs

- A TypeScript script (`typescript/scripts/gen-specs.ts`) responsible for extracting Mirage command and resource metadata at build/test time.
- Reads command registration APIs and resource definitions in TS to produce a JSON spec manifest.
- Ensures the spec data is up to date before running parity checks or publishing.

### 4.2 check_spec_parity

- A Python script (`scripts/check_spec_parity.py`) that compares the Python-generated command and resource manifests against the generated TS specs.
- Verifies exact match of command signatures, option names, parameter types, resources, and capabilities.
- Uses the exceptions JSONs to ignore deliberate divergences.
- Fails CI if new drift is detected or if baseline parity drops.

### 4.3 check_normalize_renames

- A maintenance utility (`scripts/check_normalize_renames.py`) that helps normalize command renaming or aliasing for parity tracking.
- Assists in repositioning renamed commands for consistent spec presentation.
- Ensures the history of renames does not confuse parity gates.

These scripts form a tightly coupled toolchain that keeps both language bindings aligned on the Mirage command surface.

---

## 5. The Conformance Case Corpus

The **conformance/** folder contains the corpus of test cases that verify Mirage commands behave identically to their GNU counterparts, enforcing **runtime conformance** across languages.

### 5.1 Structure

- The corpus is declarative JSON describing detailed shell commands, exact byte output for stdout/stderr, and exit codes.
- Includes data seeds for input files (`seeds.json`).
- Cases are grouped by command, e.g., `ls.json`, `wc.json`, `stat.json`.
- Each case declares which backends (e.g., `ram`, `disk`, `redis`) it applies to on both Python and TS (`matrix` key).
- The cases cover edge cases, tricky formatting, error conditions, and binary edge cases.

### 5.2 Dual Runners

Two runners execute this corpus:

- **Python runner**: `python/tests/conformance/test_conformance.py`
  - Dynamically loads cases, builds Mirage workspaces with given backends, seeds data, executes commands, and compares actual output to expected.
- **TypeScript runner**: `typescript/packages/node/src/conformance.test.ts`
  - Performs similar steps in TS environment ensuring consistent command behavior.

Both runners skip or mark tests if backend is unsupported or if divergence is intentional.

### 5.3 Parity Runner

- Additionally, `integ/runners/parity.py` runs the shared integration batteries on both languages and diffs their outputs case-by-case.
- This enforces **behavioral parity**: ensuring both Mirage implementations fail or pass identically on every case.
- Detects if both languages have the same regressions or improvements.

### 5.4 Policies and Usage

- The corpus is not a complete output validation or performance test, but an acceptance test to pin exact behavior bytes.
- Any new backend or command explicitly added to the matrices must pass on all listed languages.
- Divergences (allowed differences) must be documented explicitly in the `divergence` key.
- The conformance tests run on every CI to prevent regressions.

---

## 6. Data Flow and Key Interactions

```mermaid
flowchart TD
  NL["Natural Language Spec & Manifest JSONs"] -->|Spec Generation| GEN[gen_specs.js (TS Script)]
  GEN -->|TS Command & Resource JSONs| TS_SPEC["TypeScript Spec Files"]

  PY_SPEC["Python Spec Generator"] -->|Python Spec JSONs| PY_JSON

  TS_SPEC -->|Input| CHECK_PARITY[check_spec_parity.py]
  PY_JSON -->|Input| CHECK_PARITY
  parity_exceptions.json --> CHECK_PARITY
  layout_exceptions.json --> CHECK_PARITY
  CHECK_PARITY -->|Pass/Fail| CI["CI Pipeline"]

  conformance_cases["conformance/cases/*.json"] -->|Test Cases| PY_CONF_RUNNER[Python Conformance Runner]
  conformance_cases -->|Test Cases| TS_CONF_RUNNER[TypeScript Conformance Runner]

  PY_CONF_RUNNER -->|Results| INTEG_PARITY_RUNNER[integ/runners/parity.py]
  TS_CONF_RUNNER -->|Results| INTEG_PARITY_RUNNER

  INTEG_PARITY_RUNNER -->|Parity Diff Report| CI

  subgraph Source
    gen_specs
    check_spec_parity
    check_normalize_renames
  end
  subgraph Runners
    PY_CONF_RUNNER
    TS_CONF_RUNNER
    INTEG_PARITY_RUNNER
  end
```

**Explanation:**

- `gen_specs` generates command and resource manifests from TS source code.
- Python independently generates its specs.
- `check_spec_parity.py` compares the two specs using exception files to prune expected differences.
- The conformance case definitions are ingested by both Python and TS conformance runners, executing commands and verifying output.
- The `integ/runners/parity.py` compares test run outputs for parity across languages.
- Passing parity tests and spec matches gate merges in CI.

---

## 7. Important Code Entities

| Code Entity | Role | Location |
|-------------|------|----------|
| `gen_specs.ts` | Generates TS command/resource spec manifests | `typescript/scripts/gen-specs.ts` |
| `check_spec_parity.py` | Compares Python vs TS specs for parity | `scripts/check_spec_parity.py` |
| `check_normalize_renames.py` | Normalizes spec command renames for comparison | `scripts/check_normalize_renames.py` |
| `parity_exceptions.json` | Exceptions list for expected parity gaps | `spec/parity_exceptions.json` |
| `layout_exceptions.json` | Exceptions for directory/module layout differences | `spec/layout_exceptions.json` |
| `Python Conformance Runner` | Loads cases, builds workspaces, runs commands, asserts expectations | `python/tests/conformance/test_conformance.py` |
| `TS Conformance Runner` | Same as above, for TypeScript | `typescript/packages/node/src/conformance.test.ts` |
| `Parity Runner` | Runs full integration batteries on both languages and diffs results | `integ/runners/parity.py` |
| `Workspace` | Central Mirage workspace abstraction for mounting resources and running commands | Python: `mirage.Workspace`<br>TS: `Workspace` class in core |

---

## 8. Resource Capability Parity

Mirage defines resource capability metadata for all mounting backends for Python, TypeScript, and browser, detailed in JSON resource facts files:

- `spec/python/resources.json`
- `spec/typescript/node/resources.json`
- `spec/typescript/browser/resources.json`

These files declare features like:

- `caches_reads`: whether read caching is supported.
- `index_ttl`: index cache expiry time in seconds.
- `sizes_always_known`: whether file sizes are always readily available.
- `statfs`: whether statfs system call is supported.
- `storage_id`: whether a storage ID exists.
- `supports_snapshot`: support for snapshots.

Exceptions in these files reflect nuanced support differences between languages and platforms, feeding into parity checks.

Tables below summarize capability parity coverage:

| Capability | Python Backends | TS Node Backends | TS Browser Backends |
|------------|-----------------|------------------|---------------------|
| Caches Reads supported | Listed per resource in `spec/python/resources.json` | Parallels in `spec/typescript/node/resources.json` | Subset in `spec/typescript/browser/resources.json` |
| Snapshot support noted | Yes/no per backend | Matches Python mostly | Limited (browser sandbox limitations) |

This alignment is programmatically verified during parity checks to ensure consistency.

---

## 9. Conformance Case File Format (Excerpt)

Cases are structured JSON objects like this example from `conformance/cases/wc.json`:

```json
{
  "command": "wc",
  "cases": [
    {
      "id": "wc_default",
      "cmd": "wc /data/a.txt",
      "matrix": {
        "python": ["ram", "disk", "redis"],
        "typescript": ["ram", "disk", "redis"]
      },
      "expect": {
        "exit": 0,
        "stdout_text": " 5  5 24 /data/a.txt\n",
        "stderr_text": ""
      }
    }
  ]
}
```

- `cmd`: the shell command to run inside Mirage.
- `matrix`: backends to run this on, per language.
- `expect`: success code, stdout, stderr exact bytes.
- Optional: input seeding with `seeds.json` for file contents.

---

## 10. Implementation Notes on Python Conformance Runner

In `python/tests/conformance/test_conformance.py`:

- Loads seeds and cases into in-memory dictionaries.
- Validates matrix symmetry between Python and TS.
- Creates Mirage `Workspace` mounts for each backend (`RAMResource`, `DiskResource`, `RedisResource`).
- Runs commands using `ws.execute()`, captures stdout/stderr, compares to expected bytes.
- Skips Redis tests if `REDIS_URL` is not set.
- Asserts strict equality of outputs and exit codes.

This test harness tightly couples spec expectations and workspace mount behaviors to confirm parity.

---

## 11. Implementation Notes on TypeScript Conformance Runner

In `typescript/packages/node/src/conformance.test.ts`:

- Defines test rows for various command capabilities.
- Uses Mirage bindings to instantiate workspaces on specified backends.
- Executes commands with specified input.
- Compares output with the spec expectations.
- Runs with Vitest and embeds test skips for known broken features.

This runner matches Python's conformance tests, enforcing the same byte-accurate behavioral checks across the TS Mirage.

---

# Summary

The **Spec & Conformance Parity Gates** form an integration layer enforcing:

- Command and resource surface parity via generated manifests and exception lists.
- Behavioral conformance to GNU command standards via JSON command case corpus.
- Dual language runners for Python and TypeScript executing the corpus and comparing outputs.
- Automated CI checks rejecting any unexpected regressions or unexcused divergence.

These mechanisms ensure the Mirage monorepo remains tightly synchronized in features and correctness across its two primary language implementations, enabling consistent UX and developer confidence.

---

### Sources

- `spec/layout_exceptions.json` (lines 1-83)
- `spec/parity_exceptions.json` (lines 1-97)
- `spec/typescript/node/resources.json` (lines 1-256)
- `spec/python/resources.json` (lines 1-257)
- `spec/typescript/browser/resources.json` (lines 1-140)
- `scripts/check_spec_parity.py` (referenced concept)
- `scripts/gen_specs.ts` (referenced concept)
- `python/tests/conformance/test_conformance.py` (lines 1-173)
- `typescript/packages/node/src/conformance.test.ts` (lines 1-171)
- `conformance/README.md` (lines 1-112)
- `python/mirage/core/api/client.py` (partial for client call retries)
- `typescript/packages/core/src/core/api/client.ts` (partial for client calls)

---

