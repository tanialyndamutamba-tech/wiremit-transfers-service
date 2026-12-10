# Wiremit Transfers Service

A REST API for managing customer money transfers, developed as part of the Wiremit Graduate Trainee Engineering Practical Assessment.

## 1. Technology Stack

- Python 3.12
- FastAPI
- SQLite
- Docker and Docker Compose
- Pytest
- GitHub Actions

## 2. Features

- Create money transfers.
- Validate customers and recipients.
- Calculate transfer fees at 3%, with a minimum fee of $2.
- Validate transfer amounts between $10 and $1,000.
- Retrieve transfers by ID.
- Cancel PENDING transfers only.
- Retrieve customer transfer history.
- Filter transfers by status.
- Automated testing and Docker support.

## 3. Project Structure

```text
wiremit_transfers_service/
├── app/
│   ├── main.py
│   ├── database.py
│   └── fees.py
├── files/
│   ├── schema.sql
│   ├── seed.sql
│   └── queries.sql
├── tests/
│   ├── test_api.py
│   └── test_fees.py
├── .github/
│   └── workflows/
│       └── tests.yml
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
└── README.md
```

## 4. Running Locally

Install dependencies:

```bash
pip install -r requirements.txt
```

Initialise the database:

```bash
python -m app.database
```

Start the API:

```bash
uvicorn app.main:app --reload
```

The API runs at:

http://127.0.0.1:8000

Interactive documentation:

http://127.0.0.1:8000/docs

## 5. Running with Docker

Ensure Docker Desktop is running.

Build and start the application:

```bash
docker compose up --build -d
```

Check container status:

```bash
docker compose ps
```

Stop the application:

```bash
docker compose down
```

The application uses SQLite with a persistent Docker named volume. Database schema and sample data are automatically loaded when a fresh database is created.

## 6. Environment Configuration

The application uses the `.env.example` file as a configuration template.

Database configuration:

```text
WIREMIT_DB_PATH=/data/app.db
```

Real secrets and private environment files should not be committed to the repository.

## 7. API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Check API and database health |
| POST | `/transfers` | Create a transfer |
| GET | `/transfers/{transfer_id}` | Retrieve a transfer |
| PATCH | `/transfers/{transfer_id}/cancel` | Cancel a pending transfer |
| GET | `/customers/{customer_id}/transfers` | Retrieve customer transfers |

## 8. Transfer Fee Calculation

The fee is calculated using:

`max(3% of transfer amount, $2.00)`

Examples:

| Transfer Amount | Fee |
|---:|---:|
| $10.00 | $2.00 |
| $50.00 | $2.00 |
| $66.67 | $2.00 |
| $100.00 | $3.00 |
| $1,000.00 | $30.00 |

Amounts are stored as integer cents to avoid floating-point precision errors.

## 9. Running Tests

Run the automated tests:

```bash
python -m pytest -v
```

The test suite covers fee calculations, valid transfers, invalid amounts, transfer retrieval and cancellation.

GitHub Actions automatically runs tests on pushes and pull requests.

## 10. SQL Queries

The `files/queries.sql` file contains the following assessment queries:

1. Pending transfers older than one hour, including customer and recipient names.
2. Monthly transfer amounts and fees per customer, ordered by highest amount.
3. Customers who have never sent a transfer.

FAILED and CANCELLED transfers are excluded from monthly totals.

## 11. Design Decisions

- SQLite provides a lightweight relational database for this assessment.
- Integer cents are used for accurate monetary calculations.
- Foreign keys enforce relationships between customers, recipients and transfers.
- A composite foreign key ensures that a recipient belongs to the specified customer.
- Automated tests help verify business rules and API behaviour.

## 12. Future Improvements

- Use PostgreSQL for production deployment.
- Implement authentication and authorisation.
- Introduce database migrations.
- Add structured logging and monitoring.
- Expand integration and concurrency testing.

---

**Author:** Tania Lynda Mutamba

**Project:** Wiremit Graduate Trainee Engineering Practical