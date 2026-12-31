// The painted pictures: who has a card, and the card of every place. Anyone without one keeps the picture taken of their 3D body.
const CARD = new Set('ravana mahasona kalu mohini gopalu yanthra gurulu naga kinduri vidula gini ulama sinha grahana sura malli thera surya sona angam kavi khanja labhiya neon vega tharu hima basic shape thadi sedas kukka dinel gindari party andare'.split(' '));
export const face = id => CARD.has(id) ? `art/f-${id}.webp` : `portraits/${id}.webp`;
export const place = id => `art/st-${id}.webp`;
// families, shown on the fighter screen
const YODHA = 'malli kavi sona angam thera neon vega khanja surya labhiya'.split(' '), HERO = 'vidula hima tharu gini sinha grahana sura ulama'.split(' ');
export const family = id => YODHA.includes(id) ? ['Ten Great Giants', 'දස මහා යෝධයෝ'] : HERO.includes(id) ? ['Heroes', 'සූරයෝ'] : ['basic', 'shape', 'thadi'].includes(id) ? ['Troublemakers', 'කරදරකාරයෝ'] : ['sedas', 'kukka', 'dinel', 'gindari', 'party'].includes(id) ? ['For the Video', 'වීඩියෝ කට්ටිය'] : ['Folklore', 'ජනප්‍රවාද'];
export const style = d => d.pow > 1.07 ? ['Heavy hitter', 'බර පහර'] : d.spd > 1.08 ? ['Fast', 'වේගවත්'] : d.p.some(p => p.k === 'proj' || p.k === 'beam') ? ['Fights from range', 'දුර සටන්'] : ['All-rounder', 'සමබර'];
export const hard = d => { const v = (d.hp < 98 ? 1 : 0) + (d.spd > 1.12 ? 1 : 0) + (d.p.filter(p => /tele|seize|pillar|pull/.test(p.k)).length > 1 ? 1 : 0); return Math.min(2, v); };
// a line about every place, for the stage screen and the chronicle
export const ABOUT = {
  colombo: ['The first great capital. Oil lamps burn between the stone pillars all night.', 'පළමු මහා අගනුවර. ගල් කණු අතරේ රෑ පුරාම පහන් දැල්වෙනවා.'],
  sigiriya: ['A king built his palace on top of this rock, behind the paws of a lion.', 'රජෙක් මේ ගල මුදුනේ මාළිගාවක් හැදුවා. දොරටුව ළඟ සිංහ පාද.'],
  lanka: ['The burning city of the ten-headed king, high in the mountains.', 'කඳු මුදුනේ තියෙන දස හිස් රජුගේ ගිනි නගරය.'],
  knuckles: ['Cloud forest and cold wind. The peaks look like a closed fist.', 'මීදුම් වනාන්තරයි සීතල හුළඟයි. කඳු මුදුන් මිට මොළවපු අතක් වගේ.'],
  mirissa: ['White sand and a loud sea. Whales pass by further out.', 'සුදු වැල්ලයි රළ සද්දයයි. ඈත මුහුදේ තල්මස්සු යනවා.'],
  galle: ['An old harbour in a storm. Ships came here two thousand years ago.', 'කුණාටුවක් මැද පරණ වරායක්. අවුරුදු දෙදාහකට කලින් මෙතනට නැව් ආවා.'],
  nagadeepa: ['The island of the serpent kings, in a quiet northern sea.', 'උතුරු මුහුදේ නාග රජවරුන්ගේ දූපත.'],
  ella: ['The bridge has nine arches and not one steel beam. The train still crosses it.', 'පාලමේ ආරුක්කු නවයයි. යකඩ බාල්ක එකක්වත් නෑ. කෝච්චිය තාමත් ඒක උඩින් යනවා.'],
  sripada: ['People climb all night to see the sun come up. We fight at the bottom, by the tea shops.', 'ඉර පායනවා බලන්න මිනිස්සු රෑ පුරාම නගිනවා. අපි ගහගන්නේ පල්ලෙහා, තේ කඩ ළඟ.'],
  horton: ['The plain stops at World\'s End, and the drop is about 870 metres.', 'තැන්න ලෝකාන්තයෙන් ඉවර වෙනවා. පල්ලෙහාට මීටර් 870ක් විතර.'],
  port: ['This ground was sea a few years ago.', 'අවුරුදු කීපයකට කලින් මේක මුහුද.'],
  ritigala: ['Forest monks lived on this mountain. People say the yakshas still do.', 'මේ කන්දේ වනවාසී හාමුදුරුවරු හිටියා. යක්ෂයෝ තාමත් ඉන්නවා කියනවා.'],
};
