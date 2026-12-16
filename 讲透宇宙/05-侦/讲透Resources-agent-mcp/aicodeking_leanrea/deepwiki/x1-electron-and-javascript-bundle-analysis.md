<!-- source: DeepWiki mcp.deepwiki.com · repo aicodeking/leanrea · extra page Electron and JavaScript Bundle Analysis · fetched 2026-11-16 -->

# Electron and JavaScript Bundle Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [leanrea/SKILL.md](leanrea/SKILL.md)

</details>



This page details the specialized fast-path commands and analytical workflows for reverse engineering Electron applications and complex JavaScript bundles using local command-line utilities. It covers ASAR archive extraction, IPC channel sweeping, `contextBridge` surface auditing, Electron fuses verification, and sourcemap reconstruction.

Sources: [leanrea/SKILL.md:27-39]()

---

## ASAR Extraction and Manifest Parsing

Electron applications package their source code into ASAR (Atom Shell Archive) format archives, typically located at `Contents/Resources/app.asar` inside macOS application bundles or `resources/app.asar` on Linux and Windows. Because standard file utilities cannot parse ASAR archives directly without mounting, the extraction workflow utilizes `@electron/asar` via `npx` to materialize the archive into a temporary workspace.

```sh
A=./app.asar; X=$TMPDIR/re/asar; rm -rf $X; npx -y @electron/asar extract $A $X && jq '{name,version,main}' $X/package.json; find $X -path '*/node_modules' -prune -o -type f \( -name '*.js' -o -name '*.node' \) -print | head -60; ls ${A}.unpacked/node_modules 2>/dev/null; rg -uu -l --glob '!node_modules' 'exposeInMainWorld' $X
```

Key operational steps in this phase:
- **Archive Extraction**: Extracts the `.asar` payload to `$TMPDIR/re/asar` without requiring manual unpacking scripts [leanrea/SKILL.md:29]().
- **Manifest Inspection**: Parses `package.json` using `jq` to extract the application name, version, and entry point (`main`) [leanrea/SKILL.md:29]().
- **Native Addon Location**: Checks for binary Node.js native addons (`.node`) inside `${A}.unpacked/node_modules`, which are excluded from the main ASAR archive due to execution requirements [leanrea/SKILL.md:29]().

```mermaid
title "Electron Artifact Extraction and Inspection Flow"
graph TD
    AppAsar["app.asar"] --> AsarExtract["npx @electron/asar extract"]
    AsarExtract --> TargetDir["$TMPDIR/re/asar"]
    TargetDir --> PkgJson["package.json"]
    PkgJson --> JqParser["jq '{name,version,main}'"]
    TargetDir --> UnpackedDir["app.asar.unpacked/node_modules"]
    TargetDir --> FileInventory["find JS and .node files"]
    
    Sources: [leanrea/SKILL.md:27-30]()
```

Sources: [leanrea/SKILL.md:27-30]()

---

## IPC Channel Sweeps and Security Surface

Electron's security model relies heavily on the isolation boundary between the main process and renderer processes. Auditing the inter-process communication (IPC) surface requires scanning the codebase for specific bindings, preload scripts, and exposed APIs.

The surface scanner executes an un-ignored recursive grep (`rg -uu`) across the extracted bundle, excluding dependency directories like `node_modules`:

```sh
rg -n -o '.{0,120}(ipcMain\.(handle|handleOnce|on|once)|ipcRenderer\.(invoke|send|sendSync|on)|contextBridge\.exposeIn(Main|Isolated)World|webPreferences|preload:|nodeIntegration|contextIsolation|sandbox|\.node\b).{0,160}' -uu X --glob '!node_modules'
```

For applications utilizing custom wrapper abstractions that obfuscate raw IPC channel names, an additional pattern match targets string literals within the main entry point:

```sh
rg -uu -o '"[a-z]+:[a-z0-9:-]+"' X/<main> | sort -u
```

```mermaid
title "IPC and Security Surface Code Entity Mapping"
graph TD
    Codebase["$TMPDIR/re/asar"] --> RgSearch["rg -uu --glob '!node_modules'"]
    RgSearch --> IpcMainAPI["ipcMain.handle / ipcMain.on"]
    RgSearch --> IpcRendererAPI["ipcRenderer.invoke / ipcRenderer.send"]
    RgSearch --> ContextBridgeAPI["contextBridge.exposeInMainWorld"]
    RgSearch --> WebPrefs["webPreferences / contextIsolation / nodeIntegration"]
    RgSearch --> CustomWrappers["rg -uu -o '[a-z]+:[a-z0-9:-]+'"]
    
    Sources: [leanrea/SKILL.md:38]()
```

Sources: [leanrea/SKILL.md:38]()

---

## Electron Fuses Inspection

Electron fuses are binary flags embedded within the Electron binary (`Electron Framework` or the app executable) that enable or disable specific security features and runtime behaviors (e.g., Node.js integration via CLI flags, run-as-node capabilities, and snapshot validation) at compile or packaging time.

To inspect the fuse states of a target macOS application bundle without launching it, the analysis command invokes the official fuses utility:

```sh
npx -y @electron/fuses read --app A.app
```

The output indicates whether critical hardening flags—such as `RunAsNode`, `EnableNodeOptions`, `EnableNodeCliInspectEnvironment`, and `GrantKeychainAccess`—are enabled or disabled, directly informing whether runtime debugging flags like `--inspect` can be attached to the target binary [leanrea/SKILL.md:55]().

Sources: [leanrea/SKILL.md:38,55]()

---

## JavaScript Bundles and Sourcemap Processing

Minified JavaScript bundles and Webpack artifacts obscure business logic through identifier mangling and code compaction. Reverse-engineering these files requires locating sourcemaps or applying structured pretty-printing techniques.

| Target / Artifact | Analytical Objective | Fastest Command / Recipe |
|---|---|---|
| Web Bundle with Sourcemap | Reconstruct original source tree | Locate `sourceMappingURL`, extract `sourcesContent` via `jq -r '.sources[]'` [leanrea/SKILL.md:39]() |
| Webpack Build | Identify module boundaries and chunks | Grep for module IDs using `rg`, then slice context windows around hits [leanrea/SKILL.md:39]() |
| Minified Single File JS | Read control flow and logic | Pretty-print using `npx -y prettier --parser babel F > F.pretty.js`, followed by targeted line-range reads [leanrea/SKILL.md:39]() |

When dealing with large minified files, avoid viewing them in full via `cat`. Instead, slice needles across the bundle using bounded regex searches:

```sh
rg -uu -o --glob '!node_modules' '.{0,250}NEEDLE.{0,250}' $X | head -20
```

Sources: [leanrea/SKILL.md:31,39]()

---

