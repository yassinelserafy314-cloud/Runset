-- "Close friends only": when profiles.share.close is true, a user's posts, records and session details are visible
-- only to the friends they picked. Pup, level, streak and weekly counts stay visible to all friends.
-- Nothing changes for anyone who hasn't turned it on. Apply at publish time (needs Yassin's go-ahead).
create table if not exists public.close_friends (
  user_id uuid not null references auth.users(id) on delete cascade,
  friend_id uuid not null references auth.users(id) on delete cascade,
  created_at timestamptz not null default now(),
  primary key (user_id, friend_id)
);
alter table public.close_friends enable row level security;
drop policy if exists "own close friends" on public.close_friends;
create policy "own close friends" on public.close_friends for all
  using (user_id = (select auth.uid()))
  with check (user_id = (select auth.uid()) and public.are_friends(user_id, friend_id));

create or replace function public.sees_details(owner uuid) returns boolean
language sql stable security definer set search_path = '' as $$
  select owner = auth.uid()
    or not coalesce((select (p.share->>'close')::boolean from public.profiles p where p.id = owner), false)
    or exists (select 1 from public.close_friends c where c.user_id = owner and c.friend_id = auth.uid());
$$;
revoke execute on function public.sees_details(uuid) from public, anon;
grant execute on function public.sees_details(uuid) to authenticated;

create or replace function public.friend_board()
 returns table(user_id uuid, name text, pet jsonb, level integer, xp integer, streak integer, week_start date, week_done integer, week_planned integer, by_type jsonb, ach jsonb, prs jsonb, last_session jsonb, sessions jsonb, is_me boolean, updated_at timestamp with time zone)
 language sql stable security definer set search_path to ''
as $function$
  select p.id, p.name, p.pet, coalesce(s.level,1), coalesce(s.xp,0), coalesce(s.streak,0), s.week_start,
    coalesce(s.week_done,0), coalesce(s.week_planned,0), coalesce(s.by_type,'{}'::jsonb), coalesce(s.ach,'[]'::jsonb),
    case when p.id = auth.uid() or (coalesce((p.share->>'prs')::boolean,false) and public.sees_details(p.id)) then coalesce(s.prs,'[]'::jsonb) else null end,
    case when p.id = auth.uid() or (coalesce((p.share->>'details')::boolean,false) and public.sees_details(p.id)) then s.last_session else null end,
    coalesce(s.sessions,'[]'::jsonb),
    p.id = auth.uid(), s.updated_at
  from public.profiles p left join public.stats s on s.user_id = p.id
  where p.id = auth.uid() or public.are_friends(p.id, auth.uid());
$function$;

drop policy if exists "see own and friends events" on public.events;
create policy "see own and friends events" on public.events for select
  using ((user_id = (select auth.uid())) or (public.are_friends(user_id, (select auth.uid())) and public.sees_details(user_id)));
