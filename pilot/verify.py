"""Compile and execute the receipt journey, outside the source tree."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import time


def exercise(root, out):
    start = time.monotonic()
    subprocess.run(['tsc', '--strict', '--target', 'ES2022', '--module', 'commonjs',
                    '--incremental', '--tsBuildInfoFile', out / 'state', '--outDir', out,
                    'test.ts'], cwd=root, check=True)
    subprocess.run(['node', out / 'test.js'], cwd=out, check=True)
    return round(time.monotonic() - start, 4)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--baseline', action='store_true')
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / 'src'
        out = Path(tmp) / 'build'
        for path in Path(__file__).resolve().parent.glob('*.ts'):
            root.mkdir(exist_ok=True)
            shutil.copyfile(path, root / path.name)
        results = {'cold_s': exercise(root, out)}
        if args.baseline:
            with (root / 'shared.ts').open('a') as file:
                file.write('\n// Equivalent edit\n')
            results['incremental_s'] = exercise(root, out)
            results['noop_s'] = exercise(root, out)
        print(json.dumps(results))


if __name__ == '__main__':
    main()
