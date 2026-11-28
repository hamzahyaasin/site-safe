# V9 contradiction corrections

V8 is preserved. V9 was copied from the current V8 document, including existing user edits.

## Phase 1 — Narrative consistency

## Detailed changes

### 1. Fire policy: Section 3.3.6 versus 4.3.5 (phase 1)

**Before:** A key challenge on construction sites is distinguishing between controlled fire activities (welding, cutting, grinding) and genuine uncontrolled fires. Site-Safe addresses this through zone-aware suppression. Each zone in the system can be tagged with permitted activities such as welding or hot work. Additionally, safety officers can issue time-bound hot work permits through the dashboard, specifying a zone, start time, and end time. When the fire model detects flame or smoke in a zone with an active hot work permit, the alert is either suppressed entirely or downgraded to LOW severity and logged without triggering a push notification.

**V9:** Hot-work permits provide operational context for fire and smoke alerts; they do not establish whether a detected flame is safe. Safety officers issue a permit for a zone and time window. The backend assigns FIRE as CRITICAL and SMOKE as HIGH without an active permit, or FIRE as MEDIUM and SMOKE as LOW within one. Permitted detections remain stored, broadcast and linked to the permit. FIRE alerts cannot be disabled.

### 2. Unimplemented 50-percent growth escalation (phase 1)

**Before:** A secondary heuristic tracks whether the detected fire region is growing across consecutive frames. A welding torch produces a small, steady flame that does not expand, while an uncontrolled fire grows over time. If the bounding box area increases by more than 50 percent over a rolling window of 30 frames, the system treats it as a genuine fire regardless of any active hot work permit, escalating the alert to CRITICAL with full push notification dispatch.

**V9:** The implemented camera stage confirms a fire or smoke detection after two seconds of persistence and re-arms after the scene clears. It does not estimate fire growth or override permit severity from bounding-box expansion. Officers review the evidence and permit context when responding; the proposed growth heuristic is not part of the evaluated pipeline.

### 3. Objective 10 reconciled with final design (phase 1)

**Before:** Deploy a fire and smoke detection model running alongside the PPE pipeline on IP camera feeds. The module includes zone-aware suppression logic so that scheduled hot-work activities such as welding or cutting do not trigger false alarms, while genuine uncontrolled fires still generate critical alerts.

**V9:** Deploy a fire and smoke detection model alongside the PPE pipeline, with zone-aware hot-work permits to contextualise scheduled flame work. The original suppression concept was refined to retain all confirmed fire alerts and adjust severity according to permit status (Sections 3.3.6 and 4.3.5).

### 4. Fire cross-reference and unsupported growth inference (phase 2)

**Before:** Severity is set by the server (alerts/fire_policy.py) from hot-work permits, which safety officers issue for a zone and time window and can revoke. Without an active permit FIRE is CRITICAL and SMOKE HIGH; within one, FIRE is MEDIUM and SMOKE LOW, and the alert is linked to the permit. Unlike the suppression proposed in Section 3.3.6, a permitted flame is still stored and broadcast, so a spreading welding fire is not hidden, and FIRE cannot be disabled.

**V9:** Severity is set by the server (alerts/fire_policy.py) from hot-work permits, which safety officers issue for a zone and time window and can revoke. Without an active permit FIRE is CRITICAL and SMOKE HIGH; within one, FIRE is MEDIUM and SMOKE LOW, and the alert is linked to the permit. As specified in Section 3.3.6, a permitted flame is still stored and broadcast, and FIRE cannot be disabled. Permit status alone does not distinguish a controlled flame from a spreading fire.

### 5. Vehicle classes: design versus detector (phase 1)

**Before:** A parallel detection class identifies heavy construction vehicles: cranes, dump trucks, forklifts, bulldozers. When a vehicle bounding box and a person bounding box appear within a defined proximity threshold, a proximity warning is generated for that camera zone. This catches the blind-spot hazard that accounts for a meaningful proportion of construction vehicle accidents.

**V9:** The proximity module uses a COCO-pretrained detector to identify people and the supported vehicle classes: car, motorcycle, bus and truck. It compares the image-space gap between each person and vehicle with a threshold normalised by person-box height. This is a visual proximity warning, not a calibrated distance measurement or a dedicated detector for cranes, forklifts and bulldozers (Section 4.3.7).

### 6. Unsupported plant classification guarantee (phase 2)

**Before:** The first design re-armed whenever one sample missed the vehicle, limited only by a camera-wide 15-second cooldown: one worker beside a flickering car raised 14 alerts in three minutes, and two workers at risk shared one. Replaying the same detections, encounters cut a three-loop clip from 10 alerts to 2, one per person (Table IV.3). COCO has no forklift class, so plant is reported as a truck or car, and a worker in front of a distant vehicle is over-reported.

**V9:** The first design re-armed whenever one sample missed the vehicle, limited only by a camera-wide 15-second cooldown: one worker beside a flickering car raised 14 alerts in three minutes, and two workers at risk shared one. Replaying the same detections, encounters cut a three-loop clip from 10 alerts to 2, one per person (Table IV.3). COCO has no forklift class, so correct recognition of construction plant is not established; a worker in front of a distant vehicle can also be over-reported.

### 7. QR frequency, range and durability (phase 1)

**Before:** The primary method of identifying individual workers on site is through QR codes printed on their helmets. During registration, the admin assigns each worker a unique QR code generated by the system. The QR is printed as a weatherproof sticker and attached to the top or side of the worker’s helmet, visible to overhead and angled cameras. OpenCV’s built-in QRCodeDetector runs on each frame alongside YOLOv11, decoding any visible QR and mapping it to the worker’s database record. This approach requires no electronics on the worker, costs virtually nothing per unit, and survives the dust, water, and impact conditions of a construction site. The trade-off is that QR readability depends on camera distance and angle, so the system works best at designated checkpoints and work zones where cameras are positioned within 5–10 metres.

**V9:** Workers are identified through printed helmet QR badges containing a registered code. OpenCV’s QRCodeDetector [20] runs on the sampled person-detection frames, every third frame, and the badge is associated with its containing person box. Ambiguous associations remain unknown. Readability depends on badge size, distance, angle, lighting and camera resolution; no measured 5–10 metre range or weatherproofing claim is made. Section 4.2.1 describes the implemented association and tracking.

### 8. QR identity guarantee versus tracking limitation (phase 2)

**Before:** Each worker has a random badge code, created at registration and reissued from the Workers page, which prints a QR badge with the payload SSW1:<code> for the helmet. On the camera, identity.py decodes QR codes with OpenCV on the frames sampled for the person detector and associates each badge with the person box that contains it, following that person between samples by box overlap. A badge inside two person boxes, or two badges inside one box, is treated as unknown rather than guessed, so people standing close together are not misattributed.

**V9:** Each worker has a random badge code, created at registration and reissued from the Workers page, which prints a QR badge with the payload SSW1:<code> for the helmet. On the camera, identity.py decodes QR codes with OpenCV on the frames sampled for the person detector and associates each badge with the person box that contains it, following that person between samples by box overlap. A badge inside two person boxes, or two badges inside one box, is treated as unknown rather than guessed, reducing ambiguous associations; overlap tracking can still exchange identities when people cross.

### 9. QR range cross-reference (phase 2)

**Before:** Alerts from a person with a known badge are attributed to that worker; others are marked as not identified. Sightings, repeated every 15 seconds while a badge stays in view, feed attendance (Section 4.7) and place the worker in the camera's zone (Section 4.4); unknown or revoked codes are ignored with HTTP 202 so that they cannot block a camera's queue. Reading range, angle and lighting have not yet been measured with printed badges, so the 5–10 metre range in Section 3.4.1 remains an assumption.

**V9:** Alerts from a person with a known badge are attributed to that worker; others are marked as not identified. Sightings, repeated every 15 seconds while a badge stays in view, feed attendance (Section 4.7) and place the worker in the camera's zone (Section 4.4); unknown or revoked codes are ignored with HTTP 202 so that they cannot block a camera's queue. The test-video evidence demonstrates badge attribution, while physical range, angle and lighting limits require measurement with printed badges.

### 10. Unmeasured QR distance (phase 2)

**Before:** QR code identification depends on camera distance and angle: at ranges beyond approximately 10 metres, or when helmets are tilted away from the camera, the QR may not be readable. Strategic camera placement at key checkpoints mitigates this, but full-site individual tracking is not guaranteed. Continuous camera monitoring raises privacy concerns that require transparent worker consent processes and clear data handling policies. The Smart Vest and gas monitors cover areas outside camera zones only within Wi-Fi range, and the MQ-2 reading is an uncalibrated estimate. The workforce activity monitoring component can only track workers in areas with camera coverage.

**V9:** QR code identification depends on camera distance, angle, lighting and badge size; the prototype has no experimentally established maximum reading distance. Strategic camera placement at key checkpoints mitigates this, but full-site individual tracking is not guaranteed. Continuous camera monitoring raises privacy concerns that require transparent worker consent processes and clear data handling policies. The Smart Vest and gas monitors cover areas outside camera zones only within Wi-Fi range, and the MQ-2 reading is an uncalibrated estimate. The workforce activity monitoring component can only track workers in areas with camera coverage.

### 11. Hardware design versus bench assembly (phase 1)

**Before:** For areas outside camera coverage, a lightweight Smart Vest built around the ESP32 microcontroller provides supplementary worker tracking. The vest is deliberately minimal: a GPS module (NEO-6M) for location and a tactile SOS panic button for emergencies. Fixed ESP32 monitors with an MQ-2 sensor [21] watch each zone for flammable gas. Figure 3.6 shows their block diagram.

**V9:** The supplementary IoT design uses an ESP32 vest with an SOS button and provision for a NEO-6M GPS receiver, plus fixed ESP32 gas monitors using an MQ-2 sensor [21]. One ESP32 exercised the SOS and gas-monitor roles on the bench; the GPS receiver was not fitted during those tests. Separate vest and fixed-monitor boards represent the intended site arrangement. Figure 3.6 shows this design.

### 12. Location source and GPS readiness (phase 1)

**Before:** This design reflects the project’s camera-first philosophy—the vest exists to fill gaps, not to serve as the primary monitoring layer. The SOS button triggers an immediate high-priority alert through all channels when pressed, and the GPS module transmits the worker’s coordinates at configurable intervals so the system can track location in zones without camera coverage.

**V9:** The vest supplements camera coverage through manual SOS and a telemetry interface that accepts location. The bench prototype demonstrates the SOS path over Wi-Fi. Coordinates supplied by simulation or a configured fallback are not GPS measurements; measured positioning requires the receiver. Camera-based worker location independently identifies the camera zone rather than an exact worker coordinate.

### 13. Objective 8 hardware scope (phase 2)

**Before:** Build a lightweight IoT Smart Vest with GPS tracking and an SOS panic button to provide supplementary worker location data and emergency alerts in areas outside camera coverage. The vest reports over Wi-Fi, and fixed gas monitors watch each zone; both are built and bench-tested, without the GPS module (Section 4.2.2).

**V9:** Build a lightweight IoT Smart Vest with GPS tracking and an SOS panic button to provide supplementary worker location data and emergency alerts in areas outside camera coverage. The vest reports over Wi-Fi, and fixed gas monitors watch each zone; both roles were bench-tested on one ESP32, without the GPS module (Section 4.2.2).

### 14. System overview GPS claim (phase 2)

**Before:** On the site itself, the primary edge devices are AI cameras running YOLOv11 inference for both PPE detection and QR-based worker identification. Each worker wears a helmet with a unique printed QR code, which the same camera reads to establish identity without requiring any electronics on the person. A Smart Vest with GPS and SOS covers workers outside camera view, and fixed monitors watch zones for gas (Section 4.2.2). Everything converges at the backend server, which processes incoming data, evaluates alert rules, generates compliance records, and pushes updates to both the web dashboard and the mobile app in real time. Figure 3.1 shows the use cases of Table 3.5, and Figure 3.2 places the system among the people and devices around it.

**V9:** On the site itself, the primary edge devices are AI cameras running YOLOv11 inference for both PPE detection and QR-based worker identification. Each worker wears a helmet with a unique printed QR code, which the same camera reads to establish identity without requiring any electronics on the person. The supplementary design provides GPS and SOS telemetry and fixed zone gas monitoring; one ESP32 demonstrated SOS and gas on the bench without a fitted GPS receiver (Section 4.2.2). Everything converges at the backend server, which processes incoming data, evaluates alert rules, generates compliance records, and pushes updates to both the web dashboard and the mobile app in real time. Figure 3.1 shows the use cases of Table 3.5, and Figure 3.2 places the system among the people and devices around it.

### 15. Dashboard location source (phase 2)

**Before:** The React.js dashboard is organized around a central site view with worker avatars at their current GPS-derived positions, color-coded by status: green for normal, yellow for a warning condition, red for an active alert. Surrounding the main view are panel components for the live alert feed, worker status cards, activity monitoring charts, and incident history. All data updates arrive over WebSocket and trigger targeted component re-renders rather than full page refreshes.

**V9:** The React.js dashboard is organized around a central site view with worker markers from the available vest coordinates or camera-zone attribution, color-coded by status: green for normal, yellow for a warning condition, red for an active alert. Surrounding the main view are panel components for the live alert feed, worker status cards, activity monitoring charts, and incident history. All data updates arrive over WebSocket and trigger targeted component re-renders rather than full page refreshes.

### 16. Cross-platform push guarantee (phase 1)

**Before:** The app communicates with the same Django REST backend used by the web dashboard. Authentication uses JWT tokens stored securely in the device keychain. Real-time alert delivery uses Firebase Cloud Messaging (FCM), which provides reliable push notifications even when the app is backgrounded or the device is locked. For live data when the app is in the foreground, a WebSocket connection provides the same real-time stream as the web dashboard.

**V9:** The app uses the dashboard’s Django REST API, with JWT tokens stored in the native keychain or keystore. Foreground updates use WebSocket. Android includes FCM token registration and notification-tap routing, verified with mocked services; physical-device push delivery is a separate acceptance check. The implemented iOS path uses the live socket (Section 4.6.3).

### 17. Mobile feature list versus delivered screens (phase 1)

**Before:** The mobile app provides four primary capabilities. First, a live alert feed showing all active alerts with severity color-coding, source identification (camera or vest), and timestamp, with one-tap navigation to detailed alert views. Second, a worker status screen showing all registered workers with their current location zone, compliance status, and status badge (active, warning, SOS, offline). Third, push notifications for critical alerts (PPE violations, SOS, inactivity, zone breaches) that function even when the app is not in the foreground. Fourth, an activity summary view where supervisors can check any worker’s zone history, violation record, time worked, and break periods for the current shift.

**V9:** The mobile interface has five tabs: Alerts, Map, Cameras, Workers and Settings. Officers and Admins can inspect and resolve alerts, view worker presence and zone information, and monitor the site map and camera pictures. Admins can switch camera danger areas on or off. Settings includes notification preferences. Worker activity timelines and compliance reports are accessed through the web command centre.

### 18. Mobile administration and proposed wireframes (phase 1)

**Before:** For users with Admin role privileges, the mobile app exposes an alert configuration interface. Admins can enable or disable specific alert categories (PPE violations, fall detection, fire and smoke, SOS alerts, zone breaches, inactivity alerts), set custom threshold values for each category (inactivity timeout, zone boundary parameters, fall persistence duration), manage hot work permits for zones where welding or cutting is scheduled, configure notification routing (which roles receive which alert types), and set shift schedules that determine when monitoring is active. All configuration changes sync immediately to the backend and take effect across the entire system. Figure 3.8 shows wireframes of the main screens.

**V9:** Administrative tasks are divided between clients. The web dashboard provides alert rules, thresholds, hot-work permits, worker registration, zone editing and report generation. The mobile client provides monitoring, response and the camera-area toggle described above. Figure 3.8 retains the initial interface proposal: its Activity and Alert settings screens are design concepts, not screenshots of delivered mobile features. Section 4.6 describes the implemented screens.

### 19. Web versus mobile administration (phase 1)

**Before:** The admin interface, accessible through both the web dashboard and the mobile app, handles site configuration and worker management. Admins can register workers and assign QR codes to their profiles, draw geofence zones on the site map, configure alert and notification preferences, and generate or download PDF compliance reports for any date range. Access is role-gated: Admin, Safety Officer, and read-only Viewer roles are defined with corresponding permission sets enforced at the API level.

**V9:** The web administration interface handles site configuration, worker registration and QR badges, zone polygons, alert rules, permits and compliance reports. Mobile access supports the monitoring and response functions in Section 3.6, including Admin control of camera-area activation. Admin, Safety Officer and Viewer permissions are enforced by the API; client access does not imply that every web management screen also exists in the app.

### 20. Activity versus inferred break behaviour (phase 1)

**Before:** Beyond safety compliance, the vision pipeline is extended to serve as a workforce activity monitoring layer. Using the same YOLOv11 person detection output, the system tracks three key metrics. Activity tracking logs when each detected worker enters and exits designated work zones, producing timestamped records of zone presence duration. Break detection identifies workers who remain stationary beyond a configurable threshold (default: 15 minutes) or who leave their assigned zone for extended periods, flagging these as break events. Inactivity monitoring raises an alert when a worker shows no detectable movement for a prolonged duration, which may indicate injury, distress, or a safety concern requiring immediate investigation.

**V9:** The workforce module records presence and idleness from camera sightings and vest telemetry. Identified sightings create attendance records; a prolonged absence closes the session at the last sighting. A tracked person whose image-space movement remains below a threshold for the configured timeout can raise an inactivity alert. Idleness is an observed condition, not proof of a break, distress or absence from work; Section 4.7 explains the implemented rules.

### 21. Activity display and heat-map claims (phase 1)

**Before:** All activity data is stored in PostgreSQL with worker ID, zone ID, and timestamp fields, making it queryable by date range, worker, or zone. This data feeds into both the web dashboard (where it appears as activity charts and zone utilization heat maps) and the mobile app (where supervisors can check any worker’s current status and recent activity history). Figure 3.5 shows this pipeline.

**V9:** Activity records contain worker, zone and timestamp information and support per-worker daily timelines and attendance summaries. The web Workers page and generated reports expose these records; the mobile client shows worker status rather than a dedicated activity-history screen. Figure 3.5 describes the activity data flow.

### 22. Conclusion incorrectly says only testing remains (phase 1)

**Before:** All ten objectives have working software. Eight are integrated or tested end to end, one (the PPE model) is evaluated offline only, and the Smart Vest of objective 8 is bench-tested without GPS. The remaining gaps are evaluation with real cameras and devices rather than missing features.

**V9:** The prototype delivers an integrated camera-to-dashboard workflow with mobile monitoring, reports, and bench-tested SOS and gas telemetry. Table 6.1 compares each original objective with its implementation and evidence. Design changes include retaining permitted fire alerts and concentrating administrative functions on the web. GPS positioning, the originally proposed mobile administration screens and full field acceptance are not established by the reported demonstrations.

### 23. Chapter 5 denies recorded physical bench tests (phase 1)

**Before:** Table IV.2 records the end-to-end exercises, each against real running services. They show that the parts exchange real payloads correctly, but each has a stated boundary: the camera features used test videos rather than a site camera, and none used a phone receiving push or an assembled vest.

**V9:** Table IV.2 records exercises across running services, using injected events, test videos, a webcam and, on 4 November, a physical ESP32 bench assembly with SOS and MQ-2 gas sensing. The bench evidence does not include GPS or a wearable field deployment. Mobile exercises used the web build at phone-sized viewports and do not establish delivery of push notifications to a physical phone.

### 24. No physical evidence versus bench and webcam records (phase 1)

**Before:** Testing was organised around the requirements traceability matrix in the repository, which links each functional (FR) and non-functional (NFR) requirement to its code, tests and evidence. A requirement's status rises through five levels: Coded, Tested (automated tests cover it), Integrated (verified end to end across running services), Physical (verified with real hardware or a real camera scene) and Accepted (agreed with the supervisor). No requirement has reached Physical or Accepted yet, and the acceptance targets are the team's proposals.

**V9:** Testing links each functional and non-functional requirement to code, tests and recorded evidence. Automated checks, integrated service exercises and physical observations are reported separately. The ESP32 SOS and gas paths have physical bench evidence, and some camera paths have webcam observations; neither establishes full site acceptance. The acceptance targets are the team’s proposals, and no supervisor acceptance is claimed.

### 25. Phone claim versus browser viewport (phase 2)

**Before:** Map and live picture with area outline; an area switched off on the phone stopped at the camera within 15 s

**V9:** Map and live picture with area outline; an area switched off in the mobile web build stopped at the camera within 15 s

### 26. Head-count heuristic versus guarantee (phase 2)

**Before:** Cameras also locate workers who wear no vest (workers/location.py): a badge sighting places the worker in that camera's zone, current for 60 seconds and then shown as last seen. Each camera reports how many people it sees, and a zone's head count is the larger of its identified workers and its cameras' counts, combined by the largest count when their views overlap, so nobody is counted twice. Over-capacity alerts use hysteresis, ten seconds over the limit to alert and sixty within it to re-arm, because head counts are noisy.

**V9:** Cameras also locate workers who wear no vest (workers/location.py): a badge sighting places the worker in that camera's zone, current for 60 seconds and then shown as last seen. Each camera reports how many people it sees, and a zone's head count is the larger of its identified workers and its cameras' counts, combined by the largest count when their views overlap, as a heuristic to reduce duplicate counting. Partially overlapping views can undercount distinct people; this does not establish the no-double-counting acceptance target of FR-31. Over-capacity alerts use hysteresis, ten seconds over the limit to alert and sixty within it to re-arm, because head counts are noisy.

### 27. Statistical upper-bound overclaim (phase 2)

**Before:** All 525 automated tests pass. On a single Apple M4 host, events reached the dashboard with a 95th-percentile latency of 42 ms, all 100 events queued during a five-minute outage were stored exactly once about 30 s after the API returned, a two-hour soak missed none of 1,431 probes, and the full detector set, including fire, ran at 16 frames per second on the laptop GPU. The PPE model measured mAP@0.5 of 0.562 on the held-out split, but missing-equipment classes remain weak (no-gloves 0.062, no-boots 0.130) and the published split places near-duplicate images in both training and test data, so the score is an upper bound; the fire and smoke model reached 0.787. The camera features were verified end to end with test videos; QR range tests, push delivery to a phone and footage from a real site are outstanding.

**V9:** All 525 automated tests pass. On a single Apple M4 host, events reached the dashboard with a 95th-percentile latency of 42 ms, all 100 events queued during a five-minute outage were stored exactly once about 30 s after the API returned, a two-hour soak missed none of 1,431 probes, and the full detector set, including fire, ran at 16 frames per second on the laptop GPU. The PPE model measured mAP@0.5 of 0.562 on the held-out split, but missing-equipment classes remain weak (no-gloves 0.062, no-boots 0.130) and the published split places near-duplicate images in both training and test data, so the score may be optimistic because of split leakage; the fire and smoke model reached 0.787. The camera features were verified end to end with test videos; QR range tests, push delivery to a phone and footage from a real site are outstanding.

### 28. Statistical upper-bound overclaim (phase 2)

**Before:** On the held-out split the model reaches mAP@0.5 of 0.562 and mAP@0.5:0.95 of 0.345, with precision 0.467 and recall 0.728 (Table 4.6). Worn equipment is recognised reliably: helmet, vest and boots exceed 0.95. Missing equipment, the condition the system exists to detect, is recognised poorly (no-gloves 0.062, no-boots 0.130, no-helmet 0.309), because absence must be inferred and the negative classes are under-represented. Better data for these classes is the most valuable improvement, and the split leakage makes every figure an upper bound.

**V9:** On the held-out split the model reaches mAP@0.5 of 0.562 and mAP@0.5:0.95 of 0.345, with precision 0.467 and recall 0.728 (Table 4.6). Worn equipment is recognised reliably: helmet, vest and boots exceed 0.95. Missing equipment, the condition the system exists to detect, is recognised poorly (no-gloves 0.062, no-boots 0.130, no-helmet 0.309), because absence must be inferred and the negative classes are under-represented. Better data for these classes is the most valuable improvement, and split leakage limits the independence of these estimates.

### 29. Image mAP versus event acceptance (phase 1)

**Before:** These figures are an upper bound for two reasons. First, the published split is not independent (Section 4.3.1): 573 source groups and 30 exact-duplicate groups span the training and test splits, so part of the test score measures recall of near-copies. Second, image-level mAP is not alert quality: an alert also depends on the grouping of detections per person, persistence and cooldown, none evaluated on video. A defensible claim needs the group-constrained re-split and, above all, sealed target-camera footage with hard negatives, scored per event.

**V9:** These image-level scores do not establish field alert accuracy. The dataset audit found 573 source groups and 30 exact-duplicate groups represented across more than one split, compromising independence (Section 4.3.1). Image mAP also excludes event grouping, persistence and cooldown behaviour. Evaluation against FR-04 therefore requires an independent target-camera set scored per event and episode; the reported mAP is not a measurement of that acceptance criterion.

### 30. Outcome table statistical claim (phase 2)

**Before:** Offline evaluation, upper bound (mAP@0.5 0.562); live webcam runs

**V9:** Image evaluation on a non-independent split (mAP@0.5 0.562); live webcam runs

### 31. Unquantified leakage effect (phase 2)

**Before:** The published split (Table 4.4) is not independent. The repository audit (audit_dataset.py) found 573 source groups and 30 groups of exact duplicates with members in more than one split, and 69 groups of identical images with conflicting labels. Test images therefore have near-copies in training, which inflates the scores below. A group-constrained re-split (3,598 / 771 / 771 images) has been generated but is held back until the label conflicts are resolved.

**V9:** The published split (Table 4.4) is not independent. The repository audit (audit_dataset.py) found 573 source groups and 30 groups of exact duplicates with members in more than one split, and 69 groups of identical images with conflicting labels. Overlap between splits can make evaluation optimistic; its effect on the reported scores has not been quantified. A group-constrained re-split (3,598 / 771 / 771 images) has been generated but is held back until the label conflicts are resolved.

### 32. Conclusion statistical claim (phase 2)

**Before:** The measurements support the reliability of that software on a single host: a 95th-percentile event-to-dashboard latency of 42 ms, exactly-once delivery of 100 events across a five-minute outage with recovery in about 30 seconds, 16 frames per second for the full detector set on the laptop GPU, a two-hour soak without a missed probe, and 525 passing automated tests. They do not yet support a claim about detection accuracy on a real site. The PPE model recognises missing equipment poorly, its test score is inflated by a leaking dataset split, and fall, fire and QR detection have not been evaluated on real footage. Table 6.1 compares each objective with what was delivered.

**V9:** The measurements support the reliability of that software on a single host: a 95th-percentile event-to-dashboard latency of 42 ms, exactly-once delivery of 100 events across a five-minute outage with recovery in about 30 seconds, 16 frames per second for the full detector set on the laptop GPU, a two-hour soak without a missed probe, and 525 passing automated tests. They do not yet support a claim about detection accuracy on a real site. The PPE model recognises missing equipment poorly, its test score may be optimistic because of split leakage, and fall, fire and QR detection have not been evaluated on real footage. Table 6.1 compares each objective with what was delivered.

### 33. Discussion statistical claim (phase 2)

**Before:** The software results are strong within their scope. Producers can no longer write anonymously, events survive outages and restarts exactly once, live updates reach clients in tens of milliseconds, and the attendance and report figures reconcile with the stored records. The detection results are weaker. The PPE model is good at confirming that equipment is worn and poor at noticing that it is missing, and the held-out score is inflated by the dataset split, so the system's core detection claim is the least proven part of the project.

**V9:** The software results are strong within their scope. Producers can no longer write anonymously, events survive outages and restarts exactly once, live updates reach clients in tens of milliseconds, and the attendance and report figures reconcile with the stored records. The detection results are weaker. The PPE model is good at confirming that equipment is worn and poor at noticing that it is missing, and the held-out score may be optimistic because of split leakage, so the system's core detection claim is the least proven part of the project.

### 34. Unsubstantiated PPE training epoch counts (phase 2)

**Before:** The model was fine-tuned from COCO-pretrained YOLO11-medium weights with the settings in Table 4.5, recorded in the exported run manifest, replacing an earlier nano model trained at 416 pixels (mAP@0.5 0.544). The team's Colab record shows early stopping after 102 of 150 epochs, with the best weights at epoch 77. Figure 4.1, drawn from the exported run, summarises the path from data to deployed weights.

**V9:** The model was fine-tuned from COCO-pretrained YOLO11-medium weights with the settings in Table 4.5, recorded in the exported run manifest, replacing an earlier nano model trained at 416 pixels (mAP@0.5 0.544). The exported manifest specifies a 150-epoch budget with early-stopping patience of 25; it does not establish the claimed completed-epoch and best-epoch numbers. Figure 4.1, drawn from the exported run, summarises the path from data to deployed weights.

### 35. Training table epoch provenance (phase 2)

**Before:** Recorded run stopped after 102 epochs; best at epoch 77

**V9:** Maximum budget; patience 25, as recorded in the manifest

### 36. Gas calibration terminology (phase 2)

**Before:** One ESP32 DevKit [23] runs both field devices on the bench (Figure 3.6, Tables 4.2 and 4.3): the vest, with an SOS button (its NEO-6M GPS is not yet fitted), and a gas monitor, with an MQ-2 sensor [21]; on a site they are separate boards. The firmware (firmware/smart_vest) raises SOS on a press, cancels it on a three-second hold and counts repeated presses; the monitor warms up, calibrates in clean air and estimates LPG-equivalent ppm. On the bench, each SOS alert was stored within a second, and lighter gas raised a zone GAS alert within one report.

**V9:** One ESP32 DevKit [23] runs both field devices on the bench (Figure 3.6, Tables 4.2 and 4.3): the vest, with an SOS button (its NEO-6M GPS is not yet fitted), and a gas monitor, with an MQ-2 sensor [21]; on a site they are separate boards. The firmware (firmware/smart_vest) raises SOS on a press, cancels it on a three-second hold and counts repeated presses; the monitor warms up, estimates a clean-air baseline and reports uncalibrated LPG-equivalent ppm. On the bench, each SOS alert was stored within a second, and lighter gas raised a zone GAS alert within one report.

### 37. Gas threshold is not certified concentration (phase 2)

**Before:** The vest posts its position and SOS state to /api/v1/vests/telemetry/, or through a Mosquitto broker [24] (Figure 4.8); a monitor posts its reading to /api/v1/gas-monitors/telemetry/, each with its own device token. A reading of 2,000 ppm or more, about a tenth of LPG's lower explosive limit, raises one critical GAS alert naming the monitor's zone, re-armed after a minute below it or once resolved. A labelled simulator drives both paths, excluded from attendance and reports.

**V9:** The vest posts its position and SOS state to /api/v1/vests/telemetry/, or through a Mosquitto broker [24] (Figure 4.8); a monitor posts its reading to /api/v1/gas-monitors/telemetry/, each with its own device token. An estimated reading of 2,000 ppm or more is the prototype trigger for one critical GAS alert naming the monitor's zone, re-armed after a minute below it or once resolved. A labelled simulator drives both paths, excluded from attendance and reports.

### 38. Retention command versus scheduled service (phase 2)

**Before:** The system needs a relational database (PostgreSQL) that stores each camera event exactly once under its event identifier, keeps every alert with its worker, zone, permit, model version and snapshot, records attendance at the time of the event so that late deliveries merge into their session, and holds only a hash of each device key. Snapshots are deleted after the retention period while their alerts are kept. Figure 4.2 shows the data model and Appendix III the tables.

**V9:** The system needs a relational database (PostgreSQL) that stores each camera event exactly once under its event identifier, keeps every alert with its worker, zone, permit, model version and snapshot, records attendance at the time of the event so that late deliveries merge into their session, and holds only a hash of each device key. The retention command deletes expired snapshots while keeping alerts; periodic execution must be configured for automatic retention. Figure 4.2 shows the data model and Appendix III the tables.

### 39. Retention claim in feasibility table (phase 2)

**Before:** Camera monitoring needs informed worker consent and signage. Badges carry a random code, not personal data; snapshots are visible only to signed-in users, deleted after 30 days and can be switched off. The system informs the officer and makes no disciplinary decision.

**V9:** Camera monitoring needs informed worker consent and signage. Badges carry a random code, not personal data; snapshots are visible only to signed-in users, eligible for deletion after 30 days by the retention command and can be switched off. The system informs the officer and makes no disciplinary decision.

### 40. Retention scheduling (phase 2)

**Before:** Each AI alert carries its evidence (FR-29): the confidence, the weights that produced it (file name and the first 12 hex digits of its SHA-256) and a JPEG of the unannotated frame that confirmed it, at most 640 pixels wide, sent with the event from the outbox. The server accepts a JPEG of up to 512 KB, stores it once per event and serves it only to signed-in users; snapshots can be switched off, and a daily command deletes them after a retention period (30 days by default) while keeping the alert.

**V9:** Each AI alert carries its evidence (FR-29): the confidence, the weights that produced it (file name and the first 12 hex digits of its SHA-256) and a JPEG of the unannotated frame that confirmed it, at most 640 pixels wide, sent with the event from the outbox. The server accepts a JPEG of up to 512 KB, stores it once per event and serves it only to signed-in users; snapshots can be switched off, and a retention command deletes expired images (30 days by default) while keeping the alert; deployment must schedule that command.

### 41. Throughput table omits one raw run (phase 2)

**Before:** Tables 5.2 to 5.5 report the non-functional measurements. Each table states its sample size and settings, and every run is kept, including failures, so a result can be traced to the commit and machine that produced it.

**V9:** Tables 5.2 to 5.5 report the non-functional measurements. Each table states its sample size and settings, and representative runs, including failures, are tabulated; the raw logs preserve additional runs and their machine and commit details.

### 42. Unsupported stage timing summary (phase 2)

**Before:** Throughput (NFR-04): the full detector set was timed on the 517 test images at 1280×720, detection and decoding only, so camera frame rates are at most these figures. On the laptop GPU the pipeline reached 13.4 and 15.7 FPS against a target of 10, and 15.8 and 16.1 FPS once the trained fire model was added on 27 October; on the CPU it managed about 10 FPS, so the GPU became the default (Table 5.4). On the GPU the PPE model takes a median of 44.8 ms per frame, and the person/vehicle, pose, QR and fire stages 15–18 ms on the frames they run.

**V9:** Throughput (NFR-04): the full detector set was timed on the 517 test images at 1280×720, detection and decoding only, so camera frame rates are at most these figures. On the laptop GPU the pipeline reached 13.4 and 15.7 FPS against a target of 10, and 15.8 and 16.1 FPS once the trained fire model was added on 27 October; on the CPU it managed about 10 FPS, so the GPU became the default (Table 5.4). Stage timings vary by run; the table reports total-frame timing and throughput, including the sampled auxiliary detectors.

### 43. Diagram consistency guarantee (phase 2)

**Before:** Figure 4.7 shows the camera pipeline's structure: main() owns the capture loop and one helper per concern, each free of camera and model imports so that it can be unit-tested without OpenCV, a GPU or weights. The script that draws Figures 4.2 and 4.7 checks every name against the code, so the figures cannot drift from the implementation.

**V9:** Figure 4.7 shows the camera pipeline's structure: main() owns the capture loop and one helper per concern, each free of camera and model imports so that it can be unit-tested without OpenCV, a GPU or weights. The diagram generator checks component names against the code when run; the figures represent that generation snapshot.

### 44. Test totals, dates and environment (phase 3)

**Before:** Table 5.1 lists the automated suites. All 525 tests passed when they were re-run for this report on 4 November 2026, up from 59 in the previous revision. Decision logic on the camera side (PPE episodes, fall, inactivity, proximity and fire confirmation) is kept free of OpenCV and model imports, which lets it run under the backend test command without a camera, a GPU or weights. The web frontend has no unit tests; its lint check and production build are run instead, and its behaviour was checked in the browser (Table IV.2).

**V9:** Table 5.1 lists the automated checks rerun on 5 November 2026: 529 passed, including 32 mobile tests. The backend rerun used SQLite; PostgreSQL results are retained as earlier evidence in Table IV.3. The nine firmware checks compile and exercise host-side logic rather than proving an ESP32 upload; the physical bench observations are listed separately in Table IV.2. Web lint and production build, and mobile lint and type checks, also passed.

### 45. Abstract test count (phase 3)

**Before:** All 525 automated tests pass. On a single Apple M4 host, events reached the dashboard with a 95th-percentile latency of 42 ms, all 100 events queued during a five-minute outage were stored exactly once about 30 s after the API returned, a two-hour soak missed none of 1,431 probes, and the full detector set, including fire, ran at 16 frames per second on the laptop GPU. The PPE model measured mAP@0.5 of 0.562 on the held-out split, but missing-equipment classes remain weak (no-gloves 0.062, no-boots 0.130) and the published split places near-duplicate images in both training and test data, so the score may be optimistic because of split leakage; the fire and smoke model reached 0.787. The camera features were verified end to end with test videos; QR range tests, push delivery to a phone and footage from a real site are outstanding.

**V9:** All 529 automated checks passed in the 5 November rerun. On a single Apple M4 host, events reached the dashboard with a 95th-percentile latency of 42 ms, all 100 events queued during a five-minute outage were stored exactly once about 30 s after the API returned, a two-hour soak missed none of 1,431 probes, and the full detector set, including fire, ran at 16 frames per second on the laptop GPU. The PPE model measured mAP@0.5 of 0.562 on the held-out split, but missing-equipment classes remain weak (no-gloves 0.062, no-boots 0.130) and the published split places near-duplicate images in both training and test data, so the score may be optimistic because of split leakage; the fire and smoke model reached 0.787. The camera features were verified end to end with test videos; QR range tests, push delivery to a phone and footage from a real site are outstanding.

### 46. Conclusion test count (phase 3)

**Before:** The measurements support the reliability of that software on a single host: a 95th-percentile event-to-dashboard latency of 42 ms, exactly-once delivery of 100 events across a five-minute outage with recovery in about 30 seconds, 16 frames per second for the full detector set on the laptop GPU, a two-hour soak without a missed probe, and 525 passing automated tests. They do not yet support a claim about detection accuracy on a real site. The PPE model recognises missing equipment poorly, its test score may be optimistic because of split leakage, and fall, fire and QR detection have not been evaluated on real footage. Table 6.1 compares each objective with what was delivered.

**V9:** The measurements support the reliability of that software on a single host: a 95th-percentile event-to-dashboard latency of 42 ms, exactly-once delivery of 100 events across a five-minute outage with recovery in about 30 seconds, 16 frames per second for the full detector set on the laptop GPU, a two-hour soak without a missed probe, and 529 passing automated checks in the 5 November rerun. They do not yet support a claim about detection accuracy on a real site. The PPE model recognises missing equipment poorly, its test score may be optimistic because of split leakage, and fall, fire and QR detection have not been evaluated on real footage. Table 6.1 compares each objective with what was delivered.

### 47. Feasibility test count (phase 3)

**Before:** Feasible. Every component uses mature open-source frameworks, the full detector set runs at 16 FPS on a laptop GPU and 525 automated tests pass. The open risk is detection of missing equipment (Section 5.5).

**V9:** Feasible. Every component uses mature open-source frameworks, the full detector set runs at 16 FPS on a laptop GPU and 529 automated checks passed in the 5 November rerun. The open risk is detection of missing equipment (Section 5.5).

### 48. Objective 5 versus delivered mobile scope (phase 1)

**Before:** Build a cross-platform mobile application (React Native) that enables safety officers to receive push notifications for critical alerts, view live worker status, and allows administrators to configure and manage alert settings remotely.

**V9:** Build a cross-platform React Native client for alerts and worker monitoring, with push notification support. Remote mobile administration was an original design objective; the delivered client concentrates on monitoring and response, while full configuration remains on the web (Sections 3.6 and 4.6).

### 49. Abstract one-board bench configuration (phase 2)

**Before:** The implemented system combines a ten-class YOLO11-medium PPE detector that raises one alert per person per violation, QR badge identification that also places workers in a camera's zone, pose-based fall detection, per-person vehicle proximity warnings, danger areas drawn on the live camera picture, inactivity tracking and a trained fire and smoke detector whose severity follows hot-work permits. Camera events, with their evidence frame and model version, are buffered in a local outbox and posted with per-camera device tokens to a Django REST and WebSocket backend on PostgreSQL, which provides role-based access control, configurable alert rules, push and e-mail notification, zone head counts, automatic attendance and idle timelines, and DOCX and PDF reports that carry the evidence. A React command centre with a live camera grid and a site map showing every camera, and a React Native (Expo) mobile application with the same map and live pictures, are the clients. The Smart Vest (an ESP32 with an SOS button) and a fixed zone gas monitor (an ESP32 with an MQ-2 sensor) were bench-tested over Wi-Fi; the vest's GPS module is not yet fitted.

**V9:** The implemented system combines a ten-class YOLO11-medium PPE detector that raises one alert per person per violation, QR badge identification that also places workers in a camera's zone, pose-based fall detection, per-person vehicle proximity warnings, danger areas drawn on the live camera picture, inactivity tracking and a trained fire and smoke detector whose severity follows hot-work permits. Camera events, with their evidence frame and model version, are buffered in a local outbox and posted with per-camera device tokens to a Django REST and WebSocket backend on PostgreSQL, which provides role-based access control, configurable alert rules, push and e-mail notification, zone head counts, automatic attendance and idle timelines, and DOCX and PDF reports that carry the evidence. A React command centre with a live camera grid and a site map showing every camera, and a React Native (Expo) mobile application with the same map and live pictures, are the clients. The Smart Vest SOS role and fixed zone gas-monitor role were bench-tested over Wi-Fi on one ESP32 with an SOS button and MQ-2 sensor; the vest's GPS module is not yet fitted.

### 50. Literature comparison contradicts mobile scope (phase 1)

**Before:** However, they remain fundamentally manual: a human must observe a violation, open the app, and log it. They do not detect hazards autonomously, do not integrate with IoT sensors or cameras, and do not provide real-time monitoring of worker vitals or location. They are essentially digital clipboards. Site-Safe takes the mobile component further: the mobile app is not just a reporting tool but a real-time monitoring interface connected to an autonomous detection backend, receiving push alerts the instant a hazard is detected and enabling administrators to configure the entire alert system remotely.

**V9:** Inspection and checklist workflows rely on human observations, whereas Site-Safe connects camera detections and sensor telemetry to a shared incident record. The comparison concerns this project’s implemented workflow, rather than a claim that commercial platforms have no automation or sensor integrations. Site-Safe’s mobile client supports live monitoring and response; administrative configuration remains primarily in the web dashboard.

### 51. Unsupported universal novelty claim (phase 1)

**Before:** The table above makes the gap plain. No existing system, commercial or academic, combines computer vision-based PPE detection with QR-based individual worker identification, workforce activity monitoring, automated compliance documentation, a centralized web dashboard, and a mobile application for real-time alerts and administration. Site-Safe is designed to be that system.

**V9:** Table 2.1 compares the reviewed systems with the combination developed in this project: PPE detection, QR-based worker attribution, activity records, compliance documents, a web command centre and mobile monitoring. These selected sources motivate the integration; they do not establish that no commercial or research system offers a comparable combination.

### 52. CI configuration versus execution (phase 2)

**Before:** Four kinds of evidence are used. Automated unit and integration tests run on every change. End-to-end exercises start the real services and drive them with real payloads: camera events, vest telemetry, browser sessions and app sessions. Measurement scripts in tools/measure/ produce the performance and reliability tables; each saves its raw results together with the machine, the git commit and its settings, and a table generator turns them into the tables below, so no number is copied by hand. Model evaluation uses Ultralytics on the held-out test split.

**V9:** Four kinds of evidence are used. Automated unit and integration suites were run during development and the report audit; a configured CI workflow is distinct from a verified CI run. End-to-end exercises start the real services and drive them with real payloads: camera events, vest telemetry, browser sessions and app sessions. Measurement scripts in tools/measure/ produce the performance and reliability tables; each saves its raw results together with the machine, the git commit and its settings, and a table generator turns them into the tables below, so no number is copied by hand. Model evaluation uses Ultralytics on the held-out test split.

### 53. Single-host measurements versus hardware network test (phase 2)

**Before:** All tests and measurements ran on the development machine: an Apple M4 laptop with 16 GB of memory running macOS, with Python 3.14.3, Node.js 25.8.1 and PostgreSQL 18.3. The backend suite runs on both SQLite and PostgreSQL, because several defects appeared only on PostgreSQL (Table IV.3). Measurements used simulator device tokens, so their alerts are labelled SIMULATED and never reach reports, and no measurement yet crosses a network to a second device.

**V9:** All tests and measurements ran on the development machine: an Apple M4 laptop with 16 GB of memory running macOS, with Python 3.14.3, Node.js 25.8.1 and PostgreSQL 18.3. The backend suite runs on both SQLite and PostgreSQL, because several defects appeared only on PostgreSQL (Table IV.3). Measurements used simulator device tokens, so their alerts are labelled SIMULATED and never reach reports, and the performance measurements in Section 5.6 are single-host; the separate ESP32 bench demonstrations used Wi-Fi.

### 54. Future evaluation is not only rerunning scripts (phase 2)

**Before:** The second priority is physical verification: a QR range and lighting test with printed badges, an Android development build receiving push notifications and showing the map and camera screens, latency to a second device over a LAN, a staged fall recording, and a run of the docker-compose deployment and the CI workflow. The measurement scripts already exist, so each of these is a matter of running them on the demonstration setup.

**V9:** The second priority is physical verification: a QR range and lighting test with printed badges, an Android development build receiving push notifications and showing the map and camera screens, latency to a second device over a LAN, a staged fall recording, and a run of the docker-compose deployment and the CI workflow. Existing measurement tools support these checks, while physical-device builds, camera recordings and deployment configuration require their own setup and evidence.

### 55. Mobile push scope (phase 2)

**Before:** FCM alerts for SOS, PPE violations, zone breaches

**V9:** Android registration and tap routing; device delivery acceptance is separate

### 56. Mobile feature matrix (phase 2)

**Before:** Yes

**V9:** —

### 57. Mobile feature matrix (phase 2)

**Before:** Yes

**V9:** —

### 58. Mobile feature matrix (phase 2)

**Before:** Zone history, time worked, break periods per worker

**V9:** Web worker timeline and reports; no mobile activity screen

### 59. Mobile feature matrix (phase 2)

**Before:** No

**V9:** —

### 60. Mobile feature matrix (phase 2)

**Before:** Yes

**V9:** —

### 61. Mobile feature matrix (phase 2)

**Before:** Toggle specific alert categories on/off

**V9:** Web alert rules; mobile supports camera-area activation only

### 62. Mobile feature matrix (phase 2)

**Before:** No

**V9:** —

### 63. Mobile feature matrix (phase 2)

**Before:** Yes

**V9:** —

### 64. Mobile feature matrix (phase 2)

**Before:** Configure inactivity timeout, zone boundaries, alert routing

**V9:** Web alert configuration

### 65. Mobile feature matrix (phase 2)

**Before:** No

**V9:** —

### 66. Mobile feature matrix (phase 2)

**Before:** Yes

**V9:** —

### 67. Mobile feature matrix (phase 2)

**Before:** Assign alert types to specific roles

**V9:** Web rule notification flags and user preferences; no mobile role-routing editor

### 68. Mobile feature matrix (phase 2)

**Before:** No

**V9:** —

### 69. Mobile feature matrix (phase 2)

**Before:** Yes

**V9:** —

### 70. Mobile feature matrix (phase 2)

**Before:** Define active monitoring windows

**V9:** Initial design concept; no implemented mobile scheduling screen

### 71. Database evidence scope (phase 2)

**Before:** Pass on SQLite and PostgreSQL 18

**V9:** Pass on SQLite (5 Nov); PostgreSQL checked in earlier runs

### 72. Latest test count (phase 2)

**Before:** 28

**V9:** 32

### 73. Firmware tests versus board execution (phase 2)

**Before:** Pass; runs on the ESP32 (bench test)

**V9:** Pass in host-compiled logic checks; bench evidence in Table IV.2

### 74. Latest test total (phase 2)

**Before:** 525

**V9:** 529

### 75. Test total scope (phase 2)

**Before:** 

**V9:** Automated checks listed above

### 76. Latest test date (phase 2)

**Before:** All pass (4 Nov 2026)

**V9:** All pass (5 Nov 2026)

### 77. Mobile technology table count (phase 3)

**Before:** jest-expo (25 tests), ESLint, TypeScript

**V9:** jest-expo (32 tests in the 5 Nov rerun), ESLint, TypeScript

### 78. Comparison GPS hardware scope (phase 2)

**Before:** QR + GPS vest, zone gas monitors

**V9:** QR + SOS; gas bench test; GPS interface

### 79. FR-31 target not proven (phase 2)

**Before:** 31 tests; badge clip places the worker; crowd clip head counts with hysteresis

**V9:** 31 tests; badge clip places the worker; crowd clip head counts with hysteresis; overlap maximum is a heuristic, not cross-camera identity deduplication

### 80. FR-31 acceptance distinction (phase 2)

**Before:** Integrated (test videos)

**V9:** Integrated on test videos; full counting criterion not established

## Confirmation kept separate

Individual team tasks and effort remain for the team to confirm, as requested. No effort, signature, supervisor acceptance or Turnitin result was invented. Original functional acceptance targets remain targets; observed results retain their scope.

This pass corrects contradictions and evidence wording. It is not an institutional similarity scan or a claim that all project features passed final acceptance.
## Follow-up corrections from the rendered review

These changes supplement the 80 copy-and-patch edits above and are applied by `polish_report_v9.py`.

| Location | Before | V9 correction |
| --- | --- | --- |
| Figure 3.5 | Break detection and activity history on mobile | Presence/idleness pipeline, web timelines/report attendance and mobile worker status; no inference that idleness proves a break |
| Figure 4.1 | Throughput reference to Table 5.5 (soak) | Correct reference to Table 5.4 (throughput) |
| SDG discussion | Permits distinguish controlled work from uncontrolled fires | Permits record scheduled work for officer review |
| Fire overview | Construction-environment training dataset | Names D-Fire and links to §4.3.5 |
| System overview | YOLO performs PPE and QR identification | YOLO PPE plus OpenCV QR decoding |
| §3.3.5 | Pose model described as 6.4M parameters; genuine fall and instant push implied | Names YOLO11-nano Pose; describes posture-rule confirmation and configured notification path |
| §4.3.2 | Unsupported exact training epochs | States manifest budget and patience without editorial commentary about discarded claims |
| Table 2.1 | SafetyCulture has no IoT or dashboard, manual-only limitation | Sensor configuration not assessed; dashboard yes; comparison scoped to inspection workflows |
| Table 3.1 | SOS GPIO interrupt | GPIO polling, consistent with firmware |
| Use-case summary | Reports on both web and mobile | Reports on web; shared monitoring functions separately stated |
| Table 4.1 | CI running every suite | CI configured to run suites |
| Table 4.7 | Quality checks run in CI | Local checks; CI configured |
| Table IV.1 FR-28 | 25 mobile tests | 32 tests in the 5 November rerun, consistent with Table 5.1 |
| Layout | Narrow matrices, split rows and orphan headings | Wider Tables 2.1/3.2, repeat table headers, intact rows, headings kept with following content; compact defect-table paragraph spacing |
| Contents and lists | Inherited pagination | Regenerated against the V9 render |

Original V8 source hash preserved: `2c5cc321c18ff8f1917e0e791d3519f2822c89eb14af72a24f38083d3cc292de`.

### Final consistency check

- Figure 4.7: changed rules polling from 60 s to 15 s and sighting throttle from one minute to 15 s, matching `ai-module/inference.py` constants and Sections 4.2.1/4.3.6. Original editable figures remain untouched; V9 copies are retained.
- Section 3.10: narrowed the camera-coverage limitation to camera idleness; vest telemetry can also record presence.
- Section 6.1: replaced “QR models” with QR decoding, matching OpenCV implementation.
- Final render: 91 pages, 32 tables and 23 inline images. Contents/list page references remained stable after the final changes. V8 SHA-256 remains unchanged. No similarity service was run.
