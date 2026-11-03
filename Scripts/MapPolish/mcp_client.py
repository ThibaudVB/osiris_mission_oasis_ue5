"""Local Unreal MCP client. Initializes a fresh session after each editor restart."""
import json, urllib.request, pathlib, sys
ROOT=pathlib.Path(__file__).resolve().parents[2]
SESSION=None
URL='http://127.0.0.1:8000/mcp'
def _request(data, session=None):
    headers={'Content-Type':'application/json','Accept':'application/json, text/event-stream'}
    if session:headers['Mcp-Session-Id']=session
    req=urllib.request.Request(URL,data=json.dumps(data).encode(),headers=headers)
    with urllib.request.urlopen(req,timeout=180) as response:
        return json.load(response),response.headers.get('Mcp-Session-Id')
def call(name,arguments=None,toolset=None):
    global SESSION
    if SESSION is None:
        result,SESSION=_request({'jsonrpc':'2.0','id':1,'method':'initialize','params':{'protocolVersion':'2025-11-25','capabilities':{},'clientInfo':{'name':'CodexOsirisMap','version':'1.0'}}})
        if 'error' in result:raise RuntimeError(result['error'])
    args={'tool_name':name,'arguments':arguments or {}}
    if toolset:args['toolset_name']=toolset
    result,_=_request({'jsonrpc':'2.0','id':101,'method':'tools/call','params':{'name':'call_tool','arguments':args}},SESSION)
    if 'error' in result:raise RuntimeError(result['error'])
    result=result['result']
    if result.get('isError'):raise RuntimeError(result)
    if result.get('structuredContent') is not None:return result['structuredContent']
    content=result.get('content',[])
    if len(content)==1 and content[0].get('type')=='text':
        try:return json.loads(content[0]['text'])
        except ValueError:return content[0]['text']
    return result
if __name__=='__main__':
    spec=json.load(open(sys.argv[1]));result=call(spec['name'],spec.get('arguments'),spec.get('toolset'))
    if len(sys.argv)>2:
        pathlib.Path(sys.argv[2]).write_text(json.dumps(result,indent=2));print('Saved',sys.argv[2])
    else:print(json.dumps(result,indent=2))
