# Deploy runbook — HonestReviews

Target: **Studionet** (hosted demo network, RPC
`https://studio.genlayer.com/api`, chainId 61999, explorer
`explorer-studio.genlayer.com`). Studionet GEN is simulated test value
and its state is temporary / may reset.

**No user assets:** deploy from a fresh temporary account funded only via
Studionet's documented `sim_fundAccount` RPC. Never use a wallet holding
real funds, and never commit or share the temporary account's private key.

## Deployed instance

- Contract: `0xA71b3d88AeD37dd23E692538D05427b74Bc609eF`
- Deploy tx: `0x049849919c17ec444a1cf371a2af1539b0f7146b421548659d62fd7426951a60`
  (https://explorer-studio.genlayer.com/tx/0x049849919c17ec444a1cf371a2af1539b0f7146b421548659d62fd7426951a60)
- Execution: `FINISHED_WITH_RETURN`, `isSuccessful(tx) == true`
- SDK: `genlayer-js@2.2.1` (pinned), fees from `estimateTransactionFees()`
  / `estimateTransactionFeesForWrite()` passed as `{distribution, feeValue}`
  — fees are required on Studionet; omitting them fails before submission.
  Fee estimation can transiently fail with an RPC error; retry it rather
  than submitting feeless.

## Redeploy (if Studionet state resets)

1. `npm install genlayer-js@2.2.1`
2. `createAccount()` a fresh temporary account; keep the key only in a
   local file outside the repo (mode 0600), never committed.
3. Fund via `sim_fundAccount`:
   `{"jsonrpc":"2.0","id":1,"method":"sim_fundAccount","params":["<ADDRESS>",100000000000000000000]}`
   POSTed to `https://studio.genlayer.com/api`.
4. `estimateTransactionFees()` → `deployContract({code, args: [], fees})`.
5. `waitForDecision` + `waitForFinalization`; confirm
   `FINISHED_WITH_RETURN` / `isSuccessful`. Once a tx hash exists, track
   it; never blindly resubmit.
6. Update the address everywhere: `index.html` (CONTRACT + snapshot),
   `README.md`, `SUBMISSION.md`, and re-run the e2e audits so the sample
   cards and stats snapshot match the live contract.

## End-to-end smoke test

1. `audit_reviews("Aurora Buds Pro wireless earbuds", "", <varied dated
   reviews with specifics>)` → expect `TRUSTWORTHY`.
2. `audit_reviews("MiracleSlim Detox Tea", "", <same-day burst of generic
   5-star praise>)` → expect `MANIPULATED`.
3. `audit_reviews("PulseFit S2 smartwatch", "", <specific reviews mixed
   with a generic burst>)` → expect `MIXED`.
4. `audit_reviews("Amazon (Trustpilot page)",
   "https://www.trustpilot.com/review/www.amazon.com", "")` → URL fetch
   path; verdict depends on what the page returns (insufficient readable
   reviews ⇒ documented `MIXED` fallback, never a non-whitelist label).
5. Guards must revert: empty url+text, pasted text < 40 chars, text
   > 6000 chars, empty product name, non-http(s) URL.
6. Views: `get_audit(id)`, `get_audit_count()`, `list_audits(0, 10)`,
   `get_stats()`.
