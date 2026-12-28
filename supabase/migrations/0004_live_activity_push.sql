-- Live Activity interval timer: lets the Lock Screen move to the next interval while the app is asleep.
-- The phone stores the rest of the timer's schedule here (live_schedule); every 2 seconds a cron job checks for a
-- change that is due and, only then, asks the push function to send it to Apple (ActivityKit push).
-- Rows hold a Live Activity push token and the interval labels; they are deleted when sent, when the timer stops
-- (live_clear), or after 8 hours (Apple ends a Live Activity after 8 hours anyway).

create table if not exists private.live_pushes (
  id bigserial primary key,
  user_id uuid not null references auth.users(id) on delete cascade,
  token text not null,
  at timestamptz not null,
  state jsonb not null,
  final boolean not null default false,
  created_at timestamptz not null default now()
);
create index if not exists live_pushes_at on private.live_pushes (at);
create index if not exists live_pushes_user on private.live_pushes (user_id);
alter table private.live_pushes enable row level security;

-- Called by the app: replaces this user's pending schedule.
create or replace function public.live_schedule(p_token text, p_steps jsonb)
returns integer language plpgsql security definer set search_path = '' as $$
declare n integer;
begin
  if auth.uid() is null then raise exception 'Not signed in'; end if;
  if p_token is null or p_token !~ '^[0-9a-f]{16,256}$' then raise exception 'Bad token'; end if;
  if jsonb_typeof(coalesce(p_steps, '[]'::jsonb)) <> 'array' or jsonb_array_length(coalesce(p_steps, '[]'::jsonb)) > 150 then
    raise exception 'Bad schedule';
  end if;
  delete from private.live_pushes where user_id = auth.uid();
  insert into private.live_pushes (user_id, token, at, state, final)
  select auth.uid(), p_token, to_timestamp((s->>'at')::double precision / 1000),
         jsonb_build_object(
           'label', left(coalesce(s->'state'->>'label', ''), 80),
           'startedAt', (s->'state'->>'startedAt')::double precision,
           'endsAt', (s->'state'->>'endsAt')::double precision,
           'next', left(coalesce(s->'state'->>'next', ''), 80),
           'step', left(coalesce(s->'state'->>'step', ''), 12)),
         coalesce((s->>'final')::boolean, false)
  from jsonb_array_elements(coalesce(p_steps, '[]'::jsonb)) s
  where (s->>'at') ~ '^[0-9.]+$'
    and (s->'state'->>'startedAt') ~ '^[0-9.]+$' and (s->'state'->>'endsAt') ~ '^[0-9.]+$'
    and to_timestamp((s->>'at')::double precision / 1000) between now() - interval '10 seconds' and now() + interval '8 hours';
  get diagnostics n = row_count;
  return n;
end $$;

-- Called by the app when the timer stops or finishes.
create or replace function public.live_clear()
returns void language sql security definer set search_path = '' as $$
  delete from private.live_pushes where user_id = auth.uid();
$$;

-- Called by the push function (service role only): takes the due rows, so each is sent once.
create or replace function public.live_due()
returns table (token text, state jsonb, final boolean)
language sql security definer set search_path = '' as $$
  with d as (
    delete from private.live_pushes where id in (
      select id from private.live_pushes where at <= now() order by at for update skip locked limit 200)
    returning token, state, final, at)
  select token, state, final from d order by at;
$$;

revoke all on function public.live_schedule(text, jsonb) from public, anon;
revoke all on function public.live_clear() from public, anon;
revoke all on function public.live_due() from public, anon, authenticated;
grant execute on function public.live_schedule(text, jsonb) to authenticated;
grant execute on function public.live_clear() to authenticated;
grant execute on function public.live_due() to service_role;

-- Run by cron every 2 seconds. Does nothing (no web call) unless a change is due.
create or replace function private.live_tick()
returns void language plpgsql security definer set search_path = '' as $$
declare s text;
begin
  delete from private.live_pushes where at < now() - interval '2 minutes';
  if not exists (select 1 from private.live_pushes where at <= now()) then return; end if;
  select hook_secret into s from private.push_config where id = 1;
  if s is null then return; end if;
  perform net.http_post(
    url := 'https://rqkwcvilkpokxackjhvo.supabase.co/functions/v1/push',
    body := jsonb_build_object('table', 'live', 'op', 'TICK', 'record', '{}'::jsonb),
    headers := jsonb_build_object('Content-Type', 'application/json', 'x-hook-secret', s),
    timeout_milliseconds := 5000);
end $$;

select cron.schedule('runset-live-activity', '2 seconds', 'select private.live_tick()');
