import { useSyncExternalStore } from 'react'

/**
 * Alert sound for the command centre: a short tone sequence synthesised with
 * the Web Audio API (no audio files), louder and longer for Critical alerts.
 *
 * Browsers only let a page make sound after the user has interacted with it,
 * so audio is unlocked on the first click or key press. Until then
 * ``useAlertSound().ready`` is false and the top bar says so. The on/off
 * choice is remembered per browser.
 */

const ENABLED_KEY = 'sitesafe_alert_sound'
// One sound per burst: alerts arriving within this window share one, unless a more severe one arrives.
const THROTTLE_MS = 1500
const RANK = { LOW: 1, MEDIUM: 2, HIGH: 3, CRITICAL: 4 }

// [frequency Hz, start s, duration s]
const PATTERNS = {
  CRITICAL: [
    [880, 0, 0.16],
    [660, 0.2, 0.16],
    [880, 0.4, 0.16],
    [660, 0.6, 0.16],
    [880, 0.8, 0.28],
  ],
  HIGH: [
    [740, 0, 0.14],
    [740, 0.22, 0.2],
  ],
}

function readEnabled() {
  try {
    return localStorage.getItem(ENABLED_KEY) !== '0'
  } catch {
    return true
  }
}

let state = { enabled: readEnabled(), ready: false }
let context = null
let last = { at: 0, rank: 0 }
const listeners = new Set()

function setState(next) {
  state = { ...state, ...next }
  listeners.forEach((fn) => fn())
}

function subscribe(fn) {
  listeners.add(fn)
  return () => listeners.delete(fn)
}

function unlock() {
  try {
    context = context || new (window.AudioContext || window.webkitAudioContext)()
    context.resume().then(() => setState({ ready: context.state === 'running' }))
  } catch {
    // No Web Audio: alerts still show visually.
  }
}

/** Unlock audio on the next click or key press. Returns a cleanup function. */
export function armAlertSound() {
  if (state.ready) return () => {}
  const onGesture = () => {
    unlock()
    window.removeEventListener('pointerdown', onGesture)
    window.removeEventListener('keydown', onGesture)
  }
  window.addEventListener('pointerdown', onGesture)
  window.addEventListener('keydown', onGesture)
  return () => {
    window.removeEventListener('pointerdown', onGesture)
    window.removeEventListener('keydown', onGesture)
  }
}

export function setAlertSoundEnabled(enabled) {
  try {
    localStorage.setItem(ENABLED_KEY, enabled ? '1' : '0')
  } catch {
    // Not remembered in a private window; the switch still works.
  }
  setState({ enabled })
  // Switching it on is a click, so it also unlocks audio.
  if (enabled) unlock()
}

/** Play the tone for an alert of this severity. Returns whether a sound was played. */
export function playAlertSound(severity) {
  const pattern = PATTERNS[severity]
  if (!pattern || !state.enabled || !state.ready || !context) return false
  const now = Date.now()
  const rank = RANK[severity] || 0
  if (now - last.at < THROTTLE_MS && rank <= last.rank) return false
  last = { at: now, rank }

  const t0 = context.currentTime + 0.02
  for (const [freq, start, dur] of pattern) {
    const osc = context.createOscillator()
    const gain = context.createGain()
    osc.type = 'triangle'
    osc.frequency.value = freq
    gain.gain.setValueAtTime(0.0001, t0 + start)
    gain.gain.exponentialRampToValueAtTime(0.35, t0 + start + 0.02)
    gain.gain.exponentialRampToValueAtTime(0.0001, t0 + start + dur)
    osc.connect(gain).connect(context.destination)
    osc.start(t0 + start)
    osc.stop(t0 + start + dur + 0.02)
  }
  return true
}

/** ``{ enabled, ready }``: the user's choice, and whether the browser allows sound yet. */
export function useAlertSound() {
  return useSyncExternalStore(subscribe, () => state)
}
