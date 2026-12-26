// The same model as in src/local/model.py. A test checks that both give equal results.
export const RULES = ['dear', 'easy', 'bulky', 'pay']
class Luck {
  constructor(seed) { this.s = Math.imul(seed, 2654435761) >>> 0 }
  u() { this.s = (this.s + 0x6D2B79F5) >>> 0; let t = this.s; t = Math.imul(t ^ t >>> 15, t | 1) >>> 0; t = (t ^ t + (Math.imul(t ^ t >>> 7, t | 61) >>> 0)) >>> 0; return ((t ^ t >>> 14) >>> 0) / 4294967296 }
  n() { const a = this.u(), b = this.u(); return Math.sqrt(-2 * Math.log(1 - a)) * Math.cos(2 * Math.PI * b) }
}
export function future(c, seed) {
  const s = c.spread, r = seed === null ? null : new Luck(seed), n = k => r ? Math.exp(s[k] * r.n() - s[k] ** 2 / 2) : 1, f = { freight: n('freight'), demand: n('demand'), local: {}, late: {} }
  for (const p of ['assembly', ...Object.keys(c.parts)]) { f.local[p] = n('local'); f.late[p] = r ? +(r.u() < s.delay) : 0 } return f
}
export function unit(c, f, here) {
  const rate = c.freight * f.freight, w = c.whole; if (!here.includes('assembly')) return { cost: w.price * (1 + w.duty) + w.litres * rate, litres: w.litres, share: 0 }
  let cost = c.assembly.local * f.local.assembly, space = 0, made = cost
  for (const [k, p] of Object.entries(c.parts)) if (here.includes(k)) { cost += p.local * f.local[k]; made += p.local * f.local[k] } else { cost += p.buy * (1 + c.duty); space += p.litres * c.gap }
  cost += space * rate; return { cost, litres: space, share: made / cost }
}
export const gain = (c, here, k) => { const f = future(c, null); return unit(c, f, here).cost - unit(c, f, [...here, k]).cost }
const top = (a, f) => a.reduce((x, y) => f(y) > f(x) ? y : x)
export function choose(c, rule, here, open, left) {
  const p = c.parts; if (rule === 'dear') return top(open, k => p[k].buy); if (rule === 'bulky') return top(open, k => p[k].litres)
  if (rule === 'easy') return top(open, k => -p[k].tool - p[k].months / 100)
  const worth = k => (gain(c, here, k) * c.month * Math.max(0, left - p[k].months) / 1e5 - p[k].tool) / p[k].months, best = top(open, worth); return worth(best) > 0 ? best : null
}
// pick returns a part, null to leave the rest imported, or undefined to pause and ask
export function play(c, f, pick) {
  const first = unit(c, f, []), here = [], made = {}, order = [], rows = []; let busy = [['assembly', c.assembly.months + f.late.assembly]], open = Object.keys(c.parts), money = -c.assembly.tool, stop = false
  for (let m = 0; m < c.months; m++) {
    for (const b of busy.filter(b => b[1] <= m)) { here.push(b[0]); made[b[0]] = m } busy = busy.filter(b => b[1] > m)
    while (here.includes('assembly') && busy.length < c.teams && open.length && !stop) {
      const k = pick([...here, ...busy.map(b => b[0])], open, c.months - m); if (k === undefined) return { ask: true, m, here, busy, open, money, rows, order }
      if (k === null) { stop = true; break } open = open.filter(x => x !== k); order.push(k); money -= c.parts[k].tool; busy.push([k, m + c.parts[k].months + f.late[k]])
    }
    const u = unit(c, f, here), fresh = Object.values(made).filter(t => m - t < 3).length; money += (first.cost - u.cost - c.bad * fresh) * c.month * f.demand / 1e5; rows.push({ m, money, litres: u.litres, share: u.share, cost: u.cost, here: [...here], busy: busy.map(b => b[0]) })
  }
  return { ask: false, m: c.months, here, busy, open, money, rows, order, litres: rows.at(-1).litres, share: rows.at(-1).share, cost: rows.at(-1).cost }
}
export const byRule = (c, f, rule) => play(c, f, (here, open, left) => choose(c, rule, here, open, left))
