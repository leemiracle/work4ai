<!-- source: DeepWiki mcp.deepwiki.com · repo HexRaysSA/goomba · page 8 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [consts.hpp](consts.hpp)
- [equiv_class.hpp](equiv_class.hpp)

</details>


This page defines key terms, jargon, abbreviations, and domain concepts specific to the gooMBA plugin codebase. Understanding these terms is crucial for comprehending the plugin's functionality and internal workings.

## MBA (Mixed Boolean-Arithmetic)
MBA refers to Mixed Boolean-Arithmetic expressions. These are mathematical expressions that combine both Boolean operations (AND, OR, XOR, NOT) and arithmetic operations (addition, subtraction, multiplication, etc.). MBA expressions are often used in obfuscation techniques to make code analysis more difficult. The gooMBA plugin's primary purpose is to simplify these complex expressions.
Sources: [README.md:3-4]()

## Microcode
In the context of gooMBA, microcode refers to the Hex-Rays Decompiler's internal intermediate representation (IR) of the program's instructions. The plugin operates on this microcode representation to perform its optimizations. The `int64_emulator_t` class and its derivatives, like `helper_emu_t`, are used to evaluate microcode instructions.
Sources: [equiv_class.hpp:61-80]()

## `minsn_t`
`minsn_t` is a structure representing a single microcode instruction within the Hex-Rays Decompiler's IR. gooMBA extensively manipulates and analyzes `minsn_t` objects to identify and simplify MBA expressions. The `equiv_class_finder_t` uses `minsn_t` objects to compute fingerprints and manage equivalence classes.
Sources: [equiv_class.hpp:18](), [equiv_class.hpp:96-98](), [equiv_class.hpp:122-124]()

## Oracle
An oracle, in gooMBA, is a pre-computed database of simplified non-linear MBA expressions. It stores mappings between complex expressions (represented by their fingerprints) and their simpler, equivalent forms. This allows gooMBA to quickly find simplifications for non-linear expressions without needing to perform complex symbolic analysis in real-time. The oracle is generated from a list of candidate expressions in `msynth` syntax.
Sources: [README.md:16-17](), [README.md:43-49]()

### Oracle Generation and Usage
The oracle is generated using scripts like `generate_oracle.sh` or `generate_oracle.bat`. The path to the generated binary oracle file is specified in `goomba.cfg` using the `MBA_ORACLE_PATH` parameter.
Sources: [README.md:46-49]()

### Oracle Structure
The oracle consists of an index (`equiv_class_idx_t`) and the serialized `minsn_t` objects. The index maps `func_fingerprint_t` to an offset within the oracle file where the corresponding `minsn_t` objects are stored.

```mermaid
graph TD
    A[Oracle File] --> B[Oracle Header]
    A --> C[Equivalence Class Index (equiv_class_idx_t)]
    A --> D[Serialized minsn_t Objects]

    C --> C1[fingerprint: func_fingerprint_t]
    C --> C2[offset: uint64_t]

    D --> D1[minsn_t 1]
    D --> D2[minsn_t 2]
    D --> D3[...]
```
Sources: [equiv_class.hpp:166-207]()

## Fingerprint (`func_fingerprint_t`)
A fingerprint is a unique identifier (`func_fingerprint_t`) computed for a given microcode instruction (`minsn_t`). It represents the "behavior" of the instruction across a set of test cases. gooMBA uses fingerprints to identify semantically equivalent expressions. The `compute_fingerprint_from_outputs` function calculates the fingerprint using the FNV-1a hash algorithm.
Sources: [equiv_class.hpp:22](), [equiv_class.hpp:32-42](), [equiv_class.hpp:96-108]()

### Fingerprint Computation
The `equiv_class_finder_t::compute_fingerprint` method evaluates a `minsn_t` against a set of `testcase_t` inputs using a `helper_emu_t`. The outputs from these evaluations form an `output_behavior_t`, which is then hashed to produce the `func_fingerprint_t`.

```mermaid
graph TD
    A[minsn_t] --> B{helper_emu_t}
    B --> C[testcase_t 1]
    B --> D[testcase_t 2]
    B --> E[...]

    C --> F[Output 1]
    D --> G[Output 2]
    E --> H[...]

    F & G & H --> I[output_behavior_t]
    I --> J{compute_fingerprint_from_outputs}
    J --> K[func_fingerprint_t]
```
Sources: [equiv_class.hpp:96-108](), [equiv_class.hpp:32-42]()

## Equivalence Class (`equiv_class_map_t`)
An equivalence class is a set of `minsn_t` objects that are semantically equivalent, meaning they produce the same output for the same inputs. In gooMBA, these classes are grouped by their `func_fingerprint_t`. The `equiv_class_map_t` stores these mappings, where the key is the fingerprint and the value is a set of `minsn_t` pointers (`minsn_set_t`).
Sources: [equiv_class.hpp:23](), [equiv_class.hpp:129-146]()

## `mop_t`
`mop_t` stands for "microcode operand type". It represents an operand within a microcode instruction (`minsn_t`). Operands can be registers, memory locations, constants, or other microcode expressions. The `var_mapping_t` maps `mop_t` objects to input indices for emulation.
Sources: [equiv_class.hpp:21](), [equiv_class.hpp:71-79]()

## `int64_emulator_t`
This is a base class for emulating microcode instructions. It provides the framework for evaluating `minsn_t` objects. The `helper_emu_t` in `equiv_class.hpp` is a specialized emulator derived from `int64_emulator_t` used for computing fingerprints.
Sources: [equiv_class.hpp:61-80]()

## `helper_emu_t`
A specialized microcode emulator used by `equiv_class_finder_t` to evaluate `minsn_t` objects against specific test cases. It handles mapping variables in the microcode to the input values provided by a `testcase_t`.
Sources: [equiv_class.hpp:61-80]()

## `testcase_t`
A `testcase_t` is a vector of `uint64` values representing a set of inputs for evaluating a microcode instruction. Multiple test cases are used to generate a fingerprint for an expression, ensuring a robust representation of its behavior.
Sources: [equiv_class.hpp:20](), [equiv_class.hpp:45-50](), [equiv_class.hpp:88-91]()

## `output_behavior_t`
This is a vector of `uint64` values, where each value is the output of a microcode instruction when evaluated with a specific `testcase_t`. The `output_behavior_t` is then used to compute the `func_fingerprint_t`.
Sources: [equiv_class.hpp:19](), [equiv_class.hpp:100-106]()

## `var_mapping_t`
A map that associates `mop_t` (microcode operands) with integer indices. This mapping is used by the `helper_emu_t` to determine which input value from a `testcase_t` corresponds to a particular operand in the microcode instruction.
Sources: [equiv_class.hpp:21](), [equiv_class.hpp:64](), [equiv_class.hpp:71-79]()

## `Z3_TIMEOUT_MS`
A constant defining the maximum amount of time (in milliseconds) that the Z3 SMT solver is allowed to take to prove any given statement during formal verification. This prevents the solver from getting stuck on overly complex problems.
Sources: [consts.hpp:13]()

## `TCS_PER_EQUIV_CLASS`
A constant specifying the number of test cases to run against each function when generating oracles. This value influences the robustness of the generated fingerprints.
Sources: [consts.hpp:17-19]()

## `CANDIDATE_EXPR_NUMINPUTS`
A constant defining the number of inputs used when evaluating functions for fingerprinting.
Sources: [consts.hpp:21]()

## `EQUIV_CLASS_MAX_CANDIDATES`
A constant that sets the maximum number of candidate expressions with the same fingerprint that gooMBA will consider for simplification.
Sources: [consts.hpp:23-24]()

## `EQUIV_CLASS_MAX_FINGERPRINTS`
A constant indicating the maximum number of fingerprints to consider for each expression being simplified. This is greater than one because gooMBA considers every possible assignment of input variables.
Sources: [consts.hpp:26-27]()