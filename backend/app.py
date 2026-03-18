import base64
import hashlib
import json
import os
import sqlite3
from datetime import timedelta
from functools import wraps

import numpy as np
from flask import Flask, g, jsonify, request
from flask_cors import CORS
from flask_jwt_extended import (
    JWTManager,
    create_access_token,
    get_jwt_identity,
    jwt_required,
)

# ── App setup ─────────────────────────────────────────────────────────────────
app = Flask(__name__)
app.config["JWT_SECRET_KEY"] = os.environ.get(
    "JWT_SECRET_KEY", "vu-oes-secret-2026-change-in-prod"
)
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(hours=8)

CORS(app, origins=["http://localhost:5173"], supports_credentials=True)
jwt = JWTManager(app)

DB_PATH = os.path.join(os.path.dirname(__file__), "oes.db")
FRAMES_DIR = os.path.join(os.path.dirname(__file__), "captured_frames")
os.makedirs(FRAMES_DIR, exist_ok=True)


# ── Database ──────────────────────────────────────────────────────────────────
def get_db():
    if "db" not in g:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        g.db = conn
    return g.db


@app.teardown_appcontext
def close_db(exc=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                name            TEXT    NOT NULL,
                email           TEXT    UNIQUE NOT NULL,
                password_hash   TEXT    NOT NULL,
                role            TEXT    NOT NULL DEFAULT 'student',
                reg_number      TEXT,
                face_embedding  TEXT,
                profile_photo   TEXT,
                created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS exams (
                id               INTEGER PRIMARY KEY AUTOINCREMENT,
                title            TEXT    NOT NULL,
                course_code      TEXT,
                description      TEXT,
                duration_minutes INTEGER NOT NULL DEFAULT 60,
                created_by       INTEGER,
                start_time       DATETIME,
                end_time         DATETIME,
                status           TEXT    NOT NULL DEFAULT 'draft',
                created_at       TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (created_by) REFERENCES users(id)
            );

            CREATE TABLE IF NOT EXISTS questions (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                exam_id       INTEGER NOT NULL,
                question_text TEXT    NOT NULL,
                option_a      TEXT,
                option_b      TEXT,
                option_c      TEXT,
                option_d      TEXT,
                correct_answer TEXT,
                marks         INTEGER NOT NULL DEFAULT 1,
                FOREIGN KEY (exam_id) REFERENCES exams(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS exam_sessions (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id   INTEGER NOT NULL,
                exam_id      INTEGER NOT NULL,
                started_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                submitted_at TIMESTAMP,
                score        REAL,
                status       TEXT NOT NULL DEFAULT 'active',
                FOREIGN KEY (student_id) REFERENCES users(id),
                FOREIGN KEY (exam_id)   REFERENCES exams(id)
            );

            CREATE TABLE IF NOT EXISTS student_answers (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id      INTEGER NOT NULL,
                exam_id         INTEGER NOT NULL,
                question_id     INTEGER NOT NULL,
                selected_answer TEXT,
                submitted_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(student_id, exam_id, question_id),
                FOREIGN KEY (student_id)  REFERENCES users(id),
                FOREIGN KEY (exam_id)     REFERENCES exams(id),
                FOREIGN KEY (question_id) REFERENCES questions(id)
            );

            CREATE TABLE IF NOT EXISTS proctor_logs (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id   INTEGER NOT NULL,
                exam_id      INTEGER NOT NULL,
                timestamp    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                verified     INTEGER   NOT NULL DEFAULT 0,
                distance     REAL,
                flag_reason  TEXT,
                frame_path   TEXT,
                FOREIGN KEY (student_id) REFERENCES users(id),
                FOREIGN KEY (exam_id)    REFERENCES exams(id)
            );
            """
        )
    print(f"✓ Database initialised at {DB_PATH}")


# ── Helpers ───────────────────────────────────────────────────────────────────
def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


def row_to_dict(row):
    return dict(row) if row else None


def rows_to_list(rows):
    return [dict(r) for r in rows]


def require_role(*roles):
    """Decorator: must be used AFTER @jwt_required()."""

    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            user_id = get_jwt_identity()
            user = (
                get_db()
                .execute("SELECT role FROM users WHERE id = ?", (user_id,))
                .fetchone()
            )
            if not user or user["role"] not in roles:
                return jsonify({"error": "Insufficient permissions"}), 403
            return fn(*args, **kwargs)

        return wrapper

    return decorator


def cosine_distance(a, b):
    a, b = np.array(a), np.array(b)
    denom = np.linalg.norm(a) * np.linalg.norm(b)
    if denom == 0:
        return 1.0
    return float(1.0 - np.dot(a, b) / denom)


def decode_base64_image(b64_string: str):
    """Return (numpy_array, tmp_path) from a base64 image string."""
    import cv2

    if "," in b64_string:
        b64_string = b64_string.split(",", 1)[1]
    img_bytes = base64.b64decode(b64_string)
    np_arr = np.frombuffer(img_bytes, np.uint8)
    frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
    return frame


# ═══════════════════════════════════════════════════════════════════════════════
# AUTH ROUTES
# ═══════════════════════════════════════════════════════════════════════════════


@app.route("/api/auth/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    role = data.get("role", "student")
    reg_number = (data.get("reg_number") or "").strip()

    if not name or not email or not password:
        return jsonify({"error": "Name, email and password are required"}), 400

    if role not in ("student", "lecturer", "admin"):
        role = "student"

    try:
        db = get_db()
        db.execute(
            "INSERT INTO users (name, email, password_hash, role, reg_number) VALUES (?, ?, ?, ?, ?)",
            (name, email, hash_password(password), role, reg_number),
        )
        db.commit()
        return jsonify({"message": "Account created successfully"}), 201
    except sqlite3.IntegrityError:
        return jsonify({"error": "Email is already registered"}), 409


@app.route("/api/auth/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not email or not password:
        return jsonify({"error": "Email and password are required"}), 400

    db = get_db()
    user = db.execute(
        "SELECT * FROM users WHERE email = ? AND password_hash = ?",
        (email, hash_password(password)),
    ).fetchone()

    if not user:
        return jsonify({"error": "Invalid email or password"}), 401

    token = create_access_token(identity=str(user["id"]))
    return jsonify(
        {
            "token": token,
            "user": {
                "id": user["id"],
                "name": user["name"],
                "email": user["email"],
                "role": user["role"],
                "reg_number": user["reg_number"] or "",
                "has_face": user["face_embedding"] is not None,
            },
        }
    )


@app.route("/api/auth/me", methods=["GET"])
@jwt_required()
def get_me():
    user_id = get_jwt_identity()
    user = get_db().execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    if not user:
        return jsonify({"error": "User not found"}), 404
    return jsonify(
        {
            "id": user["id"],
            "name": user["name"],
            "email": user["email"],
            "role": user["role"],
            "reg_number": user["reg_number"] or "",
            "has_face": user["face_embedding"] is not None,
        }
    )


# ═══════════════════════════════════════════════════════════════════════════════
# FACE ROUTES
# ═══════════════════════════════════════════════════════════════════════════════


@app.route("/api/face/register", methods=["POST"])
@jwt_required()
def register_face():
    user_id = get_jwt_identity()
    data = request.get_json(silent=True) or {}
    image = data.get("image")

    if not image:
        return jsonify({"error": "No image provided"}), 400

    try:
        import cv2
        from deepface import DeepFace

        frame = decode_base64_image(image)
        if frame is None:
            return jsonify({"error": "Could not decode image"}), 400

        tmp_path = os.path.join(FRAMES_DIR, f"reg_{user_id}.jpg")
        cv2.imwrite(tmp_path, frame)

        result = DeepFace.represent(
            img_path=tmp_path,
            model_name="Facenet",
            detector_backend="opencv",
            enforce_detection=True,
        )
        embedding = result[0]["embedding"]

        db = get_db()
        db.execute(
            "UPDATE users SET face_embedding = ? WHERE id = ?",
            (json.dumps(embedding), user_id),
        )
        db.commit()
        os.remove(tmp_path)

        return jsonify({"message": "Face registered successfully"})

    except Exception as e:
        return jsonify({"error": f"Face registration failed: {str(e)}"}), 400


@app.route("/api/face/status", methods=["GET"])
@jwt_required()
def face_status():
    user_id = get_jwt_identity()
    user = (
        get_db()
        .execute("SELECT face_embedding FROM users WHERE id = ?", (user_id,))
        .fetchone()
    )
    return jsonify({"has_face": bool(user and user["face_embedding"])})


# ═══════════════════════════════════════════════════════════════════════════════
# EXAM ROUTES
# ═══════════════════════════════════════════════════════════════════════════════


@app.route("/api/exams", methods=["GET"])
@jwt_required()
def get_exams():
    user_id = get_jwt_identity()
    db = get_db()
    user = db.execute("SELECT role FROM users WHERE id = ?", (user_id,)).fetchone()

    if user["role"] in ("lecturer", "admin"):
        if user["role"] == "admin":
            exams = db.execute(
                """
                SELECT e.*, u.name AS creator_name
                FROM exams e
                LEFT JOIN users u ON e.created_by = u.id
                ORDER BY e.created_at DESC
                """
            ).fetchall()
        else:
            exams = db.execute(
                """
                SELECT e.*, u.name AS creator_name
                FROM exams e
                LEFT JOIN users u ON e.created_by = u.id
                WHERE e.created_by = ?
                ORDER BY e.created_at DESC
                """,
                (user_id,),
            ).fetchall()
    else:
        exams = db.execute(
            """
            SELECT e.*, u.name AS creator_name
            FROM exams e
            LEFT JOIN users u ON e.created_by = u.id
            WHERE e.status = 'active'
            ORDER BY e.start_time ASC
            """
        ).fetchall()

    return jsonify(rows_to_list(exams))


@app.route("/api/exams", methods=["POST"])
@jwt_required()
@require_role("lecturer", "admin")
def create_exam():
    user_id = get_jwt_identity()
    data = request.get_json(silent=True) or {}

    title = (data.get("title") or "").strip()
    course_code = (data.get("course_code") or "").strip()
    description = (data.get("description") or "").strip()
    duration_minutes = int(data.get("duration_minutes", 60))
    start_time = data.get("start_time")
    end_time = data.get("end_time")
    status = data.get("status", "draft")

    if not title:
        return jsonify({"error": "Exam title is required"}), 400

    db = get_db()
    cur = db.execute(
        """
        INSERT INTO exams
            (title, course_code, description, duration_minutes, created_by,
             start_time, end_time, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            title,
            course_code,
            description,
            duration_minutes,
            user_id,
            start_time,
            end_time,
            status,
        ),
    )
    db.commit()
    return jsonify({"id": cur.lastrowid, "message": "Exam created"}), 201


@app.route("/api/exams/<int:exam_id>", methods=["GET"])
@jwt_required()
def get_exam(exam_id):
    user_id = get_jwt_identity()
    db = get_db()
    user = db.execute("SELECT role FROM users WHERE id = ?", (user_id,)).fetchone()
    exam = db.execute("SELECT * FROM exams WHERE id = ?", (exam_id,)).fetchone()

    if not exam:
        return jsonify({"error": "Exam not found"}), 404

    questions = db.execute(
        "SELECT * FROM questions WHERE exam_id = ? ORDER BY id", (exam_id,)
    ).fetchall()

    exam_dict = dict(exam)
    q_list = []
    for q in questions:
        qd = dict(q)
        if user["role"] == "student":
            qd.pop("correct_answer", None)
        q_list.append(qd)
    exam_dict["questions"] = q_list
    return jsonify(exam_dict)


@app.route("/api/exams/<int:exam_id>", methods=["PUT"])
@jwt_required()
def update_exam(exam_id):
    user_id = get_jwt_identity()
    db = get_db()
    user = db.execute("SELECT role FROM users WHERE id = ?", (user_id,)).fetchone()
    exam = db.execute("SELECT * FROM exams WHERE id = ?", (exam_id,)).fetchone()

    if not exam:
        return jsonify({"error": "Exam not found"}), 404
    if str(exam["created_by"]) != str(user_id) and user["role"] != "admin":
        return jsonify({"error": "Unauthorized"}), 403

    data = request.get_json(silent=True) or {}
    fields = {}
    for key in (
        "title",
        "course_code",
        "description",
        "duration_minutes",
        "start_time",
        "end_time",
        "status",
    ):
        if key in data:
            fields[key] = data[key]

    if not fields:
        return jsonify({"message": "Nothing to update"})

    set_clause = ", ".join(f"{k} = ?" for k in fields)
    db.execute(
        f"UPDATE exams SET {set_clause} WHERE id = ?",
        list(fields.values()) + [exam_id],
    )
    db.commit()
    return jsonify({"message": "Exam updated"})


@app.route("/api/exams/<int:exam_id>", methods=["DELETE"])
@jwt_required()
def delete_exam(exam_id):
    user_id = get_jwt_identity()
    db = get_db()
    user = db.execute("SELECT role FROM users WHERE id = ?", (user_id,)).fetchone()
    exam = db.execute("SELECT * FROM exams WHERE id = ?", (exam_id,)).fetchone()

    if not exam:
        return jsonify({"error": "Exam not found"}), 404
    if str(exam["created_by"]) != str(user_id) and user["role"] != "admin":
        return jsonify({"error": "Unauthorized"}), 403

    db.execute("DELETE FROM exams WHERE id = ?", (exam_id,))
    db.commit()
    return jsonify({"message": "Exam deleted"})


@app.route("/api/exams/<int:exam_id>/status", methods=["PUT"])
@jwt_required()
def update_exam_status(exam_id):
    user_id = get_jwt_identity()
    db = get_db()
    user = db.execute("SELECT role FROM users WHERE id = ?", (user_id,)).fetchone()
    exam = db.execute(
        "SELECT created_by FROM exams WHERE id = ?", (exam_id,)
    ).fetchone()

    if not exam:
        return jsonify({"error": "Exam not found"}), 404
    if str(exam["created_by"]) != str(user_id) and user["role"] != "admin":
        return jsonify({"error": "Unauthorized"}), 403

    data = request.get_json(silent=True) or {}
    status = data.get("status")
    if status not in ("draft", "active", "closed"):
        return jsonify({"error": "Invalid status. Use draft, active, or closed"}), 400

    db.execute("UPDATE exams SET status = ? WHERE id = ?", (status, exam_id))
    db.commit()
    return jsonify({"message": f"Exam status updated to {status}"})


# ── Questions ──────────────────────────────────────────────────────────────────


@app.route("/api/exams/<int:exam_id>/questions", methods=["POST"])
@jwt_required()
def add_question(exam_id):
    user_id = get_jwt_identity()
    db = get_db()
    user = db.execute("SELECT role FROM users WHERE id = ?", (user_id,)).fetchone()
    exam = db.execute(
        "SELECT created_by FROM exams WHERE id = ?", (exam_id,)
    ).fetchone()

    if not exam:
        return jsonify({"error": "Exam not found"}), 404
    if str(exam["created_by"]) != str(user_id) and user["role"] != "admin":
        return jsonify({"error": "Unauthorized"}), 403

    data = request.get_json(silent=True) or {}
    question_text = (data.get("question_text") or "").strip()
    correct_answer = (data.get("correct_answer") or "").strip().upper()

    if not question_text:
        return jsonify({"error": "question_text is required"}), 400

    cur = db.execute(
        """
        INSERT INTO questions
            (exam_id, question_text, option_a, option_b, option_c, option_d,
             correct_answer, marks)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            exam_id,
            question_text,
            data.get("option_a", ""),
            data.get("option_b", ""),
            data.get("option_c", ""),
            data.get("option_d", ""),
            correct_answer,
            int(data.get("marks", 1)),
        ),
    )
    db.commit()
    return jsonify({"id": cur.lastrowid, "message": "Question added"}), 201


@app.route("/api/exams/<int:exam_id>/questions/<int:q_id>", methods=["PUT"])
@jwt_required()
def update_question(exam_id, q_id):
    user_id = get_jwt_identity()
    db = get_db()
    user = db.execute("SELECT role FROM users WHERE id = ?", (user_id,)).fetchone()
    exam = db.execute(
        "SELECT created_by FROM exams WHERE id = ?", (exam_id,)
    ).fetchone()

    if not exam:
        return jsonify({"error": "Exam not found"}), 404
    if str(exam["created_by"]) != str(user_id) and user["role"] != "admin":
        return jsonify({"error": "Unauthorized"}), 403

    data = request.get_json(silent=True) or {}
    fields = {}
    for key in (
        "question_text",
        "option_a",
        "option_b",
        "option_c",
        "option_d",
        "correct_answer",
        "marks",
    ):
        if key in data:
            fields[key] = data[key]

    if fields:
        set_clause = ", ".join(f"{k} = ?" for k in fields)
        db.execute(
            f"UPDATE questions SET {set_clause} WHERE id = ? AND exam_id = ?",
            list(fields.values()) + [q_id, exam_id],
        )
        db.commit()

    return jsonify({"message": "Question updated"})


@app.route("/api/exams/<int:exam_id>/questions/<int:q_id>", methods=["DELETE"])
@jwt_required()
def delete_question(exam_id, q_id):
    user_id = get_jwt_identity()
    db = get_db()
    user = db.execute("SELECT role FROM users WHERE id = ?", (user_id,)).fetchone()
    exam = db.execute(
        "SELECT created_by FROM exams WHERE id = ?", (exam_id,)
    ).fetchone()

    if not exam:
        return jsonify({"error": "Exam not found"}), 404
    if str(exam["created_by"]) != str(user_id) and user["role"] != "admin":
        return jsonify({"error": "Unauthorized"}), 403

    db.execute("DELETE FROM questions WHERE id = ? AND exam_id = ?", (q_id, exam_id))
    db.commit()
    return jsonify({"message": "Question deleted"})


# ── Exam session ───────────────────────────────────────────────────────────────


@app.route("/api/exams/<int:exam_id>/start", methods=["POST"])
@jwt_required()
def start_exam(exam_id):
    user_id = get_jwt_identity()
    db = get_db()

    exam = db.execute("SELECT * FROM exams WHERE id = ?", (exam_id,)).fetchone()
    if not exam:
        return jsonify({"error": "Exam not found"}), 404
    if exam["status"] != "active":
        return jsonify({"error": "This exam is not currently active"}), 400

    existing = db.execute(
        "SELECT id FROM exam_sessions WHERE student_id = ? AND exam_id = ? AND status = 'active'",
        (user_id, exam_id),
    ).fetchone()
    if existing:
        return jsonify(
            {"session_id": existing["id"], "message": "Resuming existing session"}
        )

    already_submitted = db.execute(
        "SELECT id FROM exam_sessions WHERE student_id = ? AND exam_id = ? AND status = 'submitted'",
        (user_id, exam_id),
    ).fetchone()
    if already_submitted:
        return jsonify({"error": "You have already submitted this exam"}), 400

    cur = db.execute(
        "INSERT INTO exam_sessions (student_id, exam_id, status) VALUES (?, ?, 'active')",
        (user_id, exam_id),
    )
    db.commit()
    return jsonify({"session_id": cur.lastrowid, "message": "Exam started"})


@app.route("/api/exams/<int:exam_id>/submit", methods=["POST"])
@jwt_required()
def submit_exam(exam_id):
    user_id = get_jwt_identity()
    db = get_db()
    data = request.get_json(silent=True) or {}
    answers = data.get("answers", {})  # {str(question_id): "A"|"B"|"C"|"D"}

    session = db.execute(
        "SELECT * FROM exam_sessions WHERE student_id = ? AND exam_id = ? AND status = 'active'",
        (user_id, exam_id),
    ).fetchone()
    if not session:
        return jsonify({"error": "No active session found for this exam"}), 400

    # Save each answer
    for q_id_str, answer in answers.items():
        db.execute(
            """
            INSERT INTO student_answers
                (student_id, exam_id, question_id, selected_answer)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(student_id, exam_id, question_id)
            DO UPDATE SET selected_answer = excluded.selected_answer,
                          submitted_at    = CURRENT_TIMESTAMP
            """,
            (user_id, exam_id, int(q_id_str), (answer or "").upper()),
        )

    # Calculate score
    questions = db.execute(
        "SELECT * FROM questions WHERE exam_id = ?", (exam_id,)
    ).fetchall()
    total_marks = sum(q["marks"] for q in questions)
    earned_marks = 0
    for q in questions:
        student_ans = (answers.get(str(q["id"])) or "").upper()
        correct_ans = (q["correct_answer"] or "").upper()
        if student_ans and student_ans == correct_ans:
            earned_marks += q["marks"]

    score = round((earned_marks / total_marks * 100) if total_marks > 0 else 0.0, 2)

    db.execute(
        """
        UPDATE exam_sessions
        SET status = 'submitted', submitted_at = CURRENT_TIMESTAMP, score = ?
        WHERE id = ?
        """,
        (score, session["id"]),
    )
    db.commit()

    return jsonify(
        {
            "score": score,
            "earned_marks": earned_marks,
            "total_marks": total_marks,
            "message": "Exam submitted successfully",
        }
    )


@app.route("/api/results", methods=["GET"])
@jwt_required()
def get_my_results():
    user_id = get_jwt_identity()
    db = get_db()
    results = db.execute(
        """
        SELECT es.*, e.title, e.course_code, e.duration_minutes
        FROM exam_sessions es
        JOIN exams e ON es.exam_id = e.id
        WHERE es.student_id = ? AND es.status = 'submitted'
        ORDER BY es.submitted_at DESC
        """,
        (user_id,),
    ).fetchall()
    return jsonify(rows_to_list(results))


@app.route("/api/exams/<int:exam_id>/results", methods=["GET"])
@jwt_required()
@require_role("lecturer", "admin")
def get_exam_results(exam_id):
    db = get_db()
    results = db.execute(
        """
        SELECT es.*, u.name, u.reg_number, u.email
        FROM exam_sessions es
        JOIN users u ON es.student_id = u.id
        WHERE es.exam_id = ? AND es.status = 'submitted'
        ORDER BY es.score DESC
        """,
        (exam_id,),
    ).fetchall()

    # Attach proctor flag count
    output = []
    for r in results:
        rd = dict(r)
        flags = db.execute(
            "SELECT COUNT(*) AS cnt FROM proctor_logs WHERE student_id = ? AND exam_id = ? AND verified = 0",
            (r["student_id"], exam_id),
        ).fetchone()
        rd["flag_count"] = flags["cnt"] if flags else 0
        output.append(rd)

    return jsonify(output)


# ═══════════════════════════════════════════════════════════════════════════════
# PROCTORING ROUTES
# ═══════════════════════════════════════════════════════════════════════════════


@app.route("/api/proctor/verify", methods=["POST"])
@jwt_required()
def verify_frame():
    user_id = get_jwt_identity()
    data = request.get_json(silent=True) or {}
    exam_id = data.get("exam_id")
    frame_b64 = data.get("frame")

    if not frame_b64:
        return jsonify({"verified": False, "error": "No frame provided"}), 400

    verified = False
    distance = 1.0
    flag_reason = None

    try:
        import cv2
        from deepface import DeepFace

        db = get_db()
        user = db.execute(
            "SELECT face_embedding FROM users WHERE id = ?", (user_id,)
        ).fetchone()

        if not user or not user["face_embedding"]:
            return jsonify(
                {"verified": False, "error": "No face registered for this user"}
            ), 400

        stored_embedding = json.loads(user["face_embedding"])

        # Decode incoming frame
        frame = decode_base64_image(frame_b64)
        if frame is None:
            raise ValueError("Could not decode frame")

        tmp_path = os.path.join(FRAMES_DIR, f"verify_{user_id}_{exam_id}.jpg")
        cv2.imwrite(tmp_path, frame)

        # Get live embedding
        live_result = DeepFace.represent(
            img_path=tmp_path,
            model_name="Facenet",
            detector_backend="opencv",
            enforce_detection=True,
        )
        live_embedding = live_result[0]["embedding"]

        distance = cosine_distance(stored_embedding, live_embedding)
        verified = distance < 0.40
        flag_reason = None if verified else "face_mismatch"

        # Keep frame for audit trail
        final_path = os.path.join(
            FRAMES_DIR, f"audit_{user_id}_{exam_id}_{int(distance * 1000)}.jpg"
        )
        os.rename(tmp_path, final_path)

    except Exception as e:
        verified = False
        distance = 1.0
        flag_reason = "no_face_detected"
        final_path = None

    # Log the event
    db = get_db()
    db.execute(
        """
        INSERT INTO proctor_logs
            (student_id, exam_id, verified, distance, flag_reason, frame_path)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (user_id, exam_id, 1 if verified else 0, distance, flag_reason, final_path),
    )
    db.commit()

    return jsonify(
        {
            "verified": verified,
            "distance": round(distance, 4),
            "flag_reason": flag_reason,
        }
    )


@app.route("/api/proctor/logs/<int:exam_id>", methods=["GET"])
@jwt_required()
@require_role("lecturer", "admin")
def get_proctor_logs(exam_id):
    db = get_db()
    logs = db.execute(
        """
        SELECT pl.*, u.name, u.reg_number
        FROM proctor_logs pl
        JOIN users u ON pl.student_id = u.id
        WHERE pl.exam_id = ?
        ORDER BY pl.timestamp DESC
        """,
        (exam_id,),
    ).fetchall()
    return jsonify(rows_to_list(logs))


@app.route("/api/proctor/summary/<int:exam_id>", methods=["GET"])
@jwt_required()
@require_role("lecturer", "admin")
def get_proctor_summary(exam_id):
    """Per-student flag summary for the monitoring dashboard."""
    db = get_db()
    rows = db.execute(
        """
        SELECT
            pl.student_id,
            u.name,
            u.reg_number,
            COUNT(*)                                          AS total_checks,
            SUM(CASE WHEN pl.verified = 0 THEN 1 ELSE 0 END) AS flag_count,
            MAX(pl.timestamp)                                 AS last_seen,
            MIN(pl.distance)                                  AS best_distance
        FROM proctor_logs pl
        JOIN users u ON pl.student_id = u.id
        WHERE pl.exam_id = ?
        GROUP BY pl.student_id
        ORDER BY flag_count DESC
        """,
        (exam_id,),
    ).fetchall()
    return jsonify(rows_to_list(rows))


# ═══════════════════════════════════════════════════════════════════════════════
# ADMIN ROUTES
# ═══════════════════════════════════════════════════════════════════════════════


@app.route("/api/admin/users", methods=["GET"])
@jwt_required()
@require_role("admin")
def admin_list_users():
    users = (
        get_db()
        .execute(
            "SELECT id, name, email, role, reg_number, created_at, face_embedding FROM users ORDER BY created_at DESC"
        )
        .fetchall()
    )
    result = []
    for u in users:
        ud = dict(u)
        ud["has_face"] = ud.pop("face_embedding") is not None
        result.append(ud)
    return jsonify(result)


@app.route("/api/admin/users/<int:user_id>", methods=["PUT"])
@jwt_required()
@require_role("admin")
def admin_update_user(user_id):
    data = request.get_json(silent=True) or {}
    db = get_db()

    fields = {}
    for key in ("name", "email", "role", "reg_number"):
        if key in data:
            fields[key] = data[key]

    if "password" in data and data["password"]:
        fields["password_hash"] = hash_password(data["password"])

    if not fields:
        return jsonify({"message": "Nothing to update"})

    set_clause = ", ".join(f"{k} = ?" for k in fields)
    db.execute(
        f"UPDATE users SET {set_clause} WHERE id = ?",
        list(fields.values()) + [user_id],
    )
    db.commit()
    return jsonify({"message": "User updated"})


@app.route("/api/admin/users/<int:user_id>", methods=["DELETE"])
@jwt_required()
@require_role("admin")
def admin_delete_user(user_id):
    db = get_db()
    db.execute("DELETE FROM users WHERE id = ?", (user_id,))
    db.commit()
    return jsonify({"message": "User deleted"})


@app.route("/api/admin/stats", methods=["GET"])
@jwt_required()
@require_role("admin")
def admin_stats():
    db = get_db()
    users = db.execute("SELECT COUNT(*) AS cnt FROM users").fetchone()["cnt"]
    exams = db.execute("SELECT COUNT(*) AS cnt FROM exams").fetchone()["cnt"]
    sessions = db.execute(
        "SELECT COUNT(*) AS cnt FROM exam_sessions WHERE status = 'submitted'"
    ).fetchone()["cnt"]
    flags = db.execute(
        "SELECT COUNT(*) AS cnt FROM proctor_logs WHERE verified = 0"
    ).fetchone()["cnt"]
    return jsonify(
        {
            "total_users": users,
            "total_exams": exams,
            "submitted_sessions": sessions,
            "total_flags": flags,
        }
    )


# ═══════════════════════════════════════════════════════════════════════════════
# SEED ROUTE
# ═══════════════════════════════════════════════════════════════════════════════


@app.route("/api/seed", methods=["POST"])
def seed():
    db = get_db()

    # Users
    users = [
        ("Admin User", "admin@vu.ac.ug", "admin123", "admin", "VU-ADMIN-001"),
        (
            "Dr. John Mukasa",
            "lecturer@vu.ac.ug",
            "lecturer123",
            "lecturer",
            "VU-LEC-001",
        ),
        (
            "Nambazira Sandrah",
            "student@vu.ac.ug",
            "student123",
            "student",
            "VU-BAF-2407-0474-EVE",
        ),
    ]
    for name, email, password, role, reg in users:
        try:
            db.execute(
                "INSERT INTO users (name, email, password_hash, role, reg_number) VALUES (?, ?, ?, ?, ?)",
                (name, email, hash_password(password), role, reg),
            )
        except sqlite3.IntegrityError:
            pass  # already exists

    # Get lecturer id
    lecturer = db.execute(
        "SELECT id FROM users WHERE email = 'lecturer@vu.ac.ug'"
    ).fetchone()

    if lecturer:
        lid = lecturer["id"]
        # Sample exam
        existing = db.execute(
            "SELECT id FROM exams WHERE course_code = 'BIT2201'"
        ).fetchone()
        if not existing:
            cur = db.execute(
                """
                INSERT INTO exams
                    (title, course_code, description, duration_minutes, created_by, status)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    "Introduction to Database Systems",
                    "BIT2201",
                    "End of semester examination covering SQL, normalization and ER diagrams.",
                    60,
                    lid,
                    "active",
                ),
            )
            exam_id = cur.lastrowid

            # Sample questions
            questions = [
                (
                    "Which SQL command is used to retrieve data from a database?",
                    "INSERT",
                    "SELECT",
                    "UPDATE",
                    "DELETE",
                    "B",
                    1,
                ),
                (
                    "What does SQL stand for?",
                    "Structured Query Language",
                    "Simple Query Language",
                    "Standard Query Logic",
                    "Sequential Query Language",
                    "A",
                    1,
                ),
                (
                    "Which normal form eliminates partial dependencies?",
                    "1NF",
                    "2NF",
                    "3NF",
                    "BCNF",
                    "B",
                    2,
                ),
                (
                    "A PRIMARY KEY must be:",
                    "Null and unique",
                    "Unique and not null",
                    "Repeated across rows",
                    "Defined only on text columns",
                    "B",
                    1,
                ),
                (
                    "Which JOIN returns all rows from both tables, with NULLs where there is no match?",
                    "INNER JOIN",
                    "LEFT JOIN",
                    "RIGHT JOIN",
                    "FULL OUTER JOIN",
                    "D",
                    2,
                ),
            ]
            for q in questions:
                db.execute(
                    """
                    INSERT INTO questions
                        (exam_id, question_text, option_a, option_b, option_c, option_d,
                         correct_answer, marks)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (exam_id,) + q,
                )

    db.commit()
    return jsonify(
        {
            "message": "Seed data created successfully",
            "credentials": {
                "admin": {"email": "admin@vu.ac.ug", "password": "admin123"},
                "lecturer": {"email": "lecturer@vu.ac.ug", "password": "lecturer123"},
                "student": {"email": "student@vu.ac.ug", "password": "student123"},
            },
        }
    )


# ═══════════════════════════════════════════════════════════════════════════════
# ENTRY POINT
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    init_db()
    print("✓ Starting OES backend on http://localhost:5000")
    app.run(debug=True, port=5000, host="0.0.0.0")
