
# Nyaya RAG

## Project Objective

Design and Evaluation of a Knowledge-Graph-Assisted
Retrieval-Augmented Generation System for Nepalese
Business Law.

## Technology Stack

- Frontend: React, TypeScript, Vite
- Backend: Django, Django REST Framework
- Database: PostgreSQL with pgvector
- Knowledge Graph: Neo4j
- Infrastructure: Docker Compose
- Version Control: Git and GitHub

## Research Scope

Supported legislation:

- Companies Act, 2063
- Labour Act, 2074
- Income Tax Act, 2058
- Electronic Commerce Act, 2081

Compare conventional vector-based RAG against
knowledge-graph-assisted RAG.

Knowledge graph construction is limited to the
Companies Act, 2063.

Keep the embedding model, chunking strategy,
generation model and prompt fixed during evaluation.

## Frontend Architecture

- Reusable React components
- Separate TSX and CSS files
- Global design variables
- PublicLayout for public pages
- AuthLayout for login and registration
- React Router for navigation

## Design System

- Dark espresso and bronze theme
- Logo: Libre Bodoni Bold
- Headings: Inter Bold
- Accent text: Instrument Serif Italic
- Floating glass-effect navigation bar
- Preserve existing artwork and visual identity

## Development Rules

- Inspect existing files before making changes.
- Preserve the existing folder structure.
- Do not rewrite unrelated components.
- Avoid unnecessary dependencies.
- Explain important implementation decisions.
- Explain how code works, not just what it does.
- Develop incrementally and verify each module.
- Never commit credentials or .env files.
- Do not store user queries or generated responses.
- Run relevant tests after making changes.
- Never push changes without my permission.

## Current Development Stage

Homepage, login and registration frontend developed.

Inspect the repository to verify the current state.

Next priorities:

1. Django authentication.
2. Frontend-backend integration.
3. Legal document models.
4. Document ingestion.
5. Conventional vector RAG.
6. Knowledge graph construction.
7. KG-assisted retrieval.
8. Experimental evaluation.
