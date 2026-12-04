# FastAPI Reference

Assumes FastAPI 0.100+ and Pydantic v2, which is what `requirements.txt` pins. Code written
for Pydantic v1 (`@validator`, `class Config`) will not run unchanged — this is the most
common stale-tutorial trap.

## 1. Minimal application

```python
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Student API", version="1.0.0")


class StudentIn(BaseModel):
    full_name: str
    programme: str


@app.post("/students", status_code=201)
def create_student(payload: StudentIn) -> dict:
    return {"id": "s1", **payload.model_dump()}
```

Run: `uvicorn module:app --reload` → interactive docs at `/docs`, schema at
`/openapi.json`.

## 2. Parameters

| Kind | Declaration | Example |
|---|---|---|
| Path | `student_id: str` in the path | `/students/{student_id}` |
| Query | `page: int = 1` | `?page=2` |
| Body | `payload: Model` | JSON object |
| Header | `authorization: str = Header(default="")` | `Authorization: ...` |
| Cookie | `session: str = Cookie(default="")` | — |
| Form/file | `UploadFile`, `Form(...)` | multipart |

FastAPI distinguishes them by type and location; `Annotated` is the modern style:

```python
from typing import Annotated
from fastapi import Query

def list_students(page: Annotated[int, Query(ge=1)] = 1,
                  size: Annotated[int, Query(ge=1, le=100)] = 20): ...
```

## 3. Pydantic v2 models

```python
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class StudentIn(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    email: EmailStr
    full_name: str = Field(min_length=2, max_length=120)
    programme: str
    age: int = Field(ge=15, le=100)

    @field_validator("full_name")
    @classmethod
    def no_digits(cls, v: str) -> str:
        if any(ch.isdigit() for ch in v):
            raise ValueError("full_name must not contain digits")
        return v
```

| Feature | Why it matters |
|---|---|
| `extra="forbid"` | blocks mass assignment (`role`, `is_admin`) |
| `Field(ge=, le=, min_length=)` | declarative bounds; appears in OpenAPI |
| `field_validator` | cross-field/business validation with a clear message |
| `model_config = ConfigDict(...)` | v2 replacement for `class Config` |
| `response_model=` | strips fields the caller must not see (e.g. `password_hash`) |

**Separate input and output models.** One model for both is how password hashes leak into
responses.

## 4. Errors

```python
from fastapi import HTTPException
from fastapi.responses import JSONResponse
from fastapi import Request


class DomainError(Exception): ...
class Conflict(DomainError): ...


@app.exception_handler(DomainError)
def handle(request: Request, exc: DomainError) -> JSONResponse:
    code = 409 if isinstance(exc, Conflict) else 400
    return JSONResponse(status_code=code,
                        content={"title": type(exc).__name__, "status": code,
                                 "detail": str(exc), "instance": request.url.path})
```

Map **domain errors once**, at the boundary. Do not raise `HTTPException` from business
logic: it couples your rules to the web framework and makes them untestable without HTTP.

## 5. Dependencies

```python
from fastapi import Depends, Header

def current_user(authorization: str = Header(default="")) -> dict:
    if not authorization.startswith("Bearer "):
        raise HTTPException(401, "missing bearer token")
    return decode_jwt(authorization.removeprefix("Bearer "))


@app.get("/students/me")
def me(user: dict = Depends(current_user)) -> dict:
    return {"student_id": user["sub"], "role": user["role"]}
```

`Depends` gives you: shared logic, per-request resources, test overrides
(`app.dependency_overrides`), and automatic documentation of security schemes. A dependency
that opens a database session must close it — use `yield`:

```python
def get_session():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
```

## 6. Project layout that survives growth

```text
app/
├── main.py            # create_app(), routers, exception handlers
├── config.py          # settings from the environment
├── domain/            # entities, rules, errors (no FastAPI imports)
├── repositories/      # SQL and persistence
├── services/          # use cases
├── api/
│   ├── deps.py
│   └── v1/
│       ├── students.py
│       └── enrolments.py
└── tests/
```

Routers stay thin: validate → call a service → return a response model.

## 7. Database with SQLAlchemy 2.x

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker


class Base(DeclarativeBase):
    pass


class StudentRow(Base):
    __tablename__ = "student"
    student_id: Mapped[str] = mapped_column(primary_key=True)
    full_name: Mapped[str]


engine = create_engine("sqlite+pysqlite:///:memory:", future=True)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)
```

For SQLite tests, use a shared in-memory database with
`poolclass=StaticPool` and `connect_args={"check_same_thread": False}`. For PostgreSQL, put
the URL in an environment variable and never in source.

Migrations: Alembic. Autogenerate is a starting point, not a substitute for reading the
generated script.

## 8. Configuration and secrets

```python
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    database_url: str = "sqlite+pysqlite:///./dev.db"
    jwt_secret: str
    jwt_ttl_seconds: int = 3600
```

No default for `jwt_secret` → the app refuses to start without it. That is the correct
failure mode: a default secret is a production vulnerability that never gets fixed.

## 9. Logging and observability

- Log structured JSON with a request id; propagate it through dependencies.
- Never log passwords, tokens or full request bodies with personal data.
- Add `/healthz` (liveness) and `/readyz` (checks the database).
- Time the slow paths; a middleware that logs p95 per route is cheap and revealing.

## 10. Testing

```python
from fastapi.testclient import TestClient

client = TestClient(app)


def test_missing_token_is_401():
    assert client.get("/students/me").status_code == 401
```

`TestClient` runs sync endpoints in a worker thread — an in-memory SQLite connection needs
`check_same_thread=False`, or use a file/temp database per test.

## 11. Common mistakes

| Mistake | Symptom | Fix |
|---|---|---|
| Pydantic v1 syntax in v2 | `@validator` not found | `field_validator`, `ConfigDict` |
| Returning the ORM object | lazy-load errors, leaked fields | `response_model` |
| Business logic in routers | untestable, duplicated | service layer |
| `HTTPException` in domain | rules tied to HTTP | domain errors + one handler |
| Default JWT secret | forge-able tokens | require env var |
| Blocking calls in `async def` | event loop stalls | use `def` (threadpool) or async driver |
| `datetime.now()` in logic | flaky tests | inject a clock |
| No `Location` on 201 | clients cannot follow | set the header |
