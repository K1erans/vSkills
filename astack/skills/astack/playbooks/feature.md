# Feature

1. Read the code the change touches, and the callers. Find how the project already does similar things.
2. Decide the data's shape and where the change belongs. If it crosses several modules or the right shape isn't clear, use `design.md` first.
3. Build the thinnest version that works end to end, then widen it. Check each step.
4. Test the behavior and the edges the request implies: empty, huge, repeated, out of order, failing halfway.
5. Use it the way the user will, and look at the result.
6. If a mistake would be expensive (security, stored data, money, anything that acts on its own), use `review.md`.
7. Run the project's full checks once at the end.

Report what it does now, how you checked it and what you left out.
