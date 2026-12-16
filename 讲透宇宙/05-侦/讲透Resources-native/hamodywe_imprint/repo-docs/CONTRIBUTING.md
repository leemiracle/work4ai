# Contributing to imprint

Thanks for considering a contribution. The two things that keep this tool
trustworthy:

## 1. Every claim is checkable

An API database entry is a factual claim about what a Windows function does. It
must be checkable against Microsoft's documentation — not folklore. When you add
one, include the category, a severity, the MITRE ATT&CK technique it most often
serves, and a one-line note that would survive a reviewer opening the docs page.

## 2. Capability composition, not single-API alarms

The value of `imprint` is that it composes imports into behaviour. A rule that
fires on a single common API (`OpenProcess`, say) is noise. A rule fires when a
*combination* is present that a benign program rarely has, and it records the
imports that triggered it as evidence. Every new rule ships with a test — both a
positive case and, where it matters, a negative one proving it does not fire on a
benign import set.

## Adding an API

Edit `src/apidb.c`. Keep the canonical name A/W-suffix-stripped (store
`CreateFile`, not `CreateFileW`). Pick the right category from `apidb.h`.

## Adding a capability

Edit `src/rules.c`. Use `any_of(...)` / `has(...)` to gather evidence, and
`push(...)` when the predicate holds. Add a test in `test/test.c` with a
synthetic import set.

## Build and test

```bash
make          # build ./imprint
make test     # unit tests + hostile-input pass (+ CLI integration on Windows)
```

Sources compile clean under `-Wall -Wextra -Wconversion` on gcc/clang/MinGW and
are MSVC-friendly. Please keep them warning-free.

## Commit style

[Conventional Commits](https://www.conventionalcommits.org/): `type(scope): subject`,
imperative, lowercase, no trailing period. The body explains *why*.

```
feat(apidb): add BCryptGenRandom and DPAPI credential APIs
fix(pe): cap delay-import descriptors to avoid a crafted infinite loop
```
