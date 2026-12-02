# Load agent secrets (ZERO_G_TOKEN, MEMPALACE_MCP_HTTP_TOKEN) into the session so
# OpenCode and OMP launched from PowerShell inherit them. Linux uses
# ~/.bashrc_custom for the same job.
$secrets = Join-Path $HOME '.config/ai-agents/secrets.env'
if (Test-Path -LiteralPath $secrets) {
    Get-Content -LiteralPath $secrets | ForEach-Object {
        if ($_ -match '^\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*?)\s*$') {
            $value = $Matches[2].Trim('"', "'")
            Set-Item -Path "Env:$($Matches[1])" -Value $value -ErrorAction SilentlyContinue
        }
    }
}
