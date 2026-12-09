# site europan.ua J5 — current context

## Current state

- On 2026-12-08, the permanent v2 CLI replaced the verified local dev catalogue from the updated CSV: 41 categories, 238 Products, 238 Specifications, and 14,988 Variants. Whitespace is cleaned before exact-brand grouping; Product, category and Specification come from the first source record, and variants are deduplicated by all mapped fields. A restored backup, rollback test, repeat apply, field readback and public catalogue/product HTML passed. The next stage is two separate exports (products/specifications and variants); neither is implemented. See the [CSV import brief](briefs/csv-catalogue-import.md).

- Local dev uses Joomla schema `0.5.5`. The product description can show up to three fire-safety cards from the nullable `fire_safety_highlights` column on Products. The earlier specification column is retained as a migration source on upgraded databases. The migration to 0.5.5 verified all then-existing 185 Products and Specifications. Products have publication and manual ordering within categories. Product hero supports nullable `description`, `badges` and `kpis`. Existing products use the fallback display until those fields are supplied. Categories have nested-set boundaries, level and publication state. The public listing and product lookup respect hidden ancestors. Specification has a unique `product_id`; four current-capacity fields live on variants. See the [CSV import brief](briefs/csv-catalogue-import.md).

- On 2026-11-28, the owner approved importing only conflict-free v2 CSV records into the empty dev catalogue. That import created 55 categories, 185 Products, and 9,571 Variants with 9,571 Specifications. All 53 mapped cells per imported record were read back byte-for-byte. 6,800 source records were excluded. The catalogue and a Product page were verified over HTTP. See the [CSV import brief](briefs/csv-catalogue-import.md).

- On 2026-11-28, the owner approved clearing the imported dev catalogue. The four tables were emptied, their AUTO_INCREMENT counters reset to 1, and Joomla applied the approved v2 SQL. The dev component manifest cache and SQL registry are both `0.4.0`. All four live table definitions match v2. The empty catalogue returned HTTP 200 with its empty-state message and a former Product URL returned 404. See the [integration brief](briefs/2026-11-26-cables-schema-v1-integration-analysis.md) for the verified backup and test results.

- Product goal: Joomla 5 cable catalogue with repeatable safe import of ProductFamily, Variant, and specification data.
- ADR 0003 replaced ADR 0002 for the historical v1 schema. Its variant-level Specification link was replaced for v2 by the owner-approved Product extension implemented in `0.5.0`. CSV values stay textual.
- The legacy v1 CLI applies only to the previous 49-column CSV. It uses dry-run by default and writes only with explicit apply controls. Accepted ADR 0004 records the previous exact-name Product key and SQL `NULL` for disputed shared fields. The original v2 subset was loaded with a one-off script before the permanent v2 CLI superseded that workflow.
- On 2026-11-27, the local dev DB was freshly backed up and fully re-imported under the new Product identity rule. It has one ROOT category, 326 Products, 21,127 Variants and 21,127 per-variant Specifications. One unnamed CSV record 2134 was skipped. The report covers 20 Products and 23 disputed shared fields.
- A previous local database-backed catalogue stage was implemented and verified in 2026-11-03. This audit did not repeat frontend functional checks.
- On 2026-11-27, both categories and Product detail data sources were adapted to `0.3.0`. Categories HTTP check returned 200 with one ROOT section and 382 Product rows. Product detail HTTP checks returned 200 for 1, 162 and 451 variants; missing ID returned 404. The Product template retains its layout, displays actual conductor material, and labels static SVG as an illustrative image.
- On 2026-11-27, the v1 importer was updated so `cores_count` and `conductor_cross_section` are derived from an unambiguous variant `size_label` such as `1х1,5(RE)`, rather than from the unreliable source columns 23–24. The columns already exist in schema 0.3.0; compound or malformed labels intentionally remain `NULL` in both derived fields. The product filters exclude such missing values and sort comma-decimal sections correctly.
- On 2026-11-27, the local dev DB's 21,127 existing variants were updated in place via `backfill-cables-variant-dimensions.php`: 10,393 simple labels parsed, 10,734 ambiguous labels left NULL. A fresh backup `db_20261127_123126.sql.gz` was gzip-verified beforehand; a repeat dry-run reported zero differences. Product 679 HTTP returned 200 and HTML included `data-cores="1" data-section="2,5"`.
- Target stack: Joomla 5.4, PHP 8.3, MariaDB 11. The running dev container audited in November 2026 is MariaDB 10.11.19. Project/container commands must go through `./run.sh`.

## Constraints and risks

- CSV has no detailed category source; the current ROOT assignment is a technical default. Variant identity is a source-row identity in this first iteration; repeat import fully replaces the four tables and changes IDs.
- Full dev DB backups are in gitignored `data/backups/`; an earlier dump was restored into an isolated DB with old-table counts verified. The latest pre-reimport dump is `db_20261127_114929.sql.gz` (gzip verified). QA and security reviewed the name-key importer before local apply. Re-import requires an owner-only local target allowlist, mandatory conflict report and 1G CLI memory limit. Both public pages now show every imported Product because schema `0.3.0` has no state/access/language columns.

## Open questions and next actions

- Detailed category source remains open. Current importer recreates ROOT and assigns all Products on every full replacement. Not every approved variant field has a presentation slot in the current eight-column table; the remaining fields need a separate UI decision if they must be shown.
- Decide whether compound markings such as `3х2,5(RE)+1х1,5(RE)` need a dedicated structured representation. The current safe policy does not derive a misleading single count or cross-section from them.
- Test clean install and functional storefront on target MariaDB 11; the executed dev DB uses MariaDB 10.11.
- Review the 23 disputed Product fields in the gitignored conflict report and decide their final values. A future import will set a field again if its source rows become consistent.

## References

- [Accepted four-table catalogue schema ADR](decisions/0002-four-table-catalogue-schema.md)
- [Accepted Product identity ADR](decisions/0004-cable-product-name-import-key.md)
- [CSV catalogue import brief](briefs/csv-catalogue-import.md)
- [Database-backed catalogue frontend brief](briefs/2026-11-03-database-backed-catalogue-frontend.md)
- [2026-11-23 CSV/database/importer audit](briefs/2026-11-23-csv-database-importer-audit.md)
