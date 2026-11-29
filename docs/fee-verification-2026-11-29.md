# Fee-source recheck —2026-11-29

The November4 audit remains historical. This recheck narrows one documentation conflict but does not authorize a fee adapter or change the library's0.01USD payout.

The [current official help article](https://support.novig.com/en/articles/16195057-fees-on-novig) now consistently uses0.06 for live straight takers in its table, worked live example and final VWAP paragraph. Thus the internal0.03-versus0.06 discrepancy recorded November4 is no longer present in that article. It still describes dollar-payout contracts, five-decimal half-up fee assessment and one VWAP-based assessment across matched levels. Decimal recomputation gives1.50USD for100contracts at0.50 and0.76500USD at0.15; the latter's cent display is not assessment precision. A0.000005USD midpoint rounds to0.00001USD under the stated rule.

The [current official schema](https://docs.novig.com/api-reference/spec-files/openapi-v3.json) still advertises the paper server and defines RestingOrder quantity as cent-payout contracts. MarketFee retains coefficient, makerCredit and chargeability fields, with per-market configuration rather than league inference. Retrieved schema:944154bytes, SHA256 `5119293c6934263925256e2002d449519aec53f6e705f4de87462a009266176c`. No authenticated endpoint was called.

Consequently the100-fold quantity-unit scope gap remains unresolved. The help article's repaired coefficient sentence is not a versioned conversion rule between its dollar contract and the API quantity. Do not overwrite the vendored schema, change PAYOUT_USD, book contingent maker credits, join separately arriving fills into one rounding group or label assumed paper fees as verified costs. The older comparison article was not rechecked and is not declared reconciled.

Direct archival retrieval of the help article returned HTTP403; no retry workaround was used. Its text was readable through the permitted web reader, but no local full-page hash is claimed. The schema was downloaded only as private reference under ignored runs/fee-source-review-2026-11-29/. Raw third-party content is not committed.

Validation: two published straight-trade examples and explicit half-up midpoint arithmetic reproduced offline with Decimal. Documentation only; financial code/tests, live mode, keys, paid provider quota, accounts and eligibility unchanged. This metadata/method audit is not another statistical experiment. Required next evidence remains an API-specific unit/fee worked example and execution-group/refund/credit timing semantics before any adapter implementation.
