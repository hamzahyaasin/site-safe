import { useCallback, useEffect, useState } from 'react'
import { useAuth } from '../context/AuthContext.jsx'
import { browserTimeZone } from '../lib/utils.js'

function localDay(date) {
  const pad = (n) => String(n).padStart(2, '0')
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}`
}

/**
 * Worker-minutes per zone over the last ``days`` calendar days, today
 * included, in the browser's time zone (/api/v1/activity/zone-utilisation/).
 * Built from recorded zone visits only; simulated visits are excluded by the API.
 */
export function useZoneUtilisation(days, { enabled = true } = {}) {
  const { api } = useAuth()
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const load = useCallback(async () => {
    const today = new Date()
    const first = new Date(today.getFullYear(), today.getMonth(), today.getDate() - (days - 1))
    setLoading(true)
    try {
      const { data: body } = await api.get('v1/activity/zone-utilisation/', {
        params: { start_date: localDay(first), end_date: localDay(today), tz: browserTimeZone() },
      })
      setData(body)
      setError('')
    } catch (e) {
      setError(e.response?.data?.detail || e.message || 'Failed to load zone utilisation')
    } finally {
      setLoading(false)
    }
  }, [api, days])

  useEffect(() => {
    if (!enabled) return undefined
    const first = window.setTimeout(load, 0)
    // Time in zones grows while workers are on site.
    const timer = window.setInterval(load, 5 * 60000)
    return () => {
      window.clearTimeout(first)
      window.clearInterval(timer)
    }
  }, [load, enabled])

  return { data, loading, error, reload: load }
}
