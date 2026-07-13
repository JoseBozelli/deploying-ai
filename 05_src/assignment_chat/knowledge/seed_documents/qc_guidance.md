# LC-MS omics QC guidance

Pooled QC samples are injected periodically throughout a batch to estimate measurement precision. %RSD (or %CV) across these injections is the standard precision metric — lower is better, and thresholds tighten as studies move from exploratory to quantitative/clinical use.

Batch effects appear as systematic shifts in signal correlated with injection order or batch ID rather than biology; they're usually corrected
via pooled-QC-based normalization, not by discarding data outright.

Internal standards (ISTDs) are added to every sample at a known amount; missing or aberrant ISTD signal in a sample is one of the first checks for a failed injection, independent of biological content.

Retention time drift, ion suppression, and carryover are the most common LC-MS-specific quality issues — they show up as feature-level or run-level anomalies rather than uniform noise, which is why per-feature and per-sample tiering (rather than a single dataset-wide score) is the right level of granularity for flagging problems.