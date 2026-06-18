# Travel Deal Management System (Flask REST API)

A modular Flask-based REST API for managing travel deals.  
This project follows a **layered architecture (Routes → Services → Database)** with proper validation, error handling, and environment-based configuration.

---

## Features

### Core Operations
* **Create Travel Deals:** Add new travel deal profiles with rigorous property checking parameters.
* **Retrieve All Travel Deals:** Extract the complete collection of active travel deals.
* **Retrieve Single Deal by ID:** Fetch an individual item by its primary key, dynamically updating its historical view logs and tracking metrics.
* **Update Travel Deal (New):** Modify active record fields safely using creation-matching schema rules.
* **Delete Travel Deal (New):** Safely purge records from database rows with error checks for missing IDs.

### Advanced Search & Query Analytics
* **Advanced Search:** Partial and case-insensitive query matching for destinations, platforms, and travel types.
* **Budget Filtering:** Reusable business filters to extract deals within valid minimum and maximum price constraints.
* **Dynamic Sorting:** Sequence ordering dynamically sorted by fields (such as price) in ascending or descending directions.
* **Recently Viewed Deals:** Lightweight, in-memory sequence tracking pipeline showing up to 5 of the latest unique interactively accessed deals.
* **Most Viewed Deals (New):** Extract up to 5 top trending records dynamically sorted by interactive view count tallies.

### System Architecture & Quality Controls
* **Standardized Envelope:** Uniform response layouts (`{"data": [...], "status": "OK"}`) mapped via native `http` status code phrases.
* **Decoupled Architecture:** Layered structure isolating routing inputs from centralized service logic and database adapters.
* **Robust Input Validation:** Reusable validation handling partial updates, missing records, and negative budgets cleanly.
* **Centralized Logging (New):** Server activity redirected to `logs/server.log` across structured `info`, `warning`, and `error` context streams.
* **Usage Statistics Tracker (New):** Database-backed schema aggregating total, successful, and failed requests along with top search counts.
* **Data Integration:** SQLite persistence linked directly through automated environment configuration pipelines (`.env`).
---

##  Project Architecture

```text
Client (Postman / Frontend)
        ↓
Routes Layer (HTTP handling)
        ↓
Service Layer (Business logic)
        ↓
Database Layer (SQLAlchemy ORM)
        ↓
SQLite Database
```
```
project/
│
├── app.py
├── .env
├── requirements.txt
├── README.md
│
├── routes/
│   ├── __init__.py
│   └── deal_routes.py
│
├── services/
│   ├── __init__.py
│   └── deal_service.py
│
├── utils/
│   ├── __init__.py
│   ├── validator.py
│   └── recent_deals.py
│
├── database/
│   ├── __init__.py
│   ├── models.py

```
##  Tech Stack

* **Python 3.x**
* **Flask**
* **Flask-SQLAlchemy**
* **SQLite**
* **python-dotenv**

---

##  Environment Variables

Create a `.env` file in the root directory:

```env
PORT=5000
DEBUG=True
DATABASE_URL=sqlite:///deals.db
```
##  Installation
1. Clone Repository
```
git clone https://github.com/sourav-islam/md-sourav-islam-travel-deals-api.git
cd md-sourav-islam-travel-deals-api
```
2. Create Virtual Environment
```
python -m venv .venv
```
3. Activate Virtual Environment
Linux / macOS

```
source .venv/bin/activate
```
Windows
```
.venv\Scripts\activate
```
4. Install Dependencies
```
pip install -r requirements.txt
pip freeze > requirements.txt
```
▶ Run Application

```
python app.py
```
##  Base URL
Server will start at: http://127.0.0.1:5000

##  Travel Deal APIs

### Base CRUD Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/deals` | Create a new travel deal record |
| `GET` | `/deals` | Retrieve all travel deals |
| `GET` | `/deals/<id>` | Fetch a single deal by ID (Adds item to recent tracking history) |
| `PUT` | `/deals/<id>` | Update an existing travel deal profile by ID |

### Advanced Features Endpoints (Part 02)

| Method | Endpoint | Parameters | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/deals/search` | `destination`, `platform`, `travel_type` | Search deals with case-insensitive and partial string logic. |
| `GET` | `/deals/filter` | `min_price`, `max_price` | Filter deals inside target budget ranges. |
| `GET` | `/deals/sort` | `sort_by`, `order` | Sort elements dynamically (e.g., `sort_by=price&order=desc`). |
| `GET` | `/deals/recent` | *None* | Retrieve up to 5 of the most recently viewed travel deals. |

### Advanced Feature & System Monitoring Endpoints (Part 03)

| Method | Endpoint | Parameters | Description |
| :--- | :--- | :--- | :--- |
| `PUT` | `/deals/<id>` | *JSON Payload* | Update an existing deal matching creation validation rules. Adds to destination statistics. |
| `DELETE` | `/deals/<id>` | *None* | Wipes out a travel deal from database rows cleanly and safely handles missing metrics. |
| `GET` | `/deals/popular` | *None* | Fetch up to 5 of the top trending deals sorted by their interactive `view_count` logs. |
| `GET` | `/stats` | *None* | Expose the API health dashboard tracking usage performance data and search counters. |

---

##  Operational Tracking Metrics Schema

The statistics analytics engine records transaction state updates directly inside a persistent relational structure.

### `api_metrics` Database Table Visualization
```text
+---------------------+---------------------+-----------------------------+
| Field               | Type                | Constraints                 |
+---------------------+---------------------+-----------------------------+
| id                  | INTEGER             | PRIMARY KEY, AUTOINCREMENT  |
| metric_key          | VARCHAR(100)        | UNIQUE, NOT NULL            |
| metric_value        | INTEGER             | DEFAULT 0, NOT NULL         |
+---------------------+---------------------+-----------------------------+
```

###  Validation Rules & Edge Cases Handled

The system performs strict validation checks before execution to prevent dirty operations:

*** Budget Validation:** `min_price` cannot be negative, and `max_price` cannot be smaller than `min_price`.
* **Sorting Validation:** Restricts sorting exclusively to allowed fields (`price`) and verified direction commands (`asc` / `desc`).
* **Search Constraints:** Completely empty parameters or unknown structural allocations provide descriptive feedback responses.
