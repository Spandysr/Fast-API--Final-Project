# 🎓 LearnHub — Online Course Platform (FastAPI)

A fully functional FastAPI backend for an online learning platform, built as a final project for the FastAPI Internship at Innomatics Research Labs.

## 🚀 How to Run

```bash
pip install fastapi uvicorn pydantic
uvicorn main:app --reload
```

Open Swagger UI: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

---

## 📋 Features Implemented

| Day | Concept | Endpoints |
|-----|---------|-----------|
| Day 1 | GET APIs + JSON | `GET /`, `/courses`, `/courses/summary`, `/courses/{id}`, `/enrollments` |
| Day 2 | POST + Pydantic | `POST /enrollments`, `POST /courses` |
| Day 3 | Helper Functions + Filter | `find_course()`, `calculate_enrollment_fee()`, `filter_courses_logic()`, `GET /courses/filter` |
| Day 4 | CRUD | `POST /courses`, `PUT /courses/{id}`, `DELETE /courses/{id}` |
| Day 5 | Multi-step Workflow | `POST /wishlist/add` → `DELETE /wishlist/remove` → `POST /wishlist/enroll-all` |
| Day 6 | Search + Sort + Pagination | `GET /courses/search`, `/courses/sort`, `/courses/page`, `/courses/browse` |

---

## 📁 Project Structure

```
fastapi-online-course-platform/
├── main.py
├── requirements.txt
├── README.md
└── screenshots/
    ├── Q1_home_route.png
    ├── Q2_get_all_courses.png
    └── ...
```

---

## 🔑 Key API Endpoints

- `GET /courses/browse` — Combined search + filter + sort + pagination
- `POST /wishlist/enroll-all` — Enroll in all wishlist courses at once
- `POST /enrollments` — Enroll with early-bird discount + coupon codes (`STUDENT20`, `FLAT500`)

---

Built with ❤️ using **FastAPI**, **Pydantic**, and **Python**
