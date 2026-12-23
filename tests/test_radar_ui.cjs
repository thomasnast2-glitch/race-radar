const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');
const root=path.join(__dirname,'..');
const source=fs.readFileSync(path.join(root,'index.html'),'utf8').match(/<script>\s*([\s\S]*?)<\/script>/)[1];
const RacePlanner=require('../planner-model.js');
const RacePricing=require('../pricing.js');
const event={id:'r1',name:'Race',city:'Colmar',date:'2027-01-05',end:'2027-01-05',kind:'Route',dist:[],zone:'centre',source:'https://example.org'};
const bike={id:'cyc-1',name:'Cyclo',city:'Colmar',date:'2027-01-06',end:'2027-01-06',sort:'2027-01-06',kind:'Route',dist:[],region:'Alsace',source:'https://example.org',date_hint:'6 janvier'};
function fixture(){
  const nodes=new Map();
  function node(id){
    if(!nodes.has(id)){const classes=new Set();nodes.set(id,{textContent:'',innerHTML:'',value:id==='search'?'':'all',addEventListener(){},classList:{add(x){classes.add(x)},remove(x){classes.delete(x)},toggle(x,on){on?classes.add(x):classes.delete(x)},contains(x){return classes.has(x)}}})}
    return nodes.get(id);
  }
  let resolveResponse,fail=false,rerenders=0;
  const context=vm.createContext({document:{getElementById:node,querySelectorAll(){return[]}},
    localStorage:{getItem(){return '[]'},setItem(){}},console:{error(){}},RacePlanner,RacePricing,
    renderMonthlyCalendar(){rerenders++},refreshDetailFavorite(){},reliabilityBadge(){return''},favoriteStatusControl(){return''},
    fetch:async url=>{if(fail)throw Error('offline');return {ok:true,json:async()=>url.includes('cycling.json')?
      {cycling:[bike],asOf:'2026-11-26',cyclingCheckedAt:'2026-12-22'}:
      {running:[event],hyrox:[],asOf:'2026-11-01',runningCheckedAt:'2026-12-22'}}}});
  const run=code=>vm.runInContext(code,context);
  run(source+'; TODAY.setTime(new Date("2026-12-23T00:00:00").getTime());let plannerView="cards";');
  return {node,run,fail(){fail=true},recover(){fail=false},rerenders:()=>rerenders};
}
test('Cyclo freshness reflects last source check, not last data edit',async()=>{
  const f=fixture();f.run("tab='cycling'");await f.run('loadCycling()');
  assert.match(f.node('update-message').textContent,/dernier contrôle : 22 décembre 2026/);
  assert.match(f.node('update-message').textContent,/mises à jour le 26 novembre 2026/);
  assert.equal(f.node('update-message').classList.contains('stale'),false);
  assert.match(f.node('results').innerHTML,/Distance à confirmer/);
});
test('Running load failure does not erase the working Cyclo view and remains visible after a tab change',async()=>{
  const f=fixture();f.run("tab='cycling'");await f.run('loadCycling()');
  const rendered=f.node('results').innerHTML;f.fail();await f.run('loadEvents()');
  assert.equal(f.node('results').innerHTML,rendered);
  assert.doesNotMatch(f.node('update-message').textContent,/events.json/);
  f.run("tab='running';refreshUpdateMessage();render()");
  assert.match(f.node('update-message').textContent,/events.json indisponible/);
  assert.match(f.node('results').innerHTML,/Impossible de charger/);
  f.recover();await f.run('loadEvents()');
  assert.match(f.node('update-message').textContent,/dernier contrôle : 22 décembre 2026/);
  assert.equal(f.node('update-message').classList.contains('stale'),false);
  assert.match(f.node('results').innerHTML,/Distance à confirmer/);
});
test('monthly view updates when the independent cycling file arrives',async()=>{
  const f=fixture();f.run("tab='running';plannerView='calendar'");const before=f.rerenders();
  await f.run('loadCycling()');assert.ok(f.rerenders()>before);
});
test('a duplicate alias preserves a previous favorite/status and resolving it does not affect unrelated favorites',()=>{
  const aliases=RacePlanner.eventAliases([{id:'current'},{id:'old',duplicate_of:'current'},{id:'broken',duplicate_of:'missing'}]);
  assert.equal(aliases.get('old'),'current');assert.equal(aliases.has('broken'),false);
  const favorites=new Set(['old','archived-id']);assert.equal(RacePlanner.isFavorite(favorites,'current',aliases),true);
  assert.equal(RacePlanner.savedStatus({old:'goal'},'current',aliases),'goal');
  assert.equal(RacePlanner.savedStatus({old:'goal',current:'registered'},'current',aliases),'registered');
  for(const key of RacePlanner.favoriteKeys('current',aliases))favorites.delete(key);
  assert.deepEqual([...favorites],['archived-id']);
});

test('relay with only aggregate distance does not appear in individual distance buckets or get an invented price',()=>{
  const relay={id:'relay',kind:'Route',relay:true,dist:[]};
  assert.equal(RacePricing.matchesDistance(relay,'ten'),false);
  assert.equal(RacePricing.price({...relay,dist:[10]},10,'running',{}).status,'unavailable');
});
