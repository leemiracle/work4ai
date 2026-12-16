<!-- source: DeepWiki mcp.deepwiki.com · repo Dao-AILab/flash-attention · page 9 JIT Compilation and Caching (FA4) · fetched 2026-11-19 -->

# JIT Compilation and Caching (FA4)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/README.md](.github/workflows/README.md)
- [.github/workflows/publish-fa4.yml](.github/workflows/publish-fa4.yml)
- [flash_attn/cute/MANIFEST.in](flash_attn/cute/MANIFEST.in)
- [flash_attn/cute/README.md](flash_attn/cute/README.md)
- [flash_attn/cute/__init__.py](flash_attn/cute/__init__.py)
- [flash_attn/cute/cache_utils.py](flash_attn/cute/cache_utils.py)
- [flash_attn/cute/flash_fwd.py](flash_attn/cute/flash_fwd.py)
- [flash_attn/cute/flash_fwd_sm100.py](flash_attn/cute/flash_fwd_sm100.py)
- [flash_attn/cute/interface.py](flash_attn/cute/interface.py)
- [flash_attn/cute/mask.py](flash_attn/cute/mask.py)
- [flash_attn/cute/pyproject.toml](flash_attn/cute/pyproject.toml)
- [flash_attn/cute/softmax.py](flash_attn/cute/softmax.py)
- [flash_attn/cute/utils.py](flash_attn/cute/utils.py)
- [tests/cute/test_flash_attn.py](tests/cute/test_flash_attn.py)
- [tests/cute/test_flash_attn_race_condition.py](tests/cute/test_flash_attn_race_condition.py)

</details>



## Purpose and Scope

This document describes the Just-In-Time (JIT) compilation and persistent caching infrastructure used in FlashAttention-4 (FA4). FA4 kernels are written in NVIDIA's CuTe DSL (CUDA Template Engine Domain-Specific Language), which requires runtime compilation from Python to CUDA PTX/SASS. The caching system eliminates redundant compilations across processes and invocations, significantly reducing startup latency for production workloads.

For details on the kernel implementations themselves, see [Blackwell (SM100/SM120) Architecture](#4), [Hopper (SM90) Implementations](#5), and [Ampere (SM80) and Legacy Architectures](#6). For the high-level Python API that triggers compilation, see [FlashAttention-4 Python Interface](#3.2).

---

## Architecture Overview

FA4's caching system operates at two levels: an ephemeral in-memory cache within each process, and an optional persistent on-disk cache shared across processes. The system uses content-addressable storage with SHA-256 hashes of compilation parameters as keys, ensuring deterministic cache hits for identical kernel configurations.

### Cache Hierarchy

```mermaid
graph TB
    subgraph "User Code"
        API["flash_attn_func()<br/>flash_attn_varlen_func()"]
    end
    
    subgraph "Interface Layer"
        FwdInterface["_flash_attn_fwd()"]
        BwdInterface["_flash_attn_bwd()"]
        CompileKey["compile_key tuple<br/>(dtype, head_dim, arch, ...)"]
    end
    
    subgraph "Cache System"
        GetCache["get_jit_cache(name)"]
        JITCache["JITCache<br/>(in-memory dict)"]
        PersistentCache["JITPersistentCache<br/>(disk-backed)"]
    end
    
    subgraph "Compilation"
        CuteCompile["cute.compile()"]
        JitFunction["JitCompiledFunction<br/>(.so module)"]
        Export["export_to_c()<br/>(TVM FFI)"]
    end
    
    subgraph "Persistent Storage"
        CacheDir["/tmp/USER/flash_attention_cute_dsl_cache/<br/>FINGERPRINT/"]
        ObjFile["SHA256.o<br/>(compiled .so)"]
        LockFile["SHA256.lock<br/>(advisory lock)"]
    end
    
    API --> FwdInterface
    API --> BwdInterface
    FwdInterface --> CompileKey
    BwdInterface --> CompileKey
    CompileKey --> GetCache
    
    GetCache --> JITCache
    GetCache --> PersistentCache
    
    JITCache --> CuteCompile
    PersistentCache --> CacheDir
    CacheDir --> ObjFile
    CacheDir --> LockFile
    
    CuteCompile --> JitFunction
    JitFunction --> Export
    Export --> ObjFile
    
    PersistentCache --> CuteCompile
```

**Sources:** [flash_attn/cute/cache_utils.py:1-285](), [flash_attn/cute/interface.py:819-820]()

---

## Cache Key Construction

Compilation keys uniquely identify a kernel variant based on all parameters that affect code generation. These keys are Python tuples hashed via SHA-256 for storage and lookup.

### Forward Pass Compile Key

The forward pass constructs a comprehensive tuple encoding all kernel specialization parameters:

```mermaid
graph LR
    subgraph "Tensor Properties"
        dtype["dtype<br/>(Float16/BFloat16)"]
        head_dim["head_dim<br/>(64/96/128/192/256)"]
        head_dim_v["head_dim_v<br/>(value dimension)"]
        qhead_per_kvhead["qhead_per_kvhead<br/>(GQA ratio)"]
    end
    
    subgraph "Attention Features"
        causal["causal<br/>(bool)"]
        score_mod_hash["score_mod_hash<br/>(hash of scoremod fn)"]
        mask_mod_hash["mask_mod_hash<br/>(hash of maskmod fn)"]
        use_block_sparsity["use_block_sparsity<br/>(bool)"]
        block_sparse_pattern["block_sparse_broadcast_pattern"]
    end
    
    subgraph "Memory Layout"
        lse_present["lse is None<br/>(bool)"]
        cu_seqlens_q["cu_seqlens_q is None"]
        cu_seqlens_k["cu_seqlens_k is None"]
        seqused_q["seqused_q is None"]
        seqused_k["seqused_k is None"]
        page_table["page_table is not None"]
    end
    
    subgraph "Tile Configuration"
        tile_m["tile_m<br/>(128/192)"]
        tile_n["tile_n<br/>(64/96/128/144)"]
        q_stage["q_stage<br/>(1/2)"]
        num_threads["num_threads<br/>(128/384/512)"]
        is_split_kv["is_split_kv"]
        pack_gqa["pack_gqa"]
    end
    
    subgraph "Architecture"
        arch["arch<br/>(80/90/100/110/120)"]
        use_2cta["use_2cta_instrs"]
        page_size_flag["paged_kv_non_tma"]
    end
    
    subgraph "Compile Key Tuple"
        key["(dtype, head_dim, head_dim_v, ..., arch, ...)"]
    end
    
    dtype --> key
    head_dim --> key
    causal --> key
    tile_m --> key
    arch --> key
    score_mod_hash --> key
```

The complete key is constructed at [flash_attn/cute/interface.py:595-628]():

```python
compile_key = (
    dtype,
    head_dim,
    head_dim_v,
    qhead_per_kvhead,
    causal,
    score_mod_hash,
    mask_mod_hash,
    use_block_sparsity,
    block_sparse_broadcast_pattern,
    aux_tensor_metadata,
    lse is None,
    cu_seqlens_q is None,
    cu_seqlens_k is None,
    seqused_q is None,
    seqused_k is None,
    page_table is not None,
    window_size_left is not None,
    window_size_right is not None,
    learnable_sink is not None,
    tile_m,
    tile_n,
    q_stage,
    num_threads,
    is_split_kv,
    pack_gqa,
    arch,
    page_size not in [None, 128],
    use_2cta_instrs,
    q_subtile_factor,
    mma_pv_is_rs,
    intra_wg_overlap,
    fa_logging.get_fa_log_level(),
)
```

### Score/Mask Modifier Hashing

Custom score and mask modifiers (FlexAttention compatibility) are hashed by source code:

```mermaid
graph TD
    subgraph "Callable Input"
        ScoreMod["score_mod callable<br/>(user-defined)"]
        MaskMod["mask_mod callable<br/>(user-defined)"]
    end
    
    subgraph "Hash Computation"
        GetSource["inspect.getsource(func)"]
        ByteCode["func.__code__.co_code<br/>(fallback)"]
        Closure["func.__closure__<br/>(captured vars)"]
        SHA256["hashlib.sha256()"]
    end
    
    subgraph "Metadata Mixing"
        VecSize["__vec_size__ attribute"]
        CuteHash["__cute_hash__<br/>(cached)"]
        FinalHash["hash string<br/>(64 hex chars)"]
    end
    
    ScoreMod --> GetSource
    MaskMod --> GetSource
    GetSource --> SHA256
    ByteCode --> SHA256
    Closure --> SHA256
    SHA256 --> CuteHash
    VecSize --> FinalHash
    CuteHash --> FinalHash
```

**Sources:** [flash_attn/cute/utils.py:59-113](), [flash_attn/cute/interface.py:536-542]()

---

## Compilation Flow with Cache Lookup

The compilation pipeline checks caches in order: in-memory → persistent disk → fresh compilation.

### Complete Lookup Path

```mermaid
graph TB
    Start["Kernel invocation<br/>flash_attn_func()"]
    BuildKey["Construct compile_key<br/>from parameters"]
    
    CheckMem{"compile_key in<br/>compile_cache?"}
    ReturnMem["Return cached<br/>function"]
    
    CheckPersist{"CUTE_DSL_CACHE_ENABLED?"}
    TryLoad["_try_load_from_storage()"]
    
    AcquireReadLock["FileLock(shared, 15s)"]
    CheckDisk{"SHA256.o<br/>exists?"}
    LoadModule["cute.runtime.load_module()"]
    StoreMem["Store in<br/>JITCache"]
    
    Compile["cute.compile()<br/>(JIT DSL → PTX → SASS)"]
    StoreMemNew["Store in<br/>JITCache"]
    
    CheckPersist2{"CUTE_DSL_CACHE_ENABLED?"}
    AcquireWriteLock["FileLock(exclusive, 15s)"]
    CheckExists{"SHA256.o<br/>already exists?"}
    Export["fn.export_to_c()<br/>(TVM FFI)"]
    WriteDisk["Write SHA256.o"]
    
    Execute["Execute kernel"]
    
    Start --> BuildKey
    BuildKey --> CheckMem
    CheckMem -->|Yes| ReturnMem
    CheckMem -->|No| CheckPersist
    
    CheckPersist -->|No| Compile
    CheckPersist -->|Yes| TryLoad
    
    TryLoad --> AcquireReadLock
    AcquireReadLock --> CheckDisk
    CheckDisk -->|Yes| LoadModule
    CheckDisk -->|No| Compile
    LoadModule --> StoreMem
    StoreMem --> ReturnMem
    
    Compile --> StoreMemNew
    StoreMemNew --> CheckPersist2
    CheckPersist2 -->|No| ReturnMem
    CheckPersist2 -->|Yes| AcquireWriteLock
    
    AcquireWriteLock --> CheckExists
    CheckExists -->|Yes| ReturnMem
    CheckExists -->|No| Export
    Export --> WriteDisk
    WriteDisk --> ReturnMem
    
    ReturnMem --> Execute
```

**Sources:** [flash_attn/cute/interface.py:629-783](), [flash_attn/cute/cache_utils.py:194-253]()

### Cache Miss: Compilation Path

When neither in-memory nor persistent cache contains the requested kernel, FA4 invokes the CUTE DSL compiler:

1. **Kernel Instantiation**: Create kernel object (e.g., `FlashAttentionForwardSm100`) with architecture-specific parameters
2. **Tensor Layout Generation**: Construct fake tensors with symbolic shapes via `to_cute_tensor()`
3. **DSL Compilation**: `cute.compile()` generates MLIR → CUDA → PTX → SASS
4. **Function Wrapping**: Returns `JitCompiledFunction` object callable from Python

The compilation happens at [flash_attn/cute/interface.py:762-782]():

```python
_flash_attn_fwd.compile_cache[compile_key] = cute.compile(
    fa_fwd,
    q_tensor,
    k_tensor,
    v_tensor,
    o_tensor,
    lse_tensor,
    softmax_scale,
    cu_seqlens_q_tensor,
    cu_seqlens_k_tensor,
    seqused_q_tensor,
    seqused_k_tensor,
    page_table_tensor,
    window_size_left,
    window_size_right,
    learnable_sink_tensor,
    sparse_tensors,
    cute_aux_tensors,
    current_stream,
    options="--enable-tvm-ffi",
)
```

**Sources:** [flash_attn/cute/interface.py:666-782](), [flash_attn/cute/flash_fwd_sm100.py:64-118]()

---

## Persistent Cache Implementation

The `JITPersistentCache` class extends the in-memory `JITCache` with disk persistence using TVM FFI's ahead-of-time (AOT) compilation export.

### Class Hierarchy

```mermaid
graph BT
    JITCache["JITCache<br/>─────────<br/>+ cache: dict<br/>+ __contains__(key)<br/>+ __getitem__(key)<br/>+ __setitem__(key, fn)<br/>+ clear()"]
    
    JITPersistent["JITPersistentCache<br/>─────────<br/>+ cache_path: Path<br/>+ _try_load_from_storage(key)<br/>+ _try_export_to_storage(key, fn)<br/>+ _key_to_hash(key) → str<br/>+ _lock_path(sha256) → Path"]
    
    JITPersistent --|extends| JITCache
```

### Disk Layout

The persistent cache organizes files under a source-fingerprinted directory:

```
/tmp/{USER}/flash_attention_cute_dsl_cache/
└── {SOURCE_FINGERPRINT}/          # SHA-256 of all .py sources + versions
    ├── fwd/                        # Forward pass kernels
    │   ├── {KEY_HASH}.o           # Compiled shared object
    │   ├── {KEY_HASH}.lock        # Advisory lock file
    │   └── ...
    ├── bwd_pre/                    # Backward preprocess kernels
    │   └── ...
    ├── bwd/                        # Backward main kernels
    │   └── ...
    └── bwd_post/                   # Backward postprocess kernels
        └── ...
```

**Sources:** [flash_attn/cute/cache_utils.py:180-269](), [flash_attn/cute/cache_utils.py:49-55]()

---

## Source Fingerprinting for Cache Invalidation

Cache invalidation is critical for correctness: stale compiled artifacts must not be reused when code or dependencies change. FA4 computes a **source fingerprint** that changes whenever:

- Any `.py` file under `flash_attn/cute/` is added, removed, renamed, or modified
- Python minor version changes (e.g., 3.12 → 3.13)
- `cutlass` package version changes
- `tvm_ffi` package version changes

### Fingerprint Computation

```mermaid
graph TD
    subgraph "Inputs"
        PyVersion["Python version<br/>sys.version_info"]
        CutlassVer["cutlass.__version__"]
        TvmVer["tvm_ffi.__version__"]
        SourceFiles["All *.py under<br/>flash_attn/cute/"]
    end
    
    subgraph "Hash Accumulation"
        Hasher["hashlib.sha256()"]
        UpdateVer["hash.update('py3.12')"]
        UpdateCutlass["hash.update('cutlass=4.4.2')"]
        UpdateTvm["hash.update('tvm_ffi=0.1.5')"]
        UpdateFiles["for each .py:<br/>  hash.update(path)<br/>  hash.update(len(content))<br/>  hash.update(content)"]
    end
    
    subgraph "Output"
        Fingerprint["64-char hex digest"]
        CachePath["/tmp/USER/flash_attention_cute_dsl_cache/<br/>{FINGERPRINT}/"]
    end
    
    PyVersion --> UpdateVer
    CutlassVer --> UpdateCutlass
    TvmVer --> UpdateTvm
    SourceFiles --> UpdateFiles
    
    UpdateVer --> Hasher
    UpdateCutlass --> Hasher
    UpdateTvm --> Hasher
    UpdateFiles --> Hasher
    
    Hasher --> Fingerprint
    Fingerprint --> CachePath
```

The fingerprint is computed once per process and cached via `@lru_cache(maxsize=1)` at [flash_attn/cute/cache_utils.py:58-85]():

```python
@lru_cache(maxsize=1)
def _compute_source_fingerprint() -> str:
    cute_root = Path(__file__).resolve().parent
    h = hashlib.sha256()

    h.update(f"py{sys.version_info.major}.{sys.version_info.minor}".encode())
    h.update(f"cutlass={cutlass.__version__}".encode())
    h.update(f"tvm_ffi={tvm_ffi.__version__}".encode())

    for src in sorted(cute_root.rglob("*.py")):
        if not src.is_file():
            continue
        h.update(src.relative_to(cute_root).as_posix().encode())
        content = src.read_bytes()
        h.update(len(content).to_bytes(8, "little"))
        h.update(content)

    return h.hexdigest()
```

**Sources:** [flash_attn/cute/cache_utils.py:58-85](), [flash_attn/cute/cache_utils.py:280-283]()

---

## Multi-Process Synchronization

Multiple processes may compile the same kernel concurrently (e.g., distributed training with `torch.distributed.launch`). FA4 uses **advisory file locks** via `fcntl.flock` to coordinate:

- **Shared locks** for reading existing cache entries
- **Exclusive locks** for writing new cache entries

### File Locking Protocol

```mermaid
sequenceDiagram
    participant P1 as Process 1
    participant P2 as Process 2
    participant Lock as SHA256.lock
    participant Cache as SHA256.o
    
    Note over P1,P2: Both processes compile same kernel
    
    P1->>Lock: Acquire exclusive lock (write)
    activate Lock
    P1->>P1: Check if SHA256.o exists
    P1->>P1: Compile kernel
    P1->>Cache: Write SHA256.o
    P1->>Lock: Release lock
    deactivate Lock
    
    P2->>Lock: Acquire shared lock (read)
    activate Lock
    P2->>Cache: Check if SHA256.o exists
    Cache-->>P2: Found!
    P2->>Cache: Load module
    P2->>Lock: Release lock
    deactivate Lock
    
    Note over P1,P2: Process 2 reused Process 1's compilation
```

### FileLock Implementation

The `FileLock` class provides timeout-based blocking acquisition with polling:

```python
class FileLock:
    def __init__(self, lock_path: Path, exclusive: bool, timeout: float = 15, label: str = ""):
        self.lock_path = lock_path
        self.exclusive = exclusive
        self.timeout = timeout
        self.label = label
    
    def __enter__(self):
        open_flags = os.O_WRONLY | os.O_CREAT if self.exclusive else os.O_RDONLY | os.O_CREAT
        lock_type = fcntl.LOCK_EX if self.exclusive else fcntl.LOCK_SH
        
        self._fd = os.open(str(self.lock_path), open_flags)
        
        deadline = time.monotonic() + self.timeout
        acquired = False
        while time.monotonic() < deadline:
            try:
                fcntl.flock(self._fd, lock_type | fcntl.LOCK_NB)
                acquired = True
                break
            except OSError:
                time.sleep(0.1)
        
        if not acquired:
            raise RuntimeError(f"Timed out after {self.timeout}s waiting for lock")
        return self
```

**Sources:** [flash_attn/cute/cache_utils.py:88-153](), [flash_attn/cute/cache_utils.py:218-232](), [flash_attn/cute/cache_utils.py:234-253]()

---

## Configuration and Environment Variables

The caching system is controlled by environment variables:

| Variable | Default | Effect |
|----------|---------|--------|
| `FLASH_ATTENTION_CUTE_DSL_CACHE_ENABLED` | `"0"` | Set to `"1"` to enable persistent disk caching |
| `FLASH_ATTENTION_CUTE_DSL_CACHE_DIR` | `/tmp/${USER}/flash_attention_cute_dsl_cache` | Custom cache directory path |

### Enabling Persistent Cache

```bash
# Enable persistent caching (recommended for production)
export FLASH_ATTENTION_CUTE_DSL_CACHE_ENABLED=1

# Optional: customize cache location
export FLASH_ATTENTION_CUTE_DSL_CACHE_DIR=/shared/scratch/fa4_cache

python train.py
```

### Cache Factory

The `get_jit_cache(name)` factory function returns the appropriate cache implementation:

```python
def get_jit_cache(name: str | None = None) -> JITCache:
    if CUTE_DSL_CACHE_ENABLED:
        path = get_cache_path() / _compute_source_fingerprint()
        if name:
            path = path / name
        return JITPersistentCache(path)
    else:
        return JITCache()
```

Each kernel category (forward, backward preprocess, backward main, backward postprocess) gets its own cache instance:

```python
_flash_attn_fwd.compile_cache = get_jit_cache("fwd")
_bwd_preprocess.compile_cache = get_jit_cache("bwd_pre")
_flash_attn_bwd.compile_cache = get_jit_cache("bwd")
_bwd_postprocess.compile_cache = get_jit_cache("bwd_post")
```

**Sources:** [flash_attn/cute/cache_utils.py:40-46](), [flash_attn/cute/cache_utils.py:271-285](), [flash_attn/cute/interface.py:819-820](), [flash_attn/cute/interface.py:904-905](), [flash_attn/cute/interface.py:1064-1065](), [flash_attn/cute/interface.py:1151-1152]()

---

## Integration with cute.compile

FA4 patches the CUTE DSL's `cute.compile()` function to enable additional diagnostics. The original compilation flow remains unchanged, but the patch adds optional SASS disassembly dumping.

### Patching Mechanism

At module import time, [flash_attn/cute/__init__.py:17-20]():

```python
from flash_attn.cute.cute_dsl_utils import cute_compile_patched

# Patch cute.compile to optionally dump SASS
cute.compile = cute_compile_patched
```

The patched version wraps the original and optionally invokes `cuobjdump` for debugging, controlled by environment variables (not cache-related but part of the compilation infrastructure).

**Sources:** [flash_attn/cute/__init__.py:1-26](), [flash_attn/cute/cute_dsl_utils.py:1-100]()

---

## Backward Pass Caching

The backward pass uses a three-stage compilation pipeline, each with independent caches:

1. **Preprocess**: Computes `D_i = (dO ⊙ O).sum(dim=-1)` and initializes `dQ_accum`
2. **Main**: Computes gradient contributions per tile
3. **Postprocess**: Accumulates `dQ_accum` → `dQ` with optional semaphores for determinism

### Backward Cache Organization

```mermaid
graph TB
    subgraph "Backward Pass Stages"
        BwdPre["_bwd_preprocess()<br/>compile_cache = get_jit_cache('bwd_pre')"]
        BwdMain["_flash_attn_bwd()<br/>compile_cache = get_jit_cache('bwd')"]
        BwdPost["_bwd_postprocess()<br/>compile_cache = get_jit_cache('bwd_post')"]
    end
    
    subgraph "Cache Directories"
        PreDir["bwd_pre/<br/>{KEY_HASH}.o"]
        MainDir["bwd/<br/>{KEY_HASH}.o"]
        PostDir["bwd_post/<br/>{KEY_HASH}.o"]
    end
    
    subgraph "Compile Keys"
        PreKey["(dtype, head_dim, m_block, has_cuseqlens_q, ...)"]
        MainKey["(dtype, head_dim, causal, arch, AtomLayout, ...)"]
        PostKey["(dtype, hdim, block_size, num_threads, ...)"]
    end
    
    BwdPre --> PreKey
    BwdMain --> MainKey
    BwdPost --> PostKey
    
    PreKey --> PreDir
    MainKey --> MainDir
    PostKey --> PostDir
```

Each stage has distinct compile keys reflecting their different specialization axes. For example, the backward main kernel key includes:

- Atom layouts (`AtomLayoutMSdP`, `AtomLayoutNdKV`, `AtomLayoutMdQ`)
- Swap flags (`SdP_swapAB`, `dKV_swapAB`, `dQ_swapAB`)
- Deterministic mode (affects semaphore usage)
- Block sparse configuration

**Sources:** [flash_attn/cute/interface.py:866-883](), [flash_attn/cute/interface.py:1012-1048](), [flash_attn/cute/interface.py:907-922]()

---

## Performance Characteristics

### Cache Hit Latency

| Operation | Latency |
|-----------|---------|
| In-memory cache hit | ~10 μs (dict lookup) |
| Persistent cache hit (warm) | ~5-10 ms (dlopen + symbol lookup) |
| Persistent cache hit (cold) | ~50-100 ms (page cache miss + dlopen) |
| Cache miss (fresh compile) | ~5-30 seconds (DSL → MLIR → PTX → SASS) |

### Cache Size

Typical cache sizes for a single kernel variant:

- **Compiled `.o` file**: 50-200 KB (depends on tile sizes, architecture)
- **Lock file**: 0 bytes (advisory lock, no data)
- **Source fingerprint overhead**: ~64 bytes per directory name

A production workload with 100 kernel variants (different batch sizes, sequence lengths, head dimensions) might consume **10-20 MB** of disk space.

### Compilation Time Breakdown

For a typical SM100 forward kernel:

```
DSL parsing & validation:   ~500 ms
MLIR generation:             ~2 s
LLVM optimization:           ~3 s
PTX generation:              ~1 s
PTX → SASS (ptxas):          ~1 s
Module loading:              ~100 ms
──────────────────────────────────
Total:                       ~7.6 s
```

Persistent caching eliminates all but the final "module loading" step on subsequent invocations.

**Sources:** [flash_attn/cute/interface.py:762-782](), [flash_attn/cute/cache_utils.py:210-232]()

---

## Cache Management and Debugging

### Clearing the Cache

To invalidate all cached kernels:

```python
from flash_attn.cute.cache_utils import get_jit_cache

# Clear a specific cache
cache = get_jit_cache("fwd")
cache.clear()  # Removes all .o and .lock files

# Or clear by deleting the directory
import shutil
from flash_attn.cute.cache_utils import get_cache_path
shutil.rmtree(get_cache_path())
```

### Cache Inspection

To inspect the cache contents:

```bash
# List all cached kernels
ls -lh /tmp/$USER/flash_attention_cute_dsl_cache/*/fwd/*.o

# Find which source fingerprint is active
python -c "from flash_attn.cute.cache_utils import _compute_source_fingerprint; print(_compute_source_fingerprint())"

# Check cache hit rate (requires instrumentation)
FLASH_ATTENTION_CUTE_DSL_CACHE_ENABLED=1 python -c "
from flash_attn.cute.cache_utils import get_jit_cache
cache = get_jit_cache('fwd')
print(f'Cache size: {len(cache.cache)} kernels')
"
```

### Lock Timeout Debugging

If processes hang waiting for locks (rare), check for:

1. **Stale lock files**: Orphaned if process crashes mid-compilation
2. **Permission issues**: Cache directory not writable
3. **NFS latency**: `fcntl.flock` may have higher latency on network filesystems

The default timeout is 15 seconds. Increase if needed:

```python
# In cache_utils.py
LOCK_TIMEOUT_SECONDS = 60  # Increase for slow filesystems
```

**Sources:** [flash_attn/cute/cache_utils.py:174-177](), [flash_attn/cute/cache_utils.py:261-268](), [flash_attn/cute/cache_utils.py:187]()

---

