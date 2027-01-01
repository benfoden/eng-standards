# Feature map

Run `bin/verify` at the Git root. Proof: named test results on stderr and one JSON
record on stdout with head, dirty flag, prediction, status, duration and misses.
Keep records outside Git. A dirty run is not approval evidence.

| Journey and entry | Fixture / focused command | Expected proof |
| --- | --- | --- |
| Discover, install, upgrade, restore via `bin/eng` | `python3 -B -m unittest discover -s tests -p test_eng.py -v` | Clean and legacy homes, no leaked marker or provider switch, stable second apply, immutable old bytes, reject drift and foreign targets |
| Message and push guards via `hooks/` | `python3 -B -m unittest discover -s tests -p test_hooks.py` | Block forbidden refs and punctuation; preserve project input |
| Weekly and monthly local reports | `python3 -B -m unittest discover -s tests -p test_maintenance.py` | Disposable SQLite and fake command; lock, empty enrollment, private reports and mixed results |
| Rehearse review via `bin/minder-check land` | `python3 -B -m unittest discover -s tests -p test_check.py` | Temporary Git proof: eligible only for clean declared ownership and matching records; stale, gated, missing, dirty or unauthorized fails; no merge |
| Discounted receipt via `pilot/app.ts` | `python3 pilot/verify.py --baseline` | Compile shared pricing helper; 199 cents at 50% prints $1.00 in receipt string. Invalid discounts rejected. Three timings. |
| Gate and affected prediction | `python3 -B -m unittest discover -s tests -p test_ci.py` | Floor instead of nearest rounding still compiles but fails downstream; per-check and whole deadlines beat candidate requests |

The pilot is a local TypeScript fixture, not enrollment of another repo. For a real project,
use its existing verify script, map one user journey like the above and measure repeated
equivalent runs. [Optional browser proof](inventory.md) is separate from the headless gate.
