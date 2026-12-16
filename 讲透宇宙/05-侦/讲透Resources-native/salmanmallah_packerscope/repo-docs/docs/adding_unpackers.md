# Adding Custom Unpackers to PackerScope

PackerScope uses a modular plugin architecture that allows security researchers and malware analysts to extend its unpacking pipeline without modifying the core codebase. This guide walks through implementing, securing, validating, and registering a custom unpacker.

---

## 1. The `BaseUnpacker` Interface

All unpackers in PackerScope inherit from `BaseUnpacker` (`packerscope.core.interfaces.BaseUnpacker`) and return an `UnpackResult` (`packerscope.core.models.UnpackResult`).

### Required Properties & Methods

| Member | Type / Signature | Description |
| :--- | :--- | :--- |
| `name` | `str` (property) | Unique identifier for the unpacker (e.g., `"upx_unpacker"`, `"aspack_static"`). |
| `supported_packers` | `list[PackerType]` (property) | List of `PackerType` enum values this unpacker handles. |
| `priority` | `int` (property, default `50`) | Execution order when multiple unpackers support the same `PackerType` (lower numbers run first). Native tool unpackers typically use `10`, static heuristics `50`, and fallback unpackers `90`. |
| `is_available()` | `() -> bool` | Runtime readiness check. Return `False` if a required external binary or optional Python library is missing. |
| `unpack(...)` | `(self, ctx: PEContext, output_path: Path, timeout: int = 60) -> UnpackResult` | Executes the unpacking routine against `ctx.file_path` (or `ctx.raw_data`) and writes the unpacked binary to `output_path`. |

### Minimal Unpacker Skeleton

```python
from __future__ import annotations

import time
from pathlib import Path
from typing import TYPE_CHECKING

from packerscope.core.enums import PackerType
from packerscope.core.interfaces import BaseUnpacker
from packerscope.core.models import UnpackResult

if TYPE_CHECKING:
    from packerscope.context import PEContext


class CustomStaticUnpacker(BaseUnpacker):
    """Example custom static unpacker."""

    @property
    def name(self) -> str:
        return "custom_static_unpacker"

    @property
    def supported_packers(self) -> list[PackerType]:
        return [PackerType.ASPACK, PackerType.FSG]

    @property
    def priority(self) -> int:
        return 30

    def is_available(self) -> bool:
        return True

    def unpack(
        self,
        ctx: PEContext,
        output_path: Path,
        timeout: int = 60,
    ) -> UnpackResult:
        start_time = time.perf_counter()
        try:
            # Perform static reconstruction from ctx.raw_data ...
            unpacked_bytes = self._reconstruct_pe(ctx.raw_data)
            if not unpacked_bytes:
                return UnpackResult(
                    unpacker_name=self.name,
                    success=False,
                    error_message="Failed to locate compressed payload stream.",
                    duration_seconds=time.perf_counter() - start_time,
                )

            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_bytes(unpacked_bytes)

            return UnpackResult(
                unpacker_name=self.name,
                success=True,
                unpacked_path=output_path,
                unpacked_size=len(unpacked_bytes),
                duration_seconds=time.perf_counter() - start_time,
            )
        except Exception as exc:
            return UnpackResult(
                unpacker_name=self.name,
                success=False,
                error_message=str(exc),
                duration_seconds=time.perf_counter() - start_time,
            )

    def _reconstruct_pe(self, raw_data: bytes) -> bytes | None:
        # Custom unpacking logic here
        return None
```

---

## 2. Security Requirement (H1): Safe External Binary Execution

If your unpacker invokes an external CLI tool via `subprocess.run`, you **MUST** prevent Current Working Directory (CWD) binary hijacking and untrusted path execution.

On Windows and misconfigured POSIX environments, resolving a bare binary name (such as `subprocess.run(["upx", ...])`) can accidentally execute a malicious binary dropped into the current working directory or sample folder (e.g., `upx.exe` inside an untrusted malware corpus directory).

### Mandatory Rules for External Binaries

1. **Never pass a bare command name** (e.g., `"upx"`, `"de4dot"`) directly to `subprocess.run`.
2. **Always resolve the binary to a verified absolute path** before execution (`resolve_executable()`), checking `is_file()` and `os.access(..., os.X_OK)`.
3. **Reject CWD-local binaries**: Explicitly verify that the resolved executable's parent directory is not `Path.cwd().resolve()` (nor the target sample's directory).
4. **Support explicit configuration overrides**: Allow users to configure an explicit absolute path via `PackerScopeConfig` (such as `config.upx_path`).
5. **Pass `--` or explicit flags** and enforce `timeout=timeout`, `shell=False`, and `capture_output=True`.

### Reference Implementation

See `packerscope/unpackers/upx_unpacker.py` (`UPXUnpacker` and its `resolve_executable()` helper) for the canonical implementation:

```python
import os
import shutil
import subprocess
from pathlib import Path


def resolve_executable(
    binary_name: str = "my_unpacker",
    configured_path: Path | None = None,
) -> Path | None:
    """Resolve an external unpacker binary to a safe, verified absolute path."""
    cwd = Path.cwd().resolve()

    if configured_path is not None:
        candidate = Path(configured_path).expanduser().resolve()
        if candidate.is_file() and os.access(candidate, os.X_OK):
            if candidate.parent == cwd:
                return None
            return candidate
        return None

    raw_path = os.environ.get("PATH", "")
    safe_Dirs = [p for p in raw_path.split(os.pathsep) if p and Path(p).resolve() != cwd]
    found = shutil.which(binary_name, path=os.pathsep.join(safe_Dirs))
    if not found:
        return None

    resolved = Path(found).resolve()
    if resolved.parent == cwd or not resolved.is_file():
        return None
    return resolved
```

When invoking `subprocess.run`:

```python
exe_path = self.resolve_executable()
if exe_path is None:
    return UnpackResult(
        unpacker_name=self.name,
        success=False,
        error_message="External unpacker binary not found on safe PATH.",
    )

proc = subprocess.run(
    [str(exe_path), "-d", "-o", str(output_path), str(ctx.file_path)],
    capture_output=True,
    text=True,
    timeout=timeout,
    check=False,
)
```

---

## 3. Validating Unpacked Output

An unpacker should never claim `success=True` solely because a decompression stream produced output bytes or a subprocess exited with code `0`.

### Two-Stage Verification

1. **In-Unpacker Structural Gate (`GenericStaticUnpacker` pattern):**
   Before writing an extracted payload or marking `UnpackResult(success=True)`, verify that the output buffer is a structurally valid Windows PE image:
   - Starts with `"MZ"` (`0x5A4D`) and contains a valid `e_lfanew` pointer within file bounds pointing to `"PE\x00\x00"`.
   - Parses cleanly via `pefile.PE(data=...)` with at least one section and non-zero size.
   - See `packerscope/unpackers/generic_unpacker.py` (`GenericStaticUnpacker`) for an example of validating candidate decompressed streams before persisting them.

2. **Post-Unpack Pipeline Verification (`UnpackVerifier`):**
   After `unpack()` returns `UnpackResult(success=True, unpacked_path=...)`, the `Orchestrator` automatically passes the output file to `UnpackVerifier` (`packerscope/verification/unpack_verifier.py`), which checks:
   - Valid PE headers and section table integrity.
   - Shannon entropy reduction compared to the packed input.
   - Import Address Table (IAT) restoration and resolved API count.
   - Executable entry point validity inside a code section.

If verification fails, the `Orchestrator` logs the failure and falls back to the next registered unpacker in priority order.

---

## 4. Registering Your Unpacker

PackerScope supports two ways to register external unpackers without editing the core package:

### Method A: Local Plugin Directory (`~/.packerscope/plugins`)

By default, when `plugins_enabled` is `True`, `PluginManager` scans `~/.packerscope/plugins/unpackers/` (or the directory specified by `PACKERSCOPE_PLUGINS_DIR` / `config.plugins_dir`).

Drop your Python module (e.g., `~/.packerscope/plugins/unpackers/my_unpacker.py`) into that folder. You can either:

1. **Define a `register(plugin_manager)` hook (recommended):**

```python
from packerscope.plugin_manager import PluginManager


def register(plugin_manager: PluginManager) -> None:
    plugin_manager.register_unpacker(CustomStaticUnpacker())
```

2. **Or rely on automatic `BaseUnpacker` subclass discovery:**
   If no `register()` function is present, `PluginManager` automatically instantiates any concrete `BaseUnpacker` subclass defined in the module.

### Method B: Python Package Entry Points (`pyproject.toml`)

If you distribute your unpacker as an installable Python package, declare a `"packerscope.unpackers"` entry point in your package's `pyproject.toml`:

```toml
[project.entry-points."packerscope.unpackers"]
custom_static = "my_packerscope_plugin.unpacker:CustomStaticUnpacker"
```

The entry point target can be either a `BaseUnpacker` subclass or a callable `register(plugin_manager)` function.
