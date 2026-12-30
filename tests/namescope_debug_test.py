import unittest

from hdlConvertorAst.translate.common.name_scope import NameScope, NameOccupiedErr


class NameScopeDebugTC(unittest.TestCase):

    def test_unregistered_child_paths_inherit_debug(self):
        for ignorecase in (False, True):
            with self.subTest(ignorecase=ignorecase):
                root = NameScope(None, None, ignorecase, debug=True)
                scope = root
                for level in range(5):
                    name = "GENERATE_%d" % level
                    child = scope.level_push(name)
                    self.assertTrue(child.debug)
                    self.assertIs(child.parent, scope)
                    self.assertIs(scope.get_child(name.lower() if ignorecase else name), child)
                    self.assertIs(scope.level_push(name), child)
                    scope = child

    def test_registered_child_inherits_debug_and_resolves_real_names(self):
        root = NameScope(None, None, False, debug=True)
        root.register_name("module", object())
        module = root.level_push("module")
        generate = module.level_push("generate")
        signal = object()
        generate.register_name("counter", signal)
        nested = generate.level_push("nested")
        self.assertEqual(nested.get_object_and_scope_by_name("counter"), (generate, signal))
        self.assertEqual(nested.get_object_name(signal), generate.reversed[signal])
        with self.assertRaises(NameOccupiedErr):
            nested.register_name("counter", object())

    def test_strict_scope_still_requires_registered_names_at_every_level(self):
        for ignorecase in (False, True):
            root = NameScope.make_top(ignorecase)
            with self.assertRaises(AssertionError):
                root.level_push("MISSING")
            root.register_name("Module", object())
            child = root.level_push("module" if ignorecase else "Module")
            self.assertFalse(child.debug)
            with self.assertRaises(AssertionError):
                child.level_push("MISSING")

    def test_sibling_namespaces_keep_local_objects(self):
        root = NameScope(None, None, True, debug=True)
        symbols = []
        for name in ("LEFT", "RIGHT"):
            child = root.level_push(name).level_push("GENERATE")
            signal = object()
            child.register_name("FLAG", signal)
            symbols.append((child, signal))
        for child, signal in symbols:
            self.assertIs(child.get_object_and_scope_by_name("flag")[1], signal)
