/* ------------ full rules (header button) ------------
   The Core Rules Book text, rebuilt from the rulebook PDF by source/rules/ (window.RULES): parts, sections and blocks,
   tables rebuilt as data, diagrams and photographs as img/rules/*.webp. Part 12's points follow the 09.10.2026
   Change Log; a changed value carries {v, was}. One Part is drawn at a time; search covers the whole book. */
var RB = (function(){ var el = document.getElementById("sc-rules"); try{ return el ? JSON.parse(el.textContent) : null; }catch(e){ return null; } })();
var RL = { part:null, q:"", toc:false, hits:null };
var RL_NUM = {}, RL_SEC = {}, RL_TEXT = null;
if(RB){
  RB.parts.forEach(function(p){
    if(p.num) RL_NUM[p.num] = p.id;
    p.sections.forEach(function(s){ RL_SEC[s.id] = p.id; if(s.num) RL_NUM[s.num] = s.id; });
  });
}
function rlPart(id){ return RB.parts.filter(function(p){ return p.id===id; })[0] || RB.parts[0]; }
function rlPartName(p){ return p.num ? "Part "+p.num+": "+rlTitle(p.title) : p.title; }
function rlTitle(t){ return String(t||"").toLowerCase().replace(/(^|[\s(“"\-–\/&])([a-z])/g, function(m, a, b){ return a+b.toUpperCase(); })
  .replace(/\b(And|Of|The|To|Vs\.|For|In|On|With|From)\b/g, function(w, x, i){ return i ? w.toLowerCase() : w; }).replace(/(:\s+)([a-z])/g, function(m, a, b){ return a+b.toUpperCase(); }).replace(/\bLos\b/g, "LoS").replace(/\bVp\b/g, "VP"); }
/* Inline markup: **bold**, _italic_, [[Close Quarters note]], ((small note)), line breaks; Part / § references become links. */
function rlInline(t){
  var s = esc(t||"");
  s = s.replace(/\[\[(.+?)\]\]/g, '<span class="rl-cq">$1</span>').replace(/\(\((.+?)\)\)/g, '<small class="rl-sm">$1</small>');
  s = s.replace(/\*\*(.+?)\*\*/g, "<b>$1</b>").replace(/(^|[\s(“])_(.+?)_(?=[\s.,;:)”]|$)/g, "$1<i>$2</i>").replace(/\n/g, "<br>");
  s = s.replace(/(\b(?:Parts?|see)\s+|§\s?|\()(\d{1,2}(?:\.\d{1,2}){0,2})(?=[\s,.;:)–\-]|$)/g, function(m, pre, num){
    var id = RL_NUM[num]; if(!id) return m;
    if(pre==="(" && num.indexOf(".")===-1) return m;   // "(2)" and the like are not references
    return pre+'<button type="button" class="rl-ref" data-a="rl-go" data-v="'+id+'">'+num+'</button>';
  });
  return s;
}
function rlCell(c){
  var m = /^@(ok|no|chk|dot|dash|red|blue) /.exec(c||""), icon = {ok:"✔", no:"✖", chk:"◆", dot:"●", dash:"—", red:"●", blue:"●"};
  if(!m) return rlInline(c);
  return '<span class="rl-res rl-'+m[1]+'"><span aria-hidden="true">'+icon[m[1]]+'</span> '+rlInline(c.slice(m[0].length))+'</span>';
}
function rlVal(x){
  if(x && typeof x==="object") return '<span class="rl-chg" title="Changed by the Change Log of '+esc(RB.changelog)+'; printed '+esc(x.was)+'"><b>'+esc(x.v)+'</b> <s>'+esc(x.was)+'</s></span>';
  return esc(x);
}
function rlTable(t){
  function one(h, rows, rowhead){
    var cols = h.length, out = '<div class="rl-tw"><table class="rl-tb'+(rowhead?' rh':'')+'"><thead><tr>'+h.map(function(c){ return '<th scope="col">'+esc(c)+'</th>'; }).join("")+'</tr></thead><tbody>';
    rows.forEach(function(r){
      if(!Array.isArray(r)){ out += '<tr class="rl-grp"><th colspan="'+cols+'">'+rlInline(r.group)+'</th></tr>'; return; }
      out += '<tr>'+r.map(function(c, i){ return (rowhead && i===0) ? '<th scope="row">'+rlCell(c)+'</th>' : '<td>'+rlCell(c)+'</td>'; }).join("")+'</tr>';
    });
    return out+'</tbody></table></div>';
  }
  var h = t.title ? '<div class="rl-tt">'+esc(t.title)+'</div>' : '';
  h += t.pair ? '<div class="rl-pair">'+t.pair.map(function(x){ return one(x.head, x.rows); }).join("")+'</div>' : one(t.head, t.rows, t.rowhead);
  if(t.foot) h += '<p class="rl-foot">'+rlInline(t.foot)+'</p>';
  return '<div class="rl-table">'+h+'</div>';
}
function rlPoints(){
  var h = "", race = null;
  RB.points.units.forEach(function(u){
    if(u.race!==race){ race = u.race; h += '<h4 class="rl-race">'+esc(race)+'</h4>'; }
    var cols = u.comps.map(function(c){ return c[0]+" model"+(c[0]===1?"":"s"); });
    h += '<div class="rl-unit"><div class="rl-un">'+esc(u.name)+' <span class="rl-pg">p. '+u.page+'</span></div>'+
      '<div class="rl-tw"><table class="rl-tb sm"><thead><tr><th>Models</th><th>Mineral cost</th><th>Supply value</th></tr></thead><tbody>'+
      u.comps.map(function(c){ return '<tr><td>'+c[0]+'</td><td>'+rlVal(c[1])+'</td><td>'+c[2]+'</td></tr>'; }).join("")+'</tbody></table></div>';
    if(u.ups.length) h += '<div class="rl-tw"><table class="rl-tb sm"><thead><tr><th>Upgrade</th><th>Type</th>'+cols.map(function(c){ return '<th>Mineral cost ('+esc(c)+')</th>'; }).join("")+'</tr></thead><tbody>'+
      u.ups.map(function(x){ return '<tr><th scope="row">'+esc(x[0])+'</th><td>'+esc(x[1])+'</td>'+x[2].map(function(v){ return '<td>'+rlVal(v)+'</td>'; }).join("")+'</tr>'; }).join("")+'</tbody></table></div>';
    h += '</div>';
  });
  return h;
}
function rlGas(){
  return '<div class="rl-gas">'+Object.keys(RB.points.gas).map(function(k){
    return '<div class="rl-tw"><table class="rl-tb sm"><thead><tr><th>'+esc(k)+'</th><th>Vespene Gas cost</th></tr></thead><tbody>'+
      RB.points.gas[k].map(function(r){ return '<tr><th scope="row">'+esc(r[0])+'</th><td>'+rlVal(r[1])+'</td></tr>'; }).join("")+'</tbody></table></div>';
  }).join("")+'</div>';
}
function rlArmies(){
  return RB.points.armies.map(function(a){
    return '<div class="rl-army"><div class="rl-un">'+esc(a.title)+' <span class="rl-pg">p. '+a.page+'</span></div>'+
      '<div class="rl-tw"><table class="rl-tb sm"><thead><tr><th>Unit</th><th>Models</th><th>Upgrades</th><th>Supply value</th><th>Cost</th></tr></thead><tbody>'+
      a.units.map(function(r){ return '<tr><th scope="row">'+esc(r[0])+'</th><td>'+r[1]+'</td><td>'+esc(r[2])+'</td><td>'+r[3]+'</td><td>'+rlVal(r[4])+'</td></tr>'; }).join("")+'</tbody></table></div>'+
      '<div class="rl-tw"><table class="rl-tb sm"><thead><tr><th>Card</th><th>Type</th><th>Cost</th></tr></thead><tbody>'+
      a.cards.map(function(r){ return '<tr><th scope="row">'+esc(r[0])+'</th><td>'+esc(r[1])+'</td><td>'+rlVal(r[2])+'</td></tr>'; }).join("")+'</tbody></table></div></div>';
  }).join("");
}
var RL_NOTE = {tip:"Abathur’s tip", designer:"Designer’s note", note:"Note", aside:"Note", chg:"Change Log "+(RB ? RB.changelog : "")};
function rlBlocks(bs){
  var h = "", ul = 0, gl = false;
  function closeUl(to){ while(ul>to){ h += "</ul>"; ul--; } }
  bs.forEach(function(b, i){
    var id = ' data-bk="'+i+'"';
    if(b.t!=="li") closeUl(0);
    if(b.t==="term"){ if(gl) h += "</div>"; gl = true; h += '<div class="rl-g" id="'+esc(b.id)+'"'+(b.kw?' data-kwself="'+esc(b.kw)+'"':'')+'><h4 class="rl-term">'+esc(b.text)+'</h4>'; return; }
    if(b.t==="p") h += '<p'+id+'>'+rlInline(b.text)+'</p>';
    else if(b.t==="ol") h += '<p class="rl-ol"'+id+'>'+rlInline(b.text)+'</p>';
    else if(b.t==="li"){ var l = b.lvl||1; if(ul<l){ while(ul<l){ h += "<ul>"; ul++; } } else closeUl(l); h += '<li'+id+'>'+rlInline(b.text)+'</li>'; }
    else if(b.t==="h") h += '<h5 class="rl-h"'+id+'>'+esc(b.text)+'</h5>';
    else if(RL_NOTE[b.t]) h += '<aside class="rl-note rl-'+b.t+'"'+id+'><span class="rl-nl">'+esc(RL_NOTE[b.t])+'</span>'+rlInline(b.text)+'</aside>';
    else if(b.t==="fig") h += '<figure class="rl-fig"'+id+'><img src="'+ART.rules(b.id)+'" alt="'+esc(b.title || b.cap || "Rulebook illustration, page "+b.page)+'" width="'+b.w+'" height="'+b.h+'" loading="lazy" style="width:min(100%,'+b.cw+'px)">'+
      ((b.title||b.cap) ? '<figcaption>'+(b.title ? '<b>'+esc(b.title)+'</b> ' : '')+rlInline(b.cap)+'</figcaption>' : '')+'</figure>';
    else if(b.t==="table") h += '<div'+id+'>'+rlTable(RB.tables[b.id])+'</div>';
    else if(b.t==="points") h += '<div'+id+'>'+rlPoints()+'</div>';
    else if(b.t==="gas") h += '<div'+id+'>'+rlGas()+'</div>';
    else if(b.t==="armies") h += '<div'+id+'>'+rlArmies()+'</div>';
    else if(b.t==="terrain") h += '<p'+id+'><button class="btn primary" data-a="terrain">Open terrain setup</button></p>';
  });
  closeUl(0); if(gl) h += "</div>";
  return h;
}
function rlPartHTML(p){
  var i = RB.parts.indexOf(p), prev = RB.parts[i-1], next = RB.parts[i+1];
  var h = '<h2 class="rl-pt" id="rl-top">'+esc(rlPartName(p))+'</h2>';
  p.sections.forEach(function(s){
    if(s.title) h += '<h'+(s.level>2?4:3)+' class="rl-s" id="'+esc(s.id)+'">'+(s.num ? '<span class="rl-n">'+esc(s.num)+'</span> ' : '')+esc(rlTitle(s.title))+' <span class="rl-pg">p. '+s.page+'</span></h'+(s.level>2?4:3)+'>';
    else h += '<span id="'+esc(s.id)+'"></span>';
    h += '<div class="rl-sec" data-sec="'+esc(s.id)+'">'+rlBlocks(s.blocks)+'</div>';
  });
  h += '<nav class="rl-pn" aria-label="Previous and next part">'+(prev ? '<button class="btn" data-a="rl-go" data-v="'+prev.id+'">‹ '+esc(rlPartName(prev))+'</button>' : '<span></span>')+
    (next ? '<button class="btn" data-a="rl-go" data-v="'+next.id+'">'+esc(rlPartName(next))+' ›</button>' : '<span></span>')+'</nav>';
  return h;
}
function rlTocHTML(){
  return RB.parts.map(function(p){
    var on = p.id===RL.part, subs = p.sections.filter(function(s){ return s.title && s.level<=2; });
    return '<div class="rl-tp'+(on?' on':'')+'"><button class="rl-tl" data-a="rl-go" data-v="'+p.id+'"'+(on?' aria-current="true"':'')+'>'+esc(rlPartName(p))+'</button>'+
      (on && subs.length ? '<div class="rl-ts">'+subs.map(function(s){ return '<button data-a="rl-go" data-v="'+s.id+'">'+(s.num ? '<span class="rl-n">'+esc(s.num)+'</span> ' : '')+esc(rlTitle(s.title))+'</button>'; }).join("")+'</div>' : '')+'</div>';
  }).join("");
}
function rlBody(){
  return '<div class="kr-head"><h2>Full rules</h2><p>StarCraft: Tabletop Miniatures Game, Core Rules Book. Points in Part 12 follow the Change Log of '+esc(RB.changelog)+'; changed values are marked.</p></div>'+
    '<div class="kr-tools rl-tools"><input class="input" id="rl-q" type="search" placeholder="Search the rules" aria-label="Search the rules" autocomplete="off" value="'+esc(RL.q)+'">'+
    '<button class="btn rl-tocbtn" data-a="rl-toc" aria-expanded="'+RL.toc+'">Contents</button></div>'+
    '<div class="rl-wrap'+(RL.toc?' toc-open':'')+'"><nav class="rl-toc" id="rl-toc" aria-label="Contents">'+rlTocHTML()+'</nav>'+
    '<article class="rl-body" id="rl-body">'+(RL.hits ? rlHitsHTML() : rlPartHTML(rlPart(RL.part)))+'</article></div>';
}
/* ---- search ---- */
function rlPlain(t){ return String(t||"").replace(/\*\*|\[\[|\]\]|\(\(|\)\)/g, "").replace(/(^|\s)_|_(?=\s|$|[.,;:])/g, "$1"); }
function rlIndex(){
  if(RL_TEXT) return RL_TEXT;
  RL_TEXT = [];
  function tableText(t){ var out = [t.title||"", t.foot||""]; (t.pair||[t]).forEach(function(x){ out.push(x.head.join(" ")); x.rows.forEach(function(r){ out.push(Array.isArray(r) ? r.join(" ").replace(/@\w+ /g, "") : r.group); }); }); return out.join(" "); }
  RB.parts.forEach(function(p){ p.sections.forEach(function(s){
    var label = (s.num ? s.num+" " : "")+(s.title ? rlTitle(s.title) : rlPartName(p));
    RL_TEXT.push({part:p.id, sec:s.id, bk:null, label:label, text:label});
    s.blocks.forEach(function(b, i){
      var t = b.text || b.cap || "";
      if(b.t==="fig") t = (b.title||"")+" "+(b.cap||"");
      if(b.t==="table") t = tableText(RB.tables[b.id]);
      if(b.t==="points") t = RB.points.units.map(function(u){ return u.name+" "+u.ups.map(function(x){ return x[0]; }).join(" "); }).join(" ");
      if(b.t==="gas") t = Object.keys(RB.points.gas).map(function(k){ return RB.points.gas[k].map(function(r){ return r[0]; }).join(" "); }).join(" ");
      if(b.t==="armies") t = RB.points.armies.map(function(a){ return a.title+" "+a.units.map(function(r){ return r[0]+" "+r[2]; }).join(" "); }).join(" ");
      if(b.t==="term"){ label = b.text; }
      if(t) RL_TEXT.push({part:p.id, sec:s.id, bk:i, label:b.t==="term" ? "Part 11 · "+b.text : (s.num ? s.num+" " : "")+(s.title ? rlTitle(s.title) : rlPartName(p)), text:rlPlain(t)});
    });
  }); });
  return RL_TEXT;
}
function rlSearch(q){
  q = (q||"").trim().toLowerCase(); RL.q = q;
  if(q.length<2){ RL.hits = null; return; }
  var words = q.split(/\s+/), out = [];
  rlIndex().forEach(function(e){
    var low = e.text.toLowerCase();
    if(words.every(function(w){ return low.indexOf(w)!==-1; })) out.push(e);
  });
  RL.hits = out;
}
function rlSnippet(text, q){
  var low = text.toLowerCase(), w = q.split(/\s+/)[0], k = low.indexOf(w), a = Math.max(0, k-70), s = text.slice(a, a+220);
  var h = (a>0?"…":"")+esc(s)+(a+220<text.length?"…":"");
  q.split(/\s+/).forEach(function(x){ if(x.length>1) h = h.replace(new RegExp("("+x.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")+")", "ig"), "<mark>$1</mark>"); });
  return h;
}
function rlHitsHTML(){
  var hs = RL.hits, n = hs.length, show = hs.slice(0, 80);
  if(!n) return '<p class="rl-none">Nothing in the rules matches “'+esc(RL.q)+'”.</p>';
  return '<p class="rl-count">'+n+' match'+(n===1?'':'es')+(n>80?', first 80 shown':'')+'</p><ol class="rl-hits">'+show.map(function(e){
    return '<li><button data-a="rl-hit" data-v="'+esc(e.sec)+'" data-e="'+(e.bk===null?'':e.bk)+'"><b>'+esc(e.label)+'</b><span>'+rlSnippet(e.text, RL.q)+'</span></button></li>';
  }).join("")+'</ol>';
}
/* ---- open, draw, navigate ---- */
function openRules(target){
  if(!RB) return;
  if(!RL.part) RL.part = (P.rl && RL_SEC[P.rl]) ? RL_SEC[P.rl] : (P.rl && rlPart(P.rl).id===P.rl ? P.rl : "part-2");
  RL.toc = false;
  openModal('<div class="kwref rref" id="rref">'+rlBody()+'</div>');
  if(target) rlGo(target);
}
function renderRules(){ var el = $("rref"); if(el) el.innerHTML = rlBody(); }
function rlScrollTo(el){
  var sc = document.querySelector(".scrim"); if(!sc || !el) return;
  var bar = document.querySelector("#rref .rl-tools"), off = bar ? bar.offsetHeight + 12 : 10;
  var top = el.getBoundingClientRect().top - sc.getBoundingClientRect().top + sc.scrollTop - off;
  sc.scrollTop = Math.max(0, top);
}
function rlGo(id, bk){
  var pid = RL_SEC[id] || id;
  RL.hits = null;
  var changed = RL.part!==pid; RL.part = pid; RL.toc = false;
  P.rl = pid; savePrefs();
  var body = $("rl-body"), toc = $("rl-toc");
  if(changed || !body || !body.querySelector("#rl-top")){ renderRules(); body = $("rl-body"); }
  else { var w = document.querySelector("#rref .rl-wrap"); if(w) w.classList.remove("toc-open"); var tb = document.querySelector("#rref .rl-tocbtn"); if(tb) tb.setAttribute("aria-expanded", "false"); }
  var el = id===pid ? $("rl-top") : $(id);
  if(el && bk!==undefined && bk!==null && bk!==""){ var sec = document.querySelector('#rl-body [data-sec="'+id+'"] [data-bk="'+bk+'"]'); if(sec){ el = sec; sec.classList.add("rl-flash"); setTimeout(function(){ sec.classList.remove("rl-flash"); }, 2200); } }
  else if(el && el.id && el.id.indexOf("g-")===0){ el.classList.add("rl-flash"); }
  rlScrollTo(el);
}
function rlClick(a, v, t){
  if(a==="rl-go"){ rlGo(v); return; }
  if(a==="rl-hit"){ var q = RL.q; rlGo(v, t.getAttribute("data-e")); RL.q = q; var inp = $("rl-q"); if(inp) inp.value = q; return; }
  if(a==="rl-toc"){ RL.toc = !RL.toc; var w = document.querySelector("#rref .rl-wrap"); if(w) w.classList.toggle("toc-open", RL.toc); t.setAttribute("aria-expanded", String(RL.toc)); return; }
}
var rlTimer = null;
function rlInput(v){
  clearTimeout(rlTimer);
  rlTimer = setTimeout(function(){
    rlSearch(v);
    var body = $("rl-body"); if(!body) return;
    body.innerHTML = RL.hits ? rlHitsHTML() : rlPartHTML(rlPart(RL.part));
    var sc = document.querySelector(".scrim"), w = document.querySelector("#rref .rl-wrap");
    if(sc && w && sc.scrollTop > w.offsetTop) rlScrollTo(w);
  }, 160);
}
