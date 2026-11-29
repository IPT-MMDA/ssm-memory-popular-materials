import {simulate} from '../memory.mjs';
import {writeFileSync} from 'node:fs';
const result = {
  description: 'Hand-parameterized single-channel SSM; not a trained Mamba. Real-valued implemented Mamba-1 recurrence, with D=0.1.',
  A: [-.15, -.5, -1.3, -3], initial_state: [0,0,0,0], selective: true, delta_scale: 1,
  steps: simulate(),
};
writeFileSync(new URL('../assets/demo-data.json', import.meta.url), JSON.stringify(result, null, 2) + '\n');
