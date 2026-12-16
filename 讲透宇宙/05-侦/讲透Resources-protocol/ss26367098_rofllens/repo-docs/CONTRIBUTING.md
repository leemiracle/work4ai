# Contributing

RoflLens separates verified transport facts, candidate semantics, and unknown
payloads. New decoders must preserve that boundary.

1. Add or update a profile for one exact client version, protocol digest, and
   executable SHA-256.
2. Preserve raw values and downgrade decoder failures to `UnknownEvent`.
3. Validate semantic names across multiple same-patch replays; one plausible
   sample is not enough to mark a field verified.
4. Add focused unit tests and document evidence and remaining uncertainty.
5. Run `python -m unittest discover -s tests -v` and build both sdist and wheel.

Do not commit Riot executables, extracted client sections, API credentials,
private reports, or replay files. Release sample updates require a separate data
notice and a manifest with SHA-256 hashes.
