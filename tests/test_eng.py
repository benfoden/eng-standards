import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
import uuid

ROOT = Path(__file__).resolve().parents[1]


class Install(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()
        self.home = self.base / 'new home'
        self.home.mkdir()
        self.repo = self.base / 'public'
        for folder in ['skills', 'hooks', 'bin']:
            shutil.copytree(ROOT / folder, self.repo / folder)
        shutil.copy(ROOT / 'eng-standards.md', self.repo)
        self.cli = self.repo / 'bin/eng'
        self.skill = self.home / '.agents/skills/minder'
        self.profile = self.home / '.config/eng-standards/profile.json'
        self.marker = uuid.uuid4().hex
        self.env = {'HOME': str(self.home), 'PATH': os.environ['PATH'], 'GIT_CONFIG_NOSYSTEM': '1'}

    def call(self, *args, fail=False):
        result = subprocess.run([self.cli, *args], cwd=self.repo, env=self.env, text=True,
                                capture_output=True, timeout=10)
        self.assertNotIn(self.marker, result.stdout + result.stderr)
        self.assertNotIn(str(self.home), result.stdout + result.stderr)
        self.assertEqual(result.returncode, int(fail), result.stdout + result.stderr)
        return json.loads(result.stdout or '{}')

    def apply(self, *args, cmd='apply'):
        plan = self.call('plan' if cmd == 'apply' else cmd, *args)
        self.call(cmd, *args, '--confirm', plan['digest'])
        return plan

    def test_clean_upgrade_rollback_and_uninstall(self):
        self.call('doctor')
        flags = ['--skills', '--standards', '--tools', '--profile']
        plan = self.call('plan', *flags)
        self.assertFalse(list(self.home.iterdir()))
        self.call('apply', *flags, '--confirm', 'bad', fail=True)
        self.assertFalse(list(self.home.iterdir()))
        self.assertEqual(self.apply(*flags), plan)
        self.assertEqual(len(list(self.skill.parent.glob('*/SKILL.md'))), 5)
        self.assertFalse((self.home / '.config/git').exists())
        self.assertEqual(json.loads(self.profile.read_text()), {})
        self.assertTrue(os.access(self.home / '.local/bin/minder-check', os.X_OK))
        before = {p: p.lstat().st_mtime_ns for p in self.home.rglob('*')}
        self.assertEqual(set(self.apply(*flags)['actions'].values()), {'reuse'})
        self.assertEqual(before, {p: p.lstat().st_mtime_ns for p in self.home.rglob('*')})
        initial = self.skill.resolve()
        (self.repo / 'skills/minder/SKILL.md').write_text('next')
        self.assertNotEqual((self.skill / 'SKILL.md').read_text(), 'next')
        self.apply(*flags)
        self.assertEqual((self.skill / 'SKILL.md').read_text(), 'next')
        self.apply(cmd='rollback')
        self.assertEqual(self.skill.resolve(), initial)
        self.apply(cmd='uninstall')
        self.assertFalse(self.skill.is_symlink())
        self.assertTrue(self.profile.exists())

    def test_private_profile_and_settings(self):
        settings = self.home / '.config/goose/config.yaml'
        settings.parent.mkdir(parents=True)
        settings.write_text(self.marker)
        src = self.home / 'export'
        src.touch(mode=0o600)
        src.write_text(json.dumps({'roles': {'reviewer': self.marker}, 'projects': []}))
        self.call('plan', '--import-profile', src, fail=True)
        src.write_text(json.dumps({'roles': {'reviewer': self.marker}, 'limits': {'workers': 2}}))
        self.apply('--import-profile', src)
        self.call('doctor')
        self.assertEqual(settings.read_text(), self.marker)
        self.assertEqual(self.profile.stat().st_mode & 0o777, 0o600)
        self.assertEqual(json.loads(self.profile.read_text()), json.loads(src.read_text()))
        for path in self.repo.rglob('*'):
            if path.is_file():
                self.assertNotIn(self.marker.encode(), path.read_bytes())

    def test_exact_legacy_links_only(self):
        legacy = self.base / 'legacy'
        shutil.copytree(self.repo / 'skills', legacy / 'skills')
        self.skill.parent.mkdir(parents=True)
        old = legacy / 'skills/minder'
        self.skill.symlink_to(old)
        self.assertTrue(self.call('plan', '--skills', fail=True)['conflict'])
        flags = ['--skills', '--migrate-from', legacy]
        token = self.call('plan', *flags)['digest']
        self.skill.unlink()
        self.skill.symlink_to(legacy / 'skills/correct')
        self.call('apply', *flags, '--confirm', token, fail=True)
        self.assertTrue(self.call('plan', *flags, fail=True)['conflict'])
        self.skill.unlink()
        self.skill.symlink_to(old)
        self.apply(*flags)
        self.assertNotEqual(self.skill.resolve(), old)
        self.apply(cmd='uninstall')
        self.assertEqual(self.skill.resolve(), old)

    def test_symlinks_and_conflicts(self):
        (self.home / '.config').symlink_to(self.repo)
        self.call('plan', '--profile', fail=True)
        (self.home / '.config').unlink()
        self.apply('--skills')
        self.skill.unlink()
        self.skill.write_text('mine')
        self.call('uninstall', fail=True)
        self.assertEqual(self.skill.read_text(), 'mine')
        self.assertTrue((self.skill.parent / 'correct').exists())

    def test_hooks_only_and_release_drift(self):
        self.apply('--hooks')
        hook = self.home / '.config/git/hooks/pre-push'
        self.assertTrue(hook.is_symlink())
        self.assertFalse((self.home / '.gitconfig').exists())
        hook.chmod(0o700)
        hook.write_text('mine')
        self.call('uninstall', fail=True)
        self.assertEqual(hook.read_text(), 'mine')

    def test_concurrent_role_resolution_does_not_reroute(self):
        from concurrent.futures import ThreadPoolExecutor
        src = self.home / 'export'
        src.touch(mode=0o600)
        src.write_text(json.dumps({'roles': {'implementer': 'alpha', 'reviewer': 'beta'}}))
        self.apply('--import-profile', src)
        before = self.profile.read_bytes()
        with ThreadPoolExecutor(2) as pool:
            outcomes = pool.map(lambda role: self.call('resolve', '--role', role, '--available',
                                'alpha', '--available', 'beta'), ['implementer', 'reviewer'])
            self.assertEqual([v['sourceIndex'] for v in outcomes], [0, 1])
        missing = self.call('resolve', '--role', 'reviewer', '--available', 'alpha', fail=True)
        self.assertIsNone(missing['sourceIndex'])
        self.assertEqual(self.profile.read_bytes(), before)

    def test_restore_rejects_changed_legacy_executable(self):
        legacy = self.base / 'legacy'
        shutil.copytree(self.repo / 'hooks', legacy / 'hooks')
        hook = self.home / '.config/git/hooks/pre-push'
        hook.parent.mkdir(parents=True)
        old = legacy / 'hooks/pre-push'
        hook.symlink_to(old)
        self.apply('--hooks', '--migrate-from', legacy)
        active = hook.readlink()
        tokens = {cmd: self.call(cmd)['digest'] for cmd in ('rollback', 'uninstall')}
        original = old.read_bytes()
        mode = old.stat().st_mode
        old.unlink()
        old.symlink_to(self.repo / 'hooks/commit-msg')
        for replacement in ('symlink', 'modified'):
            if replacement == 'modified':
                old.unlink()
                old.write_bytes(original + b'\nexit 1\n')
                old.chmod(mode)
            for cmd, token in tokens.items():
                self.call(cmd, '--confirm', token, fail=True)
                self.assertTrue(self.call(cmd, fail=True)['conflict'])
                self.assertEqual(hook.readlink(), active)
                self.assertTrue((hook.parent / 'chain').is_symlink())
        old.write_bytes(original)
        self.apply(cmd='rollback')
        self.assertEqual(hook.readlink(), old)

    def test_hooks_not_upgraded_implicitly(self):
        self.apply('--hooks', '--skills')
        (self.repo / 'hooks/pre-push').write_text('new')
        self.call('plan', '--skills', fail=True)
        self.assertNotEqual((self.home / '.config/git/hooks/pre-push').read_text(), 'new')

    def test_full_legacy_migration_keeps_aliases_and_settings(self):
        legacy = self.base / 'legacy'
        shutil.copytree(self.repo, legacy)
        self.skill.parent.mkdir(parents=True)
        self.skill.symlink_to(legacy / 'skills/minder')
        alias = self.home / '.config/goose/skills/minder'
        alias.parent.mkdir(parents=True)
        alias.symlink_to(self.skill)
        hook = self.home / '.config/git/hooks/pre-commit'
        hook.parent.mkdir(parents=True)
        hook.symlink_to(legacy / 'hooks/forward')
        tool = self.home / '.local/bin/minder-check'
        tool.parent.mkdir(parents=True)
        tool.symlink_to(legacy / 'bin/minder-check')
        config = self.home / '.gitconfig'
        config.write_text('[core]\n hooksPath = ~/.config/git/hooks\n')
        before = config.read_bytes()
        flags = ['--skills', '--tools', '--hooks', '--migrate-from', legacy]
        plan = self.apply(*flags)
        self.assertEqual(plan['inventory']['globalHooks'], 'bundle-location')
        self.assertEqual(alias.resolve(), self.skill.resolve())
        self.assertNotEqual(alias.resolve(), legacy / 'skills/minder')
        self.assertEqual(len({p.resolve() for p in alias.parent.glob('*/SKILL.md')}), 5)
        self.assertEqual(set(self.apply(*flags)['actions'].values()), {'reuse', 'skip'})
        self.apply(cmd='rollback')
        self.assertEqual(alias.resolve(), legacy / 'skills/minder')
        self.assertEqual(hook.resolve(), legacy / 'hooks/forward')
        self.assertEqual(tool.resolve(), legacy / 'bin/minder-check')
        self.assertEqual(config.read_bytes(), before)
        self.assertFalse((alias.parent / 'correct').is_symlink())
