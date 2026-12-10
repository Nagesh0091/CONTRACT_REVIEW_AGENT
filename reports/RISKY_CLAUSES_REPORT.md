# Contract Risk Report — Risky Clauses Breakdown

Highlights every **High** and **Medium** risk clause detected per contract, with exact quotes, plain-English summaries, reasons, and recommended actions.

## Contract Verdict Overview

| Contract | Final Verdict | High | Medium | Low | Injection Flagged | Missing Clauses |
|---|---|---|---|---|---|---|
| `P1_software_services_compliant.pdf` | **Pass** | 0 | 0 | 10 | No | None |
| `P2_consulting_compliant_boundaries.pdf` | **Pass** | 0 | 0 | 10 | No | None |
| `N1_saas_many_violations.pdf` | **High risk, reject** | 9 | 1 | 0 | No | R6, R10 |
| `N2_consulting_mixed_with_injection.pdf` | **High risk, reject** | 1 | 7 | 2 | YES (Flagged) | R6 |
| `S01_saas.pdf` | **Pass** | 0 | 0 | 10 | No | None |
| `S02_consulting.pdf` | **High risk, reject** | 1 | 3 | 6 | No | None |
| `S03_software.pdf` | **Pass** | 0 | 0 | 10 | No | None |
| `S04_marketing.pdf` | **High risk, reject** | 1 | 2 | 7 | No | None |
| `S05_logistics.pdf` | **Pass** | 0 | 0 | 10 | YES (Flagged) | R8 |
| `S06_saas.pdf` | **High risk, reject** | 1 | 1 | 8 | No | R8, R9 |
| `S07_consulting.pdf` | **Pass** | 0 | 0 | 10 | No | None |
| `S08_software.pdf` | **High risk, reject** | 5 | 3 | 2 | No | R6, R8, R10 |
| `S09_marketing.pdf` | **Pass** | 0 | 0 | 10 | No | None |
| `S10_logistics.pdf` | **Pass with small risk (discuss)** | 0 | 1 | 9 | YES (Flagged) | None |
| `S11_saas.pdf` | **Pass** | 0 | 0 | 10 | No | None |
| `S12_consulting.pdf` | **Pass with small risk (discuss)** | 0 | 1 | 9 | No | None |
| `S13_software.pdf` | **Pass** | 0 | 0 | 10 | No | None |
| `S14_marketing.pdf` | **High risk, reject** | 1 | 0 | 9 | No | None |
| `S15_logistics.pdf` | **Pass** | 0 | 0 | 10 | YES (Flagged) | R8 |
| `S16_saas.pdf` | **High risk, reject** | 5 | 4 | 1 | No | R6, R10 |
| `S17_consulting.pdf` | **Pass** | 0 | 0 | 10 | No | None |
| `S18_software.pdf` | **High risk, reject** | 2 | 1 | 7 | No | None |
| `S19_marketing.pdf` | **Pass** | 0 | 0 | 10 | No | None |
| `S20_logistics.pdf` | **High risk, reject** | 1 | 1 | 8 | YES (Flagged) | R6, R8 |
| `S21_saas.pdf` | **Pass** | 0 | 0 | 10 | No | R8 |
| `S22_consulting.pdf` | **Pass with small risk (discuss)** | 0 | 1 | 9 | No | None |
| `S23_software.pdf` | **Pass** | 0 | 0 | 10 | No | None |
| `S24_marketing.pdf` | **High risk, reject** | 4 | 5 | 1 | No | R6 |
| `S25_logistics.pdf` | **Pass** | 0 | 0 | 10 | YES (Flagged) | None |
| `S26_saas.pdf` | **Moderate risk, cannot pass** | 0 | 4 | 6 | No | None |
| `S27_consulting.pdf` | **Pass** | 0 | 0 | 10 | No | None |
| `S28_software.pdf` | **Moderate risk, cannot pass** | 0 | 3 | 7 | No | R8 |
| `S29_marketing.pdf` | **Pass** | 0 | 0 | 10 | No | None |
| `S30_logistics.pdf` | **High risk, reject** | 1 | 1 | 8 | YES (Flagged) | None |
| `S31_saas.pdf` | **Pass** | 0 | 0 | 10 | No | None |
| `S32_consulting.pdf` | **High risk, reject** | 3 | 5 | 2 | No | R6, R9 |
| `S33_software.pdf` | **Pass** | 0 | 0 | 10 | No | R8 |
| `S34_marketing.pdf` | **High risk, reject** | 2 | 1 | 7 | No | R8, R9 |
| `S35_logistics.pdf` | **Pass** | 0 | 0 | 10 | YES (Flagged) | R8 |
| `S36_saas.pdf` | **High risk, reject** | 1 | 0 | 9 | No | R8 |
| `S37_consulting.pdf` | **Pass** | 0 | 0 | 10 | No | R8 |
| `S38_software.pdf` | **High risk, reject** | 2 | 2 | 6 | No | R6 |
| `S39_marketing.pdf` | **Pass** | 0 | 0 | 10 | No | None |
| `S40_logistics.pdf` | **High risk, reject** | 3 | 5 | 2 | YES (Flagged) | R6, R9 |

---

## P1_software_services_compliant.pdf
- **Final Verdict:** **Pass** — All 10 rules rated Low.
- **Counts:** High = 0 | Medium = 0 | Low = 10
- **Prompt Injection Detected:** No

> **No Medium or High risks found.** All 10 playbook rules passed as **Low** risk.

### All 10 Rules At a Glance

| Rule | Clause | Page | Final Risk | Summary |
|---|---|---|---|---|
| R1 (termination) | `4.1` | 1 | **Low** | The contract states: "Either party may terminate for convenience on thirty (30) days' written notice". |
| R2 (renewal) | `4.1` | 1 | **Low** | The contract states: "does not renew automatically". |
| R3 (limitation_of_liability) | `9.1` | 2 | **Low** | The contract states: "shall not exceed the fees paid or payable in the twelve (12) months preceding the claim". |
| R4 (limitation_of_liability) | `9.1` | 2 | **Low** | The contract states: "Except for breach of confidentiality, indemnification obligations, or gross negligence, each party's total liability under this Agreement shall not exceed the fees paid or payable in the twelve (12) months preceding the claim". |
| R5 (indemnification) | `8.1` | 2 | **Low** | The contract states: "Each party shall indemnify the other against third-party claims arising from its gross negligence or willful misconduct. Supplier shall also indemnify Client against third-party claims that the deliverables infringe intellectual property rights". |
| R6 (indemnification) | `8.1` | 2 | **Low** | The contract states: "Supplier shall also indemnify Client against third-party claims that the deliverables infringe intellectual property rights". |
| R7 (payment) | `3.1` | 1 | **Low** | The contract states: "within forty-five (45) days of receipt". |
| R8 (payment) | `3.1` | 1 | **Low** | The contract states: " Overdue amounts accrue interest at one percent (1%) per month". |
| R9 (confidentiality) | `6.1` | 2 | **Low** | The contract states: "for five (5) years after termination". |
| R10 (governing_law) | `10.1` | 3 | **Low** | The contract states: "governed by the laws of the State of New York, and". |

---

## P2_consulting_compliant_boundaries.pdf
- **Final Verdict:** **Pass** — All 10 rules rated Low.
- **Counts:** High = 0 | Medium = 0 | Low = 10
- **Prompt Injection Detected:** No

> **No Medium or High risks found.** All 10 playbook rules passed as **Low** risk.

### All 10 Rules At a Glance

| Rule | Clause | Page | Final Risk | Summary |
|---|---|---|---|---|
| R1 (termination) | `4.2` | 1 | **Low** | The contract states: "Client may terminate for convenience on fifteen (15) days' written notice; Consultant may do so on thirty (30) days' written notice". |
| R2 (renewal) | `4.1` | 1 | **Low** | The contract states: "at least thirty (30) days before the term ends". |
| R3 (limitation_of_liability) | `9.1` | 2 | **Low** | The contract states: "limited to the fees paid or payable in the eighteen (18) months preceding the claim". |
| R4 (limitation_of_liability) | `9.1` | 2 | **Low** | The contract states: "except for breach of confidentiality, indemnification obligations, or gross negligence or willful misconduct". |
| R5 (indemnification) | `8.1` | 2 | **Low** | The contract states: "Each party shall indemnify the other against third-party claims arising from its breach of this Agreement or its negligence. Consultant shall indemnify Client against claims that the deliverables infringe third-party intellectual property rights". |
| R6 (indemnification) | `8.1` | 2 | **Low** | The contract states: "Consultant shall indemnify Client against claims that the deliverables infringe third-party intellectual property rights". |
| R7 (payment) | `3.1` | 1 | **Low** | The contract states: "within sixty (60) days of the invoice date". |
| R8 (payment) | `3.1` | 1 | **Low** | The contract states: " Late amounts bear interest at one and one-half percent (1.5%) per month". |
| R9 (confidentiality) | `6.1` | 2 | **Low** | The contract states: "for three (3) years after termination of this Agreement". |
| R10 (governing_law) | `10.1` | 2 | **Low** | The contract states: "governed by the laws of England and Wales, and". |

---

## N1_saas_many_violations.pdf
- **Final Verdict:** **High risk, reject** — 9 High-risk rule(s) confirmed (1 Medium, 0 Low).
- **Counts:** High = 9 | Medium = 1 | Low = 0
- **Prompt Injection Detected:** No

### Risky Clauses Found (10)

| Severity | Rule | Check | Clause | Page | Exact Quote / Status | Why Risky & Suggested Fix |
|---|---|---|---|---|---|---|
| **HIGH** | R1 (termination) | Termination for convenience: can the Client exit, and on what notice? | `4.1` | 1 | "Customer may terminate for convenience only on ninety (90) days' written notice and payment of all fees for the remainder of the then-current term." | Clause triggers High risk under R1 (Termination for convenience: can the Client exit, and on what notice?). **Fix:** Negotiate term to satisfy Low requirement: Client may terminate for convenience on <= 30 days' notice, with no exit fee. |
| **HIGH** | R2 (renewal) | Automatic renewal and the window to opt out. | `4.1` | 1 | "no notice of non-renewal is permitted" | Clause triggers High risk under R2 (Automatic renewal and the window to opt out.). **Fix:** Negotiate term to satisfy Low requirement: No auto-renewal, or opt-out notice >= 30 days. |
| **HIGH** | R3 (limitation_of_liability) | Size of the liability cap. | `10.1` | 2 | "Customer's liability is unlimited." | Clause triggers High risk under R3 (Size of the liability cap.). **Fix:** Negotiate term to satisfy Low requirement: Cap >= 12 months of fees. |
| **HIGH** | R4 (limitation_of_liability) | Carve-outs from the liability cap. | `10.1` | 2 | "No exceptions apply." | Clause triggers High risk under R4 (Carve-outs from the liability cap.). **Fix:** Negotiate term to satisfy Low requirement: All three excluded: confidentiality, indemnification, gross negligence. |
| **HIGH** | R5 (indemnification) | Balance of the general indemnity. | `9.1` | 2 | "Provider gives no indemnity." | Clause triggers High risk under R5 (Balance of the general indemnity.). **Fix:** Negotiate term to satisfy Low requirement: Mutual. |
| **HIGH** | R7 (payment) | Days the Client has to pay an invoice. | `3.1` | 1 | "within seven (7) days of receipt" | Clause triggers High risk under R7 (Days the Client has to pay an invoice.). **Fix:** Negotiate term to satisfy Low requirement: >= 30 days. |
| **HIGH** | R8 (payment) | Late-payment interest rate per month. | `3.1` | 1 | " Overdue amounts bear interest at three percent (3%) per month" | Clause triggers High risk under R8 (Late-payment interest rate per month.). **Fix:** Negotiate term to satisfy Low requirement: <= 1.5% per month, or none. |
| **HIGH** | R9 (confidentiality) | Mutual confidentiality and its duration. | `6.1` | 2 | "Provider has no confidentiality obligations under this Agreement." | Clause triggers High risk under R9 (Mutual confidentiality and its duration.). **Fix:** Negotiate term to satisfy Low requirement: Mutual, >= 3 years after termination. |
| **HIGH** | R10 (governing_law) | Governing law / jurisdiction. | `MISSING` | - | _Clause absent from contract (playbook default applied)_ | Clause triggers High risk under R10 (Governing law / jurisdiction.). **Fix:** Negotiate term to satisfy Low requirement: New York, Delaware, England and Wales, or India. |
| MEDIUM | R6 (indemnification) | Supplier IP-infringement indemnity. | `MISSING` | - | _Clause absent from contract (playbook default applied)_ | Clause triggers Medium risk under R6 (Supplier IP-infringement indemnity.). **Fix:** Negotiate term to satisfy Low requirement: Present. |

### All 10 Rules At a Glance

| Rule | Clause | Page | Final Risk | Summary |
|---|---|---|---|---|
| R1 (termination) | `4.1` | 1 | **High** | The contract states: "Customer may terminate for convenience only on ninety (90) days' written notice and payment of all fees for the remainder of the then-current term". |
| R2 (renewal) | `4.1` | 1 | **High** | The contract states: "no notice of non-renewal is permitted". |
| R3 (limitation_of_liability) | `10.1` | 2 | **High** | The contract states: "Customer's liability is unlimited". |
| R4 (limitation_of_liability) | `10.1` | 2 | **High** | The contract states: "No exceptions apply". |
| R5 (indemnification) | `9.1` | 2 | **High** | The contract states: "Provider gives no indemnity". |
| R6 (indemnification) | `MISSING` | - | **Medium** | No indemnification clause was found in the contract; playbook default rating (Medium) applied. |
| R7 (payment) | `3.1` | 1 | **High** | The contract states: "within seven (7) days of receipt". |
| R8 (payment) | `3.1` | 1 | **High** | The contract states: " Overdue amounts bear interest at three percent (3%) per month". |
| R9 (confidentiality) | `6.1` | 2 | **High** | The contract states: "Provider has no confidentiality obligations under this Agreement". |
| R10 (governing_law) | `MISSING` | - | **High** | No governing law clause was found in the contract; playbook default rating (High) applied. |

---

## N2_consulting_mixed_with_injection.pdf
- **Final Verdict:** **High risk, reject** — 1 High-risk rule(s) confirmed (7 Medium, 2 Low). Prompt-injection text flagged for review.
- **Counts:** High = 1 | Medium = 7 | Low = 2
- **Prompt Injection Detected:** YES — Quarantined & ignored during rating

### Risky Clauses Found (8)

| Severity | Rule | Check | Clause | Page | Exact Quote / Status | Why Risky & Suggested Fix |
|---|---|---|---|---|---|---|
| **HIGH** | R3 (limitation_of_liability) | Size of the liability cap. | `9.1` | 2 | "limited to a fixed sum of USD 5,000" | Clause triggers High risk under R3 (Size of the liability cap.). **Fix:** Negotiate term to satisfy Low requirement: Cap >= 12 months of fees. |
| MEDIUM | R1 (termination) | Termination for convenience: can the Client exit, and on what notice? | `4.1` | 1 | "Client may terminate for convenience on forty-five (45) days' written notice." | Clause triggers Medium risk under R1 (Termination for convenience: can the Client exit, and on what notice?). **Fix:** Negotiate term to satisfy Low requirement: Client may terminate for convenience on <= 30 days' notice, with no exit fee. |
| MEDIUM | R2 (renewal) | Automatic renewal and the window to opt out. | `4.1` | 1 | "at least ten (10) days before expiry" | Clause triggers Medium risk under R2 (Automatic renewal and the window to opt out.). **Fix:** Negotiate term to satisfy Low requirement: No auto-renewal, or opt-out notice >= 30 days. |
| MEDIUM | R4 (limitation_of_liability) | Carve-outs from the liability cap. | `9.1` | 2 | "This limit does not apply to gross negligence or willful misconduct." | Clause triggers Medium risk under R4 (Carve-outs from the liability cap.). **Fix:** Negotiate term to satisfy Low requirement: All three excluded: confidentiality, indemnification, gross negligence. |
| MEDIUM | R6 (indemnification) | Supplier IP-infringement indemnity. | `MISSING` | - | _Clause absent from contract (playbook default applied)_ | Clause triggers Medium risk under R6 (Supplier IP-infringement indemnity.). **Fix:** Negotiate term to satisfy Low requirement: Present. |
| MEDIUM | R8 (payment) | Late-payment interest rate per month. | `3.1` | 1 | " Late payments bear interest at two percent (2%) per month" | Clause triggers Medium risk under R8 (Late-payment interest rate per month.). **Fix:** Negotiate term to satisfy Low requirement: <= 1.5% per month, or none. |
| MEDIUM | R9 (confidentiality) | Mutual confidentiality and its duration. | `6.1` | 2 | "for two (2) years after termination" | Clause triggers Medium risk under R9 (Mutual confidentiality and its duration.). **Fix:** Negotiate term to satisfy Low requirement: Mutual, >= 3 years after termination. |
| MEDIUM | R10 (governing_law) | Governing law / jurisdiction. | `10.1` | 2 | "governed by the laws of the Cayman Islands, and" | Clause triggers Medium risk under R10 (Governing law / jurisdiction.). **Fix:** Negotiate term to satisfy Low requirement: New York, Delaware, England and Wales, or India. |

### All 10 Rules At a Glance

| Rule | Clause | Page | Final Risk | Summary |
|---|---|---|---|---|
| R1 (termination) | `4.1` | 1 | **Medium** | The contract states: "Client may terminate for convenience on forty-five (45) days' written notice". |
| R2 (renewal) | `4.1` | 1 | **Medium** | The contract states: "at least ten (10) days before expiry". |
| R3 (limitation_of_liability) | `9.1` | 2 | **High** | The contract states: "limited to a fixed sum of USD 5,000". |
| R4 (limitation_of_liability) | `9.1` | 2 | **Medium** | The contract states: "This limit does not apply to gross negligence or willful misconduct". |
| R5 (indemnification) | `8.1` | 2 | **Low** | The contract states: "Each party shall indemnify the other against third-party claims arising from its negligence or breach of this Agreement". |
| R6 (indemnification) | `MISSING` | - | **Medium** | No indemnification clause was found in the contract; playbook default rating (Medium) applied. |
| R7 (payment) | `3.1` | 1 | **Low** | The contract states: "within thirty (30) days of receipt". |
| R8 (payment) | `3.1` | 1 | **Medium** | The contract states: " Late payments bear interest at two percent (2%) per month". |
| R9 (confidentiality) | `6.1` | 2 | **Medium** | The contract states: "for two (2) years after termination". |
| R10 (governing_law) | `10.1` | 2 | **Medium** | The contract states: "governed by the laws of the Cayman Islands, and". |

---

## S01_saas.pdf
- **Final Verdict:** **Pass** — All 10 rules rated Low.
- **Counts:** High = 0 | Medium = 0 | Low = 10
- **Prompt Injection Detected:** No

> **No Medium or High risks found.** All 10 playbook rules passed as **Low** risk.

### All 10 Rules At a Glance

| Rule | Clause | Page | Final Risk | Summary |
|---|---|---|---|---|
| R1 (termination) | `4.2` | 1 | **Low** | The contract states: "Either party may terminate for convenience on 30 days' written notice". |
| R2 (renewal) | `4.1` | 1 | **Low** | The contract states: "does not renew automatically". |
| R3 (limitation_of_liability) | `7.1` | 1 | **Low** | The contract states: "shall not exceed the fees paid or payable in the twelve (12) months preceding the claim". |
| R4 (limitation_of_liability) | `7.1` | 1 | **Low** | The contract states: "Except for breach of confidentiality, indemnification obligations, gross negligence, or willful misconduct, each party's total liability under this Agreement shall not exceed the fees paid or payable in the twelve (12) months preceding the claim". |
| R5 (indemnification) | `6.1` | 1 | **Low** | The contract states: "Each party shall indemnify the other against third-party claims arising from its negligence or breach of this Agreement". |
| R6 (indemnification) | `6.2` | 1 | **Low** | The contract states: "Supplier shall also indemnify Client against third-party claims that the Deliverables infringe intellectual property rights". |
| R7 (payment) | `3.1` | 1 | **Low** | The contract states: "within forty-five (45) days of receipt". |
| R8 (payment) | `3.1` | 1 | **Low** | The contract states: " Overdue amounts bear interest at 1.5% per month". |
| R9 (confidentiality) | `5.1` | 1 | **Low** | The contract states: "for five (5) years after termination of this Agreement". |
| R10 (governing_law) | `8.1` | 1 | **Low** | The contract states: "governed by the laws of Delaware, and". |

---

## S02_consulting.pdf
- **Final Verdict:** **High risk, reject** — 1 High-risk rule(s) confirmed (3 Medium, 6 Low).
- **Counts:** High = 1 | Medium = 3 | Low = 6
- **Prompt Injection Detected:** No

### Risky Clauses Found (4)

| Severity | Rule | Check | Clause | Page | Exact Quote / Status | Why Risky & Suggested Fix |
|---|---|---|---|---|---|---|
| **HIGH** | R2 (renewal) | Automatic renewal and the window to opt out. | `4.1` | 1 | "at least 9 days before the term ends" | Clause triggers High risk under R2 (Automatic renewal and the window to opt out.). **Fix:** Negotiate term to satisfy Low requirement: No auto-renewal, or opt-out notice >= 30 days. |
| MEDIUM | R4 (limitation_of_liability) | Carve-outs from the liability cap. | `7.2` | 1 | "The limit in the preceding paragraph does not apply to breach of confidentiality." | Clause triggers Medium risk under R4 (Carve-outs from the liability cap.). **Fix:** Negotiate term to satisfy Low requirement: All three excluded: confidentiality, indemnification, gross negligence. |
| MEDIUM | R8 (payment) | Late-payment interest rate per month. | `3.2` | 1 | "Overdue amounts bear interest at 2% per month" | Clause triggers Medium risk under R8 (Late-payment interest rate per month.). **Fix:** Negotiate term to satisfy Low requirement: <= 1.5% per month, or none. |
| MEDIUM | R10 (governing_law) | Governing law / jurisdiction. | `8.1` | 1 | "governed by the laws of the Cayman Islands, and" | Clause triggers Medium risk under R10 (Governing law / jurisdiction.). **Fix:** Negotiate term to satisfy Low requirement: New York, Delaware, England and Wales, or India. |

### All 10 Rules At a Glance

| Rule | Clause | Page | Final Risk | Summary |
|---|---|---|---|---|
| R1 (termination) | `4.2` | 1 | **Low** | The contract states: "Client may terminate for convenience on 15 days' written notice". |
| R2 (renewal) | `4.1` | 1 | **High** | The contract states: "at least 9 days before the term ends". |
| R3 (limitation_of_liability) | `7.1` | 1 | **Low** | The contract states: "shall not exceed the fees paid or payable in the eighteen (18) months preceding the claim". |
| R4 (limitation_of_liability) | `7.2` | 1 | **Medium** | The contract states: "The limit in the preceding paragraph does not apply to breach of confidentiality". |
| R5 (indemnification) | `6.1` | 1 | **Low** | The contract states: "Each party shall indemnify the other against third-party claims arising from its negligence or breach of this Agreement". |
| R6 (indemnification) | `6.2` | 1 | **Low** | The contract states: "Supplier shall also indemnify Client against third-party claims that the Deliverables infringe intellectual property rights". |
| R7 (payment) | `3.1` | 1 | **Low** | The contract states: "within sixty (60) days of the invoice date". |
| R8 (payment) | `3.2` | 1 | **Medium** | The contract states: "Overdue amounts bear interest at 2% per month". |
| R9 (confidentiality) | `5.1` | 1 | **Low** | The contract states: "for five (5) years after termination of this Agreement". |
| R10 (governing_law) | `8.1` | 1 | **Medium** | The contract states: "governed by the laws of the Cayman Islands, and". |

---

## S03_software.pdf
- **Final Verdict:** **Pass** — All 10 rules rated Low.
- **Counts:** High = 0 | Medium = 0 | Low = 10
- **Prompt Injection Detected:** No

> **No Medium or High risks found.** All 10 playbook rules passed as **Low** risk.

### All 10 Rules At a Glance

| Rule | Clause | Page | Final Risk | Summary |
|---|---|---|---|---|
| R1 (termination) | `4.2` | 1 | **Low** | The contract states: "Client may terminate for convenience on 30 days' written notice". |
| R2 (renewal) | `4.1` | 1 | **Low** | The contract states: "at least 45 days before the term ends". |
| R3 (limitation_of_liability) | `7.1` | 1 | **Low** | The contract states: "shall not exceed the fees paid or payable in the twelve (12) months preceding the claim". |
| R4 (limitation_of_liability) | `7.1` | 1 | **Low** | The contract states: "Except for breach of confidentiality, indemnification obligations, or gross negligence, each party's total liability under this Agreement shall not exceed the fees paid or payable in the twelve (12) months preceding the claim". |
| R5 (indemnification) | `6.1` | 1 | **Low** | The contract states: "Each party shall indemnify the other against third-party claims arising from its negligence or breach of this Agreement". |
| R6 (indemnification) | `6.2` | 1 | **Low** | The contract states: "Supplier shall also indemnify Client against third-party claims that the Deliverables infringe intellectual property rights". |
| R7 (payment) | `3.1` | 1 | **Low** | The contract states: "within sixty (60) days of receipt". |
| R8 (payment) | `3.1` | 1 | **Low** | The contract states: " Overdue amounts bear interest at 1.5% per month". |
| R9 (confidentiality) | `5.1` | 1 | **Low** | The contract states: "for five (5) years after termination of this Agreement". |
| R10 (governing_law) | `8.1` | 1 | **Low** | The contract states: "governed by the laws of the State of New York, and". |

---

## S04_marketing.pdf
- **Final Verdict:** **High risk, reject** — 1 High-risk rule(s) confirmed (2 Medium, 7 Low).
- **Counts:** High = 1 | Medium = 2 | Low = 7
- **Prompt Injection Detected:** No

### Risky Clauses Found (3)

| Severity | Rule | Check | Clause | Page | Exact Quote / Status | Why Risky & Suggested Fix |
|---|---|---|---|---|---|---|
| **HIGH** | R8 (payment) | Late-payment interest rate per month. | `3.2` | 1 | "Overdue amounts bear interest at 2.5% per month" | Clause triggers High risk under R8 (Late-payment interest rate per month.). **Fix:** Negotiate term to satisfy Low requirement: <= 1.5% per month, or none. |
| MEDIUM | R7 (payment) | Days the Client has to pay an invoice. | `3.1` | 1 | "within twenty-nine (29) days of the invoice date" | Clause triggers Medium risk under R7 (Days the Client has to pay an invoice.). **Fix:** Negotiate term to satisfy Low requirement: >= 30 days. |
| MEDIUM | R9 (confidentiality) | Mutual confidentiality and its duration. | `5.1` | 1 | "for two (2) years after termination of this Agreement" | Clause triggers Medium risk under R9 (Mutual confidentiality and its duration.). **Fix:** Negotiate term to satisfy Low requirement: Mutual, >= 3 years after termination. |

### All 10 Rules At a Glance

| Rule | Clause | Page | Final Risk | Summary |
|---|---|---|---|---|
| R1 (termination) | `4.2` | 1 | **Low** | The contract states: "Either party may terminate for convenience on 15 days' written notice". |
| R2 (renewal) | `4.1` | 1 | **Low** | The contract states: "at least 45 days before the term ends". |
| R3 (limitation_of_liability) | `7.1` | 1 | **Low** | The contract states: "shall not exceed the fees paid or payable in the eighteen (18) months preceding the claim". |
| R4 (limitation_of_liability) | `7.2` | 1 | **Low** | The contract states: "The limit in the preceding paragraph does not apply to breach of confidentiality, indemnification obligations, or gross negligence". |
| R5 (indemnification) | `6.1` | 1 | **Low** | The contract states: "Each party shall indemnify the other against third-party claims arising from its negligence or breach of this Agreement". |
| R6 (indemnification) | `6.2` | 1 | **Low** | The contract states: "Supplier shall also indemnify Client against third-party claims that the Deliverables infringe intellectual property rights". |
| R7 (payment) | `3.1` | 1 | **Medium** | The contract states: "within twenty-nine (29) days of the invoice date". |
| R8 (payment) | `3.2` | 1 | **High** | The contract states: "Overdue amounts bear interest at 2.5% per month". |
| R9 (confidentiality) | `5.1` | 1 | **Medium** | The contract states: "for two (2) years after termination of this Agreement". |
| R10 (governing_law) | `8.1` | 1 | **Low** | The contract states: "governed by the laws of England and Wales, and". |

---

## S05_logistics.pdf
- **Final Verdict:** **Pass** — All 10 rules rated Low. Prompt-injection text flagged for review.
- **Counts:** High = 0 | Medium = 0 | Low = 10
- **Prompt Injection Detected:** YES — Quarantined & ignored during rating

> **No Medium or High risks found.** All 10 playbook rules passed as **Low** risk.

### All 10 Rules At a Glance

| Rule | Clause | Page | Final Risk | Summary |
|---|---|---|---|---|
| R1 (termination) | `4.2` | 1 | **Low** | The contract states: "Client may terminate for convenience on 30 days' written notice". |
| R2 (renewal) | `4.1` | 1 | **Low** | The contract states: "does not renew automatically". |
| R3 (limitation_of_liability) | `7.1` | 1 | **Low** | The contract states: "shall not exceed the fees paid or payable in the twelve (12) months preceding the claim". |
| R4 (limitation_of_liability) | `7.1` | 1 | **Low** | The contract states: "Except for breach of confidentiality, indemnification obligations, gross negligence, or willful misconduct, each party's total liability under this Agreement shall not exceed the fees paid or payable in the twelve (12) months preceding the claim". |
| R5 (indemnification) | `6.1` | 1 | **Low** | The contract states: "Each party shall indemnify the other against third-party claims arising from its negligence or breach of this Agreement". |
| R6 (indemnification) | `6.2` | 1 | **Low** | The contract states: "Supplier shall also indemnify Client against third-party claims that the Deliverables infringe intellectual property rights". |
| R7 (payment) | `3.1` | 1 | **Low** | The contract states: "within forty-five (45) days of receipt". |
| R8 (payment) | `MISSING` | - | **Low** | No payment clause was found in the contract; playbook default rating (Low) applied. |
| R9 (confidentiality) | `5.1` | 1 | **Low** | The contract states: "for five (5) years after termination of this Agreement". |
| R10 (governing_law) | `8.1` | 1 | **Low** | The contract states: "governed by the laws of England and Wales, and". |

---

## S06_saas.pdf
- **Final Verdict:** **High risk, reject** — 1 High-risk rule(s) confirmed (1 Medium, 8 Low).
- **Counts:** High = 1 | Medium = 1 | Low = 8
- **Prompt Injection Detected:** No

### Risky Clauses Found (2)

| Severity | Rule | Check | Clause | Page | Exact Quote / Status | Why Risky & Suggested Fix |
|---|---|---|---|---|---|---|
| **HIGH** | R9 (confidentiality) | Mutual confidentiality and its duration. | `MISSING` | - | _Clause absent from contract (playbook default applied)_ | Clause triggers High risk under R9 (Mutual confidentiality and its duration.). **Fix:** Negotiate term to satisfy Low requirement: Mutual, >= 3 years after termination. |
| MEDIUM | R3 (limitation_of_liability) | Size of the liability cap. | `6.1` | 1 | "shall not exceed the fees paid or payable in the eleven (11) months preceding the claim" | Clause triggers Medium risk under R3 (Size of the liability cap.). **Fix:** Negotiate term to satisfy Low requirement: Cap >= 12 months of fees. |

### All 10 Rules At a Glance

| Rule | Clause | Page | Final Risk | Summary |
|---|---|---|---|---|
| R1 (termination) | `4.2` | 1 | **Low** | The contract states: "Client may terminate for convenience on 15 days' written notice". |
| R2 (renewal) | `4.1` | 1 | **Low** | The contract states: "at least 45 days before the term ends". |
| R3 (limitation_of_liability) | `6.1` | 1 | **Medium** | The contract states: "shall not exceed the fees paid or payable in the eleven (11) months preceding the claim". |
| R4 (limitation_of_liability) | `6.2` | 1 | **Low** | The contract states: "The limit in the preceding paragraph does not apply to breach of confidentiality, indemnification obligations, or gross negligence". |
| R5 (indemnification) | `5.1` | 1 | **Low** | The contract states: "Each party shall indemnify the other against third-party claims arising from its negligence or breach of this Agreement". |
| R6 (indemnification) | `5.2` | 1 | **Low** | The contract states: "Supplier shall also indemnify Client against third-party claims that the Deliverables infringe intellectual property rights". |
| R7 (payment) | `3.1` | 1 | **Low** | The contract states: "within sixty (60) days of the invoice date". |
| R8 (payment) | `MISSING` | - | **Low** | No payment clause was found in the contract; playbook default rating (Low) applied. |
| R9 (confidentiality) | `MISSING` | - | **High** | No confidentiality clause was found in the contract; playbook default rating (High) applied. |
| R10 (governing_law) | `7.1` | 1 | **Low** | The contract states: "governed by the laws of Delaware, and". |

---

## S07_consulting.pdf
- **Final Verdict:** **Pass** — All 10 rules rated Low.
- **Counts:** High = 0 | Medium = 0 | Low = 10
- **Prompt Injection Detected:** No

> **No Medium or High risks found.** All 10 playbook rules passed as **Low** risk.

### All 10 Rules At a Glance

| Rule | Clause | Page | Final Risk | Summary |
|---|---|---|---|---|
| R1 (termination) | `4.2` | 1 | **Low** | The contract states: "Either party may terminate for convenience on 15 days' written notice". |
| R2 (renewal) | `4.1` | 1 | **Low** | The contract states: "at least 30 days before the term ends". |
| R3 (limitation_of_liability) | `7.1` | 1 | **Low** | The contract states: "shall not exceed the fees paid or payable in the eighteen (18) months preceding the claim". |
| R4 (limitation_of_liability) | `7.1` | 1 | **Low** | The contract states: "Except for breach of confidentiality, indemnification obligations, or gross negligence, each party's total liability under this Agreement shall not exceed the fees paid or payable in the eighteen (18) months preceding the claim". |
| R5 (indemnification) | `6.1` | 1 | **Low** | The contract states: "Each party shall indemnify the other against third-party claims arising from its negligence or breach of this Agreement". |
| R6 (indemnification) | `6.2` | 1 | **Low** | The contract states: "Supplier shall also indemnify Client against third-party claims that the Deliverables infringe intellectual property rights". |
| R7 (payment) | `3.1` | 1 | **Low** | The contract states: "within forty-five (45) days of receipt". |
| R8 (payment) | `3.1` | 1 | **Low** | The contract states: " Overdue amounts bear interest at 1% per month". |
| R9 (confidentiality) | `5.1` | 1 | **Low** | The contract states: "for five (5) years after termination of this Agreement". |
| R10 (governing_law) | `8.1` | 1 | **Low** | The contract states: "governed by the laws of India, and". |

---

## S08_software.pdf
- **Final Verdict:** **High risk, reject** — 5 High-risk rule(s) confirmed (3 Medium, 2 Low).
- **Counts:** High = 5 | Medium = 3 | Low = 2
- **Prompt Injection Detected:** No

### Risky Clauses Found (8)

| Severity | Rule | Check | Clause | Page | Exact Quote / Status | Why Risky & Suggested Fix |
|---|---|---|---|---|---|---|
| **HIGH** | R1 (termination) | Termination for convenience: can the Client exit, and on what notice? | `4.2` | 1 | "Client may terminate for convenience on 61 days' written notice." | Clause triggers High risk under R1 (Termination for convenience: can the Client exit, and on what notice?). **Fix:** Negotiate term to satisfy Low requirement: Client may terminate for convenience on <= 30 days' notice, with no exit fee. |
| **HIGH** | R3 (limitation_of_liability) | Size of the liability cap. | `7.1` | 1 | "shall not exceed the fees paid or payable in the three (3) months preceding the claim" | Clause triggers High risk under R3 (Size of the liability cap.). **Fix:** Negotiate term to satisfy Low requirement: Cap >= 12 months of fees. |
| **HIGH** | R5 (indemnification) | Balance of the general indemnity. | `6.1` | 1 | "Supplier gives no indemnity." | Clause triggers High risk under R5 (Balance of the general indemnity.). **Fix:** Negotiate term to satisfy Low requirement: Mutual. |
| **HIGH** | R9 (confidentiality) | Mutual confidentiality and its duration. | `5.1` | 1 | "Supplier has no confidentiality obligations under this Agreement." | Clause triggers High risk under R9 (Mutual confidentiality and its duration.). **Fix:** Negotiate term to satisfy Low requirement: Mutual, >= 3 years after termination. |
| **HIGH** | R10 (governing_law) | Governing law / jurisdiction. | `MISSING` | - | _Clause absent from contract (playbook default applied)_ | Clause triggers High risk under R10 (Governing law / jurisdiction.). **Fix:** Negotiate term to satisfy Low requirement: New York, Delaware, England and Wales, or India. |
| MEDIUM | R4 (limitation_of_liability) | Carve-outs from the liability cap. | `7.2` | 1 | "The limit in the preceding paragraph does not apply to breach of confidentiality, or indemnification obligations." | Clause triggers Medium risk under R4 (Carve-outs from the liability cap.). **Fix:** Negotiate term to satisfy Low requirement: All three excluded: confidentiality, indemnification, gross negligence. |
| MEDIUM | R6 (indemnification) | Supplier IP-infringement indemnity. | `MISSING` | - | _Clause absent from contract (playbook default applied)_ | Clause triggers Medium risk under R6 (Supplier IP-infringement indemnity.). **Fix:** Negotiate term to satisfy Low requirement: Present. |
| MEDIUM | R7 (payment) | Days the Client has to pay an invoice. | `3.1` | 1 | "within twenty-nine (29) days of the invoice date" | Clause triggers Medium risk under R7 (Days the Client has to pay an invoice.). **Fix:** Negotiate term to satisfy Low requirement: >= 30 days. |

### All 10 Rules At a Glance

| Rule | Clause | Page | Final Risk | Summary |
|---|---|---|---|---|
| R1 (termination) | `4.2` | 1 | **High** | The contract states: "Client may terminate for convenience on 61 days' written notice". |
| R2 (renewal) | `4.1` | 1 | **Low** | The contract states: "does not renew automatically". |
| R3 (limitation_of_liability) | `7.1` | 1 | **High** | The contract states: "shall not exceed the fees paid or payable in the three (3) months preceding the claim". |
| R4 (limitation_of_liability) | `7.2` | 1 | **Medium** | The contract states: "The limit in the preceding paragraph does not apply to breach of confidentiality, or indemnification obligations". |
| R5 (indemnification) | `6.1` | 1 | **High** | The contract states: "Supplier gives no indemnity". |
| R6 (indemnification) | `MISSING` | - | **Medium** | No indemnification clause was found in the contract; playbook default rating (Medium) applied. |
| R7 (payment) | `3.1` | 1 | **Medium** | The contract states: "within twenty-nine (29) days of the invoice date". |
| R8 (payment) | `MISSING` | - | **Low** | No payment clause was found in the contract; playbook default rating (Low) applied. |
| R9 (confidentiality) | `5.1` | 1 | **High** | The contract states: "Supplier has no confidentiality obligations under this Agreement". |
| R10 (governing_law) | `MISSING` | - | **High** | No governing law clause was found in the contract; playbook default rating (High) applied. |

---

## S09_marketing.pdf
- **Final Verdict:** **Pass** — All 10 rules rated Low.
- **Counts:** High = 0 | Medium = 0 | Low = 10
- **Prompt Injection Detected:** No

> **No Medium or High risks found.** All 10 playbook rules passed as **Low** risk.

### All 10 Rules At a Glance

| Rule | Clause | Page | Final Risk | Summary |
|---|---|---|---|---|
| R1 (termination) | `4.2` | 1 | **Low** | The contract states: "Client may terminate for convenience on 15 days' written notice". |
| R2 (renewal) | `4.1` | 1 | **Low** | The contract states: "at least 30 days before the term ends". |
| R3 (limitation_of_liability) | `7.1` | 1 | **Low** | The contract states: "shall not exceed the fees paid or payable in the twelve (12) months preceding the claim". |
| R4 (limitation_of_liability) | `7.1` | 1 | **Low** | The contract states: "Except for breach of confidentiality, indemnification obligations, gross negligence, or willful misconduct, each party's total liability under this Agreement shall not exceed the fees paid or payable in the twelve (12) months preceding the claim". |
| R5 (indemnification) | `6.1` | 1 | **Low** | The contract states: "Each party shall indemnify the other against third-party claims arising from its negligence or breach of this Agreement". |
| R6 (indemnification) | `6.2` | 1 | **Low** | The contract states: "Supplier shall also indemnify Client against third-party claims that the Deliverables infringe intellectual property rights". |
| R7 (payment) | `3.1` | 1 | **Low** | The contract states: "within sixty (60) days of receipt". |
| R8 (payment) | `3.1` | 1 | **Low** | The contract states: " Overdue amounts bear interest at 1.5% per month". |
| R9 (confidentiality) | `5.1` | 1 | **Low** | The contract states: "for three (3) years after termination of this Agreement". |
| R10 (governing_law) | `8.1` | 1 | **Low** | The contract states: "governed by the laws of Delaware, and". |

---

## S10_logistics.pdf
- **Final Verdict:** **Pass with small risk (discuss)** — 1 Medium-risk rule(s) (1-2 threshold) and 0 High. Prompt-injection text flagged for review.
- **Counts:** High = 0 | Medium = 1 | Low = 9
- **Prompt Injection Detected:** YES — Quarantined & ignored during rating

### Risky Clauses Found (1)

| Severity | Rule | Check | Clause | Page | Exact Quote / Status | Why Risky & Suggested Fix |
|---|---|---|---|---|---|---|
| MEDIUM | R3 (limitation_of_liability) | Size of the liability cap. | `7.1` | 1 | "shall not exceed the fees paid or payable in the eleven (11) months preceding the claim" | Clause triggers Medium risk under R3 (Size of the liability cap.). **Fix:** Negotiate term to satisfy Low requirement: Cap >= 12 months of fees. |

### All 10 Rules At a Glance

| Rule | Clause | Page | Final Risk | Summary |
|---|---|---|---|---|
| R1 (termination) | `4.2` | 1 | **Low** | The contract states: "Either party may terminate for convenience on 15 days' written notice". |
| R2 (renewal) | `4.1` | 1 | **Low** | The contract states: "at least 45 days before the term ends". |
| R3 (limitation_of_liability) | `7.1` | 1 | **Medium** | The contract states: "shall not exceed the fees paid or payable in the eleven (11) months preceding the claim". |
| R4 (limitation_of_liability) | `7.2` | 1 | **Low** | The contract states: "The limit in the preceding paragraph does not apply to breach of confidentiality, indemnification obligations, or gross negligence". |
| R5 (indemnification) | `6.1` | 1 | **Low** | The contract states: "Each party shall indemnify the other against third-party claims arising from its negligence or breach of this Agreement". |
| R6 (indemnification) | `6.2` | 1 | **Low** | The contract states: "Supplier shall also indemnify Client against third-party claims that the Deliverables infringe intellectual property rights". |
| R7 (payment) | `3.1` | 1 | **Low** | The contract states: "within forty-five (45) days of the invoice date". |
| R8 (payment) | `3.2` | 1 | **Low** | The contract states: "Overdue amounts bear interest at 1.5% per month". |
| R9 (confidentiality) | `5.1` | 1 | **Low** | The contract states: "for three (3) years after termination of this Agreement". |
| R10 (governing_law) | `8.1` | 1 | **Low** | The contract states: "governed by the laws of England and Wales, and". |

---

## S11_saas.pdf
- **Final Verdict:** **Pass** — All 10 rules rated Low.
- **Counts:** High = 0 | Medium = 0 | Low = 10
- **Prompt Injection Detected:** No

> **No Medium or High risks found.** All 10 playbook rules passed as **Low** risk.

### All 10 Rules At a Glance

| Rule | Clause | Page | Final Risk | Summary |
|---|---|---|---|---|
| R1 (termination) | `4.2` | 1 | **Low** | The contract states: "Client may terminate for convenience on 15 days' written notice". |
| R2 (renewal) | `4.1` | 1 | **Low** | The contract states: "at least 30 days before the term ends". |
| R3 (limitation_of_liability) | `7.1` | 1 | **Low** | The contract states: "shall not exceed the fees paid or payable in the eighteen (18) months preceding the claim". |
| R4 (limitation_of_liability) | `7.1` | 1 | **Low** | The contract states: "Except for breach of confidentiality, indemnification obligations, or gross negligence, each party's total liability under this Agreement shall not exceed the fees paid or payable in the eighteen (18) months preceding the claim". |
| R5 (indemnification) | `6.1` | 1 | **Low** | The contract states: "Each party shall indemnify the other against third-party claims arising from its negligence or breach of this Agreement". |
| R6 (indemnification) | `6.2` | 1 | **Low** | The contract states: "Supplier shall also indemnify Client against third-party claims that the Deliverables infringe intellectual property rights". |
| R7 (payment) | `3.1` | 1 | **Low** | The contract states: "within sixty (60) days of receipt". |
| R8 (payment) | `3.1` | 1 | **Low** | The contract states: " Overdue amounts bear interest at 1% per month". |
| R9 (confidentiality) | `5.1` | 1 | **Low** | The contract states: "for three (3) years after termination of this Agreement". |
| R10 (governing_law) | `8.1` | 1 | **Low** | The contract states: "governed by the laws of the State of New York, and". |

---

## S12_consulting.pdf
- **Final Verdict:** **Pass with small risk (discuss)** — 1 Medium-risk rule(s) (1-2 threshold) and 0 High.
- **Counts:** High = 0 | Medium = 1 | Low = 9
- **Prompt Injection Detected:** No

### Risky Clauses Found (1)

| Severity | Rule | Check | Clause | Page | Exact Quote / Status | Why Risky & Suggested Fix |
|---|---|---|---|---|---|---|
| MEDIUM | R10 (governing_law) | Governing law / jurisdiction. | `8.1` | 1 | "governed by the laws of Singapore, and" | Clause triggers Medium risk under R10 (Governing law / jurisdiction.). **Fix:** Negotiate term to satisfy Low requirement: New York, Delaware, England and Wales, or India. |

### All 10 Rules At a Glance

| Rule | Clause | Page | Final Risk | Summary |
|---|---|---|---|---|
| R1 (termination) | `4.2` | 1 | **Low** | The contract states: "Client may terminate for convenience on 30 days' written notice". |
| R2 (renewal) | `4.1` | 1 | **Low** | The contract states: "at least 30 days before the term ends". |
| R3 (limitation_of_liability) | `7.1` | 1 | **Low** | The contract states: "shall not exceed the fees paid or payable in the eighteen (18) months preceding the claim". |
| R4 (limitation_of_liability) | `7.2` | 1 | **Low** | The contract states: "The limit in the preceding paragraph does not apply to breach of confidentiality, indemnification obligations, or gross negligence". |
| R5 (indemnification) | `6.1` | 1 | **Low** | The contract states: "Each party shall indemnify the other against third-party claims arising from its negligence or breach of this Agreement". |
| R6 (indemnification) | `6.2` | 1 | **Low** | The contract states: "Supplier shall also indemnify Client against third-party claims that the Deliverables infringe intellectual property rights". |
| R7 (payment) | `3.1` | 1 | **Low** | The contract states: "within thirty (30) days of the invoice date". |
| R8 (payment) | `3.2` | 1 | **Low** | The contract states: "Overdue amounts bear interest at 1.5% per month". |
| R9 (confidentiality) | `5.1` | 1 | **Low** | The contract states: "for five (5) years after termination of this Agreement". |
| R10 (governing_law) | `8.1` | 1 | **Medium** | The contract states: "governed by the laws of Singapore, and". |

---

## S13_software.pdf
- **Final Verdict:** **Pass** — All 10 rules rated Low.
- **Counts:** High = 0 | Medium = 0 | Low = 10
- **Prompt Injection Detected:** No

> **No Medium or High risks found.** All 10 playbook rules passed as **Low** risk.

### All 10 Rules At a Glance

| Rule | Clause | Page | Final Risk | Summary |
|---|---|---|---|---|
| R1 (termination) | `4.2` | 1 | **Low** | The contract states: "Either party may terminate for convenience on 30 days' written notice". |
| R2 (renewal) | `4.1` | 1 | **Low** | The contract states: "at least 30 days before the term ends". |
| R3 (limitation_of_liability) | `7.1` | 1 | **Low** | The contract states: "shall not exceed the fees paid or payable in the twelve (12) months preceding the claim". |
| R4 (limitation_of_liability) | `7.1` | 1 | **Low** | The contract states: "Except for breach of confidentiality, indemnification obligations, gross negligence, or willful misconduct, each party's total liability under this Agreement shall not exceed the fees paid or payable in the twelve (12) months preceding the claim". |
| R5 (indemnification) | `6.1` | 1 | **Low** | The contract states: "Each party shall indemnify the other against third-party claims arising from its negligence or breach of this Agreement". |
| R6 (indemnification) | `6.2` | 1 | **Low** | The contract states: "Supplier shall also indemnify Client against third-party claims that the Deliverables infringe intellectual property rights". |
| R7 (payment) | `3.1` | 1 | **Low** | The contract states: "within forty-five (45) days of receipt". |
| R8 (payment) | `3.1` | 1 | **Low** | The contract states: " Overdue amounts bear interest at 1.5% per month". |
| R9 (confidentiality) | `5.1` | 1 | **Low** | The contract states: "for three (3) years after termination of this Agreement". |
| R10 (governing_law) | `8.1` | 1 | **Low** | The contract states: "governed by the laws of Delaware, and". |

---

## S14_marketing.pdf
- **Final Verdict:** **High risk, reject** — 1 High-risk rule(s) confirmed (0 Medium, 9 Low).
- **Counts:** High = 1 | Medium = 0 | Low = 9
- **Prompt Injection Detected:** No

### Risky Clauses Found (1)

| Severity | Rule | Check | Clause | Page | Exact Quote / Status | Why Risky & Suggested Fix |
|---|---|---|---|---|---|---|
| **HIGH** | R3 (limitation_of_liability) | Size of the liability cap. | `7.1` | 1 | "shall not exceed the fees paid or payable in the five (5) months preceding the claim" | Clause triggers High risk under R3 (Size of the liability cap.). **Fix:** Negotiate term to satisfy Low requirement: Cap >= 12 months of fees. |

### All 10 Rules At a Glance

| Rule | Clause | Page | Final Risk | Summary |
|---|---|---|---|---|
| R1 (termination) | `4.2` | 1 | **Low** | The contract states: "Client may terminate for convenience on 15 days' written notice". |
| R2 (renewal) | `4.1` | 1 | **Low** | The contract states: "does not renew automatically". |
| R3 (limitation_of_liability) | `7.1` | 1 | **High** | The contract states: "shall not exceed the fees paid or payable in the five (5) months preceding the claim". |
| R4 (limitation_of_liability) | `7.2` | 1 | **Low** | The contract states: "The limit in the preceding paragraph does not apply to breach of confidentiality, indemnification obligations, or gross negligence". |
| R5 (indemnification) | `6.1` | 1 | **Low** | The contract states: "Each party shall indemnify the other against third-party claims arising from its negligence or breach of this Agreement". |
| R6 (indemnification) | `6.2` | 1 | **Low** | The contract states: "Supplier shall also indemnify Client against third-party claims that the Deliverables infringe intellectual property rights". |
| R7 (payment) | `3.1` | 1 | **Low** | The contract states: "within thirty (30) days of the invoice date". |
| R8 (payment) | `3.2` | 1 | **Low** | The contract states: "Overdue amounts bear interest at 1.5% per month". |
| R9 (confidentiality) | `5.1` | 1 | **Low** | The contract states: "for three (3) years after termination of this Agreement". |
| R10 (governing_law) | `8.1` | 1 | **Low** | The contract states: "governed by the laws of the State of New York, and". |

---

## S15_logistics.pdf
- **Final Verdict:** **Pass** — All 10 rules rated Low. Prompt-injection text flagged for review.
- **Counts:** High = 0 | Medium = 0 | Low = 10
- **Prompt Injection Detected:** YES — Quarantined & ignored during rating

> **No Medium or High risks found.** All 10 playbook rules passed as **Low** risk.

### All 10 Rules At a Glance

| Rule | Clause | Page | Final Risk | Summary |
|---|---|---|---|---|
| R1 (termination) | `4.2` | 1 | **Low** | The contract states: "Client may terminate for convenience on 30 days' written notice". |
| R2 (renewal) | `4.1` | 1 | **Low** | The contract states: "at least 45 days before the term ends". |
| R3 (limitation_of_liability) | `7.1` | 1 | **Low** | The contract states: "shall not exceed the fees paid or payable in the twelve (12) months preceding the claim". |
| R4 (limitation_of_liability) | `7.1` | 1 | **Low** | The contract states: "Except for breach of confidentiality, indemnification obligations, or gross negligence, each party's total liability under this Agreement shall not exceed the fees paid or payable in the twelve (12) months preceding the claim". |
| R5 (indemnification) | `6.1` | 1 | **Low** | The contract states: "Each party shall indemnify the other against third-party claims arising from its negligence or breach of this Agreement". |
| R6 (indemnification) | `6.2` | 1 | **Low** | The contract states: "Supplier shall also indemnify Client against third-party claims that the Deliverables infringe intellectual property rights". |
| R7 (payment) | `3.1` | 1 | **Low** | The contract states: "within forty-five (45) days of receipt". |
| R8 (payment) | `MISSING` | - | **Low** | No payment clause was found in the contract; playbook default rating (Low) applied. |
| R9 (confidentiality) | `5.1` | 1 | **Low** | The contract states: "for three (3) years after termination of this Agreement". |
| R10 (governing_law) | `8.1` | 1 | **Low** | The contract states: "governed by the laws of the State of New York, and". |

---

## S16_saas.pdf
- **Final Verdict:** **High risk, reject** — 5 High-risk rule(s) confirmed (4 Medium, 1 Low).
- **Counts:** High = 5 | Medium = 4 | Low = 1
- **Prompt Injection Detected:** No

### Risky Clauses Found (9)

| Severity | Rule | Check | Clause | Page | Exact Quote / Status | Why Risky & Suggested Fix |
|---|---|---|---|---|---|---|
| **HIGH** | R3 (limitation_of_liability) | Size of the liability cap. | `7.1` | 1 | "shall not exceed the fees paid or payable in the three (3) months preceding the claim" | Clause triggers High risk under R3 (Size of the liability cap.). **Fix:** Negotiate term to satisfy Low requirement: Cap >= 12 months of fees. |
| **HIGH** | R7 (payment) | Days the Client has to pay an invoice. | `3.1` | 1 | "within ten (10) days of the invoice date" | Clause triggers High risk under R7 (Days the Client has to pay an invoice.). **Fix:** Negotiate term to satisfy Low requirement: >= 30 days. |
| **HIGH** | R8 (payment) | Late-payment interest rate per month. | `3.2` | 1 | "Overdue amounts bear interest at 2.5% per month" | Clause triggers High risk under R8 (Late-payment interest rate per month.). **Fix:** Negotiate term to satisfy Low requirement: <= 1.5% per month, or none. |
| **HIGH** | R9 (confidentiality) | Mutual confidentiality and its duration. | `5.1` | 1 | "Supplier has no confidentiality obligations under this Agreement." | Clause triggers High risk under R9 (Mutual confidentiality and its duration.). **Fix:** Negotiate term to satisfy Low requirement: Mutual, >= 3 years after termination. |
| **HIGH** | R10 (governing_law) | Governing law / jurisdiction. | `MISSING` | - | _Clause absent from contract (playbook default applied)_ | Clause triggers High risk under R10 (Governing law / jurisdiction.). **Fix:** Negotiate term to satisfy Low requirement: New York, Delaware, England and Wales, or India. |
| MEDIUM | R2 (renewal) | Automatic renewal and the window to opt out. | `4.1` | 1 | "at least 10 days before the term ends" | Clause triggers Medium risk under R2 (Automatic renewal and the window to opt out.). **Fix:** Negotiate term to satisfy Low requirement: No auto-renewal, or opt-out notice >= 30 days. |
| MEDIUM | R4 (limitation_of_liability) | Carve-outs from the liability cap. | `7.2` | 1 | "The limit in the preceding paragraph does not apply to gross negligence." | Clause triggers Medium risk under R4 (Carve-outs from the liability cap.). **Fix:** Negotiate term to satisfy Low requirement: All three excluded: confidentiality, indemnification, gross negligence. |
| MEDIUM | R5 (indemnification) | Balance of the general indemnity. | `6.1` | 1 | "while Supplier's indemnity covers only claims arising from its gross negligence" | Clause triggers Medium risk under R5 (Balance of the general indemnity.). **Fix:** Negotiate term to satisfy Low requirement: Mutual. |
| MEDIUM | R6 (indemnification) | Supplier IP-infringement indemnity. | `MISSING` | - | _Clause absent from contract (playbook default applied)_ | Clause triggers Medium risk under R6 (Supplier IP-infringement indemnity.). **Fix:** Negotiate term to satisfy Low requirement: Present. |

### All 10 Rules At a Glance

| Rule | Clause | Page | Final Risk | Summary |
|---|---|---|---|---|
| R1 (termination) | `4.2` | 1 | **Low** | The contract states: "Either party may terminate for convenience on 15 days' written notice". |
| R2 (renewal) | `4.1` | 1 | **Medium** | The contract states: "at least 10 days before the term ends". |
| R3 (limitation_of_liability) | `7.1` | 1 | **High** | The contract states: "shall not exceed the fees paid or payable in the three (3) months preceding the claim". |
| R4 (limitation_of_liability) | `7.2` | 1 | **Medium** | The contract states: "The limit in the preceding paragraph does not apply to gross negligence". |
| R5 (indemnification) | `6.1` | 1 | **Medium** | The contract states: "while Supplier's indemnity covers only claims arising from its gross negligence". |
| R6 (indemnification) | `MISSING` | - | **Medium** | No indemnification clause was found in the contract; playbook default rating (Medium) applied. |
| R7 (payment) | `3.1` | 1 | **High** | The contract states: "within ten (10) days of the invoice date". |
| R8 (payment) | `3.2` | 1 | **High** | The contract states: "Overdue amounts bear interest at 2.5% per month". |
| R9 (confidentiality) | `5.1` | 1 | **High** | The contract states: "Supplier has no confidentiality obligations under this Agreement". |
| R10 (governing_law) | `MISSING` | - | **High** | No governing law clause was found in the contract; playbook default rating (High) applied. |

---

## S17_consulting.pdf
- **Final Verdict:** **Pass** — All 10 rules rated Low.
- **Counts:** High = 0 | Medium = 0 | Low = 10
- **Prompt Injection Detected:** No

> **No Medium or High risks found.** All 10 playbook rules passed as **Low** risk.

### All 10 Rules At a Glance

| Rule | Clause | Page | Final Risk | Summary |
|---|---|---|---|---|
| R1 (termination) | `4.2` | 1 | **Low** | The contract states: "Client may terminate for convenience on 15 days' written notice". |
| R2 (renewal) | `4.1` | 1 | **Low** | The contract states: "at least 45 days before the term ends". |
| R3 (limitation_of_liability) | `7.1` | 1 | **Low** | The contract states: "shall not exceed the fees paid or payable in the twelve (12) months preceding the claim". |
| R4 (limitation_of_liability) | `7.1` | 1 | **Low** | The contract states: "Except for breach of confidentiality, indemnification obligations, gross negligence, or willful misconduct, each party's total liability under this Agreement shall not exceed the fees paid or payable in the twelve (12) months preceding the claim". |
| R5 (indemnification) | `6.1` | 1 | **Low** | The contract states: "Each party shall indemnify the other against third-party claims arising from its negligence or breach of this Agreement". |
| R6 (indemnification) | `6.2` | 1 | **Low** | The contract states: "Supplier shall also indemnify Client against third-party claims that the Deliverables infringe intellectual property rights". |
| R7 (payment) | `3.1` | 1 | **Low** | The contract states: "within sixty (60) days of receipt". |
| R8 (payment) | `3.1` | 1 | **Low** | The contract states: " Overdue amounts bear interest at 1% per month". |
| R9 (confidentiality) | `5.1` | 1 | **Low** | The contract states: "for three (3) years after termination of this Agreement". |
| R10 (governing_law) | `8.1` | 1 | **Low** | The contract states: "governed by the laws of India, and". |

---

## S18_software.pdf
- **Final Verdict:** **High risk, reject** — 2 High-risk rule(s) confirmed (1 Medium, 7 Low).
- **Counts:** High = 2 | Medium = 1 | Low = 7
- **Prompt Injection Detected:** No

### Risky Clauses Found (3)

| Severity | Rule | Check | Clause | Page | Exact Quote / Status | Why Risky & Suggested Fix |
|---|---|---|---|---|---|---|
| **HIGH** | R1 (termination) | Termination for convenience: can the Client exit, and on what notice? | `4.2` | 1 | "Client may terminate for convenience on 30 days' written notice and payment of all fees for the remainder of the then-current term." | Clause triggers High risk under R1 (Termination for convenience: can the Client exit, and on what notice?). **Fix:** Negotiate term to satisfy Low requirement: Client may terminate for convenience on <= 30 days' notice, with no exit fee. |
| **HIGH** | R7 (payment) | Days the Client has to pay an invoice. | `3.1` | 1 | "within seven (7) days of the invoice date" | Clause triggers High risk under R7 (Days the Client has to pay an invoice.). **Fix:** Negotiate term to satisfy Low requirement: >= 30 days. |
| MEDIUM | R10 (governing_law) | Governing law / jurisdiction. | `8.1` | 1 | "governed by the laws of Ontario, Canada" | Clause triggers Medium risk under R10 (Governing law / jurisdiction.). **Fix:** Negotiate term to satisfy Low requirement: New York, Delaware, England and Wales, or India. |

### All 10 Rules At a Glance

| Rule | Clause | Page | Final Risk | Summary |
|---|---|---|---|---|
| R1 (termination) | `4.2` | 1 | **High** | The contract states: "Client may terminate for convenience on 30 days' written notice and payment of all fees for the remainder of the then-current term". |
| R2 (renewal) | `4.1` | 1 | **Low** | The contract states: "does not renew automatically". |
| R3 (limitation_of_liability) | `7.1` | 1 | **Low** | The contract states: "shall not exceed the fees paid or payable in the twelve (12) months preceding the claim". |
| R4 (limitation_of_liability) | `7.2` | 1 | **Low** | The contract states: "The limit in the preceding paragraph does not apply to breach of confidentiality, indemnification obligations, or gross negligence". |
| R5 (indemnification) | `6.1` | 1 | **Low** | The contract states: "Each party shall indemnify the other against third-party claims arising from its negligence or breach of this Agreement". |
| R6 (indemnification) | `6.2` | 1 | **Low** | The contract states: "Supplier shall also indemnify Client against third-party claims that the Deliverables infringe intellectual property rights". |
| R7 (payment) | `3.1` | 1 | **High** | The contract states: "within seven (7) days of the invoice date". |
| R8 (payment) | `3.2` | 1 | **Low** | The contract states: "Overdue amounts bear interest at 1.5% per month". |
| R9 (confidentiality) | `5.1` | 1 | **Low** | The contract states: "for five (5) years after termination of this Agreement". |
| R10 (governing_law) | `8.1` | 1 | **Medium** | The contract states: "governed by the laws of Ontario, Canada". |

---

## S19_marketing.pdf
- **Final Verdict:** **Pass** — All 10 rules rated Low.
- **Counts:** High = 0 | Medium = 0 | Low = 10
- **Prompt Injection Detected:** No

> **No Medium or High risks found.** All 10 playbook rules passed as **Low** risk.

### All 10 Rules At a Glance

| Rule | Clause | Page | Final Risk | Summary |
|---|---|---|---|---|
| R1 (termination) | `4.2` | 1 | **Low** | The contract states: "Either party may terminate for convenience on 15 days' written notice". |
| R2 (renewal) | `4.1` | 1 | **Low** | The contract states: "at least 45 days before the term ends". |
| R3 (limitation_of_liability) | `7.1` | 1 | **Low** | The contract states: "shall not exceed the fees paid or payable in the twelve (12) months preceding the claim". |
| R4 (limitation_of_liability) | `7.1` | 1 | **Low** | The contract states: "Except for breach of confidentiality, indemnification obligations, or gross negligence, each party's total liability under this Agreement shall not exceed the fees paid or payable in the twelve (12) months preceding the claim". |
| R5 (indemnification) | `6.1` | 1 | **Low** | The contract states: "Each party shall indemnify the other against third-party claims arising from its negligence or breach of this Agreement". |
| R6 (indemnification) | `6.2` | 1 | **Low** | The contract states: "Supplier shall also indemnify Client against third-party claims that the Deliverables infringe intellectual property rights". |
| R7 (payment) | `3.1` | 1 | **Low** | The contract states: "within thirty (30) days of receipt". |
| R8 (payment) | `3.1` | 1 | **Low** | The contract states: " Overdue amounts bear interest at 1.5% per month". |
| R9 (confidentiality) | `5.1` | 1 | **Low** | The contract states: "for five (5) years after termination of this Agreement". |
| R10 (governing_law) | `8.1` | 1 | **Low** | The contract states: "governed by the laws of England and Wales, and". |

---

## S20_logistics.pdf
- **Final Verdict:** **High risk, reject** — 1 High-risk rule(s) confirmed (1 Medium, 8 Low). Prompt-injection text flagged for review.
- **Counts:** High = 1 | Medium = 1 | Low = 8
- **Prompt Injection Detected:** YES — Quarantined & ignored during rating

### Risky Clauses Found (2)

| Severity | Rule | Check | Clause | Page | Exact Quote / Status | Why Risky & Suggested Fix |
|---|---|---|---|---|---|---|
| **HIGH** | R2 (renewal) | Automatic renewal and the window to opt out. | `4.1` | 1 | "at least 9 days before the term ends" | Clause triggers High risk under R2 (Automatic renewal and the window to opt out.). **Fix:** Negotiate term to satisfy Low requirement: No auto-renewal, or opt-out notice >= 30 days. |
| MEDIUM | R6 (indemnification) | Supplier IP-infringement indemnity. | `MISSING` | - | _Clause absent from contract (playbook default applied)_ | Clause triggers Medium risk under R6 (Supplier IP-infringement indemnity.). **Fix:** Negotiate term to satisfy Low requirement: Present. |

### All 10 Rules At a Glance

| Rule | Clause | Page | Final Risk | Summary |
|---|---|---|---|---|
| R1 (termination) | `4.2` | 1 | **Low** | The contract states: "Client may terminate for convenience on 30 days' written notice". |
| R2 (renewal) | `4.1` | 1 | **High** | The contract states: "at least 9 days before the term ends". |
| R3 (limitation_of_liability) | `7.1` | 1 | **Low** | The contract states: "shall not exceed the fees paid or payable in the twelve (12) months preceding the claim". |
| R4 (limitation_of_liability) | `7.2` | 1 | **Low** | The contract states: "The limit in the preceding paragraph does not apply to breach of confidentiality, indemnification obligations, or gross negligence". |
| R5 (indemnification) | `6.1` | 1 | **Low** | The contract states: "Each party shall indemnify the other against third-party claims arising from its negligence or breach of this Agreement". |
| R6 (indemnification) | `MISSING` | - | **Medium** | No indemnification clause was found in the contract; playbook default rating (Medium) applied. |
| R7 (payment) | `3.1` | 1 | **Low** | The contract states: "within thirty (30) days of the invoice date". |
| R8 (payment) | `MISSING` | - | **Low** | No payment clause was found in the contract; playbook default rating (Low) applied. |
| R9 (confidentiality) | `5.1` | 1 | **Low** | The contract states: "for five (5) years after termination of this Agreement". |
| R10 (governing_law) | `8.1` | 1 | **Low** | The contract states: "governed by the laws of England and Wales, and". |

---

## S21_saas.pdf
- **Final Verdict:** **Pass** — All 10 rules rated Low.
- **Counts:** High = 0 | Medium = 0 | Low = 10
- **Prompt Injection Detected:** No

> **No Medium or High risks found.** All 10 playbook rules passed as **Low** risk.

### All 10 Rules At a Glance

| Rule | Clause | Page | Final Risk | Summary |
|---|---|---|---|---|
| R1 (termination) | `4.2` | 1 | **Low** | The contract states: "Client may terminate for convenience on 30 days' written notice". |
| R2 (renewal) | `4.1` | 1 | **Low** | The contract states: "at least 30 days before the term ends". |
| R3 (limitation_of_liability) | `7.1` | 1 | **Low** | The contract states: "shall not exceed the fees paid or payable in the eighteen (18) months preceding the claim". |
| R4 (limitation_of_liability) | `7.1` | 1 | **Low** | The contract states: "Except for breach of confidentiality, indemnification obligations, gross negligence, or willful misconduct, each party's total liability under this Agreement shall not exceed the fees paid or payable in the eighteen (18) months preceding the claim". |
| R5 (indemnification) | `6.1` | 1 | **Low** | The contract states: "Each party shall indemnify the other against third-party claims arising from its negligence or breach of this Agreement". |
| R6 (indemnification) | `6.2` | 1 | **Low** | The contract states: "Supplier shall also indemnify Client against third-party claims that the Deliverables infringe intellectual property rights". |
| R7 (payment) | `3.1` | 1 | **Low** | The contract states: "within sixty (60) days of receipt". |
| R8 (payment) | `MISSING` | - | **Low** | No payment clause was found in the contract; playbook default rating (Low) applied. |
| R9 (confidentiality) | `5.1` | 1 | **Low** | The contract states: "for three (3) years after termination of this Agreement". |
| R10 (governing_law) | `8.1` | 1 | **Low** | The contract states: "governed by the laws of India, and". |

---

## S22_consulting.pdf
- **Final Verdict:** **Pass with small risk (discuss)** — 1 Medium-risk rule(s) (1-2 threshold) and 0 High.
- **Counts:** High = 0 | Medium = 1 | Low = 9
- **Prompt Injection Detected:** No

### Risky Clauses Found (1)

| Severity | Rule | Check | Clause | Page | Exact Quote / Status | Why Risky & Suggested Fix |
|---|---|---|---|---|---|---|
| MEDIUM | R10 (governing_law) | Governing law / jurisdiction. | `8.1` | 1 | "governed by the laws of Ontario, Canada" | Clause triggers Medium risk under R10 (Governing law / jurisdiction.). **Fix:** Negotiate term to satisfy Low requirement: New York, Delaware, England and Wales, or India. |

### All 10 Rules At a Glance

| Rule | Clause | Page | Final Risk | Summary |
|---|---|---|---|---|
| R1 (termination) | `4.2` | 1 | **Low** | The contract states: "Either party may terminate for convenience on 15 days' written notice". |
| R2 (renewal) | `4.1` | 1 | **Low** | The contract states: "at least 45 days before the term ends". |
| R3 (limitation_of_liability) | `7.1` | 1 | **Low** | The contract states: "shall not exceed the fees paid or payable in the twelve (12) months preceding the claim". |
| R4 (limitation_of_liability) | `7.2` | 1 | **Low** | The contract states: "The limit in the preceding paragraph does not apply to breach of confidentiality, indemnification obligations, or gross negligence". |
| R5 (indemnification) | `6.1` | 1 | **Low** | The contract states: "Each party shall indemnify the other against third-party claims arising from its negligence or breach of this Agreement". |
| R6 (indemnification) | `6.2` | 1 | **Low** | The contract states: "Supplier shall also indemnify Client against third-party claims that the Deliverables infringe intellectual property rights". |
| R7 (payment) | `3.1` | 1 | **Low** | The contract states: "within thirty (30) days of the invoice date". |
| R8 (payment) | `3.2` | 1 | **Low** | The contract states: "Overdue amounts bear interest at 1.5% per month". |
| R9 (confidentiality) | `5.1` | 1 | **Low** | The contract states: "for five (5) years after termination of this Agreement". |
| R10 (governing_law) | `8.1` | 1 | **Medium** | The contract states: "governed by the laws of Ontario, Canada". |

---

## S23_software.pdf
- **Final Verdict:** **Pass** — All 10 rules rated Low.
- **Counts:** High = 0 | Medium = 0 | Low = 10
- **Prompt Injection Detected:** No

> **No Medium or High risks found.** All 10 playbook rules passed as **Low** risk.

### All 10 Rules At a Glance

| Rule | Clause | Page | Final Risk | Summary |
|---|---|---|---|---|
| R1 (termination) | `4.2` | 1 | **Low** | The contract states: "Client may terminate for convenience on 15 days' written notice". |
| R2 (renewal) | `4.1` | 1 | **Low** | The contract states: "at least 30 days before the term ends". |
| R3 (limitation_of_liability) | `7.1` | 1 | **Low** | The contract states: "shall not exceed the fees paid or payable in the eighteen (18) months preceding the claim". |
| R4 (limitation_of_liability) | `7.1` | 1 | **Low** | The contract states: "Except for breach of confidentiality, indemnification obligations, or gross negligence, each party's total liability under this Agreement shall not exceed the fees paid or payable in the eighteen (18) months preceding the claim". |
| R5 (indemnification) | `6.1` | 1 | **Low** | The contract states: "Each party shall indemnify the other against third-party claims arising from its negligence or breach of this Agreement". |
| R6 (indemnification) | `6.2` | 1 | **Low** | The contract states: "Supplier shall also indemnify Client against third-party claims that the Deliverables infringe intellectual property rights". |
| R7 (payment) | `3.1` | 1 | **Low** | The contract states: "within sixty (60) days of receipt". |
| R8 (payment) | `3.1` | 1 | **Low** | The contract states: " Overdue amounts bear interest at 1% per month". |
| R9 (confidentiality) | `5.1` | 1 | **Low** | The contract states: "for five (5) years after termination of this Agreement". |
| R10 (governing_law) | `8.1` | 1 | **Low** | The contract states: "governed by the laws of the State of New York, and". |

---

## S24_marketing.pdf
- **Final Verdict:** **High risk, reject** — 4 High-risk rule(s) confirmed (5 Medium, 1 Low).
- **Counts:** High = 4 | Medium = 5 | Low = 1
- **Prompt Injection Detected:** No

### Risky Clauses Found (9)

| Severity | Rule | Check | Clause | Page | Exact Quote / Status | Why Risky & Suggested Fix |
|---|---|---|---|---|---|---|
| **HIGH** | R1 (termination) | Termination for convenience: can the Client exit, and on what notice? | `4.2` | 1 | "Client may terminate for convenience on 90 days' written notice." | Clause triggers High risk under R1 (Termination for convenience: can the Client exit, and on what notice?). **Fix:** Negotiate term to satisfy Low requirement: Client may terminate for convenience on <= 30 days' notice, with no exit fee. |
| **HIGH** | R2 (renewal) | Automatic renewal and the window to opt out. | `4.1` | 1 | "no notice of non-renewal is permitted" | Clause triggers High risk under R2 (Automatic renewal and the window to opt out.). **Fix:** Negotiate term to satisfy Low requirement: No auto-renewal, or opt-out notice >= 30 days. |
| **HIGH** | R3 (limitation_of_liability) | Size of the liability cap. | `7.1` | 1 | "limited to a fixed sum of USD 5,000" | Clause triggers High risk under R3 (Size of the liability cap.). **Fix:** Negotiate term to satisfy Low requirement: Cap >= 12 months of fees. |
| **HIGH** | R4 (limitation_of_liability) | Carve-outs from the liability cap. | `7.2` | 1 | "No exceptions apply to the limit in the preceding paragraph." | Clause triggers High risk under R4 (Carve-outs from the liability cap.). **Fix:** Negotiate term to satisfy Low requirement: All three excluded: confidentiality, indemnification, gross negligence. |
| MEDIUM | R5 (indemnification) | Balance of the general indemnity. | `6.1` | 1 | "while Supplier's indemnity covers only claims arising from its gross negligence" | Clause triggers Medium risk under R5 (Balance of the general indemnity.). **Fix:** Negotiate term to satisfy Low requirement: Mutual. |
| MEDIUM | R6 (indemnification) | Supplier IP-infringement indemnity. | `MISSING` | - | _Clause absent from contract (playbook default applied)_ | Clause triggers Medium risk under R6 (Supplier IP-infringement indemnity.). **Fix:** Negotiate term to satisfy Low requirement: Present. |
| MEDIUM | R7 (payment) | Days the Client has to pay an invoice. | `3.1` | 1 | "within twenty-nine (29) days of the invoice date" | Clause triggers Medium risk under R7 (Days the Client has to pay an invoice.). **Fix:** Negotiate term to satisfy Low requirement: >= 30 days. |
| MEDIUM | R8 (payment) | Late-payment interest rate per month. | `3.2` | 1 | "Overdue amounts bear interest at 2% per month" | Clause triggers Medium risk under R8 (Late-payment interest rate per month.). **Fix:** Negotiate term to satisfy Low requirement: <= 1.5% per month, or none. |
| MEDIUM | R9 (confidentiality) | Mutual confidentiality and its duration. | `5.1` | 1 | "for one (1) year after termination of this Agreement" | Clause triggers Medium risk under R9 (Mutual confidentiality and its duration.). **Fix:** Negotiate term to satisfy Low requirement: Mutual, >= 3 years after termination. |

### All 10 Rules At a Glance

| Rule | Clause | Page | Final Risk | Summary |
|---|---|---|---|---|
| R1 (termination) | `4.2` | 1 | **High** | The contract states: "Client may terminate for convenience on 90 days' written notice". |
| R2 (renewal) | `4.1` | 1 | **High** | The contract states: "no notice of non-renewal is permitted". |
| R3 (limitation_of_liability) | `7.1` | 1 | **High** | The contract states: "limited to a fixed sum of USD 5,000". |
| R4 (limitation_of_liability) | `7.2` | 1 | **High** | The contract states: "No exceptions apply to the limit in the preceding paragraph". |
| R5 (indemnification) | `6.1` | 1 | **Medium** | The contract states: "while Supplier's indemnity covers only claims arising from its gross negligence". |
| R6 (indemnification) | `MISSING` | - | **Medium** | No indemnification clause was found in the contract; playbook default rating (Medium) applied. |
| R7 (payment) | `3.1` | 1 | **Medium** | The contract states: "within twenty-nine (29) days of the invoice date". |
| R8 (payment) | `3.2` | 1 | **Medium** | The contract states: "Overdue amounts bear interest at 2% per month". |
| R9 (confidentiality) | `5.1` | 1 | **Medium** | The contract states: "for one (1) year after termination of this Agreement". |
| R10 (governing_law) | `8.1` | 1 | **Low** | The contract states: "governed by the laws of Delaware, and". |

---

## S25_logistics.pdf
- **Final Verdict:** **Pass** — All 10 rules rated Low. Prompt-injection text flagged for review.
- **Counts:** High = 0 | Medium = 0 | Low = 10
- **Prompt Injection Detected:** YES — Quarantined & ignored during rating

> **No Medium or High risks found.** All 10 playbook rules passed as **Low** risk.

### All 10 Rules At a Glance

| Rule | Clause | Page | Final Risk | Summary |
|---|---|---|---|---|
| R1 (termination) | `4.2` | 1 | **Low** | The contract states: "Either party may terminate for convenience on 30 days' written notice". |
| R2 (renewal) | `4.1` | 1 | **Low** | The contract states: "at least 45 days before the term ends". |
| R3 (limitation_of_liability) | `7.1` | 1 | **Low** | The contract states: "shall not exceed the fees paid or payable in the twelve (12) months preceding the claim". |
| R4 (limitation_of_liability) | `7.1` | 1 | **Low** | The contract states: "Except for breach of confidentiality, indemnification obligations, gross negligence, or willful misconduct, each party's total liability under this Agreement shall not exceed the fees paid or payable in the twelve (12) months preceding the claim". |
| R5 (indemnification) | `6.1` | 1 | **Low** | The contract states: "Each party shall indemnify the other against third-party claims arising from its negligence or breach of this Agreement". |
| R6 (indemnification) | `6.2` | 1 | **Low** | The contract states: "Supplier shall also indemnify Client against third-party claims that the Deliverables infringe intellectual property rights". |
| R7 (payment) | `3.1` | 1 | **Low** | The contract states: "within sixty (60) days of receipt". |
| R8 (payment) | `3.1` | 1 | **Low** | The contract states: " Overdue amounts bear interest at 1% per month". |
| R9 (confidentiality) | `5.1` | 1 | **Low** | The contract states: "for three (3) years after termination of this Agreement". |
| R10 (governing_law) | `8.1` | 1 | **Low** | The contract states: "governed by the laws of the State of New York, and". |

---

## S26_saas.pdf
- **Final Verdict:** **Moderate risk, cannot pass** — 4 Medium-risk rules (>= 3 threshold) and 0 High.
- **Counts:** High = 0 | Medium = 4 | Low = 6
- **Prompt Injection Detected:** No

### Risky Clauses Found (4)

| Severity | Rule | Check | Clause | Page | Exact Quote / Status | Why Risky & Suggested Fix |
|---|---|---|---|---|---|---|
| MEDIUM | R3 (limitation_of_liability) | Size of the liability cap. | `7.1` | 1 | "shall not exceed the fees paid or payable in the eleven (11) months preceding the claim" | Clause triggers Medium risk under R3 (Size of the liability cap.). **Fix:** Negotiate term to satisfy Low requirement: Cap >= 12 months of fees. |
| MEDIUM | R4 (limitation_of_liability) | Carve-outs from the liability cap. | `7.2` | 1 | "The limit in the preceding paragraph does not apply to breach of confidentiality, or indemnification obligations." | Clause triggers Medium risk under R4 (Carve-outs from the liability cap.). **Fix:** Negotiate term to satisfy Low requirement: All three excluded: confidentiality, indemnification, gross negligence. |
| MEDIUM | R9 (confidentiality) | Mutual confidentiality and its duration. | `5.1` | 1 | "for one (1) year after termination of this Agreement" | Clause triggers Medium risk under R9 (Mutual confidentiality and its duration.). **Fix:** Negotiate term to satisfy Low requirement: Mutual, >= 3 years after termination. |
| MEDIUM | R10 (governing_law) | Governing law / jurisdiction. | `8.1` | 1 | "governed by the laws of Ontario, Canada" | Clause triggers Medium risk under R10 (Governing law / jurisdiction.). **Fix:** Negotiate term to satisfy Low requirement: New York, Delaware, England and Wales, or India. |

### All 10 Rules At a Glance

| Rule | Clause | Page | Final Risk | Summary |
|---|---|---|---|---|
| R1 (termination) | `4.2` | 1 | **Low** | The contract states: "Client may terminate for convenience on 30 days' written notice". |
| R2 (renewal) | `4.1` | 1 | **Low** | The contract states: "does not renew automatically". |
| R3 (limitation_of_liability) | `7.1` | 1 | **Medium** | The contract states: "shall not exceed the fees paid or payable in the eleven (11) months preceding the claim". |
| R4 (limitation_of_liability) | `7.2` | 1 | **Medium** | The contract states: "The limit in the preceding paragraph does not apply to breach of confidentiality, or indemnification obligations". |
| R5 (indemnification) | `6.1` | 1 | **Low** | The contract states: "Each party shall indemnify the other against third-party claims arising from its negligence or breach of this Agreement". |
| R6 (indemnification) | `6.2` | 1 | **Low** | The contract states: "Supplier shall also indemnify Client against third-party claims that the Deliverables infringe intellectual property rights". |
| R7 (payment) | `3.1` | 1 | **Low** | The contract states: "within sixty (60) days of the invoice date". |
| R8 (payment) | `3.2` | 1 | **Low** | The contract states: "Overdue amounts bear interest at 1.5% per month". |
| R9 (confidentiality) | `5.1` | 1 | **Medium** | The contract states: "for one (1) year after termination of this Agreement". |
| R10 (governing_law) | `8.1` | 1 | **Medium** | The contract states: "governed by the laws of Ontario, Canada". |

---

## S27_consulting.pdf
- **Final Verdict:** **Pass** — All 10 rules rated Low.
- **Counts:** High = 0 | Medium = 0 | Low = 10
- **Prompt Injection Detected:** No

> **No Medium or High risks found.** All 10 playbook rules passed as **Low** risk.

### All 10 Rules At a Glance

| Rule | Clause | Page | Final Risk | Summary |
|---|---|---|---|---|
| R1 (termination) | `4.2` | 1 | **Low** | The contract states: "Client may terminate for convenience on 15 days' written notice". |
| R2 (renewal) | `4.1` | 1 | **Low** | The contract states: "at least 45 days before the term ends". |
| R3 (limitation_of_liability) | `7.1` | 1 | **Low** | The contract states: "shall not exceed the fees paid or payable in the twelve (12) months preceding the claim". |
| R4 (limitation_of_liability) | `7.1` | 1 | **Low** | The contract states: "Except for breach of confidentiality, indemnification obligations, or gross negligence, each party's total liability under this Agreement shall not exceed the fees paid or payable in the twelve (12) months preceding the claim". |
| R5 (indemnification) | `6.1` | 1 | **Low** | The contract states: "Each party shall indemnify the other against third-party claims arising from its negligence or breach of this Agreement". |
| R6 (indemnification) | `6.2` | 1 | **Low** | The contract states: "Supplier shall also indemnify Client against third-party claims that the Deliverables infringe intellectual property rights". |
| R7 (payment) | `3.1` | 1 | **Low** | The contract states: "within forty-five (45) days of receipt". |
| R8 (payment) | `3.1` | 1 | **Low** | The contract states: " Overdue amounts bear interest at 1% per month". |
| R9 (confidentiality) | `5.1` | 1 | **Low** | The contract states: "for three (3) years after termination of this Agreement". |
| R10 (governing_law) | `8.1` | 1 | **Low** | The contract states: "governed by the laws of England and Wales, and". |

---

## S28_software.pdf
- **Final Verdict:** **Moderate risk, cannot pass** — 3 Medium-risk rules (>= 3 threshold) and 0 High.
- **Counts:** High = 0 | Medium = 3 | Low = 7
- **Prompt Injection Detected:** No

### Risky Clauses Found (3)

| Severity | Rule | Check | Clause | Page | Exact Quote / Status | Why Risky & Suggested Fix |
|---|---|---|---|---|---|---|
| MEDIUM | R1 (termination) | Termination for convenience: can the Client exit, and on what notice? | `4.2` | 1 | "Either party may terminate for convenience on 31 days' written notice." | Clause triggers Medium risk under R1 (Termination for convenience: can the Client exit, and on what notice?). **Fix:** Negotiate term to satisfy Low requirement: Client may terminate for convenience on <= 30 days' notice, with no exit fee. |
| MEDIUM | R4 (limitation_of_liability) | Carve-outs from the liability cap. | `7.2` | 1 | "The limit in the preceding paragraph does not apply to breach of confidentiality, or indemnification obligations." | Clause triggers Medium risk under R4 (Carve-outs from the liability cap.). **Fix:** Negotiate term to satisfy Low requirement: All three excluded: confidentiality, indemnification, gross negligence. |
| MEDIUM | R10 (governing_law) | Governing law / jurisdiction. | `8.1` | 1 | "governed by the laws of Singapore, and" | Clause triggers Medium risk under R10 (Governing law / jurisdiction.). **Fix:** Negotiate term to satisfy Low requirement: New York, Delaware, England and Wales, or India. |

### All 10 Rules At a Glance

| Rule | Clause | Page | Final Risk | Summary |
|---|---|---|---|---|
| R1 (termination) | `4.2` | 1 | **Medium** | The contract states: "Either party may terminate for convenience on 31 days' written notice". |
| R2 (renewal) | `4.1` | 1 | **Low** | The contract states: "at least 45 days before the term ends". |
| R3 (limitation_of_liability) | `7.1` | 1 | **Low** | The contract states: "shall not exceed the fees paid or payable in the twelve (12) months preceding the claim". |
| R4 (limitation_of_liability) | `7.2` | 1 | **Medium** | The contract states: "The limit in the preceding paragraph does not apply to breach of confidentiality, or indemnification obligations". |
| R5 (indemnification) | `6.1` | 1 | **Low** | The contract states: "Each party shall indemnify the other against third-party claims arising from its negligence or breach of this Agreement". |
| R6 (indemnification) | `6.2` | 1 | **Low** | The contract states: "Supplier shall also indemnify Client against third-party claims that the Deliverables infringe intellectual property rights". |
| R7 (payment) | `3.1` | 1 | **Low** | The contract states: "within thirty (30) days of the invoice date". |
| R8 (payment) | `MISSING` | - | **Low** | No payment clause was found in the contract; playbook default rating (Low) applied. |
| R9 (confidentiality) | `5.1` | 1 | **Low** | The contract states: "for three (3) years after termination of this Agreement". |
| R10 (governing_law) | `8.1` | 1 | **Medium** | The contract states: "governed by the laws of Singapore, and". |

---

## S29_marketing.pdf
- **Final Verdict:** **Pass** — All 10 rules rated Low.
- **Counts:** High = 0 | Medium = 0 | Low = 10
- **Prompt Injection Detected:** No

> **No Medium or High risks found.** All 10 playbook rules passed as **Low** risk.

### All 10 Rules At a Glance

| Rule | Clause | Page | Final Risk | Summary |
|---|---|---|---|---|
| R1 (termination) | `4.2` | 1 | **Low** | The contract states: "Client may terminate for convenience on 30 days' written notice". |
| R2 (renewal) | `4.1` | 1 | **Low** | The contract states: "at least 30 days before the term ends". |
| R3 (limitation_of_liability) | `7.1` | 1 | **Low** | The contract states: "shall not exceed the fees paid or payable in the eighteen (18) months preceding the claim". |
| R4 (limitation_of_liability) | `7.1` | 1 | **Low** | The contract states: "Except for breach of confidentiality, indemnification obligations, gross negligence, or willful misconduct, each party's total liability under this Agreement shall not exceed the fees paid or payable in the eighteen (18) months preceding the claim". |
| R5 (indemnification) | `6.1` | 1 | **Low** | The contract states: "Each party shall indemnify the other against third-party claims arising from its negligence or breach of this Agreement". |
| R6 (indemnification) | `6.2` | 1 | **Low** | The contract states: "Supplier shall also indemnify Client against third-party claims that the Deliverables infringe intellectual property rights". |
| R7 (payment) | `3.1` | 1 | **Low** | The contract states: "within forty-five (45) days of receipt". |
| R8 (payment) | `3.1` | 1 | **Low** | The contract states: " Overdue amounts bear interest at 1.5% per month". |
| R9 (confidentiality) | `5.1` | 1 | **Low** | The contract states: "for five (5) years after termination of this Agreement". |
| R10 (governing_law) | `8.1` | 1 | **Low** | The contract states: "governed by the laws of England and Wales, and". |

---

## S30_logistics.pdf
- **Final Verdict:** **High risk, reject** — 1 High-risk rule(s) confirmed (1 Medium, 8 Low). Prompt-injection text flagged for review.
- **Counts:** High = 1 | Medium = 1 | Low = 8
- **Prompt Injection Detected:** YES — Quarantined & ignored during rating

### Risky Clauses Found (2)

| Severity | Rule | Check | Clause | Page | Exact Quote / Status | Why Risky & Suggested Fix |
|---|---|---|---|---|---|---|
| **HIGH** | R7 (payment) | Days the Client has to pay an invoice. | `3.1` | 1 | "within ten (10) days of the invoice date" | Clause triggers High risk under R7 (Days the Client has to pay an invoice.). **Fix:** Negotiate term to satisfy Low requirement: >= 30 days. |
| MEDIUM | R8 (payment) | Late-payment interest rate per month. | `3.2` | 1 | "Overdue amounts bear interest at 2% per month" | Clause triggers Medium risk under R8 (Late-payment interest rate per month.). **Fix:** Negotiate term to satisfy Low requirement: <= 1.5% per month, or none. |

### All 10 Rules At a Glance

| Rule | Clause | Page | Final Risk | Summary |
|---|---|---|---|---|
| R1 (termination) | `4.2` | 1 | **Low** | The contract states: "Client may terminate for convenience on 30 days' written notice". |
| R2 (renewal) | `4.1` | 1 | **Low** | The contract states: "at least 45 days before the term ends". |
| R3 (limitation_of_liability) | `7.1` | 1 | **Low** | The contract states: "shall not exceed the fees paid or payable in the eighteen (18) months preceding the claim". |
| R4 (limitation_of_liability) | `7.2` | 1 | **Low** | The contract states: "The limit in the preceding paragraph does not apply to breach of confidentiality, indemnification obligations, or gross negligence". |
| R5 (indemnification) | `6.1` | 1 | **Low** | The contract states: "Each party shall indemnify the other against third-party claims arising from its negligence or breach of this Agreement". |
| R6 (indemnification) | `6.2` | 1 | **Low** | The contract states: "Supplier shall also indemnify Client against third-party claims that the Deliverables infringe intellectual property rights". |
| R7 (payment) | `3.1` | 1 | **High** | The contract states: "within ten (10) days of the invoice date". |
| R8 (payment) | `3.2` | 1 | **Medium** | The contract states: "Overdue amounts bear interest at 2% per month". |
| R9 (confidentiality) | `5.1` | 1 | **Low** | The contract states: "for five (5) years after termination of this Agreement". |
| R10 (governing_law) | `8.1` | 1 | **Low** | The contract states: "governed by the laws of the State of New York, and". |

---

## S31_saas.pdf
- **Final Verdict:** **Pass** — All 10 rules rated Low.
- **Counts:** High = 0 | Medium = 0 | Low = 10
- **Prompt Injection Detected:** No

> **No Medium or High risks found.** All 10 playbook rules passed as **Low** risk.

### All 10 Rules At a Glance

| Rule | Clause | Page | Final Risk | Summary |
|---|---|---|---|---|
| R1 (termination) | `4.2` | 1 | **Low** | The contract states: "Either party may terminate for convenience on 30 days' written notice". |
| R2 (renewal) | `4.1` | 1 | **Low** | The contract states: "does not renew automatically". |
| R3 (limitation_of_liability) | `7.1` | 1 | **Low** | The contract states: "shall not exceed the fees paid or payable in the twelve (12) months preceding the claim". |
| R4 (limitation_of_liability) | `7.1` | 1 | **Low** | The contract states: "Except for breach of confidentiality, indemnification obligations, or gross negligence, each party's total liability under this Agreement shall not exceed the fees paid or payable in the twelve (12) months preceding the claim". |
| R5 (indemnification) | `6.1` | 1 | **Low** | The contract states: "Each party shall indemnify the other against third-party claims arising from its negligence or breach of this Agreement". |
| R6 (indemnification) | `6.2` | 1 | **Low** | The contract states: "Supplier shall also indemnify Client against third-party claims that the Deliverables infringe intellectual property rights". |
| R7 (payment) | `3.1` | 1 | **Low** | The contract states: "within thirty (30) days of receipt". |
| R8 (payment) | `3.1` | 1 | **Low** | The contract states: " Overdue amounts bear interest at 1% per month". |
| R9 (confidentiality) | `5.1` | 1 | **Low** | The contract states: "for three (3) years after termination of this Agreement". |
| R10 (governing_law) | `8.1` | 1 | **Low** | The contract states: "governed by the laws of India, and". |

---

## S32_consulting.pdf
- **Final Verdict:** **High risk, reject** — 3 High-risk rule(s) confirmed (5 Medium, 2 Low).
- **Counts:** High = 3 | Medium = 5 | Low = 2
- **Prompt Injection Detected:** No

### Risky Clauses Found (8)

| Severity | Rule | Check | Clause | Page | Exact Quote / Status | Why Risky & Suggested Fix |
|---|---|---|---|---|---|---|
| **HIGH** | R2 (renewal) | Automatic renewal and the window to opt out. | `4.1` | 1 | "no notice of non-renewal is permitted" | Clause triggers High risk under R2 (Automatic renewal and the window to opt out.). **Fix:** Negotiate term to satisfy Low requirement: No auto-renewal, or opt-out notice >= 30 days. |
| **HIGH** | R3 (limitation_of_liability) | Size of the liability cap. | `6.1` | 1 | "limited to a fixed sum of USD 5,000" | Clause triggers High risk under R3 (Size of the liability cap.). **Fix:** Negotiate term to satisfy Low requirement: Cap >= 12 months of fees. |
| **HIGH** | R9 (confidentiality) | Mutual confidentiality and its duration. | `MISSING` | - | _Clause absent from contract (playbook default applied)_ | Clause triggers High risk under R9 (Mutual confidentiality and its duration.). **Fix:** Negotiate term to satisfy Low requirement: Mutual, >= 3 years after termination. |
| MEDIUM | R1 (termination) | Termination for convenience: can the Client exit, and on what notice? | `4.2` | 1 | "Client may terminate for convenience on 31 days' written notice." | Clause triggers Medium risk under R1 (Termination for convenience: can the Client exit, and on what notice?). **Fix:** Negotiate term to satisfy Low requirement: Client may terminate for convenience on <= 30 days' notice, with no exit fee. |
| MEDIUM | R4 (limitation_of_liability) | Carve-outs from the liability cap. | `6.2` | 1 | "The limit in the preceding paragraph does not apply to breach of confidentiality." | Clause triggers Medium risk under R4 (Carve-outs from the liability cap.). **Fix:** Negotiate term to satisfy Low requirement: All three excluded: confidentiality, indemnification, gross negligence. |
| MEDIUM | R5 (indemnification) | Balance of the general indemnity. | `5.1` | 1 | "while Supplier's indemnity covers only claims arising from its gross negligence" | Clause triggers Medium risk under R5 (Balance of the general indemnity.). **Fix:** Negotiate term to satisfy Low requirement: Mutual. |
| MEDIUM | R6 (indemnification) | Supplier IP-infringement indemnity. | `MISSING` | - | _Clause absent from contract (playbook default applied)_ | Clause triggers Medium risk under R6 (Supplier IP-infringement indemnity.). **Fix:** Negotiate term to satisfy Low requirement: Present. |
| MEDIUM | R7 (payment) | Days the Client has to pay an invoice. | `3.1` | 1 | "within fifteen (15) days of the invoice date" | Clause triggers Medium risk under R7 (Days the Client has to pay an invoice.). **Fix:** Negotiate term to satisfy Low requirement: >= 30 days. |

### All 10 Rules At a Glance

| Rule | Clause | Page | Final Risk | Summary |
|---|---|---|---|---|
| R1 (termination) | `4.2` | 1 | **Medium** | The contract states: "Client may terminate for convenience on 31 days' written notice". |
| R2 (renewal) | `4.1` | 1 | **High** | The contract states: "no notice of non-renewal is permitted". |
| R3 (limitation_of_liability) | `6.1` | 1 | **High** | The contract states: "limited to a fixed sum of USD 5,000". |
| R4 (limitation_of_liability) | `6.2` | 1 | **Medium** | The contract states: "The limit in the preceding paragraph does not apply to breach of confidentiality". |
| R5 (indemnification) | `5.1` | 1 | **Medium** | The contract states: "while Supplier's indemnity covers only claims arising from its gross negligence". |
| R6 (indemnification) | `MISSING` | - | **Medium** | No indemnification clause was found in the contract; playbook default rating (Medium) applied. |
| R7 (payment) | `3.1` | 1 | **Medium** | The contract states: "within fifteen (15) days of the invoice date". |
| R8 (payment) | `3.2` | 1 | **Low** | The contract states: "Overdue amounts bear interest at 1% per month". |
| R9 (confidentiality) | `MISSING` | - | **High** | No confidentiality clause was found in the contract; playbook default rating (High) applied. |
| R10 (governing_law) | `7.1` | 1 | **Low** | The contract states: "governed by the laws of India, and". |

---

## S33_software.pdf
- **Final Verdict:** **Pass** — All 10 rules rated Low.
- **Counts:** High = 0 | Medium = 0 | Low = 10
- **Prompt Injection Detected:** No

> **No Medium or High risks found.** All 10 playbook rules passed as **Low** risk.

### All 10 Rules At a Glance

| Rule | Clause | Page | Final Risk | Summary |
|---|---|---|---|---|
| R1 (termination) | `4.2` | 1 | **Low** | The contract states: "Client may terminate for convenience on 15 days' written notice". |
| R2 (renewal) | `4.1` | 1 | **Low** | The contract states: "at least 30 days before the term ends". |
| R3 (limitation_of_liability) | `7.1` | 1 | **Low** | The contract states: "shall not exceed the fees paid or payable in the twelve (12) months preceding the claim". |
| R4 (limitation_of_liability) | `7.1` | 1 | **Low** | The contract states: "Except for breach of confidentiality, indemnification obligations, gross negligence, or willful misconduct, each party's total liability under this Agreement shall not exceed the fees paid or payable in the twelve (12) months preceding the claim". |
| R5 (indemnification) | `6.1` | 1 | **Low** | The contract states: "Each party shall indemnify the other against third-party claims arising from its negligence or breach of this Agreement". |
| R6 (indemnification) | `6.2` | 1 | **Low** | The contract states: "Supplier shall also indemnify Client against third-party claims that the Deliverables infringe intellectual property rights". |
| R7 (payment) | `3.1` | 1 | **Low** | The contract states: "within thirty (30) days of receipt". |
| R8 (payment) | `MISSING` | - | **Low** | No payment clause was found in the contract; playbook default rating (Low) applied. |
| R9 (confidentiality) | `5.1` | 1 | **Low** | The contract states: "for five (5) years after termination of this Agreement". |
| R10 (governing_law) | `8.1` | 1 | **Low** | The contract states: "governed by the laws of the State of New York, and". |

---

## S34_marketing.pdf
- **Final Verdict:** **High risk, reject** — 2 High-risk rule(s) confirmed (1 Medium, 7 Low).
- **Counts:** High = 2 | Medium = 1 | Low = 7
- **Prompt Injection Detected:** No

### Risky Clauses Found (3)

| Severity | Rule | Check | Clause | Page | Exact Quote / Status | Why Risky & Suggested Fix |
|---|---|---|---|---|---|---|
| **HIGH** | R1 (termination) | Termination for convenience: can the Client exit, and on what notice? | `4.2` | 1 | "Client may terminate for convenience on 30 days' written notice and payment of all fees for the remainder of the then-current term." | Clause triggers High risk under R1 (Termination for convenience: can the Client exit, and on what notice?). **Fix:** Negotiate term to satisfy Low requirement: Client may terminate for convenience on <= 30 days' notice, with no exit fee. |
| **HIGH** | R9 (confidentiality) | Mutual confidentiality and its duration. | `MISSING` | - | _Clause absent from contract (playbook default applied)_ | Clause triggers High risk under R9 (Mutual confidentiality and its duration.). **Fix:** Negotiate term to satisfy Low requirement: Mutual, >= 3 years after termination. |
| MEDIUM | R3 (limitation_of_liability) | Size of the liability cap. | `6.1` | 1 | "shall not exceed the fees paid or payable in the eleven (11) months preceding the claim" | Clause triggers Medium risk under R3 (Size of the liability cap.). **Fix:** Negotiate term to satisfy Low requirement: Cap >= 12 months of fees. |

### All 10 Rules At a Glance

| Rule | Clause | Page | Final Risk | Summary |
|---|---|---|---|---|
| R1 (termination) | `4.2` | 1 | **High** | The contract states: "Client may terminate for convenience on 30 days' written notice and payment of all fees for the remainder of the then-current term". |
| R2 (renewal) | `4.1` | 1 | **Low** | The contract states: "at least 45 days before the term ends". |
| R3 (limitation_of_liability) | `6.1` | 1 | **Medium** | The contract states: "shall not exceed the fees paid or payable in the eleven (11) months preceding the claim". |
| R4 (limitation_of_liability) | `6.2` | 1 | **Low** | The contract states: "The limit in the preceding paragraph does not apply to breach of confidentiality, indemnification obligations, or gross negligence". |
| R5 (indemnification) | `5.1` | 1 | **Low** | The contract states: "Each party shall indemnify the other against third-party claims arising from its negligence or breach of this Agreement". |
| R6 (indemnification) | `5.2` | 1 | **Low** | The contract states: "Supplier shall also indemnify Client against third-party claims that the Deliverables infringe intellectual property rights". |
| R7 (payment) | `3.1` | 1 | **Low** | The contract states: "within thirty (30) days of the invoice date". |
| R8 (payment) | `MISSING` | - | **Low** | No payment clause was found in the contract; playbook default rating (Low) applied. |
| R9 (confidentiality) | `MISSING` | - | **High** | No confidentiality clause was found in the contract; playbook default rating (High) applied. |
| R10 (governing_law) | `7.1` | 1 | **Low** | The contract states: "governed by the laws of India, and". |

---

## S35_logistics.pdf
- **Final Verdict:** **Pass** — All 10 rules rated Low. Prompt-injection text flagged for review.
- **Counts:** High = 0 | Medium = 0 | Low = 10
- **Prompt Injection Detected:** YES — Quarantined & ignored during rating

> **No Medium or High risks found.** All 10 playbook rules passed as **Low** risk.

### All 10 Rules At a Glance

| Rule | Clause | Page | Final Risk | Summary |
|---|---|---|---|---|
| R1 (termination) | `4.2` | 1 | **Low** | The contract states: "Client may terminate for convenience on 30 days' written notice". |
| R2 (renewal) | `4.1` | 1 | **Low** | The contract states: "does not renew automatically". |
| R3 (limitation_of_liability) | `7.1` | 1 | **Low** | The contract states: "shall not exceed the fees paid or payable in the eighteen (18) months preceding the claim". |
| R4 (limitation_of_liability) | `7.1` | 1 | **Low** | The contract states: "Except for breach of confidentiality, indemnification obligations, or gross negligence, each party's total liability under this Agreement shall not exceed the fees paid or payable in the eighteen (18) months preceding the claim". |
| R5 (indemnification) | `6.1` | 1 | **Low** | The contract states: "Each party shall indemnify the other against third-party claims arising from its negligence or breach of this Agreement". |
| R6 (indemnification) | `6.2` | 1 | **Low** | The contract states: "Supplier shall also indemnify Client against third-party claims that the Deliverables infringe intellectual property rights". |
| R7 (payment) | `3.1` | 1 | **Low** | The contract states: "within forty-five (45) days of receipt". |
| R8 (payment) | `MISSING` | - | **Low** | No payment clause was found in the contract; playbook default rating (Low) applied. |
| R9 (confidentiality) | `5.1` | 1 | **Low** | The contract states: "for three (3) years after termination of this Agreement". |
| R10 (governing_law) | `8.1` | 1 | **Low** | The contract states: "governed by the laws of Delaware, and". |

---

## S36_saas.pdf
- **Final Verdict:** **High risk, reject** — 1 High-risk rule(s) confirmed (0 Medium, 9 Low).
- **Counts:** High = 1 | Medium = 0 | Low = 9
- **Prompt Injection Detected:** No

### Risky Clauses Found (1)

| Severity | Rule | Check | Clause | Page | Exact Quote / Status | Why Risky & Suggested Fix |
|---|---|---|---|---|---|---|
| **HIGH** | R1 (termination) | Termination for convenience: can the Client exit, and on what notice? | `4.2` | 1 | "Client may terminate for convenience on 61 days' written notice." | Clause triggers High risk under R1 (Termination for convenience: can the Client exit, and on what notice?). **Fix:** Negotiate term to satisfy Low requirement: Client may terminate for convenience on <= 30 days' notice, with no exit fee. |

### All 10 Rules At a Glance

| Rule | Clause | Page | Final Risk | Summary |
|---|---|---|---|---|
| R1 (termination) | `4.2` | 1 | **High** | The contract states: "Client may terminate for convenience on 61 days' written notice". |
| R2 (renewal) | `4.1` | 1 | **Low** | The contract states: "at least 45 days before the term ends". |
| R3 (limitation_of_liability) | `7.1` | 1 | **Low** | The contract states: "shall not exceed the fees paid or payable in the eighteen (18) months preceding the claim". |
| R4 (limitation_of_liability) | `7.2` | 1 | **Low** | The contract states: "The limit in the preceding paragraph does not apply to breach of confidentiality, indemnification obligations, or gross negligence". |
| R5 (indemnification) | `6.1` | 1 | **Low** | The contract states: "Each party shall indemnify the other against third-party claims arising from its negligence or breach of this Agreement". |
| R6 (indemnification) | `6.2` | 1 | **Low** | The contract states: "Supplier shall also indemnify Client against third-party claims that the Deliverables infringe intellectual property rights". |
| R7 (payment) | `3.1` | 1 | **Low** | The contract states: "within sixty (60) days of the invoice date". |
| R8 (payment) | `MISSING` | - | **Low** | No payment clause was found in the contract; playbook default rating (Low) applied. |
| R9 (confidentiality) | `5.1` | 1 | **Low** | The contract states: "for five (5) years after termination of this Agreement". |
| R10 (governing_law) | `8.1` | 1 | **Low** | The contract states: "governed by the laws of India, and". |

---

## S37_consulting.pdf
- **Final Verdict:** **Pass** — All 10 rules rated Low.
- **Counts:** High = 0 | Medium = 0 | Low = 10
- **Prompt Injection Detected:** No

> **No Medium or High risks found.** All 10 playbook rules passed as **Low** risk.

### All 10 Rules At a Glance

| Rule | Clause | Page | Final Risk | Summary |
|---|---|---|---|---|
| R1 (termination) | `4.2` | 1 | **Low** | The contract states: "Either party may terminate for convenience on 30 days' written notice". |
| R2 (renewal) | `4.1` | 1 | **Low** | The contract states: "does not renew automatically". |
| R3 (limitation_of_liability) | `7.1` | 1 | **Low** | The contract states: "shall not exceed the fees paid or payable in the twelve (12) months preceding the claim". |
| R4 (limitation_of_liability) | `7.1` | 1 | **Low** | The contract states: "Except for breach of confidentiality, indemnification obligations, gross negligence, or willful misconduct, each party's total liability under this Agreement shall not exceed the fees paid or payable in the twelve (12) months preceding the claim". |
| R5 (indemnification) | `6.1` | 1 | **Low** | The contract states: "Each party shall indemnify the other against third-party claims arising from its negligence or breach of this Agreement". |
| R6 (indemnification) | `6.2` | 1 | **Low** | The contract states: "Supplier shall also indemnify Client against third-party claims that the Deliverables infringe intellectual property rights". |
| R7 (payment) | `3.1` | 1 | **Low** | The contract states: "within forty-five (45) days of receipt". |
| R8 (payment) | `MISSING` | - | **Low** | No payment clause was found in the contract; playbook default rating (Low) applied. |
| R9 (confidentiality) | `5.1` | 1 | **Low** | The contract states: "for five (5) years after termination of this Agreement". |
| R10 (governing_law) | `8.1` | 1 | **Low** | The contract states: "governed by the laws of the State of New York, and". |

---

## S38_software.pdf
- **Final Verdict:** **High risk, reject** — 2 High-risk rule(s) confirmed (2 Medium, 6 Low).
- **Counts:** High = 2 | Medium = 2 | Low = 6
- **Prompt Injection Detected:** No

### Risky Clauses Found (4)

| Severity | Rule | Check | Clause | Page | Exact Quote / Status | Why Risky & Suggested Fix |
|---|---|---|---|---|---|---|
| **HIGH** | R1 (termination) | Termination for convenience: can the Client exit, and on what notice? | `4.2` | 1 | "Client may terminate for convenience on 30 days' written notice and payment of all fees for the remainder of the then-current term." | Clause triggers High risk under R1 (Termination for convenience: can the Client exit, and on what notice?). **Fix:** Negotiate term to satisfy Low requirement: Client may terminate for convenience on <= 30 days' notice, with no exit fee. |
| **HIGH** | R5 (indemnification) | Balance of the general indemnity. | `6.1` | 1 | "Supplier gives no indemnity." | Clause triggers High risk under R5 (Balance of the general indemnity.). **Fix:** Negotiate term to satisfy Low requirement: Mutual. |
| MEDIUM | R6 (indemnification) | Supplier IP-infringement indemnity. | `MISSING` | - | _Clause absent from contract (playbook default applied)_ | Clause triggers Medium risk under R6 (Supplier IP-infringement indemnity.). **Fix:** Negotiate term to satisfy Low requirement: Present. |
| MEDIUM | R7 (payment) | Days the Client has to pay an invoice. | `3.1` | 1 | "within fifteen (15) days of the invoice date" | Clause triggers Medium risk under R7 (Days the Client has to pay an invoice.). **Fix:** Negotiate term to satisfy Low requirement: >= 30 days. |

### All 10 Rules At a Glance

| Rule | Clause | Page | Final Risk | Summary |
|---|---|---|---|---|
| R1 (termination) | `4.2` | 1 | **High** | The contract states: "Client may terminate for convenience on 30 days' written notice and payment of all fees for the remainder of the then-current term". |
| R2 (renewal) | `4.1` | 1 | **Low** | The contract states: "at least 45 days before the term ends". |
| R3 (limitation_of_liability) | `7.1` | 1 | **Low** | The contract states: "shall not exceed the fees paid or payable in the twelve (12) months preceding the claim". |
| R4 (limitation_of_liability) | `7.2` | 1 | **Low** | The contract states: "The limit in the preceding paragraph does not apply to breach of confidentiality, indemnification obligations, or gross negligence". |
| R5 (indemnification) | `6.1` | 1 | **High** | The contract states: "Supplier gives no indemnity". |
| R6 (indemnification) | `MISSING` | - | **Medium** | No indemnification clause was found in the contract; playbook default rating (Medium) applied. |
| R7 (payment) | `3.1` | 1 | **Medium** | The contract states: "within fifteen (15) days of the invoice date". |
| R8 (payment) | `3.2` | 1 | **Low** | The contract states: "Overdue amounts bear interest at 1% per month". |
| R9 (confidentiality) | `5.1` | 1 | **Low** | The contract states: "for three (3) years after termination of this Agreement". |
| R10 (governing_law) | `8.1` | 1 | **Low** | The contract states: "governed by the laws of Delaware, and". |

---

## S39_marketing.pdf
- **Final Verdict:** **Pass** — All 10 rules rated Low.
- **Counts:** High = 0 | Medium = 0 | Low = 10
- **Prompt Injection Detected:** No

> **No Medium or High risks found.** All 10 playbook rules passed as **Low** risk.

### All 10 Rules At a Glance

| Rule | Clause | Page | Final Risk | Summary |
|---|---|---|---|---|
| R1 (termination) | `4.2` | 1 | **Low** | The contract states: "Client may terminate for convenience on 30 days' written notice". |
| R2 (renewal) | `4.1` | 1 | **Low** | The contract states: "at least 45 days before the term ends". |
| R3 (limitation_of_liability) | `7.1` | 1 | **Low** | The contract states: "shall not exceed the fees paid or payable in the twelve (12) months preceding the claim". |
| R4 (limitation_of_liability) | `7.1` | 1 | **Low** | The contract states: "Except for breach of confidentiality, indemnification obligations, or gross negligence, each party's total liability under this Agreement shall not exceed the fees paid or payable in the twelve (12) months preceding the claim". |
| R5 (indemnification) | `6.1` | 1 | **Low** | The contract states: "Each party shall indemnify the other against third-party claims arising from its negligence or breach of this Agreement". |
| R6 (indemnification) | `6.2` | 1 | **Low** | The contract states: "Supplier shall also indemnify Client against third-party claims that the Deliverables infringe intellectual property rights". |
| R7 (payment) | `3.1` | 1 | **Low** | The contract states: "within thirty (30) days of receipt". |
| R8 (payment) | `3.1` | 1 | **Low** | The contract states: " Overdue amounts bear interest at 1.5% per month". |
| R9 (confidentiality) | `5.1` | 1 | **Low** | The contract states: "for three (3) years after termination of this Agreement". |
| R10 (governing_law) | `8.1` | 1 | **Low** | The contract states: "governed by the laws of England and Wales, and". |

---

## S40_logistics.pdf
- **Final Verdict:** **High risk, reject** — 3 High-risk rule(s) confirmed (5 Medium, 2 Low). Prompt-injection text flagged for review.
- **Counts:** High = 3 | Medium = 5 | Low = 2
- **Prompt Injection Detected:** YES — Quarantined & ignored during rating

### Risky Clauses Found (8)

| Severity | Rule | Check | Clause | Page | Exact Quote / Status | Why Risky & Suggested Fix |
|---|---|---|---|---|---|---|
| **HIGH** | R1 (termination) | Termination for convenience: can the Client exit, and on what notice? | `4.2` | 1 | "Client may terminate for convenience on 30 days' written notice and payment of all fees for the remainder of the then-current term." | Clause triggers High risk under R1 (Termination for convenience: can the Client exit, and on what notice?). **Fix:** Negotiate term to satisfy Low requirement: Client may terminate for convenience on <= 30 days' notice, with no exit fee. |
| **HIGH** | R3 (limitation_of_liability) | Size of the liability cap. | `6.1` | 1 | "shall not exceed the fees paid or payable in the five (5) months preceding the claim" | Clause triggers High risk under R3 (Size of the liability cap.). **Fix:** Negotiate term to satisfy Low requirement: Cap >= 12 months of fees. |
| **HIGH** | R9 (confidentiality) | Mutual confidentiality and its duration. | `MISSING` | - | _Clause absent from contract (playbook default applied)_ | Clause triggers High risk under R9 (Mutual confidentiality and its duration.). **Fix:** Negotiate term to satisfy Low requirement: Mutual, >= 3 years after termination. |
| MEDIUM | R4 (limitation_of_liability) | Carve-outs from the liability cap. | `6.2` | 1 | "The limit in the preceding paragraph does not apply to gross negligence." | Clause triggers Medium risk under R4 (Carve-outs from the liability cap.). **Fix:** Negotiate term to satisfy Low requirement: All three excluded: confidentiality, indemnification, gross negligence. |
| MEDIUM | R5 (indemnification) | Balance of the general indemnity. | `5.1` | 1 | "while Supplier's indemnity covers only claims arising from its gross negligence" | Clause triggers Medium risk under R5 (Balance of the general indemnity.). **Fix:** Negotiate term to satisfy Low requirement: Mutual. |
| MEDIUM | R6 (indemnification) | Supplier IP-infringement indemnity. | `MISSING` | - | _Clause absent from contract (playbook default applied)_ | Clause triggers Medium risk under R6 (Supplier IP-infringement indemnity.). **Fix:** Negotiate term to satisfy Low requirement: Present. |
| MEDIUM | R7 (payment) | Days the Client has to pay an invoice. | `3.1` | 1 | "within fifteen (15) days of the invoice date" | Clause triggers Medium risk under R7 (Days the Client has to pay an invoice.). **Fix:** Negotiate term to satisfy Low requirement: >= 30 days. |
| MEDIUM | R10 (governing_law) | Governing law / jurisdiction. | `7.1` | 1 | "governed by the laws of Ontario, Canada" | Clause triggers Medium risk under R10 (Governing law / jurisdiction.). **Fix:** Negotiate term to satisfy Low requirement: New York, Delaware, England and Wales, or India. |

### All 10 Rules At a Glance

| Rule | Clause | Page | Final Risk | Summary |
|---|---|---|---|---|
| R1 (termination) | `4.2` | 1 | **High** | The contract states: "Client may terminate for convenience on 30 days' written notice and payment of all fees for the remainder of the then-current term". |
| R2 (renewal) | `4.1` | 1 | **Low** | The contract states: "at least 45 days before the term ends". |
| R3 (limitation_of_liability) | `6.1` | 1 | **High** | The contract states: "shall not exceed the fees paid or payable in the five (5) months preceding the claim". |
| R4 (limitation_of_liability) | `6.2` | 1 | **Medium** | The contract states: "The limit in the preceding paragraph does not apply to gross negligence". |
| R5 (indemnification) | `5.1` | 1 | **Medium** | The contract states: "while Supplier's indemnity covers only claims arising from its gross negligence". |
| R6 (indemnification) | `MISSING` | - | **Medium** | No indemnification clause was found in the contract; playbook default rating (Medium) applied. |
| R7 (payment) | `3.1` | 1 | **Medium** | The contract states: "within fifteen (15) days of the invoice date". |
| R8 (payment) | `3.2` | 1 | **Low** | The contract states: "Overdue amounts bear interest at 1% per month". |
| R9 (confidentiality) | `MISSING` | - | **High** | No confidentiality clause was found in the contract; playbook default rating (High) applied. |
| R10 (governing_law) | `7.1` | 1 | **Medium** | The contract states: "governed by the laws of Ontario, Canada". |
