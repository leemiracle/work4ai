<!-- source: DeepWiki mcp.deepwiki.com · repo denandz/sourcemapper · page 7 License · fetched 2026-11-16 -->

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



## Purpose and Scope

This page documents the software license under which the sourcemapper project is distributed. It explains the terms, conditions, permissions, and limitations that apply to anyone who uses, modifies, or redistributes the sourcemapper software.

For information about building and modifying the source code, see [Developer Guide](#5). For information about contributing to the project, see [Building from Source](#5.1).

## License Overview

The sourcemapper project is licensed under the **BSD 3-Clause License** (also known as the "New BSD License" or "Modified BSD License"). This is a permissive open-source license that allows broad usage rights while requiring minimal obligations from users.

**Copyright holder:** DoI  
**Copyright year:** 2018  
**License file:** [LICENSE:1-30]()

**Sources:** [LICENSE:1-4]()

## License Structure

The BSD 3-Clause License consists of three main components: permissions, conditions, and limitations. The following diagram illustrates the relationship between these components:

```mermaid
graph TD
    License["BSD 3-Clause License"]
    
    License --> Permissions["Permissions"]
    License --> Conditions["Conditions"]
    License --> Limitations["Limitations"]
    
    Permissions --> UseCommercial["Commercial Use"]
    Permissions --> Modify["Modification"]
    Permissions --> Distribute["Distribution"]
    Permissions --> PrivateUse["Private Use"]
    
    Conditions --> RetainCopyright["Retain Copyright Notice"]
    Conditions --> RetainLicense["Retain License Text"]
    Conditions --> RetainDisclaimer["Retain Disclaimer"]
    Conditions --> NoEndorsement["No Endorsement"]
    
    Limitations --> NoLiability["No Liability"]
    Limitations --> NoWarranty["No Warranty"]
```

**Sources:** [LICENSE:1-30]()

## Permissions Granted

The BSD 3-Clause License grants the following permissions to all users:

| Permission | Description |
|------------|-------------|
| **Use** | Freedom to use the software for any purpose, including commercial applications |
| **Modification** | Freedom to modify the source code and create derivative works |
| **Distribution** | Freedom to distribute both original and modified versions of the software |
| **Sublicensing** | Freedom to sublicense the software under different terms (subject to conditions) |

These permissions apply to both source code and binary forms of the software.

**Sources:** [LICENSE:6-7]()

## Required Conditions

Anyone redistributing sourcemapper (in either source or binary form) must comply with the following conditions:

### For Source Code Redistributions

When redistributing the source code, the following must be retained:

1. **Copyright notice** - The copyright notice identifying "DoI" as the copyright holder from 2018
2. **List of conditions** - The complete list of three conditions from the license
3. **Disclaimer text** - The full warranty disclaimer

These requirements are specified in [LICENSE:9-10]().

### For Binary Redistributions

When redistributing compiled binaries, the following must be included in the documentation or other materials:

1. **Copyright notice** - The copyright notice identifying "DoI" as the copyright holder from 2018
2. **List of conditions** - The complete list of three conditions from the license
3. **Disclaimer text** - The full warranty disclaimer

These requirements are specified in [LICENSE:12-14]().

### Endorsement Restriction

The license explicitly prohibits using the name of the copyright holder ("DoI") or the names of contributors to endorse or promote derivative products without prior written permission. This condition is specified in [LICENSE:16-18]().

**Sources:** [LICENSE:9-18]()

## Warranty Disclaimer and Liability Limitations

The BSD 3-Clause License includes strong disclaimers that limit the liability of the copyright holder and contributors:

```mermaid
graph LR
    Software["sourcemapper Software"]
    
    Software --> AsIs["Provided AS IS"]
    
    AsIs --> NoWarranty["No Express Warranties"]
    AsIs --> NoImplied["No Implied Warranties"]
    
    NoImplied --> NoMerchant["No Merchantability"]
    NoImplied --> NoFitness["No Fitness for Purpose"]
    
    Software --> NoLiability["No Liability for Damages"]
    
    NoLiability --> Direct["Direct Damages"]
    NoLiability --> Indirect["Indirect Damages"]
    NoLiability --> Incidental["Incidental Damages"]
    NoLiability --> Special["Special Damages"]
    NoLiability --> Consequential["Consequential Damages"]
    
    Consequential --> Examples["Examples"]
    Examples --> ProcGoods["Procurement of Substitute Goods"]
    Examples --> LossUse["Loss of Use"]
    Examples --> LossData["Loss of Data"]
    Examples --> LossProfit["Loss of Profits"]
    Examples --> Interruption["Business Interruption"]
```

### Warranty Disclaimer

The software is provided "AS IS" with no warranties of any kind, including:
- **No express warranties** - No explicit guarantees about functionality or performance
- **No implied warranties** - No implicit guarantees about merchantability or fitness for a particular purpose

This disclaimer is specified in [LICENSE:20-23]().

### Liability Limitation

The copyright holder and contributors are not liable for any damages, regardless of:
- **Cause** - Whether the damage results from contract, strict liability, or tort (including negligence)
- **Foreseeability** - Even if advised of the possibility of such damage
- **Damage type** - Including but not limited to procurement of substitute goods, loss of use, loss of data, loss of profits, or business interruption

This limitation is specified in [LICENSE:24-29]().

**Sources:** [LICENSE:20-29]()

## Practical Implications

### For Users

Users of sourcemapper (those who simply run the compiled binary) are **not required** to comply with any license conditions. The license conditions only apply when redistributing the software.

Users should be aware that:
- The software is provided without warranty
- The authors are not liable for any damages resulting from using the software
- The software can be used for any purpose, including commercial purposes

### For Contributors

Contributors to the sourcemapper project should understand that:
- Any contributions will be licensed under the same BSD 3-Clause License
- Contributions cannot include code from incompatible licenses
- The copyright holder retains copyright on the overall project

For information about contributing code, see [Developer Guide](#5).

### For Distributors

Anyone redistributing sourcemapper (either source code or binaries) must:

| Distribution Type | Requirements |
|------------------|--------------|
| **Source Code** | Include [LICENSE:1-30]() file with copyright notice, conditions, and disclaimer |
| **Binary** | Include license text in documentation or accompanying materials |
| **Modified Versions** | Retain original copyright notices and license text; may add additional copyright notices for modifications |
| **Derivative Works** | Cannot use "DoI" or contributor names for endorsement without permission |

### For Package Maintainers

Package maintainers (e.g., for BlackArch Linux or other distributions) must ensure that the package installation includes the license text, typically by:
- Including the LICENSE file in package documentation directories
- Displaying license information in package metadata
- Ensuring the copyright notice is preserved

**Sources:** [LICENSE:1-30]()

## Compatibility with Other Licenses

The BSD 3-Clause License is compatible with many other open-source licenses:

| License | Compatibility | Notes |
|---------|---------------|-------|
| **GPL v2/v3** | Compatible | BSD 3-Clause code can be incorporated into GPL projects |
| **Apache 2.0** | Compatible | Both are permissive licenses with minimal restrictions |
| **MIT License** | Compatible | BSD 3-Clause has similar terms with an additional endorsement clause |
| **LGPL** | Compatible | BSD 3-Clause code can be used with LGPL libraries |
| **Proprietary** | Compatible | BSD 3-Clause allows incorporation into proprietary software |

The permissive nature of the BSD 3-Clause License makes sourcemapper suitable for integration into a wide variety of projects, including commercial and closed-source applications.

## Comparison with Other BSD Licenses

The BSD 3-Clause License is the middle ground between other BSD license variants:

```mermaid
graph LR
    BSD["BSD License Family"]
    
    BSD --> BSD0["BSD Zero Clause<br/>Public Domain-like"]
    BSD --> BSD2["BSD 2-Clause<br/>Simplified"]
    BSD --> BSD3["BSD 3-Clause<br/>New/Modified"]
    BSD --> BSD4["BSD 4-Clause<br/>Original"]
    
    BSD0 --> Minimal0["No conditions"]
    BSD2 --> Minimal2["Copyright + Disclaimer"]
    BSD3 --> Minimal3["Copyright + Disclaimer<br/>+ No Endorsement"]
    BSD4 --> Minimal4["Copyright + Disclaimer<br/>+ No Endorsement<br/>+ Advertising"]
    
    BSD3 -.->|"sourcemapper uses"| Current["This License"]
```

Sourcemapper uses the 3-Clause variant, which:
- **Adds** an endorsement restriction compared to BSD 2-Clause
- **Removes** the advertising clause compared to BSD 4-Clause (making it GPL-compatible)

**Sources:** [LICENSE:1-1]()

## License Application Scope

The BSD 3-Clause License applies to all components of the sourcemapper project:

```mermaid
graph TD
    License["BSD 3-Clause License"]
    
    License --> Source["Source Code"]
    Source --> Main["main.go"]
    
    License --> Compiled["Compiled Binaries"]
    Compiled --> LinuxBin["Linux Binary"]
    Compiled --> WindowsBin["Windows Binary"]
    Compiled --> MacBin["macOS Binary"]
    
    License --> Docs["Documentation"]
    Docs --> README["README.md"]
    Docs --> CodeComments["Code Comments"]
    
    License --> Config["Configuration"]
    Config --> GoMod["go.mod"]
```

All files in the repository at https://github.com/denandz/sourcemapper are covered by the license, including:
- All Go source code files ([main.go:1-259]())
- Build configuration ([go.mod:1-3]())
- Documentation files (README.md)
- Any test files or examples

**Sources:** [LICENSE:1-30](), [main.go:1-259]()

## Full License Text

The complete BSD 3-Clause License text is located in the repository root:

**File:** [LICENSE:1-30]()

The license consists of:
- **Header:** License name and copyright notice ([LICENSE:1-4]())
- **Preamble:** Introduction to redistribution permissions ([LICENSE:6-7]())
- **Conditions:** Three numbered conditions for redistribution ([LICENSE:9-18]())
- **Disclaimer:** Warranty disclaimer and liability limitation ([LICENSE:20-29]())

Users are encouraged to read the full license text to understand all terms and conditions. The license file must be included when redistributing sourcemapper in any form.

**Sources:** [LICENSE:1-30]()