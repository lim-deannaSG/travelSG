# Travel Companion SG

A mobile web app for Singaporeans travelling overseas: converts prices to S$, checks if an item is cheaper than in Singapore (after tourist tax refunds and SG GST), and tracks your GST-free allowance.

## Files
- `index.html`: the whole app (HTML, CSS, JS in one file)
- `api/rates.js`: serverless function that serves live mid-market rates at `/api/rates` (source: open.er-api.com, refreshed hourly via edge cache)

## Deploy on Vercel
Option A (GitHub, recommended):
1. Create a new GitHub repo and upload these files (keep the `api` folder).
2. In Vercel: Add New → Project → import the repo. Framework preset: **Other**. No build command, no output directory.
3. Deploy. Your app is at `https://<project>.vercel.app`.

Option B (command line):
1. Install Node.js, then in this folder run `npx vercel` and follow the prompts.
2. Run `npx vercel --prod` to publish.

## Custom domain
Vercel → your project → Settings → Domains → add e.g. `travel.dollarsandsense.sg`, then add the DNS record Vercel shows.

## Not included in this version
- Community deals board and photo matching (these used Claude's hosted features; they need a database, logins and an AI API key on your own server).

## Six-monthly price update
The prices come from `Travel_Shopping_Price_Database.xlsx`. Next review: Jun 2027.
1. Update the SG Catalogue and Overseas Prices sheets.
2. `pip install openpyxl`
3. `python tools/update_prices.py Travel_Shopping_Price_Database.xlsx index.html`
4. Commit and push. Vercel redeploys automatically.

The script lists any rows it skipped, such as a source link that doesn't match its retailer.
