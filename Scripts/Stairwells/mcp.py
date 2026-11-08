import sys,json,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'MapPolish'))
import mcp_client as m
if __name__=='__main__':
    source=pathlib.Path(sys.argv[1])
    spec=({'name':'execute_tool_script','toolset':'editor_toolset.toolsets.programmatic.ProgrammaticToolset','arguments':{'script':source.read_text(encoding='utf-8-sig')}} if source.suffix=='.py' else json.loads(source.read_text(encoding='utf-8-sig')))
    if spec.get('describe'):
        _,session=m._request({'jsonrpc':'2.0','id':1,'method':'initialize','params':{'protocolVersion':'2025-11-25','capabilities':{},'clientInfo':{'name':'Stairwell','version':'1'}}})
        result=m._request({'jsonrpc':'2.0','id':2,'method':'tools/call','params':{'name':'describe_toolset','arguments':{'toolset_name':spec['describe']}}},session)[0]
    else: result=m.call(spec['name'],spec.get('arguments',{}),spec.get('toolset'))
    text=json.dumps(result,indent=2,ensure_ascii=True)
    if len(sys.argv)>2: pathlib.Path(sys.argv[2]).write_text(text)
    else: print(text)
