import { useState } from 'react'
import { Link } from 'react-router-dom'
import { cameraStatus, useCameraMap } from '../../hooks/useCameraMap.js'
import { useGasMonitors } from '../../hooks/useGasMonitors.js'
import { useVests } from '../../hooks/useVests.js'
import { useZoneUtilisation } from '../../hooks/useZoneUtilisation.js'
import { useZones } from '../../hooks/useZones.js'
import { HEAT_COLOR, HEAT_MAX_OPACITY, HEAT_MIN_OPACITY, heatOpacity } from '../../lib/heatmap.js'
import { formatMinutes } from '../../lib/utils.js'
import SiteMap from '../map/SiteMap.jsx'
import Card, { CardContent, CardDescription, CardHeader, CardTitle } from '../ui/Card.jsx'
import { SegmentedControl } from '../ui/FilterChip.jsx'

const VIEWS = [
  { value: 'live', label: 'Live' },
  { value: 'utilisation', label: 'Zone utilisation' },
]

const PERIODS = [
  { value: 1, label: 'Today' },
  { value: 7, label: '7 days' },
  { value: 30, label: '30 days' },
]

/**
 * The site map on the dashboard. "Live" shows zones with head counts,
 * vests, gas monitors, and cameras with their alerts (FR-33). "Zone
 * utilisation" is a heat map of the worker-minutes each zone held over a
 * period, from recorded zone visits only.
 */
export default function SiteMapCard() {
  const [view, setView] = useState('live')
  const { zones } = useZones()
  return (
    <Card className="col-span-12">
      {view === 'live' ? (
        <LiveMap zones={zones} view={view} setView={setView} />
      ) : (
        <UtilisationMap zones={zones} view={view} setView={setView} />
      )}
    </Card>
  )
}

function ViewSwitch({ view, setView }) {
  return <SegmentedControl label="Map view" options={VIEWS} value={view} onChange={setView} />
}

function LiveMap({ zones, view, setView }) {
  const { vests } = useVests()
  const { cameras, alerting } = useCameraMap()
  const { monitors } = useGasMonitors()
  const gasZones = [...new Set(monitors.filter((m) => m.gas_over_limit).map((m) => m.zone_name || m.monitor_id))]
  const placed = cameras.filter((c) => c.placement)
  const counts = { live: 0, offline: 0, alerting: 0 }
  for (const c of placed) counts[cameraStatus(c, alerting)] += 1
  const unplaced = cameras.length - placed.length

  return (
    <>
      <CardHeader className="flex flex-row flex-wrap items-start justify-between gap-2">
        <div>
          <CardTitle>Site Map</CardTitle>
          <CardDescription>
            Zones with live head counts, vests, gas monitors (rings), and cameras with what they cover. A camera turns
            red for a minute after it raises an alert; click one for its live picture and alerts. A zone with gas over
            the limit is outlined in red.
          </CardDescription>
        </div>
        <div className="flex flex-col items-end gap-2">
          <ViewSwitch view={view} setView={setView} />
          <p className="flex flex-wrap items-center gap-3 text-xs text-zinc-400">
            <span className="flex items-center gap-1.5">
              <span className="h-2 w-2 rounded-full bg-emerald-500" />
              {counts.live} live
            </span>
            <span className="flex items-center gap-1.5">
              <span className="h-2 w-2 rounded-full bg-zinc-500" />
              {counts.offline} offline
            </span>
            {counts.alerting ? (
              <span className="flex items-center gap-1.5 text-red-400">
                <span className="h-2 w-2 animate-pulse rounded-full bg-red-500" />
                {counts.alerting} alerting
              </span>
            ) : null}
            {gasZones.length ? (
              <span className="flex items-center gap-1.5 font-semibold text-red-400">
                <span className="h-2 w-2 animate-pulse rounded-full bg-red-500" />
                Gas: {gasZones.join(', ')}
              </span>
            ) : null}
            {unplaced ? (
              <Link to="/zones" className="text-amber-400 hover:text-amber-300">
                {unplaced} not on the map
              </Link>
            ) : null}
          </p>
        </div>
      </CardHeader>
      <CardContent>
        <SiteMap
          zones={zones}
          vests={vests}
          cameras={cameras}
          alerting={alerting}
          gasMonitors={monitors}
          height={400}
        />
      </CardContent>
    </>
  )
}

function UtilisationMap({ zones, view, setView }) {
  const [days, setDays] = useState(7)
  const { data, loading, error } = useZoneUtilisation(days)
  const rows = data?.zones ?? []
  const byZone = Object.fromEntries(rows.map((r) => [r.zone, r]))
  const max = Math.max(0, ...rows.map((r) => r.worker_minutes))
  const total = data?.total_worker_minutes ?? 0
  const drawn = new Set(zones.filter((z) => z.boundaries?.length >= 3).map((z) => z.id))
  const ranked = rows.filter((r) => r.worker_minutes > 0).sort((a, b) => b.worker_minutes - a.worker_minutes)

  return (
    <>
      <CardHeader className="flex flex-row flex-wrap items-start justify-between gap-2">
        <div>
          <CardTitle>Site Map · Zone utilisation</CardTitle>
          <CardDescription>
            Worker time spent in each zone, from recorded zone visits (camera badge sightings and vest GPS), in your
            time zone{data?.timezone ? ` (${data.timezone})` : ''}. Simulated visits are excluded; workers with neither
            a vest nor a readable badge are not counted.
          </CardDescription>
        </div>
        <div className="flex flex-col items-end gap-2">
          <ViewSwitch view={view} setView={setView} />
          <SegmentedControl label="Period" options={PERIODS} value={days} onChange={setDays} />
        </div>
      </CardHeader>
      <CardContent className="grid gap-4 lg:grid-cols-[minmax(0,1fr)_280px]">
        <div className="space-y-2">
          {error ? <p className="text-xs text-red-400">{error}</p> : null}
          <SiteMap zones={zones} utilisation={{ byZone, max }} height={400} />
        </div>
        <div className="space-y-4 text-xs text-zinc-400">
          <div>
            <p className="text-[10px] uppercase tracking-wide text-zinc-500">Total worker time</p>
            <p className="text-lg font-semibold text-zinc-100">
              {loading && !data ? '…' : (formatMinutes(total) ?? '0 min')}
            </p>
            {data?.unknown_zone_minutes ? (
              <p className="mt-0.5 text-[11px] text-zinc-500">
                includes {formatMinutes(data.unknown_zone_minutes)} in zones since deleted
              </p>
            ) : null}
          </div>
          <Legend max={max} />
          {data && total === 0 ? (
            <p className="rounded-md border border-zinc-800 bg-zinc-900/40 p-3 text-zinc-400">
              No zone visits recorded in this period.
            </p>
          ) : (
            <ul className="space-y-1.5">
              {ranked.map((r) => (
                <li key={r.zone} className="flex items-center gap-2">
                  <span
                    className="h-3 w-3 shrink-0 rounded-sm border border-amber-500/60"
                    style={{ background: HEAT_COLOR, opacity: Math.max(0.25, heatOpacity(r.worker_minutes, max)) }}
                    aria-hidden
                  />
                  <span className="min-w-0 flex-1 truncate text-zinc-200">
                    {r.zone_name}
                    {drawn.has(r.zone) ? '' : <span className="text-zinc-500"> (no boundary, not drawn)</span>}
                  </span>
                  <span className="tabular-nums">{formatMinutes(r.worker_minutes)}</span>
                  <span className="w-9 text-right tabular-nums text-zinc-500">{Math.round(r.share * 100)}%</span>
                </li>
              ))}
            </ul>
          )}
        </div>
      </CardContent>
    </>
  )
}

/** Scale from the least to the most worker time; unfilled zones had none recorded. */
function Legend({ max }) {
  return (
    <div className="space-y-1.5">
      <p className="text-[10px] uppercase tracking-wide text-zinc-500">Worker time in zone</p>
      <div
        className="h-2.5 rounded-sm border border-zinc-700"
        style={{
          background: `linear-gradient(to right, ${hexAlpha(HEAT_COLOR, HEAT_MIN_OPACITY)}, ${hexAlpha(HEAT_COLOR, HEAT_MAX_OPACITY)})`,
        }}
        role="img"
        aria-label={`Shading from little time to ${formatMinutes(max) ?? '0 min'}`}
      />
      <div className="flex justify-between text-[10px] text-zinc-500">
        <span>little</span>
        <span>{max ? formatMinutes(max) : '—'}</span>
      </div>
      <p className="flex items-center gap-1.5 text-[11px] text-zinc-500">
        <span className="h-2.5 w-4 rounded-sm border border-dashed border-zinc-500" aria-hidden />
        none recorded
      </p>
    </div>
  )
}

function hexAlpha(hex, alpha) {
  const n = parseInt(hex.slice(1), 16)
  return `rgba(${(n >> 16) & 255}, ${(n >> 8) & 255}, ${n & 255}, ${alpha})`
}
