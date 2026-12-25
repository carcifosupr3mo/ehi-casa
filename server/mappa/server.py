import os,io,json,time,urllib.request
from http.server import BaseHTTPRequestHandler,HTTPServer,ThreadingHTTPServer
from PIL import Image,ImageFilter
H=os.environ['HA_URL'].rstrip('/');T=(open(os.environ['HA_TOKEN_FILE']).read().strip() if os.environ.get('HA_TOKEN_FILE') else os.environ['HA_TOKEN']);CAM='camera.robot_map'
OW,OH=262,290
cache={'t':0}
def get(p):
    r=urllib.request.Request(H+p,headers={'Authorization':'Bearer '+T})
    return urllib.request.urlopen(r,timeout=10).read()
def solve(pts):
    import itertools
    # affine map (vx,vy)->(px,py) from 3 points via Cramer
    (a,b,c)=pts
    def det(m):return m[0][0]*(m[1][1]*m[2][2]-m[1][2]*m[2][1])-m[0][1]*(m[1][0]*m[2][2]-m[1][2]*m[2][0])+m[0][2]*(m[1][0]*m[2][1]-m[1][1]*m[2][0])
    A=[[p['vacuum']['x'],p['vacuum']['y'],1] for p in pts]
    d=det(A);res=[]
    for k in ('x','y'):
        v=[p['map'][k] for p in pts];co=[]
        for j in range(3):
            M=[row[:] for row in A]
            for i in range(3):M[i][j]=v[i]
            co.append(det(M)/d)
        res.append(co)
    return lambda x,y:(res[0][0]*x+res[0][1]*y+res[0][2],res[1][0]*x+res[1][1]*y+res[1][2])
REF=[(230,230,230),(239,203,93),(130,203,225),(140,170,245),(150,150,155),(241,161,112)]
NEW=[(238,242,249),(255,214,102),(110,205,232),(132,160,250),(150,160,178),(255,166,120)]
def render(crop,nw_,nh_,OW,OH,ox,oy):
    big=crop.resize((max(1,nw_*2),max(1,nh_*2)),Image.BOX).filter(ImageFilter.MinFilter(3))
    pal=Image.new('P',(1,1));fl=[]
    for c in REF:fl+=list(c)
    fl+=list(REF[0])*(256-len(REF));pal.putpalette(fl)
    q=big.quantize(palette=pal,dither=Image.NONE).filter(ImageFilter.ModeFilter(5))
    p2=Image.new('P',q.size);fn=[]
    for c in NEW:fn+=list(c)
    fn+=list(NEW[0])*(256-len(NEW));p2.putpalette(fn);p2.putdata(list(q.getdata()))
    col=p2.convert('RGB').resize((nw_,nh_),Image.BOX)
    out=Image.new('RGB',(OW,OH),NEW[0]);out.paste(col,(ox,oy));return out
def build():
    if time.time()-cache['t']<4:return
    at=json.loads(get('/api/states/'+CAM))['attributes']
    im0=Image.open(io.BytesIO(get('/api/camera_proxy/'+CAM))).convert('RGBA');img=Image.alpha_composite(Image.new('RGBA',im0.size,(230,230,230,255)),im0).convert('RGB')
    f=solve(at['calibration_points'])
    rooms=at['rooms']
    px=img.load();W,Hh=img.size
    nb=img.point(lambda v:255 if v<215 else 0).convert('L')
    bb=nb.getbbox() or (0,0,W,Hh)
    bb=(max(0,bb[0]-6),max(0,bb[1]-6),min(W,bb[2]+6),min(Hh,bb[3]+6))
    # room rects in pixels
    rects={}
    for k,r in rooms.items():
        p1=f(r['x0'],r['y0']);p2=f(r['x1'],r['y1'])
        rects[k]=(min(p1[0],p2[0]),min(p1[1],p2[1]),max(p1[0],p2[0]),max(p1[1],p2[1]),r.get('name') or r.get('custom_name') or k)
    crop=img.crop(bb);cw,ch=crop.size
    s=min(OW/cw,OH/ch);nw_,nh_=int(cw*s),int(ch*s);ox,oy=(OW-nw_)//2,(OH-nh_)//2
    out=render(crop,nw_,nh_,OW,OH,ox,oy)
    def tp(x,y):return int((x-bb[0])*s+ox),int((y-bb[1])*s+oy)
    buf=io.BytesIO();out.save(buf,'JPEG',quality=88)
    rl=[]
    for k,(a,b,c,d,n) in rects.items():
        cx,cy=tp((a+c)/2,(b+d)/2);rl.append({'id':int(k),'name':n,'x':cx,'y':cy})
    vp=at.get('vacuum_position') or {}
    rx,ry=tp(*f(vp.get('x',0),vp.get('y',0)))
    cache.update(t=time.time(),jpg=buf.getvalue(),js=json.dumps({'w':OW,'h':OH,'rooms':rl,'robot':{'x':rx,'y':ry},'cal':at['calibration_points']}))
import re,html
import unicodedata
NEWS={'t':0,'b':b'{"t":"--","s":"","n":[],"sp":[]}'}
OK=set(" !#$%&'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[]_abcdefghijklmnopqrstuvwxyz\u00b0\u00b7\u00e0\u00e8\u00e9\u00ec\u00f2\u00f9\u00c0\u00c8\u00c9\u00cc\u00d2\u00d9\u2019\u00ab\u00bb\u2013\u2026\u00b2")
def clean(t):
    t=html.unescape(re.sub(r'<!\[CDATA\[|\]\]>','',t)).strip()
    for x,y in (('\u201c','\u00ab'),('\u201d','\u00bb'),('\u2018',"'"),('\u2014','\u2013'),('"','\u00bb')): t=t.replace(x,y)
    o=''
    for c in t:
        if c in OK: o+=c
        else:
            d=unicodedata.normalize('NFD',c)[0]
            if d in OK: o+=d
    return o[:95]
def feed(n):
    x=urllib.request.urlopen(urllib.request.Request('https://example.org/rss/rss_%s.xml'%n,headers={'User-Agent':'Mozilla/5.0'}),timeout=10).read().decode('utf-8','ignore')
    return [clean(m) for m in re.findall(r'<item>\s*<title>(.*?)</title>',x,re.S)[:5]]
def news():
    if time.time()-NEWS['t']<600: return NEWS['b']
    try:
        n=feed('regione');sp=feed('sport')
        NEWS['b']=json.dumps({'t':n[0] if n else '--','s':'Notizie locali','n':n,'sp':sp}).encode();NEWS['t']=time.time()
    except Exception: pass
    return NEWS['b']
    try:
        x=urllib.request.urlopen(urllib.request.Request('https://example.org/rss/rss_sport.xml',headers={'User-Agent':'Mozilla/5.0'}),timeout=10).read().decode('utf-8','ignore')
        m=re.search(r'<item>.*?<title>(.*?)</title>',x,re.S)
        t=html.unescape(re.sub(r'<!\[CDATA\[|\]\]>','',m.group(1))).strip()
        NEWS['b']=json.dumps({'t':t,'s':'Sport - Notizie locali'}).encode();NEWS['t']=time.time()
    except Exception: pass
    return NEWS['b']
VISTA='<!doctype html><meta name=viewport content="width=device-width,initial-scale=1"><body style="margin:0;background:#eef2f9;font-family:sans-serif"><div id=w style="position:relative;width:100vw;max-width:520px;margin:0 auto"><img id=m src=/mappa.jpg style="width:100%;display:block"></div><script>function u(){fetch("/mappa.json").then(r=>r.json()).then(j=>{var w=document.getElementById("w");w.querySelectorAll(".c").forEach(e=>e.remove());j.rooms.forEach(r=>{var d=document.createElement("div");d.className="c";d.textContent=r.name;d.style.cssText="position:absolute;transform:translate(-50%,-50%);background:#fffd;border-radius:11px;padding:3px 9px;font-size:3vw;box-shadow:0 1px 4px #0004;left:"+r.x/j.w*100+"%;top:"+r.y/j.h*100+"%";w.appendChild(d)});var b=document.createElement("div");b.className="c";b.style.cssText="position:absolute;width:3%;height:3%;background:#22c55e;border:2px solid #fff;border-radius:50%;transform:translate(-50%,-50%);left:"+j.robot.x/j.w*100+"%;top:"+j.robot.y/j.h*100+"%";w.appendChild(b);document.getElementById("m").src="/mappa.jpg?"+Date.now()})}u();setInterval(u,6000)</script>'
class Hd(BaseHTTPRequestHandler):
    def _origine_ok(s):
        import re as _re, urllib.parse as _up
        host = s.headers.get("Host", "")
        if not _re.match(r"^(\d{1,3}\.){3}\d{1,3}(:\d+)?$|^localhost(:\d+)?$", host):
            return False
        o = s.headers.get("Origin") or s.headers.get("Referer") or ""
        if not o:
            return True
        return _up.urlparse(o).netloc == host

    def do_GET(s):
        if not s._origine_ok():
            s.send_response(403); s.end_headers(); s.wfile.write(b"no"); return
        try:
            if s.path.startswith('/news.json'):
                b=news();s.send_response(200);s.send_header('Content-Type','application/json');s.send_header('Content-Length',str(len(b)));s.end_headers();s.wfile.write(b);return
            if s.path.startswith('/raw.png'):
                b=get('/api/camera_proxy/'+CAM);s.send_response(200);s.send_header('Content-Type','image/png');s.send_header('Content-Length',str(len(b)));s.end_headers();s.wfile.write(b);return
            if s.path.startswith('/vista'):
                b=VISTA.encode();s.send_response(200);s.send_header('Content-Type','text/html; charset=utf-8');s.send_header('Content-Length',str(len(b)));s.end_headers();s.wfile.write(b);return
            build()
            if s.path.startswith('/mappa.jpg'):b,t=cache['jpg'],'image/jpeg'
            elif s.path.startswith('/mappa.json'):b,t=cache['js'].encode(),'application/json'
            else:b,t=b'ok','text/plain'
            s.send_response(200);s.send_header('Content-Type',t);s.send_header('Content-Length',str(len(b)));s.end_headers();s.wfile.write(b)
        except Exception as e:
            m=repr(e).encode();s.send_response(500);s.send_header('Content-Length',str(len(m)));s.end_headers();s.wfile.write(m)
Hd.timeout=15
ThreadingHTTPServer.daemon_threads=True
ThreadingHTTPServer(('0.0.0.0',8097),Hd).serve_forever()
