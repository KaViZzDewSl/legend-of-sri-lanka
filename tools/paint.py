# Paints fighter cards and places in the style of the cards we already have, with Gemini (GEMINI_API_KEY in the environment; never printed).
#   python tools/paint.py kavi angam ...     -> raw/cards/<id>.png  (look at them first)
#   python tools/paint.py --use kavi ...     -> dist/art/f-<id>.webp / st-<id>.webp
import base64, io, json, os, sys, urllib.request, concurrent.futures as cf
from PIL import Image
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
MODEL = 'gemini-nano-banana-3'
W = {
 'andare': 'ANDARE, an old court jester and trickster. White cloth turban, short white beard, thin wiry bare chest, red sash over one shoulder, long white cloth. A sly laughing grin, one finger raised as if telling a lie. Setting: a sandy royal courtyard at golden hour.',
 'angam': 'GOTHAIMBARA, ancient Sinhalese master of angampora martial art. Hair in a topknot, red headband, short beard, bare muscular chest with a dark bead necklace, white wrist wraps, white short cloth with red border. Low open-palm guard. Setting: temple hall lit by many oil lamps, orange light.',
 'basic': 'BASIC PUTHA, a comic village troublemaker, about 45. Bald on top with frizzy black hair at the sides, open floral shirt in white, orange and green, blue printed shorts. Sneaky half smile, fists up, thick smoke swirling around him. Setting: behind a small roadside tea shop at dusk.',
 'dinel': 'DINEL, a very loud street comedian fighter, about 30. Long dark dreadlocks, open yellow floral shirt with red and green flowers, teal shorts. Mouth wide open shouting, arms spread, visible sound waves of dust. Setting: a narrow Sri Lankan street in bright sun.',
 'gindari': 'GINDARI, a haunted woman of folk tales. Long straight black hair, dark red short blouse, long blood-red skirt whose hem turns to embers and smoke, thin gold necklace. Calm frightening stare, small flames over her open palm. Setting: an abandoned colonial house at night with red glow.',
 'hima': 'VIDULA in frost form, young warrior of ice. Upright spiky pale ice-blue hair, frosted silver and turquoise plate armour, torn cape, long spear with a white blade, frost breath and ice crystals. Setting: a frozen misty mountain lake.',
 'kavi': 'SURANIMALA, ancient Sinhalese running swordsman. Short black hair with dark headband, clean-shaven, bronze shoulder guard, bare chest, white cloth with blue border, long straight sword held ready. Setting: a dusty war road at dawn with banners.',
 'khanja': 'KHANJADEVA, ancient Sinhalese warrior with a lame leg who jumps very high. Topknot, short black beard, leather shoulder guard with chest strap, orange-red cloth, one leg wrapped in ochre leather. Low coiled stance ready to spring. Setting: rocky hillside, sunset.',
 'kukka': 'KUKKA, a calm modern video editor fighter, about 27. Short neat black hair, light stubble, headphones round his neck, plain grey t-shirt, dark jeans. Arms crossed, confident look, glowing blue film frames floating round him. Setting: a dark editing room with soft blue screens without readable text.',
 'labhiya': 'LABHIYAVASABHA, ancient Sinhalese giant who built a reservoir with his own hands. Broad heavy muscular man, dark headband with white edge, short beard, gold collar, teal blue cloth with cream border, big stone block held on one shoulder. Setting: the bank of a great ancient water tank at sunrise.',
 'neon': 'BHARANA, forest hunter who outruns deer. Very dark skin, long hair with a headdress of green leaves, bead necklace, spotted deer hide over one shoulder, green cloth, strap across chest, half crouched and alert. Face clearly lit and visible. Setting: green jungle with light shafts and a running deer far behind.',
 'party': 'PARTY PEOPLE, a cool dancer fighter, about 28. Short black hair, black sunglasses, all-white loose shirt and trousers, thin silver chain. Dancing pose with one hand up. Setting: an underground party with pink and violet light beams and smoke.',
 'sedas': 'SEDAS, a cheerful delivery rider and vlogger, about 24. Short twisted black hair, yellow and black riding jacket with one white stripe, holding a phone out filming himself, other fist ready. Setting: city street at dusk with orange lights and his small motorbike behind.',
 'shape': 'UDDIKA PUTHA, a smooth-talking young man, about 26. Messy short black hair, thin moustache, tight shirt with a loud orange, blue and pink diamond pattern, dark jeans. Smirking, hand to ear like a phone. Setting: an old bus stand at golden hour with a red bus.',
 'thadi': 'THADI BRO, a huge heavy cheerful man, about 35. Very large belly and thick arms, shaved head, full black beard, black sleeveless shirt with a white stripe, blue checked sarong. Eating from one hand, the other a giant fist. Setting: a night kottu food stall with sparks and steam.',
 'tharu': 'VIDULA in star form, young warrior of the night sky. Upright spiky violet hair, very dark skin, black and purple plate armour covered in small star lights joined by thin lines like constellations, dark cape, long spear. Setting: night sky with a galaxy.',
 'vega': 'VELUSUMANA, ancient Sinhalese rider and spearman, the fastest. Short black hair, dark headband, clean face, gold collar, leather arm guards, teal cloth with gold border, long spear. Leaning forward with speed. Setting: open plain with a galloping dark horse behind him and dust.',
}
P = {
 'ella': 'the Nine Arch Bridge near Ella, Sri Lanka: a tall curved stone railway bridge of nine arches in lush tea hills, a blue train crossing it, morning mist, warm sun.',
 'port': 'Colombo by night from the harbour side: the lotus-shaped tower glowing pink and green, tall lit buildings, wet stone quay with old iron bollards in front, purple and orange clouds.',
}
STYLE = 'Copy the painting style of the FIRST image exactly: rich digital fantasy painting, visible fine brushwork, warm rim light, realistic anatomy, game character card. '
NO = ' No text, no letters, no logo, no frame, no border, no user interface, no watermark.'
def png(p, bg=None):
    a = Image.open(p)
    if bg: b = Image.new('RGBA', a.size, bg); b.alpha_composite(a.convert('RGBA')); a = b
    f = io.BytesIO(); a.convert('RGB').save(f, 'PNG'); return {'inline_data': {'mime_type': 'image/png', 'data': base64.b64encode(f.getvalue()).decode()}}
def one(i):
    if i in P: parts = [png('dist/art/st-sigiriya.webp'), {'text': STYLE + 'Paint a landscape: ' + P[i] + ' Wide view with depth, nobody in it.' + NO}]; ar = '16:9'
    else: parts = [png('dist/art/f-sura.webp'), png(f'dist/portraits/vs-{i}.webp', (120, 125, 135, 255)), {'text': STYLE + 'The SECOND image is a rough 3D model that only shows clothes, colours and build. Paint this character: ' + W[i] + ' One person, a Sri Lankan with an invented face that is not like any real or famous person. From mid-thigh up, facing the viewer slightly turned, head near the top with a little air above, body in the middle, strong silhouette, face sharp and well lit.' + NO}]; ar = '4:5'
    q = urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent', json.dumps({'contents': [{'parts': parts}], 'generationConfig': {'responseModalities': ['IMAGE'], 'imageConfig': {'aspectRatio': ar}}}).encode(), {'Content-Type': 'application/json', 'x-goog-api-key': os.environ['GEMINI_API_KEY']})
    try:
        d = json.load(urllib.request.urlopen(q, timeout=100))
        for p in d['candidates'][0].get('content', {}).get('parts', []):
            b = p.get('inlineData') or p.get('inline_data')
            if b: a = Image.open(io.BytesIO(base64.b64decode(b['data']))); a.convert('RGB').save(f'raw/cards/{i}.png'); return i, a.size
        return i, 'no picture', d['candidates'][0].get('finishReason')
    except urllib.error.HTTPError as e: return i, e.code, json.loads(e.read() or b'{}').get('error', {}).get('message', '')[:200]
    except Exception as e: return i, type(e).__name__
if __name__ == '__main__':
    A = sys.argv[1:]
    if A[0] == '--use':
        for i in A[1:]:
            a = Image.open(f'raw/cards/{i}.png'); w, h = (960, 540) if i in P else (420, 488); k = max(w / a.width, h / a.height); a = a.resize((round(a.width * k), round(a.height * k)), Image.LANCZOS); x = (a.width - w) // 2; y = (a.height - h) // 2 if i in P else 0
            a.crop((x, y, x + w, y + h)).save(f"dist/art/{'st' if i in P else 'f'}-{i}.webp", quality=88)
    else:
        with cf.ThreadPoolExecutor(4) as T:
            for r in T.map(one, A): print(*r, flush=True)
