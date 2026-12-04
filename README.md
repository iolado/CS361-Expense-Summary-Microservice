# CS361-Expense-Summary-Microservice

Category breakdowns from expense records provided by a client and produces monthly totals.

## Run

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python summary_service.py
```

Communicates using **ZeroMQ REQ/REP**, JSON payloads, and port **5475**. Runs as a separate process.

## Communication contract

Connect a ZeroMQ REQ socket to `tcp://127.0.0.1:5475` and send:

```json
{"action":"summarize","month":"2026-12","expenses":[{"amount":45.50,"category":"Food","date":"2026-12-03"},{"amount":35.00,"category":"Transportation","date":"2026-12-02"}]}
```

Response:

```json
{"month":"2026-12","count":2,"total":80.5,"by_category":{"Food":45.5,"Transportation":35.0}}
```

Only records whose date begins with the selected `YYYY-MM` count toward totals. No matching expenses returns a total of zero. Invalid requests return `{"error":"message"}`.

### Python client example

```python
import zmq
context = zmq.Context()
socket = context.socket(zmq.REQ)
socket.connect('tcp://127.0.0.1:5475')
socket.send_json({'action':'summarize','month':'2026-12','expenses':[]})
print(socket.recv_json())
socket.close()
context.term()
```

## UML sequence diagram

```mermaid
sequenceDiagram
    participant Client as Expense Tracker
    participant Gateway as HTTP Gateway
    participant Summary as Expense Summary Service
    Client->>Gateway: POST /api/summary with month and expenses
    Gateway->>Summary: ZeroMQ JSON request
    Summary->>Summary: Filter by month and total by category
    Summary-->>Gateway: JSON summary
    Gateway-->>Client: HTTP JSON response
```
