"""
Shared constants: color palettes, stopwords, translation dictionaries.
Extracted from analyze_repairs.py, analyze_drill_wordclouds.py, standardize_data.py.
"""

# Repair status color palette (consistent across all charts)
STATUS_COLORS = {
    'Fixed': '#539973',
    'Repairable': '#f39c12',
    'End of life': '#D95032',
    'Unknown': '#95a5a6',
}

STATUS_COLOR_LIST = ['#539973', '#f39c12', '#D95032', '#95a5a6']

# General chart color sequences
CATEGORY_COLORS = [
    '#3498db', '#D95032', '#539973', '#f39c12', '#9b59b6',
    '#1abc9c', '#e67e22', '#34495e', '#539973', '#D95032',
    '#539973', '#2980b9', '#8e44ad', '#d35400', '#7f8c8d',
]

# Multi-language stopwords (German, English, French, Danish, Dutch)
STOPWORDS = {
    # English
    'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with',
    'by', 'from', 'as', 'is', 'was', 'are', 'were', 'been', 'be', 'have', 'has', 'had',
    'do', 'does', 'did', 'will', 'would', 'should', 'could', 'may', 'might', 'must',
    'can', 'not', 'no', 'yes', 'this', 'that', 'these', 'those', 'it', 'its', 'i', 'we',
    'you', 'he', 'she', 'they', 'them', 'their', 'his', 'her', 'my', 'our', 'your',
    'who', 'what', 'when', 'where', 'why', 'how', 'which', 'there', 'here', 'now', 'then',
    'than', 'more', 'most', 'some', 'any', 'all', 'both', 'each', 'few', 'other', 'such',
    'only', 'own', 'same', 'so', 'very', 'also', 'just', 'get', 'got', 'one', 'two',

    # German
    'der', 'die', 'das', 'den', 'dem', 'des', 'ein', 'eine', 'einer', 'eines', 'einem',
    'und', 'oder', 'aber', 'auf', 'an', 'zu', 'mit', 'von', 'für', 'nach', 'bei',
    'ist', 'war', 'sind', 'waren', 'sein', 'haben', 'hat', 'hatte', 'hatten', 'werden',
    'wird', 'wurde', 'wurden', 'nicht', 'nein', 'ja', 'diese', 'dieser', 'dieses',
    'dass', 'als', 'wie', 'wenn', 'weil', 'ob', 'um', 'mehr', 'am', 'im',
    'zum', 'zur', 'vom', 'beim', 'kann', 'muss', 'soll', 'darf', 'mag', 'könnte',
    'müsste', 'sollte', 'wollte', 'dürfte', 'möchte', 'nur', 'noch', 'schon', 'auch',
    'sehr', 'keine', 'kein', 'keinen', 'keiner', 'keines', 'keinem',

    # French
    'le', 'la', 'les', 'un', 'une', 'des', 'du', 'de', 'et', 'ou', 'mais', 'dans',
    'sur', 'à', 'avec', 'par', 'pour', 'en', 'est', 'était', 'sont', 'étaient',
    'être', 'avoir', 'avait', 'avaient', 'pas', 'non', 'oui', 'ce', 'cette',
    'ces', 'qui', 'que', 'quoi', 'quand', 'où', 'comment', 'pourquoi', 'si', 'comme',
    'plus', 'très', 'aussi', 'ne', 'se', 'au', 'aux',

    # Common repair terms to exclude (too generic)
    'repair', 'reparatur', 'reparation', 'fixed', 'repaired', 'besucher', 'visitor',
    'cafe', 'item', 'problem', 'issue', 'drill', 'bohrmaschine', 'foreuse',
    'besorgt', 'kommt', 'wieder', 'nächsten', 'mal', 'michael', 'gt', 'lt',
    'teil', 'ersatz', 'part', 'parts', 'spare', 'ersatzteile',
}

# Translation dictionary for common repair terms (German/French -> English)
REPAIR_TRANSLATIONS = {
    # Components
    'akku': 'battery', 'batterie': 'battery', 'ladegerät': 'charger',
    'chargeur': 'charger', 'kohlebürsten': 'carbon brushes', 'bürsten': 'brushes',
    'motor': 'motor', 'getriebe': 'gearbox', 'bohrfutter': 'chuck',
    'mandrin': 'chuck', 'schalter': 'switch', 'interrupteur': 'switch',
    'kabel': 'cable', 'câble': 'cable', 'kondensator': 'capacitor',
    'kondensatoren': 'capacitor', 'zahnrad': 'gear', 'zahnräder': 'gears',
    'lager': 'bearing', 'kugellager': 'bearing', 'elektronik': 'electronics',
    'électronique': 'electronics', 'platine': 'circuit board',
    'leiterplatte': 'circuit board',

    # Problems
    'defekt': 'defective', 'kaputt': 'broken', 'cassé': 'broken',
    'beschädigt': 'damaged', 'läuft': 'runs', 'funktioniert': 'works',
    'fonctionne': 'works', 'geht': 'works', 'dreht': 'turns',
    'tourne': 'turns', 'lädt': 'charges', 'charge': 'charges',
    'wackelkontakt': 'loose connection', 'kurzschluss': 'short circuit',
    'court-circuit': 'short circuit', 'schmiert': 'lubricates',
    'öl': 'oil', 'huile': 'oil', 'fett': 'grease', 'graisse': 'grease',
    'rost': 'rust', 'rouille': 'rust', 'verstopft': 'clogged',
    'bouché': 'clogged', 'verschleiß': 'wear', 'usure': 'wear',
    'abgenutzt': 'worn', 'usé': 'worn',

    # Actions
    'ersetzt': 'replaced', 'remplacé': 'replaced', 'gewechselt': 'changed',
    'changé': 'changed', 'gereinigt': 'cleaned', 'nettoyé': 'cleaned',
    'repariert': 'repaired', 'réparé': 'repaired', 'gelötet': 'soldered',
    'soudé': 'soldered', 'geschmiert': 'lubricated', 'lubrifié': 'lubricated',
    'justiert': 'adjusted', 'ajusté': 'adjusted', 'erneuert': 'renewed',
    'renouvelé': 'renewed',

    # Status
    'teuer': 'expensive', 'cher': 'expensive', 'verfügbar': 'available',
    'disponible': 'available', 'möglich': 'possible', 'unmöglich': 'impossible',
    'schwierig': 'difficult', 'difficile': 'difficult',
}

# Tool name translations (multi-language -> English)
TOOL_TRANSLATIONS = {
    # German
    'bohrmaschine': 'drill', 'akkuschrauber': 'cordless drill',
    'akkubohrer': 'cordless drill', 'heckenschere': 'hedge trimmer',
    'kettensäge': 'chainsaw', 'stichsäge': 'jigsaw',
    'winkelschleifer': 'angle grinder', 'schleifer': 'grinder',
    'rasentrimmer': 'grass trimmer', 'gartenhäcksler': 'garden shredder',
    'tauchpumpe': 'submersible pump', 'bohrhammer': 'hammer drill',
    'handkreissäge': 'circular saw', 'kompressor': 'compressor',
    'bandschleifer': 'belt sander', 'laubbläser': 'leaf blower',
    'rasenmäher': 'lawn mower', 'hochdruckreiniger': 'pressure washer',
    'kreissäge': 'circular saw', 'schraubendreher': 'screwdriver',

    # French
    'taille haie': 'hedge trimmer', 'foreuse': 'drill', 'ponceuse': 'sander',
    'coupe bordure': 'strimmer', 'nettoyeur haute pression': 'pressure washer',
    'disqueuse': 'angle grinder', 'perceuse': 'drill', 'meuleuse': 'grinder',
    'scie sauteuse': 'jigsaw', 'tronçonneuse': 'chainsaw',
    'debroussailleuse': 'brush cutter', 'souffleur': 'leaf blower',
    'tondeuse': 'lawn mower',

    # Danish
    'boremaskine': 'drill', 'slibemaskine': 'grinder', 'stiksav': 'jigsaw',
    'hækkeklipper': 'hedge trimmer', 'kædesav': 'chainsaw',
    'højtryksrenser': 'pressure washer',

    # Dutch
    'boormachine': 'drill', 'slijpmachine': 'grinder', 'decoupeerzaag': 'jigsaw',
    'heggenschaar': 'hedge trimmer', 'kettingzaag': 'chainsaw',
    'hogedrukreiniger': 'pressure washer',

    # Other common
    'karcher': 'pressure washer', 'water blaster': 'pressure washer',
    'jet washer': 'pressure washer', 'high-pressure cleaner': 'pressure washer',
    'steam cleaner': 'steam cleaner', 'steam mop': 'steam mop',
    'clipper': 'trimmer',
}

# Standardized tool categories for power tools
STANDARD_CATEGORIES = {
    'drill': ['drill', 'power drill', 'electric drill', 'screw drill', 'hammer drill',
              'cordless drill', 'impact drill', 'rotary drill'],
    'sander': ['sander', 'belt sander', 'orbital sander', 'disc sander', 'palm sander',
               'random orbital sander'],
    'grinder': ['grinder', 'angle grinder', 'disc grinder', 'disc cutter', 'bench grinder'],
    'jigsaw': ['jigsaw', 'jigsaw tool', 'sabre saw'],
    'circular_saw': ['circular saw', 'skill saw', 'hand circular saw'],
    'chainsaw': ['chainsaw', 'chain saw'],
    'hedge_trimmer': ['hedge trimmer', 'hedge shear', 'hedge cutter', 'electric hedge trimmer'],
    'grass_trimmer': ['grass trimmer', 'strimmer', 'line trimmer', 'weed eater', 'brush cutter',
                      'string trimmer', 'lawn edger'],
    'leaf_blower': ['leaf blower', 'blower', 'garden blower'],
    'pressure_washer': ['pressure washer', 'power washer', 'jet washer', 'water blaster',
                        'high-pressure cleaner', 'karcher'],
    'steam_cleaner': ['steam cleaner', 'steam generator'],
    'steam_mop': ['steam mop'],
    'lawn_mower': ['lawn mower', 'mower', 'grass cutter'],
    'garden_shredder': ['garden shredder', 'wood chipper', 'shredder'],
    'compressor': ['compressor', 'air compressor'],
    'router': ['router', 'wood router', 'palm router'],
    'planer': ['planer', 'electric planer', 'power planer'],
    'multitool': ['multitool', 'multi-tool', 'oscillating tool'],
    'screwdriver': ['screwdriver', 'electric screwdriver'],
    'nailer': ['nailer', 'nail gun', 'stapler', 'brad nailer'],
    'saw': ['saw', 'reciprocating saw', 'sabre saw'],
    'welder': ['welder', 'welding machine'],
    'vacuum': ['vacuum', 'shop vac', 'wet dry vacuum'],
    'pump': ['pump', 'water pump', 'submersible pump'],
    'tile_cutter': ['tile cutter', 'tile saw'],
    'heat_gun': ['heat gun', 'hot air gun'],
    'sewing_machine': ['sewing machine'],
    'soldering_iron': ['soldering iron', 'soldering station'],
    'general_power_tool': ['power tool', 'diy tool', 'electric tool', 'tool'],
}

# Component keywords for text analysis
# Brand case overrides: lowercase key -> canonical form
# Only for brands where .str.title() produces the wrong result
BRAND_CASE_OVERRIDES = {
    'hp': 'HP', 'lg': 'LG', 'jvc': 'JVC', 'aeg': 'AEG', 'bmw': 'BMW',
    'bnq': 'BnQ', 'htc': 'HTC', 'ibm': 'IBM', 'tcl': 'TCL', 'jbl': 'JBL',
    'hifi': 'HiFi', 'dab': 'DAB', 'bbc': 'BBC', 'aoc': 'AOC', 'msi': 'MSI',
    'zte': 'ZTE', 'asus': 'ASUS', 'smeg': 'SMEG',
    'babyliss': 'BaByliss', 'dewalt': 'DeWalt', 'delonghi': "De'Longhi",
    'kitchenaid': 'KitchenAid', 'nutribullet': 'NutriBullet',
    'silvercrest': 'SilverCrest', 'tomtom': 'TomTom',
    'black & decker': 'Black & Decker', 'black+decker': 'Black & Decker',
    'black decker': 'Black & Decker',
    'bang & olufsen': 'Bang & Olufsen', 'b&o': 'B&O',
}

# Known major brands for prefix extraction.
# If a brand field starts with one of these followed by extra text (model numbers,
# product lines, etc.), it gets truncated to just the brand name.
# Sorted longest-first at lookup time so "black & decker" matches before "black".
KNOWN_BRANDS = {
    'acer', 'aeg', 'alba', 'amazon', 'apple', 'asus',
    'bang & olufsen', 'beko', 'bissell', 'black & decker', 'bosch', 'bose',
    'braun', 'breville', 'bush',
    'candy', 'cuisinart',
    'delonghi', 'dell', 'dewalt', 'dualit', 'dyson',
    'electrolux',
    'fitbit', 'flymo',
    'gaggia', 'garmin', 'google', 'goodmans', 'grundig', 'gtech',
    'harman kardon', 'henry', 'hisense', 'hitachi', 'hotpoint', 'hoover',
    'hp', 'huawei', 'husqvarna',
    'indesit',
    'jbl', 'jvc',
    'karcher', 'kenwood', 'kitchenaid', 'krups',
    'lenovo', 'lg',
    'makita', 'microsoft', 'miele', 'morphy richards', 'motorola', 'moulinex',
    'neff', 'nespresso', 'ninja', 'nintendo', 'nokia', 'numatic',
    'oneplus', 'oppo',
    'panasonic', 'philips', 'pioneer', 'polaroid', 'pure',
    'roberts', 'rowenta', 'russell hobbs', 'ryobi',
    'sage', 'samsung', 'sandstrom', 'sharp', 'shark', 'siemens', 'smeg',
    'sony', 'stihl',
    'tcl', 'technika', 'tefal', 'toshiba',
    'vax',
    'whirlpool',
    'xiaomi',
    'yamaha',
    'zanussi',
}

# Explicit brand-field mappings for co-branded or ambiguous multi-word entries.
# Applied before prefix extraction so these take priority.
BRAND_ALIASES = {
    'krups nespresso': 'Nespresso',
    'nespresso krups': 'Nespresso',
    'nespresso delonghi': 'Nespresso',
    'nespresso magimix': 'Nespresso',
    'lg electronics': 'LG',
    'henry hoover': 'Henry',
    'hp compaq': 'HP',
    'sony ericsson': 'Sony Ericsson',
}

COMPONENT_KEYWORDS = {
    'Battery/Charger': ['battery', 'akku', 'charger', 'ladegerät', 'charges', 'lädt', 'charge'],
    'Motor': ['motor', 'brushes', 'carbon', 'kohlebürsten', 'bürsten'],
    'Gearbox/Chuck': ['gearbox', 'getriebe', 'chuck', 'bohrfutter', 'gear', 'zahnrad'],
    'Electronics': ['electronics', 'elektronik', 'circuit', 'switch', 'schalter', 'capacitor'],
}
