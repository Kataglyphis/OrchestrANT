# Fixed (2027-01-02, a full runner is retried in releases too)

- A job that got a runner with too little disk starts again by itself in four more workflows: on request, nightly, release
  and the licence mutations. There it stayed red until somebody started it again. A refused GPU job still needs
  *Re-run all jobs* ([why](../docs/source/getting-started.md#windows-directml-candidate)).
