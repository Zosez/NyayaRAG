# 001 Account authentication

The Vite React client owns the forms and Axios client. Django REST Framework
owns permissions and the accounts app owns identity in PostgreSQL. The queries
app exposes public health. Legislation, ingestion, RAG and evaluation are
largely scaffolding and have no user endpoints yet. Keep admin session login.

## Acceptance criteria

Under /api/v1/auth/ use JSON POST with X-Nyaya-Client set to web for all
session changes. Require a trusted origin when supplied. Use GET for me/.

1. register/ accepts fullName, email, password, confirmPassword and
   acceptedDisclaimer. Reject invalid, duplicate or unacknowledged submissions
   with 400. Enforce case-insensitive uniqueness for nonempty email in the DB.
   Use Django password validators and bcrypt with SHA-256. Return 201 and
   sign in. Never serialize credentials.
2. login/ accepts email, password and optional rememberMe. Unknown, inactive
   and incorrect credentials share a 401 response. Success returns 200.
3. Both successes return access and user (id, fullName, email). Keep the
   five-minute bearer JWT in memory. Store a seven-day refresh JWT in an
   HttpOnly SameSite=Lax cookie, persistent only with rememberMe.
4. refresh/ restores a session on reload or access expiry. Reject expired,
   revoked and inactive sessions. logout/ revokes refresh and clears the
   cookie even on repeat (204). Issued access expires independently.
5. me/ returns only the current user. Require a valid access JWT by default.
   Keep health/ public under /api/v1/. Show the account and sign-out action
   after authentication. Password recovery is a separate feature.

## Setup and verification

Install backend/requirements.txt in the environment. Set a strong random
DJANGO_SECRET_KEY (at least 32 random bytes), configure PostgreSQL and run
python backend/manage.py migrate. Resolve existing duplicate nonblank emails
before migration. Use localhost for both Vite and Django in development.
Use HTTPS and DJANGO_DEBUG=False in production and configure trusted frontend
origins in CORS_ALLOWED_ORIGINS. Schedule flushexpiredtokens daily.

Run python backend/manage.py test apps.accounts from backend with the
manage.py path adjusted to the working directory. In frontend run npm run
build and npm run lint. Smoke test register, reload, sign out and sign in
with persistence enabled, then verify sign-out survives reload.
