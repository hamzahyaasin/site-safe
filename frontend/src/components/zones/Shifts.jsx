import { useState } from 'react'
import Badge from '../ui/Badge.jsx'
import Button from '../ui/Button.jsx'
import Card, { CardContent, CardDescription, CardHeader, CardTitle } from '../ui/Card.jsx'
import FilterChip from '../ui/FilterChip.jsx'
import Input, { Checkbox, Select } from '../ui/Input.jsx'
import { apiErrorText, useFeedback } from '../../context/FeedbackContext.jsx'

// 0 = Monday, as the API stores them.
const DAYS = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']

const emptyForm = {
  name: '',
  days_of_week: [0, 1, 2, 3, 4],
  start_time: '08:00',
  end_time: '17:00',
  zone: '',
  break_threshold_minutes: 15,
  is_active: true,
}

const hhmm = (t) => (t ? t.slice(0, 5) : '')

/** "Mon–Fri", "Mon, Wed, Fri", "Every day". */
function daysLabel(days) {
  const sorted = [...new Set(days)].sort((a, b) => a - b)
  if (sorted.length === 7) return 'Every day'
  const consecutive = sorted.length > 2 && sorted.every((d, i) => i === 0 || d === sorted[i - 1] + 1)
  if (consecutive) return `${DAYS[sorted[0]]}–${DAYS[sorted[sorted.length - 1]]}`
  return sorted.map((d) => DAYS[d]).join(', ')
}

function shiftToForm(shift) {
  return {
    name: shift.name,
    days_of_week: shift.days_of_week,
    start_time: hhmm(shift.start_time),
    end_time: hhmm(shift.end_time),
    zone: shift.zone ? String(shift.zone) : '',
    break_threshold_minutes: shift.break_threshold_minutes,
    is_active: shift.is_active,
  }
}

/**
 * Shift schedules: when each zone (or the whole site) is staffed. Shifts set
 * when routine camera alerts are recorded and which absences count as
 * breaks on worker timelines. Only Admins can change them.
 */
export default function Shifts({ zones, shifts, loading, error, canManage, onCreate, onUpdate, onDelete }) {
  const { toast, confirm } = useFeedback()
  const [editing, setEditing] = useState(null) // null: closed, 'new', or a shift
  const [form, setForm] = useState(emptyForm)
  const [formError, setFormError] = useState('')
  const [saving, setSaving] = useState(false)
  const siteTz = shifts.find((s) => s.timezone)?.timezone
  const anyActive = shifts.some((s) => s.is_active)
  const overnight = form.end_time && form.start_time && form.end_time <= form.start_time

  function open(shift) {
    setEditing(shift ?? 'new')
    setForm(shift ? shiftToForm(shift) : emptyForm)
    setFormError('')
  }

  function toggleDay(day) {
    setForm((f) => ({
      ...f,
      days_of_week: f.days_of_week.includes(day) ? f.days_of_week.filter((d) => d !== day) : [...f.days_of_week, day],
    }))
  }

  async function submit(e) {
    e.preventDefault()
    setSaving(true)
    setFormError('')
    const body = {
      name: form.name.trim(),
      days_of_week: [...form.days_of_week].sort((a, b) => a - b),
      start_time: form.start_time,
      end_time: form.end_time,
      zone: form.zone ? Number(form.zone) : null,
      break_threshold_minutes: Number(form.break_threshold_minutes),
      is_active: form.is_active,
    }
    try {
      if (editing === 'new') await onCreate(body)
      else await onUpdate(editing.id, body)
      toast(`Shift "${body.name}" saved`)
      setEditing(null)
    } catch (err) {
      setFormError(apiErrorText(err, 'Failed to save shift'))
    } finally {
      setSaving(false)
    }
  }

  async function setActive(shift, isActive) {
    try {
      await onUpdate(shift.id, { is_active: isActive })
      toast(isActive ? `Shift "${shift.name}" reactivated` : `Shift "${shift.name}" deactivated`)
    } catch (err) {
      toast(apiErrorText(err, 'Failed to update shift'), 'error')
    }
  }

  async function remove(shift) {
    const ok = await confirm({
      title: `Delete the shift "${shift.name}"?`,
      message:
        'Breaks on worker timelines, past days included, are worked out from the active shifts, so they change without it. Deactivating it has the same effect but keeps it to reactivate later.',
      confirmLabel: 'Delete shift',
    })
    if (!ok) return
    try {
      await onDelete(shift.id)
      toast(`Shift "${shift.name}" deleted`)
    } catch (err) {
      toast(apiErrorText(err, 'Failed to delete shift'), 'error')
    }
  }

  return (
    <Card>
      <CardHeader className="flex flex-row flex-wrap items-start justify-between gap-2">
        <div>
          <CardTitle>Shifts</CardTitle>
          <CardDescription>
            When each zone, or the whole site, is staffed. While any shift is active, PPE, vehicle-proximity and
            inactivity alerts from cameras are recorded only during a shift covering their zone; SOS, fire, smoke, gas,
            fall, zone-breach and danger-area alerts are always recorded. A worker idle for at least the break
            threshold, or away from site between sightings during their shift, is shown as on a break.
          </CardDescription>
        </div>
        {canManage && editing === null ? (
          <Button variant="primary" size="sm" onClick={() => open(null)}>
            Add shift
          </Button>
        ) : null}
      </CardHeader>
      <CardContent className="space-y-4">
        {error ? <p className="text-xs text-red-400">{error}</p> : null}
        {!loading && !anyActive ? (
          <p className="rounded-md border border-zinc-800 bg-zinc-900/40 p-3 text-xs text-zinc-400">
            No active shift: every camera alert is recorded at any time.
          </p>
        ) : null}
        {loading ? null : shifts.length === 0 ? (
          <p className="text-sm text-zinc-500">No shifts defined.</p>
        ) : (
          <ul className="divide-y divide-zinc-800 rounded-md border border-zinc-800">
            {shifts.map((s) => (
              <li key={s.id} className="flex flex-wrap items-center justify-between gap-3 px-3 py-2">
                <div className="min-w-0">
                  <p className="text-sm text-zinc-100">
                    {s.name} <span className="text-zinc-500">· {s.zone_name || 'Whole site'}</span>
                  </p>
                  <p className="text-xs text-zinc-500">
                    {daysLabel(s.days_of_week)} · {hhmm(s.start_time)}–{hhmm(s.end_time)}
                    {s.crosses_midnight ? ' (ends next day)' : ''} · break after {s.break_threshold_minutes} min
                  </p>
                </div>
                <div className="flex items-center gap-2">
                  {s.is_running ? (
                    <Badge variant="active" dot>
                      Running
                    </Badge>
                  ) : null}
                  {!s.is_active ? <Badge variant="offline">Inactive</Badge> : null}
                  {canManage ? (
                    <>
                      <Button variant="ghost" size="sm" onClick={() => open(s)}>
                        Edit
                      </Button>
                      <Button variant="ghost" size="sm" onClick={() => setActive(s, !s.is_active)}>
                        {s.is_active ? 'Deactivate' : 'Reactivate'}
                      </Button>
                      <Button variant="danger" size="sm" onClick={() => remove(s)}>
                        Delete
                      </Button>
                    </>
                  ) : null}
                </div>
              </li>
            ))}
          </ul>
        )}
        <p className="text-[11px] text-zinc-600">
          Times are in the site&apos;s time zone{siteTz ? ` (${siteTz})` : ''}. A shift whose end is not after its start
          ends the next day.{canManage ? '' : ' Only an Admin can change shifts.'}
        </p>

        {canManage && editing !== null ? (
          <form onSubmit={submit} className="space-y-3 rounded-md border border-zinc-800 p-3">
            <p className="text-xs font-semibold uppercase tracking-wider text-zinc-500">
              {editing === 'new' ? 'New shift' : `Edit ${editing.name}`}
            </p>
            <div className="grid grid-cols-1 gap-3 md:grid-cols-4 md:items-end">
              <Input
                label="Name"
                value={form.name}
                placeholder="Day shift"
                maxLength={60}
                onChange={(e) => setForm({ ...form, name: e.target.value })}
                required
              />
              <Select label="Zone" value={form.zone} onChange={(e) => setForm({ ...form, zone: e.target.value })}>
                <option value="">Whole site</option>
                {zones
                  .filter((z) => z.is_active || String(z.id) === form.zone)
                  .map((z) => (
                    <option key={z.id} value={z.id}>
                      {z.name}
                    </option>
                  ))}
              </Select>
              <Input
                label="Starts"
                type="time"
                value={form.start_time}
                onChange={(e) => setForm({ ...form, start_time: e.target.value })}
                required
              />
              <Input
                label="Ends"
                type="time"
                value={form.end_time}
                hint={overnight ? 'Ends the next day' : undefined}
                onChange={(e) => setForm({ ...form, end_time: e.target.value })}
                required
              />
            </div>
            <div className="flex flex-col gap-1.5">
              <span className="text-xs font-medium text-zinc-300">Starts on</span>
              <div className="flex flex-wrap gap-1.5">
                {DAYS.map((label, day) => (
                  <FilterChip key={label} selected={form.days_of_week.includes(day)} onClick={() => toggleDay(day)}>
                    {label}
                  </FilterChip>
                ))}
              </div>
            </div>
            <div className="grid grid-cols-1 gap-3 md:grid-cols-4 md:items-end">
              <Input
                label="Break threshold (minutes)"
                type="number"
                min={1}
                max={240}
                value={form.break_threshold_minutes}
                hint="Idle or away this long counts as a break"
                onChange={(e) => setForm({ ...form, break_threshold_minutes: e.target.value })}
                required
              />
              <Checkbox
                label="Active"
                hint="Inactive shifts neither gate alerts nor define breaks"
                checked={form.is_active}
                onChange={(e) => setForm({ ...form, is_active: e.target.checked })}
              />
            </div>
            <div className="flex flex-wrap items-center gap-3">
              <Button
                type="submit"
                variant="primary"
                size="sm"
                loading={saving}
                disabled={!form.name.trim() || form.days_of_week.length === 0}
              >
                Save shift
              </Button>
              <Button variant="ghost" size="sm" onClick={() => setEditing(null)}>
                Cancel
              </Button>
              {formError ? (
                <span className="text-xs text-red-400" role="alert">
                  {formError}
                </span>
              ) : null}
            </div>
          </form>
        ) : null}
      </CardContent>
    </Card>
  )
}
