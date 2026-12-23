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

# Sides of the families whose every line the length filter had removed (accepted by the owner on 2026-12-23):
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

# Lines of the whole opening list that the owner dropped on 2026-12-23, after reading the candidate's new
# lines: each no longer plays the move it is named after. CR4 cut that move, the opponent's last stored one,
# CR13 grew the line along another, and the same move does not come later. A list, not a rule: the 55 lines
# of today's catalog whose last stored move changed stay. line_id: (name, stored moves) as reviewed.
OWNER_DROPPED_LINES = {
    31: ("Grob Opening: London Defense", "g2g4 e7e5 h2h3 b8c6"),
    113: ("Van Geet Opening: Hulsemann Gambit", "b1c3 e7e5 e2e3 d7d5 d1h5 c8e6"),
    128: ("Van Geet Opening: Sleipnir Gambit", "b1c3 d7d5 e2e3 e7e5 d2d4 f8b4"),
    162: ("Bird Opening: Double Duck Formation", "f2f4 f7f5 d2d4 d7d5"),
    181: ("Bird Opening: Lasker Variation", "f2f4 d7d5 g1f3 g8f6 e2e3 c7c5"),
    216: ("Zukertort Opening: Wade Defense", "g1f3 d7d6 e2e4 c8g4"),
    244: ("Hungarian Opening: Wiedenhagen-Beta Gambit", "g2g3 d7d5 g1f3 g7g5"),
    278: ("Réti Opening: Réti Gambit, Keres Variation", "g1f3 d7d5 c2c4 d5c4 e2e3 c8e6"),
    400: ("English Opening: King's English Variation, Keres Defense", "c2c4 e7e5 b1c3 d7d6 g2g3 c7c6"),
    403: ("English Opening: King's English Variation, Smyslov Defense", "c2c4 e7e5 b1c3 d7d6 g1f3 c8g4"),
    507: ("Englund Gambit Declined: Reversed Brooklyn", "d2d4 e7e5 g1f3 e5e4 f3g1"),
    522: ("Kangaroo Defense: Keres Defense, Transpositional Variation", "d2d4 e7e6 c2c4 f8b4 b1c3"),
    531: ("Polish Defense: Spassky Gambit Accepted", "d2d4 b7b5 e2e4 c8b7 f1b5"),
    539: ("Queen's Pawn Game: Anglo-Slav Opening", "d2d4 c7c6 c2c4 d7d6"),
    564: ("Benoni Defense: Benoni-Staunton Gambit", "d2d4 c7c5 d4d5 f7f5 e2e4"),
    566: ("Benoni Defense: French Benoni", "e2e4 e7e6 d2d4 c7c5 d4d5"),
    587: ("Indian Defense: Gedult Attack", "d2d4 g8f6 f2f3 d7d5 g2g4"),
    605: ("Trompowsky Attack: Borg Variation", "d2d4 g8f6 c1g5 f6e4 g5f4 g7g5"),
    618: ("Indian Defense: London System", "d2d4 g8f6 g1f3 e7e6 c1f4"),
    759: ("Dutch Defense: Kingfisher Gambit", "d2d4 f7f5 b1c3 d7d5 e2e4"),
    769: ("Dutch Defense: Senechaud Gambit", "d2d4 f7f5 c1f4 e7e6 g2g4"),
    770: ("Dutch Defense: Spielmann Gambit", "d2d4 f7f5 b1c3 g8f6 g2g4"),
    952: ("Van Geet Opening: Grünfeld Defense", "e2e4 d7d5 b1c3 d5e4 c3e4 e7e5"),
    1055: ("King's Pawn Game: Maróczy Defense", "e2e4 d7d6 d2d4 e7e5"),
    1824: ("King's Pawn Game: Bavarian Gambit", "e2e4 e7e5 c2c4 d7d5"),
    1827: ("King's Pawn Game: Clam Variation, Radisch Gambit", "e2e4 e7e5 d2d3 g8f6 f2f4 f8c5"),
    1836: ("King's Pawn Game: Philidor Gambit", "e2e4 e7e5 d2d4 d7d6 d4e5 c8d7"),
    1935: ("Vienna Game: Philidor Countergambit", "e2e4 e7e5 b1c3 b8c6 d2d4 f7f5"),
    1984: ("King's Gambit Declined: Mafia Defense", "e2e4 c7c5 f2f4 e7e5"),
    1998: ("King's Gambit Declined: Soller-Zilbermints Gambit", "e2e4 e7e5 f2f4 f7f6 f4e5 b8c6"),
    2168: ("King's Pawn Game: Busch-Gass Gambit, Chiodini Gambit", "e2e4 e7e5 g1f3 f8c5 f3e5 b8c6"),
    2172: ("King's Pawn Game: Gunderam Defense, Gunderam Gambit", "e2e4 e7e5 g1f3 d8e7 f1c4 f7f5"),
    2917: ("Queen's Pawn Game: Chigorin Variation, Fianchetto Defense", "d2d4 g7g6 g1f3 f8g7 b1c3 d7d5"),
    2923: ("Queen's Pawn Game: Levitsky Attack, Welling Variation", "d2d4 d7d5 c1g5 c8g4"),
    2957: ("Queen's Pawn Game: Zilbermints Countergambit", "d2d4 d7d5 g1f3 g8f6 c2c4 b7b5"),
    3002: ("Queen's Gambit Declined: Marshall Defense, Tan Gambit", "d2d4 d7d5 c2c4 g8f6 c4d5 c7c6"),
    3159: ("Queen's Gambit Declined: Alapin Variation", "d2d4 e7e6 c2c4 b7b6 b1c3 d7d5"),
}

# The Lichess opening explorer, for refreshing the counts files.
MASTERS_URL = "https://explorer.lichess.ovh/masters?topGames=0&moves=5&play="
ONLINE_URL = ("https://explorer.lichess.ovh/lichess?variant=standard"
              "&speeds=blitz,rapid,classical,correspondence&topGames=0&recentGames=0&moves=5&play=")
