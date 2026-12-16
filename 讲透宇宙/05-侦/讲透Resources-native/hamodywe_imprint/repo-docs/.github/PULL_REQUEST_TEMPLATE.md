## What and why

Briefly: what this changes and the problem it solves.

## Checklist

- [ ] Every new API entry is a claim checkable against Microsoft's documentation
- [ ] Every new capability rule composes multiple imports (not a single-API alarm)
      and ships with a test — positive, and negative where it matters
- [ ] Builds clean under `-Wall -Wextra -Wconversion` on gcc/clang/MinGW
- [ ] `make test` passes (unit tests + hostile-input pass)
- [ ] Commits follow Conventional Commits
- [ ] README/docs updated if behaviour changed

## Notes for the reviewer
