import { useEffect, useRef } from 'react'
import { CircleMarker, MapContainer, Polygon, Polyline, TileLayer, Tooltip, useMap, useMapEvents } from 'react-leaflet'
import 'leaflet/dist/leaflet.css'
import { HEAT_COLOR, heatOpacity } from '../../lib/heatmap.js'
import { formatGas, formatMinutes, formatTimestamp } from '../../lib/utils.js'
import CameraLayer from './CameraLayer.jsx'

const RISK_COLOR = {
  LOW: '#3b82f6',
  MEDIUM: '#eab308',
  HIGH: '#f97316',
  RESTRICTED: '#ef4444',
}

function zoneStyle(zone, { draft, gasZoneIds, utilisation }) {
  if (utilisation) {
    const minutes = utilisation.byZone[zone.id]?.worker_minutes ?? 0
    return minutes > 0
      ? { color: HEAT_COLOR, weight: 2, fillColor: HEAT_COLOR, fillOpacity: heatOpacity(minutes, utilisation.max) }
      : { color: '#71717a', weight: 1, fillOpacity: 0, dashArray: '4 4' }
  }
  return {
    color: gasZoneIds.has(zone.id) ? '#ef4444' : RISK_COLOR[zone.risk_level] || '#a1a1aa',
    weight: gasZoneIds.has(zone.id) ? 4 : 2,
    fillOpacity: draft ? 0.05 : gasZoneIds.has(zone.id) ? 0.3 : 0.15,
    dashArray: zone.is_active ? undefined : '6 6',
  }
}

// OpenStreetMap tiles, darkened in CSS (.site-map-tiles) to match the dashboard.
const TILE_URL = 'https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png'
const TILE_ATTRIBUTION = '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'

// Fallback view before any zone or vest position exists; override per site.
const DEFAULT_CENTER = (import.meta.env.VITE_MAP_CENTER || '33.6844,73.0479').split(',').map(Number)
const DEFAULT_ZOOM = 16

function toLatLng(point) {
  return Array.isArray(point) ? point : [point.lat, point.lng]
}

/** Fit the view to the site whenever the set of zones changes (first load,
 * zone added or removed). Vest movement never re-fits, so the operator's
 * pan/zoom is kept while positions update. */
function FitToSite({ zonePoints, otherPoints, zoneKey }) {
  const map = useMap()
  const fittedKey = useRef(null)
  useEffect(() => {
    if (fittedKey.current === zoneKey) return
    const points = zonePoints.length ? zonePoints : otherPoints
    if (points.length === 0) return
    fittedKey.current = zoneKey
    if (points.length === 1) map.setView(points[0], 18)
    else map.fitBounds(points, { padding: [24, 24], maxZoom: 19 })
  }, [map, zonePoints, otherPoints, zoneKey])
  return null
}

/** Leaflet measures its container once; re-measure when the card around it
 * changes size (layout settling, sidebar collapse, drawer opening), or the
 * tiles render as a broken patchwork. */
function KeepSized() {
  const map = useMap()
  useEffect(() => {
    const el = map.getContainer()
    const ro = new ResizeObserver(() => map.invalidateSize({ pan: false }))
    ro.observe(el)
    return () => ro.disconnect()
  }, [map])
  return null
}

/** The wheel scrolls the page until the map is clicked, so scrolling past a
 * map never zooms it by accident; leaving the map hands the wheel back. */
function WheelZoomOnClick() {
  const map = useMap()
  useEffect(() => {
    const enable = () => map.scrollWheelZoom.enable()
    const disable = () => map.scrollWheelZoom.disable()
    map.on('click', enable)
    map.on('mouseout', disable)
    return () => {
      map.off('click', enable)
      map.off('mouseout', disable)
    }
  }, [map])
  return null
}

function UtilisationLabel({ zone, row }) {
  if (!row?.worker_minutes) return <>{zone.name}: none recorded</>
  return (
    <>
      {zone.name}: {formatMinutes(row.worker_minutes)} · {row.workers} {row.workers === 1 ? 'worker' : 'workers'} ·{' '}
      {Math.round(row.share * 100)}%
    </>
  )
}

function ClickToAdd({ onAddPoint }) {
  useMapEvents({
    click(e) {
      onAddPoint?.({ lat: Number(e.latlng.lat.toFixed(7)), lng: Number(e.latlng.lng.toFixed(7)) })
    },
  })
  return null
}

/**
 * Site map: zone polygons coloured by risk, vest positions as last reported,
 * placed cameras with their view cones (CameraLayer) and gas monitors as
 * rings. Offline vests and monitors are grey and show the age of their last
 * report, so a stale position or reading is never presented as live. A zone
 * whose gas monitor reads over the limit is outlined in red.
 *
 * Pass ``draft``/``onAddPoint`` to use it as a boundary editor: each map
 * click appends a vertex to the draft polygon. ``onAddPoint`` with
 * ``cameraDraft`` places a camera instead.
 *
 * Pass ``utilisation`` ({ byZone: {zoneId: row}, max }) from the zone
 * utilisation API to shade zones by recorded worker-minutes instead of risk
 * (a heat map); the zone labels then show time rather than head counts.
 */
export default function SiteMap({
  zones = [],
  vests = [],
  cameras = [],
  gasMonitors = [],
  alerting = {},
  cameraDraft = null,
  draft,
  onAddPoint,
  excludeZoneId,
  utilisation = null,
  height = 420,
}) {
  const shownZones = zones.filter((z) => z.id !== excludeZoneId && z.boundaries?.length >= 3)
  const located = vests.filter((v) => v.latitude !== null && v.longitude !== null)
  const placedMonitors = gasMonitors.filter((m) => m.latitude != null && m.longitude != null)
  const gasZoneIds = new Set(gasMonitors.filter((m) => m.gas_over_limit && m.zone).map((m) => m.zone))
  const zonePoints = shownZones.flatMap((z) => z.boundaries.map(toLatLng))
  const otherPoints = [
    ...located.map((v) => [v.latitude, v.longitude]),
    ...placedMonitors.map((m) => [m.latitude, m.longitude]),
    ...cameras.filter((c) => c.placement).map((c) => [c.placement.latitude, c.placement.longitude]),
  ]
  const zoneKey = shownZones.map((z) => z.id).join(',') || 'none'

  const draftLatLngs = (draft ?? []).map(toLatLng)

  return (
    <div className="relative isolate z-0 overflow-hidden rounded-lg border border-zinc-800 bg-[#0f1117]" style={{ height }}>
      <MapContainer
        center={DEFAULT_CENTER}
        zoom={DEFAULT_ZOOM}
        maxZoom={20}
        scrollWheelZoom={false}
        className="h-full w-full"
        style={{ background: '#0f1117', cursor: onAddPoint ? 'crosshair' : undefined }}
      >
        <TileLayer
          attribution={TILE_ATTRIBUTION}
          url={TILE_URL}
          maxNativeZoom={19}
          maxZoom={20}
          className="site-map-tiles"
        />
        <KeepSized />
        <WheelZoomOnClick />
        <FitToSite zonePoints={zonePoints} otherPoints={otherPoints} zoneKey={zoneKey} />
        {onAddPoint ? <ClickToAdd onAddPoint={onAddPoint} /> : null}

        {shownZones.map((zone) => (
          <Polygon
            key={zone.id}
            positions={zone.boundaries.map(toLatLng)}
            pathOptions={zoneStyle(zone, { draft, gasZoneIds, utilisation })}
          >
            {/* Live head counts stay on the map; the name and details show on hover. */}
            <Tooltip
              permanent={Boolean(utilisation) || (!draft && zone.current_occupancy !== undefined)}
              direction="center"
              className="zone-count-label"
            >
              {utilisation ? (
                <UtilisationLabel zone={zone} row={utilisation.byZone[zone.id]} />
              ) : draft || zone.current_occupancy === undefined ? (
                <>
                  {zone.name} · {zone.risk_level}
                  {zone.is_active ? '' : ' · inactive'}
                </>
              ) : (
                <>
                  {zone.name}: {zone.current_occupancy}
                  {zone.max_occupancy ? ` / ${zone.max_occupancy}` : ''} present
                  {gasZoneIds.has(zone.id) ? ' · GAS' : ''}
                </>
              )}
            </Tooltip>
          </Polygon>
        ))}

        {draftLatLngs.length >= 3 ? (
          <Polygon positions={draftLatLngs} pathOptions={{ color: '#f59e0b', weight: 2, fillOpacity: 0.2 }} />
        ) : draftLatLngs.length === 2 ? (
          <Polyline positions={draftLatLngs} pathOptions={{ color: '#f59e0b', weight: 2 }} />
        ) : null}
        {draftLatLngs.map((p, i) => (
          <CircleMarker key={`d-${i}`} center={p} radius={4} pathOptions={{ color: '#f59e0b', fillOpacity: 1 }} />
        ))}

        <CameraLayer cameras={cameras} alerting={alerting} draft={cameraDraft} />

        {placedMonitors.map((m) => (
          <CircleMarker
            key={`gas-${m.id}`}
            center={[m.latitude, m.longitude]}
            radius={m.gas_over_limit ? 11 : 8}
            pathOptions={{
              color: m.gas_over_limit ? '#ef4444' : m.is_online ? '#f59e0b' : '#71717a',
              fillOpacity: m.gas_over_limit ? 0.45 : 0.15,
              weight: 3,
            }}
          >
            <Tooltip>
              Gas monitor {m.monitor_id}
              {m.zone_name ? ` · ${m.zone_name}` : ''}
              {m.is_online ? '' : ' · offline'}
              <br />
              {formatGas(m) ? `${formatGas(m)}${m.gas_over_limit ? ' (over limit)' : ''}` : 'No reading yet'}
              {m.last_seen ? ` · ${formatTimestamp(m.last_seen)}` : ''}
            </Tooltip>
          </CircleMarker>
        ))}

        {located.map((vest) => (
          <CircleMarker
            key={vest.id}
            center={[vest.latitude, vest.longitude]}
            radius={vest.sos_active ? 9 : 7}
            pathOptions={{
              color: vest.sos_active ? '#ef4444' : vest.is_online ? '#22c55e' : '#71717a',
              fillOpacity: 0.85,
              weight: 2,
            }}
          >
            <Tooltip>
              {vest.worker_name || 'Unassigned'} ({vest.vest_id})
              {vest.sos_active ? ' · SOS' : vest.is_online ? ' · online' : ' · offline'}
              <br />
              Last report {formatTimestamp(vest.last_seen)}
            </Tooltip>
          </CircleMarker>
        ))}
      </MapContainer>
    </div>
  )
}

