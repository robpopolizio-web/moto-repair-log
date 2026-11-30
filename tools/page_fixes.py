"""Corrections to which records belong on which page, and pages that cover more than one kind of bike.

The catalogue matches records to bikes by name, and some names are wrong or too vague. Fix them here, not in
catalog.sqlite, so a rebuild doesn't undo the fix. Checked on 2026-11-30 against the names in model_trims and the web.
"""

# (make, inspection key) -> the page its inspections belong on. None: too vague or too few to place, so left out.
MOVE_KEYS = {
    # the Tiger 110 page also held Tridents, Daytonas, Trophies and smaller Triumphs
    ("TRIUMPH", "T150|750"): "/triumph/trident-t150/", ("TRIUMPH", "T150|1000"): "/triumph/trident-t150/",
    ("TRIUMPH", "T150T|750"): "/triumph/trident-t150/", ("TRIUMPH", "T160|970"): "/triumph/trident-t160/",
    ("TRIUMPH", "T110|750"): "/triumph/tiger-110-t110/", ("TRIUMPH", "T595|960"): "/triumph/daytona-t595/",
    ("TRIUMPH", "T309|880"): "/triumph/trophy-900/",          # 122 of the 147 that name a model are Trophies
    ("TRIUMPH", "T90|500"): "/triumph/tiger-90-t90/", ("TRIUMPH", "T20|250"): "/triumph/tiger-cub-t20/",
    **{("TRIUMPH", k): None for k in ("T25SS|250", "T25T|250", "T25|250", "T25|500", "T500|500", "T650|650", "T6|650", "T|650", "T|500")},
    # inspectors write the ZX-10R as "ZX-10R", but it was matched to the plain "Ninja" name
    ("KAWASAKI", "ZX-10R|1000"): "/kawasaki/ninja-zx-10r/",
    ("KTM", "1050ADVENTURE|1050"): "/ktm/1050-adventure/",    # the rest of this page is written "10 50"
}
# recalls on the wrong page: (source, campaign, wrong page) -> right page, or None if it's already there or can't be placed
MOVE_RECALLS = {
    ("Transport Canada", "1997243", "/triumph/tiger-110-t110/"): "/triumph/speed-triple-t509/",
    ("DVSA", "RM/97/008", "/triumph/tiger-110-t110/"): "/triumph/speed-triple-t509/",
    ("EU Safety Gate", "A12/0790/16", "/triumph/tiger-110-t110/"): None,
    ("EU Safety Gate", "0996/11", "/triumph/tiger-110-t110/"): None,      # already on the Tiger 800 page
}
ENGINE = {"/triumph/daytona-t595/": 960, "/kawasaki/ninja/": 600}         # engine size, where the catalogue has none or a wrong one

# Pages whose records cover different kinds of bike. They have a type and are listed on its page, but they're never
# ranked or named as a top pick, because one score can't stand for several different bikes.
MIXED = {
    "/bmw/r-series-unspecified/": "BMW R-series bikes whose exact model wasn't recorded. They include the R 1200 GS adventure bike and the R 1200 RT tourer",
    "/bmw/k-series-unspecified/": "BMW K-series bikes whose exact model wasn't recorded. They include big tourers and sport tourers",
    "/bmw/r-1100/": "R 1100 bikes whose exact version wasn't recorded. They include the R 1100 RT tourer and the R 1100 GS adventure bike",
    "/bmw/r-850/": "R 850 bikes whose exact version wasn't recorded. They include the R 850 R, which has no fairing, the RT tourer, the GS adventure bike and the C cruiser",
    "/bmw/r-80/": "R 80 bikes, usually without their exact version. They include standard bikes, RT tourers and G/S adventure bikes",
    "/bmw/r-100/": "R 100 bikes, usually without their exact version. They include standard bikes, the RS sport tourer and the RT tourer",
    "/bmw/k-100/": "K 100 bikes, usually without their exact version. They include the standard bike, the RS sport tourer, and the RT and LT tourers",
    "/bmw/k-75/": "K 75 bikes, usually without their exact version. They include the standard bike, the C, the S and the RT tourer",
    "/bmw/f-800-unspecified/": "BMW F-series bikes of about 800 cc whose exact model wasn't recorded. They include GS adventure bikes, the F 800 R and sport tourers",
    "/bmw/f-650-unspecified/": "BMW F-series bikes of about 650 cc whose exact model wasn't recorded. They include the F 650 GS and the F 650 CS road bike",
    "/bmw/g-650-unspecified/": "BMW G-series bikes of about 650 cc whose exact model wasn't recorded. They include the G 650 GS and the lighter G 650 X models",
    "/ducati/750-unspecified/": "Ducatis recorded only as \"750\" and several named 750s, mostly the 750 SS sports bike",
    "/ducati/600-unspecified/": "Ducatis recorded only as \"600\", plus the 600 SS sports bike and the Monster 600",
    "/harley-davidson/1340-evolution-unspecified/": "Harley-Davidsons recorded by their 1340 Evolution engine, or just as \"Custom\". The exact model usually wasn't recorded",
    "/harley-davidson/eagle-unspecified/": "several of Harley-Davidson's special Screamin' Eagle models, including touring bikes and a Softail",
    "/honda/125-unspecified/": "Hondas recorded without a full model name. About three quarters are the Honda @125 scooter",
    "/honda/250-unspecified/": "Hondas recorded without a full model name. The ones that can be identified include the CB250N, CB250RS and Hornet 250",
    "/honda/400-unspecified/": "Hondas recorded without a full model name. Many are the 1970s Honda 400 Four",
    "/honda/600-unspecified/": "Hondas recorded without a full model name. Most that can be identified are sports bikes, but some are Hornets and Transalps",
    "/honda/750-unspecified/": "Hondas recorded without a full model name. Many are the Honda 750 Four",
    "/indian/dark-horse-unspecified/": "Dark Horse models whose exact version wasn't recorded. They can include the Chief Dark Horse cruiser and the Chieftain Dark Horse bagger",
    "/kawasaki/ninja/": "Kawasakis recorded only as \"Ninja\", from 250 to 1,200 cc. The ZX-10R has its own page",
    "/ktm/125-unspecified/": "125 cc KTMs, often recorded without a model name. They include the 125 Duke road bike and the 125 EXC off-road bike",
    "/ktm/lc8-unspecified/": "KTMs recorded by their LC8 engine, usually without the model. Their engine size and years mostly match the 950 Adventure",
    "/moto-guzzi/750-unspecified/": "Moto Guzzis recorded mostly as \"750\". They include the Nevada cruiser, the 750 S and other road bikes",
    "/qingqi/qm125/": "several 125 cc bikes with the QM125 code, including road bikes, trail bikes and scooters",
    "/montesa/cota-4rt-315r/": "two trials bikes, the Cota 4RT and the older Cota 315R, plus a few earlier Cotas. Inspection records don't always say which",
}


def cover_note(url):
    if url not in MIXED:
        return ""
    return (f"**This page covers more than one bike.** It has records for {MIXED[url]}. "
            "The figures are an average, so a specific version may be more or less reliable. That's why this page isn't in the bike type rankings.")
