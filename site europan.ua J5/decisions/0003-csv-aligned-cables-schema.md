# 0003 — CSV-aligned four-table cable schema

Status: accepted
Date: 2026-11-27
Supersedes: 0002

## Context

The product owner manually reviewed the source CSV and approved the column-to-table allocation in `data/configurator/2026-11-23/структура.csv`. They chose `data/configurator/2026-11-23/cables_schema_v1.sql` as the new starting schema because its columns are easier to inspect and relocate later. The current `0.2.5` tables contain data and have a different layout.

## Decision

Use the supplied SQL schema as the source of truth for the four `com_cables` domain tables: categories, products, product_variants, and product_specifications. Preserve the approved 12/17/19 allocation of imported fields, field names, SQL comments, indexes, foreign keys, and textual source values. Specifications belong to variants. The old four tables will be backed up and replaced in the local development database; the scope of subsequent CSV data import is being clarified separately. Do not carry over the former TableNested or Product-level JSON requirements from ADR 0002.

## Consequences

- Existing `0.2.5` rows cannot be read or written by the new layout without conversion; a verified backup and recovery procedure precede replacement.
- Existing frontend queries and CLI importer require changes before they can use this schema.
- There is no stable variant key in the approved schema. An idempotent CSV re-import policy must be resolved without silently changing the approved fields.
- The CSV has no category identifier. Products may remain uncategorized (`category_id = NULL`) until a separate category source is supplied.
- Joomla's install SQL and update registry must both describe the new version; updating an installed component does not run its install SQL.

## Evidence

- Product owner approval in the 2026-11-27 schema discussion.
- `briefs/2026-11-26-cables-schema-v1-integration-analysis.md`.
