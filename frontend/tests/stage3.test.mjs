import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { requestSchema } from '../src/utils/requestValidation.js';
const data = {title:'Synthetic',description:'Synthetic private background',purpose:'Mobility support',amountNeeded:'100.10',urgencyLevel:'medium',supportNeedDescription:'Synthetic support needed for study',functionalImpact:'Synthetic functional learning barrier',requestedSupportType:'Mobility support',publicStory:'',displayPreference:'anonymous',publicConsent:false,bankName:'',accountName:'',accountNumber:''};
test('request accepts private submission with no bank details, public story or consent',()=>{
 assert.equal(requestSchema.safeParse(data).success,true);
 assert.equal(requestSchema.parse({...data,amountNeeded:'9999999999.99'}).amountNeeded,'9999999999.99');
});
test('request limits match API: precise positive money, urgency, descriptions, lengths and grouped bank details',()=>{
 for(const change of [{amountNeeded:'1.001'},{amountNeeded:'1.000'},{amountNeeded:'1e2'},{amountNeeded:'10000000000'},{amountNeeded:'0'},{urgencyLevel:'urgent'},{supportNeedDescription:' '},{title:'x'.repeat(151)},{bankName:'Bank'},{publicConsent:true},{publicStory:'short'},{bankName:'Bank',accountName:'Synthetic',accountNumber:'abcdefghij'}])assert.equal(requestSchema.safeParse({...data,...change}).success,false,JSON.stringify(change));
 assert.equal(requestSchema.safeParse({...data,bankName:'Bank',accountName:'Synthetic',accountNumber:'0123456789'}).success,true);
});
test('core form controls have linked labels, errors and accessible invalid state',()=>{
 for(const file of ['LoginPage','RegisterPage','AdminInviteRegisterPage','SupportRequestWizard']){
  const source=readFileSync(new URL('../src/pages/'+file+'.jsx',import.meta.url),'utf8');
  for(const match of source.matchAll(/\{\.\.\.register\("(\w+)"\)\}/g)){
   const name=match[1];if(name==='publicConsent')continue; // enclosing label is programmatic
   assert.ok(source.includes('htmlFor="'+name+'"'),file+': '+name);
   assert.ok(source.includes('id="'+name+'"'),file+': '+name);
   assert.ok(source.includes('aria-invalid={!!errors.'+name+'}'),file+': '+name);
  }
  assert.ok(source.includes('role="alert"'));
 }
});
test('registration/invitation both require the backend eight-character minimum',()=>{
 for(const file of ['RegisterPage','AdminInviteRegisterPage'])assert.match(readFileSync(new URL('../src/pages/'+file+'.jsx',import.meta.url),'utf8'),/password: z\.string\(\)\.min\(8,/);
});
test('private upload and navigation expose keyboard-operable controls',()=>{
 const upload=readFileSync(new URL('../src/pages/UploadDocs.jsx',import.meta.url),'utf8');
 assert.ok(upload.includes('htmlFor="file-input"'));
 assert.ok(!upload.includes('absolute inset-0 opacity-0'));
 const nav=readFileSync(new URL('../src/layouts/DashboardLayout.jsx',import.meta.url),'utf8');
 for(const expected of ['aria-expanded={mobileMenuOpen}','inert={!mobileMenuOpen}',"event.key === 'Escape'","event.key === 'Tab'",'Skip to main content'])assert.ok(nav.includes(expected));
});

test('corrected normal-text and placeholder color pairs exceed 4.5:1 in both themes',()=>{
 const luminance=hex=>hex.match(/[a-f0-9]{2}/gi).map(v=>parseInt(v,16)/255).map(v=>v<=0.04045?v/12.92:((v+0.055)/1.055)**2.4).reduce((sum,v,i)=>sum+v*[0.2126,0.7152,0.0722][i],0);
 for(const [fg,bg] of [['4a615d','fffdf8'],['607570','fffdf8'],['155e63','fffdf8'],['a8b9b3','172f2d'],['8e9f99','172f2d'],['70b4ac','172f2d'],['b91c1c','fffdf8'],['047857','fffdf8']]){
  const a=luminance(fg),b=luminance(bg);assert.ok((Math.max(a,b)+0.05)/(Math.min(a,b)+0.05)>=4.5,fg+' on '+bg);
 }
});
