# The home-screen icon: a raksha mask with a gold crown and cobras, drawn here from scratch. python tools/icon2.py -> raw/icon/icon.html
half = '''
<!-- cobras of the crown -->
<g stroke="#1a0503" stroke-width="7" stroke-linejoin="round">
<path fill="url(#grn)" d="M392 214C430 196 452 160 444 118C440 92 420 74 398 76C376 78 362 100 366 124C370 146 384 156 378 178L352 214Z"/>
<path fill="url(#gold)" d="M398 98C412 98 424 110 426 128C428 150 416 170 404 180C402 156 388 146 386 124C384 110 388 98 398 98Z"/>
<path fill="url(#grn)" d="M330 150C358 138 372 106 364 72C358 48 340 34 322 38C304 42 296 60 300 82C303 98 312 108 306 128Z"/>
<path fill="url(#gold)" d="M324 58C336 58 346 72 346 88C346 104 338 118 328 126C328 108 318 98 317 80C316 68 318 58 324 58Z"/>
</g>
<g fill="#160302"><circle cx="399" cy="96" r="5.500"/><circle cx="413" cy="97" r="5.500"/><circle cx="321" cy="57" r="4.500"/><circle cx="334" cy="57" r="4.500"/></g>
<!-- ear with flame -->
<path fill="url(#gold)" stroke="#1a0503" stroke-width="7" stroke-linejoin="round" d="M408 236C440 214 470 222 490 204C486 236 494 250 480 276C496 288 492 312 476 324C482 348 462 364 444 366C446 384 430 396 410 392Z"/>
<circle cx="440" cy="300" r="22" fill="#b3121a" stroke="#1a0503" stroke-width="6"/><circle cx="434" cy="293" r="7" fill="#ff8a70"/>
'''
face = '''
<!-- cheek, brow, eye -->
<path fill="url(#ck)" d="M270 330C300 318 366 318 392 352C396 396 370 424 330 430C300 420 276 390 270 330Z"/>
<path fill="url(#gold)" stroke="#1a0503" stroke-width="7" stroke-linejoin="round" d="M268 262C290 222 350 196 414 212C404 218 402 226 408 236C364 224 318 242 288 282Z"/>
<circle cx="338" cy="284" r="46" fill="#fff6dc" stroke="#1a0503" stroke-width="8"/><circle cx="338" cy="284" r="46" fill="url(#eye)"/>
<circle cx="329" cy="288" r="23" fill="#e8a010"/><circle cx="329" cy="288" r="13" fill="#100302"/><circle cx="337" cy="279" r="6" fill="#fff"/>
<path fill="none" stroke="#ffd27a" stroke-width="5" stroke-linecap="round" d="M306 336C330 348 362 342 382 320" opacity=".8"/>
'''
mouth = '''
<path fill="#fff6dc" stroke="#1a0503" stroke-width="5" stroke-linejoin="round" d="M258 384h26v25q-13 9-26 0zM287 384h24v22q-12 9-24 0z"/>
<path fill="#fffaf0" stroke="#1a0503" stroke-width="7" stroke-linejoin="round" d="M314 380L356 372C362 410 356 444 336 470C338 436 326 408 314 380Z"/>
'''
m = lambda s: s + '<g transform="matrix(-1 0 0 1 512 0)">' + s + '</g>'
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="1024" height="1024"><defs>
<radialGradient id="bg" cx=".5" cy=".46" r=".72"><stop offset="0" stop-color="#ffb03a"/><stop offset=".34" stop-color="#d8420f"/><stop offset=".7" stop-color="#5c0b10"/><stop offset="1" stop-color="#1c0408"/></radialGradient>
<linearGradient id="gold" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff0a8"/><stop offset=".42" stop-color="#f2b234"/><stop offset="1" stop-color="#a4560f"/></linearGradient>
<linearGradient id="grn" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#35c48c"/><stop offset="1" stop-color="#075a4a"/></linearGradient>
<radialGradient id="skin" cx=".5" cy=".3" r=".8"><stop offset="0" stop-color="#f0402c"/><stop offset=".55" stop-color="#b5121a"/><stop offset="1" stop-color="#5e0610"/></radialGradient>
<radialGradient id="ck" cx=".5" cy=".3" r=".7"><stop offset="0" stop-color="#ff7a44"/><stop offset="1" stop-color="#ff7a4400"/></radialGradient>
<radialGradient id="eye" cx=".4" cy=".6" r=".62"><stop offset=".62" stop-color="#0000"/><stop offset="1" stop-color="#8a3a10b0"/></radialGradient>
<filter id="sh" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="10" stdDeviation="12" flood-color="#1c0203" flood-opacity=".75"/></filter></defs>
<rect width="512" height="512" fill="url(#bg)"/>
<g fill="#ffd36a" opacity=".2">{''.join(f'<path transform="rotate({a} 256 240)" d="M256 240L238 -140L274 -140Z"/>' for a in range(0, 360, 18))}</g>
<g transform="translate(256 262) scale(.93) translate(-256 -256)" filter="url(#sh)">{m(half)}
<path fill="url(#gold)" stroke="#1a0503" stroke-width="7" stroke-linejoin="round" d="M256 -6C264 30 274 44 296 60C290 70 288 78 290 88C312 100 322 116 322 136C360 150 396 178 412 222C360 190 152 190 100 222C116 178 152 150 190 136C190 116 200 100 222 88C224 78 222 70 216 60C238 44 248 30 256 -6Z"/>
<path fill="none" stroke="#7a3a08" stroke-width="6" stroke-linecap="round" d="M224 90Q256 104 288 90M193 138Q256 160 319 138"/>
<path fill="#b3121a" stroke="#1a0503" stroke-width="6" d="M256 150L276 175L256 200L236 175Z"/><path fill="#ff8a70" d="M256 158L266 173L256 176L246 173Z"/><circle cx="256" cy="116" r="9" fill="#17a07a" stroke="#1a0503" stroke-width="5"/>
<path fill="url(#skin)" stroke="#1a0503" stroke-width="9" stroke-linejoin="round" d="M256 198C330 194 396 212 412 236C424 300 414 386 372 440C340 482 300 506 256 506C212 506 172 482 140 440C98 386 88 300 100 236C116 212 182 194 256 198Z"/>
{m(face)}
<path fill="#ff9a4a" stroke="#1a0503" stroke-width="7" stroke-linejoin="round" d="M256 246C268 262 274 296 280 316C300 320 306 350 288 356C276 360 268 352 256 352C244 352 236 360 224 356C206 350 212 320 232 316C238 296 244 262 256 246Z"/><g fill="#3a0608"><ellipse cx="277" cy="341" rx="8" ry="6"/><ellipse cx="235" cy="341" rx="8" ry="6"/></g>
<path fill="#2a0308" stroke="#1a0503" stroke-width="8" stroke-linejoin="round" d="M140 366C200 388 312 388 372 366C376 420 330 474 256 474C182 474 136 420 140 366Z"/>
<path fill="#e02a2a" d="M214 436C230 416 282 416 298 436C292 462 276 468 256 468C236 468 220 462 214 436Z"/>{m(mouth)}
</g></svg>'''
open('raw/icon/icon.html', 'w', encoding='utf-8').write('<!DOCTYPE html><style>*{margin:0}svg{display:block}</style>' + svg)
