"""Content database — the single list of everything the game contains.

Every generator downstream reads from here rather than hardcoding its own
roster, which is what keeps the 2D icon of a Persian cat, its 3D mesh, its
Blender rig and its Godot resource all agreeing about its name, coat colour and
rarity. Change a coat here and the icon, the model and the shop card all move
together on the next build.

Ordering within each list is release order, and the index is used as a stable
id suffix — inserting into the middle of a list will renumber assets, so append.
"""

from __future__ import annotations

from . import palette as P


# ---------------------------------------------------------------------------
# Shop tiers
# ---------------------------------------------------------------------------

class Tier:
    __slots__ = ('index', 'key', 'name', 'tagline', 'unlock', 'slots',
                 'accent', 'ambient', 'floor', 'wall', 'trim')

    def __init__(self, index, key, name, tagline, unlock, slots,
                 floor, wall, trim):
        self.index = index
        self.key = key
        self.name = name
        self.tagline = tagline
        self.unlock = unlock
        self.slots = slots
        self.accent = P.TIER_ACCENT[index]
        self.ambient = P.TIER_AMBIENT[index]
        self.floor = floor
        self.wall = wall
        self.trim = trim


#: Four shops, each a visibly different *place* rather than the same room with
#: more furniture. The floor/wall/trim triple is what the environment generator
#: builds the whole set from.
TIERS = [
    Tier(0, 'small', 'Küçük Pet Shop',
         'Tek vitrin, ahşap raflar, mahalle sıcaklığı.',
         unlock=0, slots=6,
         floor=P.BARK, wall=P.SAND, trim=P.COCOA),
    Tier(1, 'modern', 'Modern Pet Store',
         'Cam vitrinler, aydınlık koridorlar, gerçek trafik.',
         unlock=120_000, slots=12,
         floor=P.PUTTY, wall=P.CREAM, trim=P.SKY),
    Tier(2, 'premium', 'Premium Pet Center',
         'Bakım salonu, veteriner köşesi, klinik ferahlık.',
         unlock=9_500_000, slots=20,
         floor=P.IVORY, wall='#E8F4F0', trim=P.MINT),
    Tier(3, 'luxury', 'Luxury Animal World',
         'Akvaryum duvarı, kuş kubbesi, şehrin gösteri merkezi.',
         unlock=1_400_000_000, slots=32,
         floor='#2E2440', wall='#3A2C52', trim=P.GRAPE),
]


# ---------------------------------------------------------------------------
# Pets
# ---------------------------------------------------------------------------

class Pet:
    """One species/variant. `body` drives both the 2D portrait and the 3D mesh.

    The proportions are stored as multipliers rather than absolute sizes so a
    Chihuahua and a Great Dane share one mesh generator and one rig, differing
    only in these numbers. That is the whole reason the roster can grow without
    new modelling work.
    """

    __slots__ = ('id', 'species', 'name', 'coat', 'accent', 'eye', 'rarity',
                 'price', 'body', 'ears', 'tail', 'tags')

    def __init__(self, id, species, name, coat, eye, rarity, price,
                 body=None, ears='pointed', tail='long', accent=None, tags=()):
        self.id = id
        self.species = species
        self.name = name
        self.coat = coat
        self.accent = accent or coat
        self.eye = eye
        self.rarity = rarity
        self.price = price
        #: head, body, leg, snout multipliers — 1.0 is the species baseline.
        self.body = body or dict(head=1.0, body=1.0, leg=1.0, snout=1.0)
        self.ears = ears
        self.tail = tail
        self.tags = tuple(tags)

    @property
    def coat_hex(self):
        return P.COAT[self.coat]

    @property
    def eye_hex(self):
        return P.EYE[self.eye]

    @property
    def rarity_hex(self):
        return P.RARITY[self.rarity]


#: Starter roster — the five species the brief names, each with variants that
#: reuse the same generator. Rarity gates the shop, price is soft currency.
PETS = [
    # -- cats ---------------------------------------------------------------
    Pet('cat_tabby', 'cat', 'Tekir', 'ginger', 'emerald', 'common', 500,
        ears='pointed', tail='long'),
    Pet('cat_snow', 'cat', 'Van Kedisi', 'snow', 'sapphire', 'rare', 4_200,
        body=dict(head=1.04, body=1.0, leg=1.02, snout=0.94),
        ears='pointed', tail='fluffy'),
    Pet('cat_char', 'cat', 'British', 'charcoal', 'amber', 'rare', 5_800,
        body=dict(head=1.14, body=1.08, leg=0.88, snout=0.80),
        ears='round', tail='short'),
    Pet('cat_lilac', 'cat', 'Ragdoll', 'lilac', 'sapphire', 'epic', 46_000,
        body=dict(head=1.06, body=1.12, leg=1.0, snout=0.9),
        ears='pointed', tail='fluffy', accent='snow'),

    # -- dogs ---------------------------------------------------------------
    Pet('dog_golden', 'dog', 'Golden', 'sunny', 'hazel', 'common', 900,
        body=dict(head=1.0, body=1.06, leg=1.08, snout=1.12),
        ears='floppy', tail='fluffy'),
    Pet('dog_choco', 'dog', 'Labrador', 'chocolate', 'hazel', 'common', 1_400,
        body=dict(head=1.02, body=1.08, leg=1.10, snout=1.15),
        ears='floppy', tail='long'),
    Pet('dog_slate', 'dog', 'Husky', 'slate', 'sapphire', 'rare', 12_000,
        body=dict(head=1.0, body=1.02, leg=1.06, snout=1.05),
        ears='pointed', tail='fluffy', accent='snow'),
    Pet('dog_caramel', 'dog', 'Pomeranian', 'caramel', 'onyx', 'epic', 88_000,
        body=dict(head=1.20, body=0.86, leg=0.78, snout=0.72),
        ears='pointed', tail='fluffy'),

    # -- rabbits ------------------------------------------------------------
    Pet('rab_cream', 'rabbit', 'Hollanda', 'cream', 'onyx', 'common', 700,
        body=dict(head=1.08, body=0.94, leg=0.72, snout=0.78),
        ears='long', tail='puff'),
    Pet('rab_ink', 'rabbit', 'Rex', 'ink', 'onyx', 'rare', 6_400,
        body=dict(head=1.06, body=0.98, leg=0.74, snout=0.76),
        ears='long', tail='puff'),
    Pet('rab_blush', 'rabbit', 'Angora', 'blush', 'amber', 'epic', 52_000,
        body=dict(head=1.16, body=1.06, leg=0.70, snout=0.70),
        ears='long', tail='puff', accent='snow'),

    # -- birds --------------------------------------------------------------
    Pet('bird_sky', 'bird', 'Muhabbet', 'sky', 'onyx', 'common', 600,
        body=dict(head=1.10, body=0.82, leg=0.5, snout=0.6),
        ears='none', tail='fan'),
    Pet('bird_sunny', 'bird', 'Kanarya', 'sunny', 'onyx', 'common', 850,
        body=dict(head=1.08, body=0.80, leg=0.5, snout=0.58),
        ears='none', tail='fan'),
    Pet('bird_jade', 'bird', 'Papağan', 'jade', 'amber', 'epic', 74_000,
        body=dict(head=1.12, body=0.92, leg=0.56, snout=0.74),
        ears='none', tail='fan', accent='ruby'),

    # -- fish ---------------------------------------------------------------
    Pet('fish_coral', 'fish', 'Japon Balığı', 'coral', 'onyx', 'common', 350,
        body=dict(head=1.0, body=1.0, leg=0.0, snout=0.5),
        ears='none', tail='fan'),
    Pet('fish_sky', 'fish', 'Beta', 'sky', 'onyx', 'rare', 3_800,
        body=dict(head=0.94, body=0.96, leg=0.0, snout=0.46),
        ears='none', tail='veil', accent='lilac'),
    Pet('fish_ruby', 'fish', 'Diskus', 'ruby', 'amber', 'epic', 61_000,
        body=dict(head=1.0, body=1.18, leg=0.0, snout=0.44),
        ears='none', tail='fan', accent='sunny'),

    # -- late-game exotics --------------------------------------------------
    Pet('exo_mint', 'rabbit', 'Kutup Tavşanı', 'mint', 'sapphire',
        'legendary', 640_000,
        body=dict(head=1.14, body=1.04, leg=0.76, snout=0.72),
        ears='long', tail='puff', accent='snow', tags=('exotic',)),
    Pet('exo_jade', 'cat', 'Orman Kedisi', 'jade', 'emerald', 'legendary',
        980_000,
        body=dict(head=1.10, body=1.14, leg=1.10, snout=0.92),
        ears='pointed', tail='fluffy', tags=('exotic',)),
    Pet('exo_ruby', 'bird', 'Ateş Kuşu', 'ruby', 'amber', 'mythic', 7_500_000,
        body=dict(head=1.14, body=0.96, leg=0.58, snout=0.76),
        ears='none', tail='veil', accent='sunny', tags=('exotic', 'premium')),
]

SPECIES = ['cat', 'dog', 'rabbit', 'bird', 'fish']


def pets_of(species):
    return [p for p in PETS if p.species == species]


def pet(pet_id):
    for p in PETS:
        if p.id == pet_id:
            return p
    raise KeyError(pet_id)


# ---------------------------------------------------------------------------
# Characters
# ---------------------------------------------------------------------------

class Character:
    """A humanoid. `build` and `age` drive the shared body generator.

    Everyone in the game is the same mesh topology with different proportions,
    which is what lets one rig and one animation set cover the whole cast. A
    child is not a separate model; it is `age='child'` with shorter limbs and a
    proportionally larger head.
    """

    __slots__ = ('id', 'role', 'name', 'age', 'build', 'skin', 'hair',
                 'hair_style', 'outfit', 'accent', 'anims')

    def __init__(self, id, role, name, age, build, skin, hair, hair_style,
                 outfit, accent, anims=()):
        self.id = id
        self.role = role
        self.name = name
        self.age = age
        self.build = build
        self.skin = skin
        self.hair = hair
        self.hair_style = hair_style
        self.outfit = outfit
        self.accent = accent
        self.anims = tuple(anims)


#: Animation sets. Kept as named tuples of clip names because both the Blender
#: exporter and the Godot AnimationTree generator read them: the state machine
#: is generated from this list, so a clip that is not here does not get a state
#: and a state never references a clip that was never exported.
ANIM_PLAYER = ('idle', 'walk', 'run', 'interact', 'happy', 'sad', 'buy')
ANIM_CUSTOMER = ('walk', 'look_around', 'pick_pet', 'pay', 'celebrate', 'leave')
ANIM_STAFF = ('idle', 'walk', 'work', 'interact', 'celebrate')

SKIN_TONES = ['#F2C9A0', '#E0A97B', '#C08552', '#8D5A3B', '#5C3A24']

CHARACTERS = [
    # -- player -------------------------------------------------------------
    Character('player_f', 'player', 'Oyuncu (Kadın)', 'adult', 'slim',
              SKIN_TONES[1], '#4A2E20', 'ponytail', P.TANGERINE, P.CREAM,
              ANIM_PLAYER),
    Character('player_m', 'player', 'Oyuncu (Erkek)', 'adult', 'regular',
              SKIN_TONES[2], '#2E2018', 'short', P.TANGERINE, P.CREAM,
              ANIM_PLAYER),

    # -- staff --------------------------------------------------------------
    Character('staff_sales', 'sales', 'Satış Elemanı', 'adult', 'regular',
              SKIN_TONES[0], '#6B3F22', 'bob', P.MINT, P.CREAM, ANIM_STAFF),
    Character('staff_groomer', 'groomer', 'Pet Bakıcısı', 'adult', 'slim',
              SKIN_TONES[3], '#1F1A16', 'bun', P.SKY, P.CREAM, ANIM_STAFF),
    Character('staff_cleaner', 'cleaner', 'Temizlikçi', 'adult', 'heavy',
              SKIN_TONES[2], '#3A2A1E', 'cap', P.SUNNY, P.INK, ANIM_STAFF),
    Character('staff_manager', 'manager', 'Müdür', 'senior', 'regular',
              SKIN_TONES[1], '#8A8A8A', 'short', P.GRAPE, P.CREAM, ANIM_STAFF),

    # -- customers ----------------------------------------------------------
    Character('cust_child', 'customer', 'Çocuk Müşteri', 'child', 'slim',
              SKIN_TONES[0], '#C56A2E', 'short', P.BERRY, P.CREAM,
              ANIM_CUSTOMER),
    Character('cust_teen', 'customer', 'Genç Müşteri', 'teen', 'slim',
              SKIN_TONES[3], '#241A33', 'ponytail', P.SKY, P.CREAM,
              ANIM_CUSTOMER),
    Character('cust_adult', 'customer', 'Yetişkin Müşteri', 'adult', 'regular',
              SKIN_TONES[2], '#4A2E20', 'bob', P.MINT, P.INK, ANIM_CUSTOMER),
    Character('cust_senior', 'customer', 'Yaşlı Müşteri', 'senior', 'heavy',
              SKIN_TONES[4], '#B8B8B8', 'short', P.PUTTY, P.INK,
              ANIM_CUSTOMER),
]

#: Proportion multipliers per age. Head ratio is the load-bearing one — the
#: difference between a child and an adult reads almost entirely as head size
#: relative to body height, not as overall scale.
AGE_PROPORTIONS = {
    'child':  dict(height=0.62, head=1.34, limb=0.86, torso=0.92),
    'teen':   dict(height=0.86, head=1.12, limb=1.0, torso=0.94),
    'adult':  dict(height=1.0, head=1.0, limb=1.0, torso=1.0),
    'senior': dict(height=0.94, head=1.02, limb=0.96, torso=1.06),
}

BUILD_PROPORTIONS = {
    'slim':    dict(width=0.88, depth=0.88),
    'regular': dict(width=1.0, depth=1.0),
    'heavy':   dict(width=1.22, depth=1.16),
}


def characters_of(role):
    return [c for c in CHARACTERS if c.role == role]


# ---------------------------------------------------------------------------
# Icons
# ---------------------------------------------------------------------------

class Icon:
    __slots__ = ('key', 'group', 'label', 'color', 'material', 'note')

    def __init__(self, key, group, label, color, material='ui_solid', note=''):
        self.key = key
        self.group = group
        self.label = label
        self.color = color
        self.material = material
        self.note = note


#: Every icon the HUD, shop and meta screens need. `group` maps onto the
#: output folder; `key` maps onto the drawing function in icons.py.
ICONS = [
    # currency & economy
    Icon('coin', 'currency', 'Altın', P.SUNNY, 'gold'),
    Icon('gem', 'currency', 'Elmas', P.GRAPE, 'gem'),
    Icon('heart', 'currency', 'Sevgi', P.BERRY, 'plastic'),
    Icon('ticket', 'currency', 'Bilet', P.MINT, 'paper'),
    Icon('star', 'currency', 'Yıldız', P.SUNNY, 'gold'),

    # shop & management
    Icon('shop', 'shop', 'Mağaza', P.TANGERINE, 'plastic'),
    Icon('cart', 'shop', 'Sepet', P.SKY, 'plastic'),
    Icon('cage', 'shop', 'Kafes', P.STONE, 'metal'),
    Icon('shelf', 'shop', 'Raf', P.BARK, 'wood'),
    Icon('register', 'shop', 'Kasa', P.MINT, 'plastic'),
    Icon('bowl', 'shop', 'Mama Kabı', P.SKY, 'ceramic'),
    Icon('bone', 'shop', 'Kemik', P.IVORY, 'matte'),
    Icon('fish_food', 'shop', 'Balık Yemi', P.SUNNY, 'paper'),
    Icon('toy_ball', 'shop', 'Oyuncak', P.BERRY, 'plastic'),
    Icon('leash', 'shop', 'Tasma', P.TANGERINE, 'fabric'),

    # upgrades
    Icon('upgrade', 'upgrade', 'Geliştirme', P.MINT, 'plastic'),
    Icon('speed', 'upgrade', 'Hız', P.SKY, 'plastic'),
    Icon('capacity', 'upgrade', 'Kapasite', P.TANGERINE, 'plastic'),
    Icon('income', 'upgrade', 'Gelir', P.SUNNY, 'gold'),
    Icon('staff', 'upgrade', 'Personel', P.GRAPE, 'plastic'),
    Icon('clean', 'upgrade', 'Temizlik', P.SKY, 'plastic'),

    # pets (species marks, not portraits)
    Icon('pet_cat', 'pet', 'Kedi', P.COAT['ginger'], 'fur'),
    Icon('pet_dog', 'pet', 'Köpek', P.COAT['caramel'], 'fur'),
    Icon('pet_rabbit', 'pet', 'Tavşan', P.COAT['cream'], 'fur'),
    Icon('pet_bird', 'pet', 'Kuş', P.COAT['sky'], 'feather'),
    Icon('pet_fish', 'pet', 'Balık', P.COAT['coral'], 'scale'),
    Icon('paw', 'pet', 'Pati', P.TANGERINE, 'plastic'),

    # achievements & meta
    Icon('trophy', 'achievement', 'Kupa', P.SUNNY, 'gold'),
    Icon('medal', 'achievement', 'Madalya', P.TANGERINE, 'metal'),
    Icon('crown', 'achievement', 'Taç', P.SUNNY, 'gold'),
    Icon('badge', 'achievement', 'Rozet', P.SKY, 'metal'),
    Icon('gift', 'achievement', 'Hediye', P.BERRY, 'paper'),

    # system
    Icon('settings', 'system', 'Ayarlar', P.STONE, 'metal'),
    Icon('sound_on', 'system', 'Ses Açık', P.MINT, 'plastic'),
    Icon('sound_off', 'system', 'Ses Kapalı', P.STONE, 'plastic'),
    Icon('close', 'system', 'Kapat', P.DANGER, 'plastic'),
    Icon('check', 'system', 'Onay', P.MINT, 'plastic'),
    Icon('plus', 'system', 'Ekle', P.MINT, 'plastic'),
    Icon('lock', 'system', 'Kilit', P.STONE, 'metal'),
    Icon('info', 'system', 'Bilgi', P.SKY, 'plastic'),
    Icon('ad', 'system', 'Reklam', P.GRAPE, 'plastic'),
]


def icons_of(group):
    return [i for i in ICONS if i.group == group]


ICON_GROUPS = sorted({i.group for i in ICONS})

#: The brief's export ladder. 48 is the smallest legible size for these
#: silhouettes; anything below that needs a different, simpler drawing.
ICON_SIZES = [48, 96, 256, 512]


# ---------------------------------------------------------------------------
# Props
# ---------------------------------------------------------------------------

class Prop:
    __slots__ = ('key', 'name', 'tier', 'material', 'color', 'size')

    def __init__(self, key, name, tier, material, color, size=(1.0, 1.0, 1.0)):
        self.key = key
        self.name = name
        self.tier = tier
        self.material = material
        self.color = color
        self.size = size


PROPS = [
    Prop('shelf_wood', 'Ahşap Raf', 0, 'wood', P.BARK, (1.6, 1.8, 0.5)),
    Prop('cage_small', 'Küçük Kafes', 0, 'metal', P.STONE, (0.8, 0.9, 0.7)),
    Prop('counter_wood', 'Ahşap Tezgah', 0, 'wood', P.COCOA, (1.8, 1.0, 0.7)),
    Prop('food_sack', 'Mama Çuvalı', 0, 'fabric', P.PUTTY, (0.5, 0.6, 0.4)),

    Prop('shelf_glass', 'Cam Vitrin', 1, 'glass', P.SKY_LIGHT, (1.8, 2.0, 0.6)),
    Prop('counter_modern', 'Modern Kasa', 1, 'plastic', P.CREAM, (2.0, 1.1, 0.8)),
    Prop('aquarium_small', 'Küçük Akvaryum', 1, 'glass', P.SKY, (1.2, 0.9, 0.6)),
    Prop('toy_bin', 'Oyuncak Kutusu', 1, 'plastic', P.BERRY, (0.7, 0.6, 0.7)),

    Prop('groom_station', 'Bakım İstasyonu', 2, 'ceramic', P.MINT_LIGHT, (1.4, 1.2, 1.0)),
    Prop('vet_table', 'Veteriner Masası', 2, 'metal', P.CREAM, (1.6, 1.0, 0.9)),
    Prop('aquarium_wall', 'Akvaryum Duvarı', 2, 'glass', P.SKY, (4.0, 2.4, 0.5)),
    Prop('play_tower', 'Tırmanma Kulesi', 2, 'fabric', P.TANGERINE, (1.0, 2.2, 1.0)),

    Prop('bird_dome', 'Kuş Kubbesi', 3, 'glass', P.MINT_LIGHT, (2.6, 3.0, 2.6)),
    Prop('lux_display', 'Lüks Vitrin', 3, 'gem', P.GRAPE_LIGHT, (2.0, 2.4, 0.8)),
    Prop('fountain', 'Çeşme', 3, 'water', P.SKY_LIGHT, (1.6, 1.2, 1.6)),
    Prop('neon_sign', 'Neon Tabela', 3, 'glass', P.BERRY, (2.4, 0.8, 0.2)),
]


def props_of_tier(tier):
    return [p for p in PROPS if p.tier == tier]


# ---------------------------------------------------------------------------
# Shop layouts
# ---------------------------------------------------------------------------

class Place:
    """One placed object inside a shop room.

    `x` and `z` are **normalised** to the room: -0.5 is the left/back edge,
    +0.5 the right/front. The rooms grow with tier (7x5 m up to roughly
    16x12 m), so absolute metres would need a separate hand-authored layout per
    tier and they would drift apart the first time a room size changed.
    Normalised coordinates mean one layout description survives any resize.

    Room depth runs +y toward the back wall in the mesh, so `z = +0.5` is
    against the back wall and `z = -0.5` is the open camera side.
    """

    __slots__ = ('key', 'x', 'z', 'rot')

    def __init__(self, key, x, z, rot=0.0):
        self.key = key
        self.x = x
        self.z = z
        self.rot = rot


#: Prop placement per tier. Kept sparse on purpose — a shop reads as busy from
#: six well-spaced fixtures and as cluttered from twelve, and every extra
#: instance is a draw call on a phone.
LAYOUTS = {
    'small': [
        Place('shelf_wood', -0.30, 0.34, 0),
        Place('shelf_wood', 0.02, 0.34, 0),
        Place('cage_small', 0.32, 0.30, -12),
        Place('counter_wood', -0.24, -0.20, 0),
        Place('food_sack', 0.34, -0.02, 18),
        Place('food_sack', 0.40, -0.10, -8),
    ],
    'modern': [
        Place('shelf_glass', -0.34, 0.36, 0),
        Place('shelf_glass', -0.06, 0.36, 0),
        Place('shelf_wood', 0.24, 0.36, 0),
        Place('counter_modern', -0.26, -0.22, 0),
        Place('aquarium_small', 0.34, 0.06, -20),
        Place('cage_small', 0.36, 0.30, -10),
        Place('toy_bin', 0.06, -0.06, 0),
    ],
    'premium': [
        Place('aquarium_wall', -0.02, 0.42, 0),
        Place('shelf_glass', -0.38, 0.30, 20),
        Place('shelf_glass', 0.38, 0.30, -20),
        Place('counter_modern', -0.28, -0.24, 0),
        Place('groom_station', 0.28, -0.10, -14),
        Place('vet_table', 0.30, 0.10, -10),
        Place('play_tower', -0.10, 0.02, 0),
        Place('toy_bin', 0.04, -0.22, 0),
    ],
    'luxury': [
        Place('aquarium_wall', -0.20, 0.43, 0),
        Place('lux_display', 0.16, 0.40, 0),
        Place('lux_display', 0.34, 0.40, 0),
        Place('bird_dome', -0.36, 0.18, 0),
        Place('fountain', 0.02, 0.10, 0),
        Place('counter_modern', -0.30, -0.26, 0),
        Place('groom_station', 0.32, -0.06, -16),
        Place('play_tower', 0.20, 0.16, 0),
        Place('neon_sign', 0.00, 0.46, 0),
    ],
}

#: Where displayed pets stand, per tier. Fewer than the tier's shelf slots:
#: these are the animals actually rendered in the room, not the inventory
#: count. Twenty skinned meshes on screen is not a mobile budget.
PET_SPOTS = {
    'small':   [(-0.28, 0.22), (0.04, 0.20), (0.30, 0.18)],
    'modern':  [(-0.30, 0.22), (-0.04, 0.20), (0.22, 0.20), (0.36, 0.02)],
    'premium': [(-0.34, 0.16), (-0.12, 0.18), (0.10, 0.16), (0.32, 0.20),
                (-0.02, -0.06)],
    'luxury':  [(-0.34, 0.06), (-0.14, 0.20), (0.08, 0.24), (0.28, 0.24),
                (0.18, -0.04), (-0.06, -0.14)],
}

#: Staff stations: (character role, x, z, facing degrees).
STATIONS = {
    'small':   [('sales', -0.24, -0.30, 180)],
    'modern':  [('sales', -0.26, -0.32, 180), ('cleaner', 0.24, -0.24, 200)],
    'premium': [('sales', -0.28, -0.34, 180), ('groomer', 0.28, -0.20, 210),
                ('cleaner', 0.10, -0.30, 160)],
    'luxury':  [('sales', -0.30, -0.36, 180), ('groomer', 0.32, -0.16, 210),
                ('cleaner', 0.12, -0.32, 160), ('manager', -0.08, -0.06, 190)],
}


def layout(tier_key):
    return LAYOUTS.get(tier_key, [])


def pet_spots(tier_key):
    return PET_SPOTS.get(tier_key, [])


def stations(tier_key):
    return STATIONS.get(tier_key, [])


def room_size(tier):
    """Metres. Mirrors the formula in tools/blender/build_environment.py.

    Duplicated rather than imported because that module only runs inside
    Blender. If one changes the other must too — `qc` asserts they agree.
    """
    k = (tier.slots / 6.0) ** 0.5
    return (7.0 * k, 5.0 * k)


# ---------------------------------------------------------------------------
# Mobile budgets
# ---------------------------------------------------------------------------

#: Hard ceilings enforced by qc.py. These are the numbers the brief specifies,
#: interpreted as *per-LOD0-mesh* triangle counts rather than per-scene, and
#: they are checked at export rather than trusted.
BUDGET = {
    'pet':        dict(tris=(5_000, 12_000), tex=1024, glb_kb=900),
    'character':  dict(tris=(6_000, 15_000), tex=1024, glb_kb=1_200),
    'prop':       dict(tris=(500, 4_000), tex=512, glb_kb=400),
    'environment': dict(tris=(3_000, 20_000), tex=1024, glb_kb=2_000),
}

#: Screen-space ratios at which each LOD takes over. LOD2 is a billboard-grade
#: silhouette; anything further than that is culled.
LOD_RATIOS = [1.0, 0.45, 0.18]
LOD_DECIMATE = [1.0, 0.45, 0.18]


def summary():
    """One-line inventory, printed by the orchestrator before a build."""
    return (f'{len(TIERS)} tiers, {len(PETS)} pets ({len(SPECIES)} species), '
            f'{len(CHARACTERS)} characters, {len(ICONS)} icons '
            f'x{len(ICON_SIZES)} sizes, {len(PROPS)} props')
