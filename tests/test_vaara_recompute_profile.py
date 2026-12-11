"""Deterministic pytest suite for the Vaara recompute profile."""
import uuid

import pytest

from vaara_recompute_profile import (
    RECOMPUTE_KINDS,
    VAARA_VERDICTS,
    VaaraReceiptError,
    canonical_json,
    inputs_digest,
    register_recompute_kind,
    verify_receipt,
)


def sum_receipt(outcome=6, **extra):
    receipt = {
        "receipt_id": "r-sum",
        "claimed": {"outcome": outcome},
        "recompute": {"kind": "sum_ints", "inputs": {"values": [1, 2, 3]}},
    }
    receipt.update(extra)
    return receipt


def test_clean_sum_ints_receipt_verified():
    result = verify_receipt(sum_receipt())
    assert result["verdict"] == "VERIFIED"
    assert result["reason"] is None
    assert result["receipt_id"] == "r-sum"
    assert result["recompute_kind"] == "sum_ints"
    assert result["claimed_outcome"] == 6
    assert result["recomputed_outcome"] == 6
    assert result["inputs_digest"] == inputs_digest({"values": [1, 2, 3]})
    assert result["verdict"] in VAARA_VERDICTS


def test_outcome_mismatch_diverged():
    result = verify_receipt(sum_receipt(outcome=7))
    assert result["verdict"] == "DIVERGED"
    assert result["reason"] == "outcome_mismatch"
    assert result["recomputed_outcome"] == 6
    assert result["claimed_outcome"] == 7


def test_inputs_digest_mismatch_diverged():
    digest = inputs_digest({"values": [10, 20]})
    result = verify_receipt(sum_receipt(inputs_digest=digest))
    assert result["verdict"] == "DIVERGED"
    assert result["reason"] == "inputs_digest_mismatch"
    assert result["recomputed_outcome"] == 6
    assert result["inputs_digest"] == inputs_digest({"values": [1, 2, 3]})


def test_correct_inputs_digest_still_verified():
    digest = inputs_digest({"values": [1, 2, 3]})
    assert verify_receipt(sum_receipt(inputs_digest=digest))["verdict"] == "VERIFIED"


def test_missing_recompute_key_raises_structural_error():
    receipt = sum_receipt()
    del receipt["recompute"]
    with pytest.raises(VaaraReceiptError):
        verify_receipt(receipt)


def test_missing_claimed_key_raises_structural_error():
    receipt = sum_receipt()
    del receipt["claimed"]
    with pytest.raises(VaaraReceiptError):
        verify_receipt(receipt)


def test_missing_inputs_inside_recompute_not_recomputable():
    receipt = sum_receipt()
    del receipt["recompute"]["inputs"]
    result = verify_receipt(receipt)
    assert result["verdict"] == "NOT_RECOMPUTABLE"
    assert result["reason"] == "recompute_inputs_absent"
    assert result["inputs_digest"] is None
    assert result["recomputed_outcome"] is None


def test_unknown_kind_not_recomputable():
    receipt = sum_receipt()
    receipt["recompute"]["kind"] = "no_such_kind"
    result = verify_receipt(receipt)
    assert result["verdict"] == "NOT_RECOMPUTABLE"
    assert result["reason"] == "recompute_kind_unknown"


@pytest.mark.parametrize("kind", [None, "", 3])
def test_missing_or_invalid_kind_not_recomputable(kind):
    receipt = sum_receipt()
    if kind is None:
        del receipt["recompute"]["kind"]
    else:
        receipt["recompute"]["kind"] = kind
    result = verify_receipt(receipt)
    assert result["verdict"] == "NOT_RECOMPUTABLE"
    assert result["reason"] == "recompute_kind_unknown"


def test_claimed_without_outcome_fail_closed():
    receipt = sum_receipt()
    receipt["claimed"] = {"note": "no outcome here"}
    result = verify_receipt(receipt)
    assert result["verdict"] == "NOT_RECOMPUTABLE"
    assert result["reason"] == "claimed_outcome_absent"
    assert result["recompute_kind"] == "sum_ints"
    assert result["recomputed_outcome"] is None
    assert result["verdict"] != "VERIFIED"


@pytest.mark.parametrize(
    "values",
    ["123", [1, "2", 3], [True, 2], {"0": 1}, None],
)
def test_malformed_sum_inputs_not_recomputable(values):
    receipt = sum_receipt()
    receipt["recompute"]["inputs"] = {"values": values}
    result = verify_receipt(receipt)
    assert result["verdict"] == "NOT_RECOMPUTABLE"
    assert result["reason"] == "recompute_inputs_malformed"
    assert result["recomputed_outcome"] is None
    assert result["inputs_digest"] is None


def test_non_mapping_document_raises():
    with pytest.raises(VaaraReceiptError):
        verify_receipt([("receipt_id", "x")])


def test_empty_receipt_id_raises():
    receipt = sum_receipt()
    receipt["receipt_id"] = ""
    with pytest.raises(VaaraReceiptError):
        verify_receipt(receipt)


def test_missing_receipt_id_raises():
    receipt = sum_receipt()
    del receipt["receipt_id"]
    with pytest.raises(VaaraReceiptError):
        verify_receipt(receipt)


def test_non_json_serializable_document_raises():
    with pytest.raises(VaaraReceiptError):
        verify_receipt(sum_receipt(note={1, 2}))


def test_determinism_and_canonical_key_order_independence():
    first = verify_receipt(sum_receipt())
    second = verify_receipt(sum_receipt())
    assert first == second
    left = {"b": 2, "a": 1}
    right = {"a": 1, "b": 2}
    assert canonical_json(left) == canonical_json(right) == '{"a":1,"b":2}'
    assert inputs_digest(left) == inputs_digest(right)


def test_register_custom_kind_and_registration_validation():
    name = "test_concat_lit_" + uuid.uuid4().hex

    def concat_literal(inputs):
        if not isinstance(inputs, dict) or not isinstance(inputs.get("parts"), list):
            raise VaaraReceiptError("parts must be a list")
        if any(not isinstance(part, str) for part in inputs["parts"]):
            raise VaaraReceiptError("parts must contain strings")
        return "".join(inputs["parts"])

    register_recompute_kind(name, concat_literal)
    try:
        receipt = {
            "receipt_id": "r-custom",
            "claimed": {"outcome": "ab"},
            "recompute": {"kind": name, "inputs": {"parts": ["a", "b"]}},
        }
        assert verify_receipt(receipt)["verdict"] == "VERIFIED"
        with pytest.raises(VaaraReceiptError):
            register_recompute_kind(name, concat_literal)
    finally:
        RECOMPUTE_KINDS.pop(name, None)
    with pytest.raises(VaaraReceiptError):
        register_recompute_kind("test_non_callable_" + uuid.uuid4().hex, 42)
    with pytest.raises(VaaraReceiptError):
        register_recompute_kind("sum_ints", lambda inputs: 0)
    with pytest.raises(VaaraReceiptError):
        register_recompute_kind("", lambda inputs: 0)


def test_extra_metadata_keys_allowed():
    result = verify_receipt(sum_receipt(note="estate metadata", trace={"rank": 3}))
    assert result["verdict"] == "VERIFIED"


def test_other_builtin_kinds():
    words = {
        "receipt_id": "r-words",
        "claimed": {"outcome": "a b c"},
        "recompute": {"kind": "sorted_word_join", "inputs": {"words": ["c", "a", "b"]}},
    }
    chars = {
        "receipt_id": "r-chars",
        "claimed": {"outcome": 3},
        "recompute": {"kind": "char_count", "inputs": {"text": "abc"}},
    }
    assert verify_receipt(words)["verdict"] == "VERIFIED"
    assert verify_receipt(chars)["verdict"] == "VERIFIED"
