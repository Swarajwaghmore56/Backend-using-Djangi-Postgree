# 🎓 Student Data Tracker

A full-stack web app to manage student records — built with **FastAPI + SQLite + Jinja2**.

---

## 🚀 Setup & Run

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Start the server
```bash
uvicorn main:app --reload
```

### 3. Open in browser
```
http://127.0.0.1:8000
```

---

## 📁 Project Structure

```
student-tracker/
├── main.py             # FastAPI app (routes + DB logic)
├── students.db         # SQLite database (auto-created)
├── requirements.txt
├── templates/
│   ├── index.html      # Dashboard with student list
│   └── form.html       # Add / Edit student form
└── static/             # (for CSS/JS assets if needed)
```

---

## ✨ Features

| Feature | Details |
|---|---|
| Add Student | Name, Email, Age, Course, Grade, Phone |
| Edit Student | Pre-filled form for quick updates |
| Delete Student | With confirmation prompt |
| Search | Filter by name or course |
| Stats Cards | Total students, courses, Grade-A count |
| REST API | JSON endpoints at `/api/students` |

---

## 🔌 REST API

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/students` | List all students |
| GET | `/api/students/{id}` | Get one student |
| POST | `/api/students` | Create student (JSON body) |
| DELETE | `/api/students/{id}` | Delete student |

### Example POST body
```json
{
  "name": "Ravi Sharma",
  "email": "ravi@example.com",
  "age": 20,
  "course": "Computer Science",
  "grade": "A",
  "phone": "9876543210"
}
```

---

## 📖 API Docs (auto-generated)
FastAPI provides interactive docs at:
- Swagger UI → `http://127.0.0.1:8000/docs`
- ReDoc → `http://127.0.0.1:8000/redoc`
