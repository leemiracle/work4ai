# cocos2d-dumper

[![Tests](https://github.com/d1xus/cocos2d-dumper/actions/workflows/tests.yml/badge.svg)](https://github.com/d1xus/cocos2d-dumper/actions/workflows/tests.yml)

`cocos2d-dumper` extracts defined function symbols from an ELF shared library
and demangles C++ names when possible. It is useful for inspecting unstripped
cocos2d-x binaries and other native libraries.

The tool reads symbols only. It does not execute the target binary, recover
function bodies, or bypass stripped symbol tables.

## Requirements

- Python 3.9 or newer
- GNU binutils (`readelf` and `c++filt`)

On Debian or Ubuntu, install binutils explicitly:

```bash
sudo apt-get install binutils
```

On Termux:

```bash
pkg install binutils
```

The script never installs packages or invokes `sudo` on its own.

## Usage

```bash
python3 dump.py path/to/libcocos2dcpp.so
```

Choose Russian status messages and a custom output path if needed:

```bash
python3 dump.py path/to/libcocos2dcpp.so ru --output symbols.txt
```

Example output:

```text
# Demangled ELF function symbol map
# Addresses are ELF symbol values, not runtime addresses.

0xf12f68 SoldierController::addBodyShape()
0xf13054 SoldierController::getMove()
0xf13860 SoldierController::setAlive(bool)
```

Addresses are values reported by the ELF symbol table. Address-space layout
randomization and module loading can change runtime addresses.

## Limitations

- Stripped binaries may contain few or no usable function symbols.
- Symbol names do not include reliable C++ return types.
- C function names remain unchanged; C++ names are demangled by `c++filt`.
- A qualified name can represent a class member or a namespace function;
  symbol tables do not reliably distinguish them.
- The output is a symbol report, not a compilable SDK or header.

The output is written atomically, and the command refuses an output path that
refers to the input ELF. Each binutils process has a configurable timeout:

```bash
python3 dump.py library.so --timeout 300
```

Only inspect software you own or are authorized to analyze.

## Development

Run the standard-library test suite:

```bash
python -m unittest discover -s tests -v
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for contribution guidelines.

## License

MIT. See [LICENSE](LICENSE).
