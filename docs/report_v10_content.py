"""Text, tables and figures for report V10 (used by build_report_v10.py).

Every number here comes from the repository: test counts from running the
suites on 27 October 2026, measurements from docs/evidence/
CHAPTER5_MEASUREMENTS.md, model figures from ai-module/models/
sitesafe_v5_export/, statuses from docs/REQUIREMENTS_TRACEABILITY.md and
dataset findings from ai-module/audit_dataset.py.

Chapters 1-3 keep the structure submitted in semester 7; only stale or
wrong statements are replaced. Chapters 4-6 are rebuilt from the blocks
below, keeping the semester-7 section numbering for Chapter 4.

Block kinds: ("h2", text), ("h3", text), ("p", text),
("fig", file in docs/figures, width in inches, caption),
("table", caption, rows (first row is the header), column widths, font size).
"""

ABSTRACT = (
    "On most construction sites, safety depends on officers walking the site and on CCTV that is largely passive. Neither gives continuous oversight, and neither leaves much evidence that safety controls were followed. The tools we reviewed each cover part of the problem: CCTV records without analysing, smart helmets and fatigue sensors each watch one hazard, PPE detection research reports image accuracy without alerting or identifying anyone, and mobile safety apps digitise inspections that people still carry out by hand. Site-Safe is a camera-first safety compliance system that detects hazards from site cameras, identifies the workers involved, alerts supervisors on web and mobile clients in real time and keeps an auditable record for each worker. This report describes its design, implementation and evaluation, and keeps what was measured apart from what remains to be verified.",
    "On the camera side, a ten-class YOLO11-medium PPE detector raises one alert per person for each violation, and QR badges identify workers and place them in a camera's zone. Alongside it run pose-based fall detection, per-person vehicle proximity warnings, danger areas drawn on the live picture, inactivity and break tracking within administrator-defined shifts, and a trained fire and smoke detector, whose alerts are logged at low severity without notification under a hot-work permit unless the fire is growing. Camera events carry their evidence frame and model version, wait in a local outbox and are posted with per-camera device tokens to a Django REST and WebSocket backend on PostgreSQL. The backend provides role-based access control, alert rules with role-based routing, push and e-mail notification, zone head counts, automatic attendance timelines, and DOCX and PDF reports with evidence and shift summaries. The clients are a React command centre with a live camera grid, a site map and a zone utilisation heat map, and a React Native (Expo) mobile app with the same map and live pictures, worker activity and alert configuration. A Smart Vest (an ESP32 with an SOS button) and a fixed zone gas monitor (an ESP32 with an MQ-2 sensor) were bench-tested over Wi-Fi; the vest's GPS receiver was not fitted.",
    "All 651 automated tests passed on 6 November 2026. On a single Apple M4 machine, events reached the dashboard with a 95th-percentile latency of about 40 ms, all 100 events queued during a five-minute outage were stored exactly once about 30 s after the API returned, a two-hour soak missed none of 1,431 probes, and all detectors, fire included, ran at 16 frames per second on the laptop GPU. Detection is the weaker side. The PPE model reached an mAP@0.5 of 0.562 on the held-out split, but missing-equipment classes are poor (no-gloves 0.062, no-boots 0.130), and since the published split puts near-duplicate images in both training and test data, the score is likely to be optimistic. The fire and smoke model reached 0.787. Camera features were verified end to end with test videos and a webcam, and the newest features with injected events; QR range tests, GPS, push delivery to a phone and real-site footage are outstanding.",
)

# (prefix of the V7 paragraph, replacement text). The prefix must match
# exactly one paragraph.
CHAPTER_1_TO_3_EDITS = [
    # (prefix of the V7 paragraph, replacement text, or None to remove it).
    # Citations are written [@key] and numbered by the builder from
    # REFERENCES. The objectives (1.3) are the approved semester-7 objectives;
    # only objective 1's class count is corrected (see Table 3.11).
    ("Walk onto any large construction site",
     "On a large construction site in Pakistan, dozens of workers move across several floors and zones, often beside heavy machinery, while one or two safety officers try to keep track of them. The International Labour Organization estimated in 2015 that at least 108,000 construction workers die at work each year, about 30 percent of all fatal occupational injuries [@ilo]. Pakistan's Labour Force Survey 2020–21 placed 9.5 percent of the country's 67.25 million employed people in construction [@lfs]."),
    ("According to the International Labour Organization", None),
    ("The standard approach to construction safety",
     "Safety on these sites still relies on officers who patrol, look for violations and respond to incidents. One officer cannot watch every worker, gas or heat build-up is invisible, and help usually comes after the fall or the equipment strike."),
    ("The technological tools to do better than this now exist",
     "Deep learning models can now detect safety violations in camera images [@lecun]. A printed QR code can identify a worker without any electronics, and a mobile app puts alerts in a supervisor's pocket. Site-Safe combines these in one system that records who was wearing what, where and when."),
    ("The specific problem this project addresses",
     "Most construction sites lack a continuous safety compliance system, one that detects hazards as they happen, identifies the worker involved, alerts the right people on web and mobile, and keeps a verifiable record for each worker without depending entirely on human attention. Site-Safe addresses this gap."),
    ("The deficiencies in the current state of the art",
     "Current practice has four weaknesses. Coverage is incomplete, since no supervisor can watch every zone. Response is reactive, as patrols usually record an incident after it happens. Accountability is weak because the worker involved is rarely identified automatically. There is also no single record tying compliance, activity and incidents to individuals."),
    ("The work carried out under this project is guided by",
     "The project has the following objectives:"),
    ("Design and train a real-time PPE detection model based on YOLOv11",
     "Design and train a real-time PPE detection model based on YOLOv11 that can identify safety equipment across ten detection classes (five items of equipment, each worn and missing) and flag violations under the varied lighting and environmental conditions of an actual construction site."),
    ("This project covers the full-stack design and prototype implementation",
     "The project covers the design and prototype implementation of Site-Safe: the vision pipeline with QR identification and fall, proximity, fire and smoke detection, the Django REST backend, the React web dashboard, the React Native mobile app and automated compliance reports. Also in scope, over Wi-Fi, are the supplementary Smart Vest (an ESP32 with an SOS button and a GPS receiver) and fixed zone gas monitors, with their firmware and a labelled simulator. The prototype vest was built without its GPS receiver (Section 3.10)."),
    ("The software scope explicitly includes workforce activity monitoring",
     "Workforce activity monitoring (presence, idleness and breaks within administrator-defined shifts) and compliance documentation are also included. In fire safety, permitted flame work is logged at low severity without notification, but a growing fire is treated as uncontrolled."),
    ("What is explicitly outside the current scope",
     "Site-Safe targets outdoor civil construction sites, not factory floors, mines or marine environments. Because a QR badge must be readable to identify anyone, it works best at checkpoints and camera-covered work zones and cannot follow people across every square metre of a site."),
    ("The relevance of this project goes beyond the technical",
     "By recording each violation with its evidence, naming the worker involved and producing auditable reports, Site-Safe gives construction firms a basis for improving safety and demonstrating compliance. The mobile app also extends monitoring beyond the control room to every supervisor on site."),
    ("From a regulatory and commercial standpoint", None),
    ("SDG 3 (Good Health and Well-being)",
     "SDG 3 (Good Health and Well-being): PPE, fall and fire alerts aim to let someone intervene before injury."),
    ("SDG 8 (Decent Work and Economic Growth)",
     "SDG 8 (Decent Work and Economic Growth): safer working conditions and a transparent record of every worker's hours."),
    ("SDG 9 (Industry, Innovation, and Infrastructure)",
     "SDG 9 (Industry, Innovation and Infrastructure): AI, IoT and mobile technology put to use for construction safety."),
    ("SDG 11 (Sustainable Cities and Communities)",
     "SDG 11 (Sustainable Cities and Communities): fire and smoke monitoring on urban sites that can tell permitted flame work from an uncontrolled fire."),
    ("Chapter 2 reviews existing systems",
     "Chapter 2 reviews existing systems and research. Chapter 3 presents the design, requirements, workflow and changes since the proposal, and Chapter 4 the implementation. Chapter 5 reports testing and measurements, and Chapter 6 compares the outcomes with the objectives. The appendices contain a user manual, an installation guide, the API and database reference, the test evidence and further design detail."),
    ("Before settling on the approach described in Chapter 3",
     "Before designing Site-Safe we reviewed commercial products and research on construction safety. Each handles part of the problem well, usually one hazard or one workflow."),
    ("CCTV remains the most widely used safety monitoring technology", None),
    ("The fundamental limitation of CCTV is not the camera",
     "CCTV is probably the most common site monitoring technology, but it records without analysing, and its limit is the person watching. Stainer et al. review an earlier experiment in which observers caught 83 percent of incidents on four monitors but 64 percent on sixteen, and report UK control rooms where one operator watched between 27 and 520 cameras [@stainer]. Site-Safe keeps the cameras and makes their footage the input to automated detection."),
    ("The Apple Watch and comparable devices",
     "Smartwatches track heart rate, and an Apple Watch that detects a hard fall calls emergency services if the wearer does not respond [@applefall]. On a construction site, however, connectivity, battery life, resistance to dust and impact, and cost per worker limit their use, and they cannot see PPE or the hazards around the wearer."),
    ("For construction deployment, they fall short", None),
    ("SmartCap Technologies produces",
     "SmartCap measures brain activity through a sensor in a helmet or headband to warn vehicle operators of fatigue [@smartcap]. Awolusi et al. find the same pattern across construction wearables: each device senses one set of signals, such as location, proximity or physiological strain, and suits the hazards those signals reveal [@awolusi]. Covering several hazards therefore takes several devices and several records."),
    ("This pattern, high accuracy within a narrow domain", None),
    ("The academic literature on computer vision applied to construction safety",
     "Computer vision for construction safety is an active research area [@fangreview]. Real-time PPE detection usually uses the YOLO family, introduced by Redmon et al. [@yolov1] and developed through YOLOv3 [@yolov3] and YOLOv7 [@yolov7] up to YOLO11 [@ultralytics]."),
    ("Published results are encouraging",
     "Nath, Behzadan and Paal compared three YOLOv3-based approaches for hard hats and vests; the best reached 72.3% mAP at 11 frames per second on a laptop [@nath]. Similar methods detect safety-harness use [@fangharness]. Fang et al. note that adoption on real sites has lagged [@fangreview]. The studies we reviewed measure detection accuracy and speed, but not the alerting, identification and record keeping that turn a detector into a safety process. That is where Site-Safe concentrates."),
    ("A small number of research prototypes",
     "Raghunath and Ghaffar built an IoT smart helmet combining GPS, temperature and humidity sensing for heat stress with an accelerometer for falls [@helmet]. Without vision, though, it can neither check PPE nor identify a worker from a camera. Pillar Technologies' site sensors report temperature, humidity, dust, noise and volatile compounds [@pillar], and Triax's worker-worn clip reports falls and attendance [@triax]. Neither checks PPE."),
    ("Commercial platforms like Pillar Technologies", None),
    ("A growing category of construction safety tools",
     "Mobile apps such as SafetyCulture (now Mitti) [@safetyculture] and Safesite [@safesite] digitise checklists, inspections and incident reports. SafetyCulture also connects environmental sensors that notify chosen people when a reading goes out of range [@mittisensors]. Hazards are still mostly observed and recorded by people, however, and as described, neither platform analyses camera footage or identifies the worker involved."),
    ("However, they remain fundamentally manual", None),
    ("The table above makes the gap plain",
     "None of the systems in Table 2.1, as their sources describe them, combines camera-based PPE detection, QR worker identification, activity monitoring, compliance reports, a web dashboard and a mobile app for alerts and administration. This comparison covers only the systems we reviewed and not every product on the market. Site-Safe's contribution lies in integrating these functions in one prototype and evaluating them together."),
    ("Site-Safe is structured around three distinct layers",
     "Site-Safe is organised in three layers. Edge devices on site capture and analyse data, a network layer delivers it reliably, and an application layer stores and processes it and serves the web dashboard and the mobile app. Because the layers are separate, any component can be replaced without changing the others."),
    ("On the site itself, the primary edge devices",
     "On the site itself, cameras run YOLOv11 inference for PPE and other hazards and read the QR code printed on each worker's helmet, so identification needs no electronics on the person. A Smart Vest with an SOS button and GPS covers workers outside camera view, and fixed monitors check zones for gas. The backend evaluates alert rules, keeps compliance records and updates both clients in real time. Figure 3.1 shows the use cases of Table 3.5, and Figure 3.2 the people and devices around the system."),
    ("Tier 1 (Edge):",
     "Tier 1 (Edge): an edge computer runs the inference pipeline on IP camera feeds. A Raspberry Pi 5 or Jetson-class unit was proposed, but the prototype uses a laptop GPU (Section 3.10). PPE detection runs on every frame, the person and vehicle detector, QR reading and pose model on every third, and the fire and smoke model on every fifth. ESP32 vests and gas monitors report over Wi-Fi."),
    ("Tier 2 (Network):",
     "Tier 2 (Network): cameras post events over HTTP with per-camera device tokens and hold them in a local outbox while the server is unreachable. Vests and gas monitors post with their own tokens, and an MQTT broker also accepts vest messages from a gateway."),
    ("Tier 3 (Application):",
     "Tier 3 (Application): a Django REST backend applies rules, geofence checks and activity tracking and stores the results in PostgreSQL. It pushes changes to clients over WebSockets and sends push notifications through Firebase Cloud Messaging."),
    ("The vision module uses a YOLOv11-M model",
     "A YOLOv11-M model checks every frame, resized to 640×640, for ten classes: helmets, vests, boots, gloves and goggles, each worn and missing. Detections below a candidate threshold of 0.15, still to be calibrated per class, are discarded. A worker missing required PPE triggers a violation logged with time, camera, zone, confidence and, when the QR badge is readable, identity."),
    ("Administrators define Red Zones",
     "Administrators draw restricted zones as polygons on the site map. A badge read places a worker in the camera's zone, and vest positions are checked against the polygons. An immediate alert is raised when an unassigned worker, or anyone the camera cannot identify, enters a restricted zone. Hazards smaller than a zone are drawn as danger areas on a camera's picture (Section 4.3.8)."),
    ("A parallel detection class identifies heavy construction vehicles",
     "A COCO-pretrained detector [@coco] looks for people and road vehicles (cars, motorcycles, buses and trucks) on every third frame. With no depth available, the gap between a person's box and a vehicle's box is divided by the person's height, which makes the threshold roughly independent of distance. A worker who stays within it raises one warning per encounter, CRITICAL if the boxes overlap and HIGH otherwise."),
    ("Beyond safety compliance, the vision pipeline",
     "The same detections also monitor the workforce. A worker is checked in at the first badge sighting or vest report, each sighting logs the zone, and a period without evidence checks them out. A break is an idle period longer than a configurable threshold (15 minutes by default), or an absence between two attendance sessions in one shift. An inactivity alert is raised when a worker has not moved for the timeout in the alert rules, as this may mean injury. Shifts, defined by administrators, set when routine compliance alerts are raised; safety-critical alerts are monitored at all times."),
    ("All activity data is stored in PostgreSQL",
     "All activity data is stored in PostgreSQL by worker, zone and time and feeds the dashboard timelines, the zone utilisation heat map and the mobile activity summary. Figure 3.5 shows this pipeline."),
    ("A second inference model, YOLOv11-Pose",
     "A YOLO11-nano pose model runs on every third frame and returns 17 keypoints per person. A posture counts as a fall when the keypoints span wider than tall and the hips are at or below the knees. Because crouching or bending can briefly look similar, the posture must last three seconds. A confirmed fall raises a CRITICAL alert with its snapshot, broadcast live and pushed."),
    ("To reduce false positives from workers crouching", None),
    ("A dedicated fire and smoke detection model",
     "A YOLO11-small model fine-tuned on the D-Fire dataset (Section 4.3.5) checks every fifth frame for fire and smoke, and a detection must last two seconds to become an alert."),
    ("A key challenge on construction sites",
     "Welding and cutting produce real flame that must not be mistaken for uncontrolled fire. Zones can therefore be tagged as hot-work areas, and safety officers issue time-bound hot-work permits for a zone. Flame or smoke in a tagged or permitted zone is downgraded to LOW and logged against the tag or permit without a push notification, but never discarded."),
    ("A secondary heuristic tracks whether",
     "A torch flame stays small, but an uncontrolled fire grows. If the fire's area grows by more than 50 percent over a rolling window of 30 fire-model samples (six seconds at 25 frames per second), the fire is treated as genuine whatever the tag or permit and escalated to CRITICAL with full notification, even if it starts growing after a permitted alert was logged."),
    ("The primary method of identifying individual workers",
     "Each worker receives a random badge code at registration, printed as a 60 mm QR badge for the front or side of the helmet. OpenCV's QRCodeDetector [@opencv] decodes visible badges on every third frame and matches each to the person box containing it. This needs no electronics and costs almost nothing per worker, but reading depends on distance, angle and lighting, so cameras must be placed close to workers, for example at checkpoints. Table 3.1 lists the identification and sensing components."),
    ("Power is supplied by a 3.7V 2500mAh LiPo",
     "A USB power bank powers the vest, and a 5 V charger each gas monitor. The vest reports every 5 seconds and sends an SOS press immediately. A power bank does not report its charge level, so the battery is shown as not reported."),
    ("For areas outside camera coverage, a lig",
     "For areas outside camera coverage, we kept the ESP32 Smart Vest deliberately minimal: a NEO-6M GPS module and an SOS button. Fixed ESP32 monitors with an MQ-2 sensor [@mq2] watch each zone for flammable gas. Figure 3.6 shows both."),
    ("This design reflects the project’s camera-first philosophy",
     "The vest fills gaps and is not the main monitoring layer. A press raises an immediate high-priority alert on every channel, and the position is reported every five seconds. Without a GPS fix the vest reports its configured location, which is shown as assigned, not measured."),
    ("By keeping the vest hardware minimal, we",
     "By keeping the vest hardware minimal, we avoid the cost and battery problems of multi-sensor wearables. Further sensors can become small fixed devices on the same telemetry pattern, as the gas monitors did. Figure 3.7 traces an SOS press or a position report to an alert."),
    ("The vest transmits GPS coordinates and S",
     "Every 5 seconds the vest posts its position and SOS state as JSON over Wi-Fi, and an SOS press is retried every second until confirmed. We replaced the proposed LoRa at 433 MHz [@lora] with Wi-Fi because the prototype site is within Wi-Fi range; LoRa remains the upgrade for large sites."),
    ("The Django REST Framework backend provides the API layer",
     "The Django REST Framework backend is the API that edge devices write to and both clients read from. An MQTT consumer handles gateway telemetry. Notifications are sent after each alert is committed, and a separate Node.js service renders PDF and DOCX reports, so neither delays the API."),
    ("The React.js dashboard is organized around",
     "The React dashboard is built around a site map showing zones with live head counts, workers located by camera or vest, and cameras with their coverage, which turn red on an alert. Around it sit the live alert feed, worker status, activity charts, a zone utilisation heat map and incident history, all updated over WebSocket."),
    ("The mobile application is built with React Native",
     "We built the mobile app with React Native so that one codebase targets Android and iOS and the team's React experience from the dashboard carries over."),
    ("The app communicates with the same Django REST backend",
     "It uses the same REST API and WebSocket stream as the dashboard, with JWT tokens kept in the device keychain. On Android, FCM push notifications arrive with the app in the background or the phone locked. On iOS, alerts arrive over the live connection while the app is open (Section 3.10)."),
    ("The mobile app provides four primary capabilities",
     "The app offers a live alert feed with evidence frames, a worker status view with the site map and live camera pictures, and push notifications for critical alerts. For each worker it also summarises the day: zone history, violations, time worked and breaks."),
    ("For users with Admin role privileges",
     "For users with Admin role privileges, the app also configures alerts: switching categories on or off (SOS, fire and gas always stay on), setting thresholds such as the inactivity timeout, routing notifications by role, and managing hot-work permits and shift schedules. Changes are saved at once and reach the cameras within 15 seconds. Figure 3.8 shows the main screens and Table 3.2 the features by role."),
    ("The admin interface, accessible through both",
     "We split administration by task. Site set-up that needs a large screen or a printer is done on the web: registering workers and printing badges, drawing zones and danger areas, placing cameras and generating reports. Settings needed while walking the site, such as alert rules, routing, permits and shifts, are available on both. The API enforces the Admin, Safety Officer and Viewer permissions, so no client can grant more than the server allows."),
    ("QR code identification depends on camera",
     "A badge too small in the picture or tilted away cannot be read, so individual tracking across the whole site is not guaranteed. Camera monitoring also needs worker consent and clear data handling. Vests and gas monitors only work within Wi-Fi range, MQ-2 readings are uncalibrated, and idleness and breaks are measured only where a camera sees the worker."),
]

# Table 2.1 rows replaced whole: (prefix of the V7 first cell, new cells).
# Each system cites its source; Site-Safe's long-range link and vest are
# proposals.
TABLE_21_ROWS = [
    ("Apple/Samsung Watch", ("Apple/Samsung Watch [@applefall]", "2023", "No", "Partial", "No", "Yes", "No", "Short range, expensive")),
    ("SmartCap", ("SmartCap (Mining) [@smartcap]", "2017", "No", "EEG only", "No", "Yes", "No", "Single-purpose")),
    ("YOLO Research", ("YOLO research [@nath]", "2020", "Yes", "No", "No", "No", "No", "Software-only, no deploy")),
    ("Pillar Technologies", ("Pillar Technologies [@pillar]", "2017", "No", "Environment only", "No", "Partial", "Partial", "No vision, no worker ID")),
    ("SafetyCulture App", ("SafetyCulture App [@safetyculture]", "2024", "No", "Environmental sensors [@mittisensors]", "N/A", "Yes", "Yes", "Manual hazard reporting, no worker ID")),
    ("Ramli et al.", ("Raghunath and Ghaffar [@helmet]", "2025", "No", "Yes", "Not stated", "Not stated", "Not stated", "No vision")),
    ("Site-Safe (ours)", ("Site-Safe (ours)", "2026", "Yes", "QR badges, SOS vest, zone gas monitors", "Wi-Fi (LoRa future)", "Yes", "Yes", "Prototype; QR range and vest not yet field-tested")),
]

# V7 tables rebuilt whole under their captions: caption -> (rows, widths, font size).
TABLE_31 = [
    ("Component", "Model", "Function", "Interface", "Sample Rate"),
    ("QR badge", "Printed 60 mm QR code (SSW1:<code>)", "Worker identity read by the cameras", "Camera image (OpenCV)", "Every third frame"),
    ("GPS", "NEO-6M", "Latitude, longitude", "UART", "1 Hz fix; reported every 5 s"),
    ("Panic Button", "Tactile Switch", "Manual SOS; 3 s hold cancels", "GPIO (polled, debounced)", "Event-driven"),
    ("Gas sensor (zone monitor)", "MQ-2", "Flammable gas, LPG-equivalent ppm", "ADC", "Every 5 s"),
]

TABLE_32 = [
    ("Feature", "Safety Officer", "Admin", "Description"),
    ("Live alert feed", "Yes", "Yes", "Active alerts with severity, source and evidence"),
    ("Worker status view", "Yes", "Yes", "Zone, presence and vest of every worker"),
    ("Push notifications", "Yes", "Yes", "FCM alerts on Android"),
    ("Activity summary", "Yes", "Yes", "Zones, violations, time worked, breaks"),
    ("Hot-work permits", "Yes", "Yes", "Issue and revoke permits for a zone"),
    ("Enable/disable alerts", "No", "Yes", "Alert categories on or off; SOS, fire, gas always on"),
    ("Set thresholds", "No", "Yes", "Inactivity timeout"),
    ("Notification routing", "No", "Yes", "Roles notified per alert type"),
    ("Shift scheduling", "No", "Yes", "Hours of routine monitoring"),
]

TABLE_REPLACEMENTS = {
    "Table 3.1: Worker Identification and Supplementary Sensing": (TABLE_31, [1.15, 1.35, 1.4, 1.1, 1.0], 8.5),
    "Table 3.2: Mobile App Feature Matrix": (TABLE_32, [1.35, 0.8, 0.6, 3.25], 9),
}

ABBREVIATIONS_ADD = [
    ("ADC", "Analogue-to-Digital Converter"),
    ("ASGI", "Asynchronous Server Gateway Interface"),
    ("CI", "Continuous Integration"),
    ("FR", "Functional Requirement"),
    ("LPG", "Liquefied Petroleum Gas"),
    ("NFR", "Non-Functional Requirement"),
    ("QR", "Quick Response (code)"),
]
ABBREVIATIONS_REMOVE = ["ONNX", "LoRaWAN"]

# The reference list, in IEEE style, replaces V7's. The builder numbers the
# entries in order of first citation and fails if an entry is never cited
# or a citation has no entry. Journal and conference entries were checked
# against Crossref; software versions are the installed ones.
ACCESSED = "Accessed: Nov. 1, 2026."
REFERENCES = {
    "ilo": f'International Labour Organization, "Construction: a hazardous work," Mar. 23, 2015. [Online]. Available: https://www.ilo.org/resource/construction-hazardous-work. {ACCESSED}',
    "lfs": f'Pakistan Bureau of Statistics, "Labour Force Survey 2020-21," Islamabad, Pakistan, 2022. [Online]. Available: https://www.pbs.gov.pk/content/labour-force-survey. {ACCESSED}',
    "lecun": 'Y. LeCun, Y. Bengio, and G. Hinton, "Deep learning," Nature, vol. 521, no. 7553, pp. 436–444, 2015, doi: 10.1038/nature14539.',
    "stainer": 'M. J. Stainer, K. C. Scott-Brown, and B. W. Tatler, "Looking for trouble: a description of oculomotor search strategies during live CCTV operation," Front. Hum. Neurosci., vol. 7, art. no. 615, 2013, doi: 10.3389/fnhum.2013.00615.',
    "applefall": f'Apple Inc., "Use Fall Detection with Apple Watch," Apple Support. [Online]. Available: https://support.apple.com/en-us/108896. {ACCESSED}',
    "smartcap": f'"Smart hard hats sound alarm as workers tire," The Construction Enquirer, Feb. 15, 2017. [Online]. Available: https://www.constructionenquirer.com/2017/02/15/smart-hard-hats-sound-alarm-as-workers-tire/. {ACCESSED}',
    "awolusi": 'I. Awolusi, E. Marks, and M. Hallowell, "Wearable technology for personalized construction safety monitoring and trending: Review of applicable devices," Autom. Constr., vol. 85, pp. 96–106, 2018, doi: 10.1016/j.autcon.2017.10.010.',
    "fangreview": 'W. Fang, L. Ding, P. E. D. Love, H. Luo, H. Li, F. Peña-Mora, B. Zhong, and C. Zhou, "Computer vision applications in construction safety assurance," Autom. Constr., vol. 110, art. no. 103013, 2020, doi: 10.1016/j.autcon.2019.103013.',
    "yolov1": 'J. Redmon, S. Divvala, R. Girshick, and A. Farhadi, "You only look once: Unified, real-time object detection," in Proc. IEEE Conf. Comput. Vis. Pattern Recognit. (CVPR), 2016, pp. 779–788, doi: 10.1109/CVPR.2016.91.',
    "yolov3": 'J. Redmon and A. Farhadi, "YOLOv3: An incremental improvement," arXiv preprint arXiv:1804.02767, 2018.',
    "yolov7": 'C.-Y. Wang, A. Bochkovskiy, and H.-Y. M. Liao, "YOLOv7: Trainable bag-of-freebies sets new state-of-the-art for real-time object detectors," in Proc. IEEE/CVF Conf. Comput. Vis. Pattern Recognit. (CVPR), 2023, pp. 7464–7475, doi: 10.1109/CVPR52729.2023.00721.',
    "ultralytics": 'G. Jocher, J. Qiu, and A. Chaurasia, "Ultralytics YOLO," version 8.4.41, 2026. [Online]. Available: https://github.com/ultralytics/ultralytics',
    "nath": 'N. D. Nath, A. H. Behzadan, and S. G. Paal, "Deep learning for site safety: Real-time detection of personal protective equipment," Autom. Constr., vol. 112, art. no. 103085, 2020, doi: 10.1016/j.autcon.2020.103085.',
    "fangharness": 'W. Fang, L. Ding, H. Luo, and P. E. D. Love, "Falls from heights: A computer vision-based approach for safety harness detection," Autom. Constr., vol. 91, pp. 53–61, 2018, doi: 10.1016/j.autcon.2018.02.018.',
    "helmet": 'S. Raghunath and S. H. Ghaffar, "Developing an IoT-enabled smart helmet for worker safety: Technical feasibility and business model," Safety, vol. 11, no. 3, art. no. 89, 2025, doi: 10.3390/safety11030089.',
    "pillar": f'F. Tepper, "Pillar Technologies is making construction sites safer with smart sensors," TechCrunch, Jan. 6, 2017. [Online]. Available: https://techcrunch.com/2017/01/06/pillar-technologies-is-making-construction-sites-safer-with-smart-sensors/. {ACCESSED}',
    "triax": f'"IoT-based wearable system launched by Triax Technologies," IoT Now, May 24, 2017. [Online]. Available: https://www.iot-now.com/2017/05/24/62271-iot-based-wearable-system-launched-triax-technologies/. {ACCESSED}',
    "safetyculture": f'SafetyCulture, "SafetyCulture." [Online]. Available: https://safetyculture.com/. {ACCESSED}',
    "safesite": f'Safesite, "Safesite." [Online]. Available: https://safesitehq.com/. {ACCESSED}',
    "mittisensors": 'Mitti (formerly SafetyCulture), "Getting started with sensors," Help Center, updated Jul. 23, 2024. [Online]. Available: https://help.mitti.com/000086. Accessed: Nov. 6, 2026.',
    "opencv": 'G. Bradski, "The OpenCV library," Dr. Dobb\'s J. Softw. Tools, 2000.',
    "coco": 'T.-Y. Lin, M. Maire, S. Belongie, J. Hays, P. Perona, D. Ramanan, P. Dollár, and C. L. Zitnick, "Microsoft COCO: Common objects in context," in Proc. Eur. Conf. Comput. Vis. (ECCV), 2014, pp. 740–755, doi: 10.1007/978-3-319-10602-1_48.',
    "dataset": 'testcasque, "PPE Detection (ppe-detection-qlq3d)," Roboflow Universe, dataset version 1, CC BY 4.0, exported Oct. 19, 2024. [Online]. Available: https://universe.roboflow.com/testcasque/ppe-detection-qlq3d',
    "dfire": 'P. V. A. B. de Venâncio, A. C. Lisboa, and A. V. Barbosa, "An automatic fire detection system based on deep convolutional neural networks for low-power, resource-constrained devices," Neural Comput. Appl., vol. 34, no. 18, pp. 15349–15368, 2022, doi: 10.1007/s00521-022-07467-z.',
    "esp32": f'Espressif Systems, "ESP32 Technical Reference Manual." [Online]. Available: https://www.espressif.com/sites/default/files/documentation/esp32_technical_reference_manual_en.pdf. {ACCESSED}',
    "mq2": f'Hanwei Electronics, "MQ-2 Semiconductor Sensor for Combustible Gas: Technical Data." [Online]. Available: https://www.pololu.com/file/0J309/MQ2.pdf. {ACCESSED}',
    "lora": f'Semtech, "LoRa and LoRaWAN: A Technical Overview." [Online]. Available: https://lora-developers.semtech.com/. {ACCESSED}',
    "mosquitto": 'R. A. Light, "Mosquitto: server and client implementation of the MQTT protocol," J. Open Source Softw., vol. 2, no. 13, art. no. 265, 2017, doi: 10.21105/joss.00265.',
    "drf": 'Encode OSS, "Django REST framework," version 3.17.1, 2026. [Online]. Available: https://www.django-rest-framework.org/',
    "channels": 'Django Software Foundation, "Channels," version 4.3.2, 2026. [Online]. Available: https://channels.readthedocs.io/',
    "fcm": f'Google, "Firebase Cloud Messaging." [Online]. Available: https://firebase.google.com/docs/cloud-messaging. {ACCESSED}',
    "leaflet": 'Leaflet, "Leaflet: an open-source JavaScript library for interactive maps," version 1.9.4, 2023. [Online]. Available: https://leafletjs.com/',
    "reactnative": 'Meta Platforms, "React Native," version 0.88, 2026. [Online]. Available: https://reactnative.dev/',
    "expo": 'Expo, "Expo SDK 58," 2026. [Online]. Available: https://docs.expo.dev/',
}

# ---------------------------------------------------------------- Chapter 3
# 3.2.2 replaces V7's list, whose items were run together; Sections 3.8 and
# 3.9 and the design revisions (3.10) are inserted before V7's 3.8
# Limitations, which becomes 3.11. Their
# tables and figures follow Table 3.2 and Figure 3.8, so nothing earlier in
# the chapter is renumbered.

DATA_FLOW_322 = [
    ("p", "Data moves through the tiers in three flows. Confirmed camera events carry the worker's badge and an evidence frame; vest positions and SOS presses arrive over HTTP or MQTT; and configuration (zones, cameras, rules, permits and shifts) goes from the clients to the database, which the cameras poll. Figure 3.4 shows them as a Level-1 data flow diagram and Section 3.9 gives the Level-0 diagram."),
]

LIMITATIONS_HEADING = ("3.8 Limitations", "3.11 Limitations")

# V7's Figures 3.1-3.8 were placed at a different aspect ratio than their
# images and printed stretched; they are redrawn by make_figures.py.
# (caption, file in docs/figures, width in inches, paragraph it follows:
# a prefix of the paragraph that refers to it, or the previous caption).
CHAPTER_3_FIGURES = [
    ("Figure 3.1: Use Case Diagram", "fig_use_case.png", 5.6, "On the site itself, cameras run"),
    ("Figure 3.2: System Context Diagram", "fig_system_context.png", 6.0, "Figure 3.1: Use Case Diagram"),
    ("Figure 3.3: Three-Tier System Architecture", "fig_three_tier.png", 6.0, "Figure 3.3 shows the three tiers"),
    ("Figure 3.4: Level-1 Data Flow Diagram", "fig_dfd_level1.png", 6.0, "Data moves through the tiers in three flows"),
    ("Figure 3.5: Workforce Activity Monitoring Pipeline", "fig_activity_pipeline.png", 6.0, "All activity data is stored in PostgreSQL"),
    ("Figure 3.6: Smart Vest and Gas Monitor Block Diagram", "fig_vest_block.png", 6.0, "For areas outside camera coverage"),
    ("Figure 3.7: SOS and Location Alert Flowchart", "fig_sos_flowchart.png", 5.8, "By keeping the vest hardware minimal"),
    ("Figure 3.8: Mobile Application Screen Wireframes", "fig_mobile_wireframes.png", 6.0, "For users with Admin role privileges"),
]

# Captions that changed since V7, by new caption: V7's caption finds the picture to replace.
V7_FIGURE_CAPTIONS = {"Figure 3.6: Smart Vest and Gas Monitor Block Diagram": "Figure 3.6: Smart Vest Block Diagram"}

# Section 3.2 opened with Figure 3.3 and no text, so nothing referred to it first.
ARCHITECTURE_INTRO = ("3.2 Architecture", "Figure 3.3 shows the three tiers of the design and the components in each, which Section 3.2.1 describes.")

# (prefix of the paragraph, sentence appended): each figure is referred to
# before it appears.
# Each figure is referred to in the text before it appears; the
# condensed Chapter 1-3 paragraphs carry those references themselves.
FIGURE_REFERENCES = []

# Moved from before Section 3.4.2 to follow the block diagram it describes.
# Headings renamed in place, keeping their formatting: (old, new).
HEADING_RENAMES = [("3.4.3 LoRa Communication Layer", "3.4.3 Vest Communication Layer")]

VEST_POWER_PARAGRAPH = "A USB power bank powers the vest"

TABLE_33 = [
    ("Interface", "Type", "Requirement"),
    ("Camera to edge computer", "Hardware", "IP camera over RTSP or HTTP, or a USB camera, placed so badges (60 mm) are readable; tested at 1280×720"),
    ("Edge computer", "Hardware", "GPU able to run all detectors at 10 FPS or more (NFR-04)"),
    ("Vest to API", "Hardware", "ESP32 with GPS (UART; designed, not fitted in the prototype) and SOS button (GPIO), over Wi-Fi (Tables 4.2 and 4.3)"),
    ("Gas monitor to API", "Hardware", "ESP32 with an MQ-2 gas sensor (ADC), fixed in a zone, over Wi-Fi (Tables 4.2 and 4.3)"),
    ("Camera and gateway to API", "Software", "JSON over HTTP (HTTPS on a site network) with a device token, Authorization: Device <key>, one per camera or gateway"),
    ("Gateway to broker", "Software", "MQTT topics sitesafe/vest/<id>/telemetry and /sos on Mosquitto"),
    ("Clients to API", "Software", "REST with a 30-minute JWT renewed by a refresh token; WebSocket /ws/dashboard/ with the same token"),
    ("Backend to services", "Software", "PostgreSQL 14 or later; Redis channel layer; Node.js report service; Firebase Cloud Messaging and SMTP"),
    ("Users", "Software", "Current desktop browser for the command centre; Android or iOS phone (Expo) for the mobile app"),
]

TABLE_34 = [
    ("ID", "Requirement", "Pri."),
    ('FR-01', 'Sign in with e-mail and password; sessions renew silently', 'M'),
    ('FR-02', 'Admin, Safety Officer and Viewer roles enforced by the API', 'M'),
    ('FR-03', 'Interface offers only actions the role permits', 'S'),
    ('FR-04', 'Detect missing PPE (10 classes) from a camera', 'M'),
    ('FR-05', 'One alert per person per violation episode', 'M'),
    ('FR-06', 'Detect falls from camera pose', 'M'),
    ('FR-07', 'Warn when a worker is too close to a vehicle', 'M'),
    ('FR-08', 'Detect prolonged inactivity with a dashboard-set timeout', 'M'),
    ('FR-09', 'Fire and smoke detection governed by hot-work permits and zone tags', 'M'),
    ('FR-10', 'Identify workers by the QR badge on the helmet', 'M'),
    ('FR-11', 'Camera events reach the API reliably', 'M'),
    ('FR-12', 'Only authorised devices submit data', 'M'),
    ('FR-13', 'Live updates for every alert, vest and worker change', 'M'),
    ('FR-14', 'WebSocket requires a valid user token and allowed origin', 'M'),
    ('FR-15', 'Alert rules (enable, threshold, notify, roles) change behaviour', 'M'),
    ('FR-16', 'Push notifications to subscribed users', 'S'),
    ('FR-17', 'E-mail notifications', 'S'),
    ('FR-18', 'Register, edit and deactivate workers in the interface', 'M'),
    ('FR-19', 'Zones with polygon boundaries and assigned cameras', 'M'),
    ('FR-20', 'Automatic restricted-zone breach and over-occupancy alerts', 'M'),
    ('FR-21', 'Smart Vest (GPS position, SOS button) and fixed zone gas monitors over Wi-Fi', 'M'),
    ('FR-22', 'Vest telemetry is validated', 'M'),
    ('FR-23', 'Vest offline detection', 'S'),
    ('FR-24', 'Activity history: check-in, check-out, idle, breaks', 'M'),
    ('FR-25', 'Incident list, detail, resolve and CSV export', 'M'),
    ('FR-26', 'Dashboard shows recorded data only', 'M'),
    ('FR-27', 'Incident and safety-performance reports in DOCX and PDF', 'M'),
    ('FR-28', 'Mobile app: alerts, resolve, workers, site map, cameras, push', 'M'),
    ('FR-35', 'Mobile administration: alert rules, routing, permits, shifts, worker activity', 'M'),
    ('FR-36', 'Shift schedules set when routine compliance alerts are raised', 'S'),
    ('FR-37', 'Zone utilisation heat map and shift summaries', 'S'),
    ('FR-29', 'Alert evidence: snapshot, confidence, model version', 'S'),
    ('FR-30', 'Live camera grid for monitoring', 'S'),
    ('FR-31', 'Locate workers and count people per zone by camera', 'S'),
    ('FR-32', 'Danger areas drawn on the camera picture', 'S'),
    ('FR-33', 'Cameras on the site map', 'S'),
    ('FR-34', 'Evidence snapshots in reports', 'S'),
]

# Acceptance criteria (team proposals), shown with their evidence in Table IV.1.
FR_CRITERIA = {
    'FR-01': 'Expired access token renews; revoked refresh token returns to sign-in',
    'FR-02': 'Every forbidden action returns 403; its permitted counterpart succeeds',
    'FR-03': 'Viewer sees no resolve, edit or generate controls',
    'FR-04': 'Event precision ≥ 90% and episode recall ≥ 85% on a sealed target-camera set',
    'FR-05': 'Two people give two alerts; a one-frame flicker gives none',
    'FR-06': 'Fall and hard-negative videos meet the AI event targets',
    'FR-07': 'One alert per person per encounter; threshold evaluated on video',
    'FR-08': 'A changed rule changes the camera timeout within 60 s',
    'FR-09': 'Fixture videos pass; a permitted fire is logged LOW without push, never dropped; a growing fire is CRITICAL',
    'FR-10': 'Association, unknown and wrong-person rates measured at stated distance and light',
    'FR-11': '100 events queued in a 5-minute outage arrive exactly once',
    'FR-12': 'Anonymous, revoked, wrong-kind or wrong-camera tokens are rejected',
    'FR-13': 'Two sessions converge after create, resolve, SOS and reconnect',
    'FR-14': 'Missing, bad or expired token closes with code 4401',
    'FR-15': 'A disabled type stores nothing; SOS, FIRE and GAS cannot be disabled; only routed roles are notified',
    'FR-16': 'An Android phone receives a push; tapping opens the alert',
    'FR-17': 'Mail reaches opted-in users when the rule enables it',
    'FR-18': 'All three work in the browser; one vest per worker',
    'FR-19': 'Invalid geometry rejected; boundary drawn on a map',
    'FR-20': 'One ZONE_BREACH per unassigned or unidentified entry, or excess occupancy',
    'FR-21': 'A physical SOS and a gas leak reach the dashboard; delay measured; a gas alert names the zone',
    'FR-22': 'Out-of-range coordinates or battery return 400',
    'FR-23': 'A vest silent for 120 s is shown offline',
    'FR-24': 'Recorded automatically and reconciled with annotated scenarios',
    'FR-25': 'Resolution is broadcast; filters cover every alert type',
    'FR-26': 'Every figure reconciles to the API',
    'FR-27': 'Fixtures reconcile exactly; no unsupported percentages',
    'FR-28': 'An Android build receives a push and resolves an alert seen on the web',
    'FR-35': 'A change made on the phone is applied by the server and seen on the web; Officers and Viewers get only their permitted screens',
    'FR-36': 'Outside every shift, PPE, proximity and inactivity events are not stored; safety-critical alerts always are',
    'FR-37': 'Worker-minutes per zone and per shift reconcile with the timelines',
    'FR-29': 'Each AI alert is traceable to its frame and model',
    'FR-30': 'Running cameras appear live to Safety Officers and Admins within seconds; Viewers see no video',
    'FR-31': "A badge read places the worker in the camera's zone; overlapping cameras never double-count",
    'FR-32': 'A person inside an active area for 1 s raises one alert; walking past raises none',
    'FR-33': 'Placed cameras show their coverage and live, offline or alerting state',
    'FR-34': 'Reports show captioned frames of the most severe incidents and state what is missing',
}

TABLE_35 = [
    ("Use case (Figure 3.1)", "Actors", "Description", "FRs"),
    ("UC-1 Wear QR-tagged helmet", "Worker", "Wears the badge so cameras can attribute events", "FR-10"),
    ("UC-2 Trigger SOS alert", "Worker", "Presses the vest SOS button (Table 3.7)", "FR-20–23"),
    ("UC-3 Detect PPE violations", "IP Camera, Safety Officer", "Camera raises a violation; officer responds (Table 3.6)", "FR-04, 05, 29"),
    ("UC-4 Identify workers via QR", "IP Camera", "Badge decoded and linked to the person", "FR-10"),
    ("UC-5 Monitor zone breaches", "Safety Officer, Admin", "Restricted entry, over-occupancy or danger-area entry", "FR-19, 20, 31, 32"),
    ("UC-6 Track workforce activity", "Safety Officer", "Attendance, idle time, breaks, shift summaries", "FR-08, 24, 36, 37"),
    ("UC-7 View dashboard and alerts", "Safety Officer, Admin", "Live alerts, cameras and map on both clients; reports on the web", "FR-13, 25–28, 30, 33, 34"),
    ("UC-8 Configure alert thresholds", "Admin", "Rules, routing, permits and shifts on web or phone", "FR-15, 35, 36"),
]

TABLE_36 = [
    ("Field", "UC-3 Detect PPE Violations"),
    ("Scope and level", "Site-Safe system; user goal"),
    ("Primary actor", "IP Camera (initiates); Safety Officer (responds)"),
    ("Stakeholders", "Safety Officer: a prompt alert naming the worker. Worker: no false accusation, images kept no longer than needed. Management: an auditable record."),
    ("Preconditions", "The camera has a device token and is assigned to a zone; the PPE rule is enabled; the officer is signed in."),
    ("Success guarantee", "One alert per person per episode is stored with type, severity, camera, zone, worker if identified, confidence, model version and snapshot, shown live, and its resolution recorded."),
    ("Main success scenario", "1. The pipeline detects a missing-PPE box on a person. 2. The episode persists for 1 s in at least 3 frames. 3. The person's badge is read and the evidence attached. 4. The event is queued and posted. 5. The server checks the token and rule and stores the alert once. 6. Dashboard and app show it; push and e-mail follow the rule. 7. The officer reviews the snapshot, acts and resolves it. 8. Every session shows it resolved."),
    ("Extensions", "2a. Shorter flicker: no alert. 3a. Badge unreadable or ambiguous: the alert is stored as not identified. 4a. Server unreachable: the event stays in the outbox and is retried until stored once. 5a. Rule disabled: reply 202, nothing stored. Fall, proximity, inactivity and fire follow the same path with their own confirmation; fire severity depends on hot-work permits."),
    ("Special requirements", "NFR-01 latency, NFR-02 outage tolerance, NFR-03 security; snapshots of at most 512 KB, deleted after 30 days."),
]

TABLE_37 = [
    ("Field", "UC-2 Trigger SOS Alert"),
    ("Scope and level", "Site-Safe system; user goal"),
    ("Primary actor", "Worker; supporting actor: the Smart Vest"),
    ("Stakeholders", "Worker: help arrives quickly at the right place. Safety Officer: one clear alert with a position."),
    ("Preconditions", "The vest is registered and assigned to the worker and has a device token."),
    ("Success guarantee", "One CRITICAL SOS alert with the worker and the vest's last reported position is stored, shown live and notified; the worker is checked in."),
    ("Main success scenario", "1. The worker presses SOS. 2. The vest sends position, SOS state and its press count through the gateway (HTTP or MQTT). 3. The server validates it, updates the position and finds the zone. 4. On a new press it raises the alert unless one is open. 5. The map and app show the alert and location; notifications are sent. 6. The officer responds and resolves it."),
    ("Extensions", "1a. Button held: no repeat alert. 1b. Held again for 3 s: the alert is resolved as cancelled by the wearer. 1c. Pressed again after the officer resolved it: a new alert. 3a. Invalid payload: rejected with 400. 3b. Restricted zone: a ZONE_BREACH is also raised. Vest silent for 120 s: shown offline. Simulator token: alert labelled SIMULATED and excluded from reports."),
    ("Special requirements", "Position comes from the vest's GPS fix, or from its configured location when it has none, shown as configured rather than measured (FR-21)."),
]

TABLE_38 = [
    ("ID", "Category", "Requirement", "Target (proposed)"),
    ("NFR-01", "Performance", "Event-to-dashboard latency", "95th percentile ≤ 2 s on a local network"),
    ("NFR-02", "Reliability", "Outage tolerance", "No lost or duplicated events across a 5-minute API outage and sender restart"),
    ("NFR-03", "Security", "Producer security", "No anonymous write endpoint; no credentials in source code"),
    ("NFR-04", "Performance", "Inference throughput", "≥ 10 FPS with all detectors on the demonstration machine"),
    ("NFR-05", "Reliability", "Soak", "2-hour full-stack run with a controlled disconnect"),
    ("NFR-06", "Portability", "Reproducible setup", "A fresh machine reaches a working demonstration from the README"),
    ("NFR-07", "Maintainability", "Quality gate", "All test suites pass; frontend builds and lints clean"),
]

TABLE_39 = [
    ("Resource", "Used in the prototype", "Justification"),
    ("Development and edge computer", "Apple M4 laptop, 16 GB, built-in GPU", "Runs all detectors at 16 FPS (NFR-04)"),
    ("Training GPU", "Google Colab and Kaggle, Tesla T4", "Training exceeded the laptop's memory"),
    ("Cameras", "Webcam, phone IP-camera app, recorded test videos", "Same code path as site RTSP cameras"),
    ("Phone", "Android phone (push test pending)", "Push needs a device build"),
    ("Smart Vest and gas monitor parts", "ESP32 DevKit, SOS button, MQ-2, resistors, breadboard [cost: to be entered by the team]", "One bench board runs both roles; no GPS module (Section 3.10)"),
    ("Software and data", "Open-source stack (Table 4.1); CC BY 4.0 dataset", "No licence cost; reuse with attribution"),
    ("Human effort", "Three members over two semesters", "[Task division and person-months to be completed by the team]"),
]

TABLE_310 = [
    ("Aspect", "Assessment"),
    ("Technical", "Feasible: mature open-source frameworks, 16 FPS for all detectors on a laptop GPU, 651 passing tests. The open risk is detecting missing equipment (Section 5.5)."),
    ("Operational", "Feasible: officers keep their role, workers need only a paper badge, zones are drawn on a map; cameras must be placed so badges are readable."),
    ("Economic", "Low cost: open-source software, reusable IP cameras, paper badges; the main expense is an edge GPU computer per site."),
    ("Legal and ethical", "Needs worker consent and signage. Badges carry a random code, snapshots are visible only to signed-in users and deleted after 30 days, and the officer, not the system, decides."),
    ("Health, safety and society", "Aims to prevent injuries (SDG 3 and 8); missed detections remain possible, so it supplements supervision."),
    ("Environmental", "Runs on existing hardware; consumables are paper badges and vest batteries."),
]

TABLE_311 = [
    ("Area", "Proposal (semester 7)", "As designed and built", "Reason"),
    ("Edge computer", "Raspberry Pi 5 or Jetson", "Laptop GPU (Apple M4)", "All detectors had to run at 10 FPS or more; the laptop reached 16 (Table 5.5)"),
    ("PPE classes", "11 classes", "10: five items, worn and missing", "The classes of the adopted dataset"),
    ("Vehicle classes", "Cranes, dump trucks, forklifts, bulldozers", "COCO road vehicles; crane radius as a danger area", "No labelled construction-plant dataset was available"),
    ("Vest radio", "LoRa at 433 MHz", "Wi-Fi, plus an MQTT gateway path", "The site is within Wi-Fi range; LoRa remains the large-site upgrade"),
    ("Vest location", "NEO-6M GPS", "Supported in firmware and API; receiver not fitted, configured location reported", "Module not obtained; positions outside camera view not demonstrated"),
    ("Gas sensing", "Not proposed", "Fixed MQ-2 monitor per zone", "A gas hazard belongs to a place"),
    ("Background jobs", "Celery with Redis", "After-commit threads, Node.js report service, presence monitor", "Fewer moving parts for one site"),
    ("iOS push", "FCM on Android and iOS", "Android push; iOS over the live connection", "iOS push needs a paid Apple developer account"),
]

CHAPTER_3_ADDITIONS = [
    ("h2", "3.8 Requirements Specification"),
    ("h3", "3.8.1 Interface Requirements"),
    ("p", "Cameras, vests and gas monitors never sign in as users. Each authenticates with a device token limited to its own kind of data and sends JSON over HTTP or MQTT, while people use REST with renewable JWTs and a WebSocket. Table 3.3 lists every hardware and software interface."),
    ("table", "Table 3.3: Interface Requirements", TABLE_33, [1.6, 0.8, 3.6], 8.5),
    ("h3", "3.8.2 Functional Requirements"),
    ("p", "Table 3.4 lists the functional requirements with their priority (M for must, S for should). Each has an acceptance criterion proposed by the team, given with its evidence in Table 5.2."),
    ("table", "Table 3.4: Functional Requirements", TABLE_34, [0.6, 4.9, 0.5], 8),
    ("h3", "3.8.3 Use Cases"),
    ("p", "Table 3.5 describes the use cases of Figure 3.1. Detecting a PPE violation, which every camera hazard follows, and triggering an SOS cross several components and have failure paths, so we wrote them as full-dress use cases (Tables 3.6 and 3.7)."),
    ("table", "Table 3.5: Use Case Descriptions", TABLE_35, [1.65, 1.2, 2.25, 0.9], 8),
    ("table", "Table 3.6: Full-Dress Use Case: Detect PPE Violations", TABLE_36, [1.3, 4.7], 8),
    ("table", "Table 3.7: Full-Dress Use Case: Trigger SOS Alert", TABLE_37, [1.3, 4.7], 8),
    ("h3", "3.8.4 Non-Functional Requirements"),
    ("p", "Table 3.8 lists the non-functional requirements, and Section 5.6 reports how they were measured."),
    ("table", "Table 3.8: Non-Functional Requirements", TABLE_38, [0.7, 1.1, 1.5, 2.7], 8.5),
    ("h3", "3.8.5 Resource Requirements"),
    ("p", "Table 3.9 lists the resources used. The software and dataset have no licence cost and the team already owned the computers and phone, so the only purchase was the parts for the vest and gas monitor."),
    ("table", "Table 3.9: Resource Requirements", TABLE_39, [1.45, 2.05, 2.5], 8.5),
    ("h3", "3.8.6 Database Requirements"),
    ("p", "PostgreSQL stores each camera event once, under its event identifier, and every alert with its worker, zone, permit, model version and snapshot. Attendance is recorded at the time of the event, so late deliveries merge into the right session, and only a hash of each device key is kept. Snapshots are deleted after the retention period, but their alerts remain (Figure 4.2)."),
    ("h3", "3.8.7 Project Feasibility"),
    ("p", "Table 3.10 assesses the system's feasibility from technical, operational, economic, legal, ethical, social and environmental points of view."),
    ("table", "Table 3.10: Feasibility Assessment", TABLE_310, [1.3, 4.7], 8.5),
    ("h2", "3.9 System Workflow"),
    ("p", "Figure 3.9 follows the workflow from site set-up to the compliance report. An administrator registers workers and prints their badges, draws zones, assigns cameras and sets rules and shifts, and officers issue hot-work permits. Each camera then confirms hazards and posts them through its outbox with badge, confidence, model version and snapshot. The backend authenticates the device and drops alert types whose rule is off or, for routine compliance alerts, that fall outside every shift. It sets fire severity from permits, tags and growth and stores the alert once. After commit the alert appears on both clients and is notified; the officer reviews and resolves it, and the records feed timelines and reports. Vest telemetry joins at validation (Section 4.9)."),
    ("fig", "fig_activity_workflow.png", 5.6, "Figure 3.9: System Workflow Activity Diagram"),
    ("p", "Figure 3.10 is the Level-0 data flow diagram: the whole system as one process exchanging data with its external entities, broken down further in Figure 3.4."),
    ("fig", "fig_dfd_level0.png", 6.0, "Figure 3.10: Level-0 Data Flow Diagram"),
    ("h2", "3.10 Design Revisions Since the Proposal"),
    ("p", "The design described above is the one we implemented. Table 3.11 lists where it departs from the semester-7 proposal and why, and the rest of the report describes the revised design."),
    ("table", "Table 3.11: Design Revisions Since the Proposal", TABLE_311, [1.15, 1.45, 1.45, 1.95], 8),
]

# ---------------------------------------------------------------- Front matter
# Blank pages from SOP Appendix G, between the abstract and the contents.
# Blanks are left for the committee, signatures and the Turnitin result.

PROJECT_TITLE = "Site-Safe: A Digital Ecosystem for Autonomous Construction Safety"
STUDENTS = ("Muhammad Hamza", "Hamza Hussain", "Hanan Saeed")
SUPERVISOR = "Muhammad Yousif"
BLANK = "____________________"
SHORT_BLANK = "______________"

# ("title" | "heading" | "p" | "line" (left, right) | "right" | "gap", ...)
FRONT_PAGES = [
    [
        ("title", "CERTIFICATE"),
        ("right", f"Dated: {BLANK}"),
        ("heading", "Final Approval"),
        ("p", f"It is certified that the project report titled “{PROJECT_TITLE}”, submitted by {STUDENTS[0]}, {STUDENTS[1]} and {STUDENTS[2]} for the partial fulfillment of the requirement of the Bachelor’s Degree in Computer Science, is approved."),
        ("gap",),
        ("heading", "COMMITTEE"),
        ("line", f"Dean (Engineering & Computing): {SHORT_BLANK}", f"Signature: {SHORT_BLANK}"),
        ("line", f"Head of Department, Computer Science: {SHORT_BLANK}", f"Signature: {SHORT_BLANK}"),
        ("line", f"Project Coordinator: {SHORT_BLANK}", f"Signature: {SHORT_BLANK}"),
        ("line", f"Supervisor: {SUPERVISOR}", f"Signature: {SHORT_BLANK}"),
    ],
    [
        ("title", "DECLARATION"),
        ("p", "We hereby declare that our dissertation is entirely our own work and genuine and original. We understand that in case of discovery of any PLAGIARISM at any stage, our group will be assigned an F (FAIL) grade and it may result in withdrawal of our Bachelor’s degree."),
        ("gap",),
        ("p", "Group members:"),
        ("line", "Name", "Signature"),
        *[("line", name, BLANK) for name in STUDENTS],
    ],
    [
        ("title", "PLAGIARISM CERTIFICATE"),
        ("p", f"This is to certify that the project entitled “{PROJECT_TITLE}”, which is being submitted herewith for the award of the Degree of Bachelor’s in Computer Science, is the result of the original work by {STUDENTS[0]}, {STUDENTS[1]} and {STUDENTS[2]} under my supervision and guidance. The work embodied in this project has not been done earlier as the basis for the award of any degree or comparable certificate or similar title by any other diploma or examining body or university, to the best of my knowledge and belief."),
        ("gap",),
        ("line", "Turnitin similarity index:", "______ %"),
        ("line", "Internet sources:", "______ %"),
        ("line", "Publications:", "______ %"),
        ("line", "Student papers:", "______ %"),
        ("gap",),
        ("line", f"Date: {BLANK}", f"{SUPERVISOR} (Supervisor)"),
    ],
    [
        ("title", "TURNITIN ORIGINALITY REPORT"),
        ("p", f"{PROJECT_TITLE} [BSCS] by {STUDENTS[0]}, {STUDENTS[1]} and {STUDENTS[2]}, from {SUPERVISOR}."),
        ("line", f"Processed on: {BLANK}", f"ID: {BLANK}"),
        ("line", f"Word count: {BLANK}", "Similarity index: ______ %"),
        ("gap",),
        ("p", "[Insert the Turnitin originality report pages here.]"),
    ],
]

# ---------------------------------------------------------------- Chapter 4

TABLE_41 = [
    ("Tool / Platform", "Version", "Purpose"),
    ("Python", "3.14.3", "Backend, camera pipeline and measurement tools"),
    ("Django / Django REST Framework", "6.0.4 / 3.17.1", "REST API, permissions and serializers"),
    ("Django Channels / Daphne", "4.3.2 / 4.2.3", "WebSocket delivery; ASGI server for REST and WebSocket"),
    ("PostgreSQL", "18.3", "Development and measurement database; backend tests also run on SQLite"),
    ("Redis", "7 (container image)", "Channel layer between backend processes in the compose deployment"),
    ("Eclipse Mosquitto / paho-mqtt", "2 (container image) / 1.6.1", "Vest gateway messages read by the MQTT consumer"),
    ("Ultralytics / PyTorch / OpenCV", "8.4.41 / 2.11.0 / 4.13.0", "Detection, pose estimation and QR decoding"),
    ("Node.js / Express", "25.8.1 / 5.2.1", "Report service runtime"),
    ("docx / pdfkit", "9.7.1 / 0.20.2", "DOCX and PDF report rendering"),
    ("React / Vite / Tailwind CSS", "19.2.8 / 8.2.2 / 4.3.3", "Web command centre"),
    ("Leaflet / react-leaflet", "1.9.4 / 5.0.0", "Site map and zone editor (OpenStreetMap tiles)"),
    ("Expo SDK / React Native", "58.0.12 / 0.88.0", "Mobile application"),
    ("react-native-webview / react-native-svg", "14.0.1 / 15.16.0", "Mobile site map (Leaflet) and danger-area outlines"),
    ("Docker Compose / GitHub Actions", "Written, not yet run", "Eight-service deployment; CI running every test suite"),
    ("Git", "2.53.0", "Version control"),
]

TABLE_42 = [
    ("Component", "Model", "Range", "Accuracy", "Interface"),
    ("Controller", "ESP32 DevKit, 30-pin (ESP32-D0WD-V3)", "Wi-Fi 2.4 GHz", "N/A", "USB, GPIO"),
    ("GPS (not fitted)", "NEO-6M", "Worldwide", "2.5 m CEP", "UART"),
    ("Gas sensor (gas monitor)", "MQ-2", "300–10,000 ppm", "Uncalibrated estimate", "Analogue (ADC)"),
    ("SOS Button (vest)", "Tactile Switch", "N/A", "N/A", "GPIO"),
    ("Power", "Vest: USB power bank; monitor: 5 V charger", "5 V", "N/A", "USB"),
]

TABLE_43 = [
    ("GPIO Pin", "Connected To", "Protocol", "Notes"),
    ("GPIO 16 (RX2)", "NEO-6M TX", "UART", "9600 baud; GPS not fitted"),
    ("GPIO 17 (TX2)", "NEO-6M RX", "UART", "9600 baud; optional"),
    ("GPIO 34", "MQ-2 AO (gas monitor)", "Analogue", "Through two 22 kΩ resistors (5 V to at most 2.5 V)"),
    ("GPIO 27", "SOS Button (vest)", "Digital", "To GND, internal pull-up"),
    ("GPIO 2", "On-board LED", "Digital", "On during SOS"),
    ("VIN", "MQ-2 VCC (gas monitor)", "Power", "5 V heater supply"),
]

TABLE_44 = [
    ("Split", "Images", "Percentage", "Purpose"),
    ("Training", "3,597", "70%", "Model weight optimization"),
    ("Validation", "1,026", "20%", "Early stopping and model selection"),
    ("Test", "517", "10%", "Final performance evaluation"),
]

TABLE_45 = [
    ("Parameter", "Value", "Rationale"),
    ("Base model", "YOLO11-m (medium), COCO-pretrained", "Larger capacity than the earlier nano baseline"),
    ("Input resolution", "640 × 640", "Standard Ultralytics training resolution"),
    ("Batch size", "16", "Fits the T4's memory at 640 px"),
    ("Epochs", "150 budget, early stopping (patience 25)", "Training stops once validation mAP has not improved for 25 epochs"),
    ("Optimizer", "AdamW", "Weight decay handling"),
    ("Learning rate", "0.001, linear decay to 1% (lrf 0.01)", "Cosine schedule disabled for this run"),
    ("Augmentation", "Mosaic, flip, HSV, scale (defaults)", "Mosaic disabled for the final 10 epochs"),
    ("Seed", "42, deterministic", "Repeatable run"),
    ("Confidence threshold", "0.15", "Runtime candidate threshold; not yet calibrated per class"),
    ("NMS IoU threshold", "0.7", "Ultralytics default"),
]

TABLE_46 = [
    ("Class", "Precision", "Recall", "mAP@0.5"),
    ("helmet", "0.893", "0.959", "0.958"),
    ("no-helmet", "0.249", "0.714", "0.309"),
    ("vest", "0.853", "0.954", "0.962"),
    ("no-vest", "0.578", "0.879", "0.782"),
    ("boots", "0.845", "0.998", "0.977"),
    ("no-boots", "0.127", "0.596", "0.130"),
    ("gloves", "0.222", "0.316", "0.276"),
    ("no-gloves", "0.109", "0.323", "0.062"),
    ("goggles", "0.470", "0.793", "0.635"),
    ("no-goggles", "0.321", "0.750", "0.530"),
    ("all classes", "0.467", "0.728", "0.562"),
]

TABLE_47 = [
    ("Endpoint", "Method", "Description"),
    ("/api/token/, /api/token/refresh/", "POST", "Sign in; renew the access token"),
    ("/api/v1/profile/, /api/v1/profile/change-password/", "GET/PATCH, POST", "Signed-in user's profile and password"),
    ("/api/dashboard/stats/", "GET", "Counts and charts from stored records"),
    ("/api/alerts/", "GET/POST", "List or create alerts (date range, type, status, camera and newest-N filters)"),
    ("/api/alerts/{id}/, /api/alerts/{id}/resolve/", "GET/PATCH, POST", "Read, update or resolve one alert"),
    ("/api/alerts/{id}/snapshot/", "GET", "Evidence frame of a camera alert; signed-in users only"),
    ("/api/alerts/simulate/", "POST", "Create a simulated alert (labelled)"),
    ("/api/v1/camera-events/", "POST", "Camera event with event_id; device token"),
    ("/api/v1/camera-activity/", "POST", "Badge sightings and idle start/end; device token"),
    ("/api/v1/camera-config/", "GET", "Alert rules and danger areas for this camera; device token"),
    ("/api/v1/camera-frames/ (+ /latest/)", "POST, GET", "Live-view JPEG from a camera (device token); latest frame for officers"),
    ("/api/v1/camera-counts/", "POST", "People in a camera's view, for zone head counts; device token"),
    ("/api/v1/cameras/, /api/v1/camera-map/ (+ /{id}/)", "GET, GET/PUT/DELETE", "Cameras with live status; site-map rows and Admin placement"),
    ("/api/v1/camera-areas/", "GET/POST/PATCH/DELETE", "Danger areas on camera pictures; Admins write"),
    ("/api/alerts/ingest/", "POST", "Legacy edge ingest; device token"),
    ("/api/workers/, /api/workers/{id}/", "GET/POST, GET/PUT/PATCH/DELETE", "Worker registry and vest assignment"),
    ("/api/workers/{id}/badge/", "GET/POST", "Read or reissue a worker's QR badge"),
    ("/api/v1/vests/, /api/v1/vests/{id}/", "GET/POST, GET/PUT/PATCH/DELETE", "Smart Vest records"),
    ("/api/v1/vests/telemetry/", "POST", "GPS, battery and SOS telemetry; vest or gateway token"),
    ("/api/v1/gas-monitors/ (+ /{id}/)", "GET/POST, GET/PATCH/DELETE", "Gas monitor registry: zone and map position"),
    ("/api/v1/gas-monitors/telemetry/", "POST", "Gas monitor reading; gas monitor token"),
    ("/api/v1/activity/ (+ /timeline/, /daily/, /summary/)", "GET", "Activity records, per-worker timelines with breaks and daily totals"),
    ("/api/v1/activity/zone-utilisation/", "GET", "Worker-minutes per zone over a period (heat map)"),
    ("/api/v1/shifts/ (+ /summary/)", "GET/POST/PUT/PATCH/DELETE, GET", "Shift schedules (Admins write); per-run shift summaries"),
    ("/api/v1/detections/", "GET/POST", "Detection records"),
    ("/api/v1/alert-config/", "GET/POST/PUT/PATCH/DELETE", "Alert rules: enabled, threshold, channels and notified roles"),
    ("/api/v1/zones/ (+ /{id}/workers/, /{id}/check_point/)", "GET/POST/PUT/PATCH/DELETE", "Zones, assigned workers, point-in-zone test"),
    ("/api/v1/hot-work-permits/ (+ /{id}/revoke/)", "GET/POST/PUT/PATCH/DELETE", "Hot-work permits and revocation"),
    ("/api/v1/fcm-tokens/, /api/v1/fcm-tokens/{token}/", "POST, DELETE", "Register or remove a phone's push token"),
    ("/api/v1/reports/ (+ /generate/, /{id}/download/)", "GET, POST, GET", "List, generate (DOCX or PDF) and download reports"),
    ("/ws/dashboard/?token=<JWT>", "WebSocket", "Live alert, vest, gas monitor, worker, zone and camera events"),
    ("/ws/cameras/?token=<JWT>", "WebSocket", "Live camera frames for Safety Officers and Admins"),
]

TABLE_48 = [
    ("Table", "Key fields", "Relations / notes"),
    ("users", "id, email, full_name, role, is_active", "Roles: Admin, Safety Officer, Viewer"),
    ("service_tokens", "id, name, kind, key_hash, camera_ids, is_simulator, is_active", "Device tokens; only a hash of the key is stored"),
    ("workers", "id, name, role, zone_id, badge_code, last_seen_at, location_zone_id, location_at, is_active", "FK zones; badge_code is unique (QR payload); last located zone"),
    ("smart_vests", "id, vest_id, worker_id, battery_level, latitude, longitude, sos_active, sos_presses, last_seen", "One-to-one with workers; battery unknown until reported"),
    ("gas_monitors", "id, monitor_id, name, zone_id, latitude, longitude, gas_ppm, is_online, last_seen", "FK zones; its GAS alerts name the zone"),
    ("zones", "id, name, risk_level, boundaries, camera_ids, max_occupancy, camera_views_overlap, hot_work_allowed", "Polygon boundaries and camera assignment (JSON); capacity state; hot-work tag"),
    ("shifts", "id, name, days_of_week, start_time, end_time, zone_id, break_threshold_minutes, is_active", "FK zones (null for the whole site); monitoring windows and breaks"),
    ("cameras", "id, camera_id, people_count, counted_at, latitude, longitude, heading, field_of_view, view_range_m", "Latest people count and site-map placement"),
    ("camera_areas", "id, camera_id, name, polygon, severity, is_active", "Danger areas; corners as fractions of the picture"),
    ("hot_work_permits", "id, zone_id, description, starts_at, ends_at, issued_by_id, revoked_at", "FK zones, users"),
    ("alerts", "id, alert_type, severity, source, worker_id, zone_id, camera_id, hot_work_permit_id, hot_work_covered, confidence, model_version, snapshot, event_id, is_resolved", "FK workers, zones (zone devices), permits; event_id unique for idempotent ingest"),
    ("alert_config", "id, zone_id, alert_type, is_enabled, threshold_seconds, notify_push, notify_email, notify_roles", "One rule per type and zone; SOS, FIRE and GAS always enabled"),
    ("activity_logs", "id, worker_id, zone_id, action, timestamp, metadata", "Check-in/out, idle and zone events at event time"),
    ("detections", "id, camera_id, worker_id, class_name, confidence, bbox", "FK workers"),
    ("reports", "id, report_type, file_format, date_from, date_to, includes_evidence, created_by_id", "FK users; stored before download"),
    ("fcm_tokens, user_preferences", "user_id, token, device_name / notify_push, notify_email", "FK users; push targets and opt-outs"),
]

TABLE_49 = [
    ("Component", "Technology", "Purpose"),
    ("Framework", "React Native 0.88 on Expo SDK 58 [@expo], TypeScript", "Android and iOS from one codebase"),
    ("Navigation", "Expo Router (file-based tabs and stack)", "Alerts, Map, Cameras, Workers and Settings tabs; alert, camera, worker activity and administration screens"),
    ("Map and overlays", "Leaflet 1.9.4 in react-native-webview; react-native-svg", "Same site map as the web; danger areas over the live picture"),
    ("State", "React context and reducers", "Live alert and worker state"),
    ("HTTP client", "fetch wrapper with single-flight token refresh", "REST calls; sign-out when renewal fails"),
    ("Live updates", "WebSocket with 4401 renewal, back-off and resync", "Same live stream as the web dashboard"),
    ("Push notifications", "expo-notifications 58.1 (FCM on Android)", "Alert delivery; tap opens the alert"),
    ("Secure storage", "expo-secure-store 58.0", "Tokens in the device keychain/keystore"),
    ("Quality checks", "jest-expo (75 tests), ESLint, TypeScript", "Run locally on 6 Nov; CI configured"),
]

CHAPTER_4 = [
    ("h2", "4.1 Development Environment"),
    ("p", "We developed and measured Site-Safe on an Apple M4 laptop with 16 GB of memory running macOS. Table 4.1 lists the versions, read from the project environments on 20 October 2026. Training did not fit in the laptop's memory, so the PPE model was trained on a Google Colab T4 GPU and the fire model on a Kaggle T4. A docker-compose file and a GitHub Actions workflow exist, but neither was used for the results in Chapter 5."),
    ("table", "Table 4.1: Development Environment Summary", TABLE_41, [1.9, 1.5, 2.6], 8.5),

    ("h2", "4.2 QR Identification and Smart Vest"),
    ("h3", "4.2.1 QR Worker Identification"),
    ("p", "Registration gives each worker a random badge code, printed as a QR badge with the payload SSW1:<code> and reissued from the Workers page. On the camera, identity.py decodes badges on the frames sampled for the person detector, attaches each to the person box containing it and follows that person by box overlap. A badge inside two boxes, or two badges in one, leaves the person unknown instead of guessed. A known badge attributes alerts and, while in view, records a sighting every 15 seconds for attendance and zone location. Unknown or revoked codes get a 202 reply so they cannot block the camera's queue. Reading range, angle and lighting are not yet measured with printed badges (Section 6.4)."),
    ("h3", "4.2.2 Smart Vest and Gas Monitors"),
    ("p", "On the bench, one ESP32 DevKit [@esp32] runs both device roles (Tables 4.2 and 4.3): the vest, with an SOS button, and a gas monitor, with an MQ-2 sensor [@mq2]. On a site they would be separate boards; the vest's NEO-6M GPS receiver was not fitted. The firmware raises SOS on a press, cancels it on a three-second hold and counts repeated presses. The monitor warms up, calibrates in clean air and estimates LPG-equivalent ppm, an uncalibrated figure. The vest posts to /api/v1/vests/telemetry/, or through a Mosquitto broker [@mosquitto], and the monitor to /api/v1/gas-monitors/telemetry/, each with its own device token. A reading of 2,000 ppm or more, roughly a tenth of LPG's lower explosive limit, raises one critical GAS alert naming the zone. On the bench every SOS alert was stored within a second, and lighter gas raised a zone GAS alert within one report."),
    ("table", "Table 4.2: Smart Vest and Gas Monitor Components", TABLE_42, [1.1, 1.3, 1.1, 1.1, 1.4], 9),
    ("table", "Table 4.3: ESP32 Pin Allocation", TABLE_43, [1.4, 1.7, 1.2, 1.7], 9),

    ("h2", "4.3 PPE Detection Module"),
    ("p", "The camera pipeline runs the PPE detector, a YOLO11-medium model trained with Ultralytics [@ultralytics], on every frame, and COCO-pretrained [@coco] nano models for people and vehicles and for pose on every third. ppe_episodes.py tracks each missing-PPE box as one person's episode. Duplicate boxes for one body part are merged and matched to the wearer, and an episode alerts once after persisting for one second in at least three frames, then again only after 30 seconds unseen. A flicker therefore raises nothing, while two people without helmets raise two alerts. Every camera detector follows this pattern."),
    ("h3", "4.3.1 Dataset and Classes"),
    ("p", "The training data is the Roboflow dataset ppe-detection-qlq3d (CC BY 4.0) [@dataset]: 5,140 images in ten classes, five items each with a matching no- class, so violations are detected directly. The published split (Table 4.4) is not independent, however. Our audit found 30 groups of exact duplicates across splits and 69 groups of identical images with conflicting labels, so test images have near-copies in training. A group-constrained re-split (3,598 / 771 / 771) is held back until the conflicts are resolved."),
    ("table", "Table 4.4: Dataset Split Configuration", TABLE_44, [1.3, 1.1, 1.2, 2.4], 9),
    ("h3", "4.3.2 Training Configuration"),
    ("p", "The model was fine-tuned from COCO-pretrained YOLO11-medium weights with the settings in Table 4.5, recorded in the exported run manifest. It replaced a nano model trained at 416 pixels (mAP@0.5 0.544). Figure 4.1 shows the path from data to deployed weights."),
    ("table", "Table 4.5: YOLOv11 Training Hyperparameters", TABLE_45, [1.5, 2.2, 2.3], 8.5),
    ("fig", "fig_training_pipeline.png", 6.0, "Figure 4.1: PPE Model Training and Evaluation Pipeline"),
    ("h3", "4.3.3 Model Performance"),
    ("p", "On the held-out split the model reaches an mAP@0.5 of 0.562 and an mAP@0.5:0.95 of 0.345 (Table 4.6). Worn helmets, vests and boots exceed 0.95, but missing equipment, which is what the system exists to detect, is weak (no-gloves 0.062, no-boots 0.130, no-helmet 0.309): absence must be inferred, and these classes have fewer examples. With the split leakage, every figure is likely to be optimistic."),
    ("table", "Table 4.6: Per-Class Detection Performance", TABLE_46, [1.8, 1.4, 1.4, 1.4], 9),
    ("h3", "4.3.4 Fall Detection"),
    ("p", "fall_detection.py runs its own pose model on every third frame. A posture counts as collapsed only when both signals of Section 3.3.5 agree; if either cannot be measured, for example with a leg out of frame, it does not, so missing data raises no alarm. People are tracked by a confidence-weighted keypoint centroid, and three seconds of collapse raise one FALL alert, latched until the posture clears. Twenty-four tests cover the geometry and tracker, but no fall footage has been evaluated and the geometry is uncalibrated per camera."),
    ("h3", "4.3.5 Fire and Smoke Detection with Hot-Work Permits"),
    ("p", "On the camera, fire_detection.py confirms fire or smoke after two seconds of persistence with gaps under one second, ignores specks below 0.05 percent of the frame, and stays latched until the scene has been clear for 30 seconds. On every sample it also measures the flame area as the union of the fire boxes, so a flame split into two boxes is not read as growth. Over the last 30 samples it compares the median area of the newest ten with that of the oldest ten; a ratio above 1.5 marks the fire as growing. We used medians of ten because with five, a torch flickering between two sizes read as growth. Smoke is not checked for growth."),
    ("p", "Severity is set on the server (alerts/fire_policy.py). An alert is covered when its zone has an active hot-work permit or an Admin's hot-work tag. Covered FIRE and SMOKE are LOW and linked to the permit, stored and shown live but not pushed or e-mailed; uncovered FIRE is CRITICAL and SMOKE HIGH. A growing fire ignores the cover and is CRITICAL. If a covered fire starts growing, the camera's follow-up event becomes a new CRITICAL alert naming the one it escalates, keeping the permitted phase on record. A follow-up for an uncovered fire is acknowledged without a second alert. FIRE cannot be disabled."),
    ("p", "The fire model is a two-class YOLO11-small detector trained on D-Fire [@dfire], stopped early after 96 epochs (best at 76). On 4,294 held-out images it reached precision 0.775, recall 0.720 and mAP@0.5 of 0.787 (fire 0.726, smoke 0.848). The permit policy was verified end to end on 20 October, when a permitted fire was still MEDIUM, and the LOW cover, zone tag and growth escalation on 6 November (Table 5.7), with 14 server and 12 camera tests. Fire video and hard negatives such as welding remain to be evaluated."),
    ("h3", "4.3.6 Camera Sources and Reliable Event Delivery"),
    ("p", "A camera source is a device index or a stream URL, so an RTSP camera, an NVR or a phone IP-camera app runs the same code as a webcam. Each event is written to a local SQLite outbox under a unique identifier and delivered in the background with back-off capped at 30 seconds, including after a restart. The server stores each identifier once (201 new, 200 duplicate, 202 rule off or outside a shift), and invalid events are dead-lettered. Cameras use tokens scoped to their identifier and read their rules and danger areas every 15 seconds. Each also sends its annotated view, up to five frames a second, to the live grid of Safety Officers and Admins. Only the latest frame is kept, for 30 seconds, and video is never recorded."),
    ("h3", "4.3.7 Vehicle Proximity Detection"),
    ("p", "Proximity uses the height-normalised gap of Section 3.3.3. Each tracked person has one encounter, confirmed after three samples near a vehicle, which raises one alert (CRITICAL on overlap, HIGH otherwise) and ends after 15 seconds away. Our first design used a camera-wide cooldown and raised 14 alerts in three minutes for one worker beside a flickering car; encounters cut a looped clip from 10 alerts to 2, one per person (Table 5.8). COCO has no plant classes, so a forklift is reported as a truck or car, and a worker in front of a distant vehicle is over-reported."),
    ("h3", "4.3.8 Danger Areas"),
    ("p", "Admins draw hazards smaller than a zone, such as a crane's swing radius, as polygons on a camera's live picture (danger_areas.py). A person is inside when their feet, the bottom-centre of their box, lie in the polygon. One alert is raised per entry after one second inside, and the area re-arms after ten seconds outside. Areas can be switched off from the web or the phone."),

    ("h2", "4.4 Backend Implementation"),
    ("p", "The backend is a Django 6 and Django REST Framework [@drf] application on PostgreSQL 18, served by Daphne so that REST and WebSocket traffic share one process through Channels [@channels]. Its applications are accounts, alerts, workers, sitemap and reports; Tables 4.7 and 4.8 list the endpoints and schema, and Figure 4.2 shows the data model. Users hold 30-minute JWTs that renew silently, and every endpoint enforces roles. Producers use device tokens instead: only a hash is stored, each is limited to a kind and its cameras, and none can sign in, so no write endpoint is anonymous. The WebSocket closes with code 4401 on a missing or bad token."),
    ("p", "Changes are broadcast after commit through a Redis channel layer. Alert rules, set per type and optionally per zone, decide whether an alert is raised, its threshold, push and e-mail, and the roles notified (none listed means all), with user preferences still applying; SOS, FIRE and GAS cannot be disabled. Notifications go out after commit through Firebase Cloud Messaging [@fcm] and e-mail. A presence monitor marks vests offline after 120 seconds, closes attendance sessions and deletes snapshots older than the retention period once a day."),
    ("p", "Each shift has days, start and end times in the site's time zone (an end before the start falls on the next day), an optional zone and a break threshold. Once any active shift exists, workers/monitoring.py stores PPE, proximity and inactivity alerts only if a shift for their zone or the whole site is running, and otherwise answers the camera with 202. SOS, fire, smoke, gas, fall, breach and danger-area alerts are always stored."),
    ("p", "A badge sighting places a worker in the camera's zone for 60 seconds. A zone's head count is the larger of its identified workers and its cameras' counts. When an Admin marks camera views as overlapping, counts are combined by maximum instead of summed; this avoids double counting but can undercount people seen by only one of two cameras. Over-capacity alerts need ten seconds over the limit and re-arm after sixty within it."),
    ("table", "Table 4.7: Core API Endpoints", TABLE_47, [2.5, 1.7, 1.8], 7.8),
    ("table", "Table 4.8: Database Schema Summary", TABLE_48, [1.15, 2.85, 2.0], 7.8),
    ("fig", "fig_erd.png", 6.0, "Figure 4.2: Entity Relationship Diagram"),

    ("h2", "4.5 Frontend Dashboard Implementation"),
    ("p", "The web command centre is a React 19 application built with Vite and Tailwind CSS. Every figure on it comes from stored records, and a WebSocket keeps it live. The Cameras page shows every camera live to Safety Officers and Admins, and Admins draw danger areas there (Figure 4.3, top). On the Zones page's Leaflet [@leaflet] map, Admins draw zones, set hot-work tags, place cameras and manage shifts, and officers issue permits. The dashboard map shows head counts, vests and cameras live (Figure 4.3, bottom) or, switched over, a zone utilisation heat map of worker-minutes for today, 7 or 30 days. The Workers page registers workers, prints badges and shows daily timelines with shifts, idle periods and breaks, while Settings edits each rule's channels and notified roles."),
    ("p", "The DOCX and PDF reports give counts, resolution times, violation-free days, attendance with breaks and shift summaries, each defined. They give no compliance percentage, because the system records violations, not compliant observations. A report can include captioned evidence frames of the most severe incidents and states how many had none."),
    ("fig", "fig_web_interface.jpg", 5.0, "Figure 4.3: Web Command Centre: Live Camera with a Danger Area, and the Site Map with Cameras"),

    ("h2", "4.6 Mobile Application"),
    ("p", "The app uses React Native 0.88 [@reactnative] on Expo SDK 58 [@expo] in TypeScript (Table 4.9) and the same REST API and WebSocket as the web. Sign-in leads to five tabs (Figure 4.4). Alerts lists live alerts with the evidence frame, model version, a note when hot work covered the alert and, for officers, Resolve. Map holds the Leaflet site map in a WebView, Cameras shows live pictures with danger areas that Admins can switch off, and Workers and Settings (for push) complete the five. Tapping a worker opens the activity summary of Figure 3.8: time on site, breaks, idle time, zones and alerts on a day bar, with a day selector. An Administration entry, gated by role to mirror the API, leads to alert rules (raised, push, e-mail, notified roles, inactivity timeout) and shifts for Admins, and hot-work permits for officers and Admins."),
    ("p", "On Android the app registers its FCM token at sign-in and removes it at sign-out, and tapping a notification opens the alert. Covered hot-work alerts show no in-app banner. We tested these paths with a mocked FCM service, but delivery to a phone needs a Firebase project and a development build and is still unverified. iOS relies on the live socket. Every screen, including administration as Admin, Safety Officer and Viewer, was exercised in the app's web build, the source of Figure 4.4. The native map and overlays have not run on a phone."),
    ("table", "Table 4.9: Mobile Application Technology Stack", TABLE_49, [1.35, 2.5, 2.15], 8.5),
    ("fig", "fig_mobile_interface.jpg", 6.0, "Figure 4.4: Mobile Application: Alerts, Site Map, Camera and Alert Detail"),

    ("h2", "4.7 Workforce Activity Monitoring"),
    ("p", "Inactivity tracking (inactivity.py) follows people by centroid. A track that stays within a movement threshold for the rule's timeout raises one INACTIVITY alert, re-armed after the person moves. Attendance is automatic (workers/activity.py): a badge sighting or vest report checks a worker in, idle start and end come from the tracker, and after 30 minutes without evidence the worker is checked out at the last sighting. Late events merge into their session."),
    ("p", "Breaks are derived from these records by one function that also feeds timelines, daily totals, shift summaries and reports, so they always agree. An idle period at least as long as the shift's break threshold (15 minutes by default) is an idle break. A gap between two sessions within one run of a worker's shift is an away break, seen only once the first session has closed. The zone utilisation API sums worker-minutes per zone over up to 31 days, and the shift summary API gives each run's workers, minutes attended, idle and on break, and alerts by type."),
    ("p", "Fifty-four tests cover attendance, shifts, monitoring windows and breaks, including shifts across midnight and clock changes, and check that shift totals equal the timeline. End-to-end runs gave the same 60 minutes on site and 20 idle in the timeline and the PDF, and away and idle breaks matching the shift summary. Records exist only for workers with a readable badge or a vest, identities can swap when people cross, and breaks follow the current shifts, so editing a shift changes past timelines."),

    ("h2", "4.8 System Architecture and Deployment"),
    ("p", "Figure 4.5 shows the components as implemented. Cameras and the vest gateway write through authenticated HTTP or MQTT, only the API writes to PostgreSQL, and the clients read over REST and the WebSocket. The tiers of Figure 3.3 remain, with the revisions in Table 3.11."),
    ("fig", "fig_component_view.png", 6.0, "Figure 4.5: Component View of the Implemented System"),
    ("p", "Figure 4.6 shows the deployment. The camera pipeline runs natively to use the GPU, and the server is defined as eight docker-compose services, which were not run; Chapter 5 used the same services started on the host. Figure 4.7 shows the camera pipeline's structure. No helper imports camera or model code, so each can be tested without a GPU, and the script that draws Figures 4.2 and 4.7 checks every name against the code."),
    ("fig", "fig_deployment_view.png", 6.0, "Figure 4.6: Deployment View"),
    ("fig", "fig_camera_classes.png", 6.0, "Figure 4.7: Camera Pipeline Class Structure"),

    ("h2", "4.9 SOS and Location Telemetry Flow"),
    ("p", "Figure 4.8 shows how the flow of Figure 3.7 was implemented. After validation the handler locks the vest row, updates its position, checks the worker in and finds the zone at that position, raising ZONE_BREACH for an unassigned restricted entry or over-occupancy. Each new SOS press raises one CRITICAL alert. Changes are broadcast after commit, and the presence monitor later marks a silent vest offline."),
    ("fig", "fig_seq_vest_telemetry.png", 6.0, "Figure 4.8: Vest Telemetry and SOS Sequence"),

    ("h2", "4.10 End-to-End Alert Flow"),
    ("p", "Figure 4.9 traces a camera alert. The tracker confirms it, the camera queues and posts it, and the server applies the rule, the shift window and, for fire, the hot-work policy before storing it once. After commit it is broadcast and notified, and only then does the camera delete it. Each AI alert carries its evidence (FR-29): the confidence, the weights' file name and hash prefix, and a JPEG of the confirming frame up to 640 pixels wide and 512 KB. The image is served only to signed-in users and deleted after the retention period (30 days by default), while the alert is kept. Section 5.6 measures this path."),
    ("fig", "fig_seq_camera_event.png", 6.0, "Figure 4.9: Camera Event to Dashboard Sequence"),

    ("h2", "4.11 Project Timeline"),
    ("p", "In the final semester we secured the producers and live events, replaced placeholder dashboard data, and added workers, zones, QR identification, reports, the mobile app and the vest simulator, then PostgreSQL verification, fire detection with permits, attendance and the measurements. Later work made PPE and proximity alerts per person, added camera features and report evidence and built the Smart Vest; on 6 November we completed the proposal's fire growth, shift, break, heat map and mobile administration features."),
]

# ---------------------------------------------------------------- Chapter 5

TABLE_51 = [
    ("Suite", "Tests", "What it covers", "Result"),
    ("Backend (Django)", "333", "Permissions, device tokens, ingest and rules, routing, fire cover and growth, SOS and gas, evidence and retention, cameras, head counts, danger areas, WebSocket, workers, attendance, breaks, shifts, zones, permits, reports", "Pass on SQLite and PostgreSQL 18"),
    ("Camera pipeline", "165", "PPE episodes, QR identity, outbox, evidence, fire confirmation and growth, proximity, danger areas, live view, activity events, dataset tools", "Pass"),
    ("Fire dataset preparation", "7", "Label remapping, grouped split, negatives", "Pass"),
    ("Report service (Node)", "29", "Metrics, evidence, DOCX and PDF rendering, attendance, breaks and shift summaries", "Pass"),
    ("Mobile app", "75", "API client, push registration, live state, maps, role gating, alert rules, permits, worker activity, shifts", "Pass; lint and type check clean"),
    ("Tools", "33", "Vest and gas simulator, measurement statistics, clip scoring", "Pass"),
    ("Firmware logic", "9", "Gas estimate, SOS press, hold-to-cancel, JSON", "Pass (host-compiled)"),
    ("Web frontend", "—", "ESLint and production build", "Lint clean; build OK"),
    ("Total", "651", "", "All pass (6 Nov 2026)"),
]

TABLE_52 = [
    ("ID", "Requirement", "Evidence", "Status"),
    ("FR-01", "Sign-in and silent session renewal", "Account tests; browser: corrupted token renewed, requests retried", "Integrated"),
    ("FR-02", "Roles enforced by the API", "16 permission tests", "Tested"),
    ("FR-03", "UI shows only permitted actions", "Browser check as Safety Officer and Admin; Viewer not checked in the browser", "Integrated"),
    ("FR-04", "Detect missing PPE (10 classes)", "Held-out mAP@0.5 0.562 on a leaky split; no sealed target-camera set", "Coded"),
    ("FR-05", "One alert per person per violation episode", "31 tests; clip with 2 people without helmets gives 2 alerts; live webcam runs fixed duplicate-box and moving-head repeats", "Tested"),
    ("FR-06", "Falls from camera pose", "24 tests; no fall video evaluated", "Tested"),
    ("FR-07", "Worker-vehicle proximity", "18 tests; looped test clip 10 alerts to 2, one per person", "Tested"),
    ("FR-08", "Inactivity with dashboard-set timeout", "10 tests; rule polling tests", "Tested"),
    ("FR-09", "Fire/smoke with hot-work permits and zone tags", "20 camera fire tests, 14 server cover and growth tests and the permit tests; model trained, held-out mAP@0.5 0.787; cover, zone tag and growth escalation end to end (6 Nov)", "Integrated (images, injected events)"),
    ("FR-10", "QR worker identification", "21 tests; synthetic frames and a test video with a printed badge", "Integrated (test video)"),
    ("FR-11", "Reliable camera event delivery", "8 outbox tests; 100-event outage (Table 5.4)", "Integrated"),
    ("FR-12", "Only authorised devices submit data", "Ingest tests: anonymous, revoked, wrong-kind, wrong-camera tokens", "Tested"),
    ("FR-13", "Live updates for every change", "Realtime tests; two clients converge; browser", "Integrated"),
    ("FR-14", "Authenticated WebSocket (4401)", "Realtime tests for missing, bad and expired tokens and origin", "Tested"),
    ("FR-15", "Alert rules change runtime behaviour", "Ingest tests: disabled type, notify flags, SOS always on; 13 routing tests; routing and zone rules end to end (6 Nov)", "Integrated"),
    ("FR-16", "Push notifications", "Mocked FCM and app registration tests; no phone yet", "Coded"),
    ("FR-17", "E-mail notifications", "Tests with a local mail backend", "Tested"),
    ("FR-18", "Worker registry in the UI", "7 tests; browser registration with vest", "Integrated"),
    ("FR-19", "Zones with polygons and cameras", "Zone tests; polygon drawn and saved in the browser", "Integrated"),
    ("FR-20", "Automatic breach and over-occupancy alerts", "20 tests; simulated telemetry, and a camera test video with unbadged people, end to end", "Integrated (simulated GPS, test video)"),
    ("FR-21", "Smart Vest GPS and SOS; zone gas monitors", "9 SOS and 15 gas monitor tests; bench test over Wi-Fi: SOS alerts and a zone GAS alert end to end", "Integrated on the bench; GPS not fitted"),
    ("FR-22, 23", "Telemetry validation; vest offline", "Validation and presence tests; browser occupancy timeout", "Tested; Integrated"),
    ("FR-24", "Activity history: check-in/out, idle, breaks", "23 attendance and 31 shift and break tests; timeline and PDF agree end to end; away and idle breaks end to end (6 Nov)", "Integrated (synthetic events)"),
    ("FR-25", "Incident list, resolve, export", "Browser: every filter, resolve broadcast, CSV export, responsive table", "Integrated"),
    ("FR-26", "Dashboard shows recorded data only", "3 tests; browser reconciliation", "Integrated"),
    ("FR-27", "DOCX and PDF reports", "19 tests; both types and formats end to end", "Integrated"),
    ("FR-28", "Mobile app", "75 tests (shared with FR-35); web build: alerts, map, cameras, live picture end to end", "Integrated on web; no device"),
    ("FR-29", "Alert evidence (snapshot, model version)", "30 tests; test videos and a live webcam: frame and model on web, mobile and reports", "Integrated (webcam)"),
    ("FR-30", "Live camera grid", "18 tests; test video and a webcam live at 5 frames/s; Viewer sees none", "Integrated (webcam)"),
    ("FR-31", "Camera-based location and head counts", "31 tests; badge clip places the worker; crowd clip head counts with hysteresis; overlapping views combined by maximum, which can undercount", "Integrated (test videos); overlap criterion not measured"),
    ("FR-32", "Danger areas on the camera picture", "22 tests; area drawn live, alert with snapshot and badge within 15 s", "Integrated (test video)"),
    ("FR-33", "Cameras on the site map", "11 tests; placement; live, offline and alerting states; role checks", "Integrated (test video)"),
    ("FR-34", "Evidence snapshots in reports", "13 tests; incident PDF with 24 figures, safety DOCX by zone", "Integrated (test video)"),
    ("FR-35", "Mobile administration", "32 admin and 9 shift tests; web build driven as Admin, Safety Officer and Viewer: rules, routing, timeout, permit issue and revoke, worker activity with breaks, shifts (6 Nov)", "Integrated on web; no device"),
    ("FR-36", "Shifts and monitoring windows", "31 shift tests (shared with FR-24, 37); gating end to end (6 Nov)", "Integrated"),
    ("FR-37", "Zone utilisation and shift summaries", "Shift and report-service tests; heat-map data, shift summary and PDF tables end to end (6 Nov); dashboard heat map checked by build and lint only", "Integrated (API and report)"),
]


def _criteria(ids):
    """Acceptance criteria for a Table IV.1 row such as "FR-22, 23"."""
    first, *rest = ids.split(", ")
    keys = [first] + [f"FR-{n}" for n in rest]
    return "; ".join(FR_CRITERIA[k] for k in keys)


# Table IV.1: each requirement's acceptance criterion beside its evidence.
TABLE_IV1 = [("ID", "Acceptance criterion", "Evidence", "Status")] + [
    (row[0], _criteria(row[0]), row[2], row[3]) for row in TABLE_52[1:]
]

TABLE_53 = [
    ("Run (UTC, 20 Oct)", "Measure", "n", "p50 (ms)", "p95 (ms)", "p99 (ms)", "Max (ms)"),
    ("11:36", "API response", "100", "33.9", "41.3", "49.2", "68.4"),
    ("11:36", "Event to dashboard", "100", "31.6", "38.2", "47.6", "66.1"),
    ("12:14", "API response", "100", "34.2", "44.0", "82.2", "82.3"),
    ("12:14", "Event to dashboard", "100", "32.0", "41.6", "80.0", "81.1"),
]

TABLE_54 = [
    ("Run (UTC, 20 Oct)", "Retry ceiling (s)", "Queued at restore", "Recovery (s)", "Stored once", "Lost", "Duplicated", "Result"),
    ("11:51", "60", "100", "60.3", "100", "0", "0", "Fail"),
    ("12:01", "30", "100", "30.0", "100", "0", "0", "Pass"),
    ("12:13", "30", "100", "30.2", "100", "0", "0", "Pass"),
]

TABLE_55 = [
    ("Device", "Run (UTC)", "Fire model", "Frames", "FPS", "Frame p50 (ms)", "Frame p95 (ms)", "Result (≥ 10 FPS)"),
    ("CPU", "20 Oct 11:52", "No", "150", "9.8", "80.4", "145.5", "Fail"),
    ("CPU", "20 Oct 12:15", "No", "150", "10.1", "82.1", "147.2", "Pass (marginal)"),
    ("CPU", "27 Oct 09:30", "Yes", "150", "10.4", "75.2", "156.6", "Pass (marginal)"),
    ("CPU", "27 Oct 09:31", "Yes", "150", "10.2", "75.9", "157.6", "Pass (marginal)"),
    ("GPU (mps)", "20 Oct 11:51", "No", "300", "13.4", "52.1", "116.5", "Pass"),
    ("GPU (mps)", "20 Oct 12:14", "No", "300", "15.7", "46.4", "106.1", "Pass"),
    ("GPU (mps)", "27 Oct 09:30", "Yes", "300", "15.8", "54.4", "109.1", "Pass"),
    ("GPU (mps)", "27 Oct 09:31", "Yes", "300", "16.1", "54.0", "105.9", "Pass"),
]

TABLE_56 = [
    ("Duration", "Probes", "Missed", "p50 (ms)", "p95 (ms)", "Socket drops", "Forced reconnect (s)", "API memory (MB)"),
    ("5 min (validation, 20 Oct 12:07)", "146", "0", "34.8", "40.2", "0", "1.2", "Not recorded (probe fault)"),
    ("5 min (validation, 20 Oct 12:21)", "146", "0", "35.9", "41.1", "0", "1.2", "63.6 → 91.6 (max 109.8)"),
    ("2 h (22 Oct)", "1,431", "0", "24.4", "39.7", "0", "1.1", "85.2 → 67.2 (max 141.1)"),
]

TABLE_57 = [
    ("Date", "Scenario", "Observed result", "Boundary"),
    ("16 Oct", "Token renewal in the browser", "Corrupted access token renewed; requests retried with 200", "Single host"),
    ("16 Oct", "Two dashboard clients", "Both received create, create and resolve in order", "Single host"),
    ("16 Oct", "Outbox replay after outage", "3 events queued: 2 stored, 1 dead-lettered (wrong camera)", "Small fixture; see Table 5.4"),
    ("16 Oct", "Restricted-zone breach", "Telemetry into a restricted zone raised a live ZONE_BREACH", "GPS simulated over HTTP"),
    ("16 Oct", "QR attribution", "Badge decoded; alert attributed to its holder; second person not identified", "Synthetic frame; no physical camera"),
    ("16 Oct", "Reports", "Both report types in DOCX and PDF through the API; PDF inspected", "Test data"),
    ("16 Oct", "Mobile app (web build)", "Sign-in, live alert, detail, resolve, cross-session resolve, workers, sign-out", "No phone; no push"),
    ("16 Oct", "Vest simulator scenario", "Simulated breach and SOS shown; vest offline after silence", "Simulator, labelled"),
    ("20 Oct", "Hot-work permit", "Fire in permitted zone MEDIUM and linked; elsewhere CRITICAL", "Injected events; no fire model"),
    ("20 Oct", "Attendance", "60 min on site, 20 min idle, check-out at last sighting; timeline equals PDF", "Synthetic camera events"),
    ("20 Oct", "Alert evidence", "Snapshot sent through the outbox; one image stored, a replay stored none; frame and model version shown on web and mobile; retention removed the image and kept the alert", "Synthetic frame; no live camera run"),
    ("Earlier", "Proximity, real detector", "Still image: 4 people, 1 vehicle, CRITICAL alert stored and shown", "Still image only"),
    ("27 Oct", "Live camera grid", "Test video and the webcam live at 5 frames/s; 14 webcam alerts each with frame and model version; offline camera shown; Viewer saw no video", "Webcam; no site camera"),
    ("27 Oct", "Camera location and head counts", "Badge clip placed the worker in its camera's zone; one over-capacity alert per crowd period", "Test videos"),
    ("27 Oct", "Danger area", "Area drawn on the live view; alert with snapshot and badge holder; red fill and banner; Safety Officer read-only", "Test video"),
    ("27 Oct", "Cameras on the site map", "Placement; live, offline and alerting states; live thumbnail for officers, none for Viewers", "Test video"),
    ("27 Oct", "Report evidence", "Incident PDF with 24 captioned figures referenced from the log; safety DOCX by zone", "Test-video frames"),
    ("27 Oct", "Mobile map and cameras", "Map and live picture with area outline; an area switched off in the mobile web build stopped at the camera within 15 s", "Web build at phone size"),
    ("1 Nov", "Unidentified person in a restricted zone", "Test video with badges on half the scenes: 14 breaches with snapshots, all from unbadged people; the badge holder was placed and not alerted", "Test video"),
    ("1 Nov", "Vest gas and SOS", "Messages generated by the vest firmware's code, sent with a vest key: one SOS and one GAS alert with position; gas shown in red on Vest Management", "No board yet"),
    ("4 Nov", "Smart Vest bench test", "ESP32 with the MQ-2 and SOS button over home Wi-Fi, a vest key: reports every 5 s accepted; each SOS alert stored within about 1 s of the press; a 3 s hold resolved it; unlit lighter gas read 2,500–10,000 ppm and raised GAS in the same report", "No GPS; one board on a bench"),
    ("4 Nov", "Gas monitor in a zone", "The same board as gas monitor GM-01 in zone North, with a gas monitor key: after warm-up, clean air read 3–5 ppm; unlit lighter gas read 2,041 ppm and raised a GAS alert for North, with no worker, in the same report", "One board on a bench"),
    ("6 Nov", "Hot-work cover and fire growth", "Permitted FIRE stored LOW, covered and linked, not notified; a growing follow-up stored as a new CRITICAL alert naming it; a follow-up for an uncovered CRITICAL fire answered 202; smoke in a tagged zone LOW", "Injected events; no fire video"),
    ("6 Nov", "Notification routing and zone rules", "Admin limited FALL notifications to Safety Officers; an officer's change refused (403); a zone-specific rule created through the API", "Single host; push not configured"),
    ("6 Nov", "Shifts and monitoring windows", "With only a Bay B shift, PPE in Bay A answered 202 and not stored while a fall was stored; with a 24-hour site shift the PPE alert was stored; officer could not create shifts", "Injected events"),
    ("6 Nov", "Breaks, heat map and shift summary", "Badge sightings and idle events gave an away break (110 min) and an idle break (20 min); Bay A 70 worker-minutes; shift run totals equal the timeline; the PDF report showed both shift tables", "Synthetic camera events; docs/evidence/e2e_2026-11-06"),
]

TABLE_58 = [
    ("Defect", "Found by", "Fix"),
    ("Every vest telemetry message failed on PostgreSQL (row lock across a nullable join)", "Running the backend tests on PostgreSQL", "Lock only the vest row"),
    ("Outage recovery took 60.3 s, over the 60 s target", "Outage measurement (Table 5.4)", "Retry ceiling lowered from 60 s to 30 s"),
    ("Full pipeline ran at 9.8 FPS because Ultralytics defaulted to the CPU", "Throughput measurement (Table 5.5)", "Automatic device selection uses the GPU"),
    ("A late camera event created a second check-in", "Activity tests", "Late events merged into their session"),
    ("A migration left 100% battery on vests that never reported", "Migration check on PostgreSQL", "Battery shown as unknown until reported"),
    ("Browsers saw close code 1006, not 4401, for a bad token", "WebSocket tests in the browser", "Accept, then close with 4401"),
    ("Report tests were silently not run", "Review of test counts", "Missing package file added"),
    ("Camera-to-zone lookup used a PostgreSQL-only JSON operator", "Tests on SQLite", "Portable lookup"),
    ("Fire images whose labels were all invalid became false negatives", "Dataset preparation tests", "Such images skipped and reported"),
    ("One person got repeat PPE alerts: duplicate same-class boxes became separate episodes", "Live webcam run (55 s)", "Overlapping or nested same-class boxes merged; episode close time 10 s to 30 s"),
    ("A timeline test failed before noon: its shift was partly in the future", "Re-running the suite in the morning", "Test uses yesterday's shift"),
    ("A wearer's SOS cancel left the alert open; presses after a resolve raised nothing", "Vest bench test", "Cancel resolves the alert; every press is counted"),
    ("A new gas leak within a minute of a resolved GAS alert raised nothing", "Vest bench test", "The one-minute wait applies only while the alert is open"),
    ("The mobile app could not load alert snapshots: the API refused Accept: image/* with 406", "End-to-end check of the mobile web build", "The snapshot endpoint ignores the Accept header"),
    ("Every worker update closed dashboard sockets: a raw date-time in the payload", "Live camera-location run", "Times sent as ISO text; payload test"),
    ("A noisy head count raised 5 over-capacity alerts in 4 minutes", "Live crowd-video run", "Hysteresis: 10 s to alert, 60 s within the limit to re-arm"),
    ("One worker beside a flickering car raised 14 proximity alerts in 3 minutes", "Live danger-area run", "One encounter per person; camera-wide cooldown removed"),
    ("A different person at the same spot 14 s later was taken for a re-found one", "Replay of the 40-scene test video", "Re-finding limited to 5 s"),
    ("Every report downloaded under a generic file name", "Live report run", "The API exposes the file-name header to the dashboard"),
]

CHAPTER_5 = [
    ("h2", "5.1 Testing Approach"),
    ("p", "Testing follows the requirements traceability matrix, which links each requirement to its code, tests and evidence. A requirement's status rises through Coded, Tested (automated tests), Integrated (verified end to end across running services), Physical (real hardware or camera scene) and Accepted (agreed with the supervisor). FR-21 reached Physical on the ESP32 bench, and several camera requirements did with a webcam. None is Accepted, and the targets are the team's own proposals. Evidence comes from automated tests, end-to-end exercises with real payloads, measurement scripts in tools/measure/ that save raw results with the machine, commit and settings, and held-out model evaluation."),
    ("h2", "5.2 Test Environment"),
    ("p", "Everything ran on the development machine (Section 4.1) with Python 3.14.3, Node.js 25.8.1 and PostgreSQL 18.3. The backend suite runs on both SQLite and PostgreSQL, since several defects appeared only on PostgreSQL (Table 5.8). Measurements used simulator tokens, whose alerts are labelled and kept out of reports, and none crossed a network to a second device."),
    ("h2", "5.3 Automated Test Results"),
    ("p", "All 651 tests in Table 5.1 passed on 6 November 2026, the backend on both databases; the logs are in docs/evidence/tests_2026-11-06. The camera's decision logic imports neither OpenCV nor the models, so it runs without a camera or GPU. The firmware tests compile the vest logic for the computer instead of the ESP32, whose bench results are in Table 5.7. The web frontend has no unit tests; its lint and build are run and its behaviour was checked in the browser."),
    ("table", "Table 5.1: Automated Test Suites", TABLE_51, [1.35, 0.55, 3.0, 1.1], 8),
    ("h2", "5.4 Requirement-Linked Test Cases"),
    ("p", "Table 5.2 gives each requirement's acceptance criterion, evidence and status, with nothing rounded up. FR-04 remains Coded although the model runs, because its criterion (event precision of 90 percent and episode recall of 85 percent) needs a sealed set from the target camera. FR-05 is Tested: webcam runs exposed repeated alerts for one person, fixed on the recorded runs, but no annotated video has been scored. The newest features (FR-35 to FR-37) are Integrated with injected events and the mobile web build."),
    ("table", "Table 5.2: Requirements, Evidence and Status", TABLE_52, [0.6, 1.75, 2.45, 1.2], 7.5),
    ("h2", "5.5 Model Evaluation Results"),
    ("p", "Figure 5.1 places each item beside its missing class. Worn boots, helmets and vests exceed 0.95 mAP@0.5, while no-gloves (0.062), no-boots (0.130) and no-helmet (0.309) are weak. Figure 5.2 shows why at the 0.15 threshold: 15 of 19 missing boots were read as boots, and 20 of 31 bare hands went undetected. Since a missing item is the alert condition, the overall 0.562 overstates its usefulness. The fire model reached 0.787 on images, but not yet on video or against welding."),
    ("fig", "fig_ppe_per_class_map.png", 5.6, "Figure 5.1: Per-Class mAP@0.5 of the PPE Model on the Held-Out Split"),
    ("p", "These figures are likely to be optimistic. The split leaks near-copies between training and test (Section 4.3.1), and image mAP ignores the per-person grouping, persistence and cooldown that decide an alert. A defensible claim needs the group-constrained re-split and sealed target-camera footage with hard negatives, scored per event."),
    ("fig", "fig_ppe_confusion_matrix.png", 4.6, "Figure 5.2: PPE Confusion Matrix on the Held-Out Split at Confidence 0.15"),
    ("h2", "5.6 Performance and Reliability Measurements"),
    ("p", "Tables 5.3 to 5.6 report every saved run, failures included, with its sample size and settings. For latency (NFR-01), 100 camera events posted every 0.2 seconds all reached an authenticated dashboard socket. The 95th percentiles in two runs were 38.2 and 41.6 ms against a 2-second target (Table 5.3). This is single-host latency, not latency to a phone."),
    ("table", "Table 5.3: Event-to-Dashboard Latency (NFR-01)", TABLE_53, [0.9, 1.4, 0.5, 0.8, 0.8, 0.8, 0.8], 8.5),
    ("p", "For outage recovery (NFR-02), 100 events were sent during a five-minute API outage, with the sender restarted halfway. The first run stored all exactly once but took 60.3 seconds against a 60-second target because of a 60-second retry ceiling. With a 30-second ceiling, two runs recovered in 30.0 and 30.2 seconds, nothing lost or duplicated (Table 5.4)."),
    ("table", "Table 5.4: Outage Recovery, 100 Events over a 5-Minute Outage (NFR-02)", TABLE_54, [0.95, 0.75, 0.75, 0.75, 0.65, 0.5, 0.75, 0.9], 8),
    ("p", "For throughput (NFR-04), we timed the full set of detectors on the 517 test images at 1280×720, detection only. The laptop GPU reached 13.4 to 16.1 FPS against a target of 10, including the fire model from 27 October, and the CPU 9.8 to 10.4, so the GPU was made the default (Table 5.5)."),
    ("table", "Table 5.5: Inference Throughput with All Detectors (NFR-04)", TABLE_55, [0.8, 0.9, 0.55, 0.55, 0.45, 0.85, 0.85, 1.05], 8),
    ("p", "Over the two-hour soak (NFR-05) on 22 October, none of 1,431 probes was missed, the 95th percentile stayed at 39.7 ms (Figure 5.3) and the client reconnected 1.1 seconds after a forced disconnect. API memory ended lower than it started, so NFR-05 is met on a single host (Table 5.6). The first five-minute run's memory probe was faulty and is not reported."),
    ("table", "Table 5.6: Soak Validation Run (NFR-05)", TABLE_56, [1.0, 0.6, 0.6, 0.6, 0.6, 0.7, 0.85, 1.05], 8),
    ("fig", "fig_soak_latency.png", 5.6, "Figure 5.3: Event-to-Dashboard Latency over the Two-Hour Soak (NFR-05)"),
    ("h2", "5.7 End-to-End Verification"),
    ("p", "Table 5.7 records the end-to-end exercises run against live services, each with its boundary. Camera features used test videos or a webcam instead of a site camera, and the vest and gas monitor ran on one ESP32 bench assembly without GPS. The 6 November features used injected events, and no phone received push."),
    ("table", "Table 5.7: End-to-End Verification Record", TABLE_57, [0.6, 1.4, 2.5, 1.5], 7.8),
    ("h2", "5.8 Defects Found by Testing"),
    ("p", "Testing found the defects in Table 5.8 before any demonstration. Three appeared only on PostgreSQL and two came from the measurements, which is why we test on both databases and keep failed runs."),
    ("table", "Table 5.8: Defects Found by Testing", TABLE_58, [2.6, 1.6, 1.8], 8),
    ("h2", "5.9 Discussion and Threats to Validity"),
    ("p", "Within their scope, the software results are strong. Producers cannot write anonymously, events survive outages and are stored exactly once, clients update within tens of milliseconds, and attendance, breaks, shift summaries and reports reconcile with the stored records. Detection is weaker. The model confirms worn equipment well but misses missing equipment, and the split inflates its score."),
    ("p", "The results generalise only so far. All measurements ran on one machine, and camera behaviour was exercised with test videos, a webcam and injected events, never with site footage. QR range, falls and fire video are unmeasured, push to a phone, the containerised deployment and GPS are untested, and the targets were set by the team. The evidence supports an integrated prototype with measured software reliability, not a production-ready system."),
]

# ---------------------------------------------------------------- Chapter 6

TABLE_61 = [
    ("Objective (Section 1.3)", "Delivered", "Evidence reached", "Outstanding"),
    ("1. PPE detection model", "YOLO11m, 10 classes, every frame; one alert per person per episode", "Offline evaluation on a leaky split (mAP@0.5 0.562); live webcam runs", "Sealed target-camera set; data for the missing-item classes"),
    ("2. QR worker identification", "Badges, decoding, attribution, zone placement", "Integrated on test videos", "Physical range, angle and lighting test"),
    ("3. Geofencing", "Map polygons; breach and capacity from vest positions and cameras; danger areas on camera pictures", "Integrated with test videos and simulated positions", "Site cameras; measured GPS positions"),
    ("4. Web command centre", "Live dashboard, camera grid, site map with cameras, zone utilisation heat map, permits, shifts, reports with evidence", "Integrated in the browser; heat map by API and build", "Use on a site network"),
    ("5. Mobile application", "Alerts, resolve, workers, site map, cameras, push registration; worker activity; alert rules, routing, permits and shifts", "Integrated on the web build for all three roles", "Android build receiving push"),
    ("6. Workforce activity", "Automatic check-in/out, zone presence, idle and break detection, inactivity alerts, shifts, timelines", "Integrated with synthetic events", "Annotated real-camera scenario"),
    ("7. Incident logging and reports", "DOCX and PDF with defined metrics, attendance, breaks and shift summaries", "Integrated", "Supervisor sign-off on the metrics"),
    ("8. Smart Vest", "ESP32 vest with SOS (GPS supported in firmware and API), zone gas monitors, telemetry APIs, MQTT consumer, simulator", "SOS and gas bench-tested over Wi-Fi; GPS receiver not fitted", "Fit a GPS module; field and battery tests"),
    ("9. Fall detection", "Pose geometry with 3 s persistence", "Tested", "Evaluation on fall video"),
    ("10. Fire and smoke detection", "Trained model; confirmation; permits and zone tags lowering severity without push; growth escalation", "Integrated; image-level evaluation (mAP@0.5 0.787); policy end to end", "Evaluate on video with welding and other hard negatives"),
]

CHAPTER_6 = [
    ("h2", "6.1 Conclusion"),
    ("p", "We set out to replace intermittent safety oversight with a continuous, camera-first system that identifies the workers involved and keeps an auditable record, and in software the prototype does this end to end. Cameras detect PPE, falls, proximity, danger-area entry and fire, and read QR badges. The backend applies rules, shifts, hot-work permits and fire growth, keeps attendance and breaks, notifies the roles each rule names and writes reports. The web and mobile clients show all of this live and let administrators configure it."),
    ("p", "The measurements support that software's reliability on one host: a 95th-percentile latency of about 40 ms, exactly-once delivery across a five-minute outage with 30-second recovery, 16 FPS for all detectors, a two-hour soak without a missed probe, and 651 passing tests. They do not yet support any claim about detection accuracy on a real site."),
    ("h2", "6.2 Objectives and Outcomes"),
    ("p", "Every objective in Section 1.3 has working software, built to the design of Chapter 3 with the revisions of Section 3.10 (Table 6.1). Nine are integrated or tested end to end, mostly with test videos, injected events and the mobile web build instead of site equipment. Objective 1 is the weakest: the model is evaluated only offline, on a leaking split, and misses missing equipment. Objective 8 is partly met. The vest's SOS and the gas monitors were bench-tested, but without a GPS receiver the vest gives no measured position outside camera view."),
    ("table", "Table 6.1: Objectives and Outcomes", TABLE_61, [1.35, 1.65, 1.5, 1.5], 7.8),
    ("h2", "6.3 Limitations"),
    ("p", "Detection is bounded by a public dataset unlike the target cameras. Proximity and inactivity use uncalibrated pixels, plant is seen only as road vehicles, and danger areas assume people stand on the drawn ground. Identity needs a readable badge and can swap when people cross, and breaks follow the current shifts and appear only where cameras or vests report. The fire growth rule has been tested only on synthetic sequences, and a crash between storing an alert and notifying loses the notification. The system serves one site, its map needs internet tiles, iOS gets no remote push, and all measurements come from one machine."),
    ("h2", "6.4 Future Work"),
    ("p", "First comes the data behind detection: resolving the 69 conflicting label groups for a leak-free split, collecting target-camera footage with hard negatives, calibrating per-class thresholds and scoring alerts per event on a sealed set. Fire detection and its growth rule need evaluating on video that includes welding, and proximity needs a construction-plant dataset. Second is physical verification: a QR range and lighting test, a fitted NEO-6M GPS with measured accuracy, an Android build receiving push, LAN latency, a staged fall and the docker-compose deployment. Beyond the FYP lie LoRa, battery reporting and calibrated gas sensing with field tests, durable notifications, shift history, iOS push and multi-site support."),
]

# ---------------------------------------------------------------- Appendices
# Long reference tables move here from Chapters 4 and 5 (the old caption is
# the key). The builder drops them from the chapters, renumbers the tables
# left behind and rewrites every reference in the text.

MOVED_TABLES = {
    "Table 4.7": "Table III.1",
    "Table 4.8": "Table III.2",
    "Table 5.2": "Table IV.1",
    "Table 5.7": "Table IV.2",
    "Table 5.8": "Table IV.3",
    "Table 3.3": "Table V.1",
    "Table 3.6": "Table V.2",
    "Table 3.7": "Table V.3",
    "Table 4.1": "Table V.4",
    "Table 4.9": "Table V.5",
}

TABLE_I1 = [
    ("Task", "Role", "Steps"),
    ("Sign in", "All", "Open the dashboard address; enter e-mail and password. The session renews itself while in use."),
    ("Monitor the site", "All", "Dashboard: counts and charts from recorded data, live alerts, worker status and the site map with every camera."),
    ("Watch cameras", "Safety Officer, Admin", "Cameras: live view of every camera with its detections; click a camera to enlarge it."),
    ("Draw a danger area", "Admin", "Cameras → open a camera → Draw a danger area: click the corners where people stand, name it, choose a severity, Save area. On/Off and Delete beside each area."),
    ("Register a worker and print a badge", "Safety Officer, Admin", "Workers → Add worker: full name, trade, phone, assigned zone and smart vest. Edit the worker → Print badge; print at 100% (60 mm) and fix it to the helmet front. Reissue badge revokes earlier prints."),
    ("Follow a worker's day", "All", "Workers → open a worker → timeline of time on site, shift, idle time and breaks for a chosen day."),
    ("Manage vests", "Safety Officer, Admin", "Vest Management: register a vest, assign it to a worker, see battery and online state."),
    ("Manage gas monitors", "Safety Officer, Admin", "Zones → Gas Monitors: register a monitor in a zone, pick its position on the map, see its reading and online state."),
    ("Draw a zone", "Admin", "Zones: draw the polygon on the map, then set name, risk level, maximum occupancy, cameras and whether their views overlap."),
    ("Place a camera on the map", "Admin", "Zones → Cameras → Place: click where it is mounted; set facing, view angle and range; Save position."),
    ("Issue a hot-work permit", "Safety Officer, Admin", "Zones → select the zone → Hot-work permits: description, start and end (up to 12 hours). Revoke ends it early. Admins can instead tick Hot work allowed here on a zone for a standing permission."),
    ("Set shifts", "Admin", "Zones → Shifts → Add: name, days, start and end, zone or whole site, break threshold. Outside every shift, PPE, proximity and inactivity alerts are not raised."),
    ("See zone utilisation", "All", "Dashboard → site map → Zone utilisation; choose today, 7 or 30 days."),
    ("Review and resolve incidents", "Safety Officer, Admin", "Incidents: filter by type, status and date; open an alert to see snapshot, confidence and model version; Resolve. Export CSV saves the list."),
    ("Generate a report", "Safety Officer, Admin", "Reports: choose incident or safety-performance report, period and DOCX or PDF; Include evidence snapshots adds the frames of the most severe incidents; Generate, then download."),
    ("Configure alert rules", "Admin", "Settings → Alert Configuration → edit a rule: enabled, threshold in seconds, push and e-mail, and the roles notified. SOS, FIRE and GAS stay enabled."),
    ("Notifications and password", "All", "Settings → Notifications to opt out of push or e-mail; Settings → Profile to change the password."),
]

TABLE_I2 = [
    ("Task", "Steps"),
    ("Sign in", "Enter the server's address on the site network (for example 192.168.1.20:8000), e-mail and password."),
    ("See alerts", "Alerts tab: open or all alerts, updated live."),
    ("Resolve an alert", "Tap an alert to see its snapshot, confidence and model version; Resolve (Safety Officer and Admin)."),
    ("See the site map", "Map tab: zones with head counts, vests and cameras; tap a camera to open it."),
    ("Watch a camera", "Cameras tab → a camera: live picture with its danger areas (Safety Officer and Admin); Admins can switch an area off."),
    ("Check workers", "Workers tab: role, zone, vest and presence. Tap a worker (Safety Officer and Admin) for the day's activity: time on site, breaks, idle time, zones and alerts."),
    ("Configure alerts", "Settings → Administration → Alert rules (Admin): switch a rule on or off, push and e-mail, roles notified, inactivity timeout."),
    ("Hot-work permits", "Settings → Administration → Hot-work permits (Safety Officer and Admin): zone, description, start and end; Revoke ends one early."),
    ("Shifts", "Settings → Administration → Shift schedules (Admin): days, times, zone and break threshold."),
    ("Receive push", "Android: allow notifications at first sign-in; tapping a notification opens the alert."),
    ("Sign out", "Settings tab → Sign out; the phone stops receiving push."),
]

TABLE_II1 = [
    ("Step", "Action", "Commands and notes"),
    ("1", "Prerequisites", "Python 3.12 or later, Node.js 18 or later, PostgreSQL 14 or later (18 used); Redis and Mosquitto for multi-process runs; a webcam or IP camera"),
    ("2", "Database", "Create user and database sitesafe in PostgreSQL"),
    ("3", "Backend", "cd backend; python3 -m venv .venv; pip install -r requirements.txt; cp .env.example .env and set SECRET_KEY and DB_*; python manage.py migrate; python manage.py createsuperuser; daphne -b 127.0.0.1 -p 8000 sitesafe.asgi:application"),
    ("4", "Background jobs", "python manage.py run_mqtt_consumer; python manage.py run_presence_monitor (also deletes expired snapshots daily)"),
    ("5", "Report service", "cd report-service; npm ci; DJANGO_API_URL=http://localhost:8000/api/ npm start (port 3001)"),
    ("6", "Web dashboard", "cd frontend; npm install; npm run dev; open http://localhost:5173 and sign in"),
    ("7", "Camera token", "python manage.py create_service_token CAM-01 --kind CAMERA --camera-id CAM-01 (the key is shown once)"),
    ("8", "Camera pipeline", "cd ai-module; pip install -r requirements-vision.txt; copy the weights to models/sitesafe_v5.pt; SITESAFE_DEVICE_KEY=<key> python inference.py --camera-id CAM-01 --source <device or stream URL>. Keys: Q quit, P pause, S test alert"),
    ("9", "Mobile app", "cd mobile; npm ci; npx expo start; sign in with the server's LAN address. Push needs a Firebase project and an Android development build"),
    ("10", "Vest and gas simulator", "python manage.py create_service_token vest-sim --kind VEST_GATEWAY --simulator; the same with gas-sim --kind GAS_MONITOR; SITESAFE_DEVICE_KEY=<vest key> SITESAFE_GAS_MONITOR_KEY=<gas key> python tools/vest_simulator.py tools/vest_scenarios/demo.json --speedup 5"),
    ("11", "Docker (alternative)", "cp .env.docker.example .env.docker; docker compose --env-file .env.docker up --build (dashboard on port 8080, API on 8000); not yet run"),
    ("12", "Demo site", "python manage.py setup_demo: demo accounts, zones, workers with badges, vests, a gas monitor, device keys and a placed camera, no alerts; docs/DEMO_SCRIPT.md walks through a demonstration"),
]

APPENDICES = [
    ("I", "User Manual", [
        ("p", "This appendix describes how each role uses Site-Safe after installation (Appendix II). Set-up and monitoring happen in the web command centre (Table I.1), and responding on site happens in the mobile app (Table I.2). Each control is shown only to the roles allowed to use it. The full manual, with screenshots, is docs/USER_MANUAL.md in the repository."),
        ("table", "Table I.1: Web Command Centre Tasks", TABLE_I1, [1.45, 1.1, 3.45], 8.5),
        ("table", "Table I.2: Mobile Application Tasks", TABLE_I2, [1.45, 4.55], 8.5),
    ]),
    ("II", "Installation and Setup Guide", [
        ("p", "Following Table II.1 brings the system up on one computer, the set-up used for the measurements in Chapter 5. The repository README describes every option and environment variable."),
        ("table", "Table II.1: Setup Steps", TABLE_II1, [0.45, 1.25, 4.3], 8),
    ]),
    ("III", "API and Database Reference", [
        ("p", "Tables III.1 and III.2 list the backend endpoints and database tables introduced in Section 4.4, and Figure 4.2 shows how the tables relate."),
        ("table", "Table III.1: Core API Endpoints", TABLE_47, [2.5, 1.7, 1.8], 7.8),
        ("table", "Table III.2: Database Schema Summary", TABLE_48, [1.15, 2.85, 2.0], 7.8),
    ]),
    ("IV", "Test Evidence", [
        ("p", "Tables IV.1 to IV.3 hold the evidence that Chapter 5 summarises: the status each functional requirement has reached, the end-to-end verification record and the defects found by testing."),
        ("table", "Table IV.1: Requirements, Evidence and Status", TABLE_IV1, [0.6, 1.9, 2.3, 1.2], 7.5),
        ("table", "Table IV.2: End-to-End Verification Record", TABLE_57, [0.6, 1.4, 2.5, 1.5], 7.8),
        ("table", "Table IV.3: Defects Found by Testing", TABLE_58, [2.6, 1.6, 1.8], 8),
    ]),
    ("V", "Design and Environment Detail", [
        ("p", "Tables V.1 to V.5 give the detail behind Chapters 3 and 4. They cover the interface requirements (Section 3.8.1), the two full-dress use cases (Section 3.8.3), the development environment (Section 4.1) and the mobile technology stack (Section 4.6)."),
        ("table", "Table V.1: Interface Requirements", TABLE_33, [1.6, 0.8, 3.6], 8.5),
        ("table", "Table V.2: Full-Dress Use Case: Detect PPE Violations", TABLE_36, [1.3, 4.7], 8),
        ("table", "Table V.3: Full-Dress Use Case: Trigger SOS Alert", TABLE_37, [1.3, 4.7], 8),
        ("table", "Table V.4: Development Environment Summary", TABLE_41, [1.9, 1.5, 2.6], 8.5),
        ("table", "Table V.5: Mobile Application Technology Stack", TABLE_49, [1.35, 2.5, 2.15], 8.5),
    ]),
]
