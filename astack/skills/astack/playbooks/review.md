# Review

Use a fresh agent if you can. Give it the goal, the diff and how to run the project, but not your opinion of it.

Its job is to make the change fail:

- Run it with hostile, empty, huge and repeated input, and stop it halfway.
- Look past the diff at who else calls this, reads this data or relies on the old behavior.
- Compare it with what was asked. What's missing, and what's extra?
- Check that each new test fails when the behavior it covers is broken.

Each finding needs a command or input that shows it. Sort them:

- **Serious:** wrong result, lost data, crash, hang, security hole.
- **Minor:** everything else.

Fix the serious ones, each with a test that failed first. List the minor ones. Review again only if the fixes rewrote a large part.
