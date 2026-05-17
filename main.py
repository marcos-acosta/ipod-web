import re
from typing import Annotated

import psycopg2
from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

DB_PARAMS = {"dbname": "postgres", "host": "localhost"}

RATING_FIELDS = [
    ("storage", "Storage", "can it store a lot of data?"),
    ("availability", "Availability", "does it have good uptime?"),
    ("consistency", "Consistency", "will you get out the same data you put in?"),
    ("read_speed", "Read Speed", "how fast are reads?"),
    ("write_speed", "Write Speed", "how fast are writes?"),
]

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


def get_conn():
    return psycopg2.connect(**DB_PARAMS)


def slugify(s: str) -> str:
    return re.sub(r"\s+", "-", s.strip()).lower()


def fetch_registrations(limit: int | None = None):
    query = """SELECT name, db_name, short_description, storage, availability,
                      consistency, read_speed, write_speed, will_present, logged_at
               FROM dbs ORDER BY logged_at DESC"""
    if limit is not None:
        query += f" LIMIT {limit}"
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute(query)
        cols = [d[0] for d in cur.description]
        return [dict(zip(cols, row)) for row in cur.fetchall()]


def render_index(request: Request, error: str | None = None, success: bool = False):
    return templates.TemplateResponse(
        request,
        "index.html",
        {
            "rows": fetch_registrations(),
            "rating_fields": RATING_FIELDS,
            "error": error,
            "success": success,
        },
    )


@app.get("/", response_class=HTMLResponse)
async def index(request: Request, success: bool = False):
    return render_index(request, success=success)


@app.post("/register")
async def register(
    request: Request,
    name: Annotated[str, Form()],
    db_name: Annotated[str, Form()],
    short_description: Annotated[str, Form()],
    storage: Annotated[int, Form(ge=0, le=10)],
    availability: Annotated[int, Form(ge=0, le=10)],
    consistency: Annotated[int, Form(ge=0, le=10)],
    read_speed: Annotated[int, Form(ge=0, le=10)],
    write_speed: Annotated[int, Form(ge=0, le=10)],
    will_present: Annotated[bool, Form()] = False,
    on_website: Annotated[bool, Form()] = False,
):
    row_id = f"{slugify(name)}:{slugify(db_name)}"
    try:
        with get_conn() as conn, conn.cursor() as cur:
            cur.execute(
                """INSERT INTO dbs
                   (id, name, db_name, short_description, storage, availability, consistency,
                    read_speed, write_speed, logged_at, will_present, on_website)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, NOW(), %s, %s)""",
                (
                    row_id, name, db_name, short_description,
                    storage, availability, consistency, read_speed, write_speed,
                    will_present, on_website,
                ),
            )
    except psycopg2.errors.UniqueViolation:
        return render_index(
            request,
            error=f"A registration already exists for {name} + {db_name}. Try a different name.",
        )
    return RedirectResponse(url="/?success=true", status_code=303)
