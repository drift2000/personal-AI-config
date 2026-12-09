# 0004 — Product identity in CSV import

Status: accepted
Date: 2026-11-27
Complements: 0003

## Context

The first import created separate Products for distinct 12-field tuples. The owner chose `Найменування` as the Product key instead and requested a separate log of discrepancies in other Product fields.

## Decision

Each exact source `Найменування` creates one Product. For any other approved Product field with multiple raw values under that name, store SQL `NULL` and write every distinct value, its first CSV record number and occurrence count to a separate conflict report for manual resolution. Every valid source row still creates its own Variant and Specification. The first-iteration repeat import fully replaces the four local catalogue tables after a fresh backup. Keep the technical ROOT category for all Products. Do not change the approved column allocation, SQL field names or storefront layout.

## Consequences

- Conflicting shared fields are intentionally empty on Product pages until reviewed; source values remain in the CSV and private report.
- Full replacement changes database IDs and erases manual catalogue edits made since the previous import.
- Source names are compared exactly, including case and whitespace; spelling variants remain separate Products.

## Evidence

- Owner's 2026-11-27 instruction and explicit choice to store disputed fields as `NULL`.
