#Requires -Version 5.1
# Offline structural regression: retired CLI cannot reach the paid engine.
$ErrorActionPreference = "Stop"
$scriptFile = Join-Path $PSScriptRoot "../run-all.ps1"
$tokens = $null
$parseErrors = $null
$ast = [System.Management.Automation.Language.Parser]::ParseFile($scriptFile, [ref]$tokens, [ref]$parseErrors)
if ($parseErrors.Count -gt 0) { throw "PowerShell syntax error" }
$legacy = $ast.Find({
    param($node)
    ($node -is [System.Management.Automation.Language.FunctionDefinitionAst]) -and
    ($node.Name -in @("Confirm-Exact", "Get-ProCheckoutStages"))
}, $true)
if ($null -ne $legacy) { throw "Retired CLI checkout helper is still present" }
$guard = $ast.Find({
    param($node)
    ($node -is [System.Management.Automation.Language.IfStatementAst]) -and
    ($node.Clauses[0].Item1.Extent.Text -eq '$AllStages -or $Step -ge 2')
}, $true)
if ($null -eq $guard) { throw "Retired checkout guard missing" }
if ($guard.Extent.Text -notmatch 'Stop-Workflow "Legacy Pro checkout has been retired') {
    throw "Retired checkout guard must fail closed"
}
$source = $ast.Extent.Text
if ($guard.Extent.StartOffset -ge $source.IndexOf('$startedAt = Get-Date')) {
    throw "Retired checkout guard must precede preflight"
}
if ($source.Contains('$args += "--stack"')) { throw "Retired checkout dispatch found" }
Write-Host "Retired CLI guard checks: PASS" -ForegroundColor Green
