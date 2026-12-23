"""The settings and lists of the catalog import tool (catalog_build.py).

Every value here is named in the rebuild proposal, docs/open/catalog-rebuild.md,
section 3.7, with the date the owner accepted it. Change a value here, not in
the tool, and rebuild.
"""

# CR12: a line is played enough when, in master games or in online games
# without bullet, its count reaches this share of the typical count for its
# number of own moves (accepted 2026-12-08).
PLAYED_SHARE = 0.05
# The same for a line whose name carries a word of JOKE_NAMES (accepted 2026-12-08).
JOKE_SHARE = 0.10
# A line with fewer own moves is short: extended when played enough, else dropped.
SHORT_OWN_MOVES = 5
# Typical counts pool lines of this many own moves or more.
TYPICAL_POOL_FROM = 12

# CR13, the hybrid extension (owner's choice of 2026-12-01).
EXTEND_FLOOR_OWN_MOVES = 5      # grow to this many own moves first
EXTEND_MIN_GAMES = 10           # below the floor, stop where fewer master games reach the position
EXTEND_PAST_FLOOR_GAMES = 50    # past the floor, continue only from this many master games
EXTEND_TOP_SHARE = 0.5          # past the floor, the player's most-played move needs this share
EXTEND_CAP_OWN_MOVES = 10       # never extend past this many own moves

# Joke names and modern novelty coinages rather than established theory,
# matched on the parts of a line's name between ": " and ", " (accepted as
# it is on 2026-12-08). The same list as the rebuild analysis's classify.py.
JOKE_NAMES = frozenset({
    "Apocalypse Attack", "Hillbilly Attack", "Scorpion-Horus Gambit", "Scorpion-Grob Gambit", "Spike Variation",
    "Martian Gambit", "Alien Gambit", "Sodium Attack", "Monkey's Bum", "The Goblin", "Tarzan Attack",
    "Thunderbunny Variation", "Wuss Variation", "Horny Defense", "Mad Dog Attack", "Swiss Cheese Variation",
    "Nescafe Frappe Attack", "Kitchener Folly", "Fingerslip Variation", "Kahiko-Hula Gambit", "Keoni-Hiva Gambit",
    "Ekolu Variation", "Akahi Variation", "Alua Variation", "Regina-Nu Gambit", "Orthoschnapp Gambit",
    "Lusophobe Variation", "Gaw-Paw Variation", "Godiva Variation", "Duchamp Variation", "Celadon Variation",
    "Plasma Variation", "Hollywood Variation", "Dunworthy Variation", "Melbourne Shuffle Variation",
    "Inner Doll Defense", "Christiansen's Dream", "Long Whip", "Long Whip Defense", "Snake Variation",
    "Wasp Variation", "Horsefly Gambit", "Lion's Cave", "Pickler Gambit", "Prickly Pawn Pass System",
    "Amar Opening", "Ware Opening", "Ware Gambit", "Barnes Opening", "Grob Opening", "Grob Gambit",
    "Zaire Defense", "Kádas Opening", "Kádas Gambit", "Wayward Queen Attack", "Siroccopteryx",
    "Siroccopteryx Variation", "Quetzalcoatlus", "Quetzalcoatlus Gambit", "Rhamphorhynchus",
    "Rhamphorhynchus Variation", "Austriadactylus Western", "Bogolubovia", "Pteranodon", "Benoni Pteranodon",
    "Queen Pteranodon", "Benoni Quetzalcoatlus", "Raptor Variation",
})

# Sides of the families whose every line the length filter had removed, for a source made with --from-list:
# the hand labels of the historical classifier (docs/topics/catalog-data/provenance.md, "Side of a family").
# A family named "Defense" is Black by catalog decision 1 and needs no entry.
RESTORED_FAMILY_SIDES = {
    "Amazon Attack": "white", "Anderssen's Opening": "white", "Basque Opening": "white",
    "Bongcloud Attack": "white", "Canard Opening": "white", "Clemenz Opening": "white",
    "Creepy Crawly Formation": "white", "English Orangutan": "white", "Global Opening": "white",
    "Irish Gambit": "white", "King's Knight Opening": "white", "Mieses Opening": "white",
    "Paleface Attack": "white", "Portuguese Opening": "white", "Rapport-Jobava System": "white",
    "Saragossa Opening": "white", "Valencia Opening": "white", "Yusupov-Rubinstein System": "white",
    "Duras Gambit": "black", "Lasker Simul Special": "black", "Queen's Indian Accelerated": "black",
    "Slav Indian": "black",
}

# The Lichess opening explorer, for refreshing the counts files.
MASTERS_URL = "https://explorer.lichess.ovh/masters?topGames=0&moves=5&play="
ONLINE_URL = ("https://explorer.lichess.ovh/lichess?variant=standard"
              "&speeds=blitz,rapid,classical,correspondence&topGames=0&recentGames=0&moves=5&play=")
