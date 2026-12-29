# Run from Windows PowerShell. Requires Docker Desktop and the project .venv.
$ErrorActionPreference = 'Stop'
Push-Location (Resolve-Path (Join-Path $PSScriptRoot '../..'))
try {
    $python = '.venv/Scripts/python.exe'
    $repo = 'data/processed/parser-trial/repo'
    $revision = 'cff790d0b23df7ae50bdf8b305cb9364b6ff5648'
    if (!(Test-Path $repo)) {
        git clone https://github.com/Rachana-Labs/nepali_pdf_parser.git $repo
        if ($LASTEXITCODE) { throw 'Could not clone parser' }
        git -C $repo checkout $revision
        if ($LASTEXITCODE) { throw 'Parser checkout failed' }
    }
    if ((git -C $repo rev-parse HEAD) -ne $revision) { throw 'Wrong parser revision' }
    $image = docker image ls -q nyaya-nep-ocr:trial
    if ($LASTEXITCODE) { throw 'Start Docker Desktop first' }
    if (!$image) {
        docker build -t nyaya-nep-ocr:trial $repo
        if ($LASTEXITCODE) { throw 'OCR image build failed' }
    }
    & $python backend/ingestion/audit.py
    if ($LASTEXITCODE) { throw 'Audit failed' }
    New-Item -ItemType Directory -Force data/processed/hybrid | Out-Null
    docker run --rm --network none -e OMP_THREAD_LIMIT=1 -e WORKERS=4 -v "${PWD}/data/raw:/data:ro" -v "${PWD}/data/processed/hybrid:/output" -v "${PWD}/backend/ingestion/ocr_pages.py:/ocr_pages.py:ro" --entrypoint python nyaya-nep-ocr:trial /ocr_pages.py
    if ($LASTEXITCODE) { throw 'OCR incomplete. Run this script again to resume.' }
    & $python backend/manage.py ingest_laws
    if ($LASTEXITCODE) { throw 'Staging failed' }
} finally {
    Pop-Location
}
