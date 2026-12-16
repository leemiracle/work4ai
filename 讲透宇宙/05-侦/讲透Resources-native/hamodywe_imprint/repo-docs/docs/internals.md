# A short tour of the PE import table

This document is for anyone reading `imprint` to learn how Windows binaries are
structured. It walks the exact path `src/pe.c` takes, from the first two bytes of
a file to the list of functions it imports. Every offset here is what the code
actually reads.

## 1. The DOS stub

A PE file still begins, for backward compatibility, with a DOS MZ header. Two
things matter:

- Offset `0`: the signature `MZ` (`0x5A4D` little-endian). No `MZ`, not a PE.
- Offset `0x3C`: a 4-byte value `e_lfanew` — the file offset where the real PE
  header begins.

```c
buf_u16(&b, 0, &mz);         // must be 0x5A4D
buf_u32(&b, 0x3c, &e_lfanew); // where the PE header lives
```

## 2. The PE signature and File Header

At `e_lfanew` sits the signature `PE\0\0` (`0x00004550`). Right after it (at
`e_lfanew + 4`) is the 20-byte `IMAGE_FILE_HEADER`:

- `Machine` (offset 0) — `0x8664` = x64, `0x14C` = x86.
- `NumberOfSections` (offset 2).
- `SizeOfOptionalHeader` (offset 16).
- `Characteristics` (offset 18) — bit `0x2000` means the file is a DLL.

## 3. The Optional Header (not optional)

Immediately after the File Header. Its first field, `Magic`, tells you the
bitness: `0x10B` = PE32 (32-bit), `0x20B` = PE32+ (64-bit). This one bit changes
several later offsets, which is the main subtlety of PE parsing:

| Field | PE32 | PE32+ |
|-------|------|-------|
| `ImageBase` | offset 28 (4 bytes) | offset 24 (8 bytes) |
| `NumberOfRvaAndSizes` | offset 92 | offset 108 |
| Data directories start | offset 96 | offset 112 |

`AddressOfEntryPoint` (offset 16) and `Subsystem` (offset 68) are the same in
both. The **data directories** are an array of `(RVA, size)` pairs. Index 1 is
the import directory, index 13 the delay-import directory, index 0 the exports.

## 4. RVAs vs file offsets

Addresses inside the headers are **RVAs** — offsets from where the image *will be*
loaded in memory, not offsets into the file on disk. To read them from a file you
must translate. That is what the section table is for. Each 40-byte section
header gives `VirtualAddress` (where it lands in memory) and `PointerToRawData`
(where its bytes are in the file). To convert an RVA:

```
find the section where VirtualAddress <= rva < VirtualAddress + size
file_offset = PointerToRawData + (rva - VirtualAddress)
```

`rva_to_off()` in `src/pe.c` does exactly this, and returns −1 when an RVA points
into a section's virtual-only tail (memory that has no bytes on disk) — a case
malformed files exploit.

## 5. The import directory

The import directory (data directory index 1, after RVA→offset translation) is an
array of 20-byte `IMAGE_IMPORT_DESCRIPTOR` records, terminated by an all-zero one:

- `OriginalFirstThunk` (offset 0) — RVA of the **Import Name Table** (INT).
- `Name` (offset 12) — RVA of the DLL name string (`"kernel32.dll"`).
- `FirstThunk` (offset 16) — RVA of the **Import Address Table** (IAT).

The INT and IAT are parallel arrays of "thunks" — 4 bytes on PE32, 8 on PE32+ —
each describing one imported function:

- If the **high bit** is set, the low 16 bits are an **ordinal**: the function is
  imported by number, not name.
- Otherwise the value is an RVA to an `IMAGE_IMPORT_BY_NAME`: a 2-byte hint
  followed by the null-terminated function name.

```c
if (val & ord_flag) { /* by ordinal */ ordinal = val & 0xffff; }
else { /* by name */ read the string at rva_to_off(val & 0x7fffffff) + 2; }
```

Walking these is how `imprint` learns that a binary imports `VirtualAllocEx` from
`kernel32.dll`. The rest of the tool is what that *means*.

## 6. Why this is the first thing an analyst reads

The import table is a binary declaring its dependencies on the operating system.
A program that never touches other processes has no reason to import
`WriteProcessMemory`. One that imports `CryptEncrypt`, `FindFirstFileW`, and
`GetLogicalDrives` is telling you it can encrypt files across drives. Reading the
table is reading intent — which is exactly why malware that wants to hide resolves
its APIs at runtime instead, a move that leaves its own tell (`LoadLibrary` +
`GetProcAddress` with almost nothing else) that `imprint` flags.
