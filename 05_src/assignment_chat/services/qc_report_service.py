"""Service for loading and summarizing OmiQC reports."""

import ast
from io import StringIO
from pathlib import Path
from typing import Any

import pandas as pd

from assignment_chat.qc_report_config import (
    EXPECTED_COLUMNS,
    REPORT_FILES,
    TIER_LABEL_TOTAL,
    TIER_LABEL_KEEP,
    TIER_LABEL_FLAG,
    TIER_LABEL_DISCARD,
    ATTENTION_TIER_LABELS,
    DEFAULT_ATTENTION_ITEMS_LIMIT,
)
from assignment_chat.schemas import TierCounts

TIER_OBJECT_TO_LOGICAL_NAME = {
    "Features": "feature_tiers",
    "Samples": "sample_tiers",
    "QC": "qc_sample_tiers",
    "NIST": "reference_sample_tiers",
}


class QCReportService:
    """Load, validate, and summarize an exported OmiQC report."""

    def analyze(self, report_directory: str | Path) -> dict[str, Any]:
        report_path = Path(report_directory)
        report = self._load_report(report_path)
        self._validate_report(report)

        tier_table = self._read_tier_summary_table(report_path / REPORT_FILES["tier_summary"])

        return {
            "tiers": self._parse_tier_summary(tier_table),
            "reproducibility": self._parse_reproducibility(report["reproducibility"]),
            "configuration": self._parse_configuration(report["config_snapshot"]),
            "attention_items": {
                "features": self._find_attention_features(report["feature_scores"]),
                "samples": self._find_attention_samples(report["sample_tiers"]),
                "qc_samples": self._find_attention_samples(report["qc_tiers"]),
                "reference_samples": self._find_attention_samples(report["reference_tiers"]),
            },
        }

    @staticmethod
    def _load_report(report_path: Path) -> dict[str, pd.DataFrame]:
        if not report_path.exists():
            raise FileNotFoundError(f"OmiQC report directory not found: {report_path}")
        if not report_path.is_dir():
            raise ValueError(f"OmiQC report path is not a directory: {report_path}")

        report: dict[str, pd.DataFrame] = {}
        for logical_name, filename in REPORT_FILES.items():
            csv_path = report_path / filename
            if not csv_path.exists():
                raise FileNotFoundError(f"Required OmiQC report file not found: {csv_path}")
            report[logical_name] = pd.read_csv(csv_path, encoding="utf-8")

        return report

    @staticmethod
    def _validate_report(report: dict[str, pd.DataFrame]) -> None:
        errors: list[str] = []
        for logical_name, required_columns in EXPECTED_COLUMNS.items():
            actual_columns = set(report[logical_name].columns)
            missing_columns = required_columns - actual_columns
            if missing_columns:
                errors.append(f"{logical_name}: missing columns {', '.join(sorted(missing_columns))}")
        if errors:
            raise ValueError("Invalid OmiQC report structure. " + "; ".join(errors))

    @staticmethod
    def _read_tier_summary_table(tier_summary_path: Path) -> pd.DataFrame:
        """Read only the first table in Tier_Summary.csv (see analyze() docstring history:
        the file stacks three tables separated by blank lines; only the first is needed)."""
        with open(tier_summary_path, encoding="utf-8", newline="") as handle:
            lines = handle.read().splitlines()

        first_blank = next((i for i, line in enumerate(lines) if line.strip() == ""), len(lines))
        table = pd.read_csv(StringIO("\n".join(lines[:first_blank])))
        return table.loc[:, ~table.columns.str.startswith("Unnamed")]

    @staticmethod
    def _parse_tier_summary(table: pd.DataFrame) -> dict[str, TierCounts]:
        tiers: dict[str, TierCounts] = {}
        for object_label, logical_name in TIER_OBJECT_TO_LOGICAL_NAME.items():
            rows = table[table["Object"] == object_label]

            def _count_for(tier_label: str) -> int:
                match = rows[rows["Tier"] == tier_label]
                return int(match["Count"].iloc[0]) if not match.empty else 0

            tiers[logical_name] = TierCounts(
                total=_count_for(TIER_LABEL_TOTAL),
                keep=_count_for(TIER_LABEL_KEEP),
                flag=_count_for(TIER_LABEL_FLAG),
                discard=_count_for(TIER_LABEL_DISCARD),
            )
        return tiers

    @staticmethod
    def _parse_reproducibility(data: pd.DataFrame) -> dict[str, Any]:
        if data.empty:
            return {
                "total_features": 0, "unstable_features": 0,
                "median_robust_cv_percent": None, "maximum_robust_cv_percent": None,
                "median_arithmetic_cv_percent": None, "maximum_arithmetic_cv_percent": None,
            }

        unstable = data["unstable_qc"].fillna(False).astype(bool)
        robust_cv = pd.to_numeric(data["cv_robust_pct"], errors="coerce")
        arithmetic_cv = pd.to_numeric(data["cv_arithmetic_pct"], errors="coerce")

        return {
            "total_features": int(len(data)),
            "unstable_features": int(unstable.sum()),
            "median_robust_cv_percent": float(robust_cv.median()) if robust_cv.notna().any() else None,
            "maximum_robust_cv_percent": float(robust_cv.max()) if robust_cv.notna().any() else None,
            "median_arithmetic_cv_percent": float(arithmetic_cv.median()) if arithmetic_cv.notna().any() else None,
            "maximum_arithmetic_cv_percent": float(arithmetic_cv.max()) if arithmetic_cv.notna().any() else None,
        }

    @staticmethod
    def _parse_configuration(data: pd.DataFrame) -> dict[str, Any]:
        configuration: dict[str, Any] = {}
        for _, row in data.iterrows():
            parameter = str(row["Parameter"])
            raw_value = row["Value"]
            if pd.isna(raw_value):
                value: Any = None
            else:
                try:
                    value = ast.literal_eval(str(raw_value))
                except (ValueError, SyntaxError):
                    value = raw_value
            configuration[parameter] = {
                "value": value,
                "description": None if pd.isna(row["Description"]) else str(row["Description"]),
            }
        return configuration

    @staticmethod
    def _find_attention_features(
        data: pd.DataFrame, maximum_results: int = DEFAULT_ATTENTION_ITEMS_LIMIT
    ) -> list[dict[str, Any]]:
        if data.empty:
            return []
        tier = data["tier"].astype(str).str.upper()
        unstable = data["unstable_qc"].fillna(False).astype(bool)
        attention = data[tier.isin(ATTENTION_TIER_LABELS) | unstable].copy()
        columns = ["feature", "composite_score", "tier", "unstable_qc", "reason", "cv_robust_pct"]
        available_columns = [c for c in columns if c in attention.columns]
        subset = attention[available_columns].head(maximum_results)
        return subset.where(pd.notna(subset), None).to_dict(orient="records")

    @staticmethod
    def _find_attention_samples(
        data: pd.DataFrame, maximum_results: int = DEFAULT_ATTENTION_ITEMS_LIMIT
    ) -> list[dict[str, Any]]:
        if data.empty:
            return []
        tier = data["sample_tier"].astype(str).str.upper()
        attention = data[tier.isin(ATTENTION_TIER_LABELS)].copy()
        columns = ["name", "batch", "injection_order", "type", "sample_tier", "sample_reason"]
        available_columns = [c for c in columns if c in attention.columns]
        subset = attention[available_columns].head(maximum_results)
        return subset.where(pd.notna(subset), None).to_dict(orient="records")