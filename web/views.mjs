import { icon as i, github } from './icons.mjs';
import { esc } from './render.mjs';

const rank = n => String(n+1).padStart(2,'0');
const close = '<button class="square" data-close aria-label="Đóng">'+i('close')+'</button>';
const primary = (href, label, icon, attr) => `<a class="cta" href="${href}" ${attr}>${i(icon)}<span>${esc(label)}</span></a>`;

export function views({chapters, lessons}, repo) {
  const symbols = ['term','chip','sliders','bot','data','activity'];
  const chapterRows = (selected, home) => chapters.map((c, n) =>
    `<details id="chang-${n+1}" data-chapter="${n}" ${n===selected?'open':''}>
      <summary>${home ? `<span class="chip c${n%6}">${i(symbols[n%6])}</span>`:''}
        <span class="ctitle"><small>Chặng ${rank(n)}</small>${esc(c.title)}</span>
        <span class="cnum" title="Số bài đã hoàn thành"><b>0</b>/${c.items.length}</span>${i('down')}
      </summary>
      ${c.items.map(l=> `<a data-lesson="${l.id}" href="${l.url}">
        <span class="indicator">${i('check')}${i('play')}</span>
        <span class="code">${l.id}</span><span class="name">${esc(l.title)}</span>
        ${home ? `<span class="time">${i('clock')}${l.minutes} phút</span>` : ''}
      </a>`).join('')}
    </details>`).join('');

  function home() {
    return `<main class="overview" id="main">
      <section class="cover">
        <div>
          <div class="meta">${i('layers')} ${chapters.length} chặng<span></span>${i('book')} ${lessons.length} bài học</div>
          <h1>AI Engineering</h1>
          <p>Từ Python đến hệ thống AI trong doanh nghiệp. Thử sức với RAG, agent, hóa đơn, SQL, trợ lý lập trình, hội thoại và gợi ý sản phẩm.</p>
          ${primary(lessons[0].url, 'Bắt đầu học', 'play', 'data-start')}
          <span class="last" data-last></span>
          <div class="project-links"><a href="doc-paths-master-readme.html" data-master>Bản đồ kiến thức →</a><a href="doc-projects-field-readme.html" data-field>7 dự án chạy thật</a><a href="doc-projects-architecture-readme.html" data-architecture>Kiến trúc AI · K1–K4</a><a href="doc-projects-quotes-readme.html" data-project>Dự án báo giá</a></div>
        </div>
        <img src="cover.svg" alt="Gà con màu tím đeo tai nghe, gõ máy tính trên chồng sách." width="520" height="330" fetchpriority="high">
      </section>
      <div class="columns">
        <section aria-labelledby="outline" class="syllabus">
          <div class="bar"><h2 id="outline">Nội dung khóa học</h2><button data-expand>Mở tất cả ${i('down')}</button></div>
          <div class="list">${chapterRows(0,true)}</div>
          <p class="subtle"><a class="link" href="doc-research-industry.html">Từ JD đến bài học</a> · Thời gian đọc ước tính, chưa tính phần tự thực hành.</p>
        </section>
        <aside class="personal">
          <section class="stat">
            <div class="bar"><h2>Tiến độ của bạn</h2><button data-transfer class="square" aria-label="Chuyển tiến độ giữa các thiết bị" title="Sao lưu hoặc khôi phục">${i('transfer')}</button></div>
            <div class="numbers"><strong data-percent>0%</strong><span><b data-count>0</b>/${lessons.length} bài hoàn thành</span></div>
            <progress max="${lessons.length}" value="0" aria-label="Đã hoàn thành"></progress>
            <p data-hint>Vị trí đọc tự lưu trên trình duyệt này.</p>
            <button class="link" data-transfer>Chuyển tiến độ sang máy khác</button>
          </section>
          <section class="saved">
            <h2>${i('bookmark')} Bài đã lưu</h2>
            <div data-saved></div>
          </section>
        </aside>
      </div>
    </main>`;
  }

  function reader(page, { body, toc }) {
    const lesson = !!page.id;
    const prev = lessons[page.index-1], next = lessons[page.index+1];
    const pos = lesson ? `Bài ${rank(page.index)} / ${lessons.length}` : 'Tài liệu';
    const sidemenu = `<div class="list">${chapterRows(page.chapter ?? 0, false)}</div>`;
    return `<div class="reader">
    <aside class="rail" data-drawer aria-label="Danh sách bài học" id="drawer">
      <div class="bar"><h2>Mục lục</h2>${close}</div>
      <div class="sideprogress"><span><b data-count>0</b>/${lessons.length} bài hoàn thành</span><progress max="${lessons.length}" value="0" aria-label="Đã hoàn thành"></progress></div>
      ${sidemenu}
    </aside><div class="scrim" data-close></div>
    <main id="main" class="lesson">
      <div class="bar tools">
        <div class="meta">${lesson ? `<a href="index.html#chang-${page.chapter+1}">Chặng ${rank(page.chapter)}</a>${i('arrow')}` : ''}${pos}<span></span>${i('clock')} ${page.minutes} phút</div>
        <div><button type="button" class="square" data-font aria-label="Cỡ chữ" title="Đổi cỡ chữ">Aa</button>
        ${lesson?`<button type="button" data-save class="square" aria-pressed="false" aria-label="Lưu bài" title="Lưu bài">${i('bookmark')}</button>`:''}</div>
      </div>
      <h1>${esc(page.title)}</h1>
      ${toc.length ? `<details class="mini"><summary>Trong bài này ${i('down')}</summary>${outline(toc)}</details>`:''}
      <article>${body}</article>
      ${lesson ? `<div class="finish"><button data-complete aria-pressed="false">${i('check')}<span>Đánh dấu đã học xong</span></button></div>
      <div class="paging">${prev ? `<a href="${prev.url}">${i('back')} Bài ${prev.id}</a>`:'<a href="index.html">Mục lục</a>'}
      ${next ? primary(next.url,'Bài tiếp theo · '+next.id,'next','data-next') : primary('doc-practice-release-readme.html','Thử thách cuối khóa','next','data-next')}</div>`:
      `<div class="paging"><a href="index.html">${i('back')} Quay lại khóa học</a><a data-start href="${lessons[0].url}"><span>Vào học</span> ${i('next')}</a></div>`}
      <a class="source" href="${repo}/blob/main/${encodeURI(page.file)}">${github} Xem bản Markdown trên GitHub</a>
    </main>
    <aside class="toc"><h2>Trong bài này</h2>${outline(toc)}<a class="source" href="#main">Về đầu trang</a></aside>
    </div>`;
  }
  function outline(toc) {
    return toc.map(x=>`<a href="#${esc(x.id)}">${esc(x.title)}</a>`).join('');
  }

  function shell(page, content) {
    const rev = (process.env.GITHUB_SHA || 'local').replace(/[^a-z0-9]/gi,'').slice(0,12);
    const isHome = !page;
    const navActive = isHome || page.id;
    const title = (isHome ? 'Khóa học thực hành' : esc(page.title)) + ' · AI Engineering';
    return `<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="course-revision" content="${rev}">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>${title}</title>
<meta name="description" content="${isHome?'Học AI Engineering bằng tiếng Việt qua Python, RAG, agent và các bài thực hành có lời giải.':esc(page.title)}">
<meta name="color-scheme" content="light dark">
<link rel="icon" href="mark.svg">
<link rel="stylesheet" href="style.css">
<script src="theme.js"></script>
${content.includes('class="formula')?'<link rel="stylesheet" href="vendor/katex.min.css"><script defer src="vendor/katex.min.js"></script>':''}
${content.includes('class="snippet"')?'<script defer data-manual src="vendor/prism.js"></script>':''}
${content.includes('class="mermaid"')?'<script defer src="vendor/mermaid.min.js"></script>':''}
<script defer src="catalog.js"></script>
<script defer src="app.js"></script>
</head>
<body data-page="${page?.id||''}" class="${isHome?'home':'reading'}">
<a class="skip" href="#main">Đến nội dung</a>
<header><div class="header">
  ${isHome?'':`<button class="square" aria-label="Mục lục" data-menu aria-controls="drawer" aria-expanded="false">${i('menu')}</button>`}
  <a class="brand" href="index.html"><img src="mark.svg" width="33" height="33" alt="">AI Engineering</a>
  <nav><a ${navActive?'aria-current="page"':''} href="index.html">Khóa học</a><a ${!navActive?'aria-current="page"':''} href="thu-vien.html">Thư viện</a></nav>
  <button class="search" data-search aria-label="Tìm bài học">${i('search')}<span>Tìm bài học</span><kbd>Ctrl K</kbd></button>
  <button class="square" data-theme aria-label="Đổi giao diện sáng tối" title="Đổi giao diện">${i('moon')}${i('sun')}</button>
  <a class="square gh" href="${repo}" title="GitHub" aria-label="GitHub">${github}</a>
</div>${isHome?'':'<div class="line"></div>'}</header>
${content}
<footer><a href="thu-vien.html">Thư viện tài liệu</a> · <a href="${repo}">GitHub</a> · <a href="${repo}/issues">Góp ý</a></footer>
<dialog id="search" aria-label="Tìm bài học"><div class="bar">${i('search')}<input type="search" aria-label="Tìm bài học" placeholder="Nhập tên bài, mã bài hoặc chủ đề…" autocomplete="off">${close}</div><div data-results></div></dialog>
<dialog id="zoom" aria-label="Xem hình phóng to"><div class="bar"><button data-scale="-1" aria-label="Thu nhỏ">−</button><button data-scale="1" aria-label="Phóng to">+</button>${close}</div><div class="canvas"></div></dialog>
<dialog id="transfer" aria-label="Chuyển tiến độ"><div class="bar"><h2>Chuyển tiến độ</h2>${close}</div>
<p>Tải tệp về máy hiện tại rồi mở tệp trên thiết bị mới. Tệp chứa vị trí đọc, bài đã lưu và bài đã hoàn thành. Hãy giữ tệp này cho riêng bạn.</p>
<button data-export class="cta">Tải tệp tiến độ</button><label>Nhập bản sao từ thiết bị khác<input type="file" accept=".json,application/json" data-import></label>
<p>Thao tác nhập sẽ hỏi lại trước khi thay tiến độ hiện tại.</p></dialog>
<div role="status" class="toast" aria-live="polite"></div>
</body></html>\n`.replace(/(src|href)="((?:vendor\/)?[\w.-]+\.(?:css|js|svg))"/g,
      (_,attr,file) => attr + '="' + file + '?v=' + rev + '"');
  }
  return {home, reader, shell};
}
