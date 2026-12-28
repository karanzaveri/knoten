// The Pages build serves only released snapshots. Local Python remains the dynamic path.
const files=new Map()
function loadJSON(name){
 if(!files.has(name))files.set(name,fetch(name).then(r=>{if(!r.ok)throw Error(name);return r.json()}))
 return files.get(name)
}
async function frozen(path){
 if(!path.startsWith('/api/'))return loadJSON(path.slice(1))
 const url=new URL(path,location.href),route=url.pathname.split('/').pop(),params=url.searchParams
 const market=params.get('city'),term=(params.get('q')||'').toLowerCase().replace(/[?.!]/g,'').trim()
 if(route==='replay-dates')return loadJSON('replay-dates.json')
 if(route==='ops'){
  const file=['replay',market,params.get('date'),params.get('reference')].join('-')+'.json'
  return (await loadJSON(file))[Math.floor(+params.get('minute')/15)*15]
 }
 if(['hub','expansion'].includes(route))return (await loadJSON(route+params.get('k')+'.json'))[params.get('mode')+'-'+params.get('closure')]
 if(route==='ask'){
 const answers=await loadJSON('answers.json')
 const phrases={'orders':'orders','how many orders in berlin':'orders','wie viele bestellungen':'orders','wie hoch war der deckungsbeitrag':'margin','margin':'margin','voucher leakage':'leakage','sla costs':'sla'}
 return answers[phrases[term]]||{answer:'Choose a supported question above.'}
 }
 if(route==='investigate'){
 const cards=await loadJSON('analyst.json')
 const found=cards.find(c=>c.question.toLowerCase().replace(/[?.!]/g,'')===term)
 if(found)return found
 const terms={margin:['margin','deckungsbeitrag'],delivery:['sla','lieferzeit'],voucher:['voucher','gutschein'],hub:['hub','standort'],recovery:['leakage','gutscheinverlust'],weather:['rain','regen']}
 return cards.find(c=>terms[c.id].includes(term))||{abstain:true}
 }
 return (await loadJSON(market+'-lab.json'))[route+'-'+params.get('stress')]
}
