# Week 5: SQL, Relational Databases & SQLAlchemy ORM

- Primary & foreign keys: id uniquely identifies each row; owner_id links tasks to users.id
- ORM vs raw SQL: SQLAlchemy maps classes (UserDB, TaskDB) to tables with parameterized queries
- Transactions: db.add() stages changes, db.commit() persists them, db.refresh() loads generated IDs
- Filtering & pagination: filter() maps to WHERE, count() totals matches, offset().limit() slices pages
- Indexes & cascade cleanup: index=True speeds lookups; deleting owned tasks avoids orphan rows
