'use strict';
const assert=require('node:assert/strict');
const {call,inspect}=require('./provider.cjs');
const wrap=q=>({choices:[{finish_reason:'stop',message:{content:JSON.stringify(q)}}]});
const tags=Array.from({length:10},(_,i)=>'#태그'+i).join(' ');
const good={ig:'설명\n'+tags,blog:['하나','둘','셋'].map(h=>'## '+h+'\n'+('한글 문장 '.repeat(30))).join('\n'),x:'원문에서 정한 내용입니다.',cover_brief:'An editorial illustration of three connected objects'};
assert.deepEqual(inspect(good).problems,[]);
assert.deepEqual(inspect({...good,blog:good.blog+' '+('사실 '.repeat(95))}).problems,[]);
assert.equal(inspect({...good,blog:'짧은 글'}).problems.length,2);
for(const size of [499,500,790,791,1200]){
 const prefix='## 행사\n사실\n\n## 표창\n사실\n\n## 계획\n';
 const blog=prefix+'글'.repeat(size-prefix.length);
 assert.equal(inspect({...good,blog}).problems.length,size===499?1:0);
}
(async()=>{
 const auth='example-key-that-is-not-real';
 const row={source:{title:'기사',body:'기사 원문'},request_id:'a'.repeat(48)+':text'};
 let order=[];
 global.fetch=async(_u,opt)=>{
  order.push(JSON.parse(opt.body));
  if(order.length===1)return new Response(JSON.stringify(wrap({...good,x:'가'.repeat(150)})),{headers:{'content-type':'application/json'}});
  return new Response(JSON.stringify(wrap(good)),{headers:{'content-type':'application/json'}});
 };
 let r=await call('text',row,auth,true);
 assert.equal(r.status,200);
 assert.equal(order.length,2);
 assert.match(order[1].messages[0].content,/X 150자/);
 let n=0;global.fetch=async()=>{n++;return new Response('{}',{status:429,headers:{'content-type':'application/json'}})};
 r=await call('text',row,auth,true);assert.equal(r.status,429);assert.equal(n,1);
 console.log('PASS format repair, normalized fields and no quota retry');
})().catch(e=>{console.error(e);process.exitCode=1});
