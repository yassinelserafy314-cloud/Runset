-- Runset 2.0, phase 1: accounts and each person's own data.
-- Every table is locked with row-level security: a signed-in person
-- can read and write only their own rows. Friends tables come in phase 4.

create extension if not exists moddatetime schema extensions;

-- One row per person: display name and pup.
create table public.profiles (
  id          uuid primary key references auth.users(id) on delete cascade,
  name        text not null default '' check (char_length(name) <= 60),
  pet         jsonb not null default '{}'::jsonb,
  created_at  timestamptz not null default now(),
  updated_at  timestamptz not null default now()
);

-- App settings: usual times, sports, water goal, display options, day changes.
create table public.settings (
  user_id     uuid primary key references auth.users(id) on delete cascade,
  data        jsonb not null default '{}'::jsonb,
  version     integer not null default 1,
  updated_at  timestamptz not null default now()
);

-- Training program: blocks, sessions, runs, habits, weekly pattern.
create table public.programs (
  user_id     uuid primary key references auth.users(id) on delete cascade,
  data        jsonb not null default '{}'::jsonb,
  version     integer not null default 1,
  updated_at  timestamptz not null default now()
);

-- One log per person per day: sets, runs, sports, habits, water, check-in.
create table public.logs (
  user_id     uuid not null references auth.users(id) on delete cascade,
  day         date not null,
  data        jsonb not null default '{}'::jsonb,
  updated_at  timestamptz not null default now(),
  primary key (user_id, day)
);

create index logs_user_day on public.logs (user_id, day desc);

-- Keep updated_at current.
create trigger profiles_touch before update on public.profiles
  for each row execute procedure extensions.moddatetime(updated_at);
create trigger settings_touch before update on public.settings
  for each row execute procedure extensions.moddatetime(updated_at);
create trigger programs_touch before update on public.programs
  for each row execute procedure extensions.moddatetime(updated_at);
create trigger logs_touch before update on public.logs
  for each row execute procedure extensions.moddatetime(updated_at);

-- Bump version on every settings/program save, so two devices can't
-- silently overwrite each other (the app sends the version it last saw).
create or replace function public.bump_version() returns trigger
language plpgsql as $$
begin
  new.version := old.version + 1;
  return new;
end $$;

create trigger settings_version before update on public.settings
  for each row execute procedure public.bump_version();
create trigger programs_version before update on public.programs
  for each row execute procedure public.bump_version();

-- New sign-ups get empty rows to fill in during onboarding.
create or replace function public.handle_new_user() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  insert into public.profiles (id, name)
    values (new.id, coalesce(new.raw_user_meta_data->>'name', ''));
  insert into public.settings (user_id) values (new.id);
  insert into public.programs (user_id) values (new.id);
  return new;
end $$;

create trigger on_auth_user_created after insert on auth.users
  for each row execute procedure public.handle_new_user();

-- Privacy: own rows only, for every table.
alter table public.profiles enable row level security;
alter table public.settings enable row level security;
alter table public.programs enable row level security;
alter table public.logs     enable row level security;

create policy "own profile" on public.profiles
  for all to authenticated
  using (id = (select auth.uid())) with check (id = (select auth.uid()));

create policy "own settings" on public.settings
  for all to authenticated
  using (user_id = (select auth.uid())) with check (user_id = (select auth.uid()));

create policy "own program" on public.programs
  for all to authenticated
  using (user_id = (select auth.uid())) with check (user_id = (select auth.uid()));

create policy "own logs" on public.logs
  for all to authenticated
  using (user_id = (select auth.uid())) with check (user_id = (select auth.uid()));
