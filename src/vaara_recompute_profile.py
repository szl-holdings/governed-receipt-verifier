"""Vaara recomputable-receipt verifier profile (SZL OPS22 rank-3 absorb)."""
from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping
from typing import Any, Callable

VAARA_VERDICTS = frozenset({"VERIFIED", "NOT_RECOMPUTABLE", "DIVERGED"})


class VaaraReceiptError(ValueError):
    """Raised for structurally invalid receipt documents."""


def canonical_json(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def inputs_digest(obj: Any) -> str:
    return hashlib.sha256(canonical_json(obj).encode("utf-8")).hexdigest()


def _sum_ints(inputs: Any) -> int:
    if not isinstance(inputs, Mapping):
        raise VaaraReceiptError("sum_ints inputs must be a mapping")
    if "values" not in inputs:
        raise VaaraReceiptError("sum_ints inputs missing 'values'")
    values = inputs["values"]
    if not isinstance(values, list):
        raise VaaraReceiptError("sum_ints values must be a list")
    for value in values:
        if isinstance(value, bool) or not isinstance(value, int):
            raise VaaraReceiptError("sum_ints values must be ints")
    return sum(values)


def _sorted_word_join(inputs: Any) -> str:
    if not isinstance(inputs, Mapping):
        raise VaaraReceiptError("sorted_word_join inputs must be a mapping")
    if "words" not in inputs:
        raise VaaraReceiptError("sorted_word_join inputs missing 'words'")
    words = inputs["words"]
    if not isinstance(words, list):
        raise VaaraReceiptError("sorted_word_join words must be a list")
    for word in words:
        if not isinstance(word, str):
            raise VaaraReceiptError("sorted_word_join words must be strings")
    return " ".join(sorted(words))


def _char_count(inputs: Any) -> int:
    if not isinstance(inputs, Mapping):
        raise VaaraReceiptError("char_count inputs must be a mapping")
    if "text" not in inputs:
        raise VaaraReceiptError("char_count inputs missing 'text'")
    text = inputs["text"]
    if not isinstance(text, str):
        raise VaaraReceiptError("char_count text must be a string")
    return len(text)


RECOMPUTE_KINDS: dict[str, Callable[[Any], Any]] = {
    "sum_ints": _sum_ints,
    "sorted_word_join": _sorted_word_join,
    "char_count": _char_count,
}


def register_recompute_kind(name: Any, fn: Any) -> None:
    if not isinstance(name, str) or not name:
        raise VaaraReceiptError("recompute kind name must be a nonempty string")
    if not callable(fn):
        raise VaaraReceiptError("recompute kind function must be callable")
    if name in RECOMPUTE_KINDS:
        raise VaaraReceiptError("recompute kind already registered")
    RECOMPUTE_KINDS[name] = fn


def _result(
    receipt_id: str,
    verdict: str,
    reason: str | None,
    recompute_kind: Any,
    claimed_outcome: Any,
    recomputed_outcome: Any,
    digest: str | None,
) -> dict:
    return {
        "receipt_id": receipt_id,
        "verdict": verdict,
        "reason": reason,
        "recompute_kind": recompute_kind,
        "claimed_outcome": claimed_outcome,
        "recomputed_outcome": recomputed_outcome,
        "inputs_digest": digest,
    }


def verify_receipt(receipt: Any) -> dict:
    if not isinstance(receipt, Mapping):
        raise VaaraReceiptError("receipt must be a mapping")
    if "receipt_id" not in receipt:
        raise VaaraReceiptError("receipt_id missing")
    receipt_id = receipt["receipt_id"]
    if not isinstance(receipt_id, str) or not receipt_id:
        raise VaaraReceiptError("receipt_id must be a nonempty string")
    if "claimed" not in receipt or "recompute" not in receipt:
        raise VaaraReceiptError("claimed and recompute keys are required")
    try:
        canonical_json(receipt)
    except (TypeError, ValueError, OverflowError) as exc:
        raise VaaraReceiptError("receipt is not JSON-serializable") from exc

    claimed = receipt["claimed"]
    recompute = receipt["recompute"]
    kind = recompute.get("kind") if isinstance(recompute, Mapping) else None

    if not isinstance(claimed, Mapping) or "outcome" not in claimed:
        return _result(
            receipt_id, "NOT_RECOMPUTABLE", "claimed_outcome_absent",
            kind, None, None, None,
        )

    claimed_outcome = claimed["outcome"]
    if not isinstance(kind, str) or not kind or kind not in RECOMPUTE_KINDS:
        return _result(
            receipt_id, "NOT_RECOMPUTABLE", "recompute_kind_unknown",
            kind, claimed_outcome, None, None,
        )
    if "inputs" not in recompute:
        return _result(
            receipt_id, "NOT_RECOMPUTABLE", "recompute_inputs_absent",
            kind, claimed_outcome, None, None,
        )

    recompute_inputs = recompute["inputs"]
    try:
        recomputed = RECOMPUTE_KINDS[kind](recompute_inputs)
    except VaaraReceiptError:
        return _result(
            receipt_id, "NOT_RECOMPUTABLE", "recompute_inputs_malformed",
            kind, claimed_outcome, None, None,
        )

    digest = inputs_digest(recompute_inputs)
    if "inputs_digest" in receipt and receipt["inputs_digest"] != digest:
        return _result(
            receipt_id, "DIVERGED", "inputs_digest_mismatch",
            kind, claimed_outcome, recomputed, digest,
        )
    if recomputed == claimed_outcome:
        return _result(
            receipt_id, "VERIFIED", None, kind, claimed_outcome, recomputed, digest,
        )
    return _result(
        receipt_id, "DIVERGED", "outcome_mismatch",
        kind, claimed_outcome, recomputed, digest,
    )
