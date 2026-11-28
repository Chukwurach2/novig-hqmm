# Chronological sell-flow replay

PaperBroker previously accepted an older sell-flow record after a later one. A synthetic reproduction filled ten more contracts at t+4 seconds after already processing t+5. Applying historical liquidity in that order violates the replay's chronological event assumption and can distort queue and fill attribution.

The broker now rejects backward sell-flow timestamps before changing any queue, cash, fees, inventory or order quantity. The clock is global across markets and persists when quotes are replaced or cancelled. Valid non-filling or unmatched flow still advances it. Equal-time records remain allowed for separate outcomes; this does not establish exchange sequencing inside a timestamp. Invalid flow/fee validation does not advance the clock.

Callers must merge multi-market flow chronologically before replay, or construct a new broker for an independent replay. This guard neither reorders observations nor repairs missing source sequence data. Quote replacement and settlement APIs have no new timestamp semantics; no claim of full lifecycle ordering is added. Fees remain user-configured stress assumptions, not a newly verified venue formula.

Validation: original exact-head implementation reproduces the backward fill. Five chronology regressions cover atomic rejection after a partial queue/fill, equal-time outcomes, unmatched/unfilled events, replacement persistence and rejected future-fee input. The integrated revision passes all36 offline tests and the paper CLI. The synthetic CLI still rejects live mode through existing tests. No external provider requests are made by these checks.

The focused change stacks on PR19's cash-reservation branch; no merge/deployment or changes to user checkouts, frozen app model, journals or private ledger. Current public feed inspection at03:19UTCNovember28 returned12NFL/4NBAupcoming games and0entries. Existing browser/owner-access blockers remain recorded without retry/bypass. No fresh opportunity, strategy validation or paper profit is inferred from this mechanics fix.

## Composing existing fixes — 2026-11-28

PR9 already implemented chronological replay on PR8's PUSH-cost-basis branch.
PR20 initially repeated the clock fix on PR19's separate reservation branch;
that branch did not include PUSH support. This revision combines those branches
instead of treating the clock fix as a second independent feature. It preserves
PR19's whole-contract, initial-state and cash-reservation validation, PR8's
per-fill principal/refund accounting and PR9's absolute-time clock handling.

PUSH refunds require complete recorded fill basis and explicit independently
reviewed settlement classification. They refund principal at each fill price,
retain configured simulated stress fees and leave other markets intact. Normal
settlement and PUSH both remove the closed market's basis. Seeded positions with
unknown fill basis still fail closed for PUSH; no historical venue fee-refund
policy is inferred.

Two added composition regressions fail on the prior PR20 head. One exercises
reservation, two fill prices, partial fills, atomic backward-flow rejection,
PUSH, subsequent cash reuse and normal settlement. The other passes through the
repeated New York daylight-saving hour using absolute chronology, then rejects
the genuinely older record without mutation. Comparing same-zone wall-clock
datetimes without UTC normalization rejected valid later instants in that case.
Existing PUSH/queue-depletion tests from PR9 are retained alongside PR19 tests.

This is offline accounting integration, not a new statistical experiment,
venue-fee verification, production release or current opportunity. Application
quote coverage and the private paper ledger remain separate and unchanged.
