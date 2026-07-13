from dataclasses import dataclass, field
from typing import Any

@dataclass
class TierCounts:
    total: int
    keep: int
    flag: int
    discard: int

@dataclass
class FeatureQualityResult:
    feature_name: str
    composite_score: float
    tier: str
    keep_flag: bool
    unstable_qc: bool
    qc_fraction_removed: float
    reason: str

    identity_quality_score: float | None = None
    integration_quality_score: float | None = None
    reproducibility_score: float | None = None

    identity_z_score: float | None = None
    integration_z_score: float | None = None

    robust_cv_percent: float | None = None
    arithmetic_cv_percent: float | None = None

@dataclass
class SampleQualityResult:
    sample_name: str
    batch: str
    injection_order: int
    sample_type: str
    tier: str

    proportion_istd_missing: float
    proportion_poor_features: float
    reason: str

    identity_flagged_percent: float | None = None
    identity_flagged_z_score: float | None = None
    identity_qc_flag: bool | None = None

    integration_flagged_percent: float | None = None
    integration_flagged_z_score: float | None = None
    integration_qc_flag: bool | None = None

    corrected_features_percent: float | None = None
    mean_log2_correction_factor: float | None = None
    correction_factor_iqr: float | None = None
    extreme_correction_percent: float | None = None
    median_polished_percent: float | None = None

    correction_warning: bool | None = None
    correction_failure: bool | None = None

@dataclass
class FeatureReproducibilityResult:
    feature_name: str
    robust_cv_percent: float | None
    arithmetic_cv_percent: float | None
    qc_fraction_removed: float
    unstable_qc: bool

@dataclass
class ReproducibilitySummary:
    total_features: int
    unstable_features: int

    median_robust_cv_percent: float | None
    maximum_robust_cv_percent: float | None

    median_arithmetic_cv_percent: float | None
    maximum_arithmetic_cv_percent: float | None

    feature_results: list[FeatureReproducibilityResult] = field(default_factory=list)

@dataclass
class QCConfigParameter:
    name: str
    value: Any
    description: str | None = None

@dataclass
class QCConfiguration:
    parameters: dict[str, QCConfigParameter] = field(default_factory=dict)

@dataclass
class DatasetQualitySummary:
    feature_tiers: TierCounts
    sample_tiers: TierCounts
    qc_sample_tiers: TierCounts
    reference_sample_tiers: TierCounts

    reproducibility: ReproducibilitySummary
    configuration: QCConfiguration

    feature_results: list[FeatureQualityResult] = field(default_factory=list)
    sample_results: list[SampleQualityResult] = field(default_factory=list)
    qc_sample_results: list[SampleQualityResult] = field(default_factory=list)
    reference_sample_results: list[SampleQualityResult] = field(default_factory=list)

    warnings: list[str] = field(default_factory=list)

@dataclass
class RetrievedDocument:
    id: str
    text: str
    metadata: dict[str, Any]
    distance: float

@dataclass
class PubMedArticle:
    pmid: str
    title: str
    abstract: str
    publication_year: int | None = None
    journal: str | None = None

@dataclass
class KnowledgeDocument:
    id: str
    text: str
    metadata: dict[str, Any]

@dataclass
class IngestionSummary:
    query: str
    candidates_found: int
    ingested_count: int
    skipped_duplicate_count: int
    skipped_low_quality_count: int
    skipped_irrelevant_count: int = 0
    ingested_pmids: list[str] = field(default_factory=list)