# 1. Authorized GET (screenshot: get_authorized.png)
curl -i -u admin:password123 http://localhost:8000/transactions/1

# 2. Wrong credentials -> 401 (screenshot: get_unauthorized.png)
curl -i -u admin:wrongpass http://localhost:8000/transactions/1

# 3. No credentials -> 401 (bonus screenshot)
curl -i http://localhost:8000/transactions/1

# 4. POST -> 201 + Location (screenshot: post_success.png)
curl -i -u admin:password123 -X POST http://localhost:8000/transactions \
  -H "Content-Type: application/json" \
  -d '{"type":"transfer","amount":5000,"counterparty":"Alice Uwase","timestamp":"2025-01-16T10:00:00+02:00"}'

# 5. PUT the new record -> 200 (screenshot: put_success.png) — use the id returned above
curl -i -u admin:password123 -X PUT http://localhost:8000/transactions/1692 \
  -H "Content-Type: application/json" \
  -d '{"type":"transfer","amount":7500,"counterparty":"Alice Uwase","timestamp":"2025-01-16T10:00:00+02:00"}'

# 6. DELETE -> 204 (screenshot: delete_success.png)
curl -i -u admin:password123 -X DELETE http://localhost:8000/transactions/1692

# 7. GET deleted record -> 404 (bonus screenshot)
curl -i -u admin:password123 http://localhost:8000/transactions/1692

# 8. Invalid body -> 400 (bonus screenshot)
curl -i -u admin:password123 -X POST http://localhost:8000/transactions \
  -H "Content-Type: application/json" -d '{"type":"transfer"}'