from fastapi import FastAPI, Query, Response
from pydantic import BaseModel, Field
from typing import Optional
import math

app = FastAPI(title="LearnHub Online Courses")

# ─────────────────────────────────────────────
#  DATA
# ─────────────────────────────────────────────

courses = [
    {"id": 1, "title": "Python for Beginners",       "instructor": "Amit Sharma",   "category": "Web Dev",      "level": "Beginner",     "price": 999,  "seats_left": 10},
    {"id": 2, "title": "Django REST Framework",       "instructor": "Priya Nair",    "category": "Web Dev",      "level": "Intermediate", "price": 1499, "seats_left": 5},
    {"id": 3, "title": "Machine Learning A-Z",        "instructor": "Rahul Verma",   "category": "Data Science", "level": "Advanced",     "price": 1999, "seats_left": 3},
    {"id": 4, "title": "UI/UX Design Fundamentals",  "instructor": "Sneha Iyer",    "category": "Design",       "level": "Beginner",     "price": 799,  "seats_left": 15},
    {"id": 5, "title": "Docker & Kubernetes",         "instructor": "Karan Mehta",   "category": "DevOps",       "level": "Advanced",     "price": 1799, "seats_left": 7},
    {"id": 6, "title": "React JS Complete Guide",     "instructor": "Amit Sharma",   "category": "Web Dev",      "level": "Intermediate", "price": 0,    "seats_left": 50},
]

enrollments = []
enrollment_counter = 1

wishlist = []


# ─────────────────────────────────────────────
#  HELPER FUNCTIONS  (Day 3)
# ─────────────────────────────────────────────

def find_course(course_id: int):
    for c in courses:
        if c["id"] == course_id:
            return c
    return None


def calculate_enrollment_fee(price: int, seats_left: int, coupon_code: str) -> dict:
    """
    Rules:
      - seats_left > 5  → 10 % early-bird discount
      - coupon STUDENT20 → 20 % off (applied after early-bird)
      - coupon FLAT500   → ₹500 flat off (applied after early-bird)
    Returns a dict with all breakdown info.
    """
    original_price = price
    early_bird_discount = 0
    coupon_discount = 0

    # Early-bird discount
    if seats_left > 5:
        early_bird_discount = round(price * 0.10)
        price -= early_bird_discount

    # Coupon discount
    if coupon_code == "STUDENT20":
        coupon_discount = round(price * 0.20)
        price -= coupon_discount
    elif coupon_code == "FLAT500":
        coupon_discount = min(500, price)   # can't go below 0
        price -= coupon_discount

    final_fee = max(price, 0)

    return {
        "original_price": original_price,
        "early_bird_discount": early_bird_discount,
        "coupon_discount": coupon_discount,
        "final_fee": final_fee,
    }


def filter_courses_logic(
    courses_list: list,
    category: Optional[str],
    level: Optional[str],
    max_price: Optional[int],
    has_seats: Optional[bool],
) -> list:
    result = courses_list[:]
    if category is not None:
        result = [c for c in result if c["category"].lower() == category.lower()]
    if level is not None:
        result = [c for c in result if c["level"].lower() == level.lower()]
    if max_price is not None:
        result = [c for c in result if c["price"] <= max_price]
    if has_seats is not None:
        if has_seats:
            result = [c for c in result if c["seats_left"] > 0]
        else:
            result = [c for c in result if c["seats_left"] == 0]
    return result


# ─────────────────────────────────────────────
#  PYDANTIC MODELS  (Day 2)
# ─────────────────────────────────────────────

class EnrollRequest(BaseModel):
    student_name: str = Field(..., min_length=2)
    course_id: int = Field(..., gt=0)
    email: str = Field(..., min_length=5)
    payment_method: str = "card"
    coupon_code: str = ""
    gift_enrollment: bool = False
    recipient_name: str = ""


class NewCourse(BaseModel):
    title: str = Field(..., min_length=2)
    instructor: str = Field(..., min_length=2)
    category: str = Field(..., min_length=2)
    level: str = Field(..., min_length=2)
    price: int = Field(..., ge=0)
    seats_left: int = Field(..., gt=0)


# ─────────────────────────────────────────────
#  Q1 — Home Route  (Day 1)
# ─────────────────────────────────────────────

@app.get("/")
def home():
    return {"message": "Welcome to LearnHub Online Courses"}


# ─────────────────────────────────────────────
#  Q2 — GET /courses  (Day 1)
# ─────────────────────────────────────────────

@app.get("/courses")
def get_all_courses():
    total_seats = sum(c["seats_left"] for c in courses)
    return {
        "total": len(courses),
        "total_seats_available": total_seats,
        "courses": courses,
    }


# ─────────────────────────────────────────────
#  Q5 — GET /courses/summary  (Day 1) — FIXED route above /{id}
# ─────────────────────────────────────────────

@app.get("/courses/summary")
def courses_summary():
    free_count = sum(1 for c in courses if c["price"] == 0)
    most_expensive = max(courses, key=lambda c: c["price"])
    total_seats = sum(c["seats_left"] for c in courses)
    category_count = {}
    for c in courses:
        category_count[c["category"]] = category_count.get(c["category"], 0) + 1
    return {
        "total_courses": len(courses),
        "free_courses_count": free_count,
        "most_expensive_course": most_expensive["title"],
        "most_expensive_price": most_expensive["price"],
        "total_seats_across_all_courses": total_seats,
        "count_by_category": category_count,
    }


# ─────────────────────────────────────────────
#  Q10 — GET /courses/filter  (Day 3)
# ─────────────────────────────────────────────

@app.get("/courses/filter")
def filter_courses(
    category: Optional[str] = Query(None),
    level: Optional[str] = Query(None),
    max_price: Optional[int] = Query(None),
    has_seats: Optional[bool] = Query(None),
):
    result = filter_courses_logic(courses, category, level, max_price, has_seats)
    return {"total": len(result), "courses": result}


# ─────────────────────────────────────────────
#  Q16 — GET /courses/search  (Day 6)
# ─────────────────────────────────────────────

@app.get("/courses/search")
def search_courses(keyword: str = Query(...)):
    kw = keyword.lower()
    result = [
        c for c in courses
        if kw in c["title"].lower()
        or kw in c["instructor"].lower()
        or kw in c["category"].lower()
    ]
    if not result:
        return {"message": f"No courses found matching '{keyword}'", "total_found": 0, "courses": []}
    return {"total_found": len(result), "courses": result}


# ─────────────────────────────────────────────
#  Q17 — GET /courses/sort  (Day 6)
# ─────────────────────────────────────────────

@app.get("/courses/sort")
def sort_courses(
    sort_by: str = Query(default="price"),
    order: str = Query(default="asc"),
):
    valid_sort_by = ["price", "title", "seats_left"]
    valid_order = ["asc", "desc"]

    if sort_by not in valid_sort_by:
        return {"error": f"Invalid sort_by '{sort_by}'. Choose from {valid_sort_by}"}
    if order not in valid_order:
        return {"error": f"Invalid order '{order}'. Choose 'asc' or 'desc'"}

    reverse = order == "desc"
    sorted_courses = sorted(courses, key=lambda c: c[sort_by], reverse=reverse)
    return {
        "sort_by": sort_by,
        "order": order,
        "total": len(sorted_courses),
        "courses": sorted_courses,
    }


# ─────────────────────────────────────────────
#  Q18 — GET /courses/page  (Day 6)
# ─────────────────────────────────────────────

@app.get("/courses/page")
def paginate_courses(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=3, ge=1, le=10),
):
    total = len(courses)
    total_pages = math.ceil(total / limit)
    start = (page - 1) * limit
    items = courses[start: start + limit]
    return {
        "page": page,
        "limit": limit,
        "total": total,
        "total_pages": total_pages,
        "courses": items,
    }


# ─────────────────────────────────────────────
#  Q20 — GET /courses/browse  (Day 6 + Day 3)
# ─────────────────────────────────────────────

@app.get("/courses/browse")
def browse_courses(
    keyword: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    level: Optional[str] = Query(None),
    max_price: Optional[int] = Query(None),
    sort_by: str = Query(default="price"),
    order: str = Query(default="asc"),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=4, ge=1, le=10),
):
    valid_sort_by = ["price", "title", "seats_left"]
    valid_order = ["asc", "desc"]
    if sort_by not in valid_sort_by:
        return {"error": f"Invalid sort_by. Choose from {valid_sort_by}"}
    if order not in valid_order:
        return {"error": "Invalid order. Choose 'asc' or 'desc'"}

    # Step 1 — keyword search
    result = courses[:]
    if keyword is not None:
        kw = keyword.lower()
        result = [
            c for c in result
            if kw in c["title"].lower()
            or kw in c["instructor"].lower()
            or kw in c["category"].lower()
        ]

    # Step 2 — category / level / price / seats filters
    result = filter_courses_logic(result, category, level, max_price, None)

    # Step 3 — sort
    reverse = order == "desc"
    result = sorted(result, key=lambda c: c[sort_by], reverse=reverse)

    # Step 4 — paginate
    total = len(result)
    total_pages = math.ceil(total / limit) if total > 0 else 1
    start = (page - 1) * limit
    items = result[start: start + limit]

    return {
        "keyword": keyword,
        "category": category,
        "level": level,
        "max_price": max_price,
        "sort_by": sort_by,
        "order": order,
        "page": page,
        "limit": limit,
        "total": total,
        "total_pages": total_pages,
        "courses": items,
    }


# ─────────────────────────────────────────────
#  Q3 — GET /courses/{course_id}  (Day 1)
# ─────────────────────────────────────────────

@app.get("/courses/{course_id}")
def get_course(course_id: int):
    course = find_course(course_id)
    if not course:
        return {"error": "Course not found"}
    return course


# ─────────────────────────────────────────────
#  Q4 — GET /enrollments  (Day 1)
# ─────────────────────────────────────────────

@app.get("/enrollments")
def get_all_enrollments():
    return {"total": len(enrollments), "enrollments": enrollments}


# ─────────────────────────────────────────────
#  Q19 — GET /enrollments/search  /sort  /page  (Day 6)
#  FIXED routes — must be above /enrollments/{id} if added
# ─────────────────────────────────────────────

@app.get("/enrollments/search")
def search_enrollments(student_name: str = Query(...)):
    result = [
        e for e in enrollments
        if student_name.lower() in e["student_name"].lower()
    ]
    return {"total_found": len(result), "enrollments": result}


@app.get("/enrollments/sort")
def sort_enrollments(
    sort_by: str = Query(default="final_fee"),
    order: str = Query(default="asc"),
):
    valid_sort = ["final_fee"]
    if sort_by not in valid_sort:
        return {"error": f"Invalid sort_by. Choose from {valid_sort}"}
    if order not in ["asc", "desc"]:
        return {"error": "Invalid order. Choose 'asc' or 'desc'"}
    reverse = order == "desc"
    sorted_e = sorted(enrollments, key=lambda e: e[sort_by], reverse=reverse)
    return {"sort_by": sort_by, "order": order, "total": len(sorted_e), "enrollments": sorted_e}


@app.get("/enrollments/page")
def paginate_enrollments(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=5, ge=1, le=20),
):
    total = len(enrollments)
    total_pages = math.ceil(total / limit) if total > 0 else 1
    start = (page - 1) * limit
    items = enrollments[start: start + limit]
    return {
        "page": page, "limit": limit,
        "total": total, "total_pages": total_pages,
        "enrollments": items,
    }


# ─────────────────────────────────────────────
#  Q8 — POST /enrollments  (Day 2 + Day 3)
# ─────────────────────────────────────────────

@app.post("/enrollments")
def create_enrollment(data: EnrollRequest, response: Response):
    global enrollment_counter

    # Q9 — gift enrollment validation
    if data.gift_enrollment and not data.recipient_name.strip():
        return {"error": "recipient_name is required when gift_enrollment is True"}

    course = find_course(data.course_id)
    if not course:
        return {"error": "Course not found"}

    if course["seats_left"] <= 0:
        return {"error": "No seats available for this course"}

    fee_info = calculate_enrollment_fee(course["price"], course["seats_left"], data.coupon_code)

    # Reduce seat count
    course["seats_left"] -= 1

    enrollment = {
        "enrollment_id": enrollment_counter,
        "student_name": data.student_name,
        "email": data.email,
        "course_id": course["id"],
        "course_title": course["title"],
        "instructor": course["instructor"],
        "payment_method": data.payment_method,
        "coupon_code": data.coupon_code,
        "original_price": fee_info["original_price"],
        "early_bird_discount": fee_info["early_bird_discount"],
        "coupon_discount": fee_info["coupon_discount"],
        "final_fee": fee_info["final_fee"],
        "gift_enrollment": data.gift_enrollment,
        "recipient_name": data.recipient_name if data.gift_enrollment else None,
    }

    enrollments.append(enrollment)
    enrollment_counter += 1
    response.status_code = 201
    return enrollment


# ─────────────────────────────────────────────
#  Q11 — POST /courses  (Day 4)
# ─────────────────────────────────────────────

@app.post("/courses")
def add_course(data: NewCourse, response: Response):
    # Reject duplicate title (case-insensitive)
    for c in courses:
        if c["title"].lower() == data.title.lower():
            return {"error": f"Course with title '{data.title}' already exists"}

    new_id = max(c["id"] for c in courses) + 1
    new_course = {
        "id": new_id,
        "title": data.title,
        "instructor": data.instructor,
        "category": data.category,
        "level": data.level,
        "price": data.price,
        "seats_left": data.seats_left,
    }
    courses.append(new_course)
    response.status_code = 201
    return new_course


# ─────────────────────────────────────────────
#  Q12 — PUT /courses/{course_id}  (Day 4)
# ─────────────────────────────────────────────

@app.put("/courses/{course_id}")
def update_course(
    course_id: int,
    price: Optional[int] = Query(None),
    seats_left: Optional[int] = Query(None),
):
    course = find_course(course_id)
    if not course:
        return {"error": "Course not found", "status": 404}

    if price is not None:
        course["price"] = price
    if seats_left is not None:
        course["seats_left"] = seats_left

    return {"message": "Course updated", "course": course}


# ─────────────────────────────────────────────
#  Q13 — DELETE /courses/{course_id}  (Day 4)
# ─────────────────────────────────────────────

@app.delete("/courses/{course_id}")
def delete_course(course_id: int):
    course = find_course(course_id)
    if not course:
        return {"error": "Course not found", "status": 404}

    # Check if any enrollment references this course
    for e in enrollments:
        if e["course_id"] == course_id:
            return {"error": "Cannot delete course — enrolled students exist"}

    courses.remove(course)
    return {"message": f"Course '{course['title']}' deleted successfully"}


# ─────────────────────────────────────────────
#  Q14 — Wishlist: POST /wishlist/add  GET /wishlist  (Day 5)
# ─────────────────────────────────────────────

@app.get("/wishlist")
def get_wishlist():
    total_value = sum(find_course(w["course_id"])["price"] for w in wishlist if find_course(w["course_id"]))
    return {
        "total_items": len(wishlist),
        "total_wishlist_value": total_value,
        "wishlist": wishlist,
    }


@app.post("/wishlist/add")
def add_to_wishlist(
    student_name: str = Query(...),
    course_id: int = Query(...),
):
    course = find_course(course_id)
    if not course:
        return {"error": "Course not found"}

    # No duplicate same student + course combo
    for w in wishlist:
        if w["student_name"].lower() == student_name.lower() and w["course_id"] == course_id:
            return {"error": f"'{course['title']}' is already in {student_name}'s wishlist"}

    item = {
        "student_name": student_name,
        "course_id": course_id,
        "course_title": course["title"],
        "price": course["price"],
    }
    wishlist.append(item)
    return {"message": "Added to wishlist", "item": item}


# ─────────────────────────────────────────────
#  Q15 — DELETE /wishlist/remove  POST /wishlist/enroll-all  (Day 5)
# ─────────────────────────────────────────────

@app.delete("/wishlist/remove/{course_id}")
def remove_from_wishlist(course_id: int, student_name: str = Query(...)):
    for w in wishlist:
        if w["student_name"].lower() == student_name.lower() and w["course_id"] == course_id:
            wishlist.remove(w)
            return {"message": f"Removed course {course_id} from {student_name}'s wishlist"}
    return {"error": "Item not found in wishlist"}


class WishlistEnrollRequest(BaseModel):
    student_name: str = Field(..., min_length=2)
    payment_method: str = "card"


@app.post("/wishlist/enroll-all")
def enroll_all_from_wishlist(data: WishlistEnrollRequest, response: Response):
    global enrollment_counter

    student_items = [
        w for w in wishlist
        if w["student_name"].lower() == data.student_name.lower()
    ]

    if not student_items:
        return {"error": f"No wishlist items found for student '{data.student_name}'"}

    confirmed_enrollments = []
    errors = []
    grand_total = 0

    for item in student_items:
        course = find_course(item["course_id"])
        if not course:
            errors.append({"course_id": item["course_id"], "error": "Course not found"})
            continue
        if course["seats_left"] <= 0:
            errors.append({"course_title": course["title"], "error": "No seats available"})
            continue

        fee_info = calculate_enrollment_fee(course["price"], course["seats_left"], "")
        course["seats_left"] -= 1

        enrollment = {
            "enrollment_id": enrollment_counter,
            "student_name": data.student_name,
            "course_id": course["id"],
            "course_title": course["title"],
            "instructor": course["instructor"],
            "payment_method": data.payment_method,
            "final_fee": fee_info["final_fee"],
        }
        enrollments.append(enrollment)
        enrollment_counter += 1
        grand_total += fee_info["final_fee"]
        confirmed_enrollments.append(enrollment)

    # Remove enrolled items from wishlist
    for item in student_items:
        if item in wishlist:
            wishlist.remove(item)

    response.status_code = 201
    return {
        "total_enrolled": len(confirmed_enrollments),
        "grand_total": grand_total,
        "enrollments": confirmed_enrollments,
        "errors": errors,
    }
