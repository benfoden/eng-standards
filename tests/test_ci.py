from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = Path(__file__).resolve().parents[1]
VERIFY = runpy.run_path(str(ROOT / 'bin/verify'))


class Policy(unittest.TestCase):
    def test_graph_and_fallback(self):
        predict = VERIFY['predict']
        self.assertEqual(predict(['hooks/pre-push'])[0], ['suite'])
        for path in ['pilot/shared.ts', 'pilot/app.ts', 'pilot/test.ts', 'pilot/verify.py']:
            self.assertEqual(predict([path])[0], ['pilot', 'suite'])
        for paths in [[], ['pilot/shared.ts', 'deleted.ts'], ['package-lock.json'], ['bin/verify']]:
            self.assertEqual(predict(paths)[0], ['pilot', 'suite'])
        self.assertIsNone(VERIFY['decision']('nonexistent-fixture-branch')['base'])

    def test_deadlines_ignore_candidate_request(self):
        with tempfile.TemporaryDirectory() as tmp:
            for i, (budget, total) in enumerate([(.15, 30), (30, .15)]):
                command = [sys.executable, '-c', 'import time; time.sleep(100)', '--timeout=9999']
                result = VERIFY['check']('fixture', command, budget, time.monotonic() + total,
                                         Path(tmp) / str(i), lambda: False)
                self.assertEqual(result['status'], 'timeout')
                self.assertLess(result['seconds'], 5)

    def test_downstream_only_regression(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / 'pilot'
            shutil.copytree(ROOT / 'pilot', root)
            shared = root / 'shared.ts'
            shared.write_text('export function netCents(price: number, discount: number) {\n'
                              '  return Math.floor(price * (100 - discount) / 100);\n}\n')
            bad = subprocess.run([sys.executable, root / 'verify.py'], cwd=root,
                                 text=True, capture_output=True, timeout=20)
            self.assertNotEqual(bad.returncode, 0)
            self.assertIn('Downstream receipt rounding regression', bad.stderr)

    def test_tail(self):
        stats = VERIFY['summary']([{'elapsed_s': n} for n in range(1, 21)])
        self.assertEqual(stats['elapsed_s'], {'n': 20, 'median': 10.5, 'p95': 19})

    def test_empty_success_is_not_evidence(self):
        for name, output in [('suite', 'Ran 0 tests\nOK'), ('suite', ''), ('pilot', '{}'),
                             ('pilot', '{"cold_s":false}')]:
            self.assertFalse(VERIFY['evidence'](name, output))
