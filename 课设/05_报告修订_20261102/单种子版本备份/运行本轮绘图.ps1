$ErrorActionPreference = 'Stop'
Push-Location -LiteralPath $PSScriptRoot
try {
    & 'D:\R\R-4.6.0\bin\Rscript.exe' --encoding=UTF-8 -e "Sys.setlocale('LC_ALL','Chinese (Simplified)_China.utf8'); source('revise_figures.R',encoding='UTF-8')"
    if ($LASTEXITCODE -ne 0) { throw 'R绘图执行失败，请检查错误输出。' }
} finally {
    Pop-Location
}
