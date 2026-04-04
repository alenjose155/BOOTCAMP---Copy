param(
    [string]$Python = "py",
    [string]$PythonVersion = "-3.10"
)

$ErrorActionPreference = "Stop"

if (-not (Test-Path ".\.venv")) {
    & $Python $PythonVersion -m venv .venv
}

& .\.venv\Scripts\Activate.ps1
& .\.venv\Scripts\python.exe -m pip install --upgrade pip
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt

if (-not (Get-Command "ollama" -ErrorAction SilentlyContinue)) {
    Write-Host "=> Ollama not found."
    Write-Host "   Please install Ollama from: https://ollama.com/download"
    exit 1
}

$OllamaModel = "qwen2.5:1.5b"
Write-Host "=> Pulling Ollama model ($OllamaModel)..."
ollama pull $OllamaModel

$ollamaRunning = Get-Process -Name "ollama" -ErrorAction SilentlyContinue
if (-not $ollamaRunning) {
    Write-Host "=> Starting Ollama server..."
    Start-Process -FilePath "ollama" -ArgumentList "serve" -WindowStyle Hidden
    Start-Sleep -Seconds 2
}

streamlit run streamlit_app.py
