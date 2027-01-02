# Fixed (2027-01-02, the web view asks Google for nothing)

- With `--web`, every viewer's browser loaded the drawing engine and the fonts from Google's servers. It now gets them from
  OrchestrANT itself, which ships both. The same holds for the benchmark viewer.
