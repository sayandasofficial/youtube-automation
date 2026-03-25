from __future__ import annotations

from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[1]
OUTPUT_DIR = ROOT_DIR / "output"
VOICE_OUTPUT_PATH = OUTPUT_DIR / "voice.mp3"
VIDEO_OUTPUT_PATH = OUTPUT_DIR / "short.mp4"

VIDEO_WIDTH = 1080
VIDEO_HEIGHT = 1920
VIDEO_SIZE = (VIDEO_WIDTH, VIDEO_HEIGHT)
VIDEO_FPS = 24
MAX_VIDEO_DURATION = 90

MIN_SCENE_COUNT = 4
MAX_SCENE_COUNT = 6
DEFAULT_SCENE_COUNT = 5
KEN_BURNS_ZOOM_FACTOR = 0.10

TTS_VOICE = "hi-IN-SwaraNeural"
TTS_RATE = "-8%"
TTS_VOLUME = "+10%"
TTS_PRIMARY_VOICE = "hi-IN-MadhurNeural"
TTS_FALLBACK_VOICE = "hi-IN-SwaraNeural"
TTS_PITCH = "+2Hz"

POLLINATIONS_IMAGE_URL = "https://image.pollinations.ai/prompt"
IMAGE_STYLE_SUFFIX = "dark horror cinematic realistic 4k"
POLLINATIONS_MODEL = "flux"
REQUEST_TIMEOUT_SECONDS = 180
REQUEST_RETRIES = 3

SUBTITLE_FONT_SIZE = 64
SUBTITLE_COLOR = "white"
SUBTITLE_STROKE_COLOR = "black"
SUBTITLE_STROKE_WIDTH = 3
SUBTITLE_MARGIN_BOTTOM = 210
SUBTITLE_MAX_WIDTH = 920

SUBTITLE_FONT_CANDIDATES = [
    ROOT_DIR / "assets" / "NotoSansDevanagari-Bold.ttf",
    Path("/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf"),
    Path("/usr/share/fonts/opentype/noto/NotoSansDevanagari-Bold.ttf"),
    Path("/System/Library/Fonts/Supplemental/Kohinoor Devanagari.ttc"),
    Path("/System/Library/Fonts/Supplemental/Arial Unicode.ttf"),
    Path("/Library/Fonts/NotoSansDevanagari-Bold.ttf"),
]

BACKGROUND_SOUND_CANDIDATES = [
    ROOT_DIR / "assets" / "sounds" / "suspense.mp3",
    ROOT_DIR / "assets" / "sounds" / "universfield-dark-horror-soundscape-345814.mp3",
]

OPENINGS = [
    "आज की कहानी है {creature} की, और ये मजाक नहीं है।",
    "अगर रात में अजीब आवाजें सुनो, तो {creature} याद रखना।",
    "पुरानी लोककथाओं में {creature} का नाम धीरे से लिया जाता है।",
    "लोग कहते हैं, {creature} सिर्फ कहानी नहीं, शिकार भी करता है।",
    "इस शॉर्ट के बाद तुम अंधेरे को पहले जैसा नहीं देखोगे, क्योंकि बात {creature} की है।",
    "गांव के बुजुर्ग अब भी {creature} का नाम लेते ही दरवाजा बंद कर देते हैं।",
]

ENDINGS = [
    "अगर कभी इसकी फुसफुसाहट सुनो, जवाब मत देना।",
    "क्योंकि जिस रात ये दिखता है, सुबह कोई न कोई कम हो जाता है।",
    "और सबसे डरावनी बात, शायद ये अभी भी किसी को देख रहा है।",
    "इसलिए अगली बार रात में किसी को अपना नाम लेते सुनो, मुड़ना मत।",
    "शायद यही वजह है कि उस इलाके में आज भी रात के बाद कोई नहीं रुकता।",
    "कहानी खत्म नहीं हुई, बस गवाह खत्म हो गए।",
]

CREATURES = [
    {"name": "वेन्डिगो", "prompt_name": "Wendigo", "origin": "उत्तर अमेरिका"},
    {"name": "चुपाकाब्रा", "prompt_name": "Chupacabra", "origin": "लैटिन अमेरिका"},
    {"name": "स्किनवॉकर", "prompt_name": "Skinwalker", "origin": "नवाजो रेगिस्तान"},
    {"name": "मॉथमैन", "prompt_name": "Mothman", "origin": "पश्चिम वर्जीनिया"},
    {"name": "ब्लैक शक", "prompt_name": "Black Shuck", "origin": "इंग्लैंड"},
    {"name": "ला योरोना", "prompt_name": "La Llorona", "origin": "मेक्सिको"},
    {"name": "बाबा यागा की छाया", "prompt_name": "Baba Yaga shadow", "origin": "पूर्वी यूरोप"},
    {"name": "जर्सी डेविल", "prompt_name": "Jersey Devil", "origin": "न्यू जर्सी"},
    {"name": "एल सिलीबोन", "prompt_name": "El Silbon", "origin": "वेनेजुएला"},
    {"name": "बन्यिप", "prompt_name": "Bunyip", "origin": "ऑस्ट्रेलिया"},
    {"name": "ग्रिम", "prompt_name": "Church Grim", "origin": "स्कैंडिनेविया"},
    {"name": "क्रैम्पस", "prompt_name": "Krampus", "origin": "आल्प्स"},
    {"name": "राके", "prompt_name": "The Rake", "origin": "इंटरनेट लोककथा"},
    {"name": "डोवर डेमन", "prompt_name": "Dover Demon", "origin": "मैसाचुसेट्स"},
    {"name": "पोंटियानक", "prompt_name": "Pontianak", "origin": "इंडोनेशिया"},
    {"name": "मननंगल", "prompt_name": "Manananggal", "origin": "फिलीपींस"},
    {"name": "टिकबलांग", "prompt_name": "Tikbalang", "origin": "फिलीपींस"},
    {"name": "असवांग", "prompt_name": "Aswang", "origin": "फिलीपींस"},
    {"name": "कप्पा", "prompt_name": "Kappa", "origin": "जापान"},
    {"name": "टेंगू", "prompt_name": "Tengu", "origin": "जापान"},
    {"name": "नुरे-ओन्ना", "prompt_name": "Nure-onna", "origin": "जापान"},
    {"name": "गाशाडोकुरो", "prompt_name": "Gashadokuro", "origin": "जापान"},
    {"name": "युकी ओन्ना", "prompt_name": "Yuki-onna", "origin": "जापान"},
    {"name": "डोपेलगैंगर", "prompt_name": "Doppelganger", "origin": "जर्मनी"},
    {"name": "स्लेन्डरमैन", "prompt_name": "Slenderman", "origin": "आधुनिक लोककथा"},
    {"name": "वेटाल", "prompt_name": "Vetala", "origin": "भारत"},
    {"name": "ब्रह्मराक्षस", "prompt_name": "Brahmarakshasa", "origin": "भारत"},
    {"name": "निशी", "prompt_name": "Nishi spirit", "origin": "बंगाल"},
    {"name": "मुंजा", "prompt_name": "Munjya", "origin": "पश्चिम भारत"},
    {"name": "चुडैल", "prompt_name": "Chudail ghost", "origin": "दक्षिण एशिया"},
    {"name": "पिशाच", "prompt_name": "Pishacha", "origin": "भारत"},
    {"name": "प्रेत", "prompt_name": "Preta spirit", "origin": "भारत"},
    {"name": "बकु", "prompt_name": "Baku spirit", "origin": "जापान"},
    {"name": "केलपी", "prompt_name": "Kelpie", "origin": "स्कॉटलैंड"},
    {"name": "सेल्की की छाया", "prompt_name": "Dark Selkie", "origin": "उत्तरी सागर"},
    {"name": "रेड कैप", "prompt_name": "Redcap", "origin": "स्कॉटलैंड"},
    {"name": "ड्रॉगर", "prompt_name": "Draugr", "origin": "नॉर्स कब्रिस्तान"},
    {"name": "मारे", "prompt_name": "Mare spirit", "origin": "यूरोप"},
    {"name": "अलक़रिसी", "prompt_name": "Al Qarin shadow", "origin": "मध्य पूर्व"},
    {"name": "ग़ूल", "prompt_name": "Ghoul", "origin": "अरब लोककथा"},
    {"name": "रोकुरोकुबि", "prompt_name": "Rokurokubi", "origin": "जापान"},
    {"name": "आहूल", "prompt_name": "Ahool", "origin": "जावा"},
    {"name": "ओरंग मिन्याक", "prompt_name": "Orang Minyak", "origin": "मलेशिया"},
    {"name": "पेनेनंगल", "prompt_name": "Penanggalan", "origin": "मलेशिया"},
    {"name": "सिगबिन", "prompt_name": "Sigbin", "origin": "फिलीपींस"},
    {"name": "ओगोपोगो", "prompt_name": "Ogopogo", "origin": "कनाडा"},
    {"name": "डोबर्चू", "prompt_name": "Dobhar-chu", "origin": "आयरलैंड"},
    {"name": "नकलावी", "prompt_name": "Nuckelavee", "origin": "ऑर्कनी"},
    {"name": "लेशी", "prompt_name": "Leshy", "origin": "स्लाव जंगल"},
    {"name": "पोपा बावा", "prompt_name": "Popobawa", "origin": "ज़ांज़ीबार"},
    {"name": "ट्राउको", "prompt_name": "Trauco", "origin": "चिली"},
    {"name": "अब्राक्सस की छाया", "prompt_name": "Abraxas shadow beast", "origin": "गुप्त लोककथा"},
    {"name": "होडाग", "prompt_name": "Hodag", "origin": "विस्कॉन्सिन"},
    {"name": "डैटलो", "prompt_name": "Datlow forest beast", "origin": "पूर्वी यूरोप"},
    {"name": "हनी आइलैंड स्वैम्प मॉन्स्टर", "prompt_name": "Honey Island Swamp Monster", "origin": "लुइज़ियाना"},
    {"name": "फ्रेस्नो नाइटक्रॉलर", "prompt_name": "Fresno Nightcrawler", "origin": "कैलिफोर्निया"},
    {"name": "कैडबोरोसॉरस", "prompt_name": "Cadborosaurus", "origin": "प्रशांत तट"},
    {"name": "मोंगोलियन डेथ वर्म", "prompt_name": "Mongolian Death Worm", "origin": "गोबी रेगिस्तान"},
    {"name": "ग्रोनिंगन के सफेद हाथ", "prompt_name": "White Hands of Groningen", "origin": "नीदरलैंड"},
    {"name": "समुंद्री नागिन", "prompt_name": "Sea serpent woman", "origin": "हिंद महासागर"},
    {"name": "काला गिद्ध मानव", "prompt_name": "Black vulture humanoid", "origin": "दक्षिण अमेरिकी पर्वत"},
    {"name": "वन छाया राक्षस", "prompt_name": "Forest shadow demon", "origin": "हिमालय"},
]

HABITATS = [
    "घने जंगल",
    "सूनी झील के किनारे",
    "कब्रिस्तान के पीछे",
    "कोहरे से ढकी पहाड़ी",
    "सुनसान गांव की गली",
    "टूटी हवेली के पास",
    "सूखे खेतों के बीच",
    "पुराने पुल के नीचे",
    "घाटी के अंधे मोड़ पर",
    "दलदल के आसपास",
]

FIRST_SIGNS = [
    "तीन बार आती सीटी जैसी आवाज",
    "पेड़ों के बीच चमकती लाल आंखें",
    "गीली मिट्टी पर उल्टे पैरों के निशान",
    "अचानक छा जाने वाली बर्फ जैसी ठंड",
    "हवा में सड़ांध और लोहे जैसी गंध",
    "दूर से सुनाई देने वाली टूटी हंसी",
    "किसी अपने की नकल करती फुसफुसाहट",
    "छत पर चलने की धीमी चरमराहट",
]

APPEARANCE_TRAITS = [
    "लंबा कंकाल जैसा शरीर",
    "मुड़ी हुई रीढ़ और कांटेदार पीठ",
    "इंसानी चेहरा लेकिन जानवर की आंखें",
    "हड्डियों जितनी पतली उंगलियां",
    "गीले बालों से ढका चेहरा",
    "असामान्य रूप से लंबे पैर",
    "साये में गायब होता धुंधला शरीर",
    "जबड़े तक फैली डरावनी मुस्कान",
]

DANGERS = [
    "ये पहले नाम लेकर बुलाता है, फिर शिकार के बिल्कुल पीछे पहुंच जाता है",
    "ये अंधेरे में इतना चुप चलता है कि कुत्ते भी भौंकना भूल जाते हैं",
    "ये अपने शिकार को वहीं नहीं मारता, पहले उसे रास्ता भुलवाता है",
    "ये इंसानी आवाज कॉपी करके लोगों को घर से बाहर खींच लाता है",
    "ये सिर्फ वही चुनता है जो सोचता है कि वो सुरक्षित है",
    "ये दिखता कम है, महसूस पहले होता है",
]

AFTERMATHS = [
    "फटी हुई चप्पल",
    "आधे रास्ते पर टूटा टॉर्च",
    "कीचड़ में घसीटने के निशान",
    "दीवार पर नाखून की लंबी लकीरें",
    "सूखे खून का गोल दाग",
    "बस एक मोबाइल, जिसकी रिकॉर्डिंग अचानक बंद हो गई",
]

TWISTS = [
    "इसके पैरों के निशान अचानक बीच रास्ते हवा में खत्म हो जाते हैं",
    "कैमरे में ये कभी पूरा नजर नहीं आता, सिर्फ आधा साया दिखता है",
    "जिसने इसे देखा, उसने बाद में अपनी ही आवाज बाहर से सुनी",
    "ये अक्सर उसी चेहरे में बदल जाता है जिस पर तुम भरोसा करते हो",
    "इसके जाने के बाद भी दरवाजे पर तीन दस्तक हर रात आती हैं",
    "सुबह तक उसके आसपास की सारी आवाजें गायब हो जाती हैं",
]

WARNINGS = [
    "रात में कोई तुम्हें नाम से बुलाए",
    "सामने अंधेरे में दो लाल बिंदु चमकें",
    "पैरों के निशान जंगल की जगह तुम्हारे घर की तरफ आएं",
    "बिना हवा के खिड़की अपने आप खुल जाए",
    "मोबाइल नेटवर्क अचानक शून्य हो जाए",
    "कुत्ते दरवाजे की तरफ देखकर रोने लगें",
]
