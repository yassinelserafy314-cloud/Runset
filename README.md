# Runset

A gamified training app for gym, runs and your own sports, with a pup that levels up as you train.

Live at GitHub Pages. Data and sign-in run on Supabase; every table is locked with row-level security so each person can only read and write their own rows.

- `index.html` – the app
- `src/rs.js` – sign-in and the Supabase data adapter
- `supabase/migrations/` – database schema
- `vendor/supabase.js` – Supabase client library (MIT)
