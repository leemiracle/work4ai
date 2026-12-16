<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/artcraft-services · page 8 Shared Rust Libraries · fetched 2026-11-16 -->

# Shared Rust Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/lib/data/primitives/Cargo.toml](crates/lib/data/primitives/Cargo.toml)
- [crates/lib/data/primitives/src/iterators/iterate_trimmed_lines_without_comments.rs](crates/lib/data/primitives/src/iterators/iterate_trimmed_lines_without_comments.rs)
- [crates/lib/data/primitives/src/iterators/mod.rs](crates/lib/data/primitives/src/iterators/mod.rs)
- [crates/lib/data/primitives/src/lazy_any_option_true.rs](crates/lib/data/primitives/src/lazy_any_option_true.rs)
- [crates/lib/data/primitives/src/lib.rs](crates/lib/data/primitives/src/lib.rs)
- [crates/lib/data/primitives/src/numerics/i32_to_u32_zero_clamped.rs](crates/lib/data/primitives/src/numerics/i32_to_u32_zero_clamped.rs)
- [crates/lib/data/primitives/src/numerics/mod.rs](crates/lib/data/primitives/src/numerics/mod.rs)
- [crates/lib/data/primitives/src/numerics/remap_range_f64.rs](crates/lib/data/primitives/src/numerics/remap_range_f64.rs)
- [crates/lib/data/primitives/src/numerics/u64_to_i32_saturating.rs](crates/lib/data/primitives/src/numerics/u64_to_i32_saturating.rs)
- [crates/lib/data/primitives/src/numerics/u64_to_u32_saturating.rs](crates/lib/data/primitives/src/numerics/u64_to_u32_saturating.rs)
- [crates/lib/data/primitives/src/optional_false_to_none.rs](crates/lib/data/primitives/src/optional_false_to_none.rs)
- [crates/lib/data/primitives/src/str/first_letter_uppercase.rs](crates/lib/data/primitives/src/str/first_letter_uppercase.rs)
- [crates/lib/data/primitives/src/str/mod.rs](crates/lib/data/primitives/src/str/mod.rs)
- [crates/lib/users/src/username/generate_random_username.rs](crates/lib/users/src/username/generate_random_username.rs)
- [crates/service/web/storyteller_web/src/http_server/validations/validate_username.rs](crates/service/web/storyteller_web/src/http_server/validations/validate_username.rs)
- [includes/binary_includes/usernames/atoms/username_adjectives.txt](includes/binary_includes/usernames/atoms/username_adjectives.txt)
- [includes/binary_includes/usernames/atoms/username_nouns.txt](includes/binary_includes/usernames/atoms/username_nouns.txt)
- [includes/binary_includes/usernames/atoms/username_nouns_animals.txt](includes/binary_includes/usernames/atoms/username_nouns_animals.txt)

</details>



The purpose of this page is to provide a high-level overview of the shared Rust libraries and supporting utility crates under `crates/lib/` and related directories that underpin all services within the `artcraft-services` monorepo. These libraries encapsulate primitive converters, data structures, media processing pipelines, input validations, and configuration frameworks used across the backend monolith and background workers.

This is a parent page. For detailed technical specifications, see the child pages:
- [Core Utilities & Primitives](#8.1)
- [Media, Files & Input Validation](#8.2)

---

## 1. Overview of Shared Infrastructure

The monorepo's shared Rust codebase is modularized to prevent circular dependencies while providing uniform logic for core application needs. Crates inside `crates/lib/` and associated domain folders handle low-level data primitives, user handling, file validation, configuration resolution, and environment setup. 

To bridge natural language concepts to their concrete implementations, the following diagrams map overarching system responsibilities to code entities.

```mermaid
graph TD
    CoreUtils[""Core Utilities & Primitives""] --> PrimitivesCrate[""crates/lib/data/primitives/src/lib.rs""]
    CoreUtils --> Iterators[""primitives::iterators""]
    CoreUtils --> Numerics[""primitives::numerics""]
    
    subgraph NaturalLanguageSpace
        CoreUtils
    end
    
    subgraph CodeEntitySpace
        PrimitivesCrate
        Iterators
        Numerics
    end
```
Sources: [crates/lib/data/primitives/src/lib.rs:1-31](), [crates/lib/data/primitives/src/iterators/iterate_trimmed_lines_without_comments.rs:1-12](), [crates/lib/data/primitives/src/numerics/u64_to_i32_saturating.rs:1-11]()

---

## 2. Core Utilities & Primitives

The core utilities crate (`primitives`) provides foundational data type transformations, numeric clamping, and iteration helpers. It is designed to be dependency-light so it can be safely embedded in low-level modules and database queries [crates/lib/data/primitives/Cargo.toml:19-29](). For example, `primitives::numerics` contains utilities like `u64_to_i32_saturating` [crates/lib/data/primitives/src/numerics/u64_to_i32_saturating.rs:4]() for safe type conversions, and `primitives::iterators` includes `iterate_trimmed_lines_without_comments` [crates/lib/data/primitives/src/iterators/iterate_trimmed_lines_without_comments.rs:5]() for parsing configuration files.

For comprehensive coverage of primitive wrappers, file system helpers, URL configuration utilities, environment bootstrap routines (`easyenv`, `bootstrap`), caching primitives, and concurrency models, refer to [Core Utilities & Primitives](#8.1).

```mermaid
graph TD
    MediaVal[""Media & Input Validation""] --> UsernameVal[""validate_username""]
    MediaVal --> UsernameGen[""generate_random_username""]
    MediaVal --> AdjectivesFile[""username_adjectives.txt""]
    MediaVal --> NounsFile[""username_nouns.txt""]
    MediaVal --> AnimalNounsFile[""username_nouns_animals.txt""]
    
    subgraph NaturalLanguageSpace
        MediaVal
    end
    
    subgraph CodeEntitySpace
        UsernameVal[""crates/service/web/storyteller_web/src/http_server/validations/validate_username.rs""]
        UsernameGen[""crates/lib/users/src/username/generate_random_username.rs""]
        AdjectivesFile[""includes/binary_includes/usernames/atoms/username_adjectives.txt""]
        NounsFile[""includes/binary_includes/usernames/atoms/username_nouns.txt""]
        AnimalNounsFile[""includes/binary_includes/usernames/atoms/username_nouns_animals.txt""]
    end
```
Sources: [crates/service/web/storyteller_web/src/http_server/validations/validate_username.rs:1-65](), [crates/lib/users/src/username/generate_random_username.rs:1-32](), [includes/binary_includes/usernames/atoms/username_adjectives.txt:1-5](), [includes/binary_includes/usernames/atoms/username_nouns.txt:1-5](), [includes/binary_includes/usernames/atoms/username_nouns_animals.txt:1-5]()

---

## 3. Media, Files & Input Validation

The validation and media pipeline subsystems manage binary file asset verification, MIME type checking, video/image transcoding hooks (`ffmpeg_utils`), and user input hygiene (including text profanity and reserved-prefix checks). 

Username validation logic, implemented in `validate_username` [crates/service/web/storyteller_web/src/http_server/validations/validate_username.rs:37](), enforces strict length constraints (e.g., `USERNAME_MAX_LENGTH` [crates/service/web/storyteller_web/src/http_server/validations/validate_username.rs:5]()) and guards against collision with internal entity ID prefixes (such as `user_`, `wallet_`, `cus_`, and `m_`) [crates/service/web/storyteller_web/src/http_server/validations/validate_username.rs:7-35](). Random onboarding username generators, found in `generate_random_username` [crates/lib/users/src/username/generate_random_username.rs:31](), stitch together curated dictionaries of adjectives and animal nouns from binary assets [crates/lib/users/src/username/generate_random_username.rs:10-27](). These dictionaries are loaded from files like `username_adjectives.txt` [crates/lib/users/src/username/generate_random_username.rs:10](), `username_nouns.txt` [crates/lib/users/src/username/generate_random_username.rs:11](), and `username_nouns_animals.txt` [crates/lib/users/src/username/generate_random_username.rs:12]().

For deeper documentation on image/video processing, MIME dictionaries, and slur/latin checks, see [Media, Files & Input Validation](#8.2).

Sources: [crates/service/web/storyteller_web/src/http_server/validations/validate_username.rs:1-65](), [crates/lib/users/src/username/generate_random_username.rs:1-42]()

---

