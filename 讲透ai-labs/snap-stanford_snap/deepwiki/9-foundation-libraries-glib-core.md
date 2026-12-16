<!-- source: DeepWiki mcp.deepwiki.com · repo snap-stanford/snap · page 9 Foundation Libraries (glib-core) · fetched 2026-11-19 -->

# Foundation Libraries (glib-core)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/SnapExamples-VS10.sln](examples/SnapExamples-VS10.sln)
- [examples/cascadegen/stdafx.cpp](examples/cascadegen/stdafx.cpp)
- [examples/cascadegen/stdafx.h](examples/cascadegen/stdafx.h)
- [examples/cascadegen/targetver.h](examples/cascadegen/targetver.h)
- [examples/coda/coda.vcxproj](examples/coda/coda.vcxproj)
- [examples/flows/Makefile.ex](examples/flows/Makefile.ex)
- [examples/flows/ReadMe.txt](examples/flows/ReadMe.txt)
- [examples/flows/flows.cpp](examples/flows/flows.cpp)
- [examples/flows/small_sample.txt](examples/flows/small_sample.txt)
- [examples/infopath/infopath.vcxproj](examples/infopath/infopath.vcxproj)
- [examples/testgraph/testgraph.vcxproj](examples/testgraph/testgraph.vcxproj)
- [glib-adv/dmoz.cpp](glib-adv/dmoz.cpp)
- [glib-core/base.cpp](glib-core/base.cpp)
- [glib-core/base.h](glib-core/base.h)
- [glib-core/bd.cpp](glib-core/bd.cpp)
- [glib-core/doc/ds.h.txt](glib-core/doc/ds.h.txt)
- [glib-core/dt.cpp](glib-core/dt.cpp)
- [glib-core/dt.h](glib-core/dt.h)
- [glib-core/gnuplot.cpp](glib-core/gnuplot.cpp)
- [glib-core/gnuplot.h](glib-core/gnuplot.h)
- [glib-core/hashmp.h](glib-core/hashmp.h)
- [glib-core/http.h](glib-core/http.h)
- [glib-core/json.cpp](glib-core/json.cpp)
- [glib-core/json.h](glib-core/json.h)
- [glib-core/os.cpp](glib-core/os.cpp)
- [glib-core/os.h](glib-core/os.h)
- [glib-core/ssmp.cpp](glib-core/ssmp.cpp)
- [glib-core/ssmp.h](glib-core/ssmp.h)
- [glib-core/tm.cpp](glib-core/tm.cpp)
- [glib-core/tm.h](glib-core/tm.h)
- [glib-core/unicode.cpp](glib-core/unicode.cpp)
- [glib-core/unicode.h](glib-core/unicode.h)
- [glib-core/unicodestring.cpp](glib-core/unicodestring.cpp)
- [glib-core/url.cpp](glib-core/url.cpp)
- [glib-core/url.h](glib-core/url.h)
- [glib-core/ut.h](glib-core/ut.h)
- [glib-core/xmath.cpp](glib-core/xmath.cpp)
- [glib-core/xmath.h](glib-core/xmath.h)
- [glib-core/zipfl.cpp](glib-core/zipfl.cpp)
- [glib-core/zipfl.h](glib-core/zipfl.h)
- [snap-adv/cascdynetinf.cpp](snap-adv/cascdynetinf.cpp)
- [snap-adv/mag.cpp](snap-adv/mag.cpp)
- [snap-core/alg.h](snap-core/alg.h)
- [snap-core/bignet.h](snap-core/bignet.h)
- [snap-core/doc/flow.cpp.txt](snap-core/doc/flow.cpp.txt)
- [snap-core/doc/flow.h.txt](snap-core/doc/flow.h.txt)
- [snap-core/doc/ghash.h.txt](snap-core/doc/ghash.h.txt)
- [snap-core/doc/util.h.txt](snap-core/doc/util.h.txt)
- [snap-core/flow.cpp](snap-core/flow.cpp)
- [snap-core/flow.h](snap-core/flow.h)
- [snap-core/ghash.cpp](snap-core/ghash.cpp)
- [snap-core/ghash.h](snap-core/ghash.h)
- [snap-core/util.cpp](snap-core/util.cpp)
- [snap-core/util.h](snap-core/util.h)
- [test/flow/small_sample.txt](test/flow/small_sample.txt)
- [test/test-alg.cpp](test/test-alg.cpp)
- [test/test-flow.cpp](test/test-flow.cpp)
- [tutorials/demo-TSsParser.cpp](tutorials/demo-TSsParser.cpp)
- [tutorials/demo-alg.cpp](tutorials/demo-alg.cpp)
- [tutorials/parser/TestData.zip](tutorials/parser/TestData.zip)

</details>



## Purpose and Scope

`glib-core` is the foundational utility layer that all other SNAP subsystems build upon. It provides primitive types, containers, I/O streams, mathematical utilities, time handling, string processing, compression support, and plotting capabilities. No component of `snap-core`, `snap-adv`, or `snap-exp` compiles without it.

This page is an overview of the modules in `glib-core`. For detailed documentation on each area:
- Data structures (vectors, hash maps): see [Core Data Structures](#9.1)
- String and memory primitives: see [Strings, Memory, and Random Numbers](#9.2)
- Math and statistics: see [Mathematical and Statistical Utilities](#9.3)
- File I/O, parsing, and compression: see [File I/O, Parsing, and Compression](#9.4)
- Gnuplot integration: see [Plotting with Gnuplot](#9.5)
- Time, Unicode, OS, and JSON: see [System Utilities: Time, Unicode, OS, and JSON](#9.6)
- Linear algebra: see [Linear Algebra](#9.7)

---

## Role in the Repository

All SNAP layers include `glib-core/base.h`, which is the single umbrella header. It transitively brings in every `glib-core` module via a fixed, ordered set of `#include` directives.

**Dependency diagram: glib-core's place in SNAP**

```mermaid
graph TD
  A["snap-adv / snap-exp"] --> B["snap-core"]
  B --> C["glib-core/base.h"]
  C --> D["bd.h (assertions, base defs)"]
  C --> E["fl.h (TSIn / TSOut streams)"]
  C --> F["dt.h (TStr, TChA, TMem, TRnd)"]
  C --> G["ds.h (TVec, TVecPool)"]
  C --> H["hash.h / hashmp.h (THash, THashMP)"]
  C --> I["xmath.h (TMath, TSpecFunc)"]
  C --> J["tm.h (TSecTm, TTm)"]
  C --> K["ss.h / ssmp.h (TSsParser)"]
  C --> L["zipfl.h (TZipIn, TZipOut)"]
  C --> M["unicode.h (TUniCodec)"]
  C --> N["json.h (TJsonVal)"]
  C --> O["os.h (TSysProc, TSysTm)"]
  C --> P["gnuplot.h (TGnuPlot)"]
```

Sources: [glib-core/base.h:1-218]()

---

## Module Summary

The table below maps each source file to the classes it defines and a brief description of its role.

| Header | Key Classes / Functions | Role |
|---|---|---|
| `bd.h` / `bd.cpp` | `Assert`, `IAssert`, `EAssert`, `ExeStop`, `TOnExeStop` | Platform detection macros, assertion macros, error logging |
| `fl.h` | `TSIn`, `TSOut`, `TFIn`, `TFOut`, `TMIn`, `TMOut` | Abstract byte-stream I/O interfaces; file and memory stream implementations |
| `dt.h` / `dt.cpp` | `TRnd`, `TMem`, `TChA`, `TStr`, `TRStr`, `TStrPool`, `TStrPool64`, `TNum<>` | Core data types: RNG, raw buffers, mutable char array, ref-counted string, string pool |
| `ds.h` | `TVec<>`, `TVecPool<>` | Dynamic array (vector) and pooled vector allocator |
| `hash.h` | `THash<>`, `THashSet<>` | Open-addressing hash map and hash set |
| `hashmp.h` | `THashMP<>` | Thread-safe (GCC atomic) hash map |
| `xmath.h` / `xmath.cpp` | `TMath`, `TSpecFunc`, `TMom`, `TCorr`, `TStatTest`, `TLinReg`, `TSvd`, `THist` | Math constants, special functions (Gamma, Beta), statistical moments, regression |
| `tm.h` / `tm.cpp` | `TSecTm`, `TTm`, `TTmInfo`, `TTmProfiler`, `TJulianDate` | Unix-epoch second timestamps, structured time, profiling timers |
| `ss.h` | `TSsParser` | Delimited-file (CSV/TSV/whitespace) line parser |
| `ssmp.h` | `TSsParserMP` | Parallel multi-threaded variant of `TSsParser` |
| `zipfl.h` / `zipfl.cpp` | `TZipIn`, `TZipOut` | Compressed file streams via external 7-Zip process |
| `unicode.h` | `TUniCodec` | UTF-8 and UTF-16 encoder/decoder |
| `json.h` / `json.cpp` | `TJsonVal` | JSON value tree: parse, navigate, and serialise JSON |
| `os.h` / `os.cpp` | `TSysProc`, `TSysTm` | Process control, sleep, performance timer ticks |
| `gnuplot.h` / `gnuplot.cpp` | `TGnuPlot`, `TGUtil` | Generate gnuplot scripts, produce PNG/EPS output, data transformations |
| `linalg.h` | `TFltVV`, `TLinAlg`, `TFullMatrix` | Dense matrix ops, sparse vector ops, SVD |

Sources: [glib-core/base.h:179-218](), [glib-core/dt.h:1-900](), [glib-core/gnuplot.h:1-201](), [glib-core/zipfl.h:1-100](), [glib-core/tm.h:1-300](), [glib-core/xmath.h:1-50](), [glib-core/hashmp.h:1-50]()

---

## Key Class Map

**Diagram: Natural language concepts → glib-core class names**

```mermaid
graph LR
  RNG["Random number generation"] --> TRnd["TRnd (dt.h)"]
  RawBuffer["Raw byte buffer"] --> TMem["TMem (dt.h)"]
  MutableStr["Mutable C-string"] --> TChA["TChA (dt.h)"]
  ImmutableStr["Ref-counted string"] --> TStr["TStr (dt.h)"]
  StringPool["String intern pool"] --> TStrPool["TStrPool / TStrPool64 (dt.h)"]
  DynamicArray["Dynamic array"] --> TVec["TVec<TVal,TSizeTy> (ds.h)"]
  HashMap["Hash map"] --> THash["THash<TKey,TDat> (hash.h)"]
  ParallelMap["Thread-safe hash map"] --> THashMP["THashMP<TKey,TDat> (hashmp.h)"]
  FileRead["File input stream"] --> TFIn["TFIn (fl.h)"]
  FileWrite["File output stream"] --> TFOut["TFOut (fl.h)"]
  MemRead["Memory input stream"] --> TMIn["TMIn (fl.h)"]
  CompressedRead["Compressed file read"] --> TZipIn["TZipIn (zipfl.h)"]
  CompressedWrite["Compressed file write"] --> TZipOut["TZipOut (zipfl.h)"]
  CSVParse["Delimited file parsing"] --> TSsParser["TSsParser (ss.h)"]
  Timestamp["Unix timestamp"] --> TSecTm["TSecTm (tm.h)"]
  StructuredTime["Structured date/time"] --> TTm["TTm (tm.h)"]
  MathConst["Math constants"] --> TMath["TMath (xmath.h)"]
  SpecFuncs["Gamma/Beta/etc."] --> TSpecFunc["TSpecFunc (xmath.h)"]
  Statistics["Statistical moments"] --> TMom["TMom (xmath.h)"]
  Plotting["Chart generation"] --> TGnuPlot["TGnuPlot (gnuplot.h)"]
  DataXform["CDF/CCDF/PDF/bins"] --> TGUtil["TGUtil (snap-core/util.h)"]
  UTF["UTF-8/UTF-16 codec"] --> TUniCodec["TUniCodec (unicode.h)"]
  JSON["JSON parsing"] --> TJsonVal["TJsonVal (json.h)"]
  OSProcess["OS process/timing"] --> TSysProc["TSysProc / TSysTm (os.h)"]
```

Sources: [glib-core/dt.h:1-900](), [glib-core/gnuplot.h:1-60](), [glib-core/zipfl.h:1-65](), [glib-core/tm.h:1-100](), [glib-core/xmath.h:1-50](), [glib-core/hashmp.h:1-50]()

---

## Module Detail Summaries

### Assertions and Platform Detection (`bd.h`, `bd.cpp`)

`bd.h` is included first by every other module. It defines:
- Platform macros: `GLib_WIN`, `GLib_UNIX`, `GLib_LINUX`, `GLib_MACOSX`, `GLib_32Bit`, `GLib_64Bit`
- OpenMP detection: defines `USE_OPENMP` and `GCC_ATOMIC` when appropriate
- Assertion macros: `Assert`, `IAssert`, `EAssert`, `IAssertR`, `EAssertR`, `Fail`
- `ExeStop()` — prints an error message (and optionally logs to a `.Err` file) then calls `abort()` or `exit(1)`. On builds with `SW_NOABORT` (e.g. Snap.py), it throws `TExcept` instead.

Sources: [glib-core/base.h:6-47](), [glib-core/bd.cpp:86-141]()

---

### String and Memory Primitives (`dt.h`, `dt.cpp`)

Four classes cover most string/buffer needs:

| Class | Description |
|---|---|
| `TChA` | Mutable, null-terminated char array. `operator+=` appends; `Clr()` resets without freeing. |
| `TStr` | Immutable ref-counted string backed by `TRStr`. Copy is O(1). Supports `GetInt()`, `GetFlt()`, `Fmt()`, split/search, path manipulation. |
| `TMem` | Growable raw byte buffer with `AddBf()`, `GetSIn()` for in-place stream reading. |
| `TStrPool` | Contiguous arena allocator for C-strings; returns `uint` offsets. `TStrPool64` extends to 64-bit offsets. |

`TRnd` is also defined in `dt.h` and provides the random number generator used throughout the library. It implements a Park-Miller multiplicative LCG with distributions including uniform, normal (`GetNrmDev`), exponential (`GetExpDev`), Gamma, Poisson, Binomial, power-law (`GetPowerDev`), Rayleigh, and Weibull.

Sources: [glib-core/dt.h:10-73](), [glib-core/dt.h:77-154](), [glib-core/dt.h:200-318](), [glib-core/dt.h:407-696](), [glib-core/dt.cpp:1-222]()

---

### I/O Streams (`fl.h`)

All I/O in SNAP passes through abstract base classes `TSIn` (input) and `TSOut` (output). Concrete implementations:

| Class | Description |
|---|---|
| `TFIn` | Buffered file input |
| `TFOut` | Buffered file output |
| `TMIn` / `TMemIn` | Read from a `TMem` buffer |
| `TMOut` / `TMemOut` | Write to a `TMem` buffer |
| `TChAIn` | Read from a `TChA` |
| `TStrIn` | Read from a `TStr` |

Objects that support binary serialisation implement `Save(TSOut&)` and a `TSIn&`-taking constructor. This pattern is used by nearly every class in both `glib-core` and `snap-core`.

Sources: [glib-core/dt.h:157-198](), [glib-core/dt.h:320-342]()

---

### Containers (`ds.h`, `hash.h`, `hashmp.h`)

`TVec<TVal, TSizeTy>` is the primary dynamic array. It supports:
- Sorting (`Sort`, `SortCmp`), binary search (`SearchBin`), and shuffle
- Shared-memory loading (`LoadShM`)
- Pool-allocated variant `TVecPool` for bulk allocation of vectors

`THash<TKey, TDat, THashFunc>` is an open-addressing hash map using two hash codes for probing. Keys must implement `GetPrimHashCd()` and `GetSecHashCd()`.

`THashMP<TKey, TDat>` (defined in `hashmp.h`) is a GCC-atomic-based concurrent variant enabled only when `GCC_ATOMIC` is defined (i.e., on Linux/Mac with OpenMP). It uses segment locking for thread safety.

Sources: [glib-core/hashmp.h:1-50](), [glib-core/doc/ds.h.txt:1-50]()

---

### Mathematics (`xmath.h`, `xmath.cpp`)

| Class | Key Members |
|---|---|
| `TMath` | `Pi`, `E`, `LogOf2`; `Sqr`, `Mx`, `Mn`, `Sign`, `IsNan` |
| `TSpecFunc` | `Gamma`, `LnGamma`, `Beta`, `BetaI`, `ErF`, `ErFc`, `NormCdf`, `GammaCdf`, `PowerFit`, `LinearFit`, `LogFit`, `ExpFit` |
| `TMom` | Statistical moments: mean, variance, median, percentiles |
| `TCorr` | Pearson and Spearman correlation |
| `TStatTest` | Chi-square, T-test, Kolmogorov-Smirnov |
| `TLinReg` | Ordinary least-squares linear regression |
| `TSvd` | Singular value decomposition |
| `THist` | Fixed-bin and automatic histograms |

Sources: [glib-core/xmath.h:1-50](), [glib-core/xmath.cpp:1-50]()

---

### File Parsing (`ss.h`, `ssmp.h`)

`TSsParser` reads delimited text files line by line, splitting each line into fields. It supports whitespace (`ssfWhiteSep`), tab (`ssfTabSep`), comma (`ssfCommaSep`), and custom separators. Fields are accessed by index via `GetFld(int)`, with helpers `GetInt(int, int&)` and `GetFlt(int, double&)`.

`TSsParserMP` provides the same API but reads the file in parallel chunks using OpenMP, suitable for large files where single-threaded parsing is the bottleneck.

Sources: [glib-core/base.h:209-210]()

---

### Compressed File I/O (`zipfl.h`, `zipfl.cpp`)

`TZipIn` and `TZipOut` are `TSIn`/`TSOut` implementations that transparently decompress or compress via an external `7za` process piped to/from the stream. Supported extensions: `.gz`, `.7z`, `.rar`, `.zip`, `.cab`, `.arj`, `.bz2`.

The path to the 7-Zip executable is set via the static member `TZipIn::SevenZipPath` (defaults vary by platform: `/usr/bin` on Linux, `/usr/local/bin` on macOS, `C:\7Zip` on Windows).

`TZipIn::NewIfZip(FNm)` returns a `TZipIn` if the extension is a known archive format, or a plain `TFIn` otherwise — making it easy to write format-agnostic loading code.

Sources: [glib-core/zipfl.h:1-100](), [glib-core/zipfl.cpp:1-100]()

---

### Time Utilities (`tm.h`, `tm.cpp`)

| Class | Description |
|---|---|
| `TSecTm` | 32-bit seconds since Unix epoch (timezone-naive). Supports arithmetic, comparison, and formatting. |
| `TTm` | Structured date/time with year, month, day, hour, minute, second, millisecond fields. |
| `TTmInfo` | Static name tables for months and days-of-week in English and Slovenian. |
| `TTmUnit` | Enum for time-bucket granularities: `tmu1Sec` through `tmuYear`. |
| `TTmProfiler` | Named stopwatch for benchmarking code sections. |
| `TJulianDate` | Julian Day Number conversions. |

Sources: [glib-core/tm.h:1-200](), [glib-core/tm.cpp:1-50]()

---

### Unicode (`unicode.h`)

`TUniCodec` encodes and decodes UTF-8 and UTF-16 (LE/BE) byte sequences to/from vectors of Unicode code points (`TIntV`). Error handling is configurable via `TUnicodeErrorHandling`: `uehIgnore`, `uehThrow`, `uehReplace`, or `uehAbort`. The class is strict-mode configurable and handles BOM detection in UTF-16.

Sources: [glib-core/unicode.h:1-80]()

---

### JSON (`json.h`, `json.cpp`)

`TJsonVal` represents a JSON value as a tagged union: `jvtNull`, `jvtBool`, `jvtNum`, `jvtStr`, `jvtArr`, `jvtObj`. It supports:
- Parsing from a `TStr` via `TJsonVal::GetValFromStr()`
- Navigation: `GetArrVal(int)`, `GetObjKey(TStr)`, `IsObjKey(TStr)`
- Serialisation back to `TStr` via `TJsonVal::GetStrFromVal()`

Sources: [glib-core/json.cpp:1-50]()

---

### OS Utilities (`os.h`, `os.cpp`)

| Class | Description |
|---|---|
| `TSysProc` | `Sleep(MSecs)`, `GetExeFNm()`, `SetLowPriority()`, `ExeProc()` — cross-platform process control |
| `TSysTm` | `GetCurUniMSec()`, `GetPerfTimerTicks()` — high-resolution wall-clock timers used for RNG seeding and profiling |

Sources: [glib-core/os.cpp:1-50]()

---

### Plotting (`gnuplot.h`, `gnuplot.cpp`)

`TGnuPlot` wraps the gnuplot executable. The typical workflow:

1. Construct with file name stem: `TGnuPlot GP("output", "My Plot")`
2. Add data series: `GP.AddPlot(XYValV, gpwLinesPoints, "Series 1")`
3. Add curve fits: `GP.AddLinFit(seriesId)`, `GP.AddPwrFit(seriesId)`, `GP.AddLogFit(seriesId)`
4. Export: `GP.SavePng()` or `GP.SaveEps()`

Supported series types (`TGpSeriesTy`): `gpwLines`, `gpwPoints`, `gpwLinesPoints`, `gpwImpulses`, `gpwDots`, `gpwSteps`, `gpwBoxes`, `gpwErrBars`, `gpwFilledCurves`.

Scale types (`TGpScaleTy`): `gpsAuto`, `gpsLog`, `gpsLog10XY`, etc.

`TGUtil` (defined in `snap-core/util.h` but conceptually paired with plotting) provides `GetCdf`, `GetCCdf`, `GetPdf`, `Normalize`, and `MakeExpBins` for transforming data before plotting.

Sources: [glib-core/gnuplot.h:1-201](), [glib-core/gnuplot.cpp:1-200](), [snap-core/util.h:1-30]()

---

## Internal Include Order

`glib-core/base.h` includes its modules in a specific dependency order that must not be violated:

```mermaid
graph TD
  bd["bd.h"] --> fl["fl.h"]
  fl --> dt["dt.h"]
  dt --> ut["ut.h"]
  ut --> ds["ds.h"]
  ds --> bits["bits.h"]
  bits --> hash["hash.h"]
  hash --> hashmp["hashmp.h"]
  hashmp --> xml["xml.h"]
  xml --> xmath["xmath.h"]
  xmath --> xmlser["xmlser.h"]
  xmlser --> unicode["unicode.h"]
  unicode --> unicodestring["unicodestring.h"]
  unicodestring --> tm["tm.h"]
  tm --> shash["shash.h"]
  shash --> os["os.h"]
  os --> env["env.h"]
  env --> ss["ss.h"]
  ss --> ssmp["ssmp.h"]
  ssmp --> json["json.h"]
  json --> zipfl["zipfl.h"]
```

Sources: [glib-core/base.h:179-218]()

---

