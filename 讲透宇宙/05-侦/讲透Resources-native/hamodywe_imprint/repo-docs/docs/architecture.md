# Architecture

`imprint` is a short pipeline from a file to a classified report. Every stage is
a plain C translation unit with a narrow job.

```
file bytes
   │  pe_read_file()               bounded read into memory (<= 256 MiB)
   ▼
pe_parse()  ── src/pe.c            DOS/NT/optional headers, sections,
   │                               import + delay-import + export directories
   ▼
imports[]  (name, dll, ordinal, delay)
   │
   ├─ apidb_lookup()  ── src/apidb.c   name → {category, severity, ATT&CK, note}
   │
   └─ rules_eval()    ── src/rules.c   compose imports → capabilities + evidence
   ▼
report_text() / report_json()  ── src/report.c   control-char-safe output
```

## Design decisions

**Read bytes, never cast structs.** The parser (`src/pe.c`) never overlays a C
struct on the file buffer. Every field is read with `buf_u16` / `buf_u32` /
`buf_u64` from `src/buf.h`, which bounds-check against the file length. This is
slower than a struct cast and it is deliberate: malware PEs are malformed on
purpose, and a struct cast over attacker-controlled bytes is how parsers get
exploited. RVA→offset translation, thunk walks, and descriptor loops are all
bounded and capped.

**Two layers, separated.** `apidb.c` answers "what is this one function?" —
a fact. `rules.c` answers "what do these functions *together* imply?" — a
composition. Keeping them apart means the flagged-import list is always a plain
lookup you can trust, while capabilities carry their evidence so you can see why
each one fired.

**Evidence, not verdicts.** A `Capability` stores pointers to the exact import
names that triggered it (owned by the `PeFile`, valid for its lifetime). The
report prints them under `via:`. Nothing is asserted without showing its work.

**Portable and dependency-free.** The analyzer is standard C11 and defines the
handful of PE constants it needs itself, so it does not depend on `<windows.h>`
and compiles and runs on Linux and macOS as well as Windows. Only the CLI's
optional colour setup and the Windows-only test fixture touch platform headers,
behind `#ifdef _WIN32`.

## Files

| File | Responsibility |
|------|----------------|
| `src/buf.h` | Bounded little-endian reader; the only way bytes are touched |
| `src/pe.{h,c}` | PE structure parsing → `imports[]`, `exports[]` |
| `src/apidb.{h,c}` | The curated API → behaviour database and lookup |
| `src/rules.{h,c}` | Capability composition with evidence |
| `src/report.{h,c}` | Text and JSON renderers, control-char safe |
| `src/main.c` | Argument parsing, colour detection, exit codes |
| `test/test.c` | Unit tests + hostile-input fuzz pass |
| `test/victim.c` | A harmless fixture that imports (never calls) a spread of APIs |
