import test from 'node:test';
import assert from 'node:assert/strict';
import { parseCourse, cleanLesson } from './catalog.mjs';

const one = '| [K1 · Tổ chức dữ liệu](../lessons/a.md) | | |';
const two = '| [K2 · Chia tập](../lessons/b.md) | | |';
const header = '## Dữ liệu\n';
test('Reordering, editing and removing a lesson preserve its URL and progress key', () => {
  const { lessons } = parseCourse(header + two + '\n' + one);
  const after = parseCourse(header + one.replace('a.md', 'moved.md').replace('Tổ chức', 'Đổi tên'));
  assert.equal(after.lessons.length, 1);
  assert.equal(after.lessons[0].url, lessons[1].url);
  assert.equal(after.lessons[0].id, lessons[1].id);
  assert.equal(after.lessons[0].file, 'lessons/moved.md');
  assert.equal(parseCourse(header + two + '\n## Khác\n' + one).chapters.length, 2);
});
test('Reject ambiguous and out-of-tree paths', () => {
  for (const row of [one, two.replace('K2', 'k1'), two.replace('b.md', 'a.md'),
    two.replace('../lessons', '../../outside'), two.replace('K2 · ', '')]) {
    assert.throws(() => parseCourse(header + one + '\n' + row));
  }
});
test('An ordinary Markdown page needs no hand-written navigation', () => {
  assert.equal(cleanLesson('# Ví dụ\n\nDòng 1\n\n## Thử'), 'Dòng 1\n\n## Thử');
});
