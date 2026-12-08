$ErrorActionPreference='Stop'
$d=$PSScriptRoot
foreach($dex in @(10,11)){
 $key='{0:D3}' -f $dex
 if(-not (Test-Path -LiteralPath "$d\$key\Build$key\Pin.json")) {throw "Audit compile incomplete: $dex"}
 Write-Output "Controls $dex"
 python "$d\audit.py" $dex controls 2>&1 | Out-File -LiteralPath "$d\Controls-$key.log" -Encoding utf8 -Append
 $rr=$LASTEXITCODE
 if($rr -ne 0){Write-Output "Controls $dex exit $rr";continue}
 Write-Output "Search $dex"
 python "$d\audit.py" $dex minimize 2>&1 | Out-File -LiteralPath "$d\Search-$key.log" -Encoding utf8 -Append
 Write-Output "Search $dex exit $LASTEXITCODE"
}
