"""Normalize room codes and show search/join outcomes in the existing menu label."""
import unreal as u,pathlib,shutil,json
from editor_toolset.toolsets.blueprint import BlueprintTools as B
root=pathlib.Path(u.Paths.project_dir());out=root/'Saved/NetworkDiagnosis';out.mkdir(exist_ok=True)
asset=root/'Content/WBP_MultiplayerMenu.uasset';backup=out/'WBP_MultiplayerMenu.before-feedback.uasset'
if not backup.exists():shutil.copy2(asset,backup)
bp=u.load_asset('/Game/WBP_MultiplayerMenu')
U=u.get_default_object(u.UMGToolSet.static_class());widgets=U.call_method('GetWidgets',(bp,)).widgets
label=next(w.widget for w in widgets if str(w.widget_name)=='TXT_CodeLabel')
U.call_method('ToggleWidgetAsVariable',(bp,label,True));B.compile_blueprint(bp)
g=B.get_graph(bp,'EventGraph');ed=u.BlueprintGraphEditor.get_graph_editor(g)
assert not any(n.get_name().startswith('OsirisSessionFeedback') for n in B.find_nodes(g)),'Already applied'
I=u.EdGraphPinDirection.EGPD_INPUT;O=u.EdGraphPinDirection.EGPD_OUTPUT
nodes={n.get_name():n for n in B.find_nodes(g)}
def p(n,name,d):return next(p for p in B._list_pins(n,d) if str(p.get_pin_name())==name)
def link(a,b):B.connect_pins(B._pin_to_id(a),B._pin_to_id(b))
def value(a,v):B.set_pin_value(B._pin_to_id(a),v)
def detach(a):
 for b in list(a.list_connected_pins()):B.break_pins(B._pin_to_id(a),B._pin_to_id(b))
def call(path,name):
 n=ed.add_call_function_node(path);n.rename('OsirisSessionFeedback'+name);return n
def status(text,name):
 n=call('/Script/UMG.TextBlock:SetText',name);target=ed.add_get_member_variable_node('TXT_CodeLabel');link(p(target,'TXT_CodeLabel',O),p(n,'self',I));value(p(n,'InText',I),text);return n
# Use the same normalization for pasted and typed codes.
source=p(nodes['K2Node_CallFunction_23'],'ReturnValue',O);dest=p(nodes['K2Node_VariableSet_0'],'RoomCodeString',I);detach(dest)
for function in ['Trim','TrimTrailing','ToUpper']:
 n=call('/Script/Engine.KismetStringLibrary:'+function,function);link(source,p(n,'SourceString',I));source=p(n,'ReturnValue',O)
link(source,dest)
B.add_variable(bp,'OsirisSessionMatched','bool');B.compile_blueprint(bp)
def flag(v,name):
 n=ed.add_set_member_variable_node('OsirisSessionMatched');n.rename('OsirisSessionFeedback'+name);value(p(n,'OsirisSessionMatched',I),'true' if v else 'false');return n
find=nodes['K2Node_AsyncAction_1'];join=nodes['K2Node_AsyncAction_2'];loop=nodes['K2Node_MacroInstance_0']
start=p(find,'execute',I);before=start.list_connected_pins()[0];detach(start)
# Read the field on click: do not depend on OnTextChanged having fired.
field=ed.add_get_member_variable_node('TXT_RoomCode');read=call('/Script/UMG.EditableTextBox:GetText','ReadCode');link(p(field,'TXT_RoomCode',O),p(read,'self',I))
convert=call('/Script/Engine.KismetTextLibrary:Conv_TextToString','ReadCodeString');link(p(read,'ReturnValue',O),p(convert,'InText',I));code=p(convert,'ReturnValue',O)
for function in ['Trim','TrimTrailing','ToUpper']:
 n=call('/Script/Engine.KismetStringLibrary:'+function,'Read'+function);link(code,p(n,'SourceString',I));code=p(n,'ReturnValue',O)
readset=ed.add_set_member_variable_node('RoomCodeString');readset.rename('OsirisSessionFeedbackCaptureCode');link(code,p(readset,'RoomCodeString',I));link(before,p(readset,'execute',I))
reset=flag(False,'Reset');search=status('RECHERCHE EN COURS…','Searching');link(p(readset,'then',O),p(reset,'execute',I));link(p(reset,'then',O),p(search,'execute',I));link(p(search,'then',O),start)
entry=p(join,'execute',I);before=entry.list_connected_pins()[0];detach(entry);matched=flag(True,'Matched');joining=status('CONNEXION AU SALON…','Joining');link(before,p(matched,'execute',I));link(p(matched,'then',O),p(joining,'execute',I));link(p(joining,'then',O),entry)
branch=ed.add_branch_node();branch.rename('OsirisSessionFeedbackCompleted');get=ed.add_get_member_variable_node('OsirisSessionMatched');link(p(get,'OsirisSessionMatched',O),p(branch,'Condition',I));link(p(loop,'Completed',O),p(branch,'execute',I));missing=status('SALON INTROUVABLE','NotFound');link(p(branch,'else',O),p(missing,'execute',I))
for action,text,name in [(find,'RECHERCHE IMPOSSIBLE','SearchFailed'),(join,'CONNEXION IMPOSSIBLE','JoinFailed')]:
 n=status(text,name);link(p(action,'OnFailure',O),p(n,'execute',I))
value(p(nodes['K2Node_CallFunction_14'],'InString',I),'Recherche de salons terminee.')
# OpenLevel adds its own question mark to options.
value(p(nodes['K2Node_CallFunction_0'],'Options',I),'listen')
B.compile_blueprint(bp)
assert bp.get_editor_property('status') == u.BlueprintStatus.BS_UP_TO_DATE,str(bp.get_editor_property('status'))
assert u.EditorAssetLibrary.save_loaded_asset(bp,False)
(out/'feedback-patch.json').write_text(json.dumps({'asset':'/Game/WBP_MultiplayerMenu','read_code_on_join':True,'normalization':['Trim','TrimTrailing','ToUpper'],'feedback':['searching','not_found','joining','search_failed','join_failed'],'backup':str(backup)},indent=2))
u.log('OSIRIS_SESSION_FEEDBACK_SAVED')
