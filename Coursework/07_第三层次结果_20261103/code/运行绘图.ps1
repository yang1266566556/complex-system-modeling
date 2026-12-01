$env:LC_ALL='English_United States.utf8'
$env:LANG='English_United States.utf8'
& 'D:\R\R-4.6.0\bin\Rscript.exe' --encoding=UTF-8 (Join-Path $PSScriptRoot 'plots.R') (Split-Path $PSScriptRoot -Parent)
