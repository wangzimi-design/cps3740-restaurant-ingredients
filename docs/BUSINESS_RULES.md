# Business rules

All rules on this page are **Proposed / Pending Review**. The foundation implements the subset identified below for demonstration and database integrity.

| Rule | Foundation status |
| --- | --- |
| One restaurant and one warehouse | Single schema with no location entities |
| One fixed base unit per ingredient, chosen from kg, g, L, ml, pcs | Allowed values enforced by schema. Ingredient editing remains pending. |
| Purchase quantity must be positive | Enforced by CHECK |
| Remaining batch quantity must be nonnegative | Enforced by CHECK |
| Monetary values are CNY and historical purchase prices are independent of quotations | DECIMAL values in separate quotation and purchase columns |
| Derive ingredient stock from inventory batches | No stored `current_stock` field |
| Exclude expired batches from available stock | Use `expiry_date >= CURRENT_DATE()` when an expiry exists. The expiry date itself is still usable. Stock query and report remain pending. |
| Warn for expiry within three days | Proposed inclusive range from today through today + 3 days |
| Inventory consumption reduces an existing batch | Pending workflow and concurrency rules |
| A purchase represents a completed receipt | Insert trigger creates exactly one batch with the purchased quantity. Python records only the purchase when the workflow is implemented. |

**Pending Business Rule Review** applies to purchase amendments or cancellation, historical deletes, stock write-offs and consumption, supplier-catalog reassignment after purchase, and unit changes after purchases. The corresponding actions are disabled in Phase 1. `NULL` expiry provisionally means expiry is unspecified and the batch is eligible by date. Confirm that interpretation and how to handle ingredients requiring expiry tracking. Confirm the proposed two-decimal unit price and three-decimal quantity precision.
