import { posix as path } from 'node:path';

export const source = 'practice/map.md';

export const extension = 'paths/master/README.md';

// The GitHub-friendly syllabus is also the manifest. URLs and progress use the
// stable ID (not the ordinal, file name, accent marks, or chapter position).
export function parseCourse(markdown, extra = "") {
  const chapters = [];
  const lessons = [];
  let section;
  const ids = new Set(), paths = new Set();
  const lines = (file, text) => text.split(/\r?\n/).map(line=>[file,line]);
  for (const [manifest,line] of [...lines(source,markdown),...lines(extension,extra)]) {
    if (line.startsWith('## ')) {
      section = { title: line.slice(3).replace(/^\d+[–-]\d+ · /, '').trim(), items: [] };
      continue;
    }
    if (!line.startsWith('| [')) continue;
    const match = line.match(/^\| \[([a-zA-Z0-9_-]+) · ([^\]]+)\]\(([^)#]+\.md)\)\s*(?:· [0-9/]+\s*)?\|/);
    if (!match || !section?.title) throw new Error('Vui lòng kiểm tra dòng mục lục ' + line);
    const [, id, title, href] = match;
    const file = path.join(path.dirname(manifest), href);
    const url = 'bai-' + id.toLowerCase() + '.html';
    if (!title.trim() || ids.has(url) || paths.has(file) || file.startsWith('../') ||
        path.isAbsolute(href) || href.includes('\\') || !/^[\w./-]+$/.test(file)) {
      throw new Error('Trùng hoặc sai mã bài/đường dẫn ' + line);
    }
    if (!section.items.length) chapters.push(section);
    const item = { id, title: title.trim(), file, url, index: lessons.length, chapter: chapters.length - 1 };
    ids.add(url);
    paths.add(file);
    lessons.push(item);
    section.items.push(item);
  }
  if (!lessons.length) throw new Error('Không có bài nào trong ' + source);
  return { chapters, lessons };
}

export function cleanLesson(markdown) {
  // Remove only handbook chrome. Keep questions, details and hand-written links.
  return markdown.replace(/^# [^\n]+\n+/, '')
    .replace(/^\*\*\d+\/\d+\*\* · .*?\]\(#tu-kiem-tra\)\n+/, '')
    .replace(/^\*\*\[Bài (?:tiếp theo · |thực hành cuối khóa).*? →\]\(.*\)\*\*\n\n\[← [^\n]+\*\*\d+\/\d+\*\*\s*$/m, '')
    .trim();
}

export function slug(label) {
  return label.toLowerCase().replace(/[^\p{L}\p{N}_ -]/gu, '').replace(/ /g, '-');
}
