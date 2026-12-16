# Contributing

Thanks for looking under the hood. Two kinds of contributions are useful here:
corrections to a spec sheet, and bug reports on a tool.

## Reporting a spec error

Every sheet in `docs/formats/` claims a validation scope (e.g. "exact on all
18 303 `@FMN` chunks"). If a field does not behave as documented on a file you
have, open an issue with:

1. the sheet and the field (`fmn.md`, track entry `+0x4`);
2. the file name as it sits in the game archive (`ps2data/.../c1004_00.ca`);
3. what you read versus what the sheet says, with the raw bytes if possible.

Offsets in the sheets are always relative to the **chunk start** (the `@Fxx`
magic) unless the sheet says otherwise.

## Reporting a tool bug

Run the tool once more with the exact command line, and paste:

- the command, the Python version (`python --version`), and the OS;
- the full output or traceback;
- the input file name as above. Game files are Square Enix property: never
  attach them, name them.

## Proposing a fix

Pull requests are welcome. Keep them small and on one subject, and say what
you validated the change against (a single file, a directory, the whole
corpus). The tools carry no dependencies beyond the standard library (Pillow
only for PNG output) — please keep it that way.

## What this repository is not

It contains no game assets and redistributes none. The specs and tools let
you read your own legally-owned copy of the game.
