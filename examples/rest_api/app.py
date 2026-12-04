"""A small but correct REST API for courses, used by Module 07.

Run with:  uvicorn examples.rest_api.app:app --reload
Then open:  http://127.0.0.1:8000/docs

It demonstrates: resource URLs, correct status codes (201 + Location, 404, 409, 422),
problem+json errors, a bounded page size, and conditional requests with ETag.
Storage is in memory: restarting clears it, which is deliberate for a teaching example.
"""

from __future__ import annotations

import hashlib
import uuid
from typing import Annotated

from fastapi import FastAPI, Header, HTTPException, Query, Request, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

app = FastAPI(title="Course Catalogue API", version="1.0.0")

COURSES: dict[str, dict] = {}


class CourseIn(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    code: str = Field(min_length=2, max_length=12, pattern=r"^[A-Z]{2,4}[0-9]{3}$")
    title: str = Field(min_length=2, max_length=120)
    credits: int = Field(ge=1, le=12)


class CourseOut(CourseIn):
    id: str


class Problem(BaseModel):
    type: str
    title: str
    status: int
    detail: str
    instance: str


def problem(request: Request, status: int, title: str, detail: str) -> JSONResponse:
    body = Problem(
        type=f"https://api.example.edu/problems/{title.lower().replace(' ', '-')}",
        title=title,
        status=status,
        detail=detail,
        instance=request.url.path,
    )
    return JSONResponse(status_code=status, content=body.model_dump(),
                        media_type="application/problem+json")


def etag_for(course: dict) -> str:
    raw = f"{course['id']}:{course['code']}:{course['title']}:{course['credits']}"
    return '"' + hashlib.sha256(raw.encode()).hexdigest()[:16] + '"'


@app.get("/healthz", include_in_schema=False)
def healthz() -> dict:
    return {"status": "ok"}


@app.get("/api/v1/courses", response_model=list[CourseOut])
def list_courses(
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> list[dict]:
    start = (page - 1) * page_size
    return list(COURSES.values())[start : start + page_size]


@app.post("/api/v1/courses", status_code=201, response_model=CourseOut,
          responses={409: {"model": Problem}, 422: {"model": Problem}})
def create_course(payload: CourseIn, request: Request, response: Response) -> dict:
    if any(c["code"] == payload.code for c in COURSES.values()):
        raise HTTPException(status_code=409, detail=f"course {payload.code} already exists")
    course = {"id": uuid.uuid4().hex[:12], **payload.model_dump()}
    COURSES[course["id"]] = course
    response.headers["Location"] = f"/api/v1/courses/{course['id']}"
    return course


@app.get("/api/v1/courses/{course_id}", response_model=CourseOut,
         responses={304: {"description": "Not modified"}, 404: {"model": Problem}})
def get_course(course_id: str, response: Response,
               if_none_match: Annotated[str | None, Header()] = None):
    course = COURSES.get(course_id)
    if course is None:
        raise HTTPException(status_code=404, detail=f"no course {course_id}")
    tag = etag_for(course)
    if if_none_match == tag:
        return Response(status_code=304, headers={"ETag": tag})
    response.headers["ETag"] = tag
    return course


@app.delete("/api/v1/courses/{course_id}", status_code=204,
            responses={404: {"model": Problem}})
def delete_course(course_id: str) -> Response:
    if COURSES.pop(course_id, None) is None:
        raise HTTPException(status_code=404, detail=f"no course {course_id}")
    return Response(status_code=204)


@app.exception_handler(HTTPException)
def http_error(request: Request, exc: HTTPException) -> JSONResponse:
    """One error shape for the whole API: RFC 9457 problem details."""
    return problem(request, exc.status_code, _TITLES.get(exc.status_code, "Error"),
                   str(exc.detail))


_TITLES = {400: "Bad Request", 401: "Unauthorized", 403: "Forbidden", 404: "Not Found",
           409: "Conflict", 422: "Unprocessable Content"}
