# SimpleParserPE

A minimal PE (Portable Executable) parser written in C++ from scratch, without
`windows.h` or any external library. Written to understand the on-disk layout of
Windows executables by walking the structures by hand.

## What it parses

- **DOS header** — validates the `MZ` signature, reads `e_lfanew`
- **NT signature** — validates `PE\0\0`
- **File header** — machine, number of sections, characteristics
- **Optional header (PE32)** — entry point, image base, section/file alignment,
  size of image, subsystem, data directories
- **Section headers** — name, virtual size/address, raw size/offset, characteristics
- **Import table** — every imported DLL and its functions, resolved both
  by name (via the Import Name Table) and by ordinal

RVA-to-file-offset translation is done manually against the section table:

```
offset = (rva - section.VirtualAddress) + section.PointerToRawData
```

## Build

```bash
g++ -std=c++17 main.cpp -o simpleparserpe
```

## Usage

```bash
./simpleparserpe path/to/file.exe
```

Prints the parsed headers, the section table and every imported DLL with its
functions. Exits with a non-zero status on any parse error.

```
$ ./simpleparserpe /c/Windows/SysWOW64/xcopy.exe
Valid PE file (MZ signature found)
F0 Offset NT Header
PE signature verified
======File Header======
Number of Sections: 5
Machine: 14C
...
======Import Table (DLLs)======
msvcrt.dll
  Functions:
    - _initterm
    - exit
...
```

## Limitations

- **PE32 only.** The optional header magic is checked, and PE32+ (64-bit)
  images are rejected with an error instead of being parsed incorrectly.
- No bounds checking — a malformed or truncated file can send `seekg` to a
  garbage offset.
- Only the import directory is followed; exports, relocations and resources
  are not parsed yet.

## Reference

- [PE Format — Microsoft Learn](https://learn.microsoft.com/en-us/windows/win32/debug/pe-format)
