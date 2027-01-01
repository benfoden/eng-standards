import os
from pathlib import Path
import subprocess
import tempfile
import unittest

HOOKS = Path(__file__).resolve().parents[1] / 'hooks'


class Hooks(unittest.TestCase):
    def test_forward_and_guards(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            hooks = root / '.git/hooks'
            hooks.mkdir(parents=True)
            def invoke(name, *args, data='', code=0):
                result = subprocess.run([HOOKS / name, *args], cwd=root, input=data,
                                        env={'PATH': os.environ['PATH'], 'TMPDIR': tmp}, text=True)
                self.assertEqual(result.returncode, code)
            push = hooks / 'pre-push'
            push.write_text('#!/bin/sh\ncat > seen\n')
            push.chmod(0o700)
            refs = 'local a refs/heads/main b\n'
            invoke('pre-push', data=refs, code=1)
            self.assertFalse((root / 'seen').exists())
            refs = refs.replace('main', 'feature')
            invoke('pre-push', data=refs)
            self.assertEqual((root / 'seen').read_text(), refs)
            msg = root / 'message'
            msg.write_text('good')
            invoke('commit-msg', msg)
            msg.write_text('bad\u2014')
            invoke('commit-msg', msg, code=1)
