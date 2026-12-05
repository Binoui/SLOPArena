# Online map compatibility fixture

Captured from a temporary console project on 2026-12-05, after the roster was recooked for the
victory and defeat presentation roles. The producer ran the Server provider and Shared map codec
as they are on origin/main at `1e79327fea464442c62a83c95915a1513cc2ed70` (`src/Server`,
`MatchContentHandleMap.cs` and `SteamMatchDescriptor.cs` are byte-identical there and on the
capturing branch). The cooked loader had to be the branch's own: origin/main's loader rejects
the recooked packages, because `victory` and `defeat` are not in its presentation key list. Against
the previous capture, only `sourceHash`, `cookedContentHash` and `packageHash` of the seven
packages changed. The producer loads the complete roster through
`MatchContentCatalogProvider.TryBuild`, loads `slop_pit` from the actual arena bytes, binds it
with `WithArena`, and serializes schema 2. Files contain exact UTF-8 JSON and SHA-256 without
trailing newlines.

`PackageContentAdmissionTests.OnlineGoldenUsesProviderArenaBindingAndOrchestratorHash` checks
the provider output and a real orchestrator assignment against both files. Regeneration
requires a fresh baseline capture from origin/main, never the feature's writer. When origin/main
cannot load the new content, as here, prove that the writer files are unchanged and say so above.
