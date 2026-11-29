// An educational, hand-parameterized, single-channel selective SSM.
// This follows the real-valued recurrence in selective_scan_ref, not a trained Mamba block.
export const RATES = [0.15, 0.5, 1.3, 3.0];
export const EVENTS = [
  {label: 'Імпульс +1', x: 1, signal: true},
  {label: 'Фон +0,08', x: .08, signal: false},
  {label: 'Фон −0,06', x: -.06, signal: false},
  {label: 'Фон +0,04', x: .04, signal: false},
  {label: 'Імпульс +0,65', x: .65, signal: true},
  {label: 'Фон −0,08', x: -.08, signal: false},
  {label: 'Фон +0,06', x: .06, signal: false},
  {label: 'Фон −0,04', x: -.04, signal: false},
  {label: 'Імпульс −0,7', x: -.7, signal: true},
  {label: 'Фон +0,05', x: .05, signal: false},
  {label: 'Фон −0,05', x: -.05, signal: false},
  {label: 'Фон +0,02', x: .02, signal: false},
];
export function parameters(event, selective = true, scale = 1) {
  const signal = event.signal;
  return {
    delta: scale * (selective ? (signal ? .8 : .035) : .35),
    B: selective ? (signal ? [1, .8, .6, .4] : [.12, .1, .08, .06]) : [1, .8, .6, .4],
    C: selective ? (signal ? [.2, .3, .3, .2] : [.5, .3, .15, .05]) : [.3, .3, .25, .15],
  };
}
export function step(state, x, {delta, B, C}, D = .1) {
  const retention = RATES.map(rate => Math.exp(-rate * delta));
  const retained = state.map((value, i) => value * retention[i]);
  const written = B.map(value => delta * value * x);
  const h = retained.map((value, i) => value + written[i]);
  const read = h.reduce((sum, value, i) => sum + C[i] * value, 0);
  return {h, retention, retained, written, read, y: read + D * x};
}
export function simulate({selective = true, scale = 1, events = EVENTS} = {}) {
  let state = RATES.map(() => 0);
  return events.map((event, index) => {
    const p = parameters(event, selective, scale);
    const result = step(state, event.x, p);
    state = result.h;
    return {...result, ...p, event, index};
  });
}
export function memoryBytes({length, width = 1024, inner = 2048, stateSize = 16, convWidth = 4, layers = 24, batch = 1, bytes = 2}) {
  return {
    ssm: batch * layers * inner * stateSize * bytes,
    conv: batch * layers * inner * convWidth * bytes,
    kv: batch * layers * 2 * length * width * bytes,
  };
}
// Compose the later affine recurrence after the earlier one.
export function compose(earlier, later) {
  return {a: later.a * earlier.a, b: later.a * earlier.b + later.b};
}
