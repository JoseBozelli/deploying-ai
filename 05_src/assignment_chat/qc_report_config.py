"""Contract for the exported OmiQC report files."""

REPORT_FILES: dict[str, str] = {
    "feature_scores": "Feature_Scores.csv",
    "sample_tiers": "Sample_Tiers.csv",
    "qc_tiers": "QC_Tiers.csv",
    "reference_tiers": "NIST_Tiers.csv",
    "tier_summary": "Tier_Summary.csv",
    "reproducibility": "Reproducibility.csv",
    "config_snapshot": "Config_Snapshot.csv",
}

FEATURE_SCORE_COLUMNS = {
    "feature_name": "feature",
    "composite_score": "composite_score",
    "tier": "tier",
    "keep_flag": "keep_flag",
    "unstable_qc": "unstable_qc",
    "qc_fraction_removed": "qc_frac_removed",
    "reason": "reason",
    "identity_quality_score": "score_identity_quality",
    "integration_quality_score": "score_integration_quality",
    "reproducibility_score": "score_reproducibility",
    "identity_z_score": "identity_z",
    "integration_z_score": "integration_z",
    "robust_cv_percent": "cv_robust_pct",
    "arithmetic_cv_percent": "cv_arithmetic_pct",
}

SAMPLE_TIER_COLUMNS = {
    "sample_name": "name",
    "batch": "batch",
    "injection_order": "injection_order",
    "sample_type": "type",
    "tier": "sample_tier",
    "proportion_istd_missing": "p_istd_missing",
    "proportion_poor_features": "p_poor_features",
    "reason": "sample_reason",
    "identity_flagged_percent": "s5_pct_features_flagged",
    "identity_flagged_z_score": "s5_pct_features_flagged_z",
    "identity_qc_flag": "s5_flag_identity_qc",
    "integration_flagged_percent": "s6_pct_features_flagged",
    "integration_flagged_z_score": "s6_pct_features_flagged_z",
    "integration_qc_flag": "s6_flag_integration_qc",
    "corrected_features_percent": "s8_area_area_pct_features_corrected",
    "mean_log2_correction_factor": "s8_area_area_mean_log2_cf",
    "correction_factor_iqr": "s8_area_area_iqr_log2_cf",
    "extreme_correction_percent": "s8_area_area_pct_features_extreme_cf",
    "median_polished_percent": "s8_area_area_pct_features_median_polished",
    "correction_warning": "s8_area_area_flag_warn_correction",
    "correction_failure": "s8_area_area_flag_fail_correction",
}

REPRODUCIBILITY_COLUMNS = {
    "feature_name": "feature",
    "robust_cv_percent": "cv_robust_pct",
    "arithmetic_cv_percent": "cv_arithmetic_pct",
    "qc_fraction_removed": "qc_frac_removed",
    "unstable_qc": "unstable_qc",
}

TIER_SUMMARY_COLUMNS = {
    "object_type": "Object",
    "tier": "Tier",
    "count": "Count",
    "percentage": "Pct",
}

CONFIG_COLUMNS = {
    "parameter": "Parameter",
    "value": "Value",
    "description": "Description",
}

EXPECTED_COLUMNS: dict[str, set[str]] = {
    "feature_scores": set(FEATURE_SCORE_COLUMNS.values()),
    "sample_tiers": set(SAMPLE_TIER_COLUMNS.values()),
    "qc_tiers": set(SAMPLE_TIER_COLUMNS.values()),
    "reference_tiers": set(SAMPLE_TIER_COLUMNS.values()),
    "tier_summary": set(TIER_SUMMARY_COLUMNS.values()),
    "reproducibility": set(REPRODUCIBILITY_COLUMNS.values()),
    "config_snapshot": set(CONFIG_COLUMNS.values()),
}

REQUIRED_SHEETS = set(REPORT_FILES.keys())

TIER_LABEL_TOTAL = "—"
TIER_LABEL_KEEP = "Keep"
TIER_LABEL_FLAG = "Flag"
TIER_LABEL_DISCARD = "Discard"

ATTENTION_TIER_LABELS = {TIER_LABEL_FLAG.upper(), TIER_LABEL_DISCARD.upper()}

DEFAULT_ATTENTION_ITEMS_LIMIT = 20