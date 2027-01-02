# Changed (2027-01-02, pull requests reuse the Rust module)

- A pull request no longer compiles an unchanged `orchestrant._oxidant`, which took about five minutes of each Linux run. It
  takes the module that the same sources, compilers and settings gave on `develop`. The nightly and a release always compile.
