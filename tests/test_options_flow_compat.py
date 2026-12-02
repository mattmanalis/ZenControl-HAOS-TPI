"""Constructor regression against Home Assistant's read-only config_entry property."""
import ast
from pathlib import Path
from types import SimpleNamespace
import unittest

class OptionsFlowCompatibilityTests(unittest.TestCase):
    def test_options_constructor_accepts_a_read_only_core_entry_property(self):
        class CoreOptionsFlow:
            @property
            def config_entry(self):
                raise RuntimeError("Core resolves this property after initialization")
        path=Path(__file__).resolve().parents[1]/'custom_components/zencontrols/config_flow.py'
        tree=ast.parse(path.read_text())
        original=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='ZenControlsOptionsFlow')
        constructor=next(n for n in original.body if isinstance(n,ast.FunctionDef) and n.name=='__init__')
        cls=ast.ClassDef(name=original.name,bases=original.bases,keywords=[],body=[constructor],decorator_list=[])
        module=ast.Module(body=[ast.ImportFrom(module='__future__',names=[ast.alias(name='annotations')],level=0),cls],type_ignores=[])
        scope={'config_entries':SimpleNamespace(OptionsFlow=CoreOptionsFlow,ConfigEntry=object)}
        exec(compile(ast.fix_missing_locations(module),str(path),'exec'),scope)
        entry=SimpleNamespace(options={})
        instance=scope[original.name](entry)
        self.assertIs(instance._config_entry,entry)
