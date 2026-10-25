# Security and private-file handling

Security policy is enforced by backend authorization and validation, not by hidden frontend controls. Academic actors are Student, Donor and Administrator; elevated operations require the internal `is_super_admin` permission.

## Public and private information

Public campaign output uses a separate consented story and selected display-name format. Private application explanations, disability/medical evidence, contact information, banking details, verification references, payment evidence, storage identifiers and private administrator notes must not leak through public projections or ordinary student/donor views.

Approval does not imply publication consent. A student requesting an institutional verification alternative has not been verified. Positive verification and privileged authorizations require recorded checks. Preserve unknown historical verification/fulfillment values; do not invent evidence, consent, delivery or settlement.

## Authentication and access

The API uses password hashing, JWT access tokens, refresh-token records and backend role/ownership checks. Administrator onboarding is invitation-controlled; privileged account, receiving-account, payout and delivery actions remain restricted. Environment errors must not print database URLs or secrets. Production requires an explicit signing secret and frontend origin.

Production CORS is configured from `FRONTEND_URL`. The browser's `VITE_*` settings are public build inputs; none may contain database credentials, signing secrets or provider API secrets. Local frontend/backend addresses are supplied by the local launchers, separately from production.

## File storage

- Production uses authenticated Cloudinary storage. Development may use protected local storage; production rejects the local provider.
- Uploads are validated for allowed type, signature and size. Opaque identifiers and path validation prevent callers selecting arbitrary local files.
- Download authorization is checked for the relevant record. Short-lived local tickets are scoped to private-file access; possessing an unrelated account does not grant ownership.
- Private storage must remain outside frontend/public files. There is no public static mount for historical `backend/uploads` evidence.
- Failed provider/storage operations must remain visible and retryable. Provider mismatch fails closed; do not silently substitute a public URL or a different storage environment.
- Preserve evidence bytes with the corresponding database and storage metadata. A SQL dump alone is not a file backup.

The old tracked `sample_*` uploads and two UUID-named mocks are plain placeholder text, not genuine evidence. The retired legacy seeder stored references to four sample names; it is not a supported installation/production tool. Excluding those mocks from Git must not delete local files or rewrite historical database records. Existing legacy file URLs still require record-level privacy review before any storage migration.

## Finance and enquiries

CampusAid records externally performed payments; it neither transfers funds nor independently validates bank settlement or provider ownership. New direct-to-student payments are prohibited. Verified-only funding, pending reservations, unique references, purpose checks and private receipt requirements are server controls; enquiries cannot change financial totals or bypass those permissions. Student-visible delivery notes must not contain confidential financial information.

## Repository hygiene and maintenance

Keep `.local-defense/`, private `.env` files, local uploads, backups, credentials and browser state out of Git. Preserve them locally. Review staged files; ignore rules do not remove previously tracked content or protect against forced adds. Use `.local-defense/` for private artifacts rather than scattering SQL dumps or credential JSON among source files. Do not blanket-ignore all SQL/JSON: schema fixtures and sanitized audit evidence are required source material.

The stronger ignore rules protect environment variants, `.pgpass`, private-key formats and common backup/archive formats. An arbitrary uncompressed SQL backup or credential JSON elsewhere still requires deliberate exclusion. Test evidence retained in [the archive](archive/2026-10/README.md) is sanitized historical output, distinct from private session-state files.

Never run retired seeders or the historical `scripts/write_admin_checklist.py` generator during setup: the latter embeds an older page and would overwrite newer work. Do not rewrite Git history to hide development provenance. Follow [deployment](deployment.md) and [testing](testing-and-maintenance.md) for controlled changes.
