# Changed (2027-01-01, a faster Linux lane)

- A pull request's Linux lane took 32 minutes. The 116 compiled modules of each wheel now build side by side, the tests run
  on every core, and the Rust module's dependencies come from a compiler cache
  ([the numbers](https://github.com/Kataglyphis/ANTfrastructure/blob/develop/docs/python-lane-speed.md)).
- The agent benchmark's self test gives a killed child process up to ten seconds to end. It looked at once, which failed
  on a busy machine.
- `pytest-xdist` joins the `test` extra. The Linux lane is the one that uses it so far.
