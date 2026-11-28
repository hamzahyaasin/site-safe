# Report correction and submission plan

Prepared 5 November 2026 for the planned 6 November submission. This is a plan; no report edits or PDF export have been performed by this task.

## Outcome

Produce a concise, internally consistent report that accurately describes Site-Safe, meets the selected university format, attributes borrowed material, and is ready for the institutional similarity check. A successful correction pass cannot guarantee a Turnitin result. Similarity clearance is a separate final stage requiring the actual institutional report.

Keep the six-chapter structure. Preserve V7 and the existing V8 as baselines. Build the corrected candidate as `docs/SiteSafe_FYP_Report_V9.docx`; produce its submission PDF only after content and formatting are settled. Temporary renders used for layout checking are QA intermediates, not submission exports.

Do not add project features, retrain models, redesign the portal, upgrade dependencies, or manufacture tests to improve the report's appearance. The report should describe the work actually completed, with appropriate boundaries. Correct the report before expanding the project.

## Working files and authority

Repository root: `/Users/hamza/code/site-safe`.

| File or directory | Role |
|---|---|
| `docs/REPORT_V8_JUDGE_AUDIT_2026-11-05.md` | Starting findings, to be verified rather than treated as infallible |
| `docs/SiteSafe_FYP_Report_V7.docx` | Immutable builder input; inherited Chapters 1–3 originate here |
| `docs/SiteSafe_FYP_Report_V8.docx` | Current submission baseline; preserve |
| `docs/report_v8_content.py` | Abstract, edits to Chapters 1–3, requirements, Chapters 4–6, appendices, references |
| `docs/build_report_v8.py` | V8-derived build pipeline; can output V9 without renaming the script |
| `docs/update_fyp_report.py` | Shared typography, table and contents/finalization helpers |
| `docs/figures/make_figures.py`, `make_charts.py`, editable figure files | Diagram/chart sources; update when their claims change |
| `docs/evidence/audit_2026-11-05/` | Fresh audit logs, including test boundaries |
| `tools/measure/results/`, `ai-module/models/*_export/` | Raw performance and model evidence |
| `/Users/hamza/Downloads/fyp guide/` | The supplied university guidelines and SOP |

For implementation facts, inspect code and evidence. Code proves implementation, not successful physical operation. For historical results, preserve dates and distinguish contemporaneous records from fresh reruns. For institutional requirements, use the supplied documents plus any actual supervisor/coordinator instruction. For literature, use verified publications and primary product documentation. Older planning notes are not authoritative descriptions of current delivery.

Edits must survive regeneration: change the content/builder/figure sources, not only the generated DOCX. The current Chapter 1–3 patch mechanism matches old paragraph prefixes; confirm each replacement matches exactly once. Do not pass the generated V8/V9 back into the V7-based builder.

## Decisions to collect once

These inputs may affect final sign-off, but independent corrections can proceed while they are pending.

| Input | Needed from the team | Working default if unanswered |
|---|---|---|
| Word-count interpretation | Do tables, captions and appendices count? Written department/supervisor instruction if available | Use the conservative literal rule: include them unless expressly excluded; target about 10,000 counted words |
| Conflicting formatting rules | Which document controls captions and title-page numbering? | General Report Guidelines for visual format; SOP for process and assessment. Record this as an assumption, not approval |
| Cover identity | Exact faculty, campus, degree, supervisor spelling, submission month/year | Preserve verified names/campus; use November 2026 for the planned submission unless the department requires another date |
| Human effort | Each member's actual tasks, approximate time and what one person-month means | Do not invent or infer effort from commit totals; leave an explicit unresolved item outside the submission candidate |
| Physical evidence | Available dated bench notes/photos/logs; phone build/push results; GPS fitting status | Retain last supported state; do not turn a user's general “we have it” statement into measured results |
| Training history | Original PPE Colab log supporting completed/best epoch | Remove unsubstantiated exact completed/best-epoch numbers; retain the recorded training budget/settings |
| Figure/clip provenance | Sources and licences for images/videos visible in screenshots | Identify and attribute; if unverifiable, replace with demonstrably team-owned material without fabricating a test |
| Submission stage | Initial similarity draft versus final approved/bound report | Prepare initial-scan candidate; keep issued scores/signatures pending until obtained |

## Sequence and deliverables

Use the prompts in `docs/REPORT_CORRECTION_PROMPTS_2026-11-05.md` in order. Keep one integration owner; do not run simultaneous writers against the shared content or builder files.

| Phase | Work | Output and exit condition |
|---|---|---|
| 0 | Freeze baseline, inspect builder, record decisions, create issue register | Preserved baseline and a reproducible source-to-DOCX route; all audit findings have IDs |
| 1 | Establish factual and measurement evidence | Claim/evidence matrix covering every major subsystem and quantitative claim |
| 2 | Correct delivery claims throughout report and figures | No contradictory status statements; no unsupported physical-performance assertions |
| 3 | Verify citations, rewrite literature synthesis, record visual provenance | Claim-supported IEEE references; defensible comparison and novelty statement |
| 4 | Shorten to an agreed counted-word budget | Count report proves 8,500–10,500 under stated convention, with useful margin |
| 5 | Apply template, complete known front matter, rebuild V9 | Structurally correct DOCX; unknown human facts remain explicitly tracked |
| 6 | Independent-style judge pass and targeted regression | Every finding closed with evidence, or clearly marked unresolved; no silent waivers |
| 7 | Freeze content; final Word export, custom pagination finalization and visual QA | DOCX/PDF pair agrees; every contents/list entry checked against the final export |
| 8 | Institutional similarity check and legitimate revisions | Actual report reviewed; required threshold and paperwork satisfied |

Suggested allocation of available editing time: 10% baseline/evidence, 25% factual corrections, 20% references/literature, 20% shortening, 15% formatting/export, 10% final review. This is a prioritization guide, not a promise that the whole job takes a fixed number of hours. Do not consume the export/review buffer polishing minor prose.

## Phase 0 and 1: define the evidence before editing

Create `docs/report_review/ISSUES.md`, `DECISIONS.md`, `CLAIMS_AND_EVIDENCE.md`, `NUMBERS.md`, and a baseline manifest. Record original file hashes and existing user changes; never revert or commit unrelated changes automatically.

Every claim row should contain: claim ID; report occurrences including tables/figures; code/evidence path; date/environment; proposed/implemented/logic-tested/integrated/bench-tested/field-validated/deferred status; acceptance criterion met or unmet; approved wording. These statuses describe different types of evidence, not a universal ladder where a unit test proves a higher-level requirement.

Cover all FR-01–FR-34 and NFR-01–NFR-07. Add objective-to-requirement mapping. An existing feature and an unmet acceptance criterion can coexist. Retain original approved objectives; distinguish partial delivery or an approved scope change rather than retroactively rewriting objectives to make every outcome pass.

For numerical claims, retain the dataset/split/model identity, numerator and denominator, metric definition, test sample size, date, host and measurement endpoints. Reconcile abstract, body, tables, charts, captions and conclusion from the same ledger. Do not compare 72.3% mAP from another dataset directly to this model's mAP as a controlled superiority test.

Use the fresh 5 November count of 529 only with its precise qualification: 270 SQLite backend + 153 camera + 7 fire-preparation + 25 report service + 32 mobile + 33 tools + 9 host-compiled firmware test functions. PostgreSQL results are historical unless rerun; firmware logic tests are not ESP32 hardware tests. Either retain 525 as an explicitly dated historical result or update all current summaries consistently. Prefer a single current suite table with separate historical experiment dates.

## Phase 2: exhaustive factual correction checklist

| ID | Correction | Locations to sweep |
|---|---|---|
| F01 | Fire is retained; permitted FIRE MEDIUM and SMOKE LOW; no implemented growth escalation claim | Objective 10, scope, §3.3.6, §4.3.5, FRs, diagrams, outcomes |
| F02 | Separate mobile delivered screens from deferred activity/admin/rule/shift features and web-only actions | Objective 5, §§3.6–3.7, Table 3.2, wireframes, §4.6, manuals, §6.2 |
| F03 | Android push registration/mock tests versus unverified physical delivery; iOS socket limitation | Abstract, architecture, mobile narrative, FR-16/28, tests, conclusion |
| F04 | Remove unmeasured QR distance, weatherproofing and guaranteed identity claims; correct sampling cadence | §§3.3.1, 3.4.1, 3.10, requirements, diagrams, outcomes |
| F05 | Name actual COCO classes and state specialized construction-plant limitations | §3.3.3, §4.3.7, class labels, limitations |
| F06 | Distinguish vest SOS, fixed zone gas monitor, one combined bench board, GPS not fitted | Abstract, architecture, components/pins, protocols, tests, all diagrams/manuals |
| F07 | Remove “none used an assembled vest”; label mobile-sized web tests correctly | §5.7, Table IV.2, summary claims |
| F08 | Use uncalibrated LPG-equivalent estimates; no concentration-accuracy or gas-type certification claim | Bench results, hardware tables, limitations |
| F09 | Configured fixed coordinates are not measured GPS; do not conflate camera-zone location with GPS | Telemetry explanations, screenshots, map and geofencing claims |
| F10 | Overlapping-camera max-count heuristic is not guaranteed identity deduplication | FR-31, §4.4, outcomes, figures |
| F11 | Reconcile every test count and its date/environment | Abstract, feasibility, Tables 4.7/5.1/IV.1, §6.1, charts |
| F12 | Reconcile throughput runs/stage medians; label selected runs if not showing all | §5.6, Table 5.4, raw measurement references |
| F13 | Verify training epoch history or remove unsupported exact values | §4.3.2, Table 4.5, pipeline figure |
| F14 | Preserve weak missing-class performance and non-independent split; replace “upper bound” with “potentially optimistic” where a mathematical bound is not established | Abstract, model/evaluation sections, charts, conclusions |
| F15 | Tie detection claims to image versus event metrics; retain unmeasured acceptance criteria | FR-04/05/06/07/09/10, Chapter 5, outcome table |
| F16 | Separate automated evidence, recorded integration exercises and new physical observations | Entire evaluation, all outcome summaries |
| F17 | Remove unqualified “all objectives complete,” instant/reliable/always/never promises where unsupported | Abstract, introduction, §6.2 and global search |
| F18 | Check timing/retention/durability statements against actual execution and setup | Rule polling, snapshot purge scheduling, notifications, offline detection, manuals |

F18 is a verification task, not a pre-established defect. A purge command existing does not prove automatic scheduling; code support for a transport does not prove deployment. Use similarly careful wording throughout.

Preserve the positive contribution: implemented integration, reliable event storage in measured trials, traceability, recorded defects, working portal/mobile-web paths and honest bench observations. Avoid replacing all assertions with vague “may” language. State exactly what was demonstrated.

## Phase 3: literature, references and originality

Verify every factual claim in Chapters 1–2 against its cited source, not merely the existence of the bibliography entry. Check all bibliography metadata: author, title, venue, year, pages/article ID, DOI, version, URL and actual access date. Use direct feature/document URLs rather than generic homepages for product comparisons. Mark inaccessible sources unverified; do not claim full-text review from a search snippet.

Correct SafetyCulture's sensor/dashboard characterization using a verified product/version. Distinguish “not described in reviewed source” from “does not exist.” Replace global novelty claims with a bounded comparison of the systems actually reviewed. Date older ILO/LFS figures. Attribute secondary accounts accurately, including CCTV experiments reviewed by Stainer et al.

Calculate the recent-reference proportion under the department's interpretation of “last five years” and the denominator explicitly. Access dates and software version dates are not recent scholarly literature. Improve recent research coverage by replacing weak/irrelevant comparisons and synthesizing relevant primary studies; do not pad references or remove necessary foundational citations to game a ratio. If the 50% highest-band criterion cannot be demonstrated, disclose that remaining rubric gap.

Create a source-to-claim table and a figure-provenance table. Mark original diagrams as team-generated where accurate; acknowledge adaptations. Original application screenshots may contain third-party camera imagery, maps and icons: keep attribution visible and record the underlying assets. Avoid fabricated screenshot replacements that imply an unperformed experiment.

Write explanations in the team's own technical reasoning, preserving citations. Quotation requires appropriate marking. No promise of a target similarity percentage, no “humanizer,” no synonym spinning and no removal of attribution to reduce matching. The aim is academic integrity and defensibility.

## Phase 4: shorten without losing the assessed substance

First compute two views: (a) chapter prose for editorial purposes, (b) the actual submission count under the selected rule. The audit's totals are estimates; use a reproducible XML/Word count and state inclusions. Count table text once per real cell, headings/captions and retained appendices; explicitly handle merged cells, text boxes and figure labels rather than silently ignoring them. Cross-check using Word. No hidden text or text-as-image workaround.

Conservative working budget, including chapter tables/headings/captions and retained appendices:

| Part | Target words |
|---|---:|
| Chapter 1 | 850 |
| Chapter 2 | 1,200 |
| Chapter 3 | 2,000 |
| Chapter 4 | 2,300 |
| Chapter 5 | 1,650 |
| Chapter 6 | 500 |
| Essential appendices | 1,500 |
| Total | 10,000 |

These are editing budgets, not university-prescribed chapter lengths. If appendices are expressly excluded, keep richer appendices and redistribute the budget; preserve the 10,500 cap on the counted material. The literal conservative route needs substantial reduction from the current chapters plus appendices, not a cosmetic trim.

Cut repeated architecture explanations between Chapters 3 and 4; retain Chapter 3 requirements/rationale and Chapter 4 implementation/design decisions. Compress generic background and marketing language. Keep a concise FR matrix with every requirement ID, status/criterion link and no duplicated prose. Retain required use cases, feasibility, resource/effort information, architecture views, test environment, important metrics and validity limitations. Condense endpoint/schema inventories and manuals while retaining essential self-contained setup/use instructions. Put optional exhaustive API listings/raw logs in supporting repository material only if departmental requirements allow; removing mandatory content to hit the cap is not acceptable.

Keep the key experiments and core requirement-status summary in Chapter 5. Appendices may carry detail, but examiners should understand the evidence without opening a repository. Do not delete failed runs or qualifications while leaving the success claims.

## Phase 5: formatting and reproducible build

Apply numbered heading size by logical depth, not the misleading inherited Word style name: 1.1 is first-level 16 pt, 1.1.1 second-level 14 pt, and any third-level 12 pt. Preserve chapter title pages at 18/22 pt. Avoid globally increasing Heading 2 if that changes unrelated front matter or contents entries.

Check A4 and margins in every section; TNR 12 justified body, 1.5 spacing; selected caption font at 10 pt; correct table/figure caption position; consecutive numbering and pre-introduction; no body bullets outside allowed objectives; header row repeats, no clipped tables or broken cells; readable figures at print scale; references separator and the chosen page-number convention.

Update only confirmed personal details. Replace the task-division placeholder with team-provided information. Do not invent signatures, similarity index, IDs, scan date or approval. Keep a distinction between legitimate pending official fields and unfinished report content.

Retain citation keys `[@key]` in source and let the builder number references. Verify all keys resolve, all entries are used, numbering follows first appearance, and no old numeric citation survives inadvertently. Check references in tables/captions as well as prose.

Rebuild from V7 to V9. Compare extracted V9 text against the approved source/claim matrix. Inspect inherited text specifically; source edits alone do not prove it reached the generated document. Rebuilding twice should reproduce content/structure apart from expected metadata changes.

## Phase 6: release review before export

Use a fresh, read-only examiner pass over the generated DOCX, current source and evidence. Check every F01–F18 item, all institutional requirements, every reference and figure attribution, and the final word count. Search globally for stale test totals, old dates, “suppression,” “5–10,” “all objectives,” “phone,” “GPS,” “100%,” “instant,” “guarantee,” placeholders and unmatched citation keys; assess context rather than blindly deleting matches.

Run structural checks for table/figure references, style rules, section numbering, citation completeness, tracked changes and hidden text. Check charts against raw data. Compare the updated objective outcome table to FR/NFR acceptance status.

No need to rerun the entire application suite for prose edits. Run relevant checks if a report-generation helper changes, and rerun a project suite only if the project code changed or evidence requires it. Record the exact snapshot for any new result. A report change must not imply a newer hardware/field test date.

## Phase 7: export at the end

The repository's contents and lists are manually materialized by Python. Word's Update Fields alone does not finalize their page numbers.

After content and layout pass review:

1. Build the corrected V9 DOCX, close any stale open copy, and render/export that exact file in Word to a temporary QA PDF.
2. Run the builder's `finalize` command with that DOCX and QA PDF to write measured contents/list page numbers.
3. Export the finalized DOCX again in the same Word environment.
4. Verify all contents/list entries against the new PDF, including chapter/appendix/reference titles. Repeat finalization/export only if numbering changed, until stable.
5. Inspect every final PDF page at readable resolution for clipped text, splits, blank pages, tiny captions, screenshot attribution and references. Confirm extractable/searchable text and intact citations.
6. Confirm final word count, file identity and absence of draft-only text. Save final DOCX/PDF hashes and the verification result in `SUBMISSION_READINESS.md`.

Commands should be run with the environment required by the document skill; example script arguments from the repository are:

```text
docs/build_report_v8.py build docs/SiteSafe_FYP_Report_V7.docx docs/SiteSafe_FYP_Report_V9.docx
docs/build_report_v8.py finalize docs/SiteSafe_FYP_Report_V9.docx <current-Word-QA-export.pdf> docs/SiteSafe_FYP_Report_V9.docx
```

If Word automation fails, use the available Word UI/manual export route and verify the file. LibreOffice renders help diagnose layout but must not be presented as proof of Word pagination. Do not overwrite the old V8 PDF and call the version issue solved without verifying the new output.

## Phase 8: institutional scan and final package

The corrected export is ready for an initial scan only when content/format gates pass and remaining official fields are appropriate to that submission stage. Submit through the department's authorized workflow with its prescribed exclusions/settings. Do not upload unpublished work to arbitrary checking sites.

Inspect actual matches: mandatory template language, references and technical phrases versus unattributed copying/close paraphrase. Correct attribution and genuinely rewrite synthesis where required, preserving technical meaning and citations. Recount, rebuild, finalize and re-export after substantive revisions. The SOP's actual similarity threshold is at most 18%; do not estimate or fabricate a result. Preserve the issued report and final document identity. Add issued certificates/report pages at the required stage and recheck front matter/pagination if insertion changes it.

## Definition of ready

**Ready for initial similarity check:** authoritative current candidate; factual discrepancies closed; no unsupported success claims; citations verified or unresolved ones removed/replaced; visual provenance addressed; required substance retained; word count and format meet the selected interpretation; no unfinished team-authored placeholders; final export and pagination verified. Any unconfirmed institutional interpretation is recorded as a residual dependency, not silently marked passed.

**Ready for final submission:** all initial-scan conditions plus the actual acceptable institutional similarity result, required supervisor signatures/completion certificate, prescribed originality pages and required accompanying materials. Do not confuse this with field-deployment readiness.

Final handoff should contain: V9 DOCX and final PDF, a short readiness record with unresolved items if any, a closed issue register, final count, citation/figure provenance records, and evidence logs. The user's next decision should be based on this concrete package, not a claim that the report “looks ready.”
