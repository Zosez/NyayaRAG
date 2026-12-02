from pathlib import Path

ROOT = Path(__file__).resolve().parent

directories = [
    "docs",
    "data/raw",
    "data/processed",
    "data/manifests",

    "backend/apps/accounts/tests",
    "backend/apps/queries/tests",
    "backend/apps/legislation/management/commands",

    "backend/rag",
    "backend/rag/retrieval",
    "backend/rag/graph",

    "backend/ingestion",
    "backend/tests",

    "frontend/src/pages",
    "frontend/src/components/layout",
    "frontend/src/components/ui",
    "frontend/src/components/legal",
    "frontend/src/api",
    "frontend/src/hooks",
    "frontend/src/context",
    "frontend/src/styles",

    "evaluation/datasets",
    "evaluation/configs",
    "evaluation/metrics",
    "evaluation/results",

    ".github/workflows",
]

files = [
    "README.md",

    "docs/architecture.md",
    "docs/database_design.md",
    "docs/graph_schema.md",
    "docs/evaluation_protocol.md",

    "backend/apps/accounts/serializers.py",
    "backend/apps/accounts/urls.py",

    "backend/apps/legislation/serializers.py",
    "backend/apps/legislation/urls.py",
    "backend/apps/legislation/management/commands/ingest_laws.py",
    "backend/apps/legislation/management/commands/build_kg.py",

    "backend/apps/queries/serializers.py",

    "backend/rag/pipeline.py",
    "backend/rag/embeddings.py",
    "backend/rag/llm.py",
    "backend/rag/prompts.py",
    "backend/rag/citations.py",

    "backend/rag/retrieval/vector.py",
    "backend/rag/retrieval/kg_assisted.py",

    "backend/rag/graph/neo4j_client.py",
    "backend/rag/graph/traversal.py",

    "backend/ingestion/extract.py",
    "backend/ingestion/normalize.py",
    "backend/ingestion/legal_parser.py",
    "backend/ingestion/chunker.py",
    "backend/ingestion/index_vectors.py",
    "backend/ingestion/build_graph.py",
    "backend/ingestion/validate_graph.py",

    "backend/tests/test_vector_retrieval.py",
    "backend/tests/test_kg_retrieval.py",
    "backend/tests/test_rag_pipeline.py",

    "frontend/src/pages/HomePage.tsx",
    "frontend/src/pages/LoginPage.tsx",
    "frontend/src/pages/RegisterPage.tsx",
    "frontend/src/pages/AskPage.tsx",
    "frontend/src/pages/LawsPage.tsx",
    "frontend/src/pages/AboutPage.tsx",
    "frontend/src/pages/DisclaimerPage.tsx",

    "frontend/src/api/auth.ts",
    "frontend/src/api/laws.ts",
    "frontend/src/api/queries.ts",

    "evaluation/configs/baseline.yaml",
    "evaluation/configs/kg_assisted.yaml",
    "evaluation/metrics/retrieval.py",
    "evaluation/metrics/answer_quality.py",
    "evaluation/run_comparison.py",
]

packages = [
    "backend/rag",
    "backend/rag/retrieval",
    "backend/rag/graph",
    "backend/ingestion",
    "backend/tests",

    "backend/apps/accounts/tests",
    "backend/apps/queries/tests",
    "backend/apps/legislation/management",
    "backend/apps/legislation/management/commands",

    "evaluation",
    "evaluation/metrics",
]

for directory in directories:
    path = ROOT / directory
    path.mkdir(parents=True, exist_ok=True)

for filename in files:
    path = ROOT / filename
    path.parent.mkdir(parents=True, exist_ok=True)

    if not path.exists():
        path.write_text("", encoding="utf-8")
        print(f"Created: {filename}")

for package in packages:
    path = ROOT / package / "__init__.py"
    path.touch(exist_ok=True)

# Remove empty Django-generated tests.py files
# where a dedicated tests package is now used.
for app in ["accounts", "queries"]:
    path = ROOT / "backend" / "apps" / app / "tests.py"

    if path.exists():
        content = path.read_text(encoding="utf-8").strip()
        if content in (
            "",
            "from django.test import TestCase\n\n# Create your tests here.",
        ):
            path.unlink()

print("\nNyaya RAG folder structure created.")