# MoMo Transactions API

Base URL: `http://localhost:8000`
Auth: HTTP Basic (`admin` / `password123` for the demo). All endpoints require it.
Content-Type: `application/json`

## Data model
| Field | Type | Notes |
|---|---|---|
| id | int | Server-assigned, immutable |
| transaction_id | string\|null | Provider TxId / Financial Transaction Id |
| type | string | received, transfer, payment, deposit, withdrawal, bill_payment, merchant, ... |
| amount | number | RWF, ≥ 0 |
| fee / balance | number\|null | RWF |
| counterparty | string\|null | Other party's name |
| timestamp | string | ISO 8601 (UTC+2) |

## GET /transactions
List all transactions.
**Request**
```bash
curl -i -u admin:password123 http://localhost:8000/transactions
```
**Response 200**
```json
{"count": 1693, "transactions": [{"id": 1, "type": "received", "amount": 2000, "...": "..."}]}
```

## GET /transactions/{id}
**Request**
```bash
curl -i -u admin:password123 http://localhost:8000/transactions/1
```
**Response 200**
```json
{"id": 1, "transaction_id": "76662021700", "type": "received", "amount": 2000,
 "fee": 0, "balance": 2000, "counterparty": "Jane Smith",
 "timestamp": "2024-05-10T16:30:58+02:00", "status": "completed"}
```
**Errors:** 404 `{"error": "Transaction not found"}`

## POST /transactions
Create a record. Required: `type`, `amount`, `timestamp`. Server assigns `id`.
**Request**
```bash
curl -i -u admin:password123 -X POST http://localhost:8000/transactions \
  -H "Content-Type: application/json" \
  -d '{"type":"transfer","amount":5000,"counterparty":"Alice Uwase","timestamp":"2025-01-16T10:00:00+02:00"}'
```
**Response 201** (+ `Location: /transactions/1694`)
```json
{"id": 1694, "type": "transfer", "amount": 5000, "counterparty": "Alice Uwase",
 "timestamp": "2025-01-16T10:00:00+02:00"}
```
**Errors:** 400 (invalid JSON / missing fields / negative amount)

## PUT /transactions/{id}
Full replacement of a record (all required fields must be resent). `id` cannot change.
**Request**
```bash
curl -i -u admin:password123 -X PUT http://localhost:8000/transactions/1694 \
  -H "Content-Type: application/json" \
  -d '{"type":"transfer","amount":7500,"counterparty":"Alice Uwase","timestamp":"2025-01-16T10:00:00+02:00"}'
```
**Response 200:** the updated object. **Errors:** 400, 404

## DELETE /transactions/{id}
```bash
curl -i -u admin:password123 -X DELETE http://localhost:8000/transactions/1694
```
**Response 204** (no body). **Errors:** 404

## Error codes (all endpoints)
| Code | Meaning | Example body |
|---|---|---|
| 400 | Malformed JSON / validation failure | `{"error": "Missing required fields: ['amount']"}` |
| 401 | Missing/wrong credentials (incl. `WWW-Authenticate` header) | `{"error": "Unauthorized"}` |
| 404 | Unknown id or route | `{"error": "Transaction not found"}` |
| 405 | Method not allowed on this path | `{"error": "POST is only allowed on /transactions"}` |