# ✩░▒▓▆▅▃▂▁ℓιвяαяу мαηαGємєηт ѕуѕтєм▁▂▃▅▆▓▒░✩

# ============================================================
# LIBRARY MANAGEMENT SYSTEM - FastAPI + MongoDB Atlas
# Based on the supplied MongoDB schema and FastAPI task sheet.
#
# What this app does:
#   - Manage books (add, view, update, delete, search)
#   - Manage members (add, view)
#   - Issue a book to a member and return it (with late penalty)
#   - Show available books and currently issued books
#
# Install:
#   pip install fastapi uvicorn pymongo certifi
#   (EmailStr also needs: pip install email-validator)
#
# Run:
#   uvicorn library_management:app --reload
#
# Open:
#   http://127.0.0.1:8000/docs   <- interactive Swagger page to test every API
# ============================================================

# ---- Standard library imports ----
from datetime import datetime, timedelta, timezone  # date/time handling (UTC)
from decimal import Decimal                          # exact numbers for money (penalty)

# ---- Third-party imports ----
import certifi                                       # trusted SSL certificates for Atlas
from bson import ObjectId                            # MongoDB's unique ID type
from bson.decimal128 import Decimal128               # MongoDB's decimal (money) type
from fastapi import FastAPI, HTTPException           # web framework + error responses
from pydantic import BaseModel, EmailStr, Field      # request body validation
from pymongo import MongoClient, ASCENDING           # MongoDB driver + index direction
from pymongo.errors import DuplicateKeyError, PyMongoError  # database error types


# Create the FastAPI application (title shows up on the /docs page)
app = FastAPI(title="Library Management System")


# ------------------------------------------------------------
# 1. MONGODB ATLAS CONNECTION
# ------------------------------------------------------------
# Your uploaded todo_mongo.py contains a hidden password placeholder:
# replace <db_password> with your actual MongoDB Atlas database password.
# Do not share your password publicly.
MONGO_URL = (
    "mongodb+srv://saranyaofficework2026_db_user:"
    "mongodb123@cluster0.7hgk3qm.mongodb.net/"
)

# Connect to Atlas. tlsCAFile makes the secure (TLS) connection work reliably;
# serverSelectionTimeoutMS = give up after 10 seconds if the server can't be reached.
client = MongoClient(
    MONGO_URL,
    tlsCAFile=certifi.where(),
    serverSelectionTimeoutMS=10000
)

# Select the database (created automatically on first write)
db = client["library_management"]

# Three collections (like tables):
books_collection = db["books"]          # every book and its copy counts
members_collection = db["members"]      # library members
issues_collection = db["book_issues"]   # one record per book loan (issue/return)


# ------------------------------------------------------------
# 2. CREATE INDEXES
# ------------------------------------------------------------
# Indexes make searches faster and enforce uniqueness.
# Index creation is safe to repeat when the application starts.

# ISBN must be unique; "sparse" lets many books have no ISBN at all.
books_collection.create_index(
    [("isbn", ASCENDING)], unique=True, sparse=True
)
books_collection.create_index([("title", ASCENDING)])           # faster title search
members_collection.create_index([("email", ASCENDING)], unique=True)  # no duplicate emails

# Speed up common issue-record lookups
issues_collection.create_index([("book_id", ASCENDING), ("status", ASCENDING)])
issues_collection.create_index([("member_id", ASCENDING), ("status", ASCENDING)])
issues_collection.create_index([("due_date", ASCENDING), ("status", ASCENDING)])


# ------------------------------------------------------------
# 3. PYDANTIC MODELS
# ------------------------------------------------------------
# These define the JSON the API accepts. FastAPI validates the data
# automatically and returns an error if something is missing or wrong.

class Book(BaseModel):
    title: str
    author: str
    isbn: str | None = None              # optional
    publisher: str | None = None         # optional
    publication_year: int | None = None  # optional
    total_copies: int = Field(ge=0)      # must be 0 or more
    available_copies: int | None = None  # optional; defaults to total_copies when adding


class Member(BaseModel):
    full_name: str
    email: EmailStr                      # must be a valid email address
    phone: str | None = None
    address: str | None = None


class IssueBook(BaseModel):
    member_id: str                       # who is borrowing the book
    due_date: datetime | None = None     # optional; default is 14 days from today


class ReturnBook(BaseModel):
    # No request fields are required. The return date is recorded automatically.
    pass


# ------------------------------------------------------------
# 4. HELPER FUNCTIONS
# ------------------------------------------------------------
def object_id(value: str) -> ObjectId:
    """Convert a string to MongoDB ObjectId or return HTTP 400."""
    if not ObjectId.is_valid(value):
        raise HTTPException(status_code=400, detail="Invalid ID format")
    return ObjectId(value)


def serialize_document(document):
    """Convert MongoDB values into JSON-friendly values."""
    # MongoDB types (ObjectId, datetime, Decimal128) can't be sent as JSON directly,
    # so each one is converted to a string or number first.
    if document is None:
        return None

    result = {}
    for key, value in document.items():
        if isinstance(value, ObjectId):
            result[key] = str(value)                       # ObjectId -> text
        elif isinstance(value, datetime):
            result[key] = value.isoformat()                # date -> ISO text
        elif isinstance(value, Decimal128):
            result[key] = float(value.to_decimal())        # Decimal128 -> number
        else:
            result[key] = value                            # everything else unchanged
    return result


def get_book_or_404(book_id: str):
    """Find a book by ID, or return HTTP 404 if it doesn't exist."""
    book = books_collection.find_one({"_id": object_id(book_id)})
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return book


def get_member_or_404(member_id: str):
    """Find a member by ID, or return HTTP 404 if it doesn't exist."""
    member = members_collection.find_one({"_id": object_id(member_id)})
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")
    return member


# ------------------------------------------------------------
# 5. HOME ROUTE
# ------------------------------------------------------------
# Simple welcome message to confirm the API is running.
@app.get("/")
def home():
    return {"message": "Library Management System with FastAPI and MongoDB"}


# ============================================================
# 6. MEMBER APIs
# These endpoints are included because book_issues needs member_id.
# ============================================================

# POST /members - Register a new member
@app.post("/members", status_code=201)
def add_member(member: Member):
    data = member.model_dump()                         # model -> dictionary
    data["created_at"] = datetime.now(timezone.utc)    # record when the member joined

    try:
        result = members_collection.insert_one(data)
    except DuplicateKeyError:
        # The unique email index rejected a repeated email
        raise HTTPException(status_code=400, detail="Email already exists")

    # Read the saved record back so the response includes the generated _id
    saved = members_collection.find_one({"_id": result.inserted_id})
    return {"message": "Member added successfully", "data": serialize_document(saved)}


# GET /members - List all members
@app.get("/members")
def get_all_members():
    members = [serialize_document(x) for x in members_collection.find()]
    return {"count": len(members), "data": members}


# GET /members/{member_id} - Get one member by ID
@app.get("/members/{member_id}")
def get_member(member_id: str):
    member = get_member_or_404(member_id)
    return serialize_document(member)


# ============================================================
# 7. BOOK APIs
# ============================================================

# POST /books - Add new book
@app.post("/books", status_code=201)
def add_book(book: Book):
    data = book.model_dump()

    # If available copies weren't given, assume every copy is on the shelf.
    if data["available_copies"] is None:
        data["available_copies"] = data["total_copies"]

    # Validation: copy counts must make sense
    if data["available_copies"] < 0:
        raise HTTPException(status_code=400, detail="Available copies cannot be negative")

    if data["available_copies"] > data["total_copies"]:
        raise HTTPException(
            status_code=400,
            detail="Available copies cannot exceed total copies"
        )

    data["created_at"] = datetime.now(timezone.utc)

    try:
        result = books_collection.insert_one(data)
    except DuplicateKeyError:
        # The unique ISBN index rejected a repeated ISBN
        raise HTTPException(status_code=400, detail="ISBN already exists")

    saved = books_collection.find_one({"_id": result.inserted_id})
    return {"message": "Book added successfully", "data": serialize_document(saved)}


# GET /books - Get all books
@app.get("/books")
def get_all_books():
    books = [serialize_document(x) for x in books_collection.find()]
    return {"count": len(books), "data": books}


# GET /books/{id} - Get book by ID
@app.get("/books/{book_id}")
def get_book(book_id: str):
    return serialize_document(get_book_or_404(book_id))


# PUT /books/{id} - Update book details
@app.put("/books/{book_id}")
def update_book(book_id: str, updated_book: Book):
    book = get_book_or_404(book_id)    # 404 if the book doesn't exist
    data = updated_book.model_dump()

    # Do not allow the number of available copies to exceed total copies.
    if data["available_copies"] is None:
        # Keep the number of copies currently on loan unchanged:
        # new available = new total - copies already issued.
        currently_issued = book["total_copies"] - book["available_copies"]
        data["available_copies"] = data["total_copies"] - currently_issued

    if data["total_copies"] < 0 or data["available_copies"] < 0:
        raise HTTPException(status_code=400, detail="Copy counts cannot be negative")

    if data["available_copies"] > data["total_copies"]:
        raise HTTPException(
            status_code=400,
            detail="Available copies cannot exceed total copies"
        )

    try:
        # $set overwrites only the fields supplied in `data`
        books_collection.update_one(
            {"_id": object_id(book_id)},
            {"$set": data}
        )
    except DuplicateKeyError:
        raise HTTPException(status_code=400, detail="ISBN already exists")

    return {"message": "Book updated successfully"}


# DELETE /books/{id} - Delete book
@app.delete("/books/{book_id}")
def delete_book(book_id: str):
    book = get_book_or_404(book_id)

    # Safety check: a book that is currently on loan must not be deleted.
    active_issue = issues_collection.find_one({
        "book_id": book["_id"],
        "returned_at": None
    })
    if active_issue:
        raise HTTPException(
            status_code=400,
            detail="Cannot delete a book while it has an active issue"
        )

    books_collection.delete_one({"_id": book["_id"]})
    return {"message": "Book deleted successfully"}


# ============================================================
# 8. ISSUE BOOK
# POST /issue-book/{id}
# Flow: validate book & member -> reduce available copies ->
#       validate due date -> create the issue record.
# ============================================================
@app.post("/issue-book/{book_id}", status_code=201)
def issue_book(book_id: str, request: IssueBook):
    book_oid = object_id(book_id)
    member_oid = object_id(request.member_id)

    # Both the book and the member must exist
    if not books_collection.find_one({"_id": book_oid}):
        raise HTTPException(status_code=404, detail="Book not found")

    if not members_collection.find_one({"_id": member_oid}):
        raise HTTPException(status_code=404, detail="Member not found")

    # Atomically decrement only if at least one copy is available.
    # Doing the check and the decrement in one step prevents two people
    # from borrowing the last copy at the same time.
    updated_book = books_collection.find_one_and_update(
        {"_id": book_oid, "available_copies": {"$gt": 0}},
        {"$inc": {"available_copies": -1}},
        return_document=True
    )

    if not updated_book:
        raise HTTPException(status_code=400, detail="No copies available")

    # Issue date = now; due date = given date, or 14 days from now by default
    issue_date = datetime.now(timezone.utc)
    due_date = request.due_date or (issue_date + timedelta(days=14))

    # Treat a due date without timezone info as UTC
    if due_date.tzinfo is None:
        due_date = due_date.replace(tzinfo=timezone.utc)

    if due_date <= issue_date:
        # Restore the copy if the supplied due date is invalid.
        books_collection.update_one({"_id": book_oid}, {"$inc": {"available_copies": 1}})
        raise HTTPException(status_code=400, detail="Due date must be after issue date")

    # The loan record stored in the book_issues collection
    issue_data = {
        "book_id": book_oid,
        "member_id": member_oid,
        "issue_date": issue_date,
        "due_date": due_date,
        "penalty_amount": Decimal128("0"),   # no penalty until returned late
        "returned_at": None,                 # None = still on loan
        "status": "ISSUED"
    }

    try:
        result = issues_collection.insert_one(issue_data)
    except PyMongoError:
        # Compensating update if the issue record could not be inserted.
        books_collection.update_one({"_id": book_oid}, {"$inc": {"available_copies": 1}})
        raise HTTPException(status_code=500, detail="Could not create issue record")

    saved = issues_collection.find_one({"_id": result.inserted_id})
    return {"message": "Book issued successfully", "data": serialize_document(saved)}


# ============================================================
# 9. RETURN BOOK
# POST /return-book/{id}
# Here {id} is the book issue/transaction ID (NOT the book ID).
# Flow: find the issue -> calculate penalty -> mark returned ->
#       give the copy back to the book's available count.
# ============================================================
@app.post("/return-book/{issue_id}")
def return_book(issue_id: str, request: ReturnBook):
    issue_oid = object_id(issue_id)

    issue = issues_collection.find_one({"_id": issue_oid})
    if not issue:
        raise HTTPException(status_code=404, detail="Issue record not found")

    # A book can only be returned once
    if issue.get("returned_at") is not None or issue.get("status") == "RETURNED":
        raise HTTPException(status_code=400, detail="Book has already been returned")

    returned_at = datetime.now(timezone.utc)    # return date is recorded automatically
    due_date = issue["due_date"]

    # MongoDB may give back dates without timezone info; treat them as UTC
    if due_date.tzinfo is None:
        due_date = due_date.replace(tzinfo=timezone.utc)

    # Late return = flat penalty of 50.00; on-time return = no penalty
    penalty = Decimal("50.00") if returned_at > due_date else Decimal("0.00")

    # Update only if this issue is still active, preventing a second return.
    result = issues_collection.update_one(
        {"_id": issue_oid, "returned_at": None},
        {
            "$set": {
                "returned_at": returned_at,
                "status": "RETURNED",
                "penalty_amount": Decimal128(str(penalty))
            }
        }
    )

    # If nothing changed, someone else already returned it in the meantime
    if result.modified_count == 0:
        raise HTTPException(status_code=400, detail="Book has already been returned")

    # Put the copy back on the shelf
    books_collection.update_one(
        {"_id": issue["book_id"]},
        {"$inc": {"available_copies": 1}}
    )

    updated_issue = issues_collection.find_one({"_id": issue_oid})
    return {
        "message": "Book returned successfully",
        "penalty_amount": float(penalty),
        "data": serialize_document(updated_issue)
    }


# ============================================================
# 10. AVAILABLE BOOKS
# GET /available-books
# Returns only books that have at least one copy on the shelf.
# ============================================================
@app.get("/available-books")
def get_available_books():
    books = [
        serialize_document(x)
        for x in books_collection.find({"available_copies": {"$gt": 0}})
    ]
    return {"count": len(books), "data": books}


# ============================================================
# 11. ISSUED BOOKS
# GET /issued-books
# Includes currently active loans. Overdue active loans are labelled
# OVERDUE in the response without changing their stored status.
# ============================================================
@app.get("/issued-books")
def get_issued_books():
    now = datetime.now(timezone.utc)
    issues = []

    # Active loans are those not yet returned
    for issue in issues_collection.find({"returned_at": None}):
        # Label as OVERDUE only in the response (the database value stays "ISSUED")
        issue["status"] = "OVERDUE" if issue["due_date"] < now else "ISSUED"

        # Attach the full book and member details to each loan
        issue["book"] = books_collection.find_one({"_id": issue["book_id"]})
        issue["member"] = members_collection.find_one({"_id": issue["member_id"]})

        # Convert the nested documents, then the loan itself, to JSON-friendly form
        issue["book"] = serialize_document(issue["book"])
        issue["member"] = serialize_document(issue["member"])
        issues.append(serialize_document(issue))

    return {"count": len(issues), "data": issues}


# ============================================================
# 12. SEARCH BOOK BY TITLE
# GET /search-book/{title}
# Case-insensitive "contains" search, e.g. "harry" finds "Harry Potter".
# ============================================================
@app.get("/search-book/{title}")
def search_book(title: str):
    books = [
        serialize_document(x)
        for x in books_collection.find({
            "title": {"$regex": title, "$options": "i"}   # "i" = ignore upper/lower case
        })
    ]
    return {"count": len(books), "data": books}


# ------------------------------------------------------------
# 13. OPTIONAL: CHECK DATABASE CONNECTION
# ------------------------------------------------------------
# GET /db-status - Quick health check; "ping" confirms Atlas is reachable.
@app.get("/db-status")
def database_status():
    try:
        client.admin.command("ping")
        return {"database": "connected", "name": "library_management"}
    except PyMongoError:
        raise HTTPException(status_code=503, detail="MongoDB connection failed")
