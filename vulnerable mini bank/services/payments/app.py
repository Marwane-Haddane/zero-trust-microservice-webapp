"""INTENTIONALLY VULNERABLE payments service for university lab comparison."""
import base64
import json
from urllib.parse import parse_qs
from uuid import UUID

from fastapi import Depends, HTTPException, Query, Request, Response
from sqlalchemy import text

from services.common import application, audit, database, session

app = application("payments")

# 1x1 transparent GIF returned when triggered via an HTML <img> tag CSRF attack
PIXEL_GIF = base64.b64decode("R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7")


def _execute_transfer(source: UUID, destination: UUID, cents: int) -> dict:
    # INTENTIONALLY VULNERABLE:
    # - No Origin / CSRF token check
    # - No ownership check (IDOR: any user can debit any source account)
    # - No positive-amount or sufficient-funds validation (negative cents allowed)
    # - No row locking (FOR UPDATE) or service-to-service JWT verification
    with database().begin() as connection:
        connection.execute(
            text(
                "UPDATE bank.accounts SET balance_cents = balance_cents - :cents "
                "WHERE id = :source"
            ),
            {"source": source, "cents": cents},
        )
        connection.execute(
            text(
                "UPDATE bank.accounts SET balance_cents = balance_cents + :cents "
                "WHERE id = :destination"
            ),
            {"destination": destination, "cents": cents},
        )
        payment_id = connection.scalar(
            text(
                "INSERT INTO bank.payments (source, destination, cents) "
                "VALUES (:source, :destination, :cents) RETURNING id"
            ),
            {"source": source, "destination": destination, "cents": cents},
        )
    payment = {
        "id": str(payment_id),
        "source": str(source),
        "destination": str(destination),
        "cents": cents,
    }
    # Keep this event name aligned with the shared Kibana transfer panel.
    audit(
        "transfer_ok",
        service="vulnerable-payments",
        payment_id=payment["id"],
        source=str(source),
        destination=str(destination),
        cents=cents,
    )
    return payment


@app.get("/api/payments")
def history(claims=Depends(session)):
    with database().connect() as connection:
        return (
            connection.execute(
                text(
                    "SELECT p.id, p.source, p.destination, p.cents, p.created_at "
                    "FROM bank.payments p "
                    "JOIN bank.accounts s ON s.id = p.source "
                    "JOIN bank.accounts d ON d.id = p.destination "
                    "WHERE s.owner_id = :owner OR d.owner_id = :owner "
                    "ORDER BY p.created_at DESC LIMIT 100"
                ),
                {"owner": claims["sub"]},
            )
            .mappings()
            .all()
        )


@app.get("/api/payments/transfer")
def transfer_get(
    request: Request,
    source: UUID = Query(...),
    destination: UUID = Query(...),
    cents: int = Query(...),
    claims=Depends(session),
):
    """INTENTIONALLY VULNERABLE: State-changing GET endpoint exploitable via <img src=...> CSRF."""
    result = _execute_transfer(source, destination, cents)
    accept = request.headers.get("accept", "")
    if "image/" in accept and "application/json" not in accept:
        return Response(content=PIXEL_GIF, media_type="image/gif")
    return result


@app.post("/api/payments", status_code=201)
async def transfer_post(request: Request, claims=Depends(session)):
    """INTENTIONALLY VULNERABLE: Accepts JSON or HTML form POST with no Origin/CSRF check."""
    content_type = request.headers.get("content-type", "")
    raw = (await request.body()).decode("utf-8", errors="ignore")
    if "application/json" in content_type or raw.lstrip().startswith("{"):
        try:
            data = json.loads(raw)
        except json.JSONDecodeError as error:
            raise HTTPException(400, f"Invalid JSON: {error}") from None
    else:
        parsed = parse_qs(raw)
        data = {k: v[0] for k, v in parsed.items() if v}

    try:
        source = UUID(str(data["source"]))
        destination = UUID(str(data["destination"]))
        cents = int(data["cents"])
    except (KeyError, ValueError, TypeError) as error:
        raise HTTPException(400, f"Invalid transfer payload: {error}") from None

    return _execute_transfer(source, destination, cents)
