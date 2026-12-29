"""Core catalog loading and pairwise drug-drug interaction lookup service."""

from __future__ import annotations

import json
from itertools import combinations
from pathlib import Path
from typing import Literal

SeverityLevel = Literal["major", "moderate", "minor"]

SEVERITY_RANK: dict[str, int] = {
    "major": 3,
    "moderate": 2,
    "minor": 1,
}

DEFAULT_DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "sample_interactions.json"


def _normalize_key(raw: str) -> str:
    """Normalize drug identifiers/names for case-insensitive matching."""
    return "_".join(raw.strip().lower().replace("-", " ").split())


class InteractionService:
    """In-memory interaction lookup backed by a curated JSON dataset."""

    def __init__(self, data_path: Path = DEFAULT_DATA_PATH) -> None:
        self.data_path = data_path
        with data_path.open("r", encoding="utf-8") as handle:
            payload = json.load(handle)

        self.meta: dict[str, object] = payload.get("_meta", {})
        self.drugs: list[dict[str, str]] = sorted(
            payload.get("drugs", []),
            key=lambda d: d["name"].lower(),
        )
        self._drug_by_id: dict[str, dict[str, str]] = {}
        self._alias_to_id: dict[str, str] = {}

        for drug in self.drugs:
            drug_id = _normalize_key(drug["id"])
            self._drug_by_id[drug_id] = drug
            self._alias_to_id[drug_id] = drug_id
            self._alias_to_id[_normalize_key(drug["name"])] = drug_id
            # Support common alias inside parentheses, e.g. "Acetaminophen (Paracetamol)"
            if "(" in drug["name"] and ")" in drug["name"]:
                base = drug["name"].split("(")[0].strip()
                alt = drug["name"].split("(")[1].split(")")[0].strip()
                self._alias_to_id[_normalize_key(base)] = drug_id
                self._alias_to_id[_normalize_key(alt)] = drug_id

        self._interactions: dict[tuple[str, str], dict[str, object]] = {}
        for item in payload.get("interactions", []):
            a, b = item["pair"]
            key = self._pair_key(_normalize_key(a), _normalize_key(b))
            self._interactions[key] = item

    @staticmethod
    def _pair_key(first: str, second: str) -> tuple[str, str]:
        return (first, second) if first <= second else (second, first)

    def resolve_drug_id(self, raw: str) -> str | None:
        """Resolve a user-supplied drug ID or name to a canonical drug ID."""
        normalized = _normalize_key(raw)
        return self._alias_to_id.get(normalized)

    def list_drugs(self, query: str | None = None) -> list[dict[str, str]]:
        """Return catalog drugs, optionally filtered by name, ID, or class."""
        if not query or not query.strip():
            return list(self.drugs)
        needle = query.strip().lower()
        return [
            drug
            for drug in self.drugs
            if needle in drug["name"].lower()
            or needle in drug["id"].lower()
            or needle in drug["drug_class"].lower()
        ]

    def check_interactions(self, raw_drugs: list[str]) -> dict[str, object]:
        """Check all unique pairs among the supplied medications."""
        resolved_ids: list[str] = []
        seen: set[str] = set()
        unknown_drugs: list[str] = []

        for raw in raw_drugs:
            cleaned = raw.strip()
            if not cleaned:
                continue
            drug_id = self.resolve_drug_id(cleaned)
            if drug_id is None:
                if cleaned not in unknown_drugs:
                    unknown_drugs.append(cleaned)
                continue
            if drug_id not in seen:
                seen.add(drug_id)
                resolved_ids.append(drug_id)

        findings: list[dict[str, object]] = []
        for first_id, second_id in combinations(resolved_ids, 2):
            item = self._interactions.get(self._pair_key(first_id, second_id))
            if not item:
                continue
            findings.append(
                {
                    "drug_a": self._drug_by_id[first_id]["name"],
                    "drug_b": self._drug_by_id[second_id]["name"],
                    "severity": item["severity"],
                    "title": item["title"],
                    "mechanism": item["mechanism"],
                    "recommendation": item["recommendation"],
                }
            )

        findings.sort(
            key=lambda f: (-SEVERITY_RANK.get(str(f["severity"]), 0), str(f["drug_a"]))
        )

        counts = {"major": 0, "moderate": 0, "minor": 0}
        for finding in findings:
            sev = str(finding["severity"])
            if sev in counts:
                counts[sev] += 1

        if counts["major"] > 0:
            overall_risk = "major"
        elif counts["moderate"] > 0:
            overall_risk = "moderate"
        elif counts["minor"] > 0:
            overall_risk = "minor"
        else:
            overall_risk = "none"

        return {
            "checked_drugs": [self._drug_by_id[d]["name"] for d in resolved_ids],
            "unknown_drugs": unknown_drugs,
            "total_pairs_checked": len(resolved_ids) * (len(resolved_ids) - 1) // 2,
            "overall_risk": overall_risk,
            "summary": counts,
            "interactions": findings,
            "disclaimer": self.meta.get(
                "disclaimer",
                "Educational prototype dataset only. Not validated for clinical use.",
            ),
        }
