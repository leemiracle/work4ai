# Security Policy

## imprint is a static reader

`imprint` opens a file, parses its bytes, and prints a report. It **never**
executes, maps, relocates, or loads the binary it analyses. It makes no network
calls. Running `imprint` against a live malware sample is safe by design — that
is the entire point of static triage.

The PE parser is written for hostile input, because malware PEs are malformed on
purpose to break naive parsers:

- every field is read through a bounded little-endian reader that refuses to
  touch a byte outside the file;
- no structure is ever cast over attacker-controlled memory;
- descriptor and thunk walks are capped so a self-referential import table
  cannot loop forever;
- names printed in reports are stripped of terminal control characters, so a
  crafted DLL name cannot inject escape sequences into your terminal.

The test suite includes a fuzz pass that feeds thousands of mutated inputs
through the parser and asserts it never crashes.

## Intended use

`imprint` is a defensive malware-analysis and triage tool. It reports what a
binary *can* do based on its imports; it is an observer, not a weapon. See the
[Limitations section of the README](README.md#limitations) for what a clean
report does and does not mean.

## Reporting a vulnerability

If you find a way to make `imprint` crash, read outside the target file, execute
code, or otherwise misbehave on a crafted input, please report it privately:

- open a [GitHub security advisory](https://github.com/hamodywe/imprint/security/advisories/new), or
- email the maintainer listed on the GitHub profile.

Please include the input that triggers it. A crash on a crafted sample is treated
as a security bug, not a normal defect.
