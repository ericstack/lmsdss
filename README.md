# Library Management System and Decision Support System

## Overview
The **Library Management System and Decision Support System** is a comprehensive software solution designed to streamline library operations while integrating decision-making capabilities for efficient management. It facilitates book cataloging, borrowing, returning, and user management while providing analytical insights to assist in strategic decision-making.

## Repository structure
The project is being migrated from the original PHP app to a Django + React stack.

| Path | Description |
|------|-------------|
| `backend/` | Django + DRF REST API (new). See `backend/README.md`. |
| `frontend/` | React (Vite) SPA (new). See `frontend/README.md`. |
| `docs/` | Migration docs, incl. `MIGRATION_PARITY.md`. |
| `legacy/` | Original PHP/MySQL application (reference only). |

The new stack lives on the `migration/django-react` branch. The legacy PHP code
is retained under `legacy/` for reference during the migration and will be
removed once parity is reached.

## Features
- **Library Management**:
  - Book cataloging and categorization
  - User registration and management
  - Book borrowing and return system
  - Fine calculation and payment management
- **Decision Support System (DSS)**:
  - Analytics dashboard for book usage trends
  - Recommendations for book acquisitions
  - User activity and engagement reports
  - Predictive analysis for demand forecasting
- **Additional Features**:
  - Role-based access control (Admin, Librarian, Member)
  - Automated notifications for due dates and overdue books
  - Integration with external databases for book metadata

## Technologies Used
- Backend: PHP
- Frontend: HTML CSS & Bootstrap
- Database: MySQL
