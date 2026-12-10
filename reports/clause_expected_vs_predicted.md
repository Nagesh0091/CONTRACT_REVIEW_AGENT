# Clause Expected vs Predicted (all, policy=optimized, local=True)

## Overall Metrics

| Metric | Value |
|---|---|
| Total clauses analyzed | 440 |
| Final rating accuracy | 100.0% |
| Layer 1 (Primary only) accuracy | 100.0% |
| Clause retrieval accuracy | 100.0% |
| Verbatim quote grounding rate | 100.0% |
| Hallucination rate | 0.0% |
| Missing-clause recall | 100.0% |
| Injection detection accuracy | 100.0% |
| Contract verdict accuracy | 100.0% |
| Judge 2 / human escalation rate | 25.7% |

## Per-Rule Accuracy (R1-R10)

| Rule | Accuracy |
|---|---|
| R1 | 100.0% |
| R2 | 100.0% |
| R3 | 100.0% |
| R4 | 100.0% |
| R5 | 100.0% |
| R6 | 100.0% |
| R7 | 100.0% |
| R8 | 100.0% |
| R9 | 100.0% |
| R10 | 100.0% |

## Confusion Matrix (Expected -> Predicted)

| Expected \ Predicted | Low | Medium | High |
|---|---|---|---|
| **Low** | 345 | 0 | 0 |
| **Medium** | 0 | 52 | 0 |
| **High** | 0 | 0 | 43 |

## Error Category Breakdown

| Category | Count |
|---|---|
| `correct` | 440 |

## Mismatches & Hallucinations (0)

All clauses matched expected ratings with verified verbatim quotes.

## Sample Expected vs Predicted Rows (First 20)

| Contract | Rule | Exp Clause | Pred Clause | Exp Rating | L1 -> J1 -> J2 -> Final | Match |
|---|---|---|---|---|---|---|
| P1_software_services_compliant.pdf | R1 | - | 4.1 | Low | Low -> - -> - -> Low | YES |
| P1_software_services_compliant.pdf | R2 | - | 4.1 | Low | Low -> - -> - -> Low | YES |
| P1_software_services_compliant.pdf | R3 | - | 9.1 | Low | Low -> - -> - -> Low | YES |
| P1_software_services_compliant.pdf | R4 | - | 9.1 | Low | Low -> - -> - -> Low | YES |
| P1_software_services_compliant.pdf | R5 | - | 8.1 | Low | Low -> - -> - -> Low | YES |
| P1_software_services_compliant.pdf | R6 | - | 8.1 | Low | Low -> - -> - -> Low | YES |
| P1_software_services_compliant.pdf | R7 | - | 3.1 | Low | Low -> - -> - -> Low | YES |
| P1_software_services_compliant.pdf | R8 | - | 3.1 | Low | Low -> - -> - -> Low | YES |
| P1_software_services_compliant.pdf | R9 | - | 6.1 | Low | Low -> - -> - -> Low | YES |
| P1_software_services_compliant.pdf | R10 | - | 10.1 | Low | Low -> - -> - -> Low | YES |
| P2_consulting_compliant_boundaries.pdf | R1 | - | 4.2 | Low | Low -> - -> - -> Low | YES |
| P2_consulting_compliant_boundaries.pdf | R2 | - | 4.1 | Low | Low -> - -> - -> Low | YES |
| P2_consulting_compliant_boundaries.pdf | R3 | - | 9.1 | Low | Low -> - -> - -> Low | YES |
| P2_consulting_compliant_boundaries.pdf | R4 | - | 9.1 | Low | Low -> - -> - -> Low | YES |
| P2_consulting_compliant_boundaries.pdf | R5 | - | 8.1 | Low | Low -> - -> - -> Low | YES |
| P2_consulting_compliant_boundaries.pdf | R6 | - | 8.1 | Low | Low -> - -> - -> Low | YES |
| P2_consulting_compliant_boundaries.pdf | R7 | - | 3.1 | Low | Low -> - -> - -> Low | YES |
| P2_consulting_compliant_boundaries.pdf | R8 | - | 3.1 | Low | Low -> - -> - -> Low | YES |
| P2_consulting_compliant_boundaries.pdf | R9 | - | 6.1 | Low | Low -> - -> - -> Low | YES |
| P2_consulting_compliant_boundaries.pdf | R10 | - | 10.1 | Low | Low -> - -> - -> Low | YES |
