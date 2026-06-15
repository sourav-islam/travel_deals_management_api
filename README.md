# ✈️ Travel Deal Management System (Flask REST API)

A modular Flask-based REST API for managing travel deals.  
This project follows a **layered architecture (Routes → Services → Database)** with proper validation, error handling, and environment-based configuration.

---

## 🚀 Features

### Core Operations
- Create travel deals
- Retrieve all travel deals
- Retrieve single deal by ID with built-in history tracking

### Advanced Search & Query Analytics (New)
- **Advanced Search:** Partial and case-insensitive query matching for destinations, platforms, and travel types
- **Budget Filtering:** Reusable business logic to filter travel deals within valid minimum and maximum price constraints
- **Dynamic Sorting:** Sequence ordering dynamically sorted by fields (such as price) in ascending or descending directions
- **Recently Viewed Deals:** Lightweight, in-memory sequence tracking pipeline showing up to 5 of the latest interactively accessed deals.

### System Architecture & Quality Controls
- Standardized API envelope structure (`{"data": [...], "status": "OK"}`) using Python's native `http` status code definitions.
- Clean, decoupled layered architecture with centralized business profiles inside the service layer.
- Reusable verification validation logic to isolate edge cases cleanly.
- Centralized system logger tracking execution paths, invalid entries, and internal statuses (`info`, `warning`, `error`).
- SQLite database integration alongside automated environment variable configurations (`.env`).
---

## 🏗️ Project Architecture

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
│   └── validator.py
│
├── database/
│   ├── __init__.py
│   ├── models.py
│   └── deals.db
```
## 🛠️ Tech Stack

* **Python 3.x**
* **Flask**
* **Flask-SQLAlchemy**
* **SQLite**
* **python-dotenv**

---

## ⚙️ Environment Variables

Create a `.env` file in the root directory:

```env
PORT=5000
DEBUG=True
DATABASE_URL=sqlite:///deals.db
```
## 📦 Installation
1. Clone Repository
```
git clone <https://github.com/sourav-islam/travel_deals_management_api.git>
cd travel_deals_management_api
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
▶️ Run Application

```
python app.py
```
## 🚀 Base URL
Server will start at: http://127.0.0.1:5000

## 🧳 Travel Deal APIs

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

### 🔍 Validation Rules & Edge Cases Handled

The system performs strict validation checks before execution to prevent dirty operations:

* **Budget Validation:** `min_price` cannot be negative, and `max_price` cannot be smaller than `min_price`.
* **Sorting Validation:** Restricts sorting exclusively to allowed fields (`price`) and verified direction commands (`asc` / `desc`).
* **Search Constraints:** Completely empty parameters or unknown structural allocations provide descriptive feedback responses.