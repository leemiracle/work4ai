<!-- source: DeepWiki mcp.deepwiki.com · repo java-decompiler/jd-eclipse · page 4 Assets, Website and Legal · fetched 2026-11-16 -->

# Assets, Website and Legal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [src/website/img/install_anyway.png](src/website/img/install_anyway.png)
- [src/website/img/jd-eclipse.png](src/website/img/jd-eclipse.png)

</details>



## Purpose and Scope

This section provides a high-level overview of the non-code resources associated with the `jd-eclipse` codebase. This encompasses visual assets such as plug-in branding icons and website illustrations (including installation walkthroughs and logos), as well as legal governance files like the GNU General Public License (`LICENSE`) and source code attribution headers. 

As a parent page, this document outlines the organization of non-code resources. For comprehensive technical breakdowns, see the child pages:
- For plug-in icon bindings and website image assets, see [Icons and Website Images](#4.1).
- For licensing terms, GPLv3 compliance, and copyright headers, see [Licensing and Attribution](#4.2).

---

## Plug-In Icons and Website Graphics

The user-facing presentation of `jd-eclipse` relies on a set of static graphic assets. Within the Eclipse plug-in project, small-form bitmaps (`jd_16.png` and `jd_32.png`) provide visual identification inside the Eclipse runtime environment, referenced by descriptors such as `plugin.xml` and `about.ini`. 

Additionally, the project repository maintains a set of website and documentation assets under `src/website/img/`. These include branding banners like `src/website/img/jd-eclipse.png` and user-guide captures like `src/website/img/install_anyway.png`, which illustrates the Eclipse unsigned-plug-in security warning during manual update-site installations.

```mermaid
graph TD
    A["User Interface Branding"] --> B["plugin.xml"]
    A --> C["about.ini"]
    B --> D["jd_16.png"]
    B --> E["jd_32.png"]
    C --> E
    F["Documentation Website"] --> G["src/website/img/jd-eclipse.png"]
    F --> H["src/website/img/install_anyway.png"]
```
*Figure 4.1: Mapping between visual asset files and Eclipse configuration references.*

Sources: `src/website/img/jd-eclipse.png:1-202` [src/website/img/jd-eclipse.png](), `src/website/img/install_anyway.png:1-18` [src/website/img/install_anyway.png]()

For details, see [Icons and Website Images](#4.1).

---

## Licensing, Copyrights, and Attribution

`jd-eclipse` is distributed as free open-source software governed by the GNU General Public License Version 3 (GPLv3). The root `LICENSE` file outlines the fundamental copyleft terms, user freedoms, and warranty disclaimers associated with the software distribution. 

Code attribution is maintained through standard copyright notices and header blocks embedded across the Java source files within `org.jd.ide.eclipse.plugin`, ensuring compliance with upstream dependencies and third-party code integration standards.

```mermaid
graph TD
    L["Legal Framework"] --> M["LICENSE"]
    L --> N["Source Code Attribution"]
    M --> O["GPLv3 Terms and Conditions"]
    N --> P["Per-File Copyright Headers"]
    P --> Q["org.jd.ide.eclipse.plugin Classes"]
```
*Figure 4.2: Legal governance structure mapping the root license to source code compliance.*

Sources: `LICENSE:1-139` [LICENSE]()

For details, see [Licensing and Attribution](#4.2).

---

