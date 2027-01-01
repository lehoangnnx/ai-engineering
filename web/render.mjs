import { Marked } from 'marked';
import { posix as path } from 'node:path';
import { slug } from './catalog.mjs';

export const esc = text => String(text).replace(/[&<>"']/g, ch =>
  ({'&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;', "'":'&#39;'}[ch]));
const plain = html => html.replace(/<[^>]*>/g, '').replaceAll('&amp;', '&').replaceAll('&#39;', "'").replaceAll('&quot;', '"');

function formula(block) {
  const name = block ? 'mathBlock' : 'mathInline';
  return {
    name, level: block ? 'block' : 'inline',
    start: src => src.indexOf(block ? '$$' : '$'),
    tokenizer(src) {
      const m = (block ? /^\$\$\s*([\s\S]+?)\s*\$\$(?:\n|$)/ : /^\$([^\s$](?:[^$\n]*?[^\s$])?)\$(?!\d)/).exec(src);
      if (m) return { type: name, raw: m[0], text: m[1] };
    },
    renderer: t => block ? '<div class="formula display">' + esc(t.text) + '</div>\n'
                          : '<span class="formula">' + esc(t.text) + '</span>'
  };
}

export function render(page, md, routes, repo, imagePath) {
  const toc = [], ids = new Set();
  function hrefOf(href, isImage = false) {
    if (href.startsWith('#') || /^https?:\/\//i.test(href)) return href;
    if (/^mailto:/i.test(href) && !isImage) return href;
    if (/^[^/]*:|^[/\\]|[\x00-\x1f]/.test(href)) return '';
    const [pathname, fragment] = href.split('#');
    const file = path.join(path.dirname(page.file), decodeURIComponent(pathname));
    if (file.startsWith('../') || /(^|\/)\.|\\/.test(file)) return '';
    if (isImage) return imagePath(file);
    const target = routes.get(file) || repo + '/blob/main/' + encodeURI(file);
    return target + (fragment ? '#' + fragment : '');
  }
  const engine = new Marked({
    gfm: true,
    extensions: [formula(true), formula(false)],
    renderer: {
      html({text}) {
        // Only allow native answer toggles and named fragment targets used by the book.
        return text.split(/(<\/?(?:summary|details)>|<a id="[\w-]+">|<\/a>)/g)
          .map((s,i) => i % 2 ? s : esc(s)).join('');
      },
      heading({ depth, tokens }) {
        const body = this.parser.parseInline(tokens), title = plain(body);
        const base = slug(title) || 'muc';
        let id = base, i = 0;
        while (ids.has(id)) id = base + '-' + (++i);
        ids.add(id);
        if (depth === 2) toc.push({ title, id });
        return `<h${depth} id="${esc(id)}">${body}</h${depth}>\n`;
      },
      code({lang, text}) {
        const type = (lang || 'text').split(/\s/)[0].toLowerCase();
        if (type === 'mermaid') {
          return `<figure class="diagram"><button type="button" data-enlarge>Phóng to</button><pre class="mermaid">${esc(text)}</pre></figure>`;
        }
        return `<div class="snippet"><div><span>${esc(type)}</span><button type="button" data-copy>Sao chép</button></div><pre><code class="language-${esc(type)}">${esc(text)}</code></pre></div>`;
      },
      link({ href, tokens, title }) {
        const destination = hrefOf(href), label = this.parser.parseInline(tokens);
        return destination ? `<a href="${esc(destination)}"${title?' title="'+esc(title)+'"':''}>${label}</a>` : label;
      },
      image({ href, text, title }) {
        const src = hrefOf(href, true);
        return src ? `<button type="button" class="photo" data-enlarge aria-label="Phóng to ảnh"><img src="${esc(src)}" alt="${esc(text)}" title="${esc(title || text)}" decoding="async"></button>` : esc(text);
      }
    }
  });
  const body = engine.parse(md.replace(/<!--[\s\S]*?-->/g,'')
    .replace(/^(<a id="[\w-]+"><\/a>)$/gm,'$1\n')
    .replace(/^(<details>)(<summary>)/gm,'$1\n$2')
    .replace(/<\/summary>\n(?!\n)/g,'</summary>\n\n'))
    .replace(/<p>(<a id="[\w-]+"><\/a>)<\/p>/g,'$1')
    .replaceAll('<table>', '<div class="table" tabindex="0"><table>')
    .replaceAll('</table>', '</table></div>');
  return {body, toc};
}
