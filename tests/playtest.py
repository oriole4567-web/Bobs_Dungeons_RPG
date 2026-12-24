"""Plays the game in headless Chromium with a simple bot and prints how deep each class gets.
Needs: pip install playwright && playwright install chromium
Run from the repository root: python3 tests/playtest.py
"""
import os,http.server,threading,functools
from playwright.sync_api import sync_playwright
BOT='''(N)=>{const out={};portrait=(f,cb)=>{hide();cb()};ui=draw=save=()=>{};pop=()=>{};die=()=>{};
for(const c of ['fighter','ranger','wizard']){out[c]=[];for(let g=0;g<N;g++){
 hide();newGame(c);let n=0,log=[],lv0=3,dl=[];const click=a=>{const b=document.querySelector('#card [data-a="'+a+'"]');if(b&&!b.disabled){b.click();return 1}};
 while(!S.over&&S.f<16&&n++<60000){clearTimeout(timer);walk=null;const p=P();
  if(busy()){if(S.fell)click('rise');else if(p.pend)click(pick(['might','tough','agi']));else if(S.loot){const l=S.loot,o=p[l.k];const v=x=>x.s?x.c*(x.s+1)/2+x.e*2:x.a+x.e*1.3;click(v(l)>v(o)?'equip':'sell')}
   else if(S.shop){if(S.wares&&S.wares.sp&&click('bs-'+S.wares.sp))continue;if(S.wares&&S.wares.pt[0]&&R()<.4&&click('bq-'+S.wares.pt[0]))continue;while(p.pots<3&&click('bp'));if(R()<.3&&click('br'))continue;if(p.lives<3)click('bl');if(R()<.5?click('bw'):click('ba'))continue;if(click('bw')||click('ba'))continue;log.push([S.f,p.lv,p.lives,S.turn,S.w+'x'+S.h]);click('down')}
   else if(S.rare)click('rare-ok');else if(S.stair)click('shop');else throw Error('stuck modal');continue}
  if(p.hp<p.max*.35&&p.pots){drink();continue}
  const v=seeM();if(p.lives<lv0)dl.push(S.f);lv0=p.lives;
  if(v.length){v.sort((a,b)=>Math.abs(a.x-p.x)+Math.abs(a.y-p.y)-Math.abs(b.x-p.x)-Math.abs(b.y-p.y));const m=v[0],d=Math.abs(m.x-p.x)+Math.abs(m.y-p.y);
   const t=S.turn;if(R()<.35){const o=magicList().filter(x=>x.ok&&x.id!=='p-heal');if(o.length){useMagic(pick(o).id);if(S.turn!==t)continue}}if(!p.cd)ability();if(S.turn!==t)continue;if(d===1)step(m.x-p.x,m.y-p.y);else{p.guard=1;endTurn()}continue}
  if(p.hp<p.max*.6){endTurn();continue}
  let t=nextGoal();if(t<0){const s=S.items.find(o=>o.k==='stairs');t=I(s.x,s.y)}
  const r=route(t);if(!r)throw Error('no route floor '+S.f);const x=r[0]%S.w-p.x,y=(r[0]/S.w|0)-p.y;step(x,y)}
 out[c].push([S.f,S.p.lv,S.p.lives,S.p.spells.join(','),JSON.stringify(S.p.inv),S.L.floors.reduce((a,f)=>a+(f.casts||0),0),dl.join(' ')])}}return out}'''

H=functools.partial(http.server.SimpleHTTPRequestHandler,directory=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));H.log_message=lambda *a:None
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8123),H);threading.Thread(target=srv.serve_forever,daemon=True).start()
MOCK='''window.__db={};window.claude={use:async n=>n==='db'?{doc:p=>({set:async v=>{window.__db[p]=v}}),collection:()=>({limit:()=>({get:async()=>({docs:[]})})})}:null}'''
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':390,'height':760},device_scale_factor=2);c.add_init_script(MOCK);pg=c.new_page()
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    U='http://127.0.0.1:8123/index.html'
    pg.goto(U);pg.wait_for_timeout(400);pg.click('[data-a=c-fighter]');pg.wait_for_timeout(900);pg.screenshot(path='s1.png')
    import time;t=time.time();pg.wait_for_function("!pic");print('portrait gone after',round(.9+time.time()-t,1))
    pg.evaluate("S.p.wpn.rg=.4;S.p.hp=P().max=90;const c0=[...vis].filter(i=>S.g[i]&&Math.abs(i%S.w-P().x)+Math.abs((i/S.w|0)-P().y)===1);const m0=spawn(2,{x:c0[0]%S.w,y:c0[0]/S.w|0});m0.max=m0.hp=40;m0.up=1;S.mons=[m0];window.m0=m0;ui();draw()")
    for i in range(6):pg.evaluate("step(m0.x-P().x,m0.y-P().y)")
    pg.wait_for_timeout(150);pg.screenshot(path='s2.png');pg.evaluate("S.p.hp=20;S.fell=0;hide();nums()");pg.wait_for_timeout(150);pg.screenshot(path='s3.png')
    pg.evaluate("hide();S.mons=[];S.p.coins=200;S.shop=1;pump()");pg.wait_for_timeout(150);pg.screenshot(path='s4.png');pg.evaluate("S.shop=0;hide();save(true)")
    pg.evaluate("S.f=9;P().lv=8;norm(P());P().spells.push('frost','bolt','blink');P().sc.blink=5;P().inv={haste:1,fire:2,vigor:1};P().fx={str:12};S.mons=[];const c0=[...vis].filter(i=>S.g[i]&&i!=I(P().x,P().y));for(const i of c0.slice(0,3)){const m=spawn(9,{x:i%S.w,y:i/S.w|0});S.mons.push(m)};look();ui();draw();magic()");pg.wait_for_timeout(200);pg.screenshot(path='m1.png')
    pg.evaluate("hide();cast('frost');ui();draw()");pg.wait_for_timeout(300);pg.screenshot(path='m2.png')
    pg.evaluate("hide();S.shop=1;S.wares=null;P().coins=500;pump()");pg.wait_for_timeout(200);pg.evaluate("$('veil').scrollTop=9999");pg.screenshot(path='m3.png');pg.evaluate("S.shop=0;S.mons=[];hide();S.f=1")
    r=pg.evaluate(BOT,3)
    for k,v in r.items():print(k,v)
    print('db docs',pg.evaluate("[Object.keys(__db).length,Math.max(...Object.values(__db).map(v=>JSON.stringify(v).length))]"),pg.evaluate("logs.slice(0,9).map(advise)"))
    pg.reload();pg.wait_for_timeout(400);pg.evaluate("pic=0;hide();book(logs[2].id)");pg.wait_for_timeout(300);pg.screenshot(path='s5.png',full_page=False)
    pg.evaluate("$('veil').scrollTop=9999");pg.wait_for_timeout(100);pg.screenshot(path='s6.png')
    pg.set_viewport_size({'width':1200,'height':760});pg.evaluate("S=null;newGame('wizard')");pg.wait_for_timeout(700);pg.screenshot(path='s7.png');pg.wait_for_function("!pic");pg.evaluate("S.mons.push(spawn(3,{x:P().x+1,y:P().y}));look();ui();draw()");pg.wait_for_timeout(300);pg.screenshot(path='s8.png')
    pg.set_viewport_size({'width':390,'height':760});pg.evaluate("S=null;newGame('ranger')");pg.wait_for_function("!pic");pg.evaluate("S.mons=[];S.items.forEach(o=>{if(o.k==='chest')o.open=1});for(let i=0;i<S.g.length;i++)if(S.g[i])for(const k of[0,1,-1,S.w,-S.w,S.w+1,S.w-1,1-S.w,-1-S.w])S.seen[i+k]=1;explore()")
    pg.wait_for_function("S.stair||!walk",timeout=60000);pg.wait_for_timeout(300);print('explore->stairs',pg.evaluate("[S.stair,S.msg.slice(-2)]"));pg.screenshot(path='m4.png')
    pg.evaluate("hide();S.stair=0;P().pend=0;S.loot={k:'wpn',n:'Rusty dagger',c:1,s:4,e:0,v:0};P().wpn={n:'Longsword',c:1,s:8,e:2,v:2};pump()");pg.click('[data-a=equip]');pg.wait_for_timeout(150);pg.screenshot(path='m5.png');print('after 1 tap',pg.evaluate("[P().wpn.n,!!S.loot]"));pg.click('[data-a=equip]');print('after 2 taps',pg.evaluate("[P().wpn.n,!!S.loot]"))
    pg.evaluate("hide();S.mons=[];const m=spawn(4,{x:P().x,y:P().y-1});if(S.g[I(m.x,m.y)]){S.mons.push(m)}else{m.y=P().y+1;S.mons.push(m)};const m2=spawn(4,{x:P().x+1,y:P().y});S.mons.push(m2);P().hp=P().max*.2;look();ui();draw()");pg.wait_for_timeout(300);pg.screenshot(path='m6.png');pg.click('#b-help');pg.wait_for_timeout(150);print('menu opens',pg.evaluate("$('ttl').textContent"));pg.evaluate("hide();P().lives=5;S.shop=1;P().coins=900;pump()");pg.evaluate("$('veil').scrollTop=9999");pg.screenshot(path='m7.png');pg.evaluate("S.shop=0;hide();P().shards=2;const m=spawn(3,{x:1,y:1},true);S.mons.push(m);slay(m)");print('cap',pg.evaluate("[P().lives,S.msg.slice(-1)[0]]"))
    print('errors',errs[:6]);b.close()
