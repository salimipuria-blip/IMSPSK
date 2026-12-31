"""Run the Viking SQL against a real PostgreSQL server, not a description of one.

The Supabase project itself is only reachable with owner credentials, so this suite stages the real
thing locally: a throwaway PostgreSQL instance (the PyPI ``pgserver`` wheel bundles the server
binaries) plus the handful of Supabase objects the schema references (``auth.jwt()``,
``storage.foldername()`` and the two storage tables). Every statement below therefore executes in a
real planner, a real trigger and a real row-level-security policy - which is the only way to know
that the five-member cap and the RLS boundaries behave as written.

Run it with the audit venv::

    python3 -m venv .venv && . .venv/bin/activate && pip install pgserver
    python3 -m unittest discover -s tests -p "test_sql_staging.py" -v

Without ``pgserver`` the suite skips loudly instead of pretending to pass; CI installs no such
package, so the skip is what CI records.
"""
import pathlib
import tempfile
import unittest

try:  # pragma: no cover - the skip is the documented behaviour when the wheel is absent
    import pgserver
except ImportError:  # pragma: no cover
    pgserver = None

ROOT = pathlib.Path(__file__).resolve().parents[1]
SQL_DIR = ROOT / "sql"

# The parts of Supabase the schema leans on. `auth.jwt()` reads the same
# `request.jwt.claims` setting Supabase's own helper reads, so `set role authenticated` plus that
# setting reproduces how a signed-in request reaches these policies.
SUPABASE_STUBS = """
create role authenticated;
create role anon;
create schema auth;
create or replace function auth.jwt() returns jsonb language sql stable as $$
  select coalesce(nullif(current_setting('request.jwt.claims', true), '')::jsonb, '{}'::jsonb)
$$;
create schema storage;
create table storage.buckets (
  id text primary key, name text, public boolean,
  file_size_limit bigint, allowed_mime_types text[]
);
create table storage.objects (
  id uuid primary key default gen_random_uuid(), bucket_id text, name text
);
alter table storage.objects enable row level security;
create or replace function storage.foldername(name text) returns text[]
language sql immutable as $$ select (string_to_array(name, '/'))[1:array_length(string_to_array(name, '/'), 1) - 1] $$;
"""

# Supabase grants these to `authenticated` by default; RLS then narrows them per row.
GRANTS = """
grant usage on schema public to authenticated, anon;
grant select, insert, update, delete on all tables in schema public to authenticated;
grant select on all tables in schema public to anon;
grant select, insert, delete on storage.objects to authenticated;
grant usage on schema storage to authenticated;
"""

# The bundled server ships only plpgsql and vector, so `pgcrypto` cannot be created here. Its one
# use in the schema is `gen_random_uuid()`, which is core since PostgreSQL 13; the harness drops the
# `create extension` line and keeps every other byte of the real file.
def load_schema() -> str:
    text = (SQL_DIR / "viking_supabase_schema.sql").read_text(encoding="utf-8")
    assert "gen_random_uuid" in text and "digest(" not in text, "pgcrypto is used for more than gen_random_uuid"
    return "\n".join("-- pgcrypto omitted: not bundled" if line.startswith("create extension if not exists pgcrypto") else line
                     for line in text.splitlines())

FIVE = ("'a@x.com','admin'", "'b@x.com','member'", "'c@x.com','member'", "'d@x.com','member'", "'e@x.com','member'")


def psql_value(output: str) -> str:
    """The last output line of a `\\pset tuples_only` run (psql also echoes its own SET/pset lines)."""
    lines = [line.strip() for line in output.splitlines() if line.strip()]
    return lines[-1] if lines else ""


@unittest.skipIf(pgserver is None, "pgserver is not installed: no local PostgreSQL to run the Viking schema against")
class VikingSqlStagingTests(unittest.TestCase):
    def setUp(self):
        self.server = pgserver.get_server(tempfile.mkdtemp(), cleanup_mode="delete")
        self.sql(SUPABASE_STUBS)
        self.sql(load_schema())
        self.sql((SQL_DIR / "viking_limit_five_active_members.sql").read_text(encoding="utf-8"))
        self.sql(GRANTS)
        self.server.psql("insert into public.viking_team_members(email, role) values " +
                         ", ".join(f"({row})" for row in FIVE) + ";")

    def tearDown(self):
        self.server.cleanup()

    # ---------------------------------------------------------------- helpers
    def sql(self, text: str) -> str:
        return self.server.psql(text)

    def value(self, text: str) -> str:
        return psql_value(self.server.psql("\\pset tuples_only on\n\\pset format unaligned\n" + text))

    def outcome(self, statement: str, as_email: str | None = None) -> str:
        """Run a statement inside a DO block and report `sqlstate|message` instead of raising."""
        prefix = ""
        if as_email:
            prefix = f"set role authenticated;\nset request.jwt.claims = '{{\"email\":\"{as_email}\"}}';\n"
        return self.value(prefix + f"""
            create temp table outcome(ok boolean, sqlstate text, detail text);
            do $$ begin
              begin
                {statement}
                insert into outcome values (true, '00000', 'ok');
              exception when others then
                insert into outcome values (false, sqlstate, sqlerrm);
              end;
            end $$;
            select ok::text || '|' || sqlstate || '|' || coalesce(detail, '') from outcome;
        """)

    # ---------------------------------------------------------------- schema
    def test_the_schema_applies_and_turns_row_level_security_on(self):
        rows = self.value("""
            select string_agg(c.relname || '=' || c.relrowsecurity::text, ',' order by c.relname)
            from pg_class c join pg_namespace n on n.oid = c.relnamespace
            where n.nspname = 'public' and c.relkind = 'r'
        """)
        for table in ("viking_team_members", "viking_trip_media", "viking_workspace_records"):
            self.assertIn(f"{table}=true", rows)

    # ------------------------------------------------------- five-member cap
    def test_renaming_an_active_member_works_while_the_team_is_full(self):
        # Regression: before the fix the row being renamed counted itself as another member and
        # the UPDATE failed with 23514 whenever five people were active.
        result = self.outcome("update public.viking_team_members set email = 'a2@x.com' where email = 'a@x.com';")
        self.assertEqual(result, "true|00000|ok", result)
        self.assertEqual(self.value("select count(*) from public.viking_team_members where active"), "5")
        self.assertEqual(self.value("select email from public.viking_team_members where role = 'admin'"), "a2@x.com")

    def test_a_sixth_active_member_is_refused(self):
        result = self.outcome("insert into public.viking_team_members(email) values ('f@x.com');")
        self.assertTrue(result.startswith("false|23514|"), result)
        self.assertEqual(self.value("select count(*) from public.viking_team_members where active"), "5")

    def test_an_inactive_member_still_fits_but_cannot_be_switched_on_at_capacity(self):
        inserted = self.outcome("insert into public.viking_team_members(email, active) values ('f@x.com', false);")
        self.assertEqual(inserted, "true|00000|ok", inserted)
        reactivated = self.outcome("update public.viking_team_members set active = true where email = 'f@x.com';")
        self.assertTrue(reactivated.startswith("false|23514|"), reactivated)

    def test_deactivating_someone_frees_the_slot(self):
        self.sql("insert into public.viking_team_members(email, active) values ('f@x.com', false);")
        self.assertEqual(
            self.outcome("update public.viking_team_members set active = false where email = 'e@x.com';"),
            "true|00000|ok",
        )
        self.assertEqual(
            self.outcome("update public.viking_team_members set active = true where email = 'f@x.com';"),
            "true|00000|ok",
        )
        self.assertEqual(self.value("select count(*) from public.viking_team_members where active"), "5")

    # ---------------------------------------------------------------- RLS
    def _as(self, email: str, statement: str) -> str:
        claims = '{"email":"%s"}' % email
        return self.value(f"""
            set role authenticated;
            set request.jwt.claims = '{claims}';
            {statement}
        """)

    def test_rls_shows_records_only_to_an_active_member(self):
        self.sql("""
            insert into public.viking_workspace_records(kind, title) values ('trip', 'کویر مرنجاب');
            insert into public.viking_workspace_records(kind, title) values ('report', 'گزارش مهر');
        """)
        self.assertEqual(self._as("b@x.com", "select count(*) from public.viking_workspace_records"), "2")
        self.assertEqual(self._as("stranger@x.com", "select count(*) from public.viking_workspace_records"), "0")
        self.sql("update public.viking_team_members set active = false where email = 'b@x.com';")
        self.assertEqual(self._as("b@x.com", "select count(*) from public.viking_workspace_records"), "0")

    def test_rls_keeps_the_team_list_to_admins_for_writes(self):
        # A BEFORE trigger runs before the policy's WITH CHECK, so while the team is full the cap
        # refuses a member's insert first. Either way the row must not appear.
        first = self.outcome("insert into public.viking_team_members(email) values ('g@x.com');", as_email="b@x.com")
        self.assertTrue(first.startswith("false|"), first)
        self.assertEqual(self.value("select count(*) from public.viking_team_members where email = 'g@x.com'"), "0")
        # Free a slot so the cap cannot be what refuses the next attempt: now the policy decides.
        self.sql("update public.viking_team_members set active = false where email = 'e@x.com';")
        self.assertTrue(
            self.outcome("insert into public.viking_team_members(email) values ('g@x.com');", as_email="b@x.com").startswith("false|42501|")
        )
        self.assertEqual(
            self.outcome("insert into public.viking_team_members(email) values ('g@x.com');", as_email="a@x.com"),
            "true|00000|ok",
        )
        self.assertEqual(self.value("select count(*) from public.viking_team_members where email = 'g@x.com'"), "1")

    def test_storage_uploads_are_confined_to_the_trips_folder(self):
        allowed = self.outcome(
            "insert into storage.objects(bucket_id, name) values ('viking-private', 'trips/2026/photo.jpg');", as_email="b@x.com"
        )
        self.assertEqual(allowed, "true|00000|ok", allowed)
        denied = self.outcome(
            "insert into storage.objects(bucket_id, name) values ('viking-private', 'secrets/photo.jpg');", as_email="b@x.com"
        )
        self.assertTrue(denied.startswith("false|42501|"), denied)
        self.assertEqual(self.value("select count(*) from storage.objects"), "1")


if __name__ == "__main__":
    unittest.main()
