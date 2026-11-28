"""Create V9 from the user's current V8 without modifying V8 or its builders."""
from pathlib import Path
from hashlib import sha256
import json
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
ROOT=Path(__file__).resolve().parent
SOURCE=ROOT/'SiteSafe_FYP_Report_V8.docx'
OUTPUT=ROOT/'SiteSafe_FYP_Report_V9.docx'
REVIEW=ROOT/'report_review'
changes=[]
doc=Document(SOURCE)
before=sha256(SOURCE.read_bytes()).hexdigest()

def settext(p,text):
    # Preserve paragraph properties, first-run font and section breaks.
    runs=p.runs
    if runs:
        runs[0].text=text
        for r in runs[1:]: r.text=''
    else: p.add_run(text)

def para(prefix,text,topic,phase=1):
    found=[p for p in doc.paragraphs if p.text.startswith(prefix)]
    assert len(found)==1,(prefix,len(found))
    p=found[0]; changes.append(dict(phase=phase,topic=topic,before=p.text,after=text)); settext(p,text)

def replace(old,new,topic,phase=2):
    found=[]
    for p in list(doc.paragraphs)+[p for t in doc.tables for r in t.rows for c in r.cells for p in c.paragraphs]:
        if old in p.text:
            prior=p.text; settext(p,prior.replace(old,new)); found.append(prior)
            changes.append(dict(phase=phase,topic=topic,before=prior,after=p.text))
    assert found,old

def table(first):
    out=[t for t in doc.tables if t.cell(0,0).text==first]
    assert len(out)==1,(first,len(out));return out[0]

def cell(t,r,c,text,topic):
    x=t.cell(r,c);old=x.text
    settext(x.paragraphs[0],text)
    for p in x.paragraphs[1:]:settext(p,'')
    changes.append(dict(phase=2,topic=topic,before=old,after=text))

para('A key challenge on construction sites', 'Hot-work permits provide operational context for fire and smoke alerts; they do not establish whether a detected flame is safe. Safety officers issue a permit for a zone and time window. The backend assigns FIRE as CRITICAL and SMOKE as HIGH without an active permit, or FIRE as MEDIUM and SMOKE as LOW within one. Permitted detections remain stored, broadcast and linked to the permit. FIRE alerts cannot be disabled.', 'Fire policy: Section 3.3.6 versus 4.3.5')
para('A secondary heuristic tracks', 'The implemented camera stage confirms a fire or smoke detection after two seconds of persistence and re-arms after the scene clears. It does not estimate fire growth or override permit severity from bounding-box expansion. Officers review the evidence and permit context when responding; the proposed growth heuristic is not part of the evaluated pipeline.', 'Unimplemented 50-percent growth escalation')
para('Deploy a fire and smoke detection model', 'Deploy a fire and smoke detection model alongside the PPE pipeline, with zone-aware hot-work permits to contextualise scheduled flame work. The original suppression concept was refined to retain all confirmed fire alerts and adjust severity according to permit status (Sections 3.3.6 and 4.3.5).', 'Objective 10 reconciled with final design')
replace('Unlike the suppression proposed in Section 3.3.6, a permitted flame is still stored and broadcast, so a spreading welding fire is not hidden, and FIRE cannot be disabled.', 'As specified in Section 3.3.6, a permitted flame is still stored and broadcast, and FIRE cannot be disabled. Permit status alone does not distinguish a controlled flame from a spreading fire.', 'Fire cross-reference and unsupported growth inference')
para('A parallel detection class identifies', 'The proximity module uses a COCO-pretrained detector to identify people and the supported vehicle classes: car, motorcycle, bus and truck. It compares the image-space gap between each person and vehicle with a threshold normalised by person-box height. This is a visual proximity warning, not a calibrated distance measurement or a dedicated detector for cranes, forklifts and bulldozers (Section 4.3.7).', 'Vehicle classes: design versus detector')
replace('COCO has no forklift class, so plant is reported as a truck or car, and a worker in front of a distant vehicle is over-reported.', 'COCO has no forklift class, so correct recognition of construction plant is not established; a worker in front of a distant vehicle can also be over-reported.', 'Unsupported plant classification guarantee')
para('The primary method of identifying individual workers', 'Workers are identified through printed helmet QR badges containing a registered code. OpenCV’s QRCodeDetector [20] runs on the sampled person-detection frames, every third frame, and the badge is associated with its containing person box. Ambiguous associations remain unknown. Readability depends on badge size, distance, angle, lighting and camera resolution; no measured 5–10 metre range or weatherproofing claim is made. Section 4.2.1 describes the implemented association and tracking.', 'QR frequency, range and durability')
replace('so people standing close together are not misattributed.', 'reducing ambiguous associations; overlap tracking can still exchange identities when people cross.', 'QR identity guarantee versus tracking limitation')
replace('Reading range, angle and lighting have not yet been measured with printed badges, so the 5–10 metre range in Section 3.4.1 remains an assumption.', 'The test-video evidence demonstrates badge attribution, while physical range, angle and lighting limits require measurement with printed badges.', 'QR range cross-reference')
replace('QR code identification depends on camera distance and angle: at ranges beyond approximately 10 metres, or when helmets are tilted away from the camera, the QR may not be readable.', 'QR code identification depends on camera distance, angle, lighting and badge size; the prototype has no experimentally established maximum reading distance.', 'Unmeasured QR distance')
para('For areas outside camera coverage, a lightweight Smart Vest', 'The supplementary IoT design uses an ESP32 vest with an SOS button and provision for a NEO-6M GPS receiver, plus fixed ESP32 gas monitors using an MQ-2 sensor [21]. One ESP32 exercised the SOS and gas-monitor roles on the bench; the GPS receiver was not fitted during those tests. Separate vest and fixed-monitor boards represent the intended site arrangement. Figure 3.6 shows this design.', 'Hardware design versus bench assembly')
para('This design reflects the project’s camera-first', 'The vest supplements camera coverage through manual SOS and a telemetry interface that accepts location. The bench prototype demonstrates the SOS path over Wi-Fi. Coordinates supplied by simulation or a configured fallback are not GPS measurements; measured positioning requires the receiver. Camera-based worker location independently identifies the camera zone rather than an exact worker coordinate.', 'Location source and GPS readiness')
replace('both are built and bench-tested, without the GPS module (Section 4.2.2).', 'both roles were bench-tested on one ESP32, without the GPS module (Section 4.2.2).', 'Objective 8 hardware scope')
replace('A Smart Vest with GPS and SOS covers workers outside camera view, and fixed monitors watch zones for gas (Section 4.2.2).', 'The supplementary design provides GPS and SOS telemetry and fixed zone gas monitoring; one ESP32 demonstrated SOS and gas on the bench without a fitted GPS receiver (Section 4.2.2).', 'System overview GPS claim')
replace('worker avatars at their current GPS-derived positions', 'worker markers from the available vest coordinates or camera-zone attribution', 'Dashboard location source')
para('The app communicates with the same Django REST', 'The app uses the dashboard’s Django REST API, with JWT tokens stored in the native keychain or keystore. Foreground updates use WebSocket. Android includes FCM token registration and notification-tap routing, verified with mocked services; physical-device push delivery is a separate acceptance check. The implemented iOS path uses the live socket (Section 4.6.3).', 'Cross-platform push guarantee')
para('The mobile app provides four primary capabilities.', 'The mobile interface has five tabs: Alerts, Map, Cameras, Workers and Settings. Officers and Admins can inspect and resolve alerts, view worker presence and zone information, and monitor the site map and camera pictures. Admins can switch camera danger areas on or off. Settings includes notification preferences. Worker activity timelines and compliance reports are accessed through the web command centre.', 'Mobile feature list versus delivered screens')
para('For users with Admin role privileges, the mobile app exposes', 'Administrative tasks are divided between clients. The web dashboard provides alert rules, thresholds, hot-work permits, worker registration, zone editing and report generation. The mobile client provides monitoring, response and the camera-area toggle described above. Figure 3.8 retains the initial interface proposal: its Activity and Alert settings screens are design concepts, not screenshots of delivered mobile features. Section 4.6 describes the implemented screens.', 'Mobile administration and proposed wireframes')
para('The admin interface, accessible through both', 'The web administration interface handles site configuration, worker registration and QR badges, zone polygons, alert rules, permits and compliance reports. Mobile access supports the monitoring and response functions in Section 3.6, including Admin control of camera-area activation. Admin, Safety Officer and Viewer permissions are enforced by the API; client access does not imply that every web management screen also exists in the app.', 'Web versus mobile administration')
para('Beyond safety compliance, the vision pipeline', 'The workforce module records presence and idleness from camera sightings and vest telemetry. Identified sightings create attendance records; a prolonged absence closes the session at the last sighting. A tracked person whose image-space movement remains below a threshold for the configured timeout can raise an inactivity alert. Idleness is an observed condition, not proof of a break, distress or absence from work; Section 4.7 explains the implemented rules.', 'Activity versus inferred break behaviour')
para('All activity data is stored in PostgreSQL', 'Activity records contain worker, zone and timestamp information and support per-worker daily timelines and attendance summaries. The web Workers page and generated reports expose these records; the mobile client shows worker status rather than a dedicated activity-history screen. Figure 3.5 describes the activity data flow.', 'Activity display and heat-map claims')
para('All ten objectives have working software.', 'The prototype delivers an integrated camera-to-dashboard workflow with mobile monitoring, reports, and bench-tested SOS and gas telemetry. Table 6.1 compares each original objective with its implementation and evidence. Design changes include retaining permitted fire alerts and concentrating administrative functions on the web. GPS positioning, the originally proposed mobile administration screens and full field acceptance are not established by the reported demonstrations.', 'Conclusion incorrectly says only testing remains')
para('Table IV.2 records the end-to-end exercises', 'Table IV.2 records exercises across running services, using injected events, test videos, a webcam and, on 4 November, a physical ESP32 bench assembly with SOS and MQ-2 gas sensing. The bench evidence does not include GPS or a wearable field deployment. Mobile exercises used the web build at phone-sized viewports and do not establish delivery of push notifications to a physical phone.', 'Chapter 5 denies recorded physical bench tests')
para('Testing was organised around the requirements', 'Testing links each functional and non-functional requirement to code, tests and recorded evidence. Automated checks, integrated service exercises and physical observations are reported separately. The ESP32 SOS and gas paths have physical bench evidence, and some camera paths have webcam observations; neither establishes full site acceptance. The acceptance targets are the team’s proposals, and no supervisor acceptance is claimed.', 'No physical evidence versus bench and webcam records')
replace('an area switched off on the phone stopped at the camera within 15 s', 'an area switched off in the mobile web build stopped at the camera within 15 s', 'Phone claim versus browser viewport')
replace('so nobody is counted twice.', 'as a heuristic to reduce duplicate counting. Partially overlapping views can undercount distinct people; this does not establish the no-double-counting acceptance target of FR-31.', 'Head-count heuristic versus guarantee')
replace('the score is an upper bound', 'the score may be optimistic because of split leakage', 'Statistical upper-bound overclaim')
replace('the split leakage makes every figure an upper bound.', 'split leakage limits the independence of these estimates.', 'Statistical upper-bound overclaim')
para('These figures are an upper bound for two reasons.', 'These image-level scores do not establish field alert accuracy. The dataset audit found 573 source groups and 30 exact-duplicate groups represented across more than one split, compromising independence (Section 4.3.1). Image mAP also excludes event grouping, persistence and cooldown behaviour. Evaluation against FR-04 therefore requires an independent target-camera set scored per event and episode; the reported mAP is not a measurement of that acceptance criterion.', 'Image mAP versus event acceptance')
replace('Offline evaluation, upper bound (mAP@0.5 0.562); live webcam runs', 'Image evaluation on a non-independent split (mAP@0.5 0.562); live webcam runs', 'Outcome table statistical claim')
replace('Test images therefore have near-copies in training, which inflates the scores below.', 'Overlap between splits can make evaluation optimistic; its effect on the reported scores has not been quantified.', 'Unquantified leakage effect')
replace('its test score is inflated by a leaking dataset split', 'its test score may be optimistic because of split leakage', 'Conclusion statistical claim')
replace('the held-out score is inflated by the dataset split', 'the held-out score may be optimistic because of split leakage', 'Discussion statistical claim')
replace('The team\'s Colab record shows early stopping after 102 of 150 epochs, with the best weights at epoch 77.', 'The exported manifest specifies a 150-epoch budget with early-stopping patience of 25; it does not establish the claimed completed-epoch and best-epoch numbers.', 'Unsubstantiated PPE training epoch counts')
replace('Recorded run stopped after 102 epochs; best at epoch 77', 'Maximum budget; patience 25, as recorded in the manifest', 'Training table epoch provenance')
replace('calibrates in clean air and estimates LPG-equivalent ppm.', 'estimates a clean-air baseline and reports uncalibrated LPG-equivalent ppm.', 'Gas calibration terminology')
replace('A reading of 2,000 ppm or more, about a tenth of LPG\'s lower explosive limit, raises one critical GAS alert', 'An estimated reading of 2,000 ppm or more is the prototype trigger for one critical GAS alert', 'Gas threshold is not certified concentration')
replace('Snapshots are deleted after the retention period while their alerts are kept.', 'The retention command deletes expired snapshots while keeping alerts; periodic execution must be configured for automatic retention.', 'Retention command versus scheduled service')
replace('deleted after 30 days and can be switched off', 'eligible for deletion after 30 days by the retention command and can be switched off', 'Retention claim in feasibility table')
replace('and a daily command deletes them after a retention period (30 days by default) while keeping the alert.', 'and a retention command deletes expired images (30 days by default) while keeping the alert; deployment must schedule that command.', 'Retention scheduling')
replace('and every run is kept, including failures, so a result can be traced to the commit and machine that produced it.', 'and representative runs, including failures, are tabulated; the raw logs preserve additional runs and their machine and commit details.', 'Throughput table omits one raw run')
replace('On the GPU the PPE model takes a median of 44.8 ms per frame, and the person/vehicle, pose, QR and fire stages 15–18 ms on the frames they run.', 'Stage timings vary by run; the table reports total-frame timing and throughput, including the sampled auxiliary detectors.', 'Unsupported stage timing summary')
replace('The script that draws Figures 4.2 and 4.7 checks every name against the code, so the figures cannot drift from the implementation.', 'The diagram generator checks component names against the code when run; the figures represent that generation snapshot.', 'Diagram consistency guarantee')
# Keep historical evidence distinct from the reproducible audit rerun.
para('Table 5.1 lists the automated suites.', 'Table 5.1 lists the automated checks rerun on 5 November 2026: 529 passed, including 32 mobile tests. The backend rerun used SQLite; PostgreSQL results are retained as earlier evidence in Table IV.3. The nine firmware checks compile and exercise host-side logic rather than proving an ESP32 upload; the physical bench observations are listed separately in Table IV.2. Web lint and production build, and mobile lint and type checks, also passed.', 'Test totals, dates and environment',3)
replace('All 525 automated tests pass.', 'All 529 automated checks passed in the 5 November rerun.', 'Abstract test count',3)
replace('525 passing automated tests', '529 passing automated checks in the 5 November rerun', 'Conclusion test count',3)
replace('525 automated tests pass', '529 automated checks passed in the 5 November rerun', 'Feasibility test count',3)
if any('April, 2026' in p.text for p in doc.paragraphs):
    replace('April, 2026', 'November, 2026', 'Cover date',3)
para('Build a cross-platform mobile application (React Native)', 'Build a cross-platform React Native client for alerts and worker monitoring, with push notification support. Remote mobile administration was an original design objective; the delivered client concentrates on monitoring and response, while full configuration remains on the web (Sections 3.6 and 4.6).', 'Objective 5 versus delivered mobile scope')
replace('The Smart Vest (an ESP32 with an SOS button) and a fixed zone gas monitor (an ESP32 with an MQ-2 sensor) were bench-tested over Wi-Fi;', 'The Smart Vest SOS role and fixed zone gas-monitor role were bench-tested over Wi-Fi on one ESP32 with an SOS button and MQ-2 sensor;', 'Abstract one-board bench configuration')
para('However, they remain fundamentally manual:', 'Inspection and checklist workflows rely on human observations, whereas Site-Safe connects camera detections and sensor telemetry to a shared incident record. The comparison concerns this project’s implemented workflow, rather than a claim that commercial platforms have no automation or sensor integrations. Site-Safe’s mobile client supports live monitoring and response; administrative configuration remains primarily in the web dashboard.', 'Literature comparison contradicts mobile scope')
para('The table above makes the gap plain.', 'Table 2.1 compares the reviewed systems with the combination developed in this project: PPE detection, QR-based worker attribution, activity records, compliance documents, a web command centre and mobile monitoring. These selected sources motivate the integration; they do not establish that no commercial or research system offers a comparable combination.', 'Unsupported universal novelty claim')
replace('Automated unit and integration tests run on every change.', 'Automated unit and integration suites were run during development and the report audit; a configured CI workflow is distinct from a verified CI run.', 'CI configuration versus execution')
replace('and no measurement yet crosses a network to a second device.', 'and the performance measurements in Section 5.6 are single-host; the separate ESP32 bench demonstrations used Wi-Fi.', 'Single-host measurements versus hardware network test')
replace('The measurement scripts already exist, so each of these is a matter of running them on the demonstration setup.', 'Existing measurement tools support these checks, while physical-device builds, camera recordings and deployment configuration require their own setup and evidence.', 'Future evaluation is not only rerunning scripts')
# Tables: change only specific fields, preserving structure and formatting.
t=table('Feature')
for r in range(1,len(t.rows)):
    feature=t.cell(r,0).text
    if feature in ('Activity summary','Enable/disable alerts','Set thresholds','Notification routing','Shift scheduling'):
        cell(t,r,1,'—','Mobile feature matrix');cell(t,r,2,'—','Mobile feature matrix')
        desc={'Activity summary':'Web worker timeline and reports; no mobile activity screen','Enable/disable alerts':'Web alert rules; mobile supports camera-area activation only','Set thresholds':'Web alert configuration','Notification routing':'Web rule notification flags and user preferences; no mobile role-routing editor','Shift scheduling':'Initial design concept; no implemented mobile scheduling screen'}[feature]
        cell(t,r,3,desc,'Mobile feature matrix')
    if feature=='Push notifications':cell(t,r,3,'Android registration and tap routing; device delivery acceptance is separate','Mobile push scope')
t=table('Suite')
for r in range(1,len(t.rows)):
    name=t.cell(r,0).text
    if name=='Mobile app':cell(t,r,1,'32','Latest test count')
    if name=='Backend (Django)':cell(t,r,3,'Pass on SQLite (5 Nov); PostgreSQL checked in earlier runs','Database evidence scope')
    if name=='Vest and gas monitor firmware logic':cell(t,r,3,'Pass in host-compiled logic checks; bench evidence in Table IV.2','Firmware tests versus board execution')
    if name=='Total':cell(t,r,1,'529','Latest test total');cell(t,r,2,'Automated checks listed above','Test total scope');cell(t,r,3,'All pass (5 Nov 2026)','Latest test date')
replace('jest-expo (25 tests)', 'jest-expo (32 tests in the 5 Nov rerun)', 'Mobile technology table count',3)
# Traceability is historical evidence, not a wholesale relabelling of acceptance.
for t in doc.tables:
    if t.cell(0,0).text=='ID' and t.cell(0,len(t.columns)-1).text=='Status':
        for r in range(1,len(t.rows)):
            if t.cell(r,0).text=='FR-31':
                cell(t,r,2,t.cell(r,2).text+'; overlap maximum is a heuristic, not cross-camera identity deduplication','FR-31 target not proven')
                cell(t,r,3,'Integrated on test videos; full counting criterion not established','FR-31 acceptance distinction')
    if t.cell(0,0).text=='System/Device':
        for r in range(1,len(t.rows)):
            if t.cell(r,0).text=='Site-Safe (ours)':cell(t,r,3,'QR + SOS; gas bench test; GPS interface','Comparison GPS hardware scope')
# Fix the source caption and generated lists together later through pagination.
para('Figure 3.8: Mobile Application Screen Wireframes\n' if False else 'Figure 3.8: Mobile Application Screen Wireframes', 'Figure 3.8: Initial Mobile Application Screen Wireframes', 'Wireframes distinguished from delivered app') if sum(p.text.startswith('Figure 3.8: Mobile Application Screen Wireframes') for p in doc.paragraphs)==1 else None
# Set update-fields flag without changing the user's existing styles.
settings=doc.settings.element
flag=settings.find(qn('w:updateFields'))
if flag is None:flag=OxmlElement('w:updateFields');settings.append(flag)
flag.set(qn('w:val'),'true')
doc.core_properties.title='Site-Safe FYP Report V9'
doc.core_properties.comments='V9 contradiction corrections; V8 preserved.'
doc.save(OUTPUT)
assert sha256(SOURCE.read_bytes()).hexdigest()==before,'V8 was changed'
REVIEW.mkdir(exist_ok=True)
(REVIEW/'V9_CHANGES.json').write_text(json.dumps(changes,indent=2,ensure_ascii=False))
(REVIEW/'V9_BUILD.json').write_text(json.dumps({'source':str(SOURCE),'source_sha256':before,'output':str(OUTPUT),'changes':len(changes),'phases':[1,2,3]},indent=2))
lines=['# V9 contradiction corrections','', 'V8 is preserved. V9 was copied from the current V8 document, including existing user edits.','', '## Phase 1 — Narrative consistency','', '## Detailed changes','']
for i,c in enumerate(changes,1):
    lines += [f'### {i}. {c["topic"]} (phase {c["phase"]})','', '**Before:** '+c['before'],'','**V9:** '+c['after'],'']
lines += ['## Confirmation kept separate','', 'Individual team tasks and effort remain for the team to confirm, as requested. No effort, signature, supervisor acceptance or Turnitin result was invented. Original functional acceptance targets remain targets; observed results retain their scope.','', 'This pass corrects contradictions and evidence wording. It is not an institutional similarity scan or a claim that all project features passed final acceptance.']
(REVIEW/'V9_CONTRADICTIONS_AND_CHANGES.md').write_text('\n'.join(lines),encoding='utf-8')
print(f'Created {OUTPUT}; {len(changes)} recorded corrections; V8 hash {before}')
