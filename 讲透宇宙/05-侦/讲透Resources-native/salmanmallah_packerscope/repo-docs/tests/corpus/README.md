# PackerScope Deterministic Test Corpus

To keep the repository free of committed executable binaries and malware-scanner triggers while still exercising the full `Orchestrator` detection pipeline end-to-end, PackerScope generates deterministic PE32/PE32+ fixtures in-memory during test execution via [`tests/helpers/pe_builder.py`](../helpers/pe_builder.py).

## Corpus Fixtures (`tests/integration/test_corpus.py`)

| Fixture | Architecture | Sections | Entry Point Stub | IAT Profile | Expected Verdict |
|---|---|---|---|---|---|
| `clean_pe32.exe` | PE32 (`I386`) | `.text`, `.rdata`, `.idata`, `.reloc` | Standard `push ebp; mov ebp, esp` prologue | 35 imports across `KERNEL32.dll` & `USER32.dll` | `is_packed=False`, `packer=PackerType.NONE` |
| `clean_pe64.exe` | PE32+ (`AMD64`) | `.text`, `.rdata`, `.idata`, `.reloc` | Standard function prologue | 35 imports across `KERNEL32.dll` & `USER32.dll` | `is_packed=False`, `packer=PackerType.NONE` |
| `upx_packed.exe` | PE32 (`I386`) | `UPX0` (`vsize=0x4000`, `rsize=0`, RWX), `UPX1` (high-entropy payload, RWX) | UPX v1.06–v1.24 `PUSHAD` decompression stub (`60 BE ... 57 83 CD FF`) | Sparse dynamic loader (`LoadLibraryA`, `GetProcAddress`) | `is_packed=True`, `packer=PackerType.UPX`, `confidence >= 0.70` |
| `aspack_packed.exe` | PE32 (`I386`) | `.text`, `.aspack` (high-entropy payload, RWX) | ASPack v2.12 stub (`60 E8 03 00 00 00 E9 EB 04 5D 45 55 C3 E8 01`) | Sparse dynamic loader (`LoadLibraryA`, `GetProcAddress`) | `is_packed=True`, `packer=PackerType.ASPACK`, `confidence >= 0.70` |
| `corrupted_mz.exe` | Truncated DOS stub | None (`b"MZ" + b"\x00" * 16`) | N/A | N/A | `is_packed=False`, `packer=PackerType.INVALID`, `errors != []` |

## Optional Live UPX Verification

When an external `upx` binary is installed on the host `PATH` (outside the current working directory), `tests/integration/test_corpus.py` also supports live UPX verification without requiring binary blobs in version control.
