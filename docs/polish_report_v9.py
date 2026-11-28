"""V9-only figure and pagination corrections following rendered review."""
from pathlib import Path
import sys, inspect, json
from docx import Document
from docx.shared import Inches, Pt
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
ROOT=Path(__file__).resolve().parent
FIG=ROOT/'report_review'/'v9_figures'
d=Document(ROOT/'SiteSafe_FYP_Report_V9.docx')
for p in d.paragraphs:
 if p.text.startswith('Figure 3.5:') and '\t' not in p.text:
  prior=p._p.getprevious()
  embed=prior.xpath('.//a:blip')[0].get(qn('r:embed'))
  d.part.related_parts[embed]._blob=(FIG/'fig_activity_pipeline.png').read_bytes()
 def subst(a,b):
  if a in p.text:
   text=p.text.replace(a,b)
   if p.runs:
    p.runs[0].text=text
    for r in p.runs[1:]:r.text=''
 if '\t' not in p.text:
  subst('; it does not establish the claimed completed-epoch and best-epoch numbers', '')
  subst('hot-work permits that distinguish scheduled flame work from uncontrolled fires','hot-work permits that record scheduled flame work for officer review')
  subst('fine-tuned on construction-environment fire and smoke datasets','fine-tuned on the D-Fire dataset described in Section 4.3.5')
  subst('for both PPE detection and QR-based worker identification','for PPE detection, alongside OpenCV QR-based worker identification')
  subst('A second inference model, YOLOv11-Pose (6.4M parameters)', 'A second inference model, YOLO11-nano Pose')
  subst('When a genuine fall is confirmed', 'When the posture rule confirms a fall event')
  subst('dispatched instantly through WebSocket and FCM push notifications', 'broadcast through WebSocket and passed to the configured notification path')
 if p.style.name.startswith('Heading'):
  p.paragraph_format.keep_with_next=True
# Use the available text width and readable table text for the inherited narrow matrices.
for t in d.tables:
 for row in t.rows:
  if row.cells[0].text=='FR-28':
   p=row.cells[2].paragraphs[0]
   p.runs[0].text=p.text.replace('25 tests;', '32 tests (5 Nov rerun);')
   for r in p.runs[1:]:r.text=''
  if t.cell(0,0).text=='Defect':
   for c in row.cells:
    for p in c.paragraphs:
     p.paragraph_format.space_before=Pt(0)
     p.paragraph_format.space_after=Pt(0)
  prop=row._tr.get_or_add_trPr()
  if prop.find(qn('w:cantSplit')) is None:prop.append(OxmlElement('w:cantSplit'))
 header=t.rows[0]._tr.get_or_add_trPr()
 if header.find(qn('w:tblHeader')) is None:header.append(OxmlElement('w:tblHeader'))
 if t.cell(0,0).text in ('System/Device','Feature'):
  widths=([1.05,.45,.60,.85,.70,.60,.67,1.10] if t.cell(0,0).text=='System/Device' else [1.35,.85,.70,3.12])
  t._tbl.tblPr.find(qn('w:tblW')).set(qn('w:w'),'8669')
  t.autofit=False
  for col,w in zip(t.columns,widths):col.width=Inches(w)
  for row in t.rows:
   for c,w in zip(row.cells,widths):
    c.width=Inches(w)
    for p in c.paragraphs:
     for r in p.runs:r.font.size=Pt(10)
 # The use-case summary groups web and mobile; clarify reports are web-only.
 for row in t.rows:
  for c in row.cells:
   for p in c.paragraphs:
    for a,b in [('GPIO Interrupt','GPIO polling'),('CI running every test suite','CI configured to run test suites'),('Run in CI','Local checks; CI configured')]:
     if a in p.text:
      p.runs[0].text=p.text.replace(a,b)
      for r in p.runs[1:]:r.text=''
    if 'Live alerts, cameras, site map, incidents and reports on web and mobile' in p.text:
     p.runs[0].text='Live alerts, cameras and site map on web and mobile; reports on the web'
     for r in p.runs[1:]:r.text=''
  if row.cells[0].text.startswith('SafetyCulture App'):
   for i,value in [(3,'Not assessed'),(6,'Yes'),(7,'Inspection workflow focus')]:
    row.cells[i].text=value
for p in d.paragraphs:
 if p.text.startswith('Figure 4.1:') and '\t' not in p.text:
  embed=p._p.getprevious().xpath('.//a:blip')[0].get(qn('r:embed'))
  d.part.related_parts[embed]._blob=(FIG/'fig_training_pipeline.png').read_bytes()
for p in d.paragraphs:
 for a,b in [
  ('The workforce activity monitoring component can only track workers in areas with camera coverage.', 'Camera-based idleness monitoring requires camera coverage; worker presence can also be recorded through vest telemetry within Wi-Fi range.'),
  ('pose, fire and QR models', 'pose and fire models alongside QR decoding')]:
  if a in p.text:
   p.runs[0].text=p.text.replace(a,b)
   for r in p.runs[1:]:r.text=''
 if p.text.startswith('Figure 4.7:') and '\t' not in p.text:
  embed=p._p.getprevious().xpath('.//a:blip')[0].get(qn('r:embed'))
  d.part.related_parts[embed]._blob=(FIG/'fig_camera_classes.png').read_bytes()
d.save(ROOT/'SiteSafe_FYP_Report_V9.docx')
print('V9-only figure and layout corrections saved')
