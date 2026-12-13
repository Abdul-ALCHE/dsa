# MoMo SMS Transactions API
Group formative assignment — REST API over parsed MTN MoMo SMS data.

## Requirements
Python 3.10+ (standard library only — no pip installs needed).

## Setup & Run
1. Clone the repo and place modified_sms_v2.xml in data/.
2. Parse:  python dsa/parse_xml.py        # creates data/transactions.json
3. Run:    python api/server.py           # http://localhost:8000
4. Credentials: admin / password123 (override with MOMO_API_USER / MOMO_API_PASS env vars)

## Test
See docs/api_docs.md for curl examples; screenshots/ contains evidence.

## Benchmark
python dsa/search_benchmark.py

## Structure
api/ server · dsa/ parser & benchmark · docs/ API docs · screenshots/ tests