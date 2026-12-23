const $ = id => document.getElementById(id)
const usd = value => value == null ? '—' : '$' + value.toLocaleString('en-US',{maximumFractionDigits:2})
const months = [...new Set(snapshot.map(row=>row[0]))]
for (const name of new Set(snapshot.map(row=>row[1]))) $('plan').add(new Option(name,name))

function filtered(plan, count) {
  return months.slice(-count).map(month => {
    let accounts = 0, mrr = 0
    for (const [date, tier, users, revenue] of snapshot) {
      if (month === date && (plan === 'All plans' || tier === plan)) {
        accounts += users
        mrr += revenue
      }
    }
    return [month, mrr, accounts, accounts ? +(mrr/accounts).toFixed(2) : null]
  })
}

function render() {
  const rows = filtered($('plan').value, +$('period').value)
  const [month,mrr,accounts,arpu] = rows.at(-1), previous = rows.at(-2)[1]
  $('month').textContent = 'As of ' + month
  $('range').textContent = rows[0][0] + ' → ' + month
  $('mrr').textContent = usd(mrr)
  $('accounts').textContent = accounts.toLocaleString('en-US')
  $('arpu').textContent = usd(arpu)
  $('delta').textContent = previous ? ((mrr/previous-1)*100).toFixed(1)+'%' : '—'
  document.querySelector('tbody').replaceChildren(...rows.slice().reverse().map(([date,total,n,average])=>{
    const tr = document.createElement('tr')
    for (const value of [date,usd(total),n,usd(average)]) tr.insertCell().textContent = value
    return tr
  }))
  const points = rows.filter(r=>r[$('metric').value] != null)
  chart(points.map(r=>r[$('metric').value]),points.map(r=>r[0]))
  $('save').onclick = () => {
    const data = ['month,plan,mrr_usd,accounts,arpu_usd', ...rows.map(([date,...values])=>
      [date,$('plan').value,...values].join(','))].join('\n')
    const link = document.createElement('a')
    link.download = 'cloudly.csv'
    link.href = URL.createObjectURL(new Blob([data],{type:'text/csv'}))
    link.click()
    setTimeout(()=>URL.revokeObjectURL(link.href),1000)
  }
}
window.onresize = $('metric').onchange = $('period').onchange = $('plan').onchange = render
render()
