from base import *
T,O,N='#14DACD','#F38911','#121133'
# workflow: trigger -> agent -> tools, plus a robot head
box=lambda x,y,w,h,f: f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="{f}"/>'
flow=f'''<g filter="url(#sh)">
 {box(170,230,110,80,'#fff')}<path d="M205 255l25 15-25 15z" fill="{O}"/>
 <path d="M280 270H360" stroke="{T}" stroke-width="5"/><circle cx="360" cy="270" r="7" fill="{T}"/>
 {box(360,200,240,140,N)}<rect x="360" y="200" width="240" height="140" rx="16" fill="none" stroke="{T}" stroke-width="5"/>
 <g transform="translate(480 262)">
  <rect x="-48" y="-38" width="96" height="74" rx="18" fill="#fff"/>
  <circle cx="-20" cy="-4" r="10" fill="{T}"/><circle cx="20" cy="-4" r="10" fill="{T}"/>
  <rect x="-22" y="18" width="44" height="7" rx="3.5" fill="#d9dcea"/>
  <path d="M0 -38v-16" stroke="#fff" stroke-width="6"/><circle cy="-58" r="8" fill="{O}"/>
 </g>
 {''.join(f'<path d="M{400+i*80} 340V400" stroke="{T}" stroke-width="4" stroke-dasharray="7 7"/>{box(370+i*80,400,60,60,"#fff")}<circle cx="{400+i*80}" cy="430" r="13" fill="{[T,O,T][i]}"/>' for i in range(3))}
 <path d="M600 270H680" stroke="{T}" stroke-width="5"/><circle cx="680" cy="270" r="7" fill="{T}"/>
 {box(680,220,120,100,'#fff')}
 <circle cx="740" cy="270" r="30" fill="{T}"/><path d="M724 270l11 12 22-25" fill="none" stroke="#fff" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>
</g>'''
open('agents.svg','w').write(page(flow))
