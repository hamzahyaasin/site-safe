# Prompts for correcting the Site-Safe report

Use these with the project workspace available. The master prompt executes the whole correction workflow; the numbered prompts are checkpoints if you prefer to supervise one phase at a time. Do not run both approaches simultaneously. No sub-agents or parallel writers are required.

All relative paths below are rooted at /Users/hamza/code/site-safe. This task created a plan only; these prompts authorize future editing when you send them.

## Master prompt

~~~text
Execute /Users/hamza/code/site-safe/docs/REPORT_CORRECTION_PLAN_2026-11-05.md, using docs/REPORT_V8_JUDGE_AUDIT_2026-11-05.md as a checklist of findings to verify and resolve.

Produce a truthful, concise, guideline-compliant Site-Safe FYP report ready for an initial institutional similarity check. Do not claim Turnitin clearance or invent a score. Preserve the six-chapter structure and original approved objectives; report partial delivery honestly. Do not modify application, firmware or model behavior to make report claims true.

Read applicable repository instructions and document/PDF skills. Preserve existing user changes, V7 and V8. Make corrections in the content/builder/figure sources so they survive regeneration; produce docs/SiteSafe_FYP_Report_V9.docx. The builder takes V7 as input, not V8/V9. Chapters 1–3 contain inherited text: verify the generated document, not just the source edits. Use symbolic citation keys and existing reference numbering.

Work sequentially: baseline/decisions; evidence ledger; factual corrections; reference verification/literature synthesis; word-budget edit; formatting/front matter; judge review; final export/pagination. Maintain docs/report_review/ISSUES.md, DECISIONS.md, CLAIMS_AND_EVIDENCE.md, NUMBERS.md, REFERENCES_AND_PROVENANCE.md, WORD_COUNT.md and SUBMISSION_READINESS.md. Keep review notes outside the submitted report.

Ask once for genuinely missing human inputs such as task allocation/person-months, approved count/template interpretation or unavailable bench/training evidence. Continue independent work while waiting. Do not infer signatures, official approval, effort or physical results from silence. Use the plan's explicit conservative defaults where appropriate and mark residual assumptions.

Include tables, captions and appendices in the conservative count unless documented department instructions exclude them. Target about 10,000 counted words within 8,500–10,500 while retaining required substance. Do not hide text, rasterize prose or move words to counted appendices to evade the limit.

Resolve every F01–F18 item, all audited formatting/administrative issues, citation support, competitor claims, recent-literature coverage and screenshot/figure provenance. Preserve weak model results, split leakage, failed runs and device limitations. Distinguish implementation, logic tests, mobile-web integration, physical bench evidence and field validation.

Verify external claims using primary-source browsing. Do not fabricate citations or imply full-text review of inaccessible sources. Preserve dates of historical experiments. Qualify the fresh 529-test/check-group total precisely; do not claim new PostgreSQL or ESP32 hardware testing.

Keep submission PDF export until content and formatting are settled; temporary QA renders are fine. Finally export the exact candidate in Word, run the custom finalize pass to write measured contents/list page numbers, export again, verify every entry against the final PDF and inspect every page. Word Update Fields alone is insufficient. Do not present LibreOffice-only checks as Word pagination verification.

Deliver the corrected DOCX/PDF if export succeeds, plus a concise readiness record, count scope, significant corrections and unresolved dependencies. Finish all independent work even if human information or the external scan is pending, but do not declare full readiness prematurely. Do not upload, email or submit the report externally without separate explicit instruction.
~~~

## Prompt 0 — Baseline and correction checklist

~~~text
In /Users/hamza/code/site-safe, execute Phase 0 of docs/REPORT_CORRECTION_PLAN_2026-11-05.md. Preparation only: no prose edits or PDF export.

Read the audit, actual V8 DOCX, FYP guidelines/SOP and builder chain. Inspect existing changes. Preserve V7/V8 and record hashes of the report, content, builders and figures. Identify inherited versus generated paragraphs and how contents page numbers are finalized.

Create docs/report_review/ISSUES.md and DECISIONS.md. Give each problem a stable ID, severity, affected sections/assets, proposed fix, evidence requirement and pass condition. Include F01–F18, length, headings, references separator, caption/table introductions, cover, task allocation, reference support/recency and third-party imagery. Verify audit findings rather than treating them as infallible.

Record conflicting university rules without claiming an assumption is approved. Use the plan's working defaults. Bundle missing human inputs into one concise request, prioritizing counting/template instructions and member tasks/person-months. Do not ask for facts already supported by the workspace.

Return the issue register, decisions and exact source-to-output workflow. No application changes.
~~~

## Prompt 1 — Verify claims and measurements

~~~text
Execute Phase 1 of /Users/hamza/code/site-safe/docs/REPORT_CORRECTION_PLAN_2026-11-05.md. Work from actual V8 text, implementation and raw evidence rather than old planning notes.

Create docs/report_review/CLAIMS_AND_EVIDENCE.md and NUMBERS.md. Cover every objective, FR-01–FR-34, NFR-01–NFR-07, major subsystem and quantitative claim. Record all paragraph/table/figure occurrences, evidence path/date/environment, evidence type, acceptance status, limitations and exact defensible wording.

Verify fire policy/growth escalation; mobile delivered/deferred features; Android/iOS push; QR cadence/range; actual vehicle classes; GPS/fixed-coordinate/camera-zone distinctions; combined bench-board versus separate field-device design; gas estimates; occupancy aggregation; notification and retention execution assumptions.

Reconcile tests, model metrics, leakage, training history, latency, recovery, FPS stage medians, included/omitted runs and soak results. Distinguish 5 November SQLite/host-test results from historical PostgreSQL/physical bench evidence. Do not rerun the full project unnecessarily or equate unit tests with field validation.

No report prose edits yet. Return verified wording and claims to remove or qualify for lack of evidence.
~~~

## Prompt 2 — Correct facts across text and diagrams

~~~text
Execute Phase 2 of /Users/hamza/code/site-safe/docs/REPORT_CORRECTION_PLAN_2026-11-05.md using the verified evidence ledger.

Make durable edits in docs/report_v8_content.py, minimal builder helpers and figure sources. Preserve V7/V8 and application behavior. Keep six chapters and approved objectives; distinguish partial delivery instead of rewriting history to make every objective complete.

Resolve F01–F18 across abstract, objectives, scope, architecture, implementation, requirements, tests, diagrams, screenshot descriptions, appendices and conclusions. Distinguish delivered, proposed, deferred, logic-tested, mobile-web integrated and bench-tested. Do not imply physical push, fitted GPS, measured QR range, calibrated gas concentration or field accuracy without evidence.

Correct fire policy, mobile omissions, QR cadence, vehicle classes, the §5.7 vest contradiction, web-build “phone” wording, counts/dates, overlap guarantees and FPS/epoch assertions. Describe leakage as potentially optimistic evaluation, not a proven mathematical upper bound. Preserve precise measured successes.

Inspect inherited Chapter 1–3 paragraphs and ensure each replacement matches exactly once. Build V9 from V7; extract generated text and confirm every correction reached it. Check diagrams and captions. Close register items only with locations/evidence.

Do not export the submission PDF. Return changed files and unresolved evidence/build issues.
~~~

## Prompt 3 — References, literature and originality

~~~text
Execute Phase 3 of /Users/hamza/code/site-safe/docs/REPORT_CORRECTION_PLAN_2026-11-05.md.

Review every external factual claim and bibliography entry, especially Chapters 1–2. Create docs/report_review/REFERENCES_AND_PROVENANCE.md with claim-to-source mapping, metadata, publication/version dates, direct URLs, verification status and every figure/screenshot asset's origin.

Use primary publications, author repositories and official product documentation. Inaccessible full text or a snippet is not full verification. Check all author/title/year/venue/pages/DOI/version/access-date details. Write a concise critical synthesis: what each study/system did, its evaluation context, relevant limitation and the resulting bounded integration gap.

Correct SafetyCulture sensor/dashboard claims and recheck every Table 2.1 cell. Distinguish “not documented in the reviewed source” from “absent.” Remove global novelty/dismissive claims. Date ILO/LFS figures; clarify secondary attribution of CCTV findings. Do not compare metrics across datasets as a controlled superiority test.

Calculate the recent-literature proportion with a stated denominator and five-year window. Improve relevant recent primary research coverage without padding references or calling access dates publication dates. Retain necessary foundational citations.

Write original synthesis with attribution; mark quotations properly. Audit third-party imagery inside Figures 4.3–4.4, map attribution and adapted diagrams. Replace unverifiable content only with legitimate assets and accurate experiment labels.

Implement source edits using [@key] citations, rebuild and verify ordered numbering, source usage and claim support. Do not predict similarity or perform detector-evasion rewriting. No final PDF export.
~~~

## Prompt 4 — Word-budget edit

~~~text
Execute Phase 4 of /Users/hamza/code/site-safe/docs/REPORT_CORRECTION_PLAN_2026-11-05.md after factual/reference corrections.

Read DECISIONS.md. Without a documented exception, count tables, headings, captions and retained appendices, excluding only expressly excluded categories. Produce reproducible counts in docs/report_review/WORD_COUNT.md. Avoid merged-cell double counting; document text-box/figure-label handling and cross-check the selected scope in Word.

Target about 10,000 counted words within 8,500–10,500. Use chapter budgets flexibly. Cut repeated architecture, generic opening prose, redundant features and exhaustive optional listings. Preserve required requirements/criteria, use cases, feasibility, human effort, architecture views, model provenance, central results, failed runs, traceability and validity limits.

Keep the report self-contained for core evidence. Supporting repository material can carry optional detail, not replace mandatory substance. Moving text into counted appendices does not reduce the total. Never shrink fonts, hide text or screenshot prose to evade the cap.

Edit generation sources, rebuild V9 and verify actual count and retained substance. Return before/after counts, principal cuts and a coverage checklist. No final PDF export.
~~~

## Prompt 5 — Formatting and front matter

~~~text
Execute Phase 5 of /Users/hamza/code/site-safe/docs/REPORT_CORRECTION_PLAN_2026-11-05.md using the decisions register.

Apply heading size by logical level: numbered first-level 16 pt, second-level 14 pt, third-level 12 pt, bold; chapter separator number/title 18/22 pt. Check A4/margins across every section, TNR 12 justified body, 1.5 spacing, selected 10-pt caption style and separator numbering. Inherited Word style names do not reliably indicate logical level.

Fix pre-introductions for all tables/figures, numbering, cross-references, repeated headers, cell widths, split rows, figure legibility and the references separator. Preserve mandatory front-matter order. Fill only confirmed cover/member/effort information. Never invent signatures, scan scores or approval; track unresolved human inputs separately from legitimate pending official scan fields.

Use document skills and minimal durable builder changes. Build V9 from V7 and validate text, symbols, citations, diagrams and styles. Confirm a second build preserves content/structure. Temporary QA renders are allowed; do not produce the submission PDF yet.

Return candidate DOCX, compliance checklist and unresolved dependencies.
~~~

## Prompt 6 — Final judge review before export

~~~text
Act as a strict independent examiner of corrected Site-Safe V9 in /Users/hamza/code/site-safe. Execute Phase 6 of docs/REPORT_CORRECTION_PLAN_2026-11-05.md. Read-only: judge the actual generated DOCX, not the change summary.

Review guidelines/SOP, decisions, issue register, evidence ledgers and candidate. Check F01–F18, word count, required substance, objective outcomes, acceptance statuses, literature comparisons, references/assets, figure/table introductions, styles and placeholders.

Search for stale counts/dates, suppression/growth claims, QR range, phone/web ambiguity, GPS/fixed locations, unsupported guarantees and hidden/tracked text. Interpret context. Confirm inherited Chapters 1–3 agree with Chapters 4–6. Verify chart-to-data and source-to-output consistency.

Return findings by severity with exact locations and corrections. Distinguish defects, evidence gaps and institutional conflicts. Give a pass/fail decision for “ready to finalize/export,” not Turnitin clearance. Do not invent a similarity score or edit during this review.
~~~

## Prompt 7 — Apply review fixes and export last

~~~text
In /Users/hamza/code/site-safe, fix confirmed review defects in generation sources, rebuild V9 and rerun affected checks. Then execute Phase 7 of docs/REPORT_CORRECTION_PLAN_2026-11-05.md.

Freeze content/layout. Close stale document copies and export the exact V9 DOCX in Word to a temporary QA PDF. Run docs/build_report_v8.py finalize with that DOCX/PDF to write measured contents/list page numbers. Export again and verify every contents, figure-list and table-list entry against the new PDF. Repeat only if page mapping changes.

Word Update Fields alone is insufficient. If Word automation fails, use an available Word UI/manual route. Do not claim Word pagination was checked using only LibreOffice.

Inspect every final PDF page at readable resolution: clipping, tables, screenshots, labels, references, blank pages, headings, extractable text and front matter. Confirm counted-word scope and matching content.

Deliver docs/SiteSafe_FYP_Report_V9.docx and docs/SiteSafe_FYP_Report_V9.pdf, preserving V8. Record hashes, date, page count, count convention and verification in docs/report_review/SUBMISSION_READINESS.md. Separate readiness for initial scan from approved final submission. List unresolved human/department dependencies honestly. Do not submit externally.
~~~

## Prompt 8 — Respond to the institutional similarity report

Use only after receiving the real report.

~~~text
Review the institutional similarity report and matching submitted Site-Safe document I provide. Identify the scanned version, index and settings if shown. Compare to the supplied SOP. Do not infer scores from writing style or confuse AI-writing detection with similarity.

Review individual matches: mandatory templates, references and technical wording versus unattributed borrowing, close paraphrase and improper quotation. Do not manipulate settings or remove attribution to chase a score.

Implement legitimate source-level revisions: original synthesis, proper quotations/citations and preserved technical meaning. Never invent sources or alter results. Keep a match-to-remedy log. State what cannot be assessed if match text/source material is unavailable.

After revisions, recheck claims/citations/count/format; rebuild, finalize pagination and export using the established pipeline. Mark changed text as awaiting a new institutional check where appropriate; an earlier scan does not automatically certify a revised document.

Insert only authentic issued certificates/reports at the required stage and recheck pagination. Do not send or submit externally without explicit instruction.
~~~

## Team information worksheet

Provide these facts together when available; the editor must not invent them.

~~~text
Department word-count instruction:
Caption/separator-page format preference:
Exact campus/faculty/degree/supervisor/submission date:
Member 1 — actual tasks and approximate effort:
Member 2 — actual tasks and approximate effort:
Member 3 — actual tasks and approximate effort:
Person-month definition/working-time basis:
Physical Android build/push evidence and dates:
ESP32/SOS/gas bench evidence and limitations:
GPS fitted/tested, or configured position only:
Original PPE completed/best-epoch log:
Sources/licences for screenshot test imagery:
Submission stage — initial scan or final approved report:
~~~
