// Optional acceptance test. Set EDGE_PATH for your local Chromium-based browser.
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const {pathToFileURL} = require('node:url');
const {chromium} = require('playwright');
const root = path.join(__dirname, '..');
const data = require('../sports_data_pilots/catalog.json');
const fi = require('../tools/finnish.json');
const edge = process.env.EDGE_PATH || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
async function main(){
  const browser = await chromium.launch({...(fs.existsSync(edge)?{executablePath:edge}:{}),
    headless:true,args:['--disable-background-networking']});
  const qa = path.join(root,'_work','browser');
  fs.mkdirSync(qa,{recursive:true});
  const logs=[],downloads=[];
  const sides=[1440,1000,760,375,320];
  const checks={views:0,downloads:0,searches:0};
  try {
    for(const width of sides){
      const ctx = await browser.newContext({offline:true,viewport:{width,height:940},acceptDownloads:true});
      const p=await ctx.newPage();
      p.setDefaultTimeout(5200);
      p.on('pageerror',err=>logs.push(err.message));
      p.on('console',m=>{if(m.type()==='error')logs.push(m.text().slice(0,200))});
      p.on('request',req=>{if(/^https?:/.test(req.url()))logs.push(req.url())});
      await p.goto(pathToFileURL(path.join(root,'guide','Sports-Data-Pilots.html')).href);
      assert.equal(await p.locator('#list button').count(),20);
      for(const lang of ['fi','en']){
        await p.locator('#'+lang).click();
        for(const r of data){
          if(width>760)await p.locator('#list button[data-id="'+r.id+'"]').click();
          else await p.locator('#mobile').selectOption(String(r.id));
          assert.equal(await p.locator('h1').innerText(),lang==='fi'?r.question:r.en);
          const desc=await p.locator('.intro').innerText();
          assert.equal(desc,lang==='fi'?r.fi:r.method);
          assert.equal(await p.locator('.evidence p').innerText(),lang==='fi'?r.evidence:r.results);
          assert.ok((await p.locator('.actions a').getAttribute('href')).endsWith('/pilots/'+r.key));
          if(r.id===1 || r.id===10 || r.id===20)await p.screenshot({path:path.join(qa,lang+'-'+width+'-'+r.id+'.png'),fullPage:true});
          const notes=await p.locator('details p').allTextContents();
          assert.deepEqual(notes,lang==='fi'?[fi[r.id].schema,fi[r.id].limits]:[r.schema,r.limits]);
          const failures=await p.evaluate(()=>Array.from(document.querySelectorAll('body,main,article,h1,.evidence,.hero,aside,button,.actions,.intro,summary,pre')).filter(e=>e.clientWidth>0&&e.scrollWidth-e.clientWidth>2).map(e=>[e.tagName,e.className,e.scrollWidth,e.clientWidth]));
          assert.deepEqual(failures,[],[lang,r.key,width,JSON.stringify(failures)].join(' '));
          assert.ok(await p.locator('.hero img').evaluate(async el=>{await el.decode();return el.naturalWidth>100}));
          if(lang==='fi'&&width===sides[0]){
            for(const type of ['input','result']){
              const event=p.waitForEvent('download');
              await p.locator('.actions button').nth(type==='input'?0:1).click();
              const download=await event;
              const filename=r.key+'-'+type+'.json';
              assert.equal(download.suggestedFilename(),filename);
              await download.saveAs(path.join(qa,filename));
              downloads.push(filename);checks.downloads++;
            }
          }
          checks.views++;
        }
        await p.locator('#q').fill('zzzzzzzz');
        assert.equal(await p.locator('#count').innerText(),'0 / 20');
        await p.locator('#panel button').click();
        await p.locator('#q').fill('UIMARI');
        assert.equal(await p.locator('#count').innerText(),'1 / 20');
        await p.locator('#q').fill('');
        await p.locator('#group').selectOption('3');
        assert.equal(await p.locator('#count').innerText(),'2 / 20');
        await p.locator('#group').selectOption('0');
        await p.locator('.next button').last().click();
        assert.equal(await p.locator('h1').innerText(),lang==='fi'?data[4].question:data[4].en);
        checks.searches+=3;
      }
      await ctx.close();
    }
    assert.equal(new Set(downloads).size,40);
    assert.deepEqual(logs,[]);
    console.log(JSON.stringify({checks,logs}));
  }finally{await browser.close()}
}
main().catch(e=>{console.error(e);process.exitCode=1});
