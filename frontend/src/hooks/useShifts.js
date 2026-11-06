import { useCallback, useEffect, useState } from 'react'
import { useAuth } from '../context/AuthContext.jsx'
import { normalizeList } from '../lib/utils.js'

/** Shift schedules (/api/v1/shifts/). Everyone signed in reads; only Admins write. */
export function useShifts() {
  const { api } = useAuth()
  const [shifts, setShifts] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const load = useCallback(async () => {
    try {
      const { data } = await api.get('v1/shifts/')
      setShifts(normalizeList(data))
      setError('')
    } catch (e) {
      setError(e.response?.data?.detail || e.message || 'Failed to load shifts')
    } finally {
      setLoading(false)
    }
  }, [api])

  useEffect(() => {
    const first = window.setTimeout(load, 0)
    // "Running" changes with the clock; refresh so it stays true.
    const timer = window.setInterval(load, 60000)
    return () => {
      window.clearTimeout(first)
      window.clearInterval(timer)
    }
  }, [load])

  const create = useCallback(
    async (body) => {
      await api.post('v1/shifts/', body)
      await load()
    },
    [api, load],
  )

  const update = useCallback(
    async (id, body) => {
      await api.patch(`v1/shifts/${id}/`, body)
      await load()
    },
    [api, load],
  )

  const remove = useCallback(
    async (id) => {
      await api.delete(`v1/shifts/${id}/`)
      await load()
    },
    [api, load],
  )

  return { shifts, loading, error, create, update, remove, reload: load }
}
