<!-- source: DeepWiki mcp.deepwiki.com · repo tihmstar/img4tool · page 4 Command-Line Interface · fetched 2026-11-16 -->

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [img4tool/img4tool.cpp](img4tool/img4tool.cpp)
- [img4tool/main.cpp](img4tool/main.cpp)

</details>



This page documents the `img4tool` binary: its flags, operating modes, and concrete usage patterns. It covers everything implemented in [img4tool/main.cpp]() — argument parsing, dispatch logic, stdin/stdout handling, and optional integrations with `libfwkeyfetch` and `libplist`. For the underlying library functions that the binary calls, see [Library Reference](#3) and [Core IMG4 Operations](#3.1).

---

## Overview

The `img4tool` binary is the user-facing executable built on top of `libimg4tool`. It accepts a single positional file argument (or `-` for stdin) and a set of option flags that select one operating mode. Modes are mutually exclusive in most combinations; the binary enforces this at startup.

The binary announces its version and plist compile-time status on every invocation ([img4tool/main.cpp:202-209]()).

---

## Flags Reference

### Core flags (always available)

| Short | Long | Argument | Description |
|-------|------|----------|-------------|
| `-h` | `--help` | — | Print usage and feature availability |
| `-a` | `--print-all` | — | Print all entries from IM4M (not just MANP) |
| `-i` | `--im4p-only` | — | When printing an IMG4, skip IM4M and IM4R |
| `-e` | `--extract` | — | Enable extract mode |
| `-c` | `--create` | `<PATH>` | Enable create mode; output path for the created file |
| `-o` | `--outfile` | `<PATH>` | Output path for payload extraction or rename |
| `-p` | `--im4p` | `<PATH>` | Path to an IM4P file (create or extract) |
| `-m` | `--im4m` | `<PATH>` | Path to an IM4M file (create or extract) |
| `-t` | `--type` | `<TYPE>` | 4-byte type tag when creating an IM4P from raw data |
| `-d` | `--desc` | `<DESC>` | Description string when creating an IM4P (default: `"Image created by img4tool"`) |
| `-n` | `--rename-payload` | `<NAME>` | Rename the type tag of an IM4P (4 bytes) |
| `-g` | `--generator` | `<GEN>` | Add a generator (e.g. `0x726174736d686974`) as IM4R/BNCN to a created IMG4 |
| — | `--iv` | `<IV>` | AES-CBC IV (hex) for payload decryption during extract |
| — | `--key` | `<KEY>` | AES-CBC key (hex) for payload decryption during extract |
| — | `--compression` | `<TYPE>` | Compression algorithm when creating IM4P (`complzss` or `bvx2`) |

### libfwkeyfetch flags (require `HAVE_LIBFWKEYFETCH`)

| Short | Long | Description |
|-------|------|-------------|
| `-f` | `--fetch` | Automatically look up IV/Key for the KBAG embedded in the IM4P via `libfwkeyfetch` |

### libplist flags (require `HAVE_PLIST`)

| Short | Long | Argument | Description |
|-------|------|----------|-------------|
| `-s` | `--shsh` | `<PATH>` | Path to an SHSH file for reading or writing IM4M |
| `-v` | `--verify` | `[BUILDMANIFEST]` | Verify an IMG4 or IM4M; optionally against a BuildManifest.plist |
| — | `--convert` | — | Convert an IM4M or IMG4 to SHSH format (use with `-s` for output path) |

Sources: [img4tool/main.cpp:36-71](), [img4tool/main.cpp:136-198]()

---

## Internal Flag Bits

The binary tracks active modes with a bitmask `flags` of type `long`. Each mode corresponds to a named constant:

| Constant | Bit | Set by |
|----------|-----|--------|
| `FLAG_ALL` | `1 << 0` | `-a` |
| `FLAG_IM4PONLY` | `1 << 1` | `-i` |
| `FLAG_EXTRACT` | `1 << 2` | `-e` |
| `FLAG_CREATE` | `1 << 3` | `-c` |
| `FLAG_RENAME` | `1 << 4` | `-n` |
| `FLAG_CONVERT` | `1 << 5` | `--convert` |
| `FLAG_VERIFY` | `1 << 6` | `-v` |

Sources: [img4tool/main.cpp:36-42]()

---

## Operating Modes

### Mode dispatch diagram

**Mode Selection and Dispatch in `main_r`**

```mermaid
flowchart TD
    A["main_r(argc, argv)"] --> B["getopt_long loop\nparse flags and options"]
    B --> C{"workingBuf\nloaded?"}

    C -- "yes" --> D{"flags"}
    C -- "no\n(FLAG_CREATE only)" --> E["Create IMG4\nfrom parts"]

    D -- "FLAG_EXTRACT" --> F["Extract mode\nsee extract subgraph"]
    D -- "FLAG_CREATE\n+ im4pType" --> G["getEmptyIM4PContainer\nappendPayloadToIM4P\nsaveToFile"]
    D -- "FLAG_RENAME" --> H["renameIM4P\nsaveToFile"]
    D -- "FLAG_CONVERT\n(HAVE_PLIST)" --> I["isIMG4 check\ngetIM4MFromIMG4\nplist_new_dict\nsaveToFile"]
    D -- "FLAG_VERIFY\n(HAVE_PLIST)" --> J["isValidIM4M\ndgstNameForHash\nisGeneratorValidForIM4M"]
    D -- "none" --> K["Print mode\ngetNameForSequence\nprintIMG4 / printIM4P / printIM4M"]

    E --> L["getEmptyIMG4Container\nappendIM4PToIMG4\nappendIM4MToIMG4\nappendIM4RToIMG4\nsaveToFile"]
```

Sources: [img4tool/main.cpp:379-665]()

---

### Print Mode (default)

When no `FLAG_EXTRACT`, `FLAG_CREATE`, `FLAG_RENAME`, `FLAG_CONVERT`, or `FLAG_VERIFY` flag is set, the tool prints a human-readable summary of the input file.

The file type is identified by `getNameForSequence`, then dispatched to the appropriate print function:

| Detected name | Function called |
|---------------|----------------|
| `IMG4` | `printIMG4(buf, size, FLAG_ALL, FLAG_IM4PONLY)` |
| `IM4P` | `printIM4P(buf, size)` |
| `IM4M` | `printIM4M(buf, size, FLAG_ALL)` |

- `-a` expands IM4M output to include all MANB entries beyond MANP.
- `-i` restricts IMG4 output to the embedded IM4P only.

**Examples:**

```
img4tool infile.img4
img4tool -a infile.img4
img4tool -i infile.img4
```

Sources: [img4tool/main.cpp:612-625](), [README.md:28-31]()

---

### Extract Mode (`-e`)

Extract mode is selected by `FLAG_EXTRACT`. Behavior depends on what combination of output targets is specified:

**Extract dispatch diagram**

```mermaid
flowchart TD
    E["FLAG_EXTRACT set"] --> O{"outFile\n(-o) set?"}

    O -- "yes" --> P["isIMG4?\n-> getIM4PFromIMG4\nelse expect IM4P"]
    P --> FK{"fetchKeys\n(-f) and\nno iv/key?"}
    FK -- "yes (HAVE_LIBFWKEYFETCH)" --> KG["getKBAG(file, i)\nlibfwkeyfetch::getFirmwareKeyForKBAG\nset decryptIv, decryptKey"]
    FK -- "no" --> GP["getPayloadFromIM4P\n(decryptIv, decryptKey)"]
    KG --> GP
    GP --> SV["saveToFile(outFile,\npayload.payload(),\npayload.payloadSize())"]

    O -- "no" --> Q{"isIMG4?"}
    Q -- "yes" --> R["im4pFile (-p)?\n-> getIM4PFromIMG4 + saveToFile\nim4mFile (-m)?\n-> getIM4MFromIMG4 + saveToFile"]
    Q -- "no (isIM4M)" --> S["im4mFile required\nsaveToFile(im4mFile, file)"]
```

**Payload extraction** — `getPayloadFromIM4P` handles optional decryption (via `decryptPayload`) then decompression (via `uncompressIfNeeded`). If keys are not supplied manually but `-f` is set, `getKBAG` iterates KBAG entries starting at index 1 and calls `libfwkeyfetch::getFirmwareKeyForKBAG` for each until one succeeds.

**Examples:**

```
img4tool -e -p out.im4p in.img4
img4tool -e -m out.im4m in.img4
img4tool -e -o out.bin in.im4p
img4tool -e --iv <IV> --key <KEY> -o out.bin in.im4p
img4tool -e -f -o out.bin in.im4p
img4tool -e -p out.im4p -s in.shsh
```

Sources: [img4tool/main.cpp:380-466](), [README.md:34-49]()

---

### Create Mode (`-c`)

`-c <outfile>` sets `FLAG_CREATE` and specifies the destination path. There are two distinct sub-modes:

#### Creating an IM4P from raw data

When `-t <type>` is provided alongside a raw file as the positional argument:

1. `getEmptyIM4PContainer(im4pType, im4pDesc)` builds the IM4P skeleton.
2. `appendPayloadToIM4P(im4p, buf, size, compressionType)` appends the raw payload.
3. Result is written with `saveToFile`.

The `--compression` flag accepts `complzss` (uses `lzss_compress` from [img4tool/lzssdec.h]()) or `bvx2` (uses `lzfse_encode_buffer` from `libcompression`/`liblzfse`).

```
img4tool -c out.im4p -t ibss IBSS.raw
img4tool -c out.im4p -t ibss -d "Pwned iBSS no sigpatches" IBSS.raw
img4tool -c out.im4p -t krnl --compression complzss kernel.raw
```

#### Creating an IMG4 container

When no `-t` flag is given (no `im4pType`), the tool assembles a full IMG4:

1. `getEmptyIMG4Container()` creates the base SEQUENCE.
2. `-p <im4p>` → `appendIM4PToIMG4`
3. `-m <im4m>` or `-s <shsh>` → `appendIM4MToIMG4` (SHSH is unpacked via `im4mFormShshFile`)
4. `-g <generator>` → `getIM4RFromGenerator(bnch)` → `appendIM4RToIMG4`

```
img4tool -c out.img4 -p in.im4p
img4tool -c out.img4 -p in.im4p -m in.im4m
img4tool -c out.img4 -p in.im4p -s in.shsh
img4tool -c out.img4 -p in.im4p -s in.shsh -g 0x726174736d686974
```

Sources: [img4tool/main.cpp:467-661](), [README.md:51-63]()

---

### Rename Mode (`-n`)

`-n <name>` sets `FLAG_RENAME` and the 4-byte `im4pType`. The input file must be an IM4P. The binary calls `renameIM4P(im4p, im4pType)` and writes the result to `-o <outfile>`.

```
img4tool -n rkrn -o renamed.im4p kernel.im4p
```

> **Note from README:** The example `img4tool -n rkrn -p kernel.im4p` uses `-p` but the `-o` flag is what controls output in the source — ensure `-o` is set.

Sources: [img4tool/main.cpp:474-487](), [README.md:65-66]()

---

### Convert Mode (`--convert`, requires `HAVE_PLIST`)

Converts an IM4M binary (or an IMG4 containing one) into an SHSH plist file. The output path is given by `-s <outfile>`.

Process:
1. If the input is an IMG4, attempt to extract a generator from the embedded IM4R via `getIM4RFromIMG4` → `getBNCNFromIM4R`, stored as a hex string.
2. Extract IM4M via `getIM4MFromIMG4`.
3. Build a `plist_dict` with key `ApImg4Ticket` (raw IM4M bytes) and optionally `generator`.
4. Serialize to XML with `plist_to_xml` and save.

```
img4tool --convert -s out.shsh in.im4m
img4tool --convert -s out.shsh in.img4
```

Sources: [img4tool/main.cpp:489-545](), [README.md:67-68]()

---

### Verify Mode (`-v`, requires `HAVE_PLIST`)

`-v [BuildManifest.plist]` sets `FLAG_VERIFY`. The BuildManifest argument is optional.

**Verification steps:**

```mermaid
flowchart TD
    V["FLAG_VERIFY"] --> FI{"File type?"}

    FI -- "IMG4" --> EX["Extract IM4P via getIM4PFromIMG4\nprintIM4P\ngetIM4PSHA1 + getIM4PSHA384\nExtract IM4M via getIM4MFromIMG4"]
    FI -- "IM4M" --> IM4M_["Use directly"]

    EX --> IM4M_
    IM4M_ --> HV{"im4pSHA present\n(HAVE_CRYPTO)?"}
    HV -- "yes" --> DH["dgstNameForHash(im4m, sha1)\ndgstNameForHash(im4m, sha384)\nmust find match"]
    HV -- "no" --> BM{"buildmanifestFile\nprovided?"}
    DH --> BM

    BM -- "yes" --> VM["isValidIM4M(file, buildmanifest,\nim4pElemDgstName)"]
    BM -- "no" --> VM2["isValidIM4M(file, NULL, \"\")"]

    VM --> OUT["Print GOOD or BAD\nif generator: isGeneratorValidForIM4M"]
    VM2 --> OUT
```

The function `isValidIM4M` (defined in `img4tool.cpp`) internally calls `isIM4MSignatureValid` and optionally `im4mMatchesBuildIdentity`. The generator check uses `isGeneratorValidForIM4M`, which computes SHA1 or SHA384 of the generator value and compares it to the BNCH field in the IM4M.

Input can be an IMG4, IM4M file, or an SHSH file (via `-s`).

```
img4tool -v BuildManifest.plist ticket.im4m
img4tool -v BuildManifest.plist -s ticket.shsh
img4tool -v BuildManifest.plist in.img4
```

Sources: [img4tool/main.cpp:546-610](), [README.md:70-77]()

---

## stdin / stdout Support

The positional file argument and the output file argument both accept `-` as a special value:

- **Input `-`**: The binary reads from `STDIN_FILENO` in 4096-byte chunks until EOF, accumulating into `workingBuf`. [img4tool/main.cpp:356-363]()
- **Output `-`**: When `outFile` is `-`, `saveToFile` writes to `STDERR_FILENO` instead of a file. To preserve diagnostic messages, the file descriptors for stdout and stderr are swapped before processing begins, so normal printf output goes to the original stderr and binary payload data goes to the original stdout. [img4tool/main.cpp:329-340](), [img4tool/main.cpp:128-133]()

---

## Optional Integrations

### libfwkeyfetch (`-f`)

When compiled with `HAVE_LIBFWKEYFETCH`, the `-f` flag enables automatic key lookup. During payload extraction, if no `--iv`/`--key` are given:

1. `getKBAG(file, i)` retrieves the KBAG bytes at index `i` (starting from 1).
2. The bytes are hex-encoded into a string.
3. `tihmstar::libfwkeyfetch::getFirmwareKeyForKBAG(kbagstr)` is called, returning a `fw_key` struct with `.iv` and `.key` fields.
4. The loop advances to the next KBAG on failure.

The feature availability is shown at runtime in the `--help` output under `Features:`.

Sources: [img4tool/main.cpp:29-31](), [img4tool/main.cpp:394-431]()

### libplist (`-s`, `-v`, `--convert`)

When compiled with `HAVE_PLIST`, three additional capabilities become available:

| Capability | Description |
|-----------|-------------|
| `im4mFormShshFile` | Reads SHSH plist, extracts `ApImg4Ticket` data as raw IM4M bytes and optionally the `generator` string |
| `--convert` | Produces SHSH plist from IM4M/IMG4 binary |
| `-v` with BuildManifest | Calls `doesIM4MBoardMatchBuildIdentity` and `im4mMatchesBuildIdentity` to cross-reference IM4M identity fields (CHIP, BORD, SDOM) and component hashes against a BuildManifest plist |

Sources: [img4tool/main.cpp:87-117](), [img4tool/main.cpp:304-308]()

---

## Function-to-Flag Cross-Reference

**CLI flags mapped to library function calls**

```mermaid
flowchart LR
    fa["-a / --print-all"] --> fn1["printIM4M(buf, size, true)"]
    fi["-i / --im4p-only"] --> fn2["printIMG4(buf, size, false, true)"]
    fe["-e with -o"] --> fn3["getPayloadFromIM4P\ndecryptPayload\nuncompressIfNeeded"]
    fe2["-e with -p/-m on IMG4"] --> fn4["getIM4PFromIMG4\ngetIM4MFromIMG4"]
    fc_im4p["-c with -t (IM4P)"] --> fn5["getEmptyIM4PContainer\nappendPayloadToIM4P"]
    fc_img4["-c without -t (IMG4)"] --> fn6["getEmptyIMG4Container\nappendIM4PToIMG4\nappendIM4MToIMG4\nappendIM4RToIMG4"]
    fn_r["-n / --rename-payload"] --> fn7["renameIM4P"]
    fv["--convert"] --> fn8["getIM4MFromIMG4\ngetIM4RFromIMG4\ngetBNCNFromIM4R"]
    fvv["-v / --verify"] --> fn9["isValidIM4M\ndgstNameForHash\nisGeneratorValidForIM4M"]
    ff["-f / --fetch"] --> fn10["getKBAG\nlibfwkeyfetch::getFirmwareKeyForKBAG"]
    fg["-g / --generator"] --> fn11["getIM4RFromGenerator\nappendIM4RToIMG4"]
```

Sources: [img4tool/main.cpp:379-665]()

---

## Summary of Usage Examples

| Goal | Command |
|------|---------|
| Print IMG4 | `img4tool infile.img4` |
| Print all IM4M entries | `img4tool -a infile.img4` |
| Print IM4P section only | `img4tool -i infile.img4` |
| Extract IM4P from IMG4 | `img4tool -e -p out.im4p in.img4` |
| Extract IM4M from IMG4 | `img4tool -e -m out.im4m in.img4` |
| Extract payload from IM4P | `img4tool -e -o out.bin in.im4p` |
| Extract and decrypt payload | `img4tool -e --iv IV --key KEY -o out.bin in.im4p` |
| Auto-fetch keys and extract | `img4tool -e -f -o out.bin in.im4p` |
| Extract IM4M from SHSH | `img4tool -e -m out.im4m -s in.shsh` |
| Create IM4P from raw | `img4tool -c out.im4p -t ibss IBSS.raw` |
| Create IM4P with description | `img4tool -c out.im4p -t ibss -d "Custom" IBSS.raw` |
| Create IMG4 with IM4P+IM4M | `img4tool -c out.img4 -p in.im4p -m in.im4m` |
| Create IMG4 with SHSH | `img4tool -c out.img4 -p in.im4p -s in.shsh` |
| Create IMG4 with generator | `img4tool -c out.img4 -p in.im4p -s in.shsh -g 0x726174736d686974` |
| Rename IM4P type tag | `img4tool -n rkrn -o out.im4p in.im4p` |
| Convert IM4M to SHSH | `img4tool --convert -s out.shsh in.im4m` |
| Verify IM4M against manifest | `img4tool -v BuildManifest.plist ticket.im4m` |
| Verify IMG4 | `img4tool -v BuildManifest.plist in.img4` |
| Verify SHSH | `img4tool -v BuildManifest.plist -s ticket.shsh` |

Sources: [README.md:27-77](), [img4tool/main.cpp:136-198]()

---

