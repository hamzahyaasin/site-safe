import { useCallback, useEffect, useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useWebSocket } from '../../hooks/useWebSocket.js'
import { armAlertSound, playAlertSound } from '../../lib/alertSound.js'
import { alertSubject, alertTypeTitle, cn, severityBadgeVariant } from '../../lib/utils.js'
import Badge from '../ui/Badge.jsx'
import { IconAlertTriangle, IconX } from '../ui/icons.jsx'

// Critical and High alerts interrupt with a sound and a card on every page;
// Medium and Low ones only pulse the bell and appear in the feeds.
const ANNOUNCED = new Set(['CRITICAL', 'HIGH'])
const SHOW_MS = { CRITICAL: 20000, HIGH: 8000 }
const MAX_CARDS = 4
// When the socket is down the dashboard polls, and the first poll after a
// gap can report alerts that were already shown live; only recent ones are announced.
const FRESH_MS = 2 * 60 * 1000

const CARD_TONE = {
  CRITICAL: 'border-red-500/50 shadow-red-950/40',
  HIGH: 'border-orange-500/40 shadow-orange-950/30',
}
const ICON_TONE = {
  CRITICAL: 'bg-red-500/15 text-red-400',
  HIGH: 'bg-orange-500/15 text-orange-400',
}

/**
 * Makes Critical and High alerts noticeable wherever the user is: a card at
 * the top right with what happened, who or where and the camera, linking to
 * the incident, plus the alert sound (lib/alertSound.js).
 */
export default function LiveAlertToasts() {
  const { subscribe } = useWebSocket()
  const navigate = useNavigate()
  const [cards, setCards] = useState([])
  const seen = useRef(new Set())

  const dismiss = useCallback((id) => setCards((list) => list.filter((c) => c.id !== id)), [])

  useEffect(() => armAlertSound(), [])

  useEffect(
    () =>
      subscribe((event, alert) => {
        if (event !== 'alert_created' || !alert?.id || alert.is_resolved) return
        if (!ANNOUNCED.has(alert.severity) || seen.current.has(alert.id)) return
        seen.current.add(alert.id)
        if (Date.now() - new Date(alert.timestamp).getTime() > FRESH_MS) return
        playAlertSound(alert.severity)
        setCards((list) => [alert, ...list.filter((c) => c.id !== alert.id)].slice(0, MAX_CARDS))
        window.setTimeout(() => dismiss(alert.id), SHOW_MS[alert.severity])
      }),
    [subscribe, dismiss],
  )

  function open(alert) {
    dismiss(alert.id)
    navigate(`/incidents?alert=${alert.id}`)
  }

  if (!cards.length) return null
  return (
    <div
      className="pointer-events-none fixed right-4 top-16 z-[65] flex w-[min(380px,calc(100vw-2rem))] flex-col gap-2"
      aria-live="assertive"
    >
      {cards.map((alert) => {
        const where = [alertSubject(alert), alert.zone_name && !alert.zone ? alert.zone_name : null, alert.camera_id]
          .filter(Boolean)
          .join(' · ')
        return (
          <div
            key={alert.id}
            role="alert"
            className={cn(
              'animate-pop-in pointer-events-auto flex items-start gap-3 rounded-lg border bg-[#1a1d27]/95 p-3 shadow-xl backdrop-blur',
              CARD_TONE[alert.severity],
            )}
          >
            <span className={cn('flex h-8 w-8 shrink-0 items-center justify-center rounded-md', ICON_TONE[alert.severity])}>
              <IconAlertTriangle className="h-4 w-4" />
            </span>
            <button type="button" onClick={() => open(alert)} className="min-w-0 flex-1 text-left">
              <span className="flex flex-wrap items-center gap-2">
                <span className="text-sm font-semibold text-zinc-50">{alertTypeTitle(alert.alert_type)}</span>
                <Badge variant={severityBadgeVariant(alert.severity)}>{alert.severity}</Badge>
                {alert.source === 'SIMULATED' ? <Badge>Simulated</Badge> : null}
              </span>
              <span className="mt-1 block truncate text-xs text-zinc-400">{where}</span>
              {alert.description ? (
                <span className="mt-0.5 line-clamp-2 block text-xs text-zinc-500">{alert.description}</span>
              ) : null}
              <span className="mt-1.5 block text-xs font-medium text-amber-400">View incident →</span>
            </button>
            <button
              type="button"
              onClick={() => dismiss(alert.id)}
              aria-label="Dismiss"
              className="-mr-1 rounded p-0.5 text-zinc-500 hover:bg-zinc-800 hover:text-zinc-200"
            >
              <IconX className="h-3.5 w-3.5" />
            </button>
          </div>
        )
      })}
    </div>
  )
}
