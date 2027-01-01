const paths = {
  menu: 'M3 5h18M3 12h18M3 19h18',
  close: 'M5 5l14 14M19 5 5 19',
  search: 'M17 17l5 5M18 10.5A7.5 7.5 0 1 1 3 10.5a7.5 7.5 0 0 1 15 0Z',
  moon: 'M21.4 13.3A9.6 9.6 0 1 1 10.7 2.6a7.5 7.5 0 0 0 10.7 10.7Z',
  sun: 'M12 1v2m0 18v2M1 12h2m18 0h2M4 4l1.5 1.5m13 13L20 20M4 20l1.5-1.5m13-13L20 4M17 12a5 5 0 1 0-10 0 5 5 0 0 0 10 0Z',
  bookmark: 'M6 3h12a1 1 0 0 1 1 1v17l-7-4-7 4V4a1 1 0 0 1 1-1Z',
  next: 'M4 12h16m-7-7 7 7-7 7', back:'M20 12H4m7-7-7 7 7 7',
  arrow: 'm8 5 7 7-7 7', down:'m5 9 7 7 7-7',
  check: 'm4 12 5 5L20 6',
  clock: 'M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0ZM12 6v6l4 2',
  layers:'M2 7l10-5 10 5-10 5ZM2 12l10 5 10-5M2 17l10 5 10-5',
  book:'M12 6Q6 2 2 4v15q5-2 10 2 5-4 10-2V4q-5-2-10 2v15',
  play:'M6 4q0-1 1 0l12 7q1 1 0 2L7 20q-1 1-1 0Z',
  term:'M3 3h18v18H3ZM7 8l4 4-4 4m6 0h4',
  chip:'M5 5h14v14H5ZM9 9h6v6H9ZM9 2v3m6-3v3M9 19v3m6-3v3M2 9h3m-3 6h3m14-6h3m-3 6h3',
  sliders:'M3 7h4m4 0h10M3 17h10m4 0h4M7 4h4v6H7Zm6 10h4v6h-4Z',
  bot:'M12 6V2m-2 0h4M7 7h10q3 0 3 3v7q0 3-3 3H7q-3 0-3-3v-7q0-3 3-3ZM8 12v2m8-2v2m-6 3h4M2 12v3m20-3v3',
  data:'M4 6c0-5 16-5 16 0s-16 5-16 0v12c0 5 16 5 16 0V6M4 12c0 5 16 5 16 0',
  activity:'M2 12h5l3-9 4 18 3-9h5',
  transfer:'M4 7h15l-4-4M20 17H5l4 4',
  expand:'M9 4H4v5M15 4h5v5M9 20H4v-5m11 5h5v-5'
};
export const icon = name => `<svg class="icon ${name}" viewBox="0 0 24 24" aria-hidden="true" fill="${name==='play'?'currentColor':'none'}" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="${paths[name]}"/></svg>`;
export const github = '<svg viewBox="0 0 24 24" fill="currentColor" class="icon git" aria-hidden="true"><path d="M12 .7a11.6 11.6 0 0 0-3.67 22.6c.58.1.79-.25.79-.56v-2.17c-3.23.7-3.91-1.38-3.91-1.38-.53-1.34-1.29-1.7-1.29-1.7-1.05-.73.08-.71.08-.71 1.16.08 1.78 1.2 1.78 1.2 1.04 1.76 2.72 1.26 3.38.96.1-.75.4-1.27.73-1.56-2.58-.3-5.29-1.28-5.29-5.72 0-1.26.45-2.3 1.19-3.11-.12-.29-.51-1.47.11-3.07 0 0 .98-.3 3.2 1.2a11.1 11.1 0 0 1 5.8 0c2.22-1.5 3.2-1.2 3.2-1.2.62 1.6.23 2.78.11 3.07.74.81 1.19 1.85 1.19 3.11 0 4.46-2.72 5.42-5.31 5.71.42.36.79 1.06.79 2.15v3.22c0 .31.21.67.8.56A11.6 11.6 0 0 0 12 .7Z"/></svg>';
