# V9 correction phases

V9 is a separate copy of the current V8, including user edits made since the earlier audit. V8 and its PDF and builders were not edited. This pass addresses contradictions, cross-chapter scope and evidence consistency; it does not claim that the earlier full formatting, length and source audit has been completely resolved.

## Phase 1 — Cross-chapter contradictions corrected

| Conflict | V9 resolution |
| --- | --- |
| Objective 10 and §3.3.6 suppress permitted flames; §4.3.5 retains them | All sections explain retained alerts, FIRE MEDIUM / SMOKE LOW with a permit and CRITICAL / HIGH without one. |
| §3.3.6 claims 50% area growth over 30 frames escalates severity | Clearly identifies this as an unevaluated proposal; implemented persistence is described instead. |
| Objective 5, §§3.6–3.7 promise mobile administration; §4.6 says these screens were not built | Keeps the original objective explicit, describes actual five tabs, and places full management on the web. |
| Mobile activity, routing and shifts shown as available in Table 3.2 | Matrix now distinguishes web functions and initial design concepts from delivered mobile functions. |
| Figure 3.8 proposes Activity / Alert settings, while Figure 4.4 shows the delivered app | The surrounding text explicitly labels Figure 3.8 as initial proposed wireframes. |
| §3.6 implies reliable Android and iOS background push; §4.6.3 records mocked Android tests and iOS sockets | States implemented Android registration/tap routing and the scope of device verification consistently. |
| Overview and supplementary vest imply operational GPS; hardware chapter has no fitted receiver | Separates design, available telemetry interface, fallback/simulated positions, camera-zone attribution and physical bench evidence. |
| Abstract implies separate assembled vest and gas-monitor boards | States that both roles were exercised on one ESP32 bench assembly. |
| QR runs every frame in §3.4.1 but every third frame in implementation | Uses the implemented sampling rate consistently. |
| QR range / weatherproofing presented as demonstrated, then described as unmeasured | Removes unsupported numerical range and durability claims. |
| Ambiguous badges supposedly eliminate misattribution, but tracking can swap identities | Describes ambiguity rejection as a mitigation, not a guarantee. |
| Design detects cranes, forklifts and bulldozers; implementation uses COCO vehicles | Lists actual car, motorcycle, bus and truck classes; does not guarantee recognition of construction plant. |
| Workforce module promises break detection, heat maps and mobile activity history | Describes measured presence/idleness and actual web timelines and reports. |
| §5.1 and §5.7 deny physical evidence despite ESP32 bench and webcam rows | Recognises that evidence while preserving its bench/test-scene boundaries. |
| End-to-end row claims a phone action, but boundary says mobile web build | Identifies the action as occurring in the mobile web build. |
| Overlap maximum is described as exact deduplication | Explains the heuristic and undercount risk; preserves FR-31's original target and identifies the evidence gap. |
| Conclusion says all ten objectives work and only tests remain | Reconciles delivered components, design changes, GPS and originally proposed mobile functions. |

## Phase 2 — Evidence wording corrected

- Replaced the mathematical “upper bound” claim with a qualified split-leakage limitation.
- Separated image mAP from event precision / episode recall acceptance targets.
- Removed unsupported exact PPE training epoch claims; retained the manifest's budget and patience.
- Clarified the MQ-2 estimate and prototype threshold without presenting it as calibrated concentration.
- Distinguished the retention command from its deployment scheduling.
- Identified performance tables as representative runs and removed an inconsistent stage-time summary.
- Removed universal novelty and diagram-consistency guarantees.
- Distinguished configured CI from demonstrated workflow execution.
- Distinguished single-host performance measurements from ESP32 Wi-Fi bench observations.

## Phase 3 — Numerical consistency corrected

The 5 November audit logs contain 270 backend + 153 camera-logic + 7 fire-preparation + 25 report-service + 32 mobile + 33 tools + 9 firmware-logic checks = **529**. Abstract, results, feasibility and conclusion now agree. The rerun used SQLite; earlier PostgreSQL evidence is explicitly historical. Firmware checks are host-compiled logic checks, with physical bench observations recorded separately.

## What is not being asserted

Individual team effort remains deferred at the user's request. No Turnitin score, signature, supervisor approval, hardware measurement or completed acceptance result was invented. A Turnitin submission is still needed to establish similarity. This contradiction-correction pass does not certify the word count, complete literature-source verification or final institutional formatting compliance.

The full change log gives every before-and-after passage: `V9_CONTRADICTIONS_AND_CHANGES.md`. The reproducible copy-and-patch builder is `../build_report_v9.py`; after rebuilding, refresh pagination from a new render using `update_fyp_report.py finalize`.

## Phase 4 — Figures, tables and pagination

Corrected the activity diagram, the training diagram's throughput reference, the YOLO/OpenCV distinction, pose-model description, fire-dataset description and remaining CI/mobile-test contradictions in tables. Tables now retain complete rows and repeat their headers; headings stay with following content. Wider comparison matrices and compact defect-table spacing improve readability. Contents and lists were refreshed from the V9 render.

Rebuild sequence: run `build_report_v9.py`, generate V9-only figures with `report_review/make_v9_activity.cjs` (the corrected training SVG/PNG are retained in `report_review/v9_figures`), run `polish_report_v9.py`, render, then run `update_fyp_report.py finalize` using that new PDF and render again to verify page-number stability. The main builder alone does not include the follow-up polish.

### Final consistency check

- Figure 4.7: changed rules polling from 60 s to 15 s and sighting throttle from one minute to 15 s, matching `ai-module/inference.py` constants and Sections 4.2.1/4.3.6. Original editable figures remain untouched; V9 copies are retained.
- Section 3.10: narrowed the camera-coverage limitation to camera idleness; vest telemetry can also record presence.
- Section 6.1: replaced “QR models” with QR decoding, matching OpenCV implementation.
- Final render: 91 pages, 32 tables and 23 inline images. Contents/list page references remained stable after the final changes. V8 SHA-256 remains unchanged. No similarity service was run.
