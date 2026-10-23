"""Frozen lifecycle reconciliation rules shared by the corrective revisions.

Valid modern values always win, even when the compatibility mirror disagrees.
Unknown states are a review blocker, not permission to overwrite stored data.
"""
import sqlalchemy as sa


def backfill_lifecycle_states(bind):
    requests = sa.table(
        "fundraising_requests",
        sa.column("status", sa.String()),
        sa.column("application_status", sa.String()),
        sa.column("campaign_status", sa.String()),
    )
    application_map = {
        "pending": "submitted", "approved": "approved",
        "rejected": "rejected", "completed": "approved",
    }
    campaign_map = {
        "pending": "unpublished", "approved": "active",
        "rejected": "unpublished", "completed": "funded",
    }
    specifications = (
        (requests.c.application_status,
         ("submitted", "under_review", "changes_requested", "approved", "rejected", "withdrawn"),
         application_map),
        (requests.c.campaign_status,
         ("unpublished", "active", "paused", "funded", "closed", "cancelled"),
         campaign_map),
    )
    updates = []
    for column, valid, mapping in specifications:
        missing = sa.or_(column.is_(None), sa.func.trim(column) == "")
        legacy = column.in_(tuple(value for value in mapping if value not in valid))
        needs_mapping = sa.or_(missing, legacy)
        unknown = sa.and_(column.is_not(None), ~column.in_(valid), ~needs_mapping)
        if bind.execute(sa.select(sa.func.count()).select_from(requests).where(unknown)).scalar():
            raise RuntimeError(f"Unrecognized {column.name}; explicit lifecycle review required")
        source = sa.case((missing, requests.c.status), else_=column)
        mapped = sa.case(mapping, value=source, else_=None)
        unmapped = sa.and_(needs_mapping, mapped.is_(None))
        if bind.execute(sa.select(sa.func.count()).select_from(requests).where(unmapped)).scalar():
            raise RuntimeError(f"Cannot infer missing {column.name} from legacy status; review required")
        updates.append(requests.update().where(needs_mapping).values({column.name: mapped}))
    # Validate both dimensions before changing either of them.
    for update in updates:
        bind.execute(update)
