param([string]$Method,[string]$InputFile)
$sessionId=(Get-Content "$PSScriptRoot/../../Saved/mcp_lighting_session.txt").Trim()
$argsObject=if($InputFile){Get-Content -Raw $InputFile|ConvertFrom-Json}else{@{}}
$body=@{jsonrpc='2.0';id=10;method='tools/call';params=@{name=$Method;arguments=$argsObject}}|ConvertTo-Json -Depth 80 -Compress
$result=Invoke-RestMethod http://127.0.0.1:8000/mcp -Method Post -ContentType 'application/json' -Headers @{Accept='application/json, text/event-stream';'Mcp-Session-Id'=$sessionId} -Body $body -TimeoutSec 180
$result|ConvertTo-Json -Depth 90
