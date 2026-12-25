# Performance

1. Measure the real case, several times, and write down the number, the machine's state and the spread.
2. Profile to find what limits it. Reading the code gives you suspects, not answers.
3. Try the cheapest kind of fix first: don't do the work, do it once, do it less often, do it later, do it side by side, and only then do it faster.
4. Change one thing, measure the same way, and keep it only if the gain is clearly bigger than the spread.
5. Check that the output is still right, and that the work still happened.

Stop when the target is met. Report before, after, how you measured, and what limits it now.
