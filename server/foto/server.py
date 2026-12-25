import os, io, random, time, threading, json
from urllib.parse import urlparse, parse_qs
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from smb.SMBConnection import SMBConnection
from PIL import Image, ImageOps
HOST=os.environ['NAS_HOST']; USER=os.environ['NAS_USER']; PWD=(open(os.environ['NAS_PASS_FILE']).read().strip() if os.environ.get('NAS_PASS_FILE') else os.environ['NAS_PASS'])
SHARE=os.environ.get('NAS_SHARE','photo'); BASE=os.environ.get('NAS_BASE','/FOTO')
EXT=('.jpg','.jpeg','.png'); MAXB=30*1024*1024
lock=threading.Lock(); cache={}; LAST={'d':b''}
ROOT=os.environ.get('NAS_ROOT','/FOTO'); SEL='/data/sel.json'; DIRS={'t':0,'l':[]}
def dentro(p):
    r=ROOT.rstrip('/')
    return p==r or p.startswith(r+'/')
def parse(raw):
    t=(raw or '').strip().strip('"\'').replace('\\','/')
    if not t or '..' in t or len(t)>250: return None
    # Solo la condivisione configurata, e solo sotto NAS_ROOT: niente
    # //altra-condivisione/percorso.
    if t.startswith('//'): return None
    if not t.startswith('/'): t='/'+t
    t='/'+'/'.join(x for x in t.split('/') if x and x!='.')
    if not dentro(t): return None
    return (SHARE,t)
def key(sh,p): return p if sh==SHARE else '//'+sh+p
ROTTO={'v':False}
def _leggi(f):
    with open(f) as h: d=json.load(h)
    if not isinstance(d,list): raise ValueError('formato')
    return [x for x in d if isinstance(x,str) and parse(x)][:20]
def getsel():
    # B9: file mancante = nessuna scelta (come prima). File presente ma rotto = si usa
    # l'ultima copia buona; se manca anche quella non si mostra niente, mai tutto l'archivio.
    ROTTO['v']=False
    if not os.path.exists(SEL) and not os.path.exists(SEL+'.ok'): return []
    for f in (SEL,SEL+'.ok'):
        try: return _leggi(f)
        except Exception: pass
    ROTTO['v']=True
    return []
def scrivi_sel(l):
    os.makedirs('/data',exist_ok=True)
    for f in (SEL,SEL+'.ok'):
        with open(f+'.tmp','w') as h:
            json.dump(l,h); h.flush(); os.fsync(h.fileno())
        os.replace(f+'.tmp',f)
def dirs():
    with lock:
        if time.time()-DIRS['t']>600 or not DIRS['l']:
            c=conn()
            try: DIRS['l']=sorted([ROOT+'/'+f.filename for f in c.listPath(SHARE,ROOT) if f.isDirectory and f.filename not in('.','..') and f.filename[0] not in '@#'],reverse=True)
            finally: c.close()
            DIRS['t']=time.time()
        return DIRS['l']
PAGE='''<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<style>body{font:15px sans-serif;margin:10px;background:#fff;color:#101828}.r{display:flex;gap:8px}input{flex:1;font-size:16px;padding:10px;border:1px solid #cbd5e1;border-radius:10px}button{font-size:16px;padding:10px 16px;border:0;border-radius:10px;background:#2563eb;color:#fff}.i{display:flex;justify-content:space-between;align-items:center;padding:9px 2px;border-bottom:1px solid #eee;word-break:break-all}.i button{background:#ef4444;padding:6px 12px;margin-left:8px}#m{min-height:20px;margin:6px 0;font-weight:600}</style>
<div class=r><input id=p placeholder="Percorso esatto, es. /FOTO/2026-01-01 - ESEMPIO"><button onclick=ad()>Aggiungi</button></div><div id=m></div><b>Cartelle attive</b><div id=l></div>
<script>
var S=[],K=encodeURIComponent(new URLSearchParams(location.search).get('k')||'');
function dr(){var h='';S.forEach((d,i)=>{h+='<div class=i><span>'+String(d).replace(/&/g,'&amp;').replace(/</g,'&lt;')+'</span><button onclick=rm('+i+')>x</button></div>'});document.getElementById('l').innerHTML=h||'<div class=i>Nessuna</div>'}
function msg(t,ok){var m=document.getElementById('m');m.textContent=t;m.style.color=ok?'#16a34a':'#dc2626'}
function ad(){var p=document.getElementById('p').value.trim();if(!p)return;
fetch('/salva?k='+K+'&sel='+encodeURIComponent(S.concat([p]).join(';')),{method:'POST'}).then(r=>r.json()).then(j=>{if(j.ok){S=j.sel;document.getElementById('p').value='';msg('Aggiunta',1)}else msg('Percorso non valido',0);dr()})}
function rm(i){S.splice(i,1);fetch('/salva?k='+K+'&sel='+encodeURIComponent(S.join(';')),{method:'POST'}).then(r=>r.json()).then(j=>{S=j.sel;msg('Rimossa',1);dr()})}
fetch('/cartelle.json?k='+K).then(r=>r.json()).then(j=>{S=j.sel;dr()});
</script>'''
def conn():
    c=SMBConnection(USER,PWD,'foto-server','NAS',use_ntlm_v2=True,is_direct_tcp=True)
    if not c.connect(HOST,445,timeout=20): raise RuntimeError('connect')
    return c
def walk(c,sh,p,out):
    for f in c.listPath(sh,p):
        n=f.filename
        if n in('.','..') or n.startswith('@') or n.startswith('#'): continue
        q=p.rstrip('/')+'/'+n
        if f.isDirectory: walk(c,sh,q,out)
        elif n.lower().endswith(EXT) and f.file_size<MAXB: out.append((sh,q))
def bases(raw):
    r=[]
    raw=raw or ';'.join(getsel())
    for b in raw.split(';'):
        x=parse(b)
        if x: r.append(key(*x))
    amm=getsel()  # solo cartelle scelte
    if not amm:
        if ROTTO['v']: raise RuntimeError('elenco delle cartelle illeggibile')
        amm=[BASE]
    return [b for b in r if b in amm][:8] or amm[:8]
def lista(bs):
    out=[]
    with lock:
        for b in bs:
            e=cache.get(b)
            if not e or time.time()-e['t']>6*3600 or not e['l']:
                sh,p=parse(b); c=conn(); l=[]
                try: walk(c,sh,p,l)
                finally: c.close()
                e=cache[b]={'t':time.time(),'l':l}
            out+=e['l']
    return out
def foto(bs):
    l=lista(bs); sh,p=random.choice(l)
    c=conn(); b=io.BytesIO()
    try: c.retrieveFile(sh,p,b)
    finally: c.close()
    b.seek(0); im=ImageOps.exif_transpose(Image.open(b)).convert('RGB')
    im=ImageOps.fit(im,(480,480),Image.LANCZOS)
    o=io.BytesIO(); im.save(o,'JPEG',quality=82); return o.getvalue()
def jpg(s,d):
    s.send_response(200); s.send_header('Content-Type','image/jpeg')
    s.send_header('Content-Length',str(len(d))); s.send_header('Cache-Control','no-store'); s.end_headers(); s.wfile.write(d)
class H(BaseHTTPRequestHandler):
    def _origine_ok(s):
        import re as _re, urllib.parse as _up
        host = s.headers.get("Host", "")
        if not _re.match(r"^(\d{1,3}\.){3}\d{1,3}(:\d+)?$|^localhost(:\d+)?$", host):
            return False
        o = s.headers.get("Origin") or s.headers.get("Referer") or ""
        if not o:
            return True
        return _up.urlparse(o).netloc == host

    def _chiave_ok(s):
        # chiave obbligatoria; /stato libero solo dalle reti Docker (Uptime Kuma)
        import hmac, ipaddress
        try:
            u=urlparse(s.path)
            if s.command=='GET' and u.path=='/stato' and ipaddress.ip_address(s.client_address[0]) in ipaddress.ip_network('172.16.0.0/12'): return True
            k=open('/run/secrets/foto_key').read().strip()
            return len(k)>=16 and hmac.compare_digest((parse_qs(u.query).get('k') or [''])[0].encode(),k.encode())
        except Exception: return False
    def do_GET(s):
        if not s._origine_ok() or not s._chiave_ok():
            s.send_response(403); s.end_headers(); s.wfile.write(b"no"); return
        try:
            u=urlparse(s.path); q=parse_qs(u.query)
            bs=bases((q.get('base') or [''])[0])
            if u.path=='/foto.jpg':
                d=foto(bs); LAST['d']=d; jpg(s,d)
            elif u.path=='/ultima.jpg' and LAST['d']:
                jpg(s,LAST['d'])
            elif u.path=='/cartelle.json':
                d=json.dumps({'dirs':[],'sel':getsel() or [BASE]}).encode(); s.send_response(200); s.send_header('Content-Type','application/json'); s.end_headers(); s.wfile.write(d)
            elif u.path=='/cartelle':
                d=PAGE.encode(); s.send_response(200); s.send_header('Content-Type','text/html; charset=utf-8'); s.end_headers(); s.wfile.write(d)
            elif u.path=='/salva' and s.command!='POST':
                s.send_response(405); s.send_header('Allow','POST'); s.end_headers()
            elif u.path=='/salva':
                raw=(q.get('sel') or [''])[0]; ok=[]; bad=0
                c=conn()
                try:
                    for b in [x for x in raw.split(';') if x.strip()][:20]:
                        x=parse(b)
                        try:
                            if not x: raise ValueError('p')
                            c.listPath(x[0],x[1]); ok.append(key(*x))
                        except Exception: bad+=1
                finally: c.close()
                scrivi_sel(ok)
                d=json.dumps({'sel':ok or [BASE],'ok':bad==0,'msg':('Percorso non valido' if bad else 'Salvato')}).encode(); s.send_response(200); s.send_header('Content-Type','application/json'); s.end_headers(); s.wfile.write(d)
            elif u.path=='/stato':
                d=('foto: %d\n'%len(lista(bs))).encode(); s.send_response(200); s.send_header('Content-Type','text/plain'); s.end_headers(); s.wfile.write(d)
            else: s.send_response(404); s.end_headers()
        except Exception as e:
            s.send_response(502); s.end_headers(); s.wfile.write(str(e).encode()[:200])
    def do_POST(s):
        if urlparse(s.path).path!='/salva': s.send_response(404); s.end_headers(); return
        s.do_GET()
    def log_message(s,*a): pass
ThreadingHTTPServer(('0.0.0.0',8096),H).serve_forever()
