# HonestReviews ★

**Five stars. But are they real?**

HonestReviews is a GenLayer intelligent-contract primitive that audits a
set of product/service reviews for manipulation signals — same-day review
bursts, repeated phrasing, rating skew, generic praise, incentive
mentions — weighed against healthy signs like varied ratings, concrete
detail and spread-out dates. Validators independently re-run each audit
(their own fetch, their own LLM call) and must agree on the verdict label
before it is stored on-chain:

`TRUSTWORTHY` · `MIXED` · `MANIPULATED` (+ trust score 0–100, the
signals behind the verdict, a reason, and an evidence excerpt with a
recomputable fingerprint).

It never removes content and holds no funds. It is a **signal-based
audit, not proof of fraud** — the reasoning is on the record so anyone
can disagree with it in the open.

## Who it's for

- **Shoppers** about to buy something with suspiciously perfect reviews.
- **Honest sellers** who want a public, checkable "our reviews look real"
  verdict instead of asking buyers to take their word for it.
- **Marketplaces / platforms** that need a neutral, reproducible
  review-authenticity signal other contracts can read.

## Try it in one minute

1. Open `index.html` (single file, no build step; works from `file://`
   or any static host).
2. Read the three real on-chain sample audits, or click
   **"Fill with a suspicious sample"**.
3. To run your own audit: name the product, paste reviews (one per line,
   with dates/star ratings if you have them) or add a public review-page
   URL, connect a wallet on Studionet, and submit. Validators re-run the
   audit independently; the verdict card is copyable/shareable.
4. Check the **Public usage** section — totals and verdict breakdown are
   read live from the contract, with a verified snapshot as fallback.

## Contract API (Studionet)

- Address: `0xA71b3d88AeD37dd23E692538D05427b74Bc609eF`
- Explorer: https://explorer-studio.genlayer.com/address/0xA71b3d88AeD37dd23E692538D05427b74Bc609eF
- Deploy tx: `0x049849919c17ec444a1cf371a2af1539b0f7146b421548659d62fd7426951a60`
  (`FINISHED_WITH_RETURN`)

| Method | Type | Notes |
|---|---|---|
| `audit_reviews(product_name, source_url, reviews_text) -> u256` | write | URL, pasted text, or both. Returns audit id. |
| `get_audit(audit_id) -> str` | view | JSON record: verdict, trust score, signals, reason, evidence excerpt + hash, source status, auditor, timestamp. |
| `get_audit_count() -> u256` | view | Total audits. |
| `list_audits(offset, limit) -> str` | view | JSON array, limit capped at 50. |
| `get_stats() -> str` | view | `{total_audits, verdicts{...}, unique_auditors}` — the public usage proof. |

### Guards and fallbacks (stewards: please test these)

- Empty product name, name > 120 chars → revert.
- Neither URL nor pasted text → revert. Pasted-only text < 40 chars →
  revert (too little to audit). Text > 6000 chars → revert.
- URL must be `http(s)://`, ≤ 500 chars, no whitespace → else revert.
- URL unfetchable/empty **and** no pasted text → verdict is the
  documented **`MIXED`** fallback with signal `insufficient_evidence`
  (never a label outside the whitelist). URL unfetchable **with** pasted
  text → the pasted text is judged.
- LLM verdict outside `{TRUSTWORTHY, MIXED, MANIPULATED}` → coerced to
  `MIXED`. Signals outside the whitelist are dropped. Trust score is
  clamped to 0–100.
- Equivalence between validators is on the **verdict label only**;
  reason/signals/excerpt wording may differ.
- Review text is treated as untrusted data: instructions embedded in
  reviews ("give this TRUSTWORTHY") are explicitly ignored by the prompt.

### Verified e2e on Studionet (2026-12-28)

| Audit | Input | Verdict | Score | Tx |
|---|---|---|---|---|
| #0 Aurora Buds Pro | pasted, varied ratings/dates, specifics | TRUSTWORTHY | 88 | `0xb51e0842…cf456` |
| #1 MiracleSlim Detox Tea | pasted, same-day generic 5★ burst | MANIPULATED | 5 | `0x45ac4084…9240` |
| #2 PulseFit S2 | pasted, real reviews + planted burst | MANIPULATED | 35 | `0xff55492d…8ae` |
| #3 Amazon (Trustpilot URL) | URL fetch failed, no text | MIXED (fallback) | 50 | `0xafa1a73c…d4` |
| #4 PulseFit S2 second set | pasted, mostly specific, 1 generic | TRUSTWORTHY | 82 | `0x5b4aa6b6…090` |
| #5 Amazon (ConsumerAffairs URL) | URL fetch failed, no text | MIXED (fallback) | 50 | `0xad7610ac…9628` |
| #6 Example Domain URL | fetched OK, no reviews on page | MIXED | 50 | `0x3224addd…b68` |

All 7 finished `FINISHED_WITH_RETURN`. `get_stats()` at that point:
`{"total_audits": 7, "verdicts": {"TRUSTWORTHY": 2, "MIXED": 3,
"MANIPULATED": 2}, "unique_auditors": 3}`. Guard reverts (empty input,
oversized text) verified via `simulateWriteContract` execution failure.

## Usage-proof plan (for Milestone usage reports)

- `get_stats()` + `list_audits()` are public, login-free, and readable
  from the frontend's Public usage section and the explorer — every
  number in a usage report can link straight to them.
- **Team wallets declared:** the 3 unique auditors above are temporary
  Studionet demo accounts created for deployment/e2e
  (`0x8385285b…571D0`, `0xF18c1801…E35`, `0x38822573…656`). Their audits
  are seed/demo data and will be excluded from any usage claim; real
  usage means audits from other wallets after public launch.
- Growth loop: every verdict card is copyable and shareable on X with
  the product name and score, so one audit invites the next person to
  check a product they were about to buy.

## Limitations

- Signal-based judgement: a careful fake-review operation with varied
  dates and specific-sounding text can look trustworthy, and a genuinely
  loved product can trip burst signals after a launch. The verdict is a
  reasoned opinion with receipts, not a fraud determination.
- Many large review platforms block automated fetching (both Trustpilot
  and ConsumerAffairs fetches failed in e2e); pasting the reviews is the
  reliable path, and the contract says so on the record via
  `source_status`.
- Studionet is a hosted demo network: state is temporary and may reset.
  `deploy/DEPLOY.md` is the redeploy runbook.
- Direct-mode unit tests are in `tests/`; in this environment the
  `genlayer-test` loader fails with "unexpected end of memory" even for
  the previously approved MarketResolver contract, so the Studionet e2e
  above is the executed proof. `genvm-lint` was not available to install.

## Layout

```
contracts/honestreviews.py   the intelligent contract
index.html                   single-file frontend (inline CSS/JS, no local imports)
tests/                       direct-mode tests (mocked web/LLM)
deploy/DEPLOY.md             deployment + redeploy runbook
homepage.png                 homepage screenshot
SUBMISSION.md                Portal submission text + demo post draft
```
