// The first and second super of every fighter: a lift that ends on the ground, and a string of blows that ends in the air.
// [lift, how it is done], [finish out of the air, how it gets there], order of the string, then the two names.
// how a lift is done: 0 turns with them held, 1 leaps with them, 2 does it twice
// how the leap starts: 0 a run, 1 off the enemy's own chest, 2 over their head and back
export const SIG = {
  ravana: ['press', 1, 'super', 1, 'LRLK', ['OVER THE THRONE', 'සිංහාසනේ උඩින්'], ['TEN FISTS', 'අත් දහය']],
  mahasona: ['choke', 1, 'stomp', 0, 'LRKL', ['GRAVE LIFT', 'සොහොන් ඇල්ල'], ['ON THE TOMB', 'සොහොන උඩට']],
  surya: ['hip', 0, 'spin', 1, 'LLRK', ['THE BOW BENDS', 'දුන්න නැමෙනවා'], ['WHEEL OF THE SUN', 'හිරු රෝදය']],
  vidula: ['cutter', 0, 'volley', 0, 'LRLK', ['OUT OF NOWHERE', 'කොහෙන්ද ආවේ'], ['RAIN OF HANDS', 'පහර වැස්ස']],
  hima: ['suplex', 1, 'axe', 0, 'KLRL', ['COLD FRONT', 'සීත හුළඟ'], ['FALLING ICE', 'වැටෙන අයිස්']],
  tharu: ['bomb', 1, 'knee', 2, 'LRKR', ['METEOR', 'උල්කාපාතය'], ['ORBIT KNEE', 'කක්ෂයේ දණ']],
  gini: ['cutter', 2, 'spin', 2, 'KLKR', ['TWO SPARKS', 'පුලිඟු දෙක'], ['TORCH WHEEL', 'පන්දම් රෝදය']],
  naga: ['lock', 0, 'feet', 1, 'LLRK', ['COIL', 'දඟරය'], ['TAIL AND FANG', 'වලිගයයි දළයි']],
  gurulu: ['shoulder', 1, 'stomp', 1, 'KLRK', ['CARRIED UP', 'උඩට ගෙනිහින්'], ['TALONS', 'නියපොතු']],
  yanthra: ['pile', 0, 'butt', 0, 'RLRK', ['THE ANVIL', 'කිණිහිරය'], ['HAMMER HEAD', 'මිටි ඔළුව']],
  ulama: ['choke', 2, 'elbow', 2, 'LRKL', ['TWO CRIES', 'හඬවල් දෙක'], ['OUT OF THE DARK', 'අඳුරෙන් එළියට']],
  vega: ['buster', 0, 'knee', 1, 'LRLK', ['FULL GALLOP', 'උපරිම වේගය'], ['OFF THE SADDLE', 'අසු පිටින්']],
  sinha: ['shoulder', 0, 'splash', 0, 'RLLK', ['PERAHERA TURN', 'පෙරහැරේ වටය'], ['THE LION SITS', 'සිංහයා ඉඳගන්නවා']],
  grahana: ['breaker', 0, 'axe', 2, 'LKRL', ['HALF MOON', 'අඩ සඳ'], ['SHADOW FALLS', 'හෙවණැල්ල වැටෙනවා']],
  malli: ['shoulder', 2, 'butt', 1, 'LRLK', ['TWICE FOR THE KING', 'රජු වෙනුවෙන් දෙපාරක්'], ['TUSK STOPPER', 'දළ නවත්වන්නා']],
  kavi: ['hip', 1, 'super', 0, 'LLKR', ['FLYING HIP', 'පියාඹන ඉණ'], ['STRAIGHT TO THE GATE', 'දොරටුවටම']],
  neon: ['suplex', 0, 'elbow', 0, 'KRLL', ['HUNTER ROLL', 'දඩයක්කාර රෝල'], ['FROM THE BRANCH', 'අත්තෙන් පහළට']],
  angam: ['lock', 1, 'volley', 2, 'LRLK', ['GATAPUTTU', 'ගැටපුට්ටු'], ['PORA HARAMBA', 'පොර හරඹ']],
  mohini: ['swing', 0, 'feet', 2, 'LRKL', ['WHITE SARI', 'සුදු සාරිය'], ['SHE IS BEHIND YOU', 'පිටිපස්සේ ඉන්නේ']],
  kalu: ['cutter', 1, 'blade', 1, 'LKLR', ['BAD DREAM', 'නපුරු හීනය'], ['HIDDEN BLADE', 'හැංගුණ තලය']],
  thera: ['pile', 1, 'super', 2, 'RLRK', ['THE PILLAR', 'කුළුණ'], ['ROBE AND FIST', 'සිවුරු හැර පහර']],
  sona: ['press', 0, 'splash', 1, 'LRKL', ['TREE LIFTER', 'ගස් උදුරන්නා'], ['THE TREE FALLS', 'ගහ වැටෙනවා']],
  khanja: ['breaker', 1, 'blade', 0, 'KLRL', ['OVER THE GOOD KNEE', 'හොඳ දණහිස උඩ'], ['WRIST BLADE', 'අත්ල යට තලය']],
  labhiya: ['bomb', 0, 'splash', 2, 'LLRK', ['WHIRLPOOL', 'දිය සුළිය'], ['TANK WAVE', 'වැවේ රැල්ල']],
  kinduri: ['swing', 1, 'axe', 1, 'KLRK', ['MOON SWING', 'සඳ ඔන්චිල්ලාව'], ['HEEL OF THE MOON', 'සඳෙන් පාරක්']],
  gopalu: ['buster', 1, 'butt', 2, 'LRKL', ['HERD RUSH', 'රංචුව එනවා'], ['HORNS', 'අං දෙක']],
  sura: ['bomb', 2, 'elbow', 1, 'RLRL', ['ONE. AGAIN.', 'එකයි. ආයෙත්.'], ['LAZY ELBOW', 'කම්මැලි වැලමිට']],
  basic: ['breaker', 2, 'spin', 0, 'LRLK', ['CLASSIC. TWICE.', 'බේසික් දෙපාරක්'], ['SMOKE RING', 'දුම් රවුම']],
  shape: ['hip', 2, 'feet', 0, 'LLKK', ['BUS TURN', 'බස් එකේ වංගුව'], ['FRONT SEAT', 'ඉස්සරහ සීට් එක']],
  thadi: ['press', 2, 'stomp', 2, 'RLRL', ['DOUBLE PARCEL', 'පාර්සල් දෙකක්'], ['FULL WEIGHT', 'මුළු බරම']],
  sedas: ['shoulder', -1, 'knee', 0, 'LRLK', ['DROP OFF POINT', 'බහින තැන'], ['SHORT CUT', 'කෙටි පාර']],
  kukka: ['buster', 2, 'volley', 1, 'LRKL', ['CTRL C, CTRL V', 'කොපි පේස්ට්'], ['FAST CUTS', 'වේගෙන් කට්']],
  dinel: ['choke', 0, 'super', -1, 'LRLK', ['BASS DROP', 'බේස් ඩ්‍රොප්'], ['ONE TWO THREE', 'එක දෙක තුන']],
  gindari: ['lock', 2, 'blade', 2, 'LKRL', ['NAILS IN', 'නිය ගැහුවා'], ['LONG NAILS', 'දිග නියපොතු']],
  party: ['swing', 2, 'spin', -1, 'KRKL', ['DANCE FLOOR', 'ඩාන්ස් ෆ්ලෝර්'], ['LAST ORDERS', 'අන්තිම වටය']],
  andare: ['suplex', 2, 'stomp', -1, 'LLRK', ['I ONLY SLIPPED', 'මම ලිස්සුවා විතරයි'], ['FROM THE KING\'S TREE', 'රජතුමාගේ ගහෙන්']],
};
// when the blows of a scene land; the last one is the finish
export const L1 = 5.0, L2 = 6.0, SLAM = 3.15, FALL = 4.15, PUNCH = [.62, .98, 1.34, 1.86];
export const hits1 = id => { const m = SIG[id][1]; return m === 2 ? [.55, 2.05, SLAM + .35] : [.55, SLAM]; };
export const hits2 = id => { const f = SIG[id][2]; return [...PUNCH, ...(f === 'volley' ? [3.35, 3.5, 3.65, 3.8, 3.95] : SIG[id][3] === 1 ? [2.55] : []), FALL]; };
// what each of them can do out of a jump with the heavy button, and with the grab button
const AIRS = ['super', 'knee', 'feet', 'axe', 'spin', 'butt', 'elbow'];
export const AIR2 = Object.fromEntries(Object.keys(SIG).map((id, i) => { const f = SIG[id][2]; return [id, AIRS.includes(f) ? f : AIRS[i % 7]]; }));
