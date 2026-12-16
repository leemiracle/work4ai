# Research methodology

RoflLens promotes a decoder only after three layers agree:

1. Static client evidence identifies packet RTTI, dispatch registration, decoder
   boundaries, and consumer reads for one exact executable hash.
2. Offline execution maps code and data into Unicorn with private stack, heap,
   allocation stubs, bounded writes, and explicit stop addresses.
3. Multiple same-patch replays validate ranges, timestamps, identities, counts,
   Data Dragon references where appropriate, and contradictory edge cases.

Profiles never match by a nearby patch number. Client version, protocol digest,
and executable SHA-256 must all match. Decoder exceptions return `UnknownEvent`
instead of dropping packets or emitting partial semantic claims.

Research scripts under `tools/` reproduce sampling, wire/Unicorn comparisons,
cross-replay correlations, and candidate audits. They may read locally extracted
client sections, but those sections and the executable are never committed.

Raw payloads, unresolved fields, and candidate labels are retained so later
work can disprove an interpretation without reconstructing lost evidence.
