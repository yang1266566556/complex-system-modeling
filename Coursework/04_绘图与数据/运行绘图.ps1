$ErrorActionPreference = 'Stop'
Push-Location -LiteralPath $PSScriptRoot
try {
    & 'D:\R\R-4.6.0\bin\Rscript.exe' --encoding=UTF-8 -e "Sys.setlocale('LC_ALL','Chinese (Simplified)_China.utf8'); source('make_figures.R', encoding='UTF-8')"
    if ($LASTEXITCODE -ne 0) { throw 'R绘图失败，请查看上方错误信息。' }
} finally {
    Pop-Location
}
