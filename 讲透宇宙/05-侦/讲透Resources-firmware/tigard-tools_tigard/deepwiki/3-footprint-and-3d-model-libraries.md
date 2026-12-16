<!-- source: DeepWiki mcp.deepwiki.com · repo tigard-tools/tigard · page 3 Footprint and 3D Model Libraries · fetched 2026-11-16 -->

# Footprint and 3D Model Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tigard-render.png](tigard-render.png)
- [tigard.3dshapes/PinHeader_1x09_P2.54mm_Vertical_orange.wrl](tigard.3dshapes/PinHeader_1x09_P2.54mm_Vertical_orange.wrl)
- [tigard.pretty/PinHeader_2x07_P1.27mm_Vertical_SMD.kicad_mod](tigard.pretty/PinHeader_2x07_P1.27mm_Vertical_SMD.kicad_mod)
- [tigard.pretty/Tigard_Logo.kicad_mod](tigard.pretty/Tigard_Logo.kicad_mod)

</details>



## Purpose and Scope

This page provides a high-level overview of the physical footprint libraries (`tigard.pretty`) and 3D model libraries (`tigard.3dshapes`) used in the Tigard hardware repository. It outlines the standardization conventions for component naming, layer utilization (`F.Cu`, `F.SilkS`, `F.CrtYd`), courtyard definitions, and 3D model associations. 

As a parent page, it summarizes the core libraries and links to detailed child pages covering specific connector, IC, and branding assets.

Sources: [tigard.pretty/PinHeader_2x07_P1.27mm_Vertical_SMD.kicad_mod:1-99](), [tigard.3dshapes/PinHeader_1x09_P2.54mm_Vertical_orange.wrl:1-31]()

---

## Library Organization and Conventions

The Tigard project maintains its physical layout footprints within the `tigard.pretty` directory and corresponding mechanical 3D assets in `tigard.3dshapes`. Footprints adhere to KiCad standards combined with custom project requirements, utilizing explicit courtyard boundaries (`F.CrtYd`) for collision checking and user layers (`Eco1.User`) for specialized alignment markers.

```mermaid
graph TD
  Root["tigard (Repo Root)"] --> Pretty["tigard.pretty (Footprints)"]
  Root --> Shapes["tigard.3dshapes (Models)"]
  
  Pretty --> ModConnectors["PinHeader & USB-C .kicad_mod"]
  Pretty --> ModICs["VQFN, SOT-23 & Switches .kicad_mod"]
  Pretty --> ModLogos["Tigard_Logo & OSHW .kicad_mod"]

  Shapes --> WrlConnectors["PinHeader_1x09_orange.wrl"]
  Shapes --> WrlStep["Connector_USB_C_ST_ZX62-B-5PA STEP/WRL"]

  subgraph "Code Entity Space"
    ModConnectors
    ModICs
    ModLogos
    WrlConnectors
    WrlStep
  end
```
Sources: [tigard.pretty/PinHeader_2x07_P1.27mm_Vertical_SMD.kicad_mod:1-99](), [tigard.3dshapes/PinHeader_1x09_P2.54mm_Vertical_orange.wrl:1-31](), [tigard.pretty/Tigard_Logo.kicad_mod:1-45]()

---

## Connector and Header Footprints

The interface headers and USB receptacles responsible for target communication and power delivery are defined in `tigard.pretty` and linked to their respective STEP/VRML 3D shapes. This includes surface-mount pin headers (such as 1x08, 1x09, 2x04, 2x05, and 2x07 SMD configurations) and the USB-C receptacle footprint.

For details, see [Connector and Header Footprints](#3.1).

```mermaid
graph TD
  NaturalPinHeader["Target & Logic Analyzer Headers"] --> FileMod1["PinHeader_2x07_P1.27mm_Vertical_SMD.kicad_mod"]
  FileMod1 --> ModelRef["${KISYS3DMOD}/Connector_PinHeader_1.27mm.3dshapes/..."]

  Sources["Sources"] --> FileMod1
  Sources --> ModelRef
```
Sources: [tigard.pretty/PinHeader_2x07_P1.27mm_Vertical_SMD.kicad_mod:1-99]()

---

## IC, Passive and Switch Footprints

Active components, power regulation passives, and configuration switches utilize specialized footprints. This encompasses the FT2232HQ VQFN-RHL-24 package with thermal vias, AP7365 LDOs in SOT-23 variants, resistor arrays, and multi-position switches like the ALPS DP4T and CuK DPDT mode/voltage selectors.

For details, see [IC, Passive and Switch Footprints](#3.2).

Sources: [tigard.pretty/PinHeader_2x07_P1.27mm_Vertical_SMD.kicad_mod:1-99]()

---

## Branding, Silkscreen and 3D Assets

Custom aesthetic and regulatory markings are embedded as copper and silkscreen footprints in the repository. These include the `Tigard_Logo`, the Securing Hardware emblem, OSHW compliance symbols, colored 3D models (such as `PinHeader_1x09_P2.54mm_Vertical_orange.wrl`), and board render outputs.

For details, see [Branding, Silkscreen and 3D Assets](#3.3).

```mermaid
graph TD
  LogoAsset["Tigard Logo Asset"] --> ModLogo["Tigard_Logo.kicad_mod"]
  ColorModel["Orange Pin Header Model"] --> WrlLogo["PinHeader_1x09_P2.54mm_Vertical_orange.wrl"]

  subgraph "Code Entity Space"
    ModLogo
    WrlLogo
  end
```
Sources: [tigard.pretty/Tigard_Logo.kicad_mod:1-45](), [tigard.3dshapes/PinHeader_1x09_P2.54mm_Vertical_orange.wrl:1-31]()

---

