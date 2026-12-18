create table if not exists public.profiles (
    id uuid primary key references auth.users (id) on delete cascade,
    display_name text,
    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now()
);

create table if not exists public.prospects (
    id uuid primary key default gen_random_uuid(),
    user_id uuid not null references auth.users (id) on delete cascade,
    name text not null,
    email text,
    job_title text,
    company text,
    industry text,
    profile_text text,
    source_url text,
    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now()
);

create table if not exists public.campaigns (
    id uuid primary key default gen_random_uuid(),
    user_id uuid not null references auth.users (id) on delete cascade,
    name text not null,
    goal text not null,
    tone text not null default 'Professional',
    sender_context text not null default '',
    status text not null default 'draft'
        check (status in ('draft', 'active', 'archived')),
    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now()
);

create table if not exists public.campaign_prospects (
    campaign_id uuid not null references public.campaigns (id) on delete cascade,
    prospect_id uuid not null references public.prospects (id) on delete cascade,
    status text not null default 'pending',
    created_at timestamptz not null default now(),
    primary key (campaign_id, prospect_id)
);

create table if not exists public.generated_emails (
    id uuid primary key default gen_random_uuid(),
    user_id uuid not null references auth.users (id) on delete cascade,
    prospect_id uuid references public.prospects (id) on delete set null,
    campaign_id uuid references public.campaigns (id) on delete set null,
    parent_id uuid references public.generated_emails (id) on delete set null,
    provider text not null,
    model text not null,
    subject text not null,
    body text not null,
    follow_up text not null default '',
    personalisation_points jsonb not null default '[]'::jsonb,
    assumptions jsonb not null default '[]'::jsonb,
    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now()
);

create table if not exists public.email_scores (
    id uuid primary key default gen_random_uuid(),
    user_id uuid not null references auth.users (id) on delete cascade,
    generated_email_id uuid not null references public.generated_emails (id) on delete cascade,
    rubric jsonb not null,
    total_score integer not null check (total_score between 0 and 100),
    suggestions jsonb not null default '[]'::jsonb,
    created_at timestamptz not null default now()
);

create table if not exists public.batch_jobs (
    id uuid primary key default gen_random_uuid(),
    user_id uuid not null references auth.users (id) on delete cascade,
    status text not null default 'pending',
    total_rows integer not null default 0,
    succeeded integer not null default 0,
    failed integer not null default 0,
    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now()
);

create table if not exists public.batch_job_items (
    id uuid primary key default gen_random_uuid(),
    batch_job_id uuid not null references public.batch_jobs (id) on delete cascade,
    row_number integer not null,
    status text not null,
    prospect_id uuid references public.prospects (id) on delete set null,
    generated_email_id uuid references public.generated_emails (id) on delete set null,
    error_code text,
    created_at timestamptz not null default now(),
    unique (batch_job_id, row_number)
);

create table if not exists public.brand_settings (
    user_id uuid primary key references auth.users (id) on delete cascade,
    company_name text not null default '',
    product_description text not null default '',
    target_audience text not null default '',
    brand_voice text not null default '',
    avoided_terms jsonb not null default '[]'::jsonb,
    updated_at timestamptz not null default now()
);

create index if not exists prospects_user_created_idx
    on public.prospects (user_id, created_at desc);
create index if not exists prospects_user_company_idx
    on public.prospects (user_id, company);
create index if not exists campaigns_user_created_idx
    on public.campaigns (user_id, created_at desc);
create index if not exists generated_emails_user_created_idx
    on public.generated_emails (user_id, created_at desc);
create index if not exists generated_emails_campaign_idx
    on public.generated_emails (campaign_id);
create index if not exists email_scores_user_created_idx
    on public.email_scores (user_id, created_at desc);
create index if not exists batch_jobs_user_created_idx
    on public.batch_jobs (user_id, created_at desc);
create index if not exists batch_items_job_status_idx
    on public.batch_job_items (batch_job_id, status);

alter table public.profiles enable row level security;
alter table public.prospects enable row level security;
alter table public.campaigns enable row level security;
alter table public.campaign_prospects enable row level security;
alter table public.generated_emails enable row level security;
alter table public.email_scores enable row level security;
alter table public.batch_jobs enable row level security;
alter table public.batch_job_items enable row level security;
alter table public.brand_settings enable row level security;

create policy "profiles_owner_all" on public.profiles
    for all using (id = auth.uid()) with check (id = auth.uid());
create policy "prospects_owner_all" on public.prospects
    for all using (user_id = auth.uid()) with check (user_id = auth.uid());
create policy "campaigns_owner_all" on public.campaigns
    for all using (user_id = auth.uid()) with check (user_id = auth.uid());
create policy "campaign_prospects_owner_all" on public.campaign_prospects
    for all
    using (
        exists (
            select 1 from public.campaigns c
            where c.id = campaign_id and c.user_id = auth.uid()
        )
        and exists (
            select 1 from public.prospects p
            where p.id = prospect_id and p.user_id = auth.uid()
        )
    )
    with check (
        exists (
            select 1 from public.campaigns c
            where c.id = campaign_id and c.user_id = auth.uid()
        )
        and exists (
            select 1 from public.prospects p
            where p.id = prospect_id and p.user_id = auth.uid()
        )
    );
create policy "generated_emails_owner_all" on public.generated_emails
    for all using (user_id = auth.uid()) with check (user_id = auth.uid());
create policy "email_scores_owner_all" on public.email_scores
    for all using (user_id = auth.uid()) with check (user_id = auth.uid());
create policy "batch_jobs_owner_all" on public.batch_jobs
    for all using (user_id = auth.uid()) with check (user_id = auth.uid());
create policy "batch_items_owner_all" on public.batch_job_items
    for all
    using (
        exists (
            select 1 from public.batch_jobs b
            where b.id = batch_job_id and b.user_id = auth.uid()
        )
    )
    with check (
        exists (
            select 1 from public.batch_jobs b
            where b.id = batch_job_id and b.user_id = auth.uid()
        )
    );
create policy "brand_settings_owner_all" on public.brand_settings
    for all using (user_id = auth.uid()) with check (user_id = auth.uid());
