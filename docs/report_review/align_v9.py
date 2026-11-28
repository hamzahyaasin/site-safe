from pathlib import Path
from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import json,re
ROOT=Path(__file__).resolve().parents[1]
d=Document(ROOT/'report_review/V9_before_SOP_alignment.docx');els=list(d.element.body);changes=[]
def put(i,text):
 e=els[i];old=''.join(e.xpath('.//w:t/text()'));p=next(p for p in d.paragraphs if p._p is e)
 if p.runs:
  p.runs[0].text=text
  for r in p.runs[1:]:r.text=''
 else:p.add_run(text)
 changes.append({'element':i,'before':old,'after':text})
replacements={
236:'Construction sites combine moving machinery, elevated work and workers dispersed across multiple zones. Periodic patrols cannot provide continuous observation of every hazard. Site-Safe investigates camera-based monitoring linked to worker identity, incident records and supplementary sensors.',
237:'The ILO reported in 2015 that construction accounted for at least 108,000 deaths annually, approximately 30% of fatal occupational injuries [1]. Pakistan’s Labour Force Survey 2020–21 placed 9.5% of 67.25 million employed people in construction [2]. These dated estimates motivate the application; they are not current accident measurements.',
238:'Manual inspection remains necessary, but hazards can develop between visits and camera recordings require review. A useful monitoring system must identify an observed condition, preserve its evidence and support an officer’s response.',
239:'Deep learning provides methods for analysing images [3]. Site-Safe combines object detection, printed QR badges, web and mobile interfaces, and ESP32 telemetry in one prototype. Its contribution is integration and recorded evaluation, rather than a claim that automated monitoring replaces supervision.',
241:'The project addresses continuous hazard observation, attribution to identifiable workers and auditable incident handling. The system must connect camera and sensor events to a shared record accessible to safety officers.',
242:'The design targets four operational needs: coverage between inspections, prompt hazard notification, worker attribution where a badge is readable, and searchable compliance records. These are project requirements, not claims that all existing safety systems lack these capabilities.',
245:'Develop a YOLO11 PPE detector for ten classes: five equipment items and their corresponding missing-item classes; evaluate its suitability for construction monitoring.',
246:'Identify workers through registered helmet QR badges and associate readable badges with camera events.',
247:'Provide map zones, worker attribution and alerts for restricted-zone entry.',
248:'Provide a web command centre for live monitoring, configuration and incident review.',
249:'Provide a React Native client for monitoring and response, with Android push integration; retain full administration on the web.',
250:'Record worker presence and image-based idleness, with per-worker activity logs; idleness does not establish that a worker is taking a break.',
251:'Generate incident and attendance reports in PDF and DOCX from stored records.',
252:'Develop ESP32 SOS and location-telemetry interfaces, with supplementary fixed gas monitoring; demonstrate the available hardware on the bench.',
253:'Implement pose-based fall alerts with a three-second persistence rule and evaluate their logic.',
254:'Integrate fire and smoke detection with zone/time hot-work permits that contextualise severity while retaining confirmed alerts.',
256:'The prototype includes camera inference, QR decoding, a Django backend, React dashboard, React Native client and report service. ESP32 firmware provides SOS and gas telemetry over Wi-Fi, with an interface for GPS positions. One board demonstrated both hardware roles without a fitted GPS receiver.',
257:'Camera events support attendance, idleness and incident records. Web and mobile clients display live state; full configuration and reports remain on the web. Hot-work permits reduce fire/smoke severity without suppressing the record.',
258:'The intended setting is outdoor civil construction. Camera coverage and badge readability limit attribution; field-wide coverage, calibrated sensing and production acceptance are outside the demonstrated evidence.',
262:'Site-Safe links observed hazards with attributable evidence and officer actions. This can support more consistent review than isolated camera recordings or disconnected forms, while leaving safety decisions with responsible staff.',
263:'Recorded incidents and attendance provide a basis for audits and operational review. The prototype does not establish accident reduction, legal compliance or commercial return; these would require deployment evidence.',
265:'SDG 3: hazard alerts are intended to support timely safety intervention; injury reduction has not been measured.',
266:'SDG 8: attendance records and officer-reviewed incidents support transparent working-condition monitoring.',
267:'SDG 9: the prototype applies computer vision, IoT and shared software services to construction monitoring.',
268:'SDG 11: fire and smoke records, including permitted hot work, support review of construction hazards near communities.',
270:'Section 2 reviews related systems. Section 3 presents requirements and design; Section 4 describes implementation. Section 5 evaluates the evidence and Section 6 relates outcomes to objectives and future work. Appendices provide operating instructions, installation, API/schema information and test records.',
274:'The review compares selected surveillance, wearable, vision and mobile approaches. It motivates the prototype’s integration choices; it is not an exhaustive market survey.',
276:'Conventional CCTV records camera views for human review. Its coverage depends on placement and operator attention.',
277:'Stainer et al. discuss monitor-load and attention limitations, including an earlier experiment reporting 83% detection with four monitors and 64% with sixteen [4]. Site-Safe uses cameras as input to automated event processing, while retaining officer review and recognising blind spots.',
279:'Consumer wearables illustrate personal fall monitoring: Apple Watch provides a fall-response workflow [5]. That capability differs from camera-based PPE checks and site-wide incident management.',
280:'Construction suitability depends on connectivity, charging, environmental protection and purchase cost. These constraints require device-specific evaluation; consumer products were not field-tested for this project.',
282:'The reviewed SmartCap description concerns fatigue monitoring for vehicle operators [6]. This is a different function from PPE observation and camera-based worker attribution.',
283:'The wearable review [7] describes multiple sensing applications. Site-Safe selects a small supplementary SOS/location interface and fixed gas sensing rather than requiring all monitoring functions on a wearable.',
285:'Construction vision research surveys multiple safety applications [8]. YOLO’s single-stage detection approach [9], its later variants [10], [11] and the Ultralytics implementation [12] informed the prototype’s detector choice.',
286:'Nath et al. compared YOLOv3-based hard-hat/vest methods, reporting a best result of 72.3% mAP at 11 FPS on a laptop [13]. Harness detection is another application [14]. These task-specific results cannot be transferred directly to Site-Safe’s dataset, hardware or event-level acceptance targets.',
288:'Raghunath and Ghaffar’s smart helmet combines location and environmental/movement sensing [15]. It offers a relevant example of wearable integration; Site-Safe instead centres on camera evidence with supplementary telemetry.',
289:'Reported commercial examples include Pillar’s environmental sensors [16] and Triax’s worker-worn event/presence system [17]. Their cited descriptions concern sensing workflows rather than the particular camera-to-report pipeline evaluated here.',
291:'SafetyCulture [18] and Safesite [19] illustrate mobile inspections and incident documentation. Their product scope should not be reduced to the functions discussed in this comparison.',
292:'Site-Safe connects detections and telemetry to incident records. Its mobile client supports monitoring and response, with administration on the web. Table 2.1 summarises the reviewed configurations; unassessed features are not treated as absent.',
297:'The comparison motivates integrated PPE observation, QR attribution, activity records and reporting. It does not establish global novelty or superiority over commercial systems.',
301:'The design separates edge processing, event transport and application services so components can evolve independently.',
302:'Camera inference and QR decoding supply identified events. ESP32 telemetry supplements them with SOS and gas observations; GPS remains an interface without bench measurement. The backend stores events and updates clients. Figure 3.1 shows use cases and Figure 3.2 the external entities.',
315:'Edge processing uses a laptop GPU in the prototype. PPE inference runs every frame; person/vehicle detection, QR decoding and pose inference every third frame; fire/smoke inference every fifth. ESP32 devices send supplementary telemetry. Site deployment would require hardware selection and field verification.',
316:'The network tier sends authenticated HTTP events, with a persistent camera outbox. Vests and gas monitors use device tokens over Wi-Fi; a Mosquitto consumer also accepts gateway messages.',
317:'The application tier uses Django REST, PostgreSQL and Channels. It applies rules, stores records and broadcasts live state; configured notification services handle push and e-mail.',
319:'Camera events carry evidence and identity when available. Vest telemetry supplies position/SOS data; dashboard configuration flows back through polled rules. Figure 3.4 decomposes these flows; Section 3.9 gives the overall workflow.',
324:'YOLO11-medium detects worn/missing helmets, vests, boots, gloves and goggles at 640×640. The candidate confidence threshold is 0.15. QR decoding [20] associates readable badges with people. Alerts retain camera, zone, timestamp, confidence and identity when known; Section 4.3 details episode tracking.',
326:'Map polygons define restricted zones. Badge sightings locate workers by camera zone; supplied vest coordinates undergo polygon checks. Restricted entry raises an alert. Smaller image-space hazards use camera danger areas (Section 4.3.8).',
330:'COCO person, car, motorcycle, bus and truck boxes support proximity warnings based on gap divided by person height. This is an image-space heuristic, not calibrated distance or specialised plant detection.',
332:'Sightings and vest telemetry support attendance. Low tracked movement can raise inactivity after a configurable timeout. Neither observation establishes a break or distress; Section 4.7 defines the implemented rules.',
333:'Web timelines and reports expose activity records; mobile shows current worker status. Figure 3.5 presents this flow.',
338:'YOLO11-nano Pose supplies 17 keypoints every third frame. The fall rule requires a body span wider than tall and hips at or below the knees.',
339:'The posture must persist for three seconds before one CRITICAL alert is raised. This reduces transient triggers but does not prove fall accuracy. Alerts carry a snapshot and enter the normal notification path.',
342:'A D-Fire-trained model detects fire and smoke every fifth frame (Section 4.3.5).',
343:'Zone/time permits set FIRE/SMOKE severity to MEDIUM/LOW instead of CRITICAL/HIGH. All confirmed alerts remain stored and broadcast; FIRE cannot be disabled. A permit does not establish that a flame is safe.',
344:'Confirmation requires two seconds of persistence. The evaluated pipeline does not implement the proposed bounding-box growth escalation.',
347:'OpenCV [20] decodes registered helmet badges every third frame and associates them with containing person boxes. Ambiguous matches remain unknown. Range and environmental durability are unmeasured. Table 3.1 lists the supplementary interfaces; Section 4.2.1 details tracking.',
351:'The vest design combines ESP32, SOS and provision for NEO-6M GPS. A fixed gas monitor uses MQ-2 [21]. One ESP32 bench assembly exercised both roles without GPS; Figure 3.6 shows the intended separate-device arrangement.',
354:'USB supplies power. Reports occur every five seconds and SOS is sent immediately. Power-bank charge is not measured.',
355:'Fallback/simulated coordinates are not GPS measurements. Camera attribution identifies a zone, rather than an exact coordinate.',
356:'Figure 3.7 shows the proposed SOS/location flow; Section 4.9 gives the implemented sequence.',
362:'Wi-Fi carries periodic JSON telemetry and immediate SOS, retried until confirmed. LoRa [22] remains a possible extension beyond Wi-Fi coverage; its site range has not been measured.',
366:'Django REST serves producers and clients. A separate MQTT consumer accepts gateway data. Notifications run after commit; a Node.js service renders DOCX/PDF reports.',
368:'The React dashboard combines map locations, live alerts, worker status and incident records. WebSocket events update client state without page refreshes.',
371:'React Native shares React concepts with the dashboard and targets Android/iOS from one TypeScript codebase.',
372:'REST uses securely stored JWTs; WebSocket supplies foreground updates. Android token registration and tap routing have mocked tests; physical push delivery is unverified. iOS uses the live socket.',
374:'Five tabs provide Alerts, Map, Cameras, Workers and Settings. Officers/Admins resolve alerts; Admins toggle danger areas. Activity histories and reports remain on the web.',
376:'Web administration covers rules, permits, workers and zones. Figure 3.8 preserves the initial mobile proposal; its Activity and Alert settings screens are not delivered features. Table 3.2 distinguishes current scope.',
383:'Admin, Safety Officer and Viewer permissions are enforced by the API. Mobile access does not imply that all web configuration screens are available.',
410:'PostgreSQL stores unique events, evidence, attendance, permits and device-key hashes. Late events merge into attendance sessions. Snapshot retention requires scheduled execution of the deletion command. Figure 4.2 and Appendix III describe the schema.',
416:'Figure 3.9 follows site setup through reporting. Admins register workers, zones and cameras; officers issue permits. Confirmed camera events carry available identity, confidence, model version and a snapshot into the authenticated outbox.',
417:'The backend validates each event, applies rules, stores it once and broadcasts after commit. Officers review and resolve alerts; stored records feed timelines and reports. Telemetry enters at validation (Section 4.9).',
424:'Badge readability limits attribution. Consent and clear retention policies are necessary for camera monitoring. ESP32 coverage depends on Wi-Fi and gas values are uncalibrated. Idleness requires camera coverage; vest telemetry can also record presence.',
}
replacements.update({
428:'Development and measurements used an Apple M4 laptop with 16 GB RAM and macOS. Table 4.1 records environment versions read on 20 October 2026. Colab/Kaggle T4 GPUs trained PPE/fire models. Compose and CI configurations exist but were not executed for these results.',
433:'Registration creates a random SSW1:<code> helmet badge. identity.py decodes it and associates it with a containing person box, tracking by overlap between samples. Multiple possible matches remain unknown; crossing people can still exchange identities.',
434:'Known badges attribute alerts and produce sightings every 15 seconds. Unknown/revoked codes return HTTP 202 without blocking delivery. Test videos establish attribution, not a physical reading range.',
436:'One ESP32 DevKit [23] exercised vest SOS and MQ-2 [21] sensing without GPS (Tables 4.2–4.3). Firmware counts presses and cancels SOS after a three-second hold. Gas values are uncalibrated LPG-equivalent estimates. Bench SOS storage took approximately one second.',
437:'Device tokens authenticate vest and gas endpoints; Mosquitto [24] also accepts vest messages. An estimated 2,000 ppm triggers GAS, naming the zone; resolution or a minute below threshold re-arms it. Labelled simulator records are excluded from attendance/reports.',
443:'The pipeline uses YOLO11-medium PPE weights [12], with COCO-pretrained [25] nano person/vehicle and pose models. ppe_episodes.py merges duplicate boxes and tracks wearers. One alert follows one second in at least three frames; 30 seconds unseen closes the episode.',
445:'The CC BY 4.0 Roboflow dataset [26] contains 5,140 images and ten worn/missing PPE classes. A separate detector supplies person/vehicle boxes.',
446:'Table 4.4 gives the published split. The audit found 573 source groups and 30 exact-duplicate groups crossing splits, plus 69 identical-image groups with conflicting labels. A proposed 3,598/771/771 re-split awaits label resolution; current scores are not independently validated.',
450:'Table 4.5 records the exported training configuration: COCO-pretrained YOLO11-medium, 150-epoch budget and patience 25. It replaces a 416-pixel nano baseline (mAP@0.5 0.544). Figure 4.1 shows the training/deployment path.',
456:'Table 4.6 reports mAP@0.5 0.562 and mAP@0.5:0.95 0.345, precision 0.467 and recall 0.728. Worn helmet/vest/boots exceed 0.95 mAP; missing gloves/boots/helmet score 0.062/0.130/0.309. Missing-item data quality is a priority; split leakage limits interpretation.',
460:'fall_detection.py requires both posture signals in Section 3.3.5. Missing keypoints produce no collapse decision.',
461:'Keypoint-centroid tracking confirms three seconds of collapse, then latches until posture clears. Twenty-four logic tests cover this path; no fall-video evaluation or per-camera calibration establishes field accuracy.',
463:'fire_detection.py requires two seconds of persistence, gaps no longer than one second and a region above 0.05% of the frame. It re-arms after 30 clear seconds.',
464:'The server applies Section 3.3.6’s permit policy and retains the permit link. Permitted detections remain visible; FIRE cannot be disabled.',
465:'The D-Fire-trained [27] YOLO11-small model stopped at epoch 96, with best weights at 76. On 4,294 test images, precision/recall/mAP@0.5 were 0.775/0.720/0.787. Fire/smoke mAP was 0.726/0.848. Injected-event tests verified permit severity; video and welding negatives remain unmeasured.',
467:'Device indices and stream URLs share a capture path. Thirty consecutive read failures mark disconnection. Camera identifiers link events to configured zones.',
468:'A SQLite outbox persists unique event IDs across restarts, retrying with a 30-second ceiling. Responses distinguish new (201), duplicate (200) and disabled (202) events; invalid payloads are dead-lettered. Device-scoped rules refresh every 15 seconds.',
469:'Live views send at most five frames/second, dropping stale frames. Officers/Admins receive them over sockets; only the latest frame is cached for 30 seconds, without video recording.',
471:'Proximity divides person–vehicle box gap by person height. Three near samples confirm an encounter; overlap is CRITICAL, otherwise HIGH. Fifteen seconds away ends it. Image geometry cannot establish metric separation.',
472:'Per-person encounters replaced a camera-wide cooldown, reducing a repeated test clip from ten alerts to two (Table IV.3). Depth ambiguity and unsupported construction-plant classes remain limitations.',
474:'Admins draw fractional-coordinate danger polygons. A person’s bottom-centre point inside for one second raises one alert; ten seconds outside re-arms it. Areas can be disabled. The feet-point rule remains a perspective-dependent approximation.',
476:'Django REST [28] and Channels [29] run through Daphne on PostgreSQL. Five applications cover accounts, alerts, workers, sitemap and reports. Figure 4.2 shows relationships; Tables III.1–III.2 summarise endpoints/schema.',
477:'Thirty-minute JWTs support user access with refresh. API roles enforce permissions. Device keys are hashed and scoped by producer kind/camera. Invalid WebSocket credentials or origins close with 4401.',
478:'After-commit broadcasts use the channel layer; configured notifications use Firebase [30] and e-mail. Per-type/zone rules control thresholds and notification flags; SOS/FIRE/GAS remain enabled. Vests become offline after 120 seconds.',
479:'Badge sightings locate workers by camera zone for 60 seconds. Headcounts use the maximum of identified workers and camera counts, with overlapping views combined by maximum. This can undercount and does not prove FR-31. Capacity hysteresis requires ten seconds over-limit and sixty within-limit.',
483:'React/Vite/Tailwind routes provide monitoring and administration. Dashboard figures come from stored records; WebSocket updates resynchronise after reconnection.',
484:'Figure 4.3 shows live cameras and the Leaflet [31] map. Admins configure zones, occupancy, camera coverage and danger areas; officers manage permits. Worker records support vest assignment, badge printing and timelines.',
485:'DOCX/PDF reports use the selected period/time zone and defined incident, resolution and attendance metrics. No compliance percentage is calculated without compliant-observation data. Optional evidence frames identify missing snapshots.',
489:'React Native [32], Expo [33] and TypeScript share the backend API and socket. Table 4.7 lists the mobile stack.',
494:'Figure 4.4 shows the five-tab client: live alerts with resolution, site map, camera views, worker status and settings. Admins toggle danger areas. Reports, registration and zone editing remain on the web; proposed activity/rule/shift screens were not delivered.',
498:'Android registers/removes FCM tokens on sign-in/out and routes notification taps. These paths use mocked tests; physical delivery and native map/overlay behaviour are unverified. iOS uses live sockets. Figure 4.4 shows the exercised web build.',
500:'inactivity.py tracks centroid displacement in uncalibrated pixels. A configured stationary timeout raises one alert; movement re-arms it, with brief occlusion tolerated.',
501:'Badge sightings or vest reports check workers in. Thirty minutes without evidence closes attendance at last sighting. Late events merge into their session; web timelines and reports use the same daily intervals.',
502:'Twenty-three tests cover attendance logic. A synthetic exercise produced matching timeline/PDF totals of 60 minutes present and 20 idle. Identity depends on readable badges or vest attribution.',
504:'Figure 4.5 shows authenticated producers, API-only database writes and REST/socket clients. Implementation uses a laptop GPU, after-commit notification threads and a separate Node report service.',
507:'Figure 4.6 depicts the native camera process and eight-service Compose definition. Measurements used host-started services; the Compose configuration was not exercised.',
510:'Figure 4.7 separates capture from model-independent helpers for testing. Diagram names were checked against code when generated.',
514:'Figure 4.8 gives the implemented telemetry sequence: validate, lock/update the vest, record attendance/location, evaluate zone conditions and broadcast after commit. New SOS presses raise CRITICAL alerts; silence later marks the vest offline.',
518:'Figure 4.9 follows confirmation, durable enqueue, server rule evaluation, unique storage and after-commit broadcast. The sender removes an event only after acknowledgement. Section 5.6 measures this path.',
519:'Evidence includes confidence, weight filename/hash prefix and a JPEG no wider than 640 pixels. The server accepts up to 512 KB and restricts retrieval to signed-in users. Optional snapshots expire through a scheduled retention command, defaulting to 30 days; alert records remain.',
523:'Development progressed from authenticated ingestion and live events to worker/zone management, QR, reports, mobile and telemetry. Later iterations added permits, attendance, camera-map features and evidence frames. Recorded tests drove per-person PPE/proximity fixes (Table IV.3).',
527:'Requirements are linked to automated, integration and physical evidence separately. ESP32 bench and webcam observations do not establish field acceptance. Targets are team-proposed, without supervisor acceptance claimed.',
528:'Evidence comprises automated suites, running-service exercises, saved performance measurements and held-out model evaluation. Measurement artifacts record settings, machine and commit. Configured CI is not evidence of a completed CI run.',
530:'Measurements used the M4 development host and simulated tokens, whose records are excluded from reports. Earlier backend runs used PostgreSQL; the 5 November rerun used SQLite. ESP32 demonstrations used Wi-Fi separately.',
532:'Table 5.1 records 529 passing checks on 5 November 2026. Firmware checks exercise host-compiled logic; physical observations appear in Table IV.2. Web lint/build and mobile lint/type checks also passed.',
536:'Table IV.1 records achieved status. FR-04 lacks sealed event-level evaluation; FR-05 logic and webcam fixes do not establish annotated-video accuracy. Recent camera features are integrated on test scenes, not accepted on site cameras.',
538:'Figures 5.1–5.2 explain Table 4.6’s class imbalance: worn items perform strongly while missing items are weak. At confidence 0.15, 15/19 missing boots were classified as boots and 20/31 bare hands were missed. Fire results are image-level only (Section 4.3.5).',
541:'Cross-split duplicates compromise independence. Image mAP excludes episode grouping and cooldown behaviour; FR-04 therefore requires a sealed target-camera evaluation of events and episodes.',
545:'Tables 5.2–5.5 present representative saved runs, including failures, with sample sizes/settings. Additional runs remain in the raw artifacts.',
546:'Latency: 100 events at 0.2-second intervals all reached the socket; p95 was 41.6 ms against 2 seconds (Table 5.2). Broadcast can precede the HTTP acknowledgement. This is single-host latency, not phone/LAN performance.',
549:'Outage: 100 events were queued during a five-minute proxy outage with sender restart. A 60-second retry ceiling missed the 60-second recovery target at 60.3 seconds. Lowering it to 30 seconds produced 30.0/30.2-second recovery without loss or duplication (Table 5.3).',
552:'Throughput: Table 5.4 samples the 517-image set at 1280×720 and measures inference/decoding, excluding capture overhead. GPU runs with fire achieved 15.8/16.1 FPS against 10 FPS; CPU performance was marginal. Auxiliary detectors use their sampling intervals.',
555:'Soak: the two-hour run missed none of 1,431 probes, with p95 39.7 ms and forced reconnection in 1.1 seconds (Table 5.5; Figure 5.3). Memory ended below its initial level. NFR-05 is supported only on the measured host.',
561:'Table IV.2 separates injected events, test videos, webcam observations and 4 November ESP32 bench tests. Hardware evidence excludes GPS/field deployment; mobile evidence uses the web build, not native push delivery.',
563:'Table IV.3 records defects and fixes found through database, browser, measurement and bench exercises. Failed runs remain part of the evidence.',
565:'Within tested conditions, events survive outages, clients receive live updates and reports reconcile with records. Missing-PPE recognition is substantially weaker; dataset leakage further limits the core detection claim.',
566:'Single-host measurements omit network effects. Test scenes do not establish site accuracy, QR range or fall/fire-video performance. Native push, Compose deployment and field hardware acceptance remain unverified. Results support an integrated prototype, not production readiness.',
570:'Site-Safe integrates camera detection, QR attribution, telemetry, incident handling and reports through one backend. Web/mobile clients expose live records; durable event delivery preserves evidence through outages.',
571:'Measured results include approximately 42 ms p95 latency, 30-second outage recovery, 16 FPS on the GPU, a two-hour soak and 529 automated checks. These demonstrate software behaviour under stated conditions, not field detection accuracy.',
573:'Table 6.1 relates each objective to delivery and evidence. Design changes retain permitted fire alerts and centralise administration on the web. Physical GPS, proposed mobile administration and field acceptance are not demonstrated.',
577:'Key limitations are dataset leakage, weak missing-item recognition, uncalibrated image geometry, badge ambiguity, single-site operation and one-host measurements. Notifications lack durable delivery between commit and send. Map tiles require internet; iOS remote push is absent.',
579:'Prioritise label conflict resolution, independent camera-group splits and target-camera recordings. Calibrate class thresholds and score event precision/episode recall, including fire hard negatives and PPE episode tracking.',
580:'Verify printed badges across distance/light, native Android push/maps, second-device latency, staged falls, Compose and CI. Each needs recorded evidence beyond existing logic tests.',
581:'Longer-term work includes LoRa, measured battery/range performance, calibrated gas sensing, durable notifications, mobile rule editing and multi-site support.',
})
for i,t in replacements.items():put(i,t)
# Condense repeated tabular descriptions; preserve identifiers, results and limitations.
def celltext(c,t):
 p=c.paragraphs[0]
 if p.runs:
  p.runs[0].text=t
  for r in p.runs[1:]:r.text=''
 else:p.add_run(t)
 for p in c.paragraphs[1:]:
  for r in p.runs:r.text=''
for t in d.tables:
 first=t.cell(0,0).text
 if first=='Suite':
  values=['Permissions, ingestion, rules, workers, zones, evidence, attendance and reporting','Detection/identity logic, outbox, activity, configuration and dataset tools','Labels, grouped splits and negatives','Metrics, evidence and document rendering','API, authentication, push registration, state and maps','Simulation, measurements and scoring','Gas estimation, SOS state and payloads','Lint and production build','All suites above']
  for row,v in zip(t.rows[1:],values):celltext(row.cells[2],v)
 if first=='ID' and t.cell(0,2).text=='Evidence':
  # Requirement names repeat Table 3.4; retain a short cross-reference.
  for row in t.rows[1:]:celltext(row.cells[1],'Table 3.4')
 if first=='Table' and t.cell(0,1).text=='Key fields':
  for row in t.rows[1:]:
   fields=row.cells[1].text.split(', ')
   celltext(row.cells[1],', '.join(f for f in fields if f=='id' or f.endswith('_id') or f in ['event_id','badge_code','key_hash','camera_ids']))
 if first=='Task' and len(t.columns)==3:
  steps=['Enter dashboard credentials.','Dashboard: stored counts, alerts and map.','Cameras: open a live view.','Open camera; draw polygon; name, set severity and save.','Workers: add details/assignment; print 60 mm badge at 100%. Reissue revokes old badges.','Open worker timeline and date.','Register/assign vest; inspect reported state.','Zones: register monitor, position and inspect reading.','Draw polygon; set risk, occupancy and cameras.','Place camera; set direction, angle and range.','Choose zone, description and time window; revoke when needed.','Filter incidents; inspect evidence; resolve or export CSV.','Choose period, report type, format and optional evidence; generate/download.','Edit enabled/threshold/notification rules; SOS/FIRE/GAS remain enabled.','Settings: notification preferences and password.']
  for row,v in zip(t.rows[1:],steps):celltext(row.cells[2],v)
 if first=='Date':
  results=['Token renewed; requests retried successfully.','Both clients received creates and resolution in order.','Three queued: two stored, one wrong-camera dead letter.','Restricted entry raised ZONE_BREACH.','Decoded badge attributed one person; another remained unknown.','Both report types rendered in DOCX/PDF.','Sign-in, live/detail/resolve, cross-session updates, workers and sign-out.','Labelled breach/SOS; offline state after silence.','Permitted FIRE MEDIUM and linked; otherwise CRITICAL.','Timeline/PDF agreed: 60 minutes present, 20 idle.','Replay stored no duplicate image; clients showed evidence; retention kept alert.','Four people/one vehicle produced a CRITICAL alert.','Live at 5 FPS; 14 webcam alerts with evidence; Viewer denied video.','Badge located worker; one capacity alert per crowd period.','Drawn area raised attributed evidence alert; officer read-only.','Placement and live/offline/alert states; Viewer denied thumbnail.','Incident PDF: 24 referenced figures; safety DOCX grouped by zone.','Map, live view and outlines worked; toggle applied within 15 seconds.','Fourteen breaches from unbadged people; badge holder located without alert.','Firmware-generated payload raised SOS/GAS with position.','Five-second reports accepted; SOS stored within about one second; three-second hold cancelled. Gas estimate 2,500–10,000 ppm triggered GAS.','Same board: baseline estimate 3–5 ppm; lighter gas estimate 2,041 ppm triggered zone GAS within one report.']
  for row,v in zip(t.rows[1:],results):celltext(row.cells[2],v)
# Replace repeated model/configuration rationales with concise labels.
for t in d.tables:
 if t.cell(0,0).text=='Parameter' and len(t.columns)==3:
  for row,v in zip(t.rows[1:],['Capacity','Standard size','GPU memory','Training budget','Optimizer','Schedule','Regularisation','Repeatability','Runtime candidate','NMS']):celltext(row.cells[2],v)
 if t.cell(0,0).text=='Resource':
  for row,v in zip(t.rows[1:-1],['Measured edge host','Remote model training','Prototype camera inputs','Native push requires device build','One ESP32 bench assembly; GPS absent','Open-source tools; attributed dataset']):celltext(row.cells[2],v)
 if t.cell(0,0).text=='Aspect':
  values=['GPU throughput and 529 checks support prototype feasibility; detection remains the main risk.','Paper badges and officer-led response; placement must support readability.','Open-source software and reusable cameras reduce acquisition needs; hardware quotations remain unrecorded.','Obtain consent and signage. Random badge codes limit exposed data; authenticated snapshots require scheduled retention. Officers make decisions.','Supports supervision; missed detections remain possible.','Reuses hardware; assess power, batteries and disposal before deployment.']
  for row,v in zip(t.rows[1:],values):celltext(row.cells[1],v)
# References receive their own separator, keeping bibliography entries together afterwards.
refs=next(p for p in d.paragraphs if p.text.strip()=='References')
refs.paragraph_format.page_break_before=True
refs.paragraph_format.space_before=Pt(220)
refs.paragraph_format.space_after=Pt(0)
refs.alignment=WD_ALIGN_PARAGRAPH.CENTER
for r in refs.runs:r.font.size=Pt(22);r.font.bold=True
nextp=next(p for p in d.paragraphs if p.text.strip().startswith('[1]'))
nextp.paragraph_format.page_break_before=True
# Formatting follows revised SOP where the two supplied documents conflict.
for name,size in [('Normal',12),('Heading 1',18),('Heading 2',16),('Heading 3',14)]:
 s=d.styles[name];s.font.name='Times New Roman';s.font.size=Pt(size)
 if name!='Normal':s.font.bold=True
for p in d.paragraphs:
 if p.style.name.startswith('Heading'):
  for r in p.runs:r.font.name='Times New Roman';r.font.size=None;r.font.bold=True
 if re.match(r'^\s*(Table|Figure) (?:\d+|[IVX]+)\.\d+:',p.text) and '\t' not in p.text:
  for r in p.runs:r.font.name='Times New Roman';r.font.size=Pt(10)
for s in d.sections:
 s.different_first_page_header_footer=False
d.sections[0].different_first_page_header_footer=True
for r in refs.runs:r.font.size=Pt(22)
# Preserve figures and recorded evidence.
d.save(ROOT/'SiteSafe_FYP_Report_V9.docx')
(ROOT/'report_review/V9_SOP_EDITS.json').write_text(json.dumps(changes,indent=2))
print('Saved',len(changes),'prose corrections')
