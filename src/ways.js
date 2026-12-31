// What happens between the fights of a chapter: twice on every road somebody or something stops you, and you pick one of two answers.
// e: c credits, boon (rage, pow, ward) for the first round, hp share of your health at the start, rage 1 = the enemy starts angry
const W = [
  [['An old woman is carrying a pot that is too heavy for her.', 'ආච්චි කෙනෙක් බර කළයක් උස්සගෙන යනවා. එයාට අමාරුයි.'],
    [['Carry it for her', 'කළේ අරන් යනවා'], ['Your arms are tired, but she paid you.', 'අත් රිදෙනවා. ඒත් ආච්චි සල්ලි දුන්නා.'], { c: 25, hp: .85 }], [['Walk on', 'නවතින්නේ නෑ'], ['You are rested. She is still talking about you.', 'මහන්සියක් නෑ. ආච්චි තාම ඔයා ගැන කියවනවා.'], { boon: 'rage' }]],
  [['Two paths. One is short and full of thorns. One is long and quiet.', 'පාරවල් දෙකයි. එකක් කෙටියි, කටු පිරිලා. අනික දිගයි.'],
    [['The thorns', 'කටු පාර'], ['Scratched, but you found a purse in the bush.', 'සීරුණා. ඒත් පඳුරේ සල්ලි මල්ලක් තිබුණා.'], { c: 30, hp: .8 }], [['The long way', 'දිග පාර'], ['You walked slowly and planned every blow.', 'හෙමින් ඇවිද්දා. ගහන විදිහ කල්පනා කළා.'], { boon: 'pow' }]],
  [['A tea shop, with one last bun on the plate.', 'තේ කඩයක්. පිඟානේ ඉතුරු එක බනිස් එකයි.'],
    [['Eat the bun', 'බනිස් එක කනවා'], ['It was Thadi Bro\'s bun. Word travels fast.', 'ඒක තඩි බ්‍රෝගේ බනිස් එක. ආරංචිය ගියා.'], { boon: 'ward', rage: 1 }], [['Leave it and wash the plates', 'ඒක තියලා පිඟන් හෝදනවා'], ['The owner paid you for the work.', 'කඩේ මුදලාලි පඩි දුන්නා.'], { c: 20 }]],
  [['A drum teacher asks you to keep the beat with him.', 'බෙර ගුරුන්නාන්සේ කෙනෙක් එක්ක තාලෙ අල්ලන්න කියනවා.'],
    [['Play', 'ගහනවා'], ['The beat stayed in your hands.', 'තාලෙ අත්වල නැවතුණා.'], { boon: 'rage' }], [['Ask for a bet', 'ඔට්ටුවක් අල්ලනවා'], ['You won. He threw a drumstick at your head.', 'දින්නා. එයා බෙර කෝටුව ඔළුවට ගැහුවා.'], { c: 30, hp: .85 }]],
  [['A monkey takes your bag and climbs a tree.', 'වඳුරෙක් බෑග් එක උදුරගෙන ගහට නැග්ගා.'],
    [['Climb after it', 'පස්සෙන් නගිනවා'], ['You got the bag. He had other bags up there too.', 'බෑග් එක ගත්තා. උඩ තව බෑග් තිබුණා.'], { c: 25, hp: .85 }], [['Offer a banana', 'කෙසෙල් ගෙඩියක් දෙනවා'], ['He gave the bag back and patted your head.', 'බෑග් එක දීලා ඔළුව අත ගෑවා.'], { boon: 'ward' }]],
  [['A fisherman says the next man on the road is asleep.', 'ඊළඟට ඉන්න එකා නිදි කියලා මාළුකාරයෙක් කියනවා.'],
    [['Wake him loudly', 'කෑ ගහලා නැගිට්ටවනවා'], ['He is awake, he is angry, and people paid to watch.', 'නැගිට්ටා, තරහත් ගියා. බලන්න ආපු අය සල්ලි දුන්නා.'], { c: 35, rage: 1 }], [['Wait quietly', 'සද්ද නැතුව ඉන්නවා'], ['You slept a little as well.', 'ඔයත් පොඩ්ඩක් නිදාගත්තා.'], { boon: 'pow' }]],
];
export const WAYS = W.map(([q, a, b]) => ({ q, o: [a, b].map(([n, r, e]) => ({ n, r, e })) }));
// fights 2 and 4 of a chapter begin with one; the same place always asks the same thing
export const wayAt = (i, j) => j === 1 || j === 3 ? WAYS[(i * 2 + (j >> 1)) % WAYS.length] : null;
// what a choice does to the rules of the fight
export const wayRules = (o, e = {}) => ({ ...o, ...(e.hp ? { hp0: Math.min(o.hp0 || 1, e.hp) } : {}), ...(e.rage ? { rage0: 1 } : {}) });
