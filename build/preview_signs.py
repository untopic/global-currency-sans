import sys
from fontTools.pens.svgPathPen import SVGPathPen
from new_signs import NEW_SIGNS, build_glyph
out=sys.argv[1]
parts=[]; y=0; mx=0
for w in (300,400,700,900):
    x=0
    for cp,(name,fn) in [(c,v) for c,v in NEW_SIGNS.items() if not sys.argv[2:] or hex(c)[2:].upper() in sys.argv[2:]]:
        g,adv,_=build_glyph(fn,w)
        class GS(dict): pass
        pen=SVGPathPen(None); g.draw(pen,None)
        parts.append(f'<g transform="translate({x},{y+900}) scale(1,-1)"><path d="{pen.getCommands()}" fill-rule="nonzero"/></g>')
        x+=adv+60
    mx=max(mx,x); y+=1000
print(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-50 0 {max(mx+100,y+100)} {max(mx+100,y+100)}" width="1000" height="1000"><rect width="100%" height="100%" fill="#fff"/>{"".join(parts)}</svg>', file=open(out,'w'))
