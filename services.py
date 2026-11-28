import hashlib
import json
import re
from database import get_connection

def seed_demo_data():
    from auth import _hash_password
    with get_connection() as conn:
        if conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
            conn.execute("INSERT INTO users(name,email,student_id,password_hash,role) VALUES(?,?,?,?,?)",
                         ("CampusKart Admin", "admin@campuskart.local", "ADMIN001", _hash_password("Campus@123"), "admin"))
            conn.execute("INSERT INTO users(name,email,student_id,password_hash) VALUES(?,?,?,?)",
                         ("Demo Student", "student@campuskart.local", "STU001", _hash_password("Student@123")))
            owner = conn.execute("SELECT id FROM users WHERE email='student@campuskart.local'").fetchone()["id"]
            samples = [
                ("Engineering Mathematics", "B. S. Grewal", "Mathematics", "9788174091956", "Calculus, differential equations, matrices and worked practice problems for engineering students.", "Good", "lend"),
                ("Python Programming", "Reema Thareja", "Computer Science", "9780199480176", "Python fundamentals, functions, data structures, object-oriented programming and practical coding exercises.", "Like New", "lend"),
                ("Database System Concepts", "Silberschatz", "Database Management", "", "Relational databases, SQL queries, normalization, transactions and database design concepts.", "Fair", "sell"),
                ("Computer Networks", "Andrew S. Tanenbaum", "Computer Networks", "", "Network layers, routing, TCP IP, protocols, wireless networks and network security fundamentals.", "Good", "lend")
            ]
            conn.executemany("""INSERT INTO books(owner_id,title,author,subject,isbn,description,condition,listing_type)
                VALUES(?,?,?,?,?,?,?,?)""", [(owner, *s) for s in samples])

def add_book(owner_id, title, author, subject, isbn, description, condition, listing_type):
    with get_connection() as conn:
        conn.execute("""INSERT INTO books(owner_id,title,author,subject,isbn,description,condition,listing_type)
        VALUES(?,?,?,?,?,?,?,?)""", (owner_id, title.strip(), author.strip(), subject.strip(), isbn.strip(),
                                    description.strip(), condition, listing_type))

def get_books(available_only=False):
    sql = """SELECT b.*,u.name owner_name,u.reputation owner_reputation,u.id owner_id
             FROM books b JOIN users u ON u.id=b.owner_id"""
    if available_only:
        sql += " WHERE b.status='available'"
    sql += " ORDER BY b.created_at DESC"
    with get_connection() as conn:
        return [dict(r) for r in conn.execute(sql).fetchall()]

def _tokens(text):
    return set(re.findall(r"[a-z0-9]+", (text or "").lower()))

def _similarity(query, book):
    # Lightweight offline semantic-style retrieval: TF-IDF vectors with cosine similarity.
    # No external API or hosted model is called.
    try:
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.metrics.pairwise import cosine_similarity
        corpus = [query, " ".join(str(book.get(k) or "") for k in ("title","author","subject","description"))]
        matrix = TfidfVectorizer(ngram_range=(1,2), stop_words="english").fit_transform(corpus)
        return float(cosine_similarity(matrix[0:1], matrix[1:2])[0][0])
    except Exception:
        q, d = _tokens(query), _tokens(" ".join(str(book.get(k) or "") for k in ("title","author","subject","description")))
        return len(q & d) / max(1, len(q | d))

def search_books(query="", subject_filter=""):
    books = get_books(available_only=True)
    if subject_filter.strip():
        books = [b for b in books if subject_filter.lower() in (b["subject"] or "").lower()]
    if not query.strip():
        return books
    ranked = [( _similarity(query, b), b) for b in books]
    ranked.sort(key=lambda x: x[0], reverse=True)
    return [b for score, b in ranked if score > 0.01]

def create_request(book_id, requester_id):
    with get_connection() as conn:
        book = conn.execute("SELECT * FROM books WHERE id=?", (book_id,)).fetchone()
        if not book:
            return False, "Book not found."
        if book["owner_id"] == requester_id:
            return False, "You cannot request your own book."
        if book["status"] != "available":
            return False, "This book is not currently available."
        try:
            conn.execute("INSERT INTO borrow_requests(book_id,requester_id) VALUES(?,?)", (book_id, requester_id))
            return True, "Request submitted to the book owner."
        except Exception:
            return False, "You have already requested this book."

def _add_ledger(conn, event_type, book_id, actor_id, details):
    previous = conn.execute("SELECT record_hash FROM ledger ORDER BY id DESC LIMIT 1").fetchone()
    previous_hash = previous["record_hash"] if previous else "GENESIS"
    created = conn.execute("SELECT CURRENT_TIMESTAMP").fetchone()[0]
    payload = {"event": event_type, "book_id": book_id, "actor_id": actor_id,
               "details": details, "previous_hash": previous_hash, "created_at": created}
    record_hash = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()
    conn.execute("""INSERT INTO ledger(event_type,book_id,actor_id,details,previous_hash,record_hash)
                    VALUES(?,?,?,?,?,?)""",
                 (event_type, book_id, actor_id, json.dumps(details), previous_hash, record_hash))

def update_request(request_id, status):
    with get_connection() as conn:
        req = conn.execute("""SELECT r.*,b.owner_id,b.title FROM borrow_requests r
                              JOIN books b ON b.id=r.book_id WHERE r.id=?""", (request_id,)).fetchone()
        if not req or req["status"] != "pending":
            return
        if status == "approved":
            conn.execute("UPDATE borrow_requests SET status='declined',updated_at=CURRENT_TIMESTAMP WHERE book_id=? AND id<>? AND status='pending'",
                         (req["book_id"], request_id))
            conn.execute("UPDATE books SET status='borrowed' WHERE id=?", (req["book_id"],))
            _add_ledger(conn, "loan_approved", req["book_id"], req["requester_id"],
                        {"title": req["title"], "request_id": request_id, "owner_id": req["owner_id"]})
        conn.execute("UPDATE borrow_requests SET status=?,updated_at=CURRENT_TIMESTAMP WHERE id=?", (status, request_id))

def return_book(request_id):
    with get_connection() as conn:
        req = conn.execute("""SELECT r.*,b.title FROM borrow_requests r JOIN books b ON b.id=r.book_id
                              WHERE r.id=? AND r.status='approved'""", (request_id,)).fetchone()
        if not req:
            return
        conn.execute("UPDATE borrow_requests SET status='returned',updated_at=CURRENT_TIMESTAMP WHERE id=?", (request_id,))
        conn.execute("UPDATE books SET status='available' WHERE id=?", (req["book_id"],))
        _add_ledger(conn, "book_returned", req["book_id"], req["requester_id"],
                    {"title": req["title"], "request_id": request_id})
        # Simple prototype reputation adjustment after successful return.
        conn.execute("UPDATE users SET reputation=MIN(5.0,reputation+0.1) WHERE id=?", (req["requester_id"],))

def get_requests(user_id):
    with get_connection() as conn:
        rows = conn.execute("""SELECT r.*,b.title,b.owner_id,owner.name owner_name,requester.name requester_name,
                               r.requester_id FROM borrow_requests r
                               JOIN books b ON b.id=r.book_id
                               JOIN users owner ON owner.id=b.owner_id
                               JOIN users requester ON requester.id=r.requester_id
                               WHERE b.owner_id=? OR r.requester_id=? ORDER BY r.created_at DESC""",
                            (user_id, user_id)).fetchall()
        return [dict(r) for r in rows]

def get_user_books(user_id):
    with get_connection() as conn:
        return [dict(r) for r in conn.execute("SELECT * FROM books WHERE owner_id=? ORDER BY created_at DESC", (user_id,)).fetchall()]

def get_dashboard_stats(user_id):
    with get_connection() as conn:
        available = conn.execute("SELECT COUNT(*) FROM books WHERE status='available'").fetchone()[0]
        listings = conn.execute("SELECT COUNT(*) FROM books WHERE owner_id=?", (user_id,)).fetchone()[0]
        requests = conn.execute("SELECT COUNT(*) FROM borrow_requests WHERE requester_id=? AND status IN ('pending','approved')", (user_id,)).fetchone()[0]
        returned = conn.execute("SELECT COUNT(*) FROM borrow_requests WHERE requester_id=? AND status='returned'", (user_id,)).fetchone()[0]
        return available, listings, requests, returned

def get_ledger():
    with get_connection() as conn:
        rows = conn.execute("""SELECT l.*,b.title book_title,u.name actor_name FROM ledger l
                               JOIN books b ON b.id=l.book_id JOIN users u ON u.id=l.actor_id
                               ORDER BY l.id DESC""").fetchall()
        return [dict(r) for r in rows]

def verify_ledger():
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM ledger ORDER BY id").fetchall()
    previous = "GENESIS"
    for row in rows:
        payload = {"event": row["event_type"], "book_id": row["book_id"], "actor_id": row["actor_id"],
                   "details": json.loads(row["details"]), "previous_hash": previous, "created_at": row["created_at"]}
        expected = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()
        if row["previous_hash"] != previous or row["record_hash"] != expected:
            return False, len(rows), f"Ledger verification failed at record {row['id']}."
        previous = row["record_hash"]
    return True, len(rows), "Ledger verified."

def get_all_users():
    with get_connection() as conn:
        return [dict(r) for r in conn.execute("SELECT id,name,email,role FROM users ORDER BY name").fetchall()]

def set_user_role(user_id, role):
    with get_connection() as conn:
        conn.execute("UPDATE users SET role=? WHERE id=?", (role, user_id))
