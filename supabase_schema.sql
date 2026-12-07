-- CivicPulse Mysuru: Supabase database setup
-- Run this entire script in Supabase Dashboard > SQL Editor.
-- Create administrator users manually in Authentication > Users.
-- Disable public sign-ups in Authentication settings.

create extension if not exists pgcrypto;

create table if not exists public.complaints (
    id uuid primary key default gen_random_uuid(),
    complaint_ref text not null unique
        default ('CPM-' || upper(substr(replace(gen_random_uuid()::text, '-', ''), 1, 10))),
    citizen_name text not null,
    phone text,
    email text,
    category text not null check (category in (
        'Roads & potholes',
        'Garbage & waste collection',
        'Water supply',
        'Drainage & sewage',
        'Streetlights',
        'Public sanitation',
        'Noise disturbance',
        'Parks & public spaces',
        'Other'
    )),
    locality text not null,
    landmark text,
    description text not null,
    latitude double precision,
    longitude double precision,
    status text not null default 'Submitted'
        check (status in ('Submitted', 'Under Review', 'In Progress', 'Resolved', 'Rejected')),
    department text,
    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now(),
    constraint valid_latitude check (latitude is null or (latitude >= -90 and latitude <= 90)),
    constraint valid_longitude check (longitude is null or (longitude >= -180 and longitude <= 180))
);

alter table public.complaints enable row level security;

-- Remove old policies if the setup script is run again.
drop policy if exists "Anyone can submit a complaint" on public.complaints;
drop policy if exists "Authenticated admins can read complaints" on public.complaints;
drop policy if exists "Authenticated admins can update complaints" on public.complaints;

-- Citizens can submit new complaints but cannot read the table.
create policy "Anyone can submit a complaint"
on public.complaints
for insert
to anon
with check (status = 'Submitted');

-- Admin accounts must be created manually by the project owner.
-- Disable public sign-ups so ordinary visitors cannot create admin accounts.
create policy "Authenticated admins can read complaints"
on public.complaints
for select
to authenticated
using (true);

create policy "Authenticated admins can update complaints"
on public.complaints
for update
to authenticated
using (true)
with check (true);

grant insert on public.complaints to anon;
grant select, update on public.complaints to authenticated;

create index if not exists complaints_created_at_idx on public.complaints (created_at desc);
create index if not exists complaints_locality_idx on public.complaints (locality);
create index if not exists complaints_category_idx on public.complaints (category);
create index if not exists complaints_status_idx on public.complaints (status);

-- Safe public complaint tracker by exact reference ID (excludes PII: name, phone, email).
create or replace function public.track_complaint(p_ref text)
returns table (
    complaint_ref text,
    category text,
    locality text,
    landmark text,
    status text,
    department text,
    created_at timestamptz,
    updated_at timestamptz
)
language sql
security definer
set search_path = public
as $$
    select
        c.complaint_ref,
        c.category,
        c.locality,
        c.landmark,
        c.status,
        c.department,
        c.created_at,
        c.updated_at
    from public.complaints c
    where upper(trim(c.complaint_ref)) = upper(trim(p_ref))
    limit 1;
$$;

grant execute on function public.track_complaint(text) to anon, authenticated;
