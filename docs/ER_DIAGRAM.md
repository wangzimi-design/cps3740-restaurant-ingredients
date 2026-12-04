# Entity relationship diagram

```mermaid
erDiagram
    CATEGORIES ||--o{ INGREDIENTS : classifies
    SUPPLIERS ||--o{ SUPPLIER_INGREDIENTS : offers
    INGREDIENTS ||--o{ SUPPLIER_INGREDIENTS : appears_in
    SUPPLIER_INGREDIENTS ||--o{ PURCHASES : identifies
    PURCHASES ||--|| INVENTORY_BATCHES : creates

    CATEGORIES {
        int category_id PK
        string category_name UK
    }
    INGREDIENTS {
        int ingredient_id PK
        int category_id FK
        string ingredient_name UK
    }
    SUPPLIERS {
        int supplier_id PK
        string supplier_name UK
    }
    SUPPLIER_INGREDIENTS {
        int supplier_ingredient_id PK
        int supplier_id FK
        int ingredient_id FK
    }
    PURCHASES {
        int purchase_id PK
        int supplier_ingredient_id FK
        string purchase_reference UK
    }
    INVENTORY_BATCHES {
        int batch_id PK
        int purchase_id FK, UK
    }
```

The catalog has a compound unique key on `(supplier_id, ingredient_id)`. The purchase-to-batch line represents the application workflow with the insert trigger active. The FK and unique key enforce at most one batch for a given purchase, while the trigger creates it. See [Database contract](DATABASE_CONTRACT.md) for every field and constraint.
