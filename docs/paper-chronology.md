# Chronological sell-flow replay

PaperBroker previously accepted an older sell-flow record after a later one. A synthetic reproduction filled ten more contracts at t+4 seconds after already processing t+5. Applying historical liquidity in that order violates the replay's chronological event assumption and can distort queue and fill attribution.

The broker now rejects backward sell-flow timestamps before changing any queue, cash, fees, inventory or order quantity. The clock is global across markets and persists when quotes are replaced or cancelled. Valid non-filling or unmatched flow still advances it. Equal-time records remain allowed for separate outcomes; this does not establish exchange sequencing inside a timestamp. Invalid flow/fee validation does not advance the clock.

Callers must merge multi-market flow chronologically before replay, or construct a new broker for an independent replay. This guard neither reorders observations nor repairs missing source sequence data. Quote replacement and settlement APIs have no new timestamp semantics; no claim of full lifecycle ordering is added. Fees remain user-configured stress assumptions, not a newly verified venue formula.

Validation: original exact-head implementation reproduces the backward fill. Five new regression tests cover atomic rejection after a partial queue/fill, equal-time outcomes, unmatched/unfilled events, replacement persistence and rejected future-fee input. All31 offline tests and the paper CLI pass. The synthetic CLI still rejects live mode through existing tests. No external provider requests are made by these checks.

The focused change stacks on PR19's cash-reservation branch; no merge/deployment or changes to user checkouts, frozen app model, journals or private ledger. Current public feed inspection at03:19UTCNovember28 returned12NFL/4NBAupcoming games and0entries. Existing browser/owner-access blockers remain recorded without retry/bypass. No fresh opportunity, strategy validation or paper profit is inferred from this mechanics fix.
