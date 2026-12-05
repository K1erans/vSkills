export function now() {
  const pinned = process.env.TASKLOG_NOW;
  return pinned ? Date.parse(pinned) : Date.now();
}
