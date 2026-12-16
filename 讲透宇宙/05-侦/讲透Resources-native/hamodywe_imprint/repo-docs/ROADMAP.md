# Roadmap

Direction, not promises. The bar for everything here is the same: a finding must
be a checkable fact about the file.

## Near term

- **Ordinal → name resolution.** Imports by ordinal (common in `ws2_32`,
  `mpr`, `oleaut32`) are currently counted but not named. A small built-in
  ordinal table for the high-value libraries would resolve the most important
  ones without needing the DLLs present.
- **Grow the database.** More crypto, more native (`Nt*`/`Zw*`) coverage, more
  COM/WMI, ETW-tampering APIs. Each entry a checkable claim.
- **`--diff a.exe b.exe`.** Report how two samples' capability sets differ —
  useful for tracking a family across builds, or a packed vs unpacked pair.
- **String hints.** Optionally surface high-signal embedded strings (URLs,
  registry Run paths, known mutex patterns) alongside the imports, clearly
  separated from the import-based findings.

## Medium term

- **Export behaviour tags for DLLs.** For a malicious DLL, classify what its
  *exports* offer (e.g. a `ServiceMain`, a reflective-loader entry).
- **A capability-only SARIF/JSON schema** stable enough to feed a triage
  pipeline or a notebook.
- **Packing heuristics.** Flag the tell-tale shape of a packed sample (tiny
  import set, high-entropy sections) so the report says "unpack first".

## The other half of the vision

`imprint` is the **static** half. The design it pairs with is a **dynamic** API
tracer — a separate tool that runs a sample inside an analysis VM and records the
*decoded arguments* of the calls it actually makes, the modern successor to the
abandoned rohitab API Monitor. Static tells you what a binary can do; dynamic
tells you what it did. They are complementary, and deliberately separate tools.

## Out of scope

- **Executing the sample.** `imprint` will always be a static reader.
- **Signature/hash reputation.** That is a different kind of tool; `imprint`
  reads capability from structure, so it works on a sample nobody has seen.
