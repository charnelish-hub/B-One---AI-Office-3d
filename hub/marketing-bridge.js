/* B One Corp — Hub bridge untuk Marketing Studio 3D.
   Menampilkan widget kecil: tugas masuk dari Training + kirim tugas ke Training.
   Alamat hub: ?hub=http://host:8780 atau localStorage 'boc-hub-url' (default http://127.0.0.1:8780). */
(function(){
  var DIV = 'marketing', OTHER = 'training';
  var qs = new URLSearchParams(location.search);
  if (qs.get('hub')) try { localStorage.setItem('boc-hub-url', qs.get('hub')); } catch(e){}
  var HUB = (function(){ try { return localStorage.getItem('boc-hub-url'); } catch(e){ return null; } })() || 'http://127.0.0.1:8780';
  var esc = function(s){ return String(s==null?'':s).replace(/[&<>"']/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]; }); };
  var css = document.createElement('style');
  css.textContent = '#hubW{position:fixed;right:12px;bottom:12px;z-index:99999;font:12px/1.4 Inter,system-ui,sans-serif;color:#e8ecf4}'+
  '#hubW .hb{padding:7px 12px;border-radius:999px;border:1px solid rgba(255,255,255,.25);background:rgba(10,14,22,.9);color:#fff;font-weight:700;cursor:pointer}'+
  '#hubW .hp{display:none;width:310px;max-height:70vh;overflow:auto;margin-bottom:8px;padding:12px;border-radius:14px;background:rgba(14,19,32,.97);border:1px solid rgba(255,255,255,.18);box-shadow:0 14px 40px rgba(0,0,0,.5)}'+
  '#hubW.open .hp{display:block}#hubW h4{margin:10px 0 5px;font-size:11px;text-transform:uppercase;letter-spacing:.05em;color:#9fb0cc}'+
  '#hubW .it{padding:7px 8px;margin-bottom:5px;border-radius:8px;background:rgba(255,255,255,.07)}#hubW .it small{color:#9fb0cc;display:block}'+
  '#hubW input,#hubW textarea{width:100%;box-sizing:border-box;margin-bottom:5px;padding:6px 8px;border-radius:7px;border:1px solid rgba(255,255,255,.2);background:rgba(255,255,255,.08);color:#fff;font:inherit}'+
  '#hubW button.act{padding:5px 10px;border-radius:7px;border:none;background:#33d19a;color:#06281c;font-weight:700;cursor:pointer}'+
  '#hubW .dot{display:inline-block;width:8px;height:8px;border-radius:50%;margin-right:6px;background:#e5534b}#hubW.on .dot{background:#33d19a}';
  document.head.appendChild(css);
  var w = document.createElement('div'); w.id = 'hubW';
  w.innerHTML = '<div class="hp" id="hubP"></div><button class="hb" id="hubB"><span class="dot"></span>Hub · Training</button>';
  document.body.appendChild(w);
  var state = { inbox: [], outbox: [], ok: false }, draft = '';
  document.getElementById('hubB').onclick = function(){ w.classList.toggle('open'); render(); };
  function api(path, body){
    return fetch(HUB + path, body ? { method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(body) } : {}).then(function(r){ return r.json(); });
  }
  var stLabel = { queued:'Menunggu', accepted:'Diterima', in_progress:'Diproses', done:'Selesai' };
  function render(){
    w.classList.toggle('on', state.ok);
    var b = document.getElementById('hubB'); b.lastChild.nodeValue = 'Hub · Training' + (state.inbox.length ? ' (' + state.inbox.length + ')' : '');
    if (!w.classList.contains('open')) return;
    var p = document.getElementById('hubP');
    if (document.activeElement && p.contains(document.activeElement)) return; // jangan ganggu saat mengetik
    p.innerHTML = '<div><b>Hub:</b> ' + esc(HUB) + ' — ' + (state.ok ? 'terhubung' : 'tidak terhubung') + '</div>' +
      '<h4>Tugas dari Training</h4>' + (state.inbox.length ? state.inbox.map(function(t){
        return '<div class="it">' + esc(t.desc) + '<small>' + esc(stLabel[t.status]||t.status) + (t.links.length?' · '+t.links.length+' link':'') + (t.files.length?' · '+t.files.length+' dokumen':'') + '</small>' +
        t.links.map(function(l){ return '<small><a style="color:#7fb0ff" target="_blank" rel="noopener" href="'+esc(l)+'">'+esc(l)+'</a></small>'; }).join('') +
        '<div style="margin-top:5px;display:flex;gap:5px"><button class="act" data-a="in_progress" data-id="'+t.id+'">Kerjakan</button><button class="act" data-a="done" data-id="'+t.id+'">Selesai</button></div></div>';
      }).join('') : '<div class="it"><small>Belum ada tugas masuk.</small></div>') +
      '<h4>Kirim tugas ke Training</h4><textarea id="hubD" rows="2" placeholder="Contoh: Siapkan materi onboarding untuk campaign Q1">' + esc(draft) + '</textarea>' +
      '<input id="hubL" placeholder="Link referensi (opsional)"><button class="act" id="hubS">Kirim</button>' +
      '<h4>Tugas terkirim</h4>' + (state.outbox.slice(-5).reverse().map(function(t){ return '<div class="it">' + esc(t.desc) + '<small>' + esc(stLabel[t.status]||t.status) + (t.by?' · '+esc(t.by):'') + '</small></div>'; }).join('') || '<div class="it"><small>—</small></div>');
    p.querySelectorAll('button[data-a]').forEach(function(btn){ btn.onclick = function(){
      var note = btn.dataset.a === 'done' ? (prompt('Catatan hasil (opsional):') || '') : '';
      api('/api/hub/update', { id: btn.dataset.id, status: btn.dataset.a, by: 'Tim Marketing', note: note }).then(poll);
    }; });
    var s = document.getElementById('hubS'), d = document.getElementById('hubD');
    d.oninput = function(){ draft = d.value; };
    s.onclick = function(){
      var desc = d.value.trim(); if (!desc) return;
      var l = document.getElementById('hubL').value.trim();
      api('/api/hub/task', { from: DIV, to: OTHER, desc: desc, links: l ? [l] : [] }).then(function(){ draft = ''; poll(); });
    };
  }
  function poll(){
    api('/api/hub/inbox?division=' + DIV).then(function(r){ state.inbox = r.inbox || []; state.outbox = r.outbox || []; state.ok = true; render(); })
      .catch(function(){ state.ok = false; render(); });
  }
  poll(); setInterval(poll, 3000);
})();
