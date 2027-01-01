// Run before the first paint. Reading also works without persistent storage.
try {
  const mode = localStorage.getItem('ae.theme');
  document.documentElement.dataset.mode = mode === 'dark' ? 'dark' : 'light';
  document.documentElement.dataset.font = localStorage.getItem('ae.font') || 'normal';
} catch {}
if ('scrollRestoration' in history && /\/bai-[\w-]+\.html$/.test(location.pathname))
  history.scrollRestoration = 'manual';
