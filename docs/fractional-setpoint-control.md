# Fractional setpoint demand control

The demand selector rounded free air temperature to 0.1 C before comparing it
with unrounded heating/cooling setpoints. With fractional MZA values this can
select a mode whose calculated load has the opposite sign. For example,
free air 20.64 C rounds to 20.6 C and incorrectly requests heating towards
20.63 C. Similarly 24.36 C rounds to 24.4 C and requests cooling towards
24.37 C.

The fix compares the unchanged free-air calculation directly to the setpoint,
with a 1e-9 C numerical tolerance. It changes only the heating/cooling demand
flags; it does not clamp negative loads or round the input setpoints. Night
flushing control and physical heat-flow equations are untouched.

## Behavior change

Even integer setpoints lose the previous artificial approximately +/-0.05 C
rounding deadband. A free temperature 19.99 C at a 20 C heating setpoint now
requests heating. Existing annual results may therefore change slightly;
this is an intentional consistency fix, not bit-identical compatibility.
A numerical tolerance is not a new comfort or seasonal-control policy.

## Verification

Six focused tests cover the original counterexamples, equality and tolerance,
integer thresholds, 4503 temperature/setpoint combinations, importing the actual
repository source, and 45 real RC-solver single-hour cases with both heating
and cooling. Heating demand is nonnegative, cooling demand nonpositive.
The original DIBS repository also passes its seven existing BRE mapping tests.
Exact test results for this repository: validation/fractional-setpoint-tests.txt.

The packaged core candidate was additionally imported from its source checkout
in the existing verification environment. Eight full-year cases (70080 hours)
were compared to the previously archived precise-control pilot, including all
saved hourly fields. All fields match within 1e-12 relative / 1e-9 absolute
tolerance; actual maximum observed difference is recorded in the parity report.
This check does not claim a new full-stock run or revalidate all building
classes. Private input files and real building IDs are not included here.

Report location in the private verification repository:
outputs/core-control-candidate-2026-12-01/parity.json

## Scope and rollout

The correction is prepared on fix/fractional-setpoint-control for review.
It has not been merged or published as a new PyPI package, and the pinned
verification environment has not been replaced. Before future production
runs, merge/release the intended implementation and deliberately update its
pinned source/package. Keep earlier run fingerprints with earlier results.

There are two maintained source locations: legacy iso_simulator/building_physics.py
and packaged DibsComputingCore/src/dibs_computing_core/iso_simulator/model/building.py.
Their constructors differ; the regression fixtures reflect those interfaces.
The original README is preserved. Rollback is a normal revert of the focused
fix; do not overwrite historical simulation output.
