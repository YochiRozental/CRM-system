# ARION — Open Questions (non-blocking)

These do not block the current infrastructure phase; flagging for a future
decision before the relevant module is built.

1. **`customer_profiles` scope** — is it tied to `party_id` (one profile
   for life) or should a returning customer after a dormant period get a
   fresh profile? Currently implemented as 1:1 with `party_id` (permanent).

2. **`primary_context_type` drift** — it's enforced to match a populated
   FK at write time via CHECK constraint, but if the row it points at is
   later archived, the field itself isn't automatically updated. Currently
   left to the Service layer's discretion (per the decision that this
   field is for display/navigation only, not authoritative business
   logic).

3. **`party_roles` vs `party_relationships` boundary** — e.g. "supplier to
   organization X" specifically — is this a `party_role` (role_type=
   `supplier`) plus a separate `party_relationship` linking to the
   specific organization, or should role_type ever encode the
   counterparty? Current implementation: `party_roles` is deliberately
   counterparty-less (a role the party holds in general); any
   organization-specific angle goes through `party_relationships`. To be
   confirmed once MOD-002 UI work starts.

4. **Phone normalization default region** — hardcoded to `IL` in
   `app/utils/normalization.py`. Fine while the office's clientele is
   overwhelmingly Israeli; will need a per-party or per-office override if
   international clients become common.

5. **`audit_events.actor_ref` format convention** — currently ad hoc
   strings (e.g. `"kobi-agent-v1"`, `"automation:lead-followup-timer"`).
   No FK by design (per the approved decision), but a light naming
   convention (`{actor_type}:{identifier}`) may be worth standardizing
   before more automations/integrations start writing events.

6. **`bcrypt` vs `passlib`** — `passlib[bcrypt]` 1.7.4 is incompatible with
   `bcrypt` 5.x (`AttributeError: module 'bcrypt' has no attribute
   '__about__'`, plus its own 72-byte truncation crash). Resolved by
   calling `bcrypt` directly in `app/core/security.py` instead of going
   through `passlib`. Documented here in case a future contributor
   wonders why `passlib` isn't used despite being a common choice.

7. **`docker-compose.yml` has not been executed in this environment** —
   Docker itself isn't available in the sandbox this was built in (no
   Docker Hub network access). The Dockerfiles and compose file are
   written to the same specification as the locally-verified setup
   (same Alembic migrations, same seed script, same entrypoint commands),
   but should be smoke-tested on a machine with Docker before being
   relied upon for onboarding a new developer.
