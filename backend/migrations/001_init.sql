create type application_status as enum (
  'wishlist', 'applied', 'assessment', 'interview', 'offer', 'rejected', 'withdrawn'
);

create table resumes (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  title text not null check (char_length(title) between 1 and 120),
  extracted_text text,
  created_at timestamptz not null default now()
);
create index idx_resumes_user_created on resumes (user_id, created_at desc);

alter table resumes enable row level security;
create policy "own resumes" on resumes
  for all using (user_id = auth.uid()) with check (user_id = auth.uid());

create table applications (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  company text not null check (char_length(company) between 1 and 120),
  role text not null check (char_length(role) between 1 and 120),
  job_url text,
  location text,
  status application_status not null default 'applied',
  applied_on date,
  follow_up_on date,
  resume_id uuid references resumes(id) on delete set null,
  job_description text check (char_length(job_description) <= 15000),
  notes text check (char_length(notes) <= 5000),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create index idx_applications_user_status on applications (user_id, status);
create index idx_applications_user_follow_up on applications (user_id, follow_up_on);
create index idx_applications_user_created on applications (user_id, created_at desc);

alter table applications enable row level security;
create policy "own applications" on applications
  for all using (user_id = auth.uid()) with check (user_id = auth.uid());