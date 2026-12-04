# Decision log

| Decision | Status | Reason | Affected files | Consequences |
| --- | --- | --- | --- | --- |
| Six InnoDB tables, Python/Tkinter, MySQL connector | Confirmed | Course stack and scope | `PROJECT_SPEC.md`, `database/schema.sql`, `requirements.txt` | Team shares one database and UI contract |
| Keep the repository at the current workspace root | Confirmed | Preserve the supplied template alongside project files | `README.md`, `Final Project Document.docx` | No nested repository needed |
| Use DECIMAL(12,3) quantity and DECIMAL(12,2) unit-price columns | Proposed | Exact quantities and CNY values with simple precision | `database/schema.sql`, `DATABASE_CONTRACT.md` | Review precision before schema freeze |
| Use case-insensitive name uniqueness and a unique purchase reference | Proposed | Meaningful business identities and duplicate rejection | `database/schema.sql`, `DATABASE_CONTRACT.md` | Case variants of names collide |
| Use the supplier-ingredient pair as a compound unique key and a unique purchase FK for batches | Proposed | Preserves one quotation per pair and one batch per purchase | `database/schema.sql`, `database/triggers.sql` | A receipt automatically creates one batch |
| Use relative dates for fresh seed expiry scenarios | Proposed | Keep fixtures useful at initialization regardless of calendar date | `database/seed.sql` | Fixtures age naturally. Initialization never rewrites an existing schema. |
| Use MySQL EXCEPT for MINUS on compatible servers | Proposed | Equivalent set difference; alternate query needed for earlier 8.0 releases | `database/queries/set_operators.sql` | Validate on the team's target version |
| Plan 13 independent JOIN queries including at least five OUTER JOINs | Pending Professor Confirmation | Assignment wording conflicts on quantities | `database/queries/joins.sql`, `REQUIREMENTS_CHECKLIST.md` | Internal target subject to confirmation |
| Restrict destructive workflows to safe, unreferenced Categories deletion | Proposed | Unconfirmed rules for historical or dependent records | `ui/pages`, `services` | Later modules require approved behavior |
