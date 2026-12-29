# 002 Authenticated research dashboard

Reference NyayaRAG frame 25:2, desktop 1440 × 900. Use the supplied written
design brief until the frame can be inspected.

- After login or registration show /app/dashboard. Redirect unauthenticated
  visitors to login. Use the existing session and sign-out action.
- Show a fixed 242px sidebar from 1200px, otherwise a keyboard-accessible
  drawer. Stack suggestions and law cards below 768px without horizontal scroll.
- Let users edit a suggestion or enter a multiline question, optionally scope
  it to one of four acts and send question and law via React Router state to
  /app/assistant. Reject whitespace. Do not persist questions or call a RAG API.
- Link to /app/library and individual slugs. Reuse the existing placeholder
  for unfinished destinations. No backend changes.
- Verify build, lint, navigation, responsive layout and session handling.
