# Fixed (2027-01-02, a wheel never carries old C code)

- A second wheel built in the same folder kept the C files of the first. A changed compiler setting did not reach it. Each
  build writes them again now. Lanes start from a fresh checkout, so a released wheel was never affected.
