<!-- source: DeepWiki mcp.deepwiki.com · repo gka/chroma.js · page 7 License and Credits · fetched 2026-11-19 -->

# License and Credits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [LICENSE](LICENSE)
- [docs/Makefile](docs/Makefile)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [readme.md](readme.md)
- [rollup.config.js](rollup.config.js)

</details>



This document provides comprehensive information about the licensing terms under which chroma.js is distributed and acknowledges the contributors and resources that have made the library possible. For information about the library's functionality and usage, see [Overview](#1).

## License Information

Chroma.js is distributed under dual licensing terms to accommodate both its core functionality and bundled resources.

```mermaid
flowchart TD
    subgraph "Chroma.js Licensing Structure"
        A["Main Project"] --> B["BSD 3-Clause License"]
        A --> C["Bundled Resources"]
        C --> D["ColorBrewer Palettes<br>Apache License 2.0"]
        C --> E["Named Colors<br>X11 Color Names"]
    end
```

Sources: [LICENSE:1-48](), [package.json:82]()

### Main License

Chroma.js is primarily released under the BSD 3-Clause License. This permissive license allows for:

- Redistribution and use in source and binary forms, with or without modification
- Redistribution in binary form must reproduce the copyright notice, conditions list, and disclaimer
- The name of the author (Gregor Aisch) may not be used to endorse derived products without specific permission

**Key Terms**: Free to use, modify, and distribute in both commercial and non-commercial applications, subject to proper attribution.

Sources: [LICENSE:1-28]()

### Bundled Resources Licenses

Chroma.js includes several external resources that carry their own licenses:

1. **ColorBrewer Palettes**: Color schemes from colorbrewer2.org, which are released under the Apache License 2.0
   - Copyright: Cynthia Brewer, Mark Harrower, and The Pennsylvania State University
   
2. **Named Colors**: Color definitions taken from X11 Color Names as defined in the W3C CSS3 Color specification
   - Referenced at http://www.w3.org/TR/css3-color/#svg-color

Sources: [LICENSE:30-53]()

### Historical License Information

Prior to version 0.4, chroma.js was released under the GNU General Public License (GPL). The license change to BSD 3-Clause made the library more accessible for commercial applications.

Sources: [readme.md:106-110]()

## Combined License Declaration

The package.json file declares the combined licensing as:

```
(BSD-3-Clause AND Apache-2.0)
```

This dual license designation ensures proper acknowledgment of all incorporated components.

Sources: [package.json:82]()

## License Integration in Build Process

```mermaid
flowchart LR
    subgraph "Build Process"
        A["rollup.config.js"] --> B["rollup-plugin-license"]
        B --> C["LICENSE file included<br>in distribution bundles"]
        C --> D["dist/chroma.min.cjs"]
        C --> E["dist/chroma-light.min.cjs"]
    end
```

The license information is automatically included in all distribution files through the build process:

1. The Rollup bundler uses the `rollup-plugin-license` plugin
2. This plugin includes the contents of the LICENSE file as a banner comment in all output files
3. This ensures all distributions properly maintain the license information

Sources: [rollup.config.js:39-48]()

## Credits and Acknowledgments

### Main Contributors

Chroma.js was created and is maintained by **Gregor Aisch** (mail@driven-by-data.net, https://vis4.net).

Sources: [package.json:6](), [package.json:12-17](), [readme.md:103-105]()

### External Resources

The library incorporates and acknowledges the following external resources:

1. **ColorBrewer**: Color schemes developed by Cynthia Brewer, Mark Harrower, and The Pennsylvania State University
2. **X11 Color Names**: Standard named colors from W3C CSS3 Color specification

### Similar Libraries and Prior Art

The readme acknowledges similar libraries that either influenced chroma.js or provide similar functionality:

- **Chromatist**: JavaScript color manipulation library
- **GrapeFruit**: Python color manipulation library
- **colors.py**: Python color utility library
- **d3.js**: JavaScript visualization library with color utilities
- **Color Art**: Rust color manipulation library

Sources: [readme.md:93-99]()

## Contributing

The chroma.js project welcomes contributions. Interested contributors can:

- Connect through Discord chat (https://discord.gg/7fgurEqTRe)
- Fork the repository on GitHub
- Submit pull requests with improvements or bug fixes

Sources: [readme.md:65-67](), [readme.md:124-125]()

## License Verification

For verification purposes, the complete license text can be found in the LICENSE file at the root of the repository.

Sources: [LICENSE:1-55]()