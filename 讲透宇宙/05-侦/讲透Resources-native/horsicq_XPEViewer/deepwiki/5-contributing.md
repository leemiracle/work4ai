<!-- source: DeepWiki mcp.deepwiki.com · repo horsicq/XPEViewer · page 5 Contributing · fetched 2026-11-16 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/builder.yml](.github/workflows/builder.yml)
- [README.md](README.md)
- [THANKS.md](THANKS.md)
- [images/thanks/AdamHenault.json](images/thanks/AdamHenault.json)
- [images/thanks/AdamHenault.png](images/thanks/AdamHenault.png)
- [images/thanks/DavClark.json](images/thanks/DavClark.json)
- [images/thanks/DavClark.png](images/thanks/DavClark.png)
- [images/thanks/IntegralTech.json](images/thanks/IntegralTech.json)
- [images/thanks/IntegralTech.png](images/thanks/IntegralTech.png)

</details>



This page covers how to participate in the XPEViewer project: submitting translations, understanding how contributor acknowledgments are structured, and finding communication channels. For building the project from source, see [Build System](#4). For an overview of submodule organization, see [Submodule Organization](#2.1).

---

## Translation

XPEViewer's UI strings are managed through the `XTranslation` submodule (documented as part of [Application Infrastructure](#2.6)). Translation contributions are accepted via the GitLocalize platform, which synchronizes translated strings back into the `XTranslation` repository as pull requests.

The `README.md` includes a GitLocalize status badge linking to project repo `4736`:

[README.md:4]()

### Contribution Workflow

**Translation contribution pipeline:**

```mermaid
flowchart LR
    Contributor["Contributor"]
    GitLocalize["GitLocalize\n(gitlocalize.com/repo/4736)"]
    XTranslation_repo["XTranslation\n(GitHub submodule)"]
    QM_files[".qm files\n(compiled Qt translations)"]
    XOptions_cls["XOptions\n(locale setting)"]
    GuiMainWindow_cls["GuiMainWindow\n(QTranslator applied at startup)"]

    Contributor -->|"translate via web UI"| GitLocalize
    GitLocalize -->|"automated pull request"| XTranslation_repo
    XTranslation_repo -->|"compiled by Qt tools"| QM_files
    QM_files --> XOptions_cls
    XOptions_cls --> GuiMainWindow_cls
```

Sources: [README.md:4](), [README.md:13]()

### Steps to Contribute a Translation

1. Navigate to the `XTranslation` repository (linked from the GitLocalize badge in `README.md`).
2. Use the GitLocalize web interface to add or update strings for your target language.
3. GitLocalize automatically submits a pull request to `XTranslation`.
4. Once merged, the translation becomes available in subsequent XPEViewer builds.

No local build environment is required to contribute translations.

Sources: [README.md:13]()

---

## Project Resources

The primary channels for bug reports and feature requests are the GitHub issue tracker and the project's release page.

| Resource | Reference |
|---|---|
| Binary downloads | GitHub Releases (`release_version.txt` sets the tag) |
| Run instructions | `docs/RUN.md` |
| Build instructions | `docs/BUILD.md` |
| Changelog | `changelog.txt` |
| Translation | `XTranslation` via GitLocalize |
| Donation | PayPal link in `README.md` badge |

Sources: [README.md:1-13]()

---

## Contributor Acknowledgments

Past contributors are listed in `THANKS.md` as an HTML table with avatar images. Each contributor's metadata is stored as a JSON file under `images/thanks/`, following a shared schema.

### Contributor Record Schema

Each entry under `images/thanks/` is a pair of files:

- `<Name>.json` — structured metadata
- `<Name>.png` — avatar image

Example from `images/thanks/AdamHenault.json`:

```
{
    "data": {
        "name": "Adam Henault",
        "website": "http://adamhlt.com/",
        "github": "adamhlt",
        "twitter": "",
        "avatar": "AdamHenault.png"
    }
}
```

**Contributor record structure (code entities):**

```mermaid
graph TD
    ThanksDir["images/thanks/"]
    JSON["NameHere.json\n(name, website, github, twitter, avatar)"]
    PNG["NameHere.png\n(avatar image)"]
    THANKS_MD["THANKS.md\n(rendered as HTML table)"]

    ThanksDir --> JSON
    ThanksDir --> PNG
    JSON -->|"name and links"| THANKS_MD
    PNG -->|"img src attribute"| THANKS_MD
```

Sources: [images/thanks/AdamHenault.json:1-9](), [images/thanks/DavClark.json:1-9](), [images/thanks/IntegralTech.json:1-9](), [THANKS.md:1-20]()

### Acknowledged Contributors

The following individuals and organizations are listed in `THANKS.md`:

| Name | GitHub Handle |
|---|---|
| Adam Henault | `adamhlt` |
| Adric Net | `adricnet` |
| Ali Hadi | `ashemery` |
| Anderson Leite | `buzzer-re` |
| Christopher Layne | `clayne` |
| Dan0xE | `Dan0xE` |
| Dav Clark | `davclark` |
| David Zimmer | `dzzie` |
| Duncan Ogilvie | `mrexodia` |
| elastic | `elastic` |
| Fernando Mercês | `merces` |
| Filip Navara | `filipnavara` |
| fr0zenbag | `fr0zenbag` |
| FrenchYeti | `FrenchYeti` |
| Gilad Reich | `giladreich` |
| Adam (Hexacorn) | — |
| Derick Estrada | `hmstk` |
| Integral-Tech | `Integral-Tech` |
| Jason Jack Tan | `Perthys` |
| Jiří Vinopal | — |
| João Vitor | `keowu` |
| Leandro Fróes | `leandrofroes` |
| misonothx | `miso-xyz` |
| miT231-spec | `miT231-spec` |
| phithon | `phith0n` |
| Robert Musser | `rmusser01` |
| sapdragon | `sapdragon` |
| SpriteOvO | `SpriteOvO` |
| Xylit0l | `Xyl2k` |

Sources: [THANKS.md:1-412]()

---

## Special Thanks

`README.md` lists **PELock Software Protection & Reverse Engineering** as a special acknowledgment outside of the standard `THANKS.md` contributor table.

Sources: [README.md:25-28]()