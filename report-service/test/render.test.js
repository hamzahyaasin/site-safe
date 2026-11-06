const test = require('node:test')
const assert = require('node:assert/strict')

const { renderDocx } = require('../lib/render-docx')
const { pdfSafe, renderPdf } = require('../lib/render-pdf')
const { buildComplianceReport, METHOD, alertsText, runHours } = require('../templates/compliance-report')
const { buildIncidentReport, MAX_LOG_ROWS } = require('../templates/incident-report')
const f = require('./fixtures')

const period = { dateFrom: '2026-10-14', dateTo: '2026-10-16', tz: 'Asia/Karachi' }

function pageCount(buffer) {
  return (buffer.toString('latin1').match(/\/Type\s*\/Page[^s]/g) || []).length
}

test('both report types render to DOCX and PDF', async () => {
  for (const model of [
    buildIncidentReport({ alerts: f.alerts, ...period }),
    buildComplianceReport({ ...f, ...period }),
  ]) {
    const docx = await renderDocx(model)
    assert.equal(docx.subarray(0, 2).toString(), 'PK')
    const pdf = await renderPdf(model)
    assert.equal(pdf.subarray(0, 5).toString(), '%PDF-')
    assert.ok(pageCount(pdf) >= 1)
  }
})

test('compliance report states its method and has no compliance percentage', () => {
  const model = buildComplianceReport({ ...f, ...period })
  assert.ok(JSON.stringify(model).includes(METHOD[2]))
  // The only percentage is idle share, whose denominator (time on site) is measured.
  const zones = model.sections.find((s) => s.heading === 'Zones')
  assert.ok(!/%/.test(JSON.stringify(zones.blocks[0].rows)))
  assert.ok(!/Compliance %/.test(JSON.stringify(model)))
})

test('daily attendance rows show carried-over and open sessions honestly', () => {
  const model = buildComplianceReport({ ...f, ...period })
  const daily = model.sections.find((s) => s.heading === 'Daily Attendance').blocks[0].rows
  const sara = daily.find((r) => r[1] === 'Sara Khan')
  assert.equal(sara[3], 'still on site')
})

test('shift summaries list each run with its hours, figures and alerts', () => {
  const model = buildComplianceReport({ ...f, ...period })
  const totals = model.sections.find((s) => s.heading === 'Shift Summaries').blocks[1].rows
  assert.deepEqual(totals[0], ['Day', 'Crane Pit', '2', '2', '14 h', '1 h 30 min', '1 h 5 min', '1'])
  assert.deepEqual(totals[1], ['Night', 'Whole site', '1', '0', '0 min', '0 min', '0 min', '0'])
  const runs = model.sections.find((s) => s.heading === 'Shift Runs').blocks[0].rows
  assert.deepEqual(runs[1], ['2026-10-15', 'Day (Crane Pit)', '08:00–17:00', '1', '6 h', '1 h', '45 min', 'SOS 1'])
  assert.equal(runs[2][2], '22:00–06:00 (+1 day), in progress')
  assert.equal(alertsText({ PPE_VIOLATION: 2, FALL: 1, FIRE: 0 }), 'PPE violation 2, Fall 1')
  assert.equal(runHours(f.shiftSummary[1], 'UTC'), '03:00–12:00')
})

test('a period with no shifts says so', async () => {
  const model = buildComplianceReport({ ...f, shiftSummary: [], ...period })
  const runs = model.sections.find((s) => s.heading === 'Shift Runs').blocks[0].rows
  assert.deepEqual(runs, [['—', 'No shift ran in this period', '—', '—', '—', '—', '—', '—']])
  assert.equal((await renderPdf(model)).subarray(0, 5).toString(), '%PDF-')
})

test('long incident logs paginate and disclose truncation', async () => {
  const many = Array.from({ length: MAX_LOG_ROWS + 5 }, (_, i) => ({
    ...f.alerts[0],
    id: 1000 + i,
    timestamp: new Date(Date.UTC(2026, 9, 15, 0, i % 60)).toISOString(),
  }))
  const model = buildIncidentReport({ alerts: many, ...period })
  const log = model.sections.find((s) => s.heading === 'Incident Log')
  assert.match(log.blocks[0].text, new RegExp(`Showing the ${MAX_LOG_ROWS} most recent of ${MAX_LOG_ROWS + 5}`))
  assert.equal(log.blocks[1].rows.length, MAX_LOG_ROWS)
  const pdf = await renderPdf(model)
  assert.ok(pageCount(pdf) > 10, `expected many pages, got ${pageCount(pdf)}`)
})

test('the log count reads as English', () => {
  const log = (n) =>
    buildIncidentReport({ alerts: f.alerts.slice(0, n), ...period }).sections.find((s) => s.heading === 'Incident Log').blocks[0].text
  assert.match(log(1), /^All 1 entry,/)
  assert.match(log(3), /^All 3 entries,/)
})

test('empty period renders', async () => {
  const model = buildIncidentReport({ alerts: [], ...period })
  assert.match(model.sections[0].blocks[0].text, /No incidents/)
  assert.equal((await renderPdf(model)).subarray(0, 5).toString(), '%PDF-')
})

test('pdf text is restricted to encodable characters', () => {
  assert.equal(pdfSafe('a → b ∞ 漢'), 'a -> b unlimited ?')
  assert.equal(pdfSafe('Café — “ok”'), 'Café — “ok”')
})
