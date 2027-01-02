import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import assert from 'node:assert/strict';
import { source, extension, parseCourse, cleanLesson } from './catalog.mjs';
import { render } from './render.mjs';
import { views } from './views.mjs';

const root = fileURLToPath(new URL('../', import.meta.url));
process.chdir(root);
const out = 'web/dist', vendor = out + '/vendor';
const read = p => fs.readFileSync(p,'utf8');
const write = (p, text) => fs.writeFileSync(out+'/'+p, text);
const copy = (p,dst) => fs.copyFileSync(p,out+'/'+dst);
const repo = 'https://github.com/' + (process.env.GITHUB_REPOSITORY || 'lehoangnnx/ai-engineering');
const course = parseCourse(read(source), read(extension));
const { lessons } = course;
const routes = new Map(lessons.map(l=>[l.file,l.url]));
const pages = [...lessons];
routes.set('README.md','index.html');
for (const file of ['RESOURCES.md', ...['practice','reference','research','live','labs','projects','agents','deep','paths']
  .flatMap(dir=>fs.globSync(dir+'/**/*.md')).sort()]) {
  if (routes.has(file) || /(^|\/)[.]/.test(file)) continue;
  const url = file==='RESOURCES.md' ? 'thu-vien.html' : 'doc-'+file.slice(0,-3).replaceAll('/','-').toLowerCase()+'.html';
  if (![...routes.values()].includes(url)) {
    routes.set(file,url);
    pages.push({ file, url, title: read(file).match(/^# (.+)/m)?.[1] || file });
  } else throw Error('URL bị trùng ' + url);
}
fs.rmSync(out,{recursive:true,force:true});
fs.mkdirSync(vendor,{recursive:true});
function localImage(file) {
  assert(/\.(png|webp|gif|jpeg|jpg|avif|svg)$/i.test(file) && fs.realpathSync(file).startsWith(process.cwd()+path.sep),file);
  const url = 'media/'+file;
  fs.mkdirSync(path.dirname(out+'/'+url),{recursive:true});
  copy(file,url);
  return encodeURI(url);
}
const {home, reader, shell} = views(course,repo);
for (const page of pages) {
  const md = read(page.file);
  page.md = page.id ? cleanLesson(md) : md.replace(/^# [^\n]+\n+/, '');
  page.minutes = Math.max(1, Math.ceil(page.md.replace(/\]\([^)]+\)/g,']').split(/\s+/).length/170));
}
const catalog = [];
let diagrams=0, math=0;
for (const page of pages) {
  let {body,toc} = render(page, page.md, routes, repo, localImage);
  if (page.file==='projects/triage/README.md') {
    const marker='<a id="thu-cham"></a>';
    assert.ok(body.includes(marker));
    const {runs}=JSON.parse(read('projects/triage/measurements.json'));
    // Only publish the score triples. External dataset texts stay out of Pages.
    const matrix=runs.filter(r=>['qwen3.5:9b','gemma3:12b'].includes(r.model))
      .map(({model,split,intent,support})=>({model,split,intent,support}));
    assert.equal(matrix.length,14);
    const payload=JSON.stringify(matrix).replaceAll('<','\\u003c');
    body=body.replace(marker,marker+`<section class="triage" aria-label="Thử chấm kết quả">
      <div class="triage-filters">
        <label>Model<select id="tr-model"><option value="qwen3.5:9b">Qwen3.5 9B</option><option value="gemma3:12b">Gemma 3 12B</option></select></label>
        <label>Tập câu<select id="tr-set"><option value="prior">128 câu cũ</option><option value="vn">64 câu tiếng Việt cũ</option><option value="pairs">32 câu theo cặp mới</option><option value="bank">64 câu GreenNode</option><option value="all">Toàn bộ 224 câu</option></select></label>
      </div>
      <label>Chi phí một đề nghị nhầm so với một ca bỏ sót
        <strong id="tr-factor"></strong><input id="tr-cost" type="range" min="1" max="30" value="5"></label>
      <div aria-live="polite" id="tr-out"></div>
      <small>Điểm phạt chỉ để thử giả định. Chỉ cột yêu cầu mới được dùng khi xem xét quyền tạo đề nghị.</small>
      <script type="application/json" id="tr-data">${payload}</script>
      <script defer src="triage.js"></script>
    </section>`);
    copy('web/triage.js','triage.js');
  }
  if (page.id) {
    assert(!body.includes('** · [←') && !body.includes('practice/map.md#chang-'),page.file);
    for (const [,id] of page.md.matchAll(/<a id="([\w-]+)">/g)) assert(body.includes('id="'+id+'"'), page.file+'#'+id);
    const {id,title,url,chapter,index} = page;
    catalog.push({id,title,url,chapter,index,headings:toc.map(h=>h.title), text:page.md.replace(/```[\s\S]*?```/g," ").replace(/\]\([^)]+\)/g,"]").replace(/\s+/g," ")});
    diagrams += (body.match(/class="mermaid"/g)||[]).length;
    math += (body.match(/class="formula/g)||[]).length;
  }
  write(page.url, shell(page,reader(page,{body,toc})));
}
write('index.html',shell(null,home()));
write('catalog.js','window.lessons = '+JSON.stringify(catalog).replaceAll('<','\\u003c')+';\n');
write('.nojekyll','');
for (const target of ['app.js','theme.js','style.css','cover.svg','mark.svg']) copy('web/'+target,target);

// Everything served by Pages lives in this allowlist. No workspace or model data.
if (!process.argv.includes('--html-only')) {
  const mods = 'web/node_modules/';
  for (const [pkg,files] of Object.entries({
    'katex':['dist/katex.min.js','dist/katex.min.css'],
    'mermaid':['dist/mermaid.min.js'],
    'prismjs':[], '@fontsource/be-vietnam-pro':[]
  })) {
    for (const file of files) copy(mods+pkg+'/'+file,'vendor/'+path.basename(file));
    const license=fs.readdirSync(mods+pkg).find(s=>/^license(\.|$)/i.test(s));
    if (license) copy(mods+pkg+'/'+license, 'vendor/'+path.basename(pkg)+'-license.txt');
  }
  write('vendor/prism.js',['prism.js', ...['python','bash','json','sql','http'].map(l=>'components/prism-'+l+'.min.js')]
    .map(f=>read(mods+'prismjs/'+f)).join('\n;\n'));
  fs.mkdirSync(vendor+'/fonts');
  for (const file of fs.globSync(mods+'katex/dist/fonts/*')) copy(file,'vendor/fonts/'+path.basename(file));
  let faces='';
  for (const weight of [400,500,600,700,800]) {
    for (const [range,code] of [['vietnamese','U+0102-0103,U+0110-0111,U+0128-0129,U+0168-0169,U+01A0-01A1,U+01AF-01B0,U+0300-0301,U+0303-0304,U+0308-0309,U+0323,U+0329,U+1EA0-1EF9,U+20AB'],['latin','U+0000-00FF,U+2000-206F,U+20AC,U+2122,U+2190-2199,U+2212,U+FEFF']]) {
      const f='be-vietnam-pro-'+range+'-'+weight+'-normal.woff2';
      copy(mods+'@fontsource/be-vietnam-pro/files/'+f,'vendor/'+f);
      faces += `@font-face{font-family:Be;font-style:normal;font-weight:${weight};font-display:swap;src:url("vendor/${f}") format("woff2");unicode-range:${code}}\n`;
    }
  }
  write('style.css',faces+read('web/style.css')+'\n'+read('web/triage.css'));
}
for (const url of new Set(routes.values())) {
  const text=read(out+'/'+url);
  for (const [,dest] of text.matchAll(/href="([^"#?]*\.html)(?:[?#].*?)?"/g)) {
    if (!dest.includes('://')) assert(fs.existsSync(out+'/'+dest),url+' → '+dest);
  }
}
console.log(`Built ${lessons.length} lessons, ${pages.length-lessons.length} supporting pages, ${diagrams} lesson diagrams and ${math} formulas`);
