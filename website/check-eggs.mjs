import assert from 'node:assert/strict';
import {simulate,strategies,worst,capacity,observe,optimalDrops,checkpoints} from './egg-model.js';
for(const key of Object.keys(strategies))for(let answer=0;answer<=100;answer++){
 const h=simulate(answer,key);assert.equal(h.at(-1).low,answer);assert.equal(h.at(-1).high,answer);assert(h.every(d=>d.eggs>=0));assert.equal(h.filter(d=>d.broken).length,2-h.at(-1).eggs);
}
assert.equal(worst('equal'),19);assert.equal(worst('shrinking'),14);
for(const [a,e,s] of [[26,10,14],[98,19,14]]){assert.equal(simulate(a,'equal').length,e);assert.equal(simulate(a,'shrinking').length,s);}
assert.equal(capacity(13),91);assert.equal(capacity(14),105);
assert.deepEqual(observe({low:0,high:1,eggs:1},1,true),{low:0,high:0,eggs:0});
assert.throws(()=>observe({low:10,high:20,eggs:2},10,false));
console.log('All 101 answers identified for both strategies. Worst cases 19/14; presets 26:10/14, 98:19/14; coverage 91/105.');

assert.equal(optimalDrops(37),9);assert.equal(optimalDrops(100),14);
for(const height of [37,100]){const runs=Array.from({length:height+1},(_,a)=>simulate(a,"shrinking",height));assert.equal(Math.max(...runs.map(r=>r.length)),optimalDrops(height));runs.forEach((r,a)=>assert.equal(r.at(-1).low,a));}
assert.deepEqual(strategies.shrinking.floors,[14,27,39,50,60,69,77,84,90,95,99,100]);
