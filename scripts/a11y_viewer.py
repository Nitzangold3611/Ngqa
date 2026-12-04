#!/usr/bin/env python3
"""Keyboard accessibility for the slide viewer in every course page (v3.19).

- Arrows / PageUp / PageDown / Space / Home / End move between slides in every view:
  normal, full screen (also ArrowUp/ArrowDown, Enter, Backspace) and the phone scroll view.
- A focused button or link keeps its own Space/Enter; text fields keep all their keys.
- F = full screen, ? or H = keyboard help panel (a dialog that also works inside full screen).
- Entering full screen moves focus into the slide; leaving it returns focus to the full-screen button.
- The slide counter is announced to screen readers (aria-live).
Idempotent: run again after a course page is rebuilt.  usage: a11y_viewer.py [course ...]
"""
import sys, pathlib, re
ROOT = pathlib.Path(__file__).resolve().parents[1] / 'site' / 'courses'
MARK = '/* a11y-kb v3.19 */'

OLD = ("if(e.key==='Escape'){if(document.body.classList.contains('toc-open')){openToc(false);return}pfs(false);return}"
       "if(document.body.classList.contains('toc-open')||feedOn())return;\n"
       "  if(['ArrowLeft','PageDown',' '].includes(e.key)){e.preventDefault();show(idx+1)}\n"
       "  else if(['ArrowRight','PageUp'].includes(e.key)){e.preventDefault();show(idx-1)}\n"
       "  else if(e.key==='Home')show(0);else if(e.key==='End')show(cur.slides.length-1)});")

NEW = MARK + r"""if(e.altKey||e.ctrlKey||e.metaKey)return;
  if(e.key==='Escape'){if(kbOpen()){kbHelp(false);return}if(document.body.classList.contains('toc-open')){openToc(false);return}pfs(false);if(document.fullscreenElement)document.exitFullscreen().catch(()=>{});return}
  if(kbOpen()||document.body.classList.contains('toc-open'))return;
  const t=e.target;if(t&&t.closest&&t.closest('input,textarea,select,[contenteditable="true"]'))return;
  if((e.key===' '||e.key==='Enter')&&t&&t.closest&&t.closest('button,a,[role="button"],summary'))return;
  if(e.key==='?'||(e.code==='Slash'&&e.shiftKey)||e.code==='KeyH'){e.preventDefault();kbHelp(true);return}
  const fsOn=!!document.fullscreenElement||$('frame').classList.contains('pfs');
  const NX=['ArrowLeft','PageDown',' '],PV=['ArrowRight','PageUp'];if(fsOn){NX.push('ArrowDown','Enter');PV.push('ArrowUp','Backspace')}
  const go=n=>(feedOn()&&!fsOn)?goTo(n):show(n);
  if(NX.includes(e.key)){e.preventDefault();go(idx+1)}
  else if(PV.includes(e.key)){e.preventDefault();go(idx-1)}
  else if(e.key==='Home'){e.preventDefault();go(0)}else if(e.key==='End'){e.preventDefault();go(cur.slides.length-1)}
  else if(e.code==='KeyF'&&!e.shiftKey){e.preventDefault();$('fs').click()}});
function kbOpen(){const d=document.getElementById('kbh');return !!(d&&!d.hidden)}
let kbBack=null;
function kbHelp(on){let d=document.getElementById('kbh');
  if(!d){d=document.createElement('div');d.id='kbh';d.className='kbh';d.hidden=true;d.setAttribute('role','dialog');d.setAttribute('aria-modal','true');d.setAttribute('aria-labelledby','kbht');
    d.innerHTML='<div class="kbc"><h2 id="kbht">קיצורי מקלדת במצגת</h2><table><tbody>'+
      [[['←','Page Down','רווח'],'לשקף הבא'],[['→','Page Up'],'לשקף הקודם'],[['↓','Enter'],'לשקף הבא (במסך מלא)'],[['↑','Backspace'],'לשקף הקודם (במסך מלא)'],[['Home'],'לשקף הראשון'],[['End'],'לשקף האחרון'],
       [['F'],'מסך מלא'],[['Esc'],'יציאה ממסך מלא או סגירת חלון'],[['Tab'],'מעבר בין הכפתורים והקישורים'],[['/'],'חיפוש בחומרי הקורס'],[['?','H'],'החלון הזה']]
      .map(r=>'<tr><th scope="row">'+r[0].map(k=>'<kbd>'+k+'</kbd>').join(' או ')+'</th><td>'+r[1]+'</td></tr>').join('')+
      '</tbody></table><button type="button" class="btn kbx" id="kbx">סגירה</button></div>';
    d.addEventListener('click',ev=>{if(ev.target===d||ev.target.id==='kbx')kbHelp(false)});
    d.addEventListener('keydown',ev=>{if(ev.key==='Tab'){ev.preventDefault();d.querySelector('#kbx').focus()}});}
  if(on){(document.fullscreenElement||document.body).appendChild(d);kbBack=document.activeElement;d.hidden=false;d.querySelector('#kbx').focus()}
  else{d.hidden=true;if(kbBack&&kbBack.focus)kbBack.focus({preventScroll:true});kbBack=null}}
document.addEventListener('fullscreenchange',()=>{const f=$('frame');if(!f)return;
  if(document.fullscreenElement===f){f.tabIndex=-1;f.focus({preventScroll:true})}
  else if(cur){const a=document.activeElement;if(!a||a===document.body||f.contains(a))$('fs').focus({preventScroll:true})}});"""

CSS = ("\n/* a11y-kb v3.19 */.kbh{position:fixed;inset:0;z-index:9999;background:rgba(10,14,40,.55);display:flex;align-items:center;justify-content:center;padding:16px}"
       ".kbh[hidden]{display:none}.kbc{background:#fff;color:#1a1a2e;border-radius:14px;max-width:520px;width:100%;padding:22px 24px;box-shadow:0 20px 50px rgba(0,0,0,.3);direction:rtl;text-align:right}"
       ".kbc h2{margin:0 0 12px;font-size:1.25rem}.kbc table{width:100%;border-collapse:collapse;font-size:.95rem}.kbc th,.kbc td{padding:7px 4px;border-bottom:1px solid #e5e7eb;vertical-align:top}"
       ".kbc th{font-weight:400;white-space:nowrap;padding-left:14px}.kbc kbd{font-family:inherit;background:#f1f5f9;border:1px solid #cbd5e1;border-radius:6px;padding:1px 7px;direction:ltr;unicode-bidi:isolate}"
       ".kbc .kbx{margin-top:14px;background:#1e1b4b;color:#fff;border:0;padding:9px 22px;border-radius:10px;font:inherit;font-weight:700;cursor:pointer}#frame:focus{outline:none}#frame:focus-visible{outline:3px solid var(--orange);outline-offset:-3px}\n")

KB_BTN = ('<button class="btn" id="kbb" type="button" aria-label="קיצורי מקלדת" title="קיצורי מקלדת (?)" aria-haspopup="dialog">'
          '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="2" y="6" width="20" height="12" rx="2"/><path d="M6 10h.01M10 10h.01M14 10h.01M18 10h.01M7 14h10"/></svg>'
          '<span class="lb">מקלדת</span></button>\n      ')

def patch(p):
    t = p.read_text(encoding='utf-8')
    if MARK in t:
        return 'already'
    assert t.count(OLD) == 1, f'{p}: viewer key handler not found'
    t = t.replace(OLD, NEW)
    t = t.replace('<span class="count" id="count">', '<span class="count" id="count" aria-live="polite" aria-atomic="true">', 1)
    i = t.index('<button class="btn" id="fs" type="button"')
    t = t[:i] + KB_BTN + t[i:]
    t = t.replace("$('fs').onclick=", "$('kbb').onclick=()=>kbHelp(true);$('fs').onclick=", 1)
    t = t.replace('</style>', CSS + '</style>', 1)
    t = t.replace('id="prt" type="button" aria-label="הדפסת המצגת"', 'id="prt" type="button" aria-label="הדפסה של המצגת"')
    p.write_text(t, encoding='utf-8')
    return 'patched'

if __name__ == '__main__':
    names = sys.argv[1:] or sorted(d.name for d in ROOT.iterdir() if (d / 'index.html').exists() and 'show(idx+1)' in (d / 'index.html').read_text(encoding='utf-8'))
    for n in names:
        print(n, patch(ROOT / n / 'index.html'))
