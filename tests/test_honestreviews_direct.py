"""Direct-mode tests (no server): guards + mocked web/LLM verdicts.

Run:  pip install genlayer-test pytest && pytest tests/ -v
(from the project root, so CONTRACT resolves)

The judgement prompt contains the distinctive phrase
"impartial review-authenticity auditor"; the LLM mock keys on it.
"""
import json

CONTRACT = "contracts/honestreviews.py"
URL = "https://example.com/product/reviews"
REVIEWS = (
    "5 stars, 2026-11-02: Battery lasted 9 hours on a flight, case hinge "
    "feels flimsy though. 3 stars, 2026-11-19: Sound is fine, ear tips "
    "run small, returned the mediums. 4 stars, 2026-12-01: Second pair "
    "after losing the first; charging cable in the box is too short."
)


def _mock_verdict(direct_vm, verdict, score=82,
                  signals=None, reason="Varied ratings, concrete detail.",
                  excerpt="Battery lasted 9 hours on a flight"):
    direct_vm.mock_llm(
        r".*impartial review-authenticity auditor.*",
        json.dumps({
            "verdict": verdict,
            "trust_score": score,
            "signals": signals or ["specific_detail", "mixed_ratings"],
            "reason": reason,
            "evidence_excerpt": excerpt,
        }))


def test_audit_pasted_reviews(direct_vm, direct_deploy, direct_alice):
    contract = direct_deploy(CONTRACT)
    direct_vm.sender = direct_alice
    _mock_verdict(direct_vm, "TRUSTWORTHY")
    audit_id = contract.audit_reviews("Aurora Buds Pro", "", REVIEWS)
    record = json.loads(contract.get_audit(audit_id))
    assert record["verdict"] == "TRUSTWORTHY"
    assert record["source_status"] == "pasted"
    assert record["trust_score"] == 82
    assert record["signals"] == ["specific_detail", "mixed_ratings"]
    assert record["input_hash"].startswith("fnv1a32:")
    assert record["evidence_hash"].startswith("fnv1a32:")
    assert int(contract.get_audit_count()) == 1
    stats = json.loads(contract.get_stats())
    assert stats["total_audits"] == 1
    assert stats["verdicts"]["TRUSTWORTHY"] == 1
    assert stats["unique_auditors"] == 1
    listed = json.loads(contract.list_audits(0, 10))
    assert len(listed) == 1 and listed[0]["id"] == 0


def test_guards(direct_vm, direct_deploy, direct_alice):
    contract = direct_deploy(CONTRACT)
    direct_vm.sender = direct_alice
    with direct_vm.expect_revert("provide a source_url"):
        contract.audit_reviews("Widget", "", "")
    with direct_vm.expect_revert("too short"):
        contract.audit_reviews("Widget", "", "great product")
    with direct_vm.expect_revert("too long"):
        contract.audit_reviews("Widget", "", "x" * 6001)
    with direct_vm.expect_revert("product_name length invalid"):
        contract.audit_reviews("", "", REVIEWS)
    with direct_vm.expect_revert("url must start with"):
        contract.audit_reviews("Widget", "ftp://example.com/x", "")
    with direct_vm.expect_revert("audit not found"):
        contract.get_audit(99)


def test_manipulated_verdict_and_signal_filtering(
        direct_vm, direct_deploy, direct_alice):
    contract = direct_deploy(CONTRACT)
    direct_vm.sender = direct_alice
    _mock_verdict(
        direct_vm, "MANIPULATED", score=8,
        signals=["burst_timing", "repeated_phrasing", "not_a_signal",
                 "generic_praise"],
        reason="Same-day burst of generic 5-star praise.",
        excerpt="Best product ever, highly recommend!!!")
    audit_id = contract.audit_reviews("Miracle Slim Tea", "", REVIEWS)
    record = json.loads(contract.get_audit(audit_id))
    assert record["verdict"] == "MANIPULATED"
    # unknown signal names are dropped, whitelist only
    assert record["signals"] == [
        "burst_timing", "repeated_phrasing", "generic_praise"]


def test_non_whitelist_verdict_coerced_to_mixed(
        direct_vm, direct_deploy, direct_alice):
    contract = direct_deploy(CONTRACT)
    direct_vm.sender = direct_alice
    _mock_verdict(direct_vm, "TOTALLY_FAKE", score=250)
    audit_id = contract.audit_reviews("Widget", "", REVIEWS)
    record = json.loads(contract.get_audit(audit_id))
    assert record["verdict"] == "MIXED"  # documented fallback
    assert record["trust_score"] == 100  # clamped


def test_url_fetch_path(direct_vm, direct_deploy, direct_alice):
    contract = direct_deploy(CONTRACT)
    direct_vm.sender = direct_alice
    direct_vm.mock_web(
        r".*example\.com/product/reviews.*",
        {"status": 200, "body": "Reviews: " + REVIEWS})
    _mock_verdict(direct_vm, "TRUSTWORTHY")
    audit_id = contract.audit_reviews("Aurora Buds Pro", URL, "")
    record = json.loads(contract.get_audit(audit_id))
    assert record["verdict"] == "TRUSTWORTHY"
    assert record["source_status"] == "url"
    assert record["input_len"] == 0


def test_unfetchable_url_no_text_falls_back_mixed(
        direct_vm, direct_deploy, direct_alice):
    contract = direct_deploy(CONTRACT)
    direct_vm.sender = direct_alice
    direct_vm.mock_web(
        r".*example\.com/product/reviews.*",
        {"status": 404, "body": ""})
    audit_id = contract.audit_reviews("Ghost Product", URL, "")
    record = json.loads(contract.get_audit(audit_id))
    assert record["verdict"] == "MIXED"
    assert record["source_status"] == "fetch_failed"
    assert record["signals"] == ["insufficient_evidence"]
