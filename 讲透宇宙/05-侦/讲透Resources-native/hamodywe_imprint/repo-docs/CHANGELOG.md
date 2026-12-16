# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project
adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] — 2026-08-12

Initial release.

### Added

- Defensive PE parser (`src/pe.c`): DOS/NT/optional headers, section table,
  import, delay-import and export directories, with bounds-checked RVA→offset
  translation. Reads untrusted bytes without ever casting a struct over them.
- Curated Windows API behaviour database (`src/apidb.c`): 130+ functions mapped
  to a category, a severity, a MITRE ATT&CK technique, and a one-line note.
- Capability composition engine (`src/rules.c`): 21 higher-order behaviours
  (injection, hollowing, persistence, anti-analysis, keylogging, ransomware
  shape, C2, and more), each carrying the imports that triggered it as evidence.
- Text and JSON reports, both sanitising control characters out of untrusted
  names. `--min`, `--all`, `--strict`, `--json`, colour control.
- Portable pure-C11 build (gcc/clang/MinGW), zero dependencies.
- Unit tests, a hostile-input fuzz pass, and a CLI integration test against a
  harmless compiled fixture.

[Unreleased]: https://github.com/hamodywe/imprint/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/hamodywe/imprint/releases/tag/v0.1.0
