-- Offensive-word filter (Apple guideline 1.2: filter objectionable material before it is posted).
-- Words live in private.blocked_words, so the list can be edited without code changes.
-- Matching: whole words only, any case, common letter swaps (a=4/@, e=3, i=1/!, o=0, s=5/$, t=7, u=*/v),
-- stretched letters ("fuuuck"), and a few endings (s, es, ing, in, ed, er, ers) where allow_suffix is true.
-- Messages and group names are refused with a friendly note. Names, pet names, feed posts and shared
-- workouts are saved with the word masked as •••, because those are saved in the background.

create table if not exists private.blocked_words (
  word text primary key,
  allow_suffix boolean not null default true
);
alter table private.blocked_words enable row level security;

insert into private.blocked_words (word, allow_suffix) values
  -- English
  ('fuck', true), ('motherfucker', true), ('fck', true), ('shit', true), ('bullshit', true), ('bitch', true),
  ('bastard', true), ('cunt', true), ('dickhead', true), ('cock', false), ('pussy', false), ('asshole', true),
  ('ass', true), ('slut', true), ('whore', true), ('wank', true), ('twat', true), ('prick', false),
  ('nigger', true), ('nigga', true), ('faggot', true), ('fag', false), ('retard', true), ('spastic', true),
  ('kike', true), ('chink', true), ('spic', false), ('paki', true), ('tranny', true), ('dyke', true),
  ('rape', true), ('rapist', true), ('porn', true), ('nudes', false), ('kill yourself', false), ('kys', false),
  -- Egyptian / Arabic, Arabic script
  ('كس', false), ('كسم', false), ('كس امك', false), ('كسمك', false), ('شرموطة', false), ('شرموط', false),
  ('منيوك', false), ('متناك', false), ('خول', false), ('عرص', false), ('معرص', false), ('زب', false),
  ('زبي', false), ('قحبة', false), ('طيز', false), ('نيك', false), ('منايك', false), ('ابن الكلب', false),
  ('يلعن', false), ('وسخة', false),
  -- Egyptian / Arabic, Latin letters
  ('kos', false), ('kosomak', false), ('kos omak', false), ('sharmota', false), ('sharmouta', false),
  ('sharmoot', false), ('metnak', false), ('mitnak', false), ('manyak', false), ('manyouk', false),
  ('3ars', false), ('m3ars', false), ('khawal', false), ('5awal', false), ('zeby', false), ('zebi', false),
  ('ibn el kalb', false), ('yel3an', false)
on conflict (word) do nothing;

-- One regex fragment for a word: letter swaps, stretched letters, spaces/dots/dashes inside phrases
-- (never quotes or commas, so masking text inside JSON keeps it valid).
create or replace function private.word_pattern(w text, suffix boolean) returns text
language sql immutable set search_path = '' as $$
  select string_agg(
           case c
             when 'a' then '[a4@]+' when 'e' then '[e3]+' when 'i' then '[i1!]+' when 'o' then '[o0]+'
             when 's' then '[s5$]+' when 't' then '[t7]+' when 'u' then '[uv*]+' when ' ' then '[[:space:]_.*-]*'
             else regexp_replace(c, '([.^$*+?()\[\]{}|\\])', '\\\1', 'g') || '+'
           end, '' order by n)
         || case when suffix then '(s|es|ing|in|ed|er|ers)?' else '' end
  from regexp_split_to_table(lower(w), '') with ordinality as t(c, n)
$$;

create or replace function private.blocked_regex() returns text
language sql stable set search_path = '' as $$
  select '(?<![[:alnum:]])(' || string_agg(private.word_pattern(word, allow_suffix), '|') || ')(?![[:alnum:]])'
  from private.blocked_words
$$;

create or replace function private.has_blocked(t text) returns boolean
language sql stable set search_path = '' as $$
  select coalesce(t ~* private.blocked_regex(), false)
$$;

create or replace function private.mask_blocked(t text) returns text
language sql stable set search_path = '' as $$
  select case when t is null then null else regexp_replace(t, private.blocked_regex(), '•••', 'gi') end
$$;

-- The trigger functions run as the owner, so signed-in users never need access to the private word list.

-- Messages: refuse.
create or replace function private.filter_message() returns trigger
language plpgsql security definer set search_path = '' as $$
begin
  if private.has_blocked(new.body) then
    raise exception 'Please keep it friendly: that message has a word Runset doesn''t allow.' using errcode = 'P0001';
  end if;
  return new;
end $$;
drop trigger if exists filter_message on public.messages;
create trigger filter_message before insert or update of body on public.messages
  for each row execute function private.filter_message();

-- Group names: refuse.
create or replace function private.filter_team() returns trigger
language plpgsql security definer set search_path = '' as $$
begin
  if private.has_blocked(new.name) then
    raise exception 'Please keep it friendly: choose a different group name.' using errcode = 'P0001';
  end if;
  return new;
end $$;
drop trigger if exists filter_team on public.teams;
create trigger filter_team before insert or update of name on public.teams
  for each row execute function private.filter_team();

-- Names and pet names: replace.
create or replace function private.filter_profile() returns trigger
language plpgsql security definer set search_path = '' as $$
begin
  if private.has_blocked(new.name) then new.name := 'Runset user'; end if;
  if new.pet is not null and private.has_blocked(new.pet->>'name') then
    new.pet := jsonb_set(new.pet, '{name}', '"Pup"');
  end if;
  return new;
end $$;
drop trigger if exists filter_profile on public.profiles;
create trigger filter_profile before insert or update of name, pet on public.profiles
  for each row execute function private.filter_profile();

-- Feed posts: mask.
create or replace function private.filter_event() returns trigger
language plpgsql security definer set search_path = '' as $$
begin
  if private.has_blocked(new.text) then new.text := private.mask_blocked(new.text); end if;
  return new;
end $$;
drop trigger if exists filter_event on public.events;
create trigger filter_event before insert or update of text on public.events
  for each row execute function private.filter_event();

-- Shared workouts: mask the name and the session sent with it.
create or replace function private.filter_request() returns trigger
language plpgsql security definer set search_path = '' as $$
begin
  if private.has_blocked(new.session_name) then new.session_name := private.mask_blocked(new.session_name); end if;
  if new.payload is not null and private.has_blocked(new.payload::text) then
    new.payload := private.mask_blocked(new.payload::text)::jsonb;
  end if;
  return new;
end $$;
drop trigger if exists filter_request on public.workout_requests;
create trigger filter_request before insert or update of session_name, payload on public.workout_requests
  for each row execute function private.filter_request();

revoke all on function private.word_pattern(text, boolean), private.blocked_regex(), private.has_blocked(text),
  private.mask_blocked(text) from public, anon, authenticated;
