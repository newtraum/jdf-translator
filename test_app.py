import sys,tempfile
from unittest.mock import MagicMock
from pathlib import Path
sys.path.insert(0,'app')
sys.modules['keyboard']=MagicMock()
import jdf_translator as j
with tempfile.TemporaryDirectory() as d:
 j.CFG=j.OLD_CFG=Path(d)/'test.json'
 j.tk=MagicMock()
 app=j.App(MagicMock())
 app.toggle_btn.config.assert_called_with(text="VКLЮЧИТЬ NАХ")
 app._toggle_main()
 assert app.enabled and len(app.hooks)==14
 app._toggle_main()
 assert not app.enabled and not app.hooks
 app._switch()
 assert app.editing
 app.editor.get.return_value="а -> a\n= -> +"
 app.apply(save_only=True)
 assert j.json.loads(j.CFG.read_text())['mapping']['=']== '+' and '=' not in app.mapping
 app.apply()
 assert app.mapping['=']=='+'
 app.reset()
 assert app.mapping==j.DEFAULT
 app._switch()
 assert not app.editing
 app.close()
 print('OK')
