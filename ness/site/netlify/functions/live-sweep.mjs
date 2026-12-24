// Hourly: close live games that were left open for more than 3 hours (see sweep() in live.mjs).
import { sweep } from './live.mjs';

export default async () => {
  const r = await sweep();
  console.log('live sweep', JSON.stringify(r));
  return new Response(JSON.stringify(r), { headers: { 'Content-Type': 'application/json' } });
};

export const config = { schedule: '@hourly' };
