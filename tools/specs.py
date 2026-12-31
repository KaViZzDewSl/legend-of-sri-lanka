# One entry per fighter. t = shape targets (l- targets apply to both sides).
ANG = {'expression/units/caucasian/eyebrows-left-down': .55, 'expression/units/caucasian/eyebrows-left-inner-up': 0, 'expression/units/caucasian/mouth-compression': .2}
def A(**k): return {**ANG, **{a.replace('__', '/').replace('_', '-'): v for a, v in k.items()}}
SA = dict(caucasian=.6, african=.28, asian=.12)
SPECS = {
 'ravana': dict(muscle=.92, weight=.55, height=.68, race=SA, skin='mM', hair='sonntag78_junglebook_hair', brow='eyebrow012', clothes=['male_casualsuit04:bottom'], skirt=1, t=A(head__head_rectangular=.5, chin__chin_jaw_drop_incr=.2, nose__nose_hump_incr=.5, chin__chin_width_incr=.4)),
 'mahasona': dict(muscle=1, weight=.72, height=.66, race=dict(african=.7, caucasian=.3), skin='mA', brow='eyebrow012', hair='cortu_shaggy_green_hair', t=A(head__head_square=.7, chin__chin_prognathism_incr=.7, cheek__l_cheek_bones_incr=.6, armslegs__l_hand_scale_incr=.5)),
 'surya': dict(muscle=.86, weight=.42, height=.66, race=SA, skin='mC', hair='rehmanpolanski_hair_bun_brown', brow='eyebrow010', skirt=1, t=A(head__head_oval=.5, nose__nose_hump_incr=.3)),
 'vidula': dict(muscle=.86, weight=.46, height=.66, race=SA, skin='mC', hair='short04', brow='eyebrow010', clothes=['male_casualsuit04:bottom', 'shoes03'], t=A(head__head_rectangular=.4)),
 'gini': dict(sex='female', muscle=.7, weight=.4, height=.55, race=SA, skin='fI', hair='long01', brow='eyebrow009', skirt=1, lash='eyelashes04', clothes=['female_sportsuit01'], t=A(head__head_oval=.6)),
 'naga': dict(sex='female', muscle=.66, weight=.42, height=.62, race=SA, skin='fI', hair='culturalibre_hair_01', brow='eyebrow008', lash='eyelashes04', clothes=['female_sportsuit01'], t=A(cheek__l_cheek_bones_incr=.6, head__head_oval=.5)),
 'gurulu': dict(muscle=.88, weight=.45, height=.62, race=SA, skin='mM', hair='cortu_shaggy_green_hair', brow='eyebrow012', t=A(nose__nose_hump_incr=.9)),
 'yanthra': dict(muscle=.95, weight=.6, height=.75, race=SA, skin='mC', t=A(head__head_square=.6)),
 'ulama': dict(muscle=.68, weight=.28, height=.62, race=SA, skin='mM', hair='o4saken_long01', brow='eyebrow012', clothes=['male_casualsuit04:bottom'], t=A(cheek__l_cheek_volume_decr=.6)),
 'vega': dict(muscle=.8, weight=.36, height=.64, race=SA, skin='mM', hair='short03', brow='eyebrow010', skirt=1, t=A(head__head_rectangular=.3, cheek__l_cheek_volume_decr=.3)),
 'sinha': dict(muscle=.97, weight=.62, height=.72, race=SA, skin='mM', hair='culturalibre_hair_02', brow='eyebrow012', t=A(head__head_square=.6, neck__neck_scale_horiz_incr=.5)),
 'grahana': dict(sex='female', muscle=.62, weight=.4, height=.64, race=SA, skin='fI', hair='long01', brow='eyebrow009', skirt=1, lash='eyelashes04', clothes=['female_sportsuit01'], t=A(head__head_oval=.6)),
 'malli': dict(muscle=1, weight=.6, height=.76, race=SA, skin='mM', hair='rehmanpolanski_hair_bun_brown', brow='eyebrow012', skirt=1, t=A(head__head_square=.5, chin__chin_width_incr=.5, neck__neck_scale_horiz_incr=.4)),
 'kavi': dict(muscle=.84, weight=.4, height=.6, race=SA, skin='mC', hair='short04', brow='eyebrow010', skirt=1, t=A(head__head_rectangular=.5, cheek__l_cheek_bones_incr=.4)),
}
SPECS['ref'] = dict(muscle=.72, weight=.55, height=.58, race=SA, skin='mM', hair='short02', old=.45, brow='eyebrow012', clothes=['male_casualsuit06:top'], skirt=1, sarong=1, t={'head/head-square': .3})
SPECS['hima'] = {**SPECS['vidula'], 'hair': 'short04'}; SPECS['tharu'] = {**SPECS['vidula'], 'skin': 'mA'}
SPECS['neon'] = dict(muscle=.8, weight=.32, height=.56, race=dict(african=.45, caucasian=.45, asian=.1), skin='mA', hair='cortu_shaggy_green_hair', brow='eyebrow012', skirt=1, t=A(cheek__l_cheek_volume_decr=.4, head__head_oval=.3))
SPECS['angam'] = dict(muscle=.97, weight=.66, height=.34, race=SA, skin='mM', hair='rehmanpolanski_hair_bun_brown', brow='eyebrow012', skirt=1, t=A(head__head_square=.6, neck__neck_scale_horiz_incr=.6))
SPECS['mohini'] = dict(sex='female', muscle=.5, weight=.34, height=.62, race=SA, skin='fI', hair='long01', brow='eyebrow009', lash='eyelashes04', clothes=['female_sportsuit01'], skirt=1, sarong=1, t={'expression/units/caucasian/eyebrows-left-inner-up': .5, 'head/head-oval': .7, 'eyes/l-eye-scale-incr': .35, 'chin/chin-width-decr': .4, 'nose/nose-scale-horiz-decr': .4})
SPECS['kalu'] = dict(muscle=.84, weight=.38, height=.68, race=SA, skin='mM', hair='o4saken_long01', brow='eyebrow010', skirt=1, t=A(head__head_oval=.4, cheek__l_cheek_bones_incr=.6, chin__chin_width_decr=.2))
SPECS['thera'] = dict(muscle=1, weight=.78, height=.72, race=SA, skin='mM', hair='short02', brow='eyebrow012', skirt=1, t=A(head__head_round=.5, neck__neck_scale_horiz_incr=.6, chin__chin_width_incr=.5))
SPECS['sona'] = dict(muscle=1, weight=.68, height=.82, race=dict(african=.45, caucasian=.45, asian=.1), skin='mM', hair='culturalibre_hair_02', brow='eyebrow012', skirt=1, t=A(head__head_square=.7, neck__neck_scale_horiz_incr=.6, nose__nose_scale_horiz_incr=.4))
SPECS['khanja'] = dict(muscle=.86, weight=.36, height=.6, race=SA, skin='mM', hair='short04', brow='eyebrow012', skirt=1, t=A(head__head_rectangular=.5, cheek__l_cheek_volume_decr=.5))
SPECS['labhiya'] = dict(muscle=.94, weight=.52, height=.68, race=SA, skin='mM', hair='short03', brow='eyebrow010', skirt=1, t=A(head__head_square=.3, chin__chin_width_incr=.3))
SPECS['kinduri'] = dict(sex='female', muscle=.62, weight=.36, height=.58, race=SA, skin='fI', hair='culturalibre_hair_01', brow='eyebrow008', lash='eyelashes04', clothes=['female_sportsuit01'], t={'head/head-oval': .6, 'cheek/l-cheek-bones-incr': .4, 'eyes/l-eye-scale-incr': .3, 'chin/chin-width-decr': .4, 'nose/nose-scale-horiz-decr': .4})
SPECS['gopalu'] = dict(muscle=.9, weight=.34, height=.70, race=dict(african=.45, caucasian=.45, asian=.1), skin='mM', hair='cortu_shaggy_green_hair', brow='eyebrow012', t=A(head__head_rectangular=.4, cheek__l_cheek_bones_incr=.8, cheek__l_cheek_volume_decr=.5, chin__chin_width_decr=.2))
SPECS['sura'] = dict(muscle=.98, weight=.74, height=.66, race=SA, skin='mC', hair='cortu_short_messy_hair', brow='eyebrow012', skirt=1, t=A(head__head_square=.6, neck__neck_scale_horiz_incr=.6, chin__chin_width_incr=.4, armslegs__l_hand_scale_incr=.3))
def c(sex, n, **k): return dict(sex=sex, muscle=.5, race=SA, clothes=n, **k)
_m = dict(skirt=1, sarong=1)
CROWD = {  # villagers: bare chest or shoulder cloth, long wrapped cloth, hair in a knot
 'c0': c('male', [], skin='mC', hair='rehmanpolanski_hair_bun_brown', weight=.45, **_m), 'c1': c('male', [], skin='mA', hair='short02', weight=.6, **_m),
 'c2': c('male', [], skin='mM', hair='rehmanpolanski_hair_bun_brown', weight=.55, old=.45, **_m), 'c3': c('male', [], skin='mC', hair='o4saken_long01', weight=.4, **_m),
 'c4': c('female', ['female_sportsuit01'], skin='fI', hair='long01', weight=.45, **_m), 'c5': c('female', ['female_sportsuit01'], skin='fI', hair='braid01', weight=.55, **_m),
 'c6': c('female', ['female_sportsuit01'], skin='fA', hair='bob01', weight=.5, **_m), 'c7': c('male', [], skin='mM', hair='culturalibre_hair_02', weight=.68, **_m),
}

# The three who turned up for the food. Drawn from the author's own cartoon of them; the faces are nobody's.
_j = {'expression/units/caucasian/mouth-corner-puller': .7, 'expression/units/caucasian/eyebrows-left-up': .5}
SPECS['basic'] = dict(muscle=.16, weight=.16, height=.42, old=.42, race=SA, skin='mM', brow='eyebrow010', clothes=['male_casualsuit04:shorts'], t={**_j, 'head/head-oval': .7, 'head/head-scale-vert-incr': .5, 'head/head-scale-horiz-incr': .2, 'nose/nose-scale-horiz-incr': .5, 'nose/nose-hump-incr': .4, 'cheek/l-cheek-volume-decr': .7, 'ears/l-ear-scale-incr': .5, 'ears/l-ear-wing-incr': .7, 'eyes/l-eye-scale-incr': .4})
SPECS['shape'] = dict(muscle=.22, weight=.12, height=.60, race=SA, skin='mC', hair='cortu_short_messy_hair', brow='eyebrow012', clothes=['male_casualsuit04', 'shoes01'], t={**_j, 'expression/units/caucasian/eyebrows-left-inner-up': .7, 'head/head-invertedtriangular': .5, 'chin/chin-width-decr': .5, 'cheek/l-cheek-bones-incr': .5, 'cheek/l-cheek-volume-decr': .5, 'ears/l-ear-scale-incr': .7, 'ears/l-ear-wing-incr': .8, 'neck/neck-scale-horiz-decr': .4, 'eyes/l-eye-scale-incr': .3})
SPECS['thadi'] = dict(muscle=.36, weight=1, height=.76, belly=2.5, hunch=.72, race=dict(african=.5, caucasian=.4, asian=.1), skin='mM', brow='eyebrow012', skirt=1, sarong=1, t={**_j, 'head/head-round': .8, 'head/head-fat-incr': .8, 'neck/neck-scale-horiz-incr': .5, 'armslegs/l-upperarm-fat-incr': .8, 'armslegs/l-lowerarm-fat-incr': .5, 'torso/torso-scale-depth-incr': .3, 'torso/torso-muscle-pectoral-incr': .4})

# the friends who come with Uddika Putha
_g = dict(sex='female', muscle=.5, race=SA)
SPECS['g1'] = dict(**_g, weight=.46, height=.50, skin='fI', hair='long01', brow='eyebrow009', lash='eyelashes04', clothes=['female_casualsuit01', 'shoes05'], t={**_j})
SPECS['g2'] = dict(**_g, weight=.58, height=.42, skin='fA', hair='bob01', brow='eyebrow008', lash='eyelashes04', clothes=['female_elegantsuit01', 'shoes02'], t={**_j, 'head/head-round': .6})
SPECS['g3'] = dict(**_g, weight=.40, height=.58, skin='fI', hair='braid01', brow='eyebrow010', lash='eyelashes04', clothes=['female_casualsuit01', 'shoes01'], t={**_j, 'head/head-oval': .6})

# five for the videos (v6). Names chosen by the author; every face and body here is invented, none is taken from a photograph
SPECS['sedas'] = dict(muscle=.26, weight=.22, height=.56, race=SA, skin='mC', hair='cortu_short_messy_hair', brow='eyebrow012', clothes=['male_casualsuit01', 'shoes01'], t={'expression/units/caucasian/mouth-corner-puller': .6, 'head/head-oval': .6, 'chin/chin-width-decr': .3, 'eyes/l-eye-scale-incr': .4, 'nose/nose-scale-horiz-incr': .2})
SPECS['kukka'] = dict(muscle=.24, weight=.36, height=.50, race=SA, skin='mC', hair='short02', brow='eyebrow001', clothes=['male_casualsuit06', 'shoes04'], t={'head/head-square': .4, 'cheek/l-cheek-volume-incr': .4, 'chin/chin-width-incr': .3, 'expression/units/caucasian/mouth-corner-puller': .35, 'nose/nose-scale-horiz-incr': .4})
SPECS['dinel'] = dict(muscle=.44, weight=.08, height=.60, race=SA, skin='mC', hair='cortu_shaggy_green_hair', brow='eyebrow010', clothes=['male_casualsuit04:shorts'], t={'head/head-oval': .5, 'chin/chin-width-decr': .2, 'cheek/l-cheek-volume-decr': .5, 'expression/units/caucasian/mouth-corner-puller': .5, 'eyes/l-eye-scale-incr': .6, 'expression/units/caucasian/eyebrows-left-up': .6})
SPECS['gindari'] = dict(sex='female', muscle=.46, weight=.34, height=.60, race=SA, skin='fI', hair='long01', brow='eyebrow008', lash='eyelashes04', skirt=1, sarong=1, clothes=['female_sportsuit01'], t={'head/head-oval': .7, 'eyes/l-eye-scale-incr': .5, 'expression/units/caucasian/mouth-corner-puller': .5, 'nose/nose-scale-horiz-decr': .4, 'cheek/l-cheek-bones-incr': .4, 'chin/chin-width-decr': .5})
SPECS['party'] = dict(muscle=.22, weight=.24, height=.64, race=SA, skin='mM', hair='short02', brow='eyebrow001', clothes=['male_elegantsuit01', 'shoes02'], t={'expression/units/caucasian/mouth-corner-puller': .9, 'head/head-invertedtriangular': .4, 'cheek/l-cheek-bones-incr': .5, 'chin/chin-width-decr': .2})

# Andare, the king's joker from the old village stories: an old man, thin, a little bent, always about to say something untrue
SPECS['andare'] = dict(muscle=.20, weight=.26, height=.44, old=.85, hunch=.30, race=SA, skin='mM', hair='rehmanpolanski_hair_bun_brown', brow='eyebrow010', skirt=1, sarong=1, t={'expression/units/caucasian/mouth-corner-puller': 1, 'expression/units/caucasian/eyebrows-left-up': .8, 'head/head-oval': .6, 'nose/nose-hump-incr': .5, 'nose/nose-scale-horiz-incr': .4, 'cheek/l-cheek-bones-incr': .5, 'ears/l-ear-scale-incr': .6, 'eyes/l-eye-scale-incr': .4})

# Round 2: a face of its own for everybody, invented one by one. Short names on the left, MakeHuman (CC0) shape targets on the right
_F = dict(jaw='chin/chin-width', chin='chin/chin-height', prog='chin/chin-prognathism', cleft='chin/chin-cleft', chinp='chin/chin-prominent', cb='cheek/l-cheek-bones', cv='cheek/l-cheek-volume', ci='cheek/l-cheek-inner',
 eye='eyes/l-eye-scale', bag='eyes/l-eye-bag', nw='nose/nose-scale-horiz', nl='nose/nose-scale-vert', nd='nose/nose-scale-depth', hump='nose/nose-hump', wing='nose/nose-nostrils-width', flare='nose/nose-flaring', tip='nose/nose-point-width', nv='nose/nose-volume', bridge='nose/nose-width1',
 mw='mouth/mouth-scale-horiz', ul='mouth/mouth-upperlip-volume', ll='mouth/mouth-lowerlip-volume', bow='mouth/mouth-cupidsbow', temple='forehead/forehead-temple', brow='forehead/forehead-nubian', fh='forehead/forehead-scale-vert', hw='head/head-scale-horiz', hd='head/head-scale-depth', fat='head/head-fat', age='head/head-age', ear='ears/l-ear-scale', neck='neck/neck-scale-horiz')
_S = dict(oval='head/head-oval', square='head/head-square', rect='head/head-rectangular', round='head/head-round', heart='head/head-invertedtriangular', diamond='head/head-diamond', tri='head/head-triangular', slant='eyes/l-eye-corner2-up', droop='eyes/l-eye-corner2-down', tipup='nose/nose-point-up', tipdn='nose/nose-point-down', lines='mouth/mouth-laugh-lines-in', broad='expression/units/caucasian/eyebrows-left-down', lift='expression/units/caucasian/eyebrows-left-up')
def face(**k): return {(_S[a] if a in _S else _F[a] + ('-incr' if v > 0 else '-decr')): abs(v) for a, v in k.items()}
_W = dict(jaw=-.55, chin=-.25, prog=-.15, cb=.25, eye=.45, nw=-.45, hump=-.35, wing=-.35, tip=-.35, nd=-.2, bridge=-.25, ul=.35, ll=.35, bow=.3, brow=-.5, neck=-.35, temple=.15)
def lady(**k): return face(**{**_W, **k})
FACES = {
 'gini': lady(heart=.35, oval=.3, slant=.35, cb=.4, broad=.22, ul=.45, lift=.1), 'naga': lady(diamond=.35, oval=.3, slant=.5, cb=.6, nl=.15, broad=.25), 'grahana': lady(oval=.6, nl=.2, chin=.05, slant=.25, cv=-.3, broad=.15),
 'mohini': lady(oval=.7, eye=.65, droop=.25, cv=-.25, ul=.25, lift=.15), 'kinduri': lady(heart=.5, round=.2, eye=.7, tipup=.35, nl=-.25, ul=.4), 'gindari': lady(oval=.5, slant=.3, eye=.55, ul=.55, ll=.5, wing=-.1, lines=.1),
 'ravana': face(rect=.5, jaw=.35, cb=.45, hump=.55, nl=.2, tipdn=.3, temple=-.2, broad=.45, ll=.15, age=.25), 'surya': face(oval=.45, cb=.35, jaw=.1, hump=.25, nl=.15, nw=-.15, eye=.2, broad=.25, ul=.1),
 'vidula': face(rect=.3, heart=.2, cb=.45, jaw=.05, nw=-.3, nl=.1, eye=.15, broad=.3, chinp=.25), 'hima': face(diamond=.4, cb=.6, cv=-.4, nw=-.35, nl=.3, jaw=-.1, eye=.1, broad=.25, ul=-.2), 'tharu': face(square=.3, cb=.35, wing=.4, nw=.35, ul=.5, ll=.45, jaw=.25, broad=.3, brow=.3),
 'vega': face(heart=.3, oval=.2, cb=.4, cv=-.25, nw=.15, eye=.3, tipup=.2, jaw=-.1, broad=.15, ul=.25), 'malli': face(square=.45, jaw=.5, cleft=.4, neck=.35, nw=.2, hump=.2, cb=.2, broad=.35, bag=.15), 'kavi': face(rect=.45, cb=.3, cv=-.35, nl=.3, nw=-.1, tipdn=.25, chin=.2, broad=.3, eye=-.1),
 'angam': face(round=.35, square=.3, neck=.6, cv=.35, nw=.45, wing=.4, nl=-.2, jaw=.35, broad=.3, chin=-.2), 'kalu': face(diamond=.35, cb=.55, cv=-.35, nl=.2, nw=-.1, slant=.3, jaw=-.15, broad=.2, ul=.2), 'thera': face(round=.45, neck=.6, fat=.3, jaw=.4, nw=.5, wing=.35, ll=.35, broad=.25, bag=.3, age=.3),
 'sona': face(square=.6, neck=.6, jaw=.55, nw=.55, flare=.45, prog=.2, brow=.4, cb=.35, broad=.5, ll=.35, age=.2), 'khanja': face(rect=.4, cv=-.55, cb=.5, hump=.65, nl=.25, tipdn=.4, chin=.25, broad=.45, eye=-.1, age=.35), 'labhiya': face(oval=.3, square=.2, jaw=.2, nw=.3, wing=.2, eye=.3, ul=.35, ll=.35, lift=.15, cb=.15),
 'sura': face(square=.4, neck=.5, jaw=.35, cb=.4, nw=.1, nl=.05, chinp=.3, broad=.4, cv=-.2, eye=.05), 'neon': face(oval=.35, cv=-.35, nw=.6, wing=.55, ul=.6, ll=.5, brow=.35, cb=.3, broad=.2), 'ref': face(square=.2, age=.45, bag=.4, lines=.4, nw=.3, hump=.3, cv=-.2, ear=.3),
 'basic': face(cv=-.4, bag=.35, lines=.35, chin=-.2, ear=.3), 'shape': face(cb=.3, ul=.4, ll=.35, nw=.35, chin=.1, tipup=.15), 'thadi': face(nw=.5, wing=.45, ll=.35, eye=-.1, broad=.15),
 'sedas': face(nl=.1, nw=.15, ul=.25, ll=.25, chin=.1, lift=.15, cb=.1), 'kukka': face(round=.35, cv=.25, nw=.25, nl=-.15, ll=.3, jaw=.1, chin=-.15), 'dinel': face(cb=.35, nl=.15, nw=.05, ul=.3, ll=.3, chin=.15, lift=.15, slant=.15), 'party': face(nl=.25, hump=.3, cb=.2, chin=.2, mw=.25, ear=.2), 'andare': face(age=.5, bag=.5, lines=.5, cv=-.5, hump=.3, ll=-.2, tipdn=.35),
}
for _i, _t in FACES.items():
    s = SPECS[_i]; t0 = s.get('t', {}); s = SPECS[_i] = {**s, 't': {**{k: v for k, v in t0.items() if k.split('/')[0] not in ('nose', 'chin', 'cheek', 'eyes', 'head') and 'eyebrows-left-down' not in k}, **({k: v * .5 for k, v in t0.items() if k.startswith('head/') and _i in ('basic', 'shape', 'thadi', 'sedas', 'kukka', 'dinel', 'party', 'andare')}), **_t}}
