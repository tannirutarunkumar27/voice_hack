"""
MaalCheck FastAPI app: serves the web page and the receiving API.

Pipeline per spoken line:
  transcript (+ the speech engine's alternatives)
    -> parse -> match -> decide -> either a saved line or ONE question.

No secret keys. Speech recognition happens in the browser; the server does the
parsing, matching, deciding and record keeping. Business rules live in
app/service.py; this file is HTTP only.
"""

from __future__ import annotations

import re
from contextlib import asynccontextmanager
from urllib.parse import unquote
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, Header, Request
from fastapi.responses import FileResponse, JSONResponse, PlainTextResponse, Response
from fastapi.staticfiles import StaticFiles

from app import audit, auth, db, exports, service
from app.schemas import (ChallanIn, CorrectIn, FinalizeIn, ItemIn, LineIn, LoginIn, ResolveIn,
                         StartIn, SupplierIn, VoidIn)

WEB_DIR = Path(__file__).resolve().parent.parent / "web"
VERSION = "0.2.0"


@asynccontextmanager
async def lifespan(app: FastAPI):
    db.init_db()
    yield


app = FastAPI(title="MaalCheck", version=VERSION, lifespan=lifespan)


# Everything the page loads comes from this origin; nothing inline, nothing framed.
CSP = ("default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data: blob:; "
       "connect-src 'self'; manifest-src 'self'; worker-src 'self'; font-src 'self'; "
       "object-src 'none'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'")


@app.middleware("http")
async def _security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers.setdefault("Content-Security-Policy", CSP)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("Referrer-Policy", "no-referrer")
    response.headers.setdefault("Permissions-Policy", "microphone=(self), camera=(), geolocation=()")
    return response


@app.middleware("http")
async def _gate(request: Request, call_next):
    """With MAALCHECK_PIN set, the API needs the session cookie."""
    path = request.url.path
    if (auth.required() and path.startswith("/api/") and path not in auth.PUBLIC_PATHS
            and not path.startswith(auth.PUBLIC_PREFIXES)):
        if not auth.valid(request.cookies.get(auth.COOKIE)):
            return JSONResponse(status_code=401, content={"error": "login required", "login": True})
    return await call_next(request)


@app.exception_handler(db.DbError)
async def _db_error(_: Request, exc: db.DbError):
    return JSONResponse(status_code=exc.status, content={"error": exc.message, **exc.extra})


def _actor(x_actor: Optional[str]) -> str:
    # The web app sends the name URL-encoded (headers cannot carry Devanagari).
    name = re.sub(r"[^\w .@\-\u0900-\u097F]", "", unquote(x_actor or "storekeeper"))[:40].strip()
    return name or "storekeeper"


# --- login (only meaningful when MAALCHECK_PIN is set) ----------------------
def _who(request: Request) -> str:
    return request.client.host if request.client else "unknown"


@app.get("/api/session")
def session(request: Request):
    return {"auth_required": auth.required(),
            "authed": (not auth.required()) or auth.valid(request.cookies.get(auth.COOKIE))}


@app.post("/api/login")
def login(req: LoginIn, request: Request):
    if not auth.required():
        return {"auth_required": False, "authed": True}
    who = _who(request)
    if auth.locked(who):
        return JSONResponse(status_code=429, content={"error": "too many wrong PINs; wait a minute"})
    if not auth.check_pin(req.pin):
        auth.record_failure(who)
        return JSONResponse(status_code=401, content={"error": "wrong PIN"})
    auth.clear(who)
    resp = JSONResponse({"auth_required": True, "authed": True})
    secure = request.url.scheme == "https" or request.headers.get("x-forwarded-proto") == "https"
    resp.set_cookie(auth.COOKIE, auth.token(), max_age=auth.SESSION_SECONDS, httponly=True,
                    samesite="lax", secure=secure)
    return resp


@app.post("/api/logout")
def logout():
    resp = JSONResponse({"authed": False})
    resp.delete_cookie(auth.COOKIE)
    return resp


# --- health ----------------------------------------------------------------
@app.get("/api/health")
@app.get("/healthz")
@app.get("/health")
def health():
    # Cheap on purpose: hosts ping this every few seconds. The full log walk is
    # GET /api/audit/verify; each receipt checks its own events when it is shown.
    with db.read() as conn:
        n = conn.execute("SELECT COUNT(*) FROM event").fetchone()[0]
    return {"status": "ok", "version": VERSION, "audit_events": n}


# --- deliveries, suppliers, items -----------------------------------------
@app.get("/api/deliveries")
def deliveries():
    with db.read() as conn:
        return db.list_challans(conn)


@app.get("/api/challan/{challan_id}")
def challan(challan_id: int):
    with db.read() as conn:
        data = db.get_challan(conn, challan_id)
    if not data:
        raise db.NotFound("challan not found", challan_id=challan_id)
    return data


@app.post("/api/deliveries", status_code=201)
def create_delivery(req: ChallanIn, x_actor: Optional[str] = Header(None)):
    with db.tx() as conn:
        return service.create_challan(conn, req, _actor(x_actor))


@app.post("/api/deliveries/import", status_code=201)
async def import_deliveries(request: Request, x_actor: Optional[str] = Header(None)):
    declared = request.headers.get("content-length")
    if declared and declared.isdigit() and int(declared) > service.MAX_CSV_BYTES:
        raise db.DbError("CSV is larger than 1 MB")
    body = bytearray()
    async for chunk in request.stream():          # never hold more than the limit in memory
        body += chunk
        if len(body) > service.MAX_CSV_BYTES:
            raise db.DbError("CSV is larger than 1 MB")
    try:
        text = bytes(body).decode("utf-8")
    except UnicodeDecodeError:
        raise db.DbError("CSV must be UTF-8 text")
    with db.tx() as conn:
        return service.import_csv(conn, text, _actor(x_actor))


@app.get("/api/suppliers")
def suppliers():
    with db.read() as conn:
        return db.list_suppliers(conn)


@app.post("/api/suppliers", status_code=201)
def create_supplier(req: SupplierIn, x_actor: Optional[str] = Header(None)):
    with db.tx() as conn:
        return service.create_supplier(conn, req, _actor(x_actor))


@app.get("/api/items")
def items():
    with db.read() as conn:
        return db.list_items(conn)


@app.post("/api/items", status_code=201)
def save_item(req: ItemIn, x_actor: Optional[str] = Header(None)):
    canonical = db.slugify(req.canonical or req.label)
    if not canonical:
        raise db.DbError("item needs a name")
    with db.tx() as conn:
        return db.upsert_item(conn, canonical, req.label, req.unit, req.aliases, _actor(x_actor))


# --- receiving -------------------------------------------------------------
@app.post("/api/receipt/start")
def start(req: StartIn, x_actor: Optional[str] = Header(None)):
    with db.tx() as conn:
        return service.start(conn, req.challan_id, _actor(x_actor))


@app.get("/api/receipt/{receipt_id}")
def receipt(receipt_id: int):
    with db.read() as conn:
        return service.receipt_state(conn, receipt_id)


@app.post("/api/receipt/{receipt_id}/line")
def add_line(receipt_id: int, req: LineIn, x_actor: Optional[str] = Header(None)):
    with db.tx() as conn:
        return service.add_line(conn, receipt_id, req, _actor(x_actor))


@app.post("/api/receipt/{receipt_id}/resolve")
def resolve(receipt_id: int, req: ResolveIn, x_actor: Optional[str] = Header(None)):
    with db.tx() as conn:
        return service.resolve(conn, receipt_id, req, _actor(x_actor))


@app.post("/api/receipt/{receipt_id}/correct")
def correct(receipt_id: int, req: CorrectIn, x_actor: Optional[str] = Header(None)):
    with db.tx() as conn:
        return service.correct(conn, receipt_id, req, _actor(x_actor))


@app.post("/api/receipt/{receipt_id}/void")
def void(receipt_id: int, req: VoidIn, x_actor: Optional[str] = Header(None)):
    with db.tx() as conn:
        return service.void(conn, receipt_id, req, _actor(x_actor))


@app.post("/api/receipt/{receipt_id}/finalize")
def finalize(receipt_id: int, req: FinalizeIn, x_actor: Optional[str] = Header(None)):
    with db.tx() as conn:
        return service.finalize(conn, receipt_id, req, _actor(x_actor))


@app.post("/api/receipt/{receipt_id}/objection")
def objection(receipt_id: int, req: FinalizeIn, x_actor: Optional[str] = Header(None)):
    with db.tx() as conn:
        return service.set_objection_reason(conn, receipt_id, req.reason, _actor(x_actor))


@app.get("/api/receipt/{receipt_id}/result")
def result(receipt_id: int):
    with db.read() as conn:
        return service.build_result(conn, receipt_id)


@app.get("/api/receipt/{receipt_id}/export.csv")
def export_csv(receipt_id: int):
    with db.read() as conn:
        res = service.build_result(conn, receipt_id)
        rec = db.get_receipt(conn, receipt_id)
        codes = {l["id"]: l["item"] for l in db.get_challan(conn, rec["challan_id"])["lines"]}
    return Response(
        content=exports.grn_csv(res, codes), media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{res["grn_no"]}.csv"'})


@app.get("/api/receipt/{receipt_id}/note.txt")
def export_note(receipt_id: int):
    with db.read() as conn:
        res = service.build_result(conn, receipt_id)
    return PlainTextResponse(res["note_text"])


@app.get("/api/receipt/{receipt_id}/audit")
def receipt_audit(receipt_id: int):
    with db.read() as conn:
        if db.get_receipt(conn, receipt_id) is None:
            raise db.NotFound("receipt not found", receipt_id=receipt_id)
        return {"events": audit.events_for(conn, receipt_id), "chain": audit.verify(conn)}


@app.get("/api/verify/{code}")
def verify_code(code: str):
    """Public: lets the other side check a receipt's code. Reveals no quantities."""
    with db.read() as conn:
        return service.verify_code(conn, code)


@app.get("/api/export/utterances.json")
def export_utterances():
    with db.read() as conn:
        return service.export_utterances(conn)


@app.delete("/api/aliases/{alias}")
def remove_alias(alias: str, x_actor: Optional[str] = Header(None)):
    with db.tx() as conn:
        db.remove_alias(conn, alias, _actor(x_actor))
    return {"removed": alias}


@app.get("/api/audit/verify")
def audit_verify():
    with db.read() as conn:
        return audit.verify(conn)


@app.get("/api/metrics")
def metrics():
    with db.read() as conn:
        return service.metrics(conn)


# --- static web page (mounted last so /api/* wins) -------------------------
class RevalidatedStatic(StaticFiles):
    """Static files with Cache-Control: no-cache, so browsers (and the service
    worker's network-first fetch) revalidate instead of guessing freshness."""

    async def get_response(self, path, scope):
        response = await super().get_response(path, scope)
        response.headers["Cache-Control"] = "no-cache"
        return response


@app.get("/")
def index():
    return FileResponse(str(WEB_DIR / "index.html"), headers={"Cache-Control": "no-cache"})


app.mount("/", RevalidatedStatic(directory=str(WEB_DIR), html=True), name="web")
