# Professor requirements checklist

The supplied [Final Project Document](../Final%20Project%20Document.docx) is the source for the final requirements. Status below describes Phase 1 implementation. The final report still requires the team's executed-query evidence.

| # | Requirement | Phase 1 status and location |
| --- | --- | --- |
| 1 | Create a schema with at least four tables | Implemented. Six in `database/schema.sql`. |
| 2 | NOT NULL, UNIQUE and CHECK on every table | Implemented in `database/schema.sql`. Verification in `scripts/init_database.py` and `tests/test_mysql.py`. |
| 3 | At least three records in every table | Implemented in `database/seed.sql` and `database/triggers.sql`. |
| 4 | Retrieve data using IN, BETWEEN and LIKE | Implemented in `database/queries/operators.sql` as OP-01 to OP-03. GUI and final screenshots pending. |
| 5 | UNION, INTERSECT, MINUS | Pending. `database/queries/set_operators.sql`. Use native `EXCEPT` for MINUS on MySQL 8.0.31+. Native `INTERSECT` requires 8.0.31+ as well. For earlier supported releases use DISTINCT with EXISTS or NOT EXISTS on non-null IDs. Oracle MINUS syntax is unsupported. |
| 6 | JOIN queries including five OUTER JOIN queries | **Pending Professor Confirmation.** The Word template reads “Three join queries must be included out of which five must be outer joins.” The internal target is 13 independent JOIN queries including at least five OUTER JOINs. Track in `database/queries/joins.sql`. |
| 7 | Three nested queries | Pending. `database/queries/nested_queries.sql`. |
| 8 | Two GROUP BY and HAVING queries | Pending. `database/queries/aggregation.sql`. |
| 9 | At least two views combining two or three tables each | Pending. `database/views.sql`. |
| 10 | One cursor | Pending MySQL stored cursor. `database/procedures.sql`. |
| 11 | One trigger | Implemented. AFTER INSERT procurement trigger in `database/triggers.sql`. |
| 12 | Application for the MySQL schema | Phase 1 application implemented. `app.py`, `ui/`, `repositories/`; remaining functional modules pending. |
| 13 | Main form | Implemented in `ui/main_window.py` and `ui/pages/dashboard_page.py`. |
| 14 | Continuous form and single form for each table | Categories implemented. Other five tables have page entries in `ui/pages/`. Their data access and single forms are pending. Shared components live in `ui/components/`. |
| 15 | Reports for two tables | Pending inventory-batch and procurement reports. `ui/pages/reports_page.py`. |
| 16 | Main form shown directly on startup | Implemented. `app.py` constructs MainWindow, which shows Dashboard before entering the event loop. |
| 17 | Project summary and semester reflection under 300 words | Pending. Add both in the final English report from the team's actual work, with a combined word count under 300. |
| 18 | Word details and screenshots for all required queries | Pending. Use executed Workbench results and add screenshots to a copy of the template. |
| 19 | Use professor's Word template | Template verified and retained. Final draft pending. Include names, IDs, and section on the first page. |
| 20 | Omit Normalization from final report | Final report rule. Verify before submission. |
