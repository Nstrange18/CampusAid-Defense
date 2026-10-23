// Run only against the explicit synthetic server created by stage3_browser_fixture.py.
// Uses installed agent-browser; does not install packages or access production.
import { execFileSync } from 'node:child_process';
import { writeFileSync } from 'node:fs';
import path from 'node:path';
const folder = process.argv[2];
if (!folder || !path.basename(folder).startsWith('campusaid-stage1b-browser-')) throw Error('Verified synthetic fixture directory required');
const session = process.argv.includes('--stage4') ? 'campusaid-stage4' : 'campusaid-stage3';
function cli(...args) {
  const result = execFileSync('agent-browser', ['--session', session, '--json', ...args], { encoding: 'utf8', shell: process.platform === 'win32', timeout: 30000 });
  const parsed = JSON.parse(result);
  if (!parsed.success) throw Error(parsed.error);
  return parsed.data;
}
const evaluate = script => cli('eval', '-b', Buffer.from(script).toString('base64')).result;
const scan = `(() => {
 const visible = el => el.getClientRects().length && !el.closest('[inert]') && getComputedStyle(el).visibility !== 'hidden';
 const controls = [...document.querySelectorAll('input,select,textarea')].filter(visible);
 const unnamed = controls.filter(e=>!e.labels?.length&&!e.getAttribute('aria-label')&&!e.getAttribute('aria-labelledby')).map(e=>e.id||e.name||e.tagName);
 const buttons = [...document.querySelectorAll('button')].filter(visible).filter(e=>!e.innerText.trim()&&!e.getAttribute('aria-label')&&!e.title).map(e=>e.outerHTML.slice(0,160));
 const canvas=document.createElement('canvas');canvas.width=canvas.height=1;
 const ctx=canvas.getContext('2d',{willReadFrequently:true}), colors=new Map();
 const rgb = color => {if(colors.has(color))return colors.get(color);ctx.clearRect(0,0,1,1);ctx.fillStyle=color;ctx.fillRect(0,0,1,1);const pixel=[...ctx.getImageData(0,0,1,1).data];pixel[3]/=255;colors.set(color,pixel);return pixel;};
 const blend = (fg,bg) => fg.slice(0,3).map((v,i)=>v*(fg[3]??1)+bg[i]*(1-(fg[3]??1)));
 const luminance = c => c.map(v=>v/255).map(v=>v<=0.04045?v/12.92:((v+0.055)/1.055)**2.4).reduce((sum,v,i)=>sum+v*[0.2126,0.7152,0.0722][i],0);
 const contrast = (a,b) => (Math.max(luminance(a),luminance(b))+0.05)/(Math.min(luminance(a),luminance(b))+0.05);
 const lowContrast=[]; let measured=0, skippedImages=0;
 for(const el of document.querySelectorAll('body *')) {
  if(!visible(el)||el.disabled||el.closest('button:disabled,svg,script,style')) continue;
  const text=[...el.childNodes].filter(n=>n.nodeType===3).map(n=>n.textContent.trim()).join(' ').trim(); if(!text) continue;
  let chain=[],cursor=el; while(cursor){chain.unshift(cursor);cursor=cursor.parentElement;}
  if(chain.some(e=>getComputedStyle(e).backgroundImage!=='none')){skippedImages++;continue;}
  let bg=[255,255,255];for(const ancestor of chain)bg=blend(rgb(getComputedStyle(ancestor).backgroundColor),bg);
  const style=getComputedStyle(el), size=parseFloat(style.fontSize), bold=parseInt(style.fontWeight)>=700;
  const ratio=contrast(blend(rgb(style.color),bg),bg), required=(size>=24||(bold&&size>=18.66))?3:4.5;
  measured++;if(ratio<required)lowContrast.push({text:text.slice(0,80),ratio:+ratio.toFixed(2),required,color:style.color,bg:bg.map(Math.round),class:el.className});
 }
 const main=document.querySelector('main');
 return {url:location.pathname,width:innerWidth,theme:document.documentElement.classList.contains('dark')?'dark':'light',bodyOverflow:document.documentElement.scrollWidth>innerWidth,mainOverflow:main?main.scrollWidth>main.clientWidth:false,unnamed,unnamedButtons:buttons,measured,skippedImages,lowContrast};
})()`;
const roles = process.argv.includes("--stage4") ? { admin: ["/admin/reports","/admin/requests/1/checklist"], donor: ["/donor/donations/2/upload-proof","/donor/history"] } : {
 public: ['/login','/register'],
 student: ['/student/dashboard','/student/requests/new','/student/requests/1/upload'],
 donor: ['/campaigns','/donor/dashboard','/donor/donations/2/upload-proof'],
 admin: ['/admin/dashboard','/admin/requests/1/review','/admin/requests/1/checklist'],
};
const results=[];
cli("open","http://127.0.0.1:5178/login");
evaluate('localStorage.removeItem("campusaid_token");localStorage.removeItem("campusaid_refresh_token")');
for(const [role,routes] of Object.entries(roles)) {
 if(role!=='public')cli('state','load',path.join(folder,role+'-state.json'));
 for(const route of routes) {
  cli('open','http://127.0.0.1:5178'+route);
  cli('wait','--load','networkidle');
  for(const width of [360,768,1280]) {
   cli('set','viewport',String(width),'900');
   for(const theme of ['light','dark']) {
    evaluate('(async()=>{document.documentElement.classList.toggle("dark",'+(theme==='dark')+');await new Promise(resolve=>setTimeout(resolve,400));})()');
    const result=evaluate(scan);
    if(result.url!==route)throw Error("Unexpected redirect: "+route+" -> "+result.url);
    results.push(result);
    console.log(JSON.stringify({role,route,width,theme,overflow:result.bodyOverflow||result.mainOverflow,unnamed:result.unnamed.length+result.unnamedButtons.length,contrastFailures:result.lowContrast.length}));
   }
  }
 }
}
writeFileSync(path.join(folder,'browser-review.json'),JSON.stringify(results,null,2));
console.log('Completed',results.length,'synthetic page/viewport/theme checks');
