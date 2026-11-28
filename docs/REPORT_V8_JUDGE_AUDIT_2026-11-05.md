# Report v8 submission audit

Audit date: 5 November 2026, Pakistan time. Intended submission: 6 November 2026.

**Verdict: a substantial FYP prototype and a credible report draft, but not a clean submission as it stands.** The latest Word report is close enough for a focused correction pass before an initial similarity check. The saved PDF is obsolete. Neither this audit nor passing software tests can establish a Turnitin percentage.

My provisional judgement is **27–31 out of the SOP's 40 report marks**, conditional on the committee's interpretation of formatting, the completeness of submission paperwork, and acceptance of the recorded experiments. This is an independent estimate, not a university grade or a measured readiness percentage. The major deductions are inconsistent claims, excessive length under the literal word-count rule, an overstated literature gap, and incomplete acceptance evidence. The system's breadth and the candour of Chapters 5–6 are its main strengths.

## Scope and limits of this audit

I extracted and reviewed the complete text of the current V8 DOCX, checked the saved PDF's metadata/content, read the supplied general guidelines and relevant SOP rules and rubric, inspected implementation across the camera pipeline, backend, portal, mobile, report service and firmware, checked stored measurement/model artifacts, and ran the automated suites and quality checks below. I checked citation numbering and selected external sources. I did not upload the report to any plagiarism service.

A temporary LibreOffice render of the current DOCX produced 92 pages. I inspected an overview of all pages and enlarged representative dense/screenshot pages. This is a layout screening, not a full-resolution certification of every page. Microsoft Word export failed in this environment with an AppleScript compilation error; therefore the exact final Word pagination and all contents/list page numbers remain unverified. The repository says its previous Word render had 93 pages. The source report and project implementation were not edited by this audit.

This was not a fresh live portal/mobile end-to-end demonstration, a physical ESP32 test, an independent model re-evaluation, a penetration test, or exhaustive execution of every code path. Hardware bench observations and historical PostgreSQL/performance results are recorded project evidence, not experiments I repeated tonight.

## Submission rules that matter

Sources: `FYP-Report-General-Guidlines.pdf`, general instructions on PDF page 4; `Revised_FYP_SOP.pdf`, sections 3.6, 3.8, 3.9 and FYP-II report assessment distribution. Both are in `/Users/hamza/Downloads/fyp guide/`.

| Requirement | Finding | Assessment |
|---|---|---|
| Similarity no more than 18% | SOP 3.6 states this explicitly and allows a maximum of two chances to reduce an excessive index | Cannot assess without the institution's actual scan |
| At least 80% completion for final presentation | SOP requires a supervisor-countersigned completion certificate | Number of implemented features or passing tests cannot certify this threshold |
| Supervisor-countersigned report and meeting log | Required by SOP; meeting-log absence has a serious presentation penalty | Not verified from the report or code |
| 8,500–10,500 words | Guidelines exclude initial pages, contents/lists, chapter title pages and references; they do not explicitly exclude table text or appendices | Material compliance risk; see count below |
| A4, top/bottom/right 1 inch, left 1.25 inches | All 11 DOCX sections match | Pass structurally |
| Body TNR 12, justified; SOP 1.5 spacing | Normal body style and inspected long paragraphs match, apart from some front-matter direct-format differences | Generally good |
| First/second/third-level headings 16/14/12 | Actual numbered first-level headings such as 1.1 use Heading 2 at 14 pt; 3.3.1 uses Heading 3 at 12 pt | First two numbered levels are smaller than specified |
| Separate chapter/appendix title pages | Present, with first-page numbering suppressed | General guidelines followed; SOP conflicts |
| Separate references title page | General guidelines apply separator instructions to references too; current references begin directly with entries | Gap against general guidelines |
| Captions | Arial Narrow 10 in current report | Matches general guidelines; SOP says TNR 10 |
| Refer to tables/figures before appearance | Many are introduced correctly; Table 2.1 and Table 4.7 lack a clear preceding numbered reference | Fix remaining cases |
| Abstract | Three substantive paragraphs, one rendered page, covers implementation, evaluation and limits | Strong, but update claims/counts consistently |
| Mandatory front matter | Certificate, declaration, plagiarism certificate and originality-report placeholders exist | Expected incomplete scan fields before first scan; final signatures/issued report still needed |
| Resource requirements | Table 3.9 still contains a task-division/person-months placeholder | Clear unfinished content |
| IEEE references, all cited | 33 numbered references, all 33 citation numbers present in the body | Structural pass; does not prove every cited claim is supported |
| Recent literature | Highest-reference rubric expects 50% from the last five years; many research sources are 2013–2020 | Highest-band criterion is not demonstrated; access dates do not make old research recent |

The documents genuinely conflict: general guidelines say no page number on chapter title pages, while SOP 3.8 says those pages should have numbers; caption fonts differ; front-matter numbering instructions differ, including inconsistencies within the SOP. The SOP's possible chapter organization also uses seven chapters, whereas the general guidelines and final-report rubric use six. **Do not undertake a last-minute seven-chapter rewrite on this basis.** Record the supervisor's preferred template and apply it consistently. Missing exact subsection names from a possible outline are less serious than missing the required substance.

### Word-count finding

An independent whitespace-token count of the DOCX XML gives:

| Content | Approximate words |
|---|---:|
| Chapters 1–6, including tables, headings and captions | 14,739 |
| Of that, chapter tables | 3,454 |
| Chapters' paragraph text, including headings/captions | 11,285 |
| Chapter prose after excluding styled headings, captions and chapter titles | 9,767 |
| Appendices, including tables | 3,118 |

Different tokenizers, Word counting and embedded text will produce different totals. The important result is robust: **the report only fits when substantial categories beyond the guideline's express exclusions are omitted**. The project notes' approximately 10,495 count is a prose-only convention, not proof of compliance. Chapters alone are roughly 4,200 words over the upper limit if table text counts, before considering appendices. Merely relocating tables into appendices does not solve this if appendices also count. Obtain a documented local interpretation or shorten the counted material. Confirm the final count in Word on the department's agreed scope.

## Fixes before the first similarity submission

### 1. Use the current document, not the saved PDF

`docs/SiteSafe_FYP_Report_V8.pdf` is a 95-page export created on **27 October 2026**. It predates the current reference corrections, charts and November hardware/gas-monitor changes. The current DOCX contains 525-test and 4 November bench-test statements absent from that earlier revision. Finalize the DOCX, update contents/list fields, export from Word, then verify the exported text and page references. Do not submit the obsolete PDF merely because it is named V8.

### 2. Reconcile proposed features with delivered behavior

| Location | Problem | Required correction |
|---|---|---|
| Objective 10; §3.3.6 | Suppression of permitted fire and a 50%-growth-over-30-frames escalation are described; §1.4 and §4.3.5 instead say alerts are retained and severity lowered | Use implemented policy throughout, or explicitly label the abandoned proposal. No implemented growth escalation was found in the inspected fire path |
| §3.3.6 versus code | Says suppressed or LOW; actual `backend/alerts/fire_policy.py` makes permitted FIRE MEDIUM and SMOKE LOW | State those exact severities and that FIRE is not suppressed |
| Objective 5; §§3.6.2–3.7; Table 3.2 | Mobile activity summaries, rule editing, role routing, shifts, registration and zone editing are described as available | §4.6.2 explicitly says several were not built and others stay on the web. Label these proposed/deferred and revise outcomes accordingly |
| §6.2 | Says all objectives have working software and remaining gaps are evaluation rather than missing features | Qualify: mobile administration is actually deferred and GPS hardware is absent |
| §§3.4.1, 3.10 | QR operation at 5–10 m and failure beyond about 10 m read like established limits | Remove numerical range assertions until measured, or clearly identify them as unvalidated design assumptions |
| §3.4.1 | Says QR runs each frame and badges survive site dust/water/impact | Implementation samples QR every third frame; environmental durability is not demonstrated |
| §3.3.3 | Names cranes, forklifts and bulldozers as detector classes | Actual COCO vehicle IDs are car, motorcycle, bus and truck. Specialized plant recognition is unverified |
| §3.6.1 | Reliable background/locked-device push is stated broadly | Code restricts registration to physical Android builds; device delivery remains unverified; iOS relies on live sockets |
| §5.7 | Says none of the end-to-end exercises used an assembled vest | Table IV.2 includes the 4 November board bench exercises. Distinguish those from earlier simulator runs |
| Table IV.2, 27 Oct mobile row | Says an area was switched off “on the phone,” while boundary says web build at phone size | Say mobile-sized web build unless a physical phone was actually used |
| Table 4.7/Table IV.1/Table 5.1 | Mobile counts vary between 25 and 28; current suite runs 32 | Either retain explicitly dated historical figures or update all current totals with dated evidence; do not mix versions |
| §4.4 and FR-31 | Max-count aggregation is described as ensuring nobody is double-counted | It is an overlap heuristic, not cross-camera identity deduplication; it can undercount distinct people in partially overlapping views |
| §5.6 | Says every throughput run is kept, but Table 5.4 omits the saved 27 Oct 09:30 CPU run | Label the table representative or include all runs. The claimed GPU stage median also needs alignment to the selected raw run |

The camera-first architecture, QR identification, outbox, backend APIs, role checks, portal routes, mobile screens, report generator and ESP32 logic do exist. These are stale or overbroad descriptions of a real project, not evidence that the entire system is imaginary.

### 3. Repair Chapter 2's argument

The claim that no commercial or academic system combines the listed capabilities is too broad for this small comparison. Claims that industrial wearables have “zero applicability” outside one task, that most research never deploys, and that mobile safety tools are just digital clipboards need evidence or narrower language.

There is a concrete counterexample to §2.7's blanket assertion that the compared apps do not integrate sensors: [Mitti by SafetyCulture's official sensor documentation](https://help.mitti.com/000086) describes automatic sensor readings, gateway integration and threshold alerts. Re-check Table 2.1, including SafetyCulture's dashboard and sensor columns, against named versions/products rather than treating a whole platform as a checklist app.

Prefer: “Among the systems reviewed in Table 2.1, we did not identify one demonstrating our selected combination of capabilities in the evaluated configuration. Site-Safe's contribution is the integration and evaluation of these functions in a single prototype.” This establishes a defensible project contribution without claiming global novelty.

The ILO numbers match the cited [2015 ILO source](https://www.ilo.org/resource/construction-hazardous-work), but introduce them as a dated estimate, not a fresh 2026 statistic. The CCTV percentages are discussed in [Stainer et al.](https://public-pages-files-2025.frontiersin.org/journals/human-neuroscience/articles/10.3389/fnhum.2013.00615/pdf), which attributes the monitor-count experiment to earlier research: “as reviewed by Stainer et al.” is more precise. The [Pictor authors' repository](https://github.com/ciber-lab/pictor-ppe) supports the 72.3% result. The [University of Birmingham publication record](https://research.birmingham.ac.uk/en/publications/developing-an-iot-enabled-smart-helmet-for-worker-safety-technica/) confirms the smart-helmet paper's authors, year and DOI. These are selective checks, not certification of all 33 references.

### 4. Finish administrative and formatting details

Change the cover's April 2026 submission date to the correct approved submission month/year. Confirm the Lahore campus and faculty name rather than copying Rawalpindi from a generic template. Fill the actual member task allocation and person-months in Table 3.9. Correct heading sizes. Review table continuations, small figure labels, reference wrapping and almost-empty end pages in the final Word export. A references separator is missing against the general template. The current abstract is readable; do not pad it.

Originality-report percentages and processed IDs must remain pending until issued. Their absence before the first scan is not evidence of plagiarism and need not block that initial scan. Complete supervisor approval/signatures according to the department's submission stage; never manufacture scan results or signatures.

## Plagiarism-check readiness

**Actual similarity: unknown. Readiness for an initial institutional scan: conditional, after the fixes above.** A low similarity index would not repair inaccurate claims, and a matching passage is not automatically misconduct if it is a properly handled quotation, reference, formula or mandatory declaration. The institution must interpret the match report.

Positive evidence: the report contains project-specific endpoints, measurements, model versions, failure cases, per-class results and implementation limitations. All 33 numbered references are used. I found no tracked insertions/deletions or hidden-text runs in the main DOCX XML. Limited exact-phrase web spot checks did not establish a copied passage, but those checks cover only a few phrases and cannot search Turnitin's private student-paper corpus.

The higher-risk material is generic background/literature prose and unsupported comparisons. Some factual sentences are close to their source's phrasing even where cited; compare the original sources, write a genuine synthesis and retain citations. Citation alone does not justify copying distinctive wording without quotation. The declaration/certificate boilerplate, bibliography and standard technical phrases may also produce legitimate matches. Do not alter mandatory declarations merely to chase a lower percentage.

Figures 4.3–4.4 show your application but include third-party test imagery inside camera views. The enlarged mobile figure contains source-like article text inside the test frame. Record the underlying clip/image provenance and permission/licence, and distinguish original application screenshots from third-party scene content. Cite any adapted diagrams or borrowed graphics. Dataset references should identify the actual version used; generic product homepages are weaker support for precise feature claims than dated feature documentation.

Do not treat an AI-writing score as a plagiarism score. This audit cannot infer an AI-detection percentage or authorship from style. Keep drafts, commits, experiment records and source notes, and follow any departmental disclosure requirement. Original technical explanation grounded in your own work is the appropriate remedy; synonym substitution, invisible characters and screenshotting text are not.

Submit through the authorized institutional workflow, use its prescribed scan settings, inspect the actual matched passages, correct unattributed borrowing, then submit the corrected version. Because the SOP limits chances, avoid spending an official attempt on an obsolete export or a draft with obvious unfinished material. No Turnitin clearance is being claimed here.

## Actual-project verification

Fresh checks on 5 November 2026:

| Suite/check | Result | Boundary |
|---|---:|---|
| Django backend | 270 passed | In-memory SQLite; PostgreSQL was not rerun in this audit |
| Camera pipeline | 153 passed | Logic/configuration tests; not an independent full detection benchmark |
| Fire dataset tools | 7 passed | Preparation tests |
| Report service | 25 passed | Local HTTP test fixtures and render tests |
| Mobile | 32 passed | Jest; not a physical Android/iOS run |
| Simulator | 12 passed | Payload/simulator behavior |
| Measurement tools | 21 passed | Statistics, evaluation and local test servers |
| Firmware | 9 C++ test functions passed | Host-compiled hardware-independent logic, not an ESP32 flash or radio/sensor test |
| Web frontend | Lint and production build passed | No frontend unit suite; bundle-size warning remains |
| Mobile quality | Lint and TypeScript passed | Static checks |

Total: **529 passing tests/check groups**, counting the nine firmware functions as the report does. The report's 525 is a dated 4 November claim; tonight's mobile suite has four more tests. Initial local-port sandbox failures in the report/tools suites were environmental and passed when rerun with local-port access. Logs are saved in `docs/evidence/audit_2026-11-05/`.

Raw PPE metrics support mAP@0.5 0.562147 and mAP@0.5:0.95 0.344706; fire metrics support 0.787128 on 4,294 test images. Raw latency/recovery/FPS/soak artifacts exist, supporting the report's account of measured software behavior. Their existence does not make single-host synthetic measurements real-site validation. The PPE early-stop/best-epoch claim still needs the actual Colab training log: the exported manifest records the training budget but does not establish every claimed completed epoch.

Strong implementation qualities include separation of model-independent decision logic, device-scoped authentication, an event outbox, recorded duplicate-handling behavior, role-controlled live views, tested attendance/report calculations, and explicit handling of simulated data. These justify presenting a substantive integrated prototype.

Outstanding limitations include weak missing-PPE classes, non-independent PPE split, unmeasured event precision/recall, QR operating distance, fall and welding hard-negative video evaluation, physical native-app/push verification, multi-device/network measurements, GPS hardware, field range/battery tests and calibrated gas measurements. The firmware's current source also allows configured fixed coordinates when no GPS fix exists: any demonstration using that fallback must be labelled configured location, not measured GPS. The MQ-2 displayed ppm is an uncalibrated LPG-equivalent estimate; bench readings and trigger behavior are not concentration-accuracy validation. The report appropriately calls the sensor uncalibrated, and that qualification should accompany all numeric readings.

Do not summarize these gaps as “everything is done, only aggressive testing remains.” Most system components exist, but some planned functionality is deferred, and some acceptance criteria remain unmet. Equally, it would be inaccurate to say there has been no testing: there is considerable automated and recorded integration evidence.

## Order of work for tomorrow

1. Freeze the authoritative DOCX and correct the stale/contradictory claims, especially fire, mobile scope, QR range and §5.7.
2. Resolve the word-count convention with the supervisor; shorten the counted report if tables/appendices are included. This is the largest formatting risk.
3. Correct cover details and fill the human-effort row. Confirm the required approval paperwork for the initial scan.
4. Narrow Chapter 2's novelty claim, repair the SafetyCulture comparison, and add sources where factual claims currently lack support. Check third-party figure/clip attribution.
5. Keep limitations visible. If updating test counts, use the attached dated logs and revise every affected occurrence consistently.
6. Update Word fields and export a new PDF. Verify the title, 4 November bench rows, current references/charts, contents/list page numbers, headings and table layout in that exact file.
7. Run the authorized similarity check and respond to its actual matches. Attach the issued report at the appropriate final-submission stage.

Do not spend tonight attempting a complete retraining or inventing field validation. The strongest submission is a concise, internally consistent account of the prototype you built and the evidence you actually have.
