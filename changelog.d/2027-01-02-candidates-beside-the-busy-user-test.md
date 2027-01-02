# Fixed (2027-01-02, a sandbox test no longer fails beside the busy-user test)
- The sandbox limits how many processes a user may run, counted over the whole user. Two tests start 72 sleeping threads on purpose. A candidate that another test worker ran at that moment could not start a process and its test failed. Each worker now leaves room for the others. The sandbox itself is unchanged.
