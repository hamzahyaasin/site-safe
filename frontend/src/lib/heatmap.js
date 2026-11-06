// Zone utilisation heat map: one hue, stronger the more worker-minutes a
// zone held over the period, relative to the busiest zone. A zone with no
// recorded time is left unfilled rather than drawn faintly, so "none
// recorded" never looks like "a little".
export const HEAT_COLOR = '#f59e0b'
export const HEAT_MIN_OPACITY = 0.12
export const HEAT_MAX_OPACITY = 0.8

/** Fill opacity for ``minutes`` on a scale up to ``max``; 0 for a zone with none. */
export function heatOpacity(minutes, max) {
  if (!minutes || !max) return 0
  return HEAT_MIN_OPACITY + (HEAT_MAX_OPACITY - HEAT_MIN_OPACITY) * Math.min(1, minutes / max)
}
