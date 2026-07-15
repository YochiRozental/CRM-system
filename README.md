# ARION — Office Operating System (MVP)

תשתית ראשונית + Authentication/הרשאות + סכמת ליבה (Party-centric model),
בהתאם למסמכי האפיון וההחלטות שאושרו. **מודולי הלידים/CRM עדיין לא נבנו** —
זהו שלב תשתית בלבד.

## מבנה הפרויקט

```
arion/
├── backend/     FastAPI + SQLAlchemy 2 + Alembic + PostgreSQL
├── frontend/    React + TypeScript + Vite + MUI (RTL)
├── docker-compose.yml
└── .env.example
```

## הפעלה — אופציה 1: Docker Compose (מומלץ)

```bash
cp .env.example .env   # ואז backend/.env, frontend/.env אם צריך לשנות ברירות מחדל
docker compose up --build
```

- Backend: http://localhost:8000 (Swagger: http://localhost:8000/docs)
- Frontend: http://localhost:5173
- PostgreSQL: localhost:5432 (user: `arion` / db: `arion_dev`)

בעלייה הראשונה, ה-backend container מריץ אוטומטית `alembic upgrade head`
ואז `python -m app.db.seed` (תפקידים, הרשאות, ומשתמש admin ראשוני
לפי `INITIAL_ADMIN_EMAIL`/`INITIAL_ADMIN_PASSWORD`).

## הפעלה — אופציה 2: מקומי בלי Docker

### דרישות מוקדמות
PostgreSQL 16 מותקן ורץ מקומית.

```bash
# יצירת משתמש ובסיסי נתונים (חד פעמי)
sudo -u postgres psql -c "CREATE USER arion WITH PASSWORD 'arion_dev_password' CREATEDB;"
sudo -u postgres psql -c "CREATE DATABASE arion_dev OWNER arion;"
sudo -u postgres psql -c "CREATE DATABASE arion_test OWNER arion;"
```

### Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp ../.env.example .env   # ולוודא ש-DATABASE_URL מצביע ל-localhost

alembic upgrade head
python -m app.db.seed

uvicorn app.main:app --reload --port 8000
```

Swagger UI: http://localhost:8000/docs

### Frontend

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

http://localhost:5173

### בדיקות

```bash
cd backend
source .venv/bin/activate
# ודא ש-DATABASE_URL בסביבה מצביע ל-arion_test (conftest.py דורש זאת)
DATABASE_URL="postgresql+psycopg://arion:arion_dev_password@localhost:5432/arion_test" \
  alembic upgrade head   # אם עוד לא הורץ על מסד הבדיקות

pytest -v
```

## משתמש Admin ראשוני

מוגדר דרך משתני הסביבה `INITIAL_ADMIN_EMAIL` / `INITIAL_ADMIN_PASSWORD`
(ראה `.env.example`). הרצת `python -m app.db.seed` היא Idempotent — ניתן
להריץ שוב בלי ליצור כפילויות או לדרוס סיסמה קיימת.

## מסמכים נוספים

- `ARCHITECTURE.md` — החלטות ארכיטקטורה, בחירת ספריית UI, מבנה השכבות.
- `DEVELOPMENT_PLAN.md` — שלבי הפיתוח (A–D) וסטטוס.
- `OPEN_QUESTIONS.md` — שאלות פתוחות שאינן חוסמות את הפיתוח הנוכחי.

## מה עדיין לא נבנה בשלב זה

- מסכי לידים / CRUD לידים (Frontend).
- מודול MOD-002 (Customers/Organizations/Contacts/Properties) ברמת ה-UI —
  הסכמה קיימת, אך אין עדיין מסכים או endpoints עסקיים.
- Projects, Finance, FinBot, Documents, AI Agents, WhatsApp, Google
  Calendar, מערכת חתימות — לא בהיקף השלב הזה כלל.
