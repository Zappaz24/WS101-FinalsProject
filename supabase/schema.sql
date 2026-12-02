-- ============================================================
-- WS101 - Library Management System
-- Supabase / PostgreSQL schema (4 tables + seed data)
-- Run this in the Supabase SQL Editor (Dashboard -> SQL Editor)
-- ============================================================

create extension if not exists pgcrypto;

-- Drop in dependency order so the script is safe to re-run.
drop table if exists loans cascade;
drop table if exists books cascade;
drop table if exists members cascade;
drop table if exists authors cascade;

-- ------------------------------------------------------------
-- 1. authors
-- ------------------------------------------------------------
create table authors (
  id          uuid        primary key default gen_random_uuid(),
  name        text        not null,
  nationality text,
  birth_year  integer     check (birth_year between 1000 and 2100),
  created_at  timestamptz not null default now()
);

comment on table authors is 'Writers of the books in the library.';

-- ------------------------------------------------------------
-- 2. books  (many-to-one -> authors)
-- ------------------------------------------------------------
create table books (
  id              uuid        primary key default gen_random_uuid(),
  title           text        not null,
  author_id       uuid        not null references authors(id) on delete cascade,
  isbn            text        unique,
  published_year  integer     check (published_year between 1000 and 2100),
  genre           text,
  copies_available integer    not null default 0 check (copies_available >= 0),
  created_at      timestamptz not null default now()
);

comment on table books is 'Catalogue items; each book has one author.';

-- ------------------------------------------------------------
-- 3. members
-- ------------------------------------------------------------
create table members (
  id         uuid        primary key default gen_random_uuid(),
  full_name  text        not null,
  email      text        not null unique,
  phone      text,
  joined_on  date        not null default current_date,
  created_at timestamptz not null default now()
);

comment on table members is 'Library members who can borrow books.';

-- ------------------------------------------------------------
-- 4. loans  (many-to-one -> books, many-to-one -> members)
-- ------------------------------------------------------------
create table loans (
  id          uuid        primary key default gen_random_uuid(),
  book_id     uuid        not null references books(id) on delete cascade,
  member_id   uuid        not null references members(id) on delete cascade,
  borrowed_on date        not null default current_date,
  due_on      date        not null,
  returned_on date,
  status      text        not null default 'borrowed'
                check (status in ('borrowed', 'returned', 'overdue')),
  created_at  timestamptz not null default now(),
  constraint due_after_borrowed check (due_on >= borrowed_on)
);

comment on table loans is 'Borrowing records connecting books and members.';

-- Helpful indexes for the foreign keys used by the demo.
create index if not exists books_author_id_idx  on books(author_id);
create index if not exists loans_book_id_idx    on loans(book_id);
create index if not exists loans_member_id_idx  on loans(member_id);

-- ------------------------------------------------------------
-- Seed data (fixed UUIDs make the demo easy to follow)
-- ------------------------------------------------------------
insert into authors (id, name, nationality, birth_year) values
  ('00000000-0000-4000-8000-000000000001', 'George Orwell',    'British',  1903),
  ('00000000-0000-4000-8000-000000000002', 'Isaac Asimov',     'American', 1920),
  ('00000000-0000-4000-8000-000000000003', 'Toni Morrison',    'American', 1931),
  ('00000000-0000-4000-8000-000000000004', 'Machado de Assis', 'Brazilian', 1839);

insert into books (id, title, author_id, isbn, published_year, genre, copies_available) values
  ('00000000-0000-4000-8000-000000000011', '1984',                  '00000000-0000-4000-8000-000000000001', '978-0452284234', 1949, 'Dystopia',      5),
  ('00000000-0000-4000-8000-000000000012', 'Animal Farm',           '00000000-0000-4000-8000-000000000001', '978-0451526342', 1945, 'Satire',        3),
  ('00000000-0000-4000-8000-000000000013', 'Foundation',            '00000000-0000-4000-8000-000000000002', '978-0553293357', 1951, 'Science Fiction',4),
  ('00000000-0000-4000-8000-000000000014', 'I, Robot',              '00000000-0000-4000-8000-000000000002', '978-0553803703', 1950, 'Science Fiction',2),
  ('00000000-0000-4000-8000-000000000015', 'Beloved',               '00000000-0000-4000-8000-000000000003', '978-0553283686', 1987, 'Literary',      1),
  ('00000000-0000-4000-8000-000000000016', 'The Bluest Eye',        '00000000-0000-4000-8000-000000000003', '978-0452283178', 1970, 'Literary',      4),
  ('00000000-0000-4000-8000-000000000017', 'Dom Casmurro',          '00000000-0000-4000-8000-000000000004', '978-8535902778', 1899, 'Classic',       6),
  ('00000000-0000-4000-8000-000000000018', 'The Alienist',          '00000000-0000-4000-8000-000000000004', '978-8535910431', 1884, 'Classic',       2);

insert into members (id, full_name, email, phone, joined_on) values
  ('00000000-0000-4000-8000-000000000101', 'Ana Silva',    'ana.silva@example.com',    '+55 11 90000-1001', '2025-01-15'),
  ('00000000-0000-4000-8000-000000000102', 'Bruno Costa',  'bruno.costa@example.com',  '+55 11 90000-1002', '2025-02-03'),
  ('00000000-0000-4000-8000-000000000103', 'Carla Dias',   'carla.dias@example.com',   '+55 11 90000-1003', '2025-03-20'),
  ('00000000-0000-4000-8000-000000000104', 'Diego Alves',  'diego.alves@example.com',  '+55 11 90000-1004', '2025-04-11');

insert into loans (id, book_id, member_id, borrowed_on, due_on, returned_on, status) values
  ('00000000-0000-4000-8000-000000000201', '00000000-0000-4000-8000-000000000011', '00000000-0000-4000-8000-000000000101', '2026-11-01', '2026-11-15', '2026-11-12', 'returned'),
  ('00000000-0000-4000-8000-000000000202', '00000000-0000-4000-8000-000000000013', '00000000-0000-4000-8000-000000000102', '2026-11-20', '2026-12-04', null,         'borrowed'),
  ('00000000-0000-4000-8000-000000000203', '00000000-0000-4000-8000-000000000015', '00000000-0000-4000-8000-000000000103', '2026-10-05', '2026-10-19', '2026-10-18', 'returned'),
  ('00000000-0000-4000-8000-000000000204', '00000000-0000-4000-8000-000000000017', '00000000-0000-4000-8000-000000000104', '2026-11-25', '2026-12-09', null,         'borrowed'),
  ('00000000-0000-4000-8000-000000000205', '00000000-0000-4000-8000-000000000012', '00000000-0000-4000-8000-000000000101', '2026-10-10', '2026-10-24', null,         'overdue');

-- Verify the seed
select 'authors' as table_name, count(*) from authors
union all select 'books',   count(*) from books
union all select 'members', count(*) from members
union all select 'loans',   count(*) from loans;
