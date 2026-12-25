# Refactor

The structure changes. The behavior doesn't.

1. Pin the behavior first with tests or a recording of real output. Types and lint don't count.
2. Name the shape the code would have if it were written today. If you can't say what gets simpler, stop.
3. Delete what's dead or redundant before you move anything.
4. Move in small steps that keep the pin green. Take every caller along and leave no second way behind. Search strings and docs for old names too.
5. Compare old and new output on real input.
6. If the result isn't easier to read, throw it away.

Keep bugs you find out of this change. Report them, or fix them separately.
