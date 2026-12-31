-- Reports page in the app, for the owner's account only.
-- Who may use it is decided here on the server (private.admins, not reachable from the app), so hiding the
-- Settings row is only cosmetic: every admin_* function refuses anyone who isn't listed.
create table if not exists private.admins (user_id uuid primary key references auth.users(id) on delete cascade);
insert into private.admins(user_id) values ('b95be02b-45a4-4dce-a1b5-edc0c98e88b2') on conflict do nothing;

create or replace function private.is_admin() returns boolean
language sql stable security definer set search_path = '' as $$
  select auth.uid() is not null and exists (select 1 from private.admins a where a.user_id = auth.uid())
$$;
revoke all on function private.is_admin() from public, anon, authenticated;

-- true only for the owner; the app uses it to show the Reports row
create or replace function public.admin_check() returns boolean
language sql stable security definer set search_path = '' as $$ select private.is_admin() $$;

create or replace function public.admin_reports(p_status text default 'open')
returns table(id bigint, created_at timestamptz, status text, reason text, context jsonb,
              reporter uuid, reporter_name text, reported uuid, reported_name text, reported_total bigint)
language plpgsql stable security definer set search_path = '' as $$
begin
  if not private.is_admin() then raise exception 'Not allowed' using errcode = '42501'; end if;
  return query
    select r.id, r.created_at, r.status, r.reason, r.context,
           r.reporter, pr.name, r.reported, pd.name,
           (select count(*) from public.reports r2 where r2.reported = r.reported)
    from public.reports r
    left join public.profiles pr on pr.id = r.reporter
    left join public.profiles pd on pd.id = r.reported
    where p_status = 'all' or r.status = p_status
    order by r.created_at desc
    limit 200;
end $$;

create or replace function public.admin_dismiss_report(p_id bigint) returns void
language plpgsql security definer set search_path = '' as $$
begin
  if not private.is_admin() then raise exception 'Not allowed' using errcode = '42501'; end if;
  update public.reports set status = 'dismissed' where id = p_id and status = 'open';
end $$;

-- the same step as "select private.moderate_user(...)" in moderation-steps.md
create or replace function public.admin_remove_user(p_user uuid, p_note text default null) returns void
language plpgsql security definer set search_path = '' as $$
begin
  if not private.is_admin() then raise exception 'Not allowed' using errcode = '42501'; end if;
  if p_user is null or p_user = auth.uid() or exists (select 1 from private.admins a where a.user_id = p_user) then
    raise exception 'This account can''t be removed here';
  end if;
  perform private.moderate_user(p_user, left(coalesce(p_note, 'Removed from the Reports page'), 500));
end $$;

revoke all on function public.admin_check(), public.admin_reports(text), public.admin_dismiss_report(bigint), public.admin_remove_user(uuid, text) from public, anon;
grant execute on function public.admin_check(), public.admin_reports(text), public.admin_dismiss_report(bigint), public.admin_remove_user(uuid, text) to authenticated;
