export function formatDuration(ms) {
  const minutes = Math.round(ms / 60000);
  const hours = Math.floor(ms / 3600000);
  return `${hours}h${String(minutes % 60).padStart(2, '0')}m`;
}
