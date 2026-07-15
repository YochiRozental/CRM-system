# ARION — Architecture (MVP Infrastructure Phase)

## Layering (backend)

```
API (FastAPI routes)
  → depends only on Service layer + Pydantic schemas
Services (app/services, app/permissions/service.py, app/audit/service.py)
  → business logic, orchestrates Repositories, never touches SQLAlemy
    Session directly except via Repository
Repositories (app/repositories)
  → the ONLY layer that runs SQLAlchemy queries against the DB
Models (app/models)
  → SQLAlchemy 2 declarative models, one file per bounded concept
```

`app/api/routes/*.py` never imports a Repository directly — only Services.
`app/permissions/dependencies.py` provides `get_current_user` and
`require_permission(resource, action)` as FastAPI dependencies, so any
future endpoint can declare its required permission declaratively:

```python
@router.post("/leads", dependencies=[Depends(require_permission("leads", "create"))])
def create_lead(...): ...
```

## Data model

See `DEVELOPMENT_PLAN.md` history / prior chat analysis for the full
entity-relationship rationale. Summary of the final, implemented shape:

- **`parties`** — neutral business identity (person or organization).
  Never carries a "customer" status directly.
- **`persons`** / **`organizations`** — 1:1 extensions of `parties`,
  mutually exclusive and type-checked via PL/pgSQL triggers
  (`arion_check_person_party_type`, `arion_check_organization_party_type`),
  not just application code — this is enforced at the database level so it
  holds regardless of which code path writes to these tables.
- **`party_roles`** — time-boxed roles a party plays (`prospect`,
  `customer`, `supplier`, `consultant`, `contractor`,
  `authority_contact`), via `status` + `valid_from`/`valid_to`. A partial
  unique index guarantees only one *active* (`valid_to IS NULL`) role of a
  given type per party.
- **`customer_profiles`** — customer-management-only fields (payment
  terms, account manager), 1:1 with `parties`, never duplicating identity
  fields.
- **`party_relationships`** — concrete relationship between two parties
  (e.g. "signatory of", "family member of").
- **`leads`** — a sales opportunity linked to exactly one `party_id`.
  Converting a lead to a customer is implemented as adding a `party_roles`
  row (`role_type='customer'`) — the `leads` row and all its
  `timeline_events`/`tasks` are untouched and remain linked.
- **`properties`** / **`party_property_links`** — real-estate assets and
  their (possibly multiple, possibly time-boxed) relationships to parties.
- **`timeline_events`** / **`tasks`** — can be linked to any combination of
  `party_id` / `lead_id` / `property_id` (and, from MOD-003 onward,
  `project_id`) *simultaneously*. Two CHECK constraints enforce: (1) at
  least one context FK is populated, and (2) `primary_context_type`
  (display/navigation hint only) points at a context whose FK is actually
  set.
- **`audit_events`** — deliberately has **no hard FK** on `actor_ref`,
  since actors include human users, AI agents, system automations,
  integrations, and scheduled jobs — none of which share one physical
  table today. `actor_type` + `actor_ref` + `actor_display_name` identify
  the actor; `changes_before`/`changes_after`/`extra_data` are JSONB.
- **`roles` / `permissions` / `role_permissions` / `users`** — resource +
  action (e.g. `leads.read`) permission model. No field/row-level
  permissions yet, but `user_has_permission(db, user, resource, action)`
  has a stable signature that later checks (department, project,
  financial-data restriction, AI-agent scoping) can extend without
  changing call sites.

All business tables use `archived_at` for soft-delete and
`ON DELETE RESTRICT` on foreign keys — physical deletion is blocked at the
DB level whenever dependents exist; blocking an archive attempt at the
Service layer is expected to also write an `audit_events` row
(`action=archive_blocked`) once the archive service methods are built in a
later module.

## Frontend UI library choice

**Chosen: MUI (Material UI) v6 + `stylis-plugin-rtl` + `@emotion/cache`.**

Rationale:
- First-class, actively maintained RTL support via a documented recipe
  (custom Emotion cache running the RTL Stylis plugin, `direction: "rtl"`
  in the theme, `heIL` locale import) — this is the same mechanism used by
  large production Hebrew/Arabic apps, not a community workaround.
- Broad component coverage (forms, data grids, dialogs, navigation) needed
  for the CRM/back-office screens coming in the next modules.
- TypeScript-first, good tree-shaking, works cleanly with Vite.

Alternatives considered: Chakra UI (good RTL primitives but weaker
data-table story out of the box), Mantine (good DX, RTL is more manual).
MUI's dedicated RTL documentation and its `DataGrid` add-on (useful once
Leads/Customers list views are built) tipped the decision.

## Infrastructure

- **Docker Compose**: `db` (Postgres 16) → `backend` (runs
  `alembic upgrade head` + seed on container start) → `frontend` (built
  static bundle served via `serve`).
- **Local dev without Docker** is fully supported (see README) and is the
  path actually exercised in this phase: PostgreSQL 16 installed locally,
  migrations and the full pytest suite run directly against it.
- **Render deployment**: the Dockerfiles are Render-compatible
  (single-process web services); a `render.yaml` can be added once actual
  deployment is scheduled — not part of this phase.

## Enums

All business enums live in `app/utils/enums.py` — a single source of
truth, per the mandated coding principle. New statuses/types are added
there, never redefined next to a model.

## Normalization

- Phone numbers: normalized to E.164 via the `phonenumbers` library,
  default region `IL` (`app/utils/normalization.py`). Raw and normalized
  values are both stored on `parties`.
- Email: lowercase + trim.
- Normalization happens in the Service layer before any write or
  duplicate-check — never relied upon at the DB level alone (Postgres has
  no notion of "this is a phone number").
