from fastapi import FastAPI, HTTPException, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from typing import Optional
import sqlite3
import os

app = FastAPI(title="Student Data Tracker")

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

DB_PATH = "students.db"

# ── DB setup ──────────────────────────────────────────────
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                name      TEXT    NOT NULL,
                email     TEXT    UNIQUE NOT NULL,
                age       INTEGER NOT NULL,
                course    TEXT    NOT NULL,
                grade     TEXT    NOT NULL,
                phone     TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()

init_db()

# ── Pydantic models ───────────────────────────────────────
class StudentCreate(BaseModel):
    name: str
    email: str
    age: int
    course: str
    grade: str
    phone: Optional[str] = None

class StudentUpdate(BaseModel):
    name: Optional[str]
    email: Optional[str]
    age: Optional[int]
    course: Optional[str]
    grade: Optional[str]
    phone: Optional[str]

# ── HTML Routes ───────────────────────────────────────────
@app.get("/", response_class=HTMLResponse)
def index(request: Request, search: str = ""):
    with get_db() as conn:
        if search:
            rows = conn.execute(
                "SELECT * FROM students WHERE name LIKE ? OR course LIKE ? ORDER BY id DESC",
                (f"%{search}%", f"%{search}%")
            ).fetchall()
        else:
            rows = conn.execute("SELECT * FROM students ORDER BY id DESC").fetchall()
        total = conn.execute("SELECT COUNT(*) FROM students").fetchone()[0]
        courses = conn.execute("SELECT DISTINCT course FROM students").fetchall()
    return templates.TemplateResponse("index.html", {
        "request": request,
        "students": rows,
        "total": total,
        "search": search,
        "courses": [c[0] for c in courses]
    })

@app.get("/add", response_class=HTMLResponse)
def add_page(request: Request):
    return templates.TemplateResponse("form.html", {"request": request, "student": None})

@app.post("/add")
def add_student(
    name: str = Form(...), email: str = Form(...), age: int = Form(...),
    course: str = Form(...), grade: str = Form(...), phone: str = Form("")
):
    try:
        with get_db() as conn:
            conn.execute(
                "INSERT INTO students (name, email, age, course, grade, phone) VALUES (?,?,?,?,?,?)",
                (name, email, age, course, grade, phone or None)
            )
            conn.commit()
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=400, detail="Email already exists")
    return RedirectResponse("/", status_code=303)

@app.get("/edit/{student_id}", response_class=HTMLResponse)
def edit_page(request: Request, student_id: int):
    with get_db() as conn:
        student = conn.execute("SELECT * FROM students WHERE id=?", (student_id,)).fetchone()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return templates.TemplateResponse("form.html", {"request": request, "student": dict(student)})

@app.post("/edit/{student_id}")
def edit_student(
    student_id: int,
    name: str = Form(...), email: str = Form(...), age: int = Form(...),
    course: str = Form(...), grade: str = Form(...), phone: str = Form("")
):
    with get_db() as conn:
        conn.execute(
            "UPDATE students SET name=?,email=?,age=?,course=?,grade=?,phone=? WHERE id=?",
            (name, email, age, course, grade, phone or None, student_id)
        )
        conn.commit()
    return RedirectResponse("/", status_code=303)

@app.post("/delete/{student_id}")
def delete_student(student_id: int):
    with get_db() as conn:
        conn.execute("DELETE FROM students WHERE id=?", (student_id,))
        conn.commit()
    return RedirectResponse("/", status_code=303)

# ── REST API endpoints ────────────────────────────────────
@app.get("/api/students")
def api_list():
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM students ORDER BY id DESC").fetchall()
    return [dict(r) for r in rows]

@app.get("/api/students/{student_id}")
def api_get(student_id: int):
    with get_db() as conn:
        row = conn.execute("SELECT * FROM students WHERE id=?", (student_id,)).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Not found")
    return dict(row)

@app.post("/api/students", status_code=201)
def api_create(student: StudentCreate):
    try:
        with get_db() as conn:
            cur = conn.execute(
                "INSERT INTO students (name,email,age,course,grade,phone) VALUES (?,?,?,?,?,?)",
                (student.name, student.email, student.age, student.course, student.grade, student.phone)
            )
            conn.commit()
            return {"id": cur.lastrowid, **student.dict()}
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=400, detail="Email already exists")

@app.delete("/api/students/{student_id}")
def api_delete(student_id: int):
    with get_db() as conn:
        conn.execute("DELETE FROM students WHERE id=?", (student_id,))
        conn.commit()
    return {"message": "Deleted"}
