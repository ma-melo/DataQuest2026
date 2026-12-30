"""TopoJSON (Natural Earth 110m, o mesmo dos notebooks) -> caminhos SVG em Equal Earth"""
import json, math
def carregar(path):
    t=json.load(open(path)); sx,sy=t['transform']['scale']; tx,ty=t['transform']['translate']; arcs=[]
    for a in t['arcs']:
        x=y=0; pts=[]
        for dx,dy in a: x+=dx; y+=dy; pts.append((x*sx+tx,y*sy+ty))
        arcs.append(pts)
    def anel(idx):
        r=[]
        for i in idx:
            p=arcs[i] if i>=0 else arcs[~i][::-1]; r+=p[1:] if r else p
        return r
    out=[]
    for g in t['objects']['countries']['geometries']:
        polys=[g['arcs']] if g['type']=='Polygon' else g.get('arcs',[])
        out.append((g.get('id'),[[anel(r) for r in poly] for poly in polys]))
    return out
A1,A2,A3,A4=1.340264,-.081106,.000893,.003796; M=math.sqrt(3)/2
def ee(lon,lat):
    th=math.asin(M*math.sin(math.radians(lat))); t2=th*th; t6=t2**3
    return (math.radians(lon)*math.cos(th)/(M*(A1+3*A2*t2+t6*(7*A3+9*A4*t2))), -th*(A1+A2*t2+t6*(A3+A4*t2)))
def caminhos(geo,x,y,w,lat0=-57,lat1=78,minarea=0.0):
    k=w/(2*ee(180,0)[0]); y0=ee(0,lat1)[1]; h=(ee(0,lat0)[1]-y0)*k; res=[]
    for cid,polys in geo:
        if cid==10: continue
        d=''
        for poly in polys:
            for r in poly:
                pts=[ee(a,max(min(b,85),-60)) for a,b in r]; pts=[(x+w/2+p*k, y+(q-y0)*k) for p,q in pts]
                ar=abs(sum(pts[i][0]*pts[i-1][1]-pts[i-1][0]*pts[i][1] for i in range(len(pts))))/2
                if ar<minarea: continue
                s=[]; lx=ly=None
                for p,q in pts:
                    if lx is None or abs(p-lx)+abs(q-ly)>.55: s.append(f'{p:.1f},{q:.1f}'); lx,ly=p,q
                if len(s)>2: d+='M'+'L'.join(s)+'Z'
        if d: res.append((cid,d))
    return res,h
