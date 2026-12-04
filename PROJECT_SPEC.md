# Restaurant Ingredient Inventory and Procurement Management System

## Confirmed

This CPS3740 course project gives staff at one virtual restaurant an application for managing ingredient stock and procurement. The approved stack is Python 3, Tkinter/ttk, MySQL 8.x with InnoDB and utf8mb4, mysql-connector-python, MySQL Workbench, and Git/GitHub. The application, source identifiers and comments, SQL, errors, and submitted report use English.

The final scope covers categories, ingredients, suppliers, supplier catalogs, purchases, inventory, SQL demonstrations, and inventory and procurement reports. Customer ordering, menu and recipes, sales, payments, authentication, multiple restaurants or warehouses, cloud deployments, and AI features are outside scope.

Phase 1 delivers the main form, shared components, six-table schema, configuration, seed data, procurement insert trigger, and complete Categories CRUD. Remaining pages provide navigation and development entry points. All GUI database access goes through repositories or services. Quantities and prices use exact DECIMAL types. A fresh database can be initialized independently of the GUI, and automated tests isolate their mutations from existing data.

## Proposed and pending

Review the business rules and provisional schema before freezing the contracts or assigning feature branches. Procurement amendments and cancellation, stock write-offs, detailed consumption rules, final SQL ownership, and final report evidence remain open. Confirm the JOIN count and the Tkinter interpretation of continuous and single forms with the professor as needed.

## Acceptance

Launch into Dashboard and navigate all nine pages. On an initialized MySQL schema, list, search, view, add, edit, and delete an unreferenced category. Reject blank or duplicate names and prevent deletion of a referenced category. Verify at least three fixtures per table, declared constraints, and one batch per inserted purchase. Follow [the requirements checklist](docs/REQUIREMENTS_CHECKLIST.md) for final-phase acceptance.
