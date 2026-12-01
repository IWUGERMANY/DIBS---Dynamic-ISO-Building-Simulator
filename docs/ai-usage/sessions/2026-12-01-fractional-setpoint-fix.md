# Fractional setpoint correction prepared

Date 2026-12-01, Codex. Branch fix/fractional-setpoint-control.
User asked to continue after the MZA pilot exposed a native control-sign bug.
Base commit: a63398698bf7fa09080fb640be52a74fdcef9237. Gitstatus/branch/remotes inspected before edits.
Source demand selector inspected, plus energy-demand interpolation and imports.
Only two threshold comparisons and a named numerical tolerance changed.
Original README, night control and installed packages preserved.

Six focused regression tests added, covering flags, numerical bounds, integer
behavior, actual source import and 45 physical RC-solver hours. Packaged source
constructor differs from legacy: initial legacy test failed on unsupported
fixture kwargs, then fixture adapted to actual signature and class arguments.
Core six tests passed; legacy entire suite thirteen tests passed. Saved actual
unittest output under docs/validation. Existing deprecation warnings suppressed
only for the recorded test command, not in product code.

Eight additional full-year packaged-source parity runs in verification repo
match the archived local diagnostic pilot on all hourly fields. See focused
documentation for scope and tolerance. No private input copied into this repo,
no full-stock run, no MZA runtime gains invented. No independent human review
claimed. Dedicated review branch; no merge or PyPI publish performed.
Rollback by normal revert. Git mapping: containing fix commit, hash to be
recorded only after it exists. Commands: source reads, unittest discover,
diff check, source-controlled Git operations. Original failed PowerShell script
invocation had a quoting/parser error and changed no files; rerun correctly.

Published fix commit 92e09cf, branch pushed normally. Draft PR:
https://github.com/IWUGERMANY/DIBS---Dynamic-ISO-Building-Simulator/pull/14
No merge or release performed. Source parity proof efd7ddf is pushed to
test/core-control-candidate in the private verification repository.
