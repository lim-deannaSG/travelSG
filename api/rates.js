// Vercel serverless function: GET /api/rates
// Returns mid-market rates as "1 SGD = x foreign", cached at the edge for an hour.
const CODES = ['JPY','KRW','THB','MYR','HKD','TWD','CNY','USD','EUR','GBP','CHF','AUD','NZD','IDR','VND','PHP','INR'];

module.exports = async (req, res) => {
  try {
    const r = await fetch('https://open.er-api.com/v6/latest/SGD');
    if (!r.ok) throw new Error('upstream ' + r.status);
    const j = await r.json();
    if (j.result !== 'success' || !j.rates) throw new Error('bad payload');
    const rates = {};
    for (const c of CODES) if (typeof j.rates[c] === 'number') rates[c] = j.rates[c];
    res.setHeader('Cache-Control', 's-maxage=3600, stale-while-revalidate=86400');
    res.status(200).json({ base: 'SGD', source: 'open.er-api.com', updated: new Date(j.time_last_update_unix * 1000).toISOString(), rates });
  } catch (e) {
    res.setHeader('Cache-Control', 'no-store');
    res.status(502).json({ error: 'rates unavailable' });
  }
};
