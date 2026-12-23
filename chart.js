function chart(values, labels, position = values.length - 1) {
  const canvas = document.querySelector('canvas'), ctx = canvas.getContext('2d')
  const w = canvas.clientWidth, h = canvas.clientHeight
  const css = getComputedStyle(document.body)
  const color = key => css.getPropertyValue('--' + key)
  canvas.width = w * 2
  canvas.height = h * 2
  ctx.scale(2, 2)
  const low = Math.min(...values), high = Math.max(...values)
  const x = i => 72 + (w - 95) * i / Math.max(1, values.length - 1)
  const y = v => h - 38 - (h - 64) * (v - low) / (high - low || 1)
  ctx.font = '12px monospace'
  ctx.fillStyle = color('muted')
  for (let i = 0; i <= 4; i++) {
    const value = low + (high - low) * i / 4
    ctx.fillText(Number(value.toFixed(2)).toLocaleString('en-US'), 0, y(value) + 4)
    ctx.fillRect(70, y(value), w - 84, .35)
    if (high === low) break
  }
  ctx.fillText(labels[0], 66, h - 8)
  if (labels.length > 1) ctx.fillText(labels.at(-1), w - 76, h - 8)
  ctx.beginPath()
  values.forEach((v, i) => ctx.lineTo(x(i), y(v)))
  ctx.strokeStyle = ctx.fillStyle = color('accent')
  ctx.lineWidth = 3
  ctx.stroke()
  ctx.beginPath()
  ctx.arc(x(position), y(values[position]), 5, 0, 2 * Math.PI)
  ctx.fill()
}
