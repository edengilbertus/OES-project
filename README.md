# OES — Online Examination System
### Victoria University, Kampala · Uganda

A secure, AI-proctored online examination platform built for Victoria University. Students take exams through a browser while DeepFace facial recognition verifies their identity every 30 seconds. Lecturers monitor sessions in real-time and review flagged events after the exam.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Vue 3 + TypeScript + Vite |
| State management | Pinia (with persisted state) |
| HTTP client | Axios |
| Backend | Python 3.11+ · Flask |
| Authentication | JWT (flask-jwt-extended) |
| Face recognition | DeepFace (Facenet model) |
| Database | SQLite (dev) · MySQL (production) |
| Webcam capture | browser `getUserMedia` API |

---

## Project Structure

```
OES-project/
├── frontend/          # Vue 3 + Vite (TypeScript)
│   └── src/
│       ├── components/
│       │   └── layout/      # AppLayout, AppSidebar, AppHeader, RightPanel
│       ├── stores/          # Pinia: auth.ts, exam.ts
│       ├── views/
│       │   ├── auth/        # LoginView, RegisterView
│       │   ├── student/     # Dashboard, Exams, TakeExam, Results
│       │   └── lecturer/    # Dashboard, CreateExam, MonitorView
│       └── router/          # Vue Router with auth guards
│
└── backend/           # Flask + DeepFace (Python)
    ├── app.py               # All routes + DB schema
    ├── oes.db               # SQLite database (auto-created)
    ├── captured_frames/     # Audit trail frames
    └── requirements.txt
```

---

## Getting Started

### Prerequisites

- Node.js 20+ or Bun
- Python 3.11+
- Git

---

### 1. Clone the repo

```bash
git clone https://github.com/edengilbertus/OES-project.git
cd OES-project
```

---

### 2. Backend setup

```bash
cd backend

# Create and activate virtual environment
python3.11 -m venv venv
source venv/bin/activate          # macOS/Linux
# venv\Scripts\activate           # Windows

# Install core packages
pip3 install flask flask-cors flask-jwt-extended pymysql \
             pillow numpy pandas tqdm requests tf-keras python-dotenv

# Install OpenCV (pre-built wheel — fast)
pip3 install opencv-python-headless==4.11.0.86

# Install DeepFace (no deps to avoid TensorFlow conflicts)
pip3 install deepface --no-deps
pip3 install retina-face --no-deps
pip3 install gdown mtcnn fire

# Start the server
python3 app.py
```

Server starts at **http://localhost:5000**

Then seed the database with test users + a sample exam:

```bash
curl -X POST http://localhost:5000/api/seed
```

---

### 3. Frontend setup

```bash
cd frontend

# Install dependencies
npm install
# or: bun install

# Start dev server
npm run dev
# or: bun run dev
```

App starts at **http://localhost:5173**

---

## Demo Credentials

| Role | Email | Password |
|---|---|---|
| Student | student@vu.ac.ug | student123 |
| Lecturer | lecturer@vu.ac.ug | lecturer123 |
| Admin | admin@vu.ac.ug | admin123 |

---

## Features

### Student
- Login with email + password
- Dashboard with active exam cards and stats
- Take exams with countdown timer
- Webcam proctoring — identity checked every 30 seconds via DeepFace
- Submit answers, view instant score
- Results history with grade breakdown (A–F)

### Lecturer
- Create and manage exams (draft → active → closed)
- Add multiple-choice questions with marks per question
- Monitor live proctoring logs per exam
- View per-student flag count, face match distance, risk level
- View ranked results table with scores and grades

### Admin
- All lecturer capabilities
- User management (view, edit role, delete)
- System-wide stats (total users, exams, submissions, flags)

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | /api/auth/register | Create account |
| POST | /api/auth/login | Login → JWT token |
| GET | /api/auth/me | Current user info |
| POST | /api/face/register | Upload face photo → store embedding |
| GET | /api/exams | List exams (role-aware) |
| POST | /api/exams | Create exam (lecturer) |
| GET | /api/exams/:id | Get exam + questions |
| PUT | /api/exams/:id/status | Set draft/active/closed |
| POST | /api/exams/:id/questions | Add question |
| POST | /api/exams/:id/start | Start exam session |
| POST | /api/exams/:id/submit | Submit answers → score |
| GET | /api/results | Student's own results |
| GET | /api/exams/:id/results | All results for an exam (lecturer) |
| POST | /api/proctor/verify | Verify webcam frame via DeepFace |
| GET | /api/proctor/logs/:id | Proctor log for an exam |
| GET | /api/proctor/summary/:id | Per-student flag summary |
| POST | /api/seed | Seed test data |

---

## Face Verification Flow

1. Student registers face photo at `/settings` before their first exam
2. Flask encodes it using `DeepFace.represent(model="Facenet")` and stores the 128-float vector in the database
3. During the exam, the browser captures a webcam frame every **30 seconds** via `canvas.toDataURL()`
4. The frame is sent as base64 to `/api/proctor/verify`
5. Flask computes **cosine distance** between the live embedding and the stored one
6. Distance < **0.40** → `verified`, otherwise → flagged with reason
7. All checks are logged to `proctor_logs` for post-exam review

---

## Environment Variables

Create a `.env` file in `backend/` to override defaults:

```env
JWT_SECRET_KEY=your-super-secret-key-here
```

---

## Production Notes

- Replace SQLite with MySQL: update `DB_PATH` logic and use `pymysql`
- Serve the Vue build (`npm run build`) via nginx
- Run Flask with `gunicorn`: `gunicorn -w 4 app:app`
- Use `retinaface` detector instead of `opencv` for better accuracy
- Store captured frames in object storage (S3/Cloudflare R2) instead of local disk

---

## Academic Context

Built as a final year project for Victoria University, Kampala. The system addresses the challenge of maintaining academic integrity in remote/online examinations by combining:

- **Something you know** — login credentials
- **Something you are** — facial biometrics (DeepFace)

---

*Victoria University Online Examination System · Version 1.0 · Academic Year 2025/2026*