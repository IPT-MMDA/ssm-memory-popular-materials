import test from 'node:test';
import assert from 'node:assert/strict';
import {step, simulate, memoryBytes, compose, RATES} from '../memory.mjs';
const close = (a, b) => assert.ok(Math.abs(a - b) < 1e-10, `${a} != ${b}`);

test('zero input and zero state remain zero', () => {
  const p = {delta: .5, B: [1, 1, 1, 1], C: [1, 1, 1, 1]};
  const r = step([0,0,0,0], 0, p);
  assert.deepEqual(r.h, [0,0,0,0]); close(r.y, 0);
});
test('retention matches analytic exponential decay for 20 input-free steps', () => {
  const p = {delta: .4, B: [1,1,1,1], C: [1,1,1,1]};
  let h = [1,1,1,1];
  for (let i=0; i<20; i++) h = step(h, 0, p).h;
  h.forEach((value,i) => close(value, Math.exp(-RATES[i]*.4*20)));
});
test('changing readout does not change memory state', () => {
  const p = {delta: .8, B: [1,.8,.6,.4], C: [1,0,0,0]};
  const a = step([1,.5,-.2,.1], .7, p);
  const b = step([1,.5,-.2,.1], .7, {...p, C: [0,0,0,1]});
  assert.deepEqual(a.h, b.h); assert.notEqual(a.y,b.y);
});
test('constant drive agrees with the closed form of a geometric sum', () => {
  const p = {delta: .2, B: [1,1,1,1], C: [.25,.25,.25,.25]};
  let h = [0,0,0,0];
  for(let i=0;i<50;i++) h = step(h, 1, p).h;
  h.forEach((value,i)=>{const a=Math.exp(-RATES[i]*.2);close(value,.2*(1-a**50)/(1-a));});
});
test('affine composition preserves sequence order and is associative', () => {
  const a={a:.8,b:.2},b={a:.7,b:.3},c={a:.6,b:-.2};
  const ab=compose(a,b);close(ab.a,.56);close(ab.b,.44);
  const left=compose(compose(a,b),c),right=compose(a,compose(b,c));
  close(left.a,right.a);close(left.b,right.b);
  const h=.57;close(left.a*h+left.b,c.a*(b.a*(a.a*h+a.b)+b.b)+c.b);
});
test('stream length changes KV but not Mamba cache; dimensions scale both correctly', () => {
  const short=memoryBytes({length:4096}),long=memoryBytes({length:8192});
  assert.equal(short.ssm,24*2048*16*2);assert.equal(short.conv,24*2048*4*2);
  assert.equal(short.ssm+short.conv,1.875*1024**2);assert.equal(short.kv,384*1024**2);
  assert.equal(long.ssm,short.ssm);assert.equal(long.kv,short.kv*2);
  const wide=memoryBytes({length:4096,stateSize:32});assert.equal(wide.ssm,short.ssm*2);
  const fp32=memoryBytes({length:4096,bytes:4});assert.equal(fp32.kv,short.kv*2);
});
test('demo stays finite across all UI endpoints and demonstrates background retention', () => {
  for(const selective of [true,false]) for(const scale of [.2,1,2])
    for(const r of simulate({selective,scale})) for(const value of [...r.h,r.y]) assert.ok(Number.isFinite(value));
  assert.ok(simulate()[3].h[0] > simulate({selective:false})[3].h[0]);
});
