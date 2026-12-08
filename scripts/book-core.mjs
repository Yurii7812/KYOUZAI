export function compileBook(book, chapters, css) {
  const e=x=>String(x).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;").replace(/'/g,"&#39;");
  const inline=s=>{let out="",i=0;const re=/\*\*([^*\n]+)\*\*|`([^`\n]+)`|\[([^\]\n]+)\]\((https?:\/\/[^\s)]+)\)/g;for(const m of s.matchAll(re)){out+=e(s.slice(i,m.index));out+=m[1]?`<strong>${e(m[1])}</strong>`:m[2]?`<code>${e(m[2])}</code>`:`<a href="${e(m[4])}">${e(m[3])}</a>`;i=m.index+m[0].length}return out+e(s.slice(i))};
  const must=(v,msg)=>{if(!v)throw Error(msg)};
  const str=v=>typeof v==="string"&&v.trim().length>0;
  must(str(book.title)&&Array.isArray(book.chapters)&&book.chapters.length,"Invalid manifest");
  const ids=new Set(), nums=new Set();
  for(const c of book.chapters){must(/^[a-z0-9-]+$/.test(c.id)&&Number.isInteger(c.number)&&c.number>0&&str(c.title)&&!ids.has(c.id)&&!nums.has(c.number),"Invalid or duplicate chapter");ids.add(c.id);nums.add(c.number);must(["draft","ready","planned"].includes(c.status),"Invalid status");if(c.status!=="planned")must(typeof chapters[c.id]==="string"&&chapters[c.id].trim(),"Missing chapter "+c.id)}
  const diagram=(d,num)=>{
    must(d&&str(d.caption)&&Array.isArray(d.items)&&d.items.length>=2&&d.items.length<=8,"Diagram needs caption and 2–8 items");
    must(["flow","cycle","compare","hierarchy","timeline"].includes(d.kind),"Unknown diagram kind");
    for(const x of d.items)must(x&&str(x.title)&&str(x.text),"Diagram item requires title and text");
    if(d.links!==undefined)must(Array.isArray(d.links)&&d.links.every(str)&&d.links.length===d.items.length-1,"Invalid diagram links");
    const cell=x=>`<div class="diagram-item"><strong>${e(x.title)}</strong><span>${e(x.text)}</span></div>`;
    const arrow=i=>`<div class="diagram-arrow"><span>${e(d.links?.[i]||"")}</span><b aria-hidden="true">→</b></div>`;
    let body="";
    if(d.kind==="hierarchy"){body=`<div class="hierarchy">${cell(d.items[0])}<div class="branch" aria-hidden="true">↓</div><div class="diagram-grid">${d.items.slice(1).map(cell).join("")}</div></div>`}
    else if(d.kind==="compare"){body=`<div class="diagram-grid">${d.items.map(cell).join("")}</div>`}
    else{body=`<div class="diagram-flow">${d.items.map((x,i)=>cell(x)+(i<d.items.length-1?arrow(i):"")).join("")}</div>`;if(d.kind==="cycle")body+=`<div class="return">↶ ${e(d.return||"最初の段階に戻る")}</div>`}
    return `<figure><div class="diagram ${e(d.kind)}">${body}</div><figcaption>図 ${num}　${e(d.caption)}</figcaption></figure>`;
  };
  const parse=(src,c)=>{
    const lines=src.replace(/\r\n/g,"\n").split("\n");let i=0,fig=0,html="",para=[],sec=0;
    const flush=()=>{if(para.length){html+=`<p>${inline(para.join(" "))}</p>`;para=[]}};
    while(i<lines.length){const l=lines[i++];
      if(!l.trim()){flush();continue}
      if(/^```/.test(l)){flush();must(l==="```diagram","Only diagram fences supported: "+c.id);const buf=[];while(i<lines.length&&lines[i]!=="```")buf.push(lines[i++]);must(i<lines.length,"Unclosed diagram");i++;html+=diagram(JSON.parse(buf.join("\n")),`${c.number}.${++fig}`);continue}
      const h=/^(#{2,3}) (.+)$/.exec(l);if(h){flush();const n=h[1].length+1;html+=`<h${n} id="${c.id}-s${++sec}">${inline(h[2])}</h${n}>`;continue}
      if(/^# /.test(l))throw Error("Use ## or ### for sections, chapter title comes from manifest");
      if(/^(- |\d+\. )/.test(l)){flush();const ord=/^\d/.test(l),tag=ord?"ol":"ul",pat=ord?/^\d+\. /:/^- /;const items=[l];while(i<lines.length&&pat.test(lines[i]))items.push(lines[i++]);html+=`<${tag}>${items.map(x=>`<li>${inline(x.replace(pat,""))}</li>`).join("")}</${tag}>`;continue}
      if(l.startsWith("|")&&i<lines.length&&/^\|[\s|:-]+\|$/.test(lines[i])){flush();i++;const cells=x=>x.slice(1,-1).split("|").map(y=>y.trim());const head=cells(l),rows=[];while(i<lines.length&&lines[i].startsWith("|")){const row=cells(lines[i++]);must(row.length===head.length,"Table width mismatch");rows.push(row)}html+=`<div class="table-wrap"><table><thead><tr>${head.map(x=>`<th scope="col">${inline(x)}</th>`).join("")}</tr></thead><tbody>${rows.map(row=>`<tr>${row.map(x=>`<td>${inline(x)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;continue}
      if(l.startsWith("> ")){flush();const b=[l.slice(2)];while(i<lines.length&&lines[i].startsWith("> "))b.push(lines[i++].slice(2));html+=`<blockquote><p>${inline(b.join(" "))}</p></blockquote>`;continue}
      para.push(l);
    }flush();return html;
  };
  const toc=book.chapters.map(c=>`<li>${c.status==="planned"?`<span>第${c.number}章　${e(c.title)}（未執筆）</span>`:`<a href="#${c.id}">第${c.number}章　${e(c.title)}</a>${c.status==="draft"?"（試読稿）":""}`}</li>`).join("");
  const body=book.chapters.filter(c=>c.status!=="planned").map(c=>`<article id="${c.id}"><header class="chapter-header"><p class="eyebrow">第${c.number}章${c.status==="draft"?" · 試読稿":""}</p><h2>${e(c.title)}</h2></header>${parse(chapters[c.id],c)}<p class="back"><a href="#contents">目次へ戻る</a></p></article>`).join("");
  const safeCSS=String(css).replace(/<\/style/gi,"");
  return `<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>${e(book.title)}</title><style>${safeCSS}</style></head><body><main><header class="book-header"><p class="eyebrow">KYOUZAI / 教科書</p><h1>${e(book.title)}</h1>${book.subtitle?`<p class="subtitle">${e(book.subtitle)}</p>`:""}${book.scope?`<p>${e(book.scope)}</p>`:""}</header><nav id="contents" aria-label="目次"><h2>目次</h2><ol>${toc}</ol></nav>${body}</main><footer> K Y O U Z A I · ${e(book.title)}</footer></body></html>`;
}
