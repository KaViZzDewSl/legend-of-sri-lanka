// The first look around: on the home screen, one button at a time is lit and one or two lines say what it does.
// Shown once to every new name; the "How to play" page has a button that shows it again.
export const TOUR = [
  ['[data-a="story"]', ['Story', 'කතාව'], ['Twelve chapters, five fights each. Finish a chapter and its heroes are yours for free. The last chapter gives you seven.', 'පරිච්ඡේද 12යි, එකකට සටන් 5යි. පරිච්ඡේදයක් ඉවර කළාම ඒකේ යෝධයෝ නොමිලේම ඔයාට. අන්තිම එකෙන් හත් දෙනෙක්.']],
  ['[data-a="cpu"]', ['Quick fight', 'ඉක්මන් සටනක්'], ['Pick a hero, a rival and a place. Each win pays 10 credits.', 'යෝධයෙක්, විරුද්ධකාරයෙක්, තැනක් තෝරලා ගහන්න. දිනන හැම පාරකටම ක්‍රෙඩිට් 10යි.']],
  ['.tp-l', ['Your credits', 'ඔයාගේ ක්‍රෙඩිට්'], ['Story fights pay the most, 40 or more the first time you win one. Spend credits on a locked hero if you do not want to wait for the chapter.', 'වැඩියෙන්ම හම්බ වෙන්නේ කතාවෙන්: පළමු වතාවට දිනන සටනකට 40ක් හරි වැඩිය. පරිච්ඡේදය එනකම් ඉන්න බැරි නම් ක්‍රෙඩිට් දීලා යෝධයෙක් ගන්න පුළුවන්.']],
  ['[data-a="online"]', ['Online', 'ඔන්ලයින්'], ['Make a room, send the code to your friends and fight from your own phones. Two or four can play.', 'Room එකක් හදලා code එක යාළුවන්ට යවන්න. දෙන්නෙක්ට හරි හතර දෙනෙක්ට හරි තමන්ගෙ phone එකෙන් ගහන්න පුළුවන්.']],
  ['[data-a="champs"]', ['Championships', 'ශූරතා'], ['Beat everybody in a row to win a belt. A belt also cuts the price of one hero in half.', 'පිට පිට හැමෝම පැරදුවොත් පටියක් හම්බ වෙනවා. ඒත් එක්කම එක යෝධයෙක් බාගෙ ගාණට.']],
  ['[data-a="settings"]', ['Settings', 'සෙටින්ග්ස්'], ['Language, sound, buttons and picture quality. If the game feels slow, turn the picture quality down here.', 'භාෂාව, සද්දේ, බොත්තම්, picture quality ඔක්කොම මෙතන. Game එක හෙමින් නම් quality එක අඩු කරන්න.']],
  ['[data-a="tut"]', ['Learn to fight', 'ගහන්න ඉගෙනගන්න'], ['Every move, one at a time. It takes two or three minutes.', 'හැම shot එකක්ම එකින් එක. විනාඩි දෙක තුනයි යන්නේ.']],
];
export function drawTour(SC, i, li, ends) { // i: which one. ends(): called when a target is missing
  SC.querySelector('.tr')?.remove(); const ho = SC.querySelector('.ho'), [q, h, p] = TOUR[i], e = ho?.querySelector(q); if (!e) return ends(); ho.inert = true; ho.classList.add('still');
  const T = document.createElement('div'), last = i === TOUR.length - 1; T.className = 'tr'; T.innerHTML = `<i></i><section role="dialog" aria-modal="true" aria-labelledby="tr-h"><small>${i + 1} / ${TOUR.length}</small><h2 id="tr-h">${h[li]}</h2><p>${p[li]}</p><div>${last ? '' : `<button data-a="tourx">${['Skip', 'මඟහරින්න'][li]}</button>`}<button class="go" data-a="${last ? 'tourx' : 'tourn'}">${last ? ['Start playing', 'ගහමු'][li] : ['Next', 'ඊළඟ එක'][li]}</button></div></section>`; SC.append(T); placeTour(SC, i); T.querySelector('.go').focus({ preventScroll: true });
}
export function placeTour(SC, i) { // the light goes round the button, the words go where there is room
  const T = SC.querySelector('.tr'), e = SC.querySelector('.ho ' + TOUR[i]?.[0]); if (!T || !e) return; const o = T.getBoundingClientRect(), r = e.getBoundingClientRect(), [L, B] = T.children; B.style.width = ''; const x = r.left - o.left, y = r.top - o.top, w = r.width, h = r.height, W = o.width, H = o.height, g = 16, m = 10, room = Math.max(x - g - m, W - x - w - g - m); if (room < 400 && room >= 240) B.style.width = Math.floor(room) + 'px'; const bw = B.offsetWidth, bh = B.offsetHeight, c = (v, a, b) => Math.max(a, Math.min(b, v));
  L.style.cssText = `left:${x - 7}px;top:${y - 7}px;width:${w + 14}px;height:${h + 14}px`; const cx = c(x + w / 2 - bw / 2, m, W - bw - m), cy = c(y + h / 2 - bh / 2, m, H - bh - m);
  const at = x - g - bw >= m - 1 ? [x - g - bw, cy] : x + w + g + bw <= W - m ? [x + w + g, cy] : y + h + g + bh <= H - m ? [cx, y + h + g] : [cx, Math.max(m, y - g - bh)]; B.style.left = at[0] + 'px'; B.style.top = at[1] + 'px';
}
