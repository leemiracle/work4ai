# RoflLens 0.1.0

Initial public release of the read-only League of Legends ROFL v2 parser,
analysis CLI, exact-profile semantic decoder framework, research tools, and
bilingual technical documentation.

## Included

- `rofllens-0.1.0-py3-none-any.whl` and source distribution
- ROFL v2 container, metadata, Zstandard chunk, and network block parsing
- versioned JSON/JSONL transport exports and capability catalog
- exact `16.14.794.5912` derived semantic profile without Riot binary sections
- verified and candidate decoders documented with explicit confidence boundaries
- five unmodified KR replay samples plus `samples-manifest.json`

## Sample data notice

The five replay assets contain Riot IDs, PUUIDs, summoner IDs, and match data for
50 real players. They are provided for interoperability, testing, and research,
are not part of the MIT-licensed source, and must not be used to harass or target
players. See `SAMPLE_DATA_NOTICE.md` in the repository.

## Verification

- 101/101 public and local semantic tests passed
- all five samples completed full chunk and network block validation
- 8,298,172 total network blocks validated
- wheel installed and CLI exercised in a clean virtual environment
- release archives contain no `.rofl`, `.bin`, or `.exe` payloads

RoflLens is an independent, unofficial project and is not endorsed by Riot Games.
