# Bug fix

1. Make it happen. If it won't, tighten the conditions or add logging until it does. No fix comes before that.
2. List what could cause it. Pick the check that rules out the most, run it, and repeat until one cause is left. The history of the lines involved often names it.
3. Confirm the cause by watching it happen, not by reasoning alone.
4. Turn the reproduction into a failing test when that is cheap.
5. Fix the cause with the smallest change the evidence supports. Undo anything you tried along the way.
6. Run the first reproduction again, the real one. Then look for the same mistake elsewhere.

Report what was broken, why, the fix, and the reproduction failing before and passing after. If you never reproduced it, say so and call the fix a guess.
