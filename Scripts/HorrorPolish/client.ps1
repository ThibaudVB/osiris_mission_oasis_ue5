function Invoke-UnrealMcp([string]$Name,[hashtable]$Arguments=@{},[string]$Toolset='') {
 $sid=(Get-Content "$PSScriptRoot/../../Saved/mcp_lighting_session.txt").Trim()
 $ta=@{tool_name=$Name;arguments=$Arguments};if($Toolset){$ta.toolset_name=$Toolset}
 $body=@{jsonrpc='2.0';id=20;method='tools/call';params=@{name='call_tool';arguments=$ta}}|ConvertTo-Json -Depth 80 -Compress
 $r=Invoke-RestMethod http://127.0.0.1:8000/mcp -Method Post -ContentType 'application/json' -Headers @{Accept='application/json, text/event-stream';'Mcp-Session-Id'=$sid} -Body $body -TimeoutSec 180
 if($r.error -or $r.result.isError){throw ($r|ConvertTo-Json -Depth 10)}
 $v=($r.result.content[0].text|ConvertFrom-Json).returnValue
 if($v -is [string] -and ($v.StartsWith('{') -or $v.StartsWith('['))){return ($v|ConvertFrom-Json)}
 return $v
}
