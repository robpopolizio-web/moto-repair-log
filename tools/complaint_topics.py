"""Sorts owner complaints by the part they're about, for the /problems/ pages and the brand pages.

A complaint only counts when its text describes the part failing. Simply mentioning it ("I pulled the
clutch in") isn't enough. On 2026-11-30 random samples of 40 complaints per topic were read by hand: at
least 37 of every 40 were right for each topic (clutch 37, battery 37, brakes 37, fuel 39). After a
change to the patterns, read a fresh sample and update those figures here and on the methodology page.

Complaints are unchecked reports. They're never shown as confirmed faults, and raw counts are never used
to rank bikes, because popular bikes always have more.
"""
import re

FAIL=r"(fail\w*|broke\w*|break(s|ing)?\b|snap\w*|slip\w*|defect\w*|leak\w*|replac\w*|worn|wore|faulty|stuck|stick\w*|burn\w*|disintegrat\w*|explod\w*|shear\w*|crack\w*|malfunction\w*|bad\b|problems?|issues?|went out|goes out|gave out|seiz\w*|drag\w*|grab\w*|chatter\w*|rattl\w*|recall\w*)"
FAIL2=FAIL.replace("|leak\\w*","")
NOT=r"(not|n't|never|unable to|fail(s|ed|ing|ure)? to|refus\w+ to|cannot|won.?t|wouldn.?t|doesn.?t|didn.?t|can.?t)"
W=lambda a,b,n=45:rf"({a})[^.;]{{0,{n}}}?({b})|({b})[^.;]{{0,{n}}}?({a})"
T={
 'clutch':[
   rf"\bclutch\W+(cable|slave|master|basket|hub|plates?|pack|springs?|hose|line|push ?rod|bearing|housing|discs?|disks?|assembly|system|hydraulics?|fluid|rod|actuator|master unit)\b[^.;]{{0,50}}?{FAIL}",
   rf"{FAIL}\W+(\w+\W+){{0,3}}clutch\W+(cable|slave|master|basket|hub|plates?|pack|springs?|hose|line|push ?rod|bearing|housing|discs?|disks?|assembly|system|fluid|actuator)\b",
   rf"\bclutch\b\W+(\w+\W+){{0,2}}?(fail\w*|slip\w*|broke|went out|gave out|goes out|stuck|sticks|drags?|dragging|grabs?|grabby|chatter\w*|burn\w*|rattl\w*|is bad|was bad|is defective|malfunction\w*)\b",
   rf"\b(bad|faulty|defective|failed|broken|slipping|sticking|dragging|burn(ed|t)( out)?|failing)\W+(\w+\W+)?clutch\b",
   rf"\bclutch\b[^.;]{{0,40}}?{NOT}\W+(\w+\W+){{0,2}}?(fully |completely )?(dis)?engag\w*|\bclutch\b[^.;]{{0,30}}?{NOT}\W+(\w+\W+){{0,2}}?(release|work)\w*",
   rf"\bclutch (problems?|issues?|failure|defect|slippage|drag)\b|\breplac(e|ed|ing|ement)\W+(of\W+)?(the\W+|my\W+|entire\W+)*clutch\b(?!\W+lever)"],
 'fuel':[
   rf"\bfuel\W+pump\b[^.;]{{0,60}}?{FAIL}|{FAIL}[^.;]{{0,40}}?\bfuel\W+pump\b",
   rf"\b(fuel|gas|gasoline|petrol)\b\W+(\w+\W+){{0,4}}?(leak\w*|spray\w*|spill\w*|pour\w*|drip\w*)|\b(leak\w*|spray\w*|drip\w*|spew\w*)\W+(\w+\W+){{0,3}}?(fuel|gas|gasoline|petrol)\b",
   rf"\bfuel\W+(line|hose|tank|injector|injection|filter|rail|regulator|valve|petcock|connector|fitting|strip|gauge|sender|sensor|cap|controller|system|level)s?\b[^.;]{{0,45}}?{FAIL}|{FAIL}\W+(\w+\W+){{0,3}}fuel\W+(line|hose|tank|injector|filter|strip|gauge|sender|sensor|connector|fitting|regulator|controller|system)s?\b",
   rf"\bgas\W+tank\b[^.;]{{0,40}}?(leak\w*|crack\w*|split\w*|rust\w*|fail\w*|seam)",
   rf"\b(carburet\w*|carbs?|injectors?|petcock)\b[^.;]{{0,45}}?(fail\w*|leak\w*|clog\w*|stuck|stick\w*|defect\w*|faulty|flood\w*|overflow\w*|icing\b)"],
 'battery':[
   rf"\bbatter(y|ies)\b[ \'/-]+(\w+[ \'/-]+){{0,3}}?(drain\w*|dead|died|dies|dying|fail\w*|explod\w*|melt\w*|overcharg\w*|boil\w*|leak\w*|swell\w*|swollen|short\w*|overheat\w*|caught|would not|wouldn.?t|won.?t|not charg\w*|not hold\w*|discharg\w*)",
   rf"\b(dead|drain(s|ed|ing)?|bad|faulty|defective|failed|failing|overcharg\w*)\W+(\w+\W+){{0,2}}?batter(y|ies)\b",
   rf"\bbattery\W+(cables?|terminals?|connections?|leads?|posts?|wires?|ground|tender lead)\b[^.;]{{0,60}}?(loose\w*|broke\w*|fail\w*|corro\w*|short\w*|melt\w*|chaf\w*|rub\w*|came off|fell off|defect\w*|disconnect\w*|arc\w*|recall\w*|pinch\w*)|\b(loose|broken|corroded|chafed|shorted|melted)\W+(\w+\W+){{0,2}}battery\W+(cable|terminal|connection|lead|post|wire)",
   rf"\b(stator|alternator|generator|rectifier|voltage\W+regulator|regulator\W*/?\W*rectifier|charging\W+(system|coil|circuit))\b[^.;]{{0,60}}?{FAIL}|{FAIL2}[^.;]{{0,40}}?\b(stator|alternator|rectifier|voltage\W+regulator|charging\W+system)\b",
   rf"\b(not|stopped|stops|isn.?t|wasn.?t)\W+charging\b|\bparasitic\b"],
 'brakes':[
   rf"\b(front|rear|abs)?\W?brakes?\b\W+(\w+\W+){{0,3}}?(fail\w*|went out|gave out|did not work|didn.?t work|don.?t work|do not work|not work\w*|lock(s|ed)?\W?up|locking up|locked|seiz\w*|drag\w*|stuck|stick\w*|grab\w*|fade\w*|fading|puls\w*|squeal\w*|spong\w*|soft|mushy|malfunction\w*|defect\w*|leak\w*|would not|wouldn.?t)",
   rf"\b(failed|failing|failure of( the)?|faulty|defective|bad|spongy|soft|mushy|sticking|dragging|no|lost|loss of|losing|complete loss of)\W+(\w+\W+)?(front\W+|rear\W+)?(brakes?|braking)\b(?!\W+(light|lamp|was applied))",
   rf"\bbrake\W+(failure|problem|issue|fade|defect|malfunction)s?\b",
   rf"\b(brake\W+)?(master\W+cylinder|caliper|brake\W+(rotor|disc|disk|line|hose|pad|fluid|pedal|lever|switch(?!)|system|pump|booster|servo|piston))s?\b[^.;]{{0,45}}?{FAIL}|\b(warped|cracked|defective|faulty|leaking|bad)\W+(\w+\W+){{0,2}}?(rotors?|brake\W+(disc|rotor|line|hose)s?|calipers?|master\W+cylinder)\b",
   rf"\babs\b\W+(\w+\W+){{0,4}}?(fail\w*|malfunction\w*|light (came|is|was)|stopped|not work\w*|module|pump|unit|modulator|defect\w*|fault\w*)"]}
T = {k: [re.compile(x, re.I) for x in v] for k, v in T.items()}
TOPICS = tuple(T)
ELECTRIC = {"Zero", "LiveWire", "Energica", "Brammo", "Sondors", "Arcimoto"}   # their "battery" is the motor's battery

# same words, different part: taken out before matching
STRIP=[(re.compile(r"\bclutch\W+(safety\W+|interlock\W+)?switch(es)?|\bdual.?clutch|\bclutch\W+cover|\bclutch\W+cable\W+(contact\w*|rub\w*)",re.I),"other part"),
       (re.compile(r"\b(stator|alternator)\W+cover",re.I),"side cover"),
       (re.compile(r"\b(starter|one.?way|sprag|start)\W+clutch(es)?\b",re.I),"starter drive"),
       (re.compile(r"\bclutch\W+master\W+cylinder",re.I),"clutch master unit"),
       (re.compile(r"\b(brake|tail|stop|rear)\W*/?\W*(brake\W+)?(light|lamp|bulb)s?(\W+(switch|bulb))?|\b(front|rear)?\W?brake\W+(light\W+)?switch(es)?",re.I)," lightpart "),
       (re.compile(r"\bbattery\W+packs?\b",re.I),"traction pack")]


def clean(text):
    d = re.sub(r"\s+", " ", text or "")
    for rx, rep in STRIP:
        d = rx.sub(rep, d)
    return d


def classify(text, make=None):
    """The topics this complaint is about (a complaint can be about more than one)."""
    d = clean(text)
    return {k for k, rxs in T.items() if not (k == "battery" and make in ELECTRIC) and any(x.search(d) for x in rxs)}


# What owners say went wrong. A complaint can match more than one, so shares don't add up to 100%.
SIGNS = {
    "clutch": [
        ("Won't release, or drags and creeps forward", r"clutch[^.;]{0,60}(not|n't|fail\w*|unable|incomplete\w*|partial\w*)[^.;]{0,30}(dis-? ?engag|releas)|(not|n't|fail\w*|unable|incomplete\w*|partial\w*)[^.;]{0,30}(dis-? ?engag|releas)\w*[^.;]{0,30}clutch|clutch\W+drag|(creep|lunge|lurch)\w*[^.;]{0,40}(forward|neutral|clutch)|clutch[^.;]{0,80}(creep|lunge|lurch|surg)"),
        ("Cable frays, snaps or fails", r"clutch\W+cable[^.;]{0,60}(snap|broke|break|fray|fail|replac|worn|stretch)|(snapped|broken|frayed)\W+(\w+\W+){0,2}clutch\W+cable"),
        ("Hydraulic leak or failure", r"slave|master unit|clutch fluid|hydraulic\W+clutch|clutch\W+(hydraulic|actuator)|actuator"),
        ("Slips or burns out", r"\bslip(s|ped|ping|page)?\b|burn(t|ed|s|ing)?\W+(out|up)|clutch\W+(\w+\W+)?burn"),
        ("Basket, hub or springs break", r"basket|clutch\W+hub|\bhub\b|clutch\W+springs?|rivet"),
        ("Grabs, judders or chatters", r"\bgrab|chatter|judder|shudder|jerk"),
        ("Hard to shift or find neutral", r"(find|get|into|in to|locate)\W+(\w+\W+){0,2}neutral|hard\W+to\W+shift|difficult\w*\W+(to\W+)?shift|(not|n't|unable to)\W+(\w+\W+){0,2}(shift|change gear)"),
    ],
    "fuel": [
        ("Fuel leaks", r"leak|drip|spray|spew|pour|spill"),
        ("Fuel pump fails", r"fuel\W+pump[^.;]{0,70}(fail|replac|defect|faulty|bad|broke|stop|crack|quit|malfunction|recall)|(fail\w*|faulty|defective|bad)\W+(\w+\W+){0,2}fuel\W+pump"),
        ("Engine stalls or cuts out", r"\bstall|shut(s|ting)?\W+(off|down)|cut(s|ting)?\W+(out|off)|\bdies\b|\bdied\b|quit(s)?\W+running|lost?\W+(all\W+)?power|loss\W+of\W+power"),
        ("Tank cracks, swells or rusts", r"tank[^.;]{0,60}(crack|split|swell|swollen|expand|deform|rust|corro|seam|weld|warp|bulg)|(crack|split|swollen|expand|deform|rust)\w*[^.;]{0,30}tank"),
        ("Gauge, sender or fuel strip fails", r"fuel\W+(gauge|strip|sender|level|indicator|sensor)"),
        ("Hose, connector or fitting breaks", r"(quick\W+(disconnect|release|connect)\w*|fuel\W+(line|hose|rail|fitting|connector)s?|coupling|flange)[^.;]{0,60}(broke|break|crack|fail|leak|split|came|snap|replac|pop)"),
        ("Injector or carburettor fault", r"injector|carburet|\bcarbs?\b|fuel\W+injection"),
    ],
    "battery": [
        ("Stator or alternator fails", r"\bstator|\balternator|generator|magneto|charging\W+coil"),
        ("Regulator or rectifier fails", r"rectifier|voltage\W+regulator|\bregulator"),
        ("Battery goes flat or won't hold charge", r"batter(y|ies)[^.;]{0,40}(dead|drain|died|dies|discharg|not\W+hold|n.t\W+hold|not\W+charg|flat|deplet)|(dead|drain\w*)\W+(\w+\W+){0,2}battery|not\W+charging"),
        ("Battery leaks acid, swells or melts", r"batter(y|ies)[^.;]{0,60}(leak|acid|explod|melt|boil|swell|swollen|burst)|acid"),
        ("Engine stalls or cuts out", r"\bstall|shut(s|ting)?\W+(off|down)|cut(s|ting)?\W+(out|off)|lost?\W+(all\W+)?power|loss\W+of\W+power|\bdied\b|\bdies\b"),
        ("Burnt or melted wiring and connectors", r"(wir|harness|connector|plug|terminal)\w*[^.;]{0,50}(melt|burn|fried|short|smok|overheat)|(melt|burn|fried|short)\w*[^.;]{0,30}(wir|harness|connector|plug)"),
        ("Loose or broken battery cable or terminal", r"battery\W+(cable|terminal|connection|lead|post|bolt)|(loose|broke\w*)[^.;]{0,30}(battery|ground)\W+(cable|terminal|wire|bolt)"),
    ],
    "brakes": [
        ("Brakes fail or barely slow the bike", r"brak(e|es|ing)\b(?!\W+(warning|failure light))[^.;]{0,40}(fail|not\W+work|n.t\W+work|went\W+out|no\W+(pressure|effect))|\bno\W+(front\W+|rear\W+)?brakes\b|loss\W+of\W+(\w+\W+)?brak|lost\W+(\w+\W+){0,2}brak"),
        ("ABS unit or warning light fault", r"\babs\b|anti-?lock"),
        ("Master cylinder fault", r"master\W+cylinder"),
        ("Brakes lock up, stick or drag", r"lock(s|ed|ing)?\W*up|\blocked\b|seiz|\bdrag|\bstuck\b|stick(s|ing)?\b|not\W+release"),
        ("Fluid, hose or line leaks", r"(fluid|hose|line|caliper|cylinder)[^.;]{0,40}leak|leak\w*[^.;]{0,40}(brake|fluid|caliper)|loss\W+of\W+(brake\W+)?fluid"),
        ("Soft, spongy or travelling lever or pedal", r"spong|\bsoft\b|mushy|(lever|pedal)[^.;]{0,50}(bar|grip|floor|bottom|travel|no\W+(pressure|resistance))|pump(ed|ing)?\W+(the\W+)?(brake|lever|pedal)"),
        ("Warped, cracked or pulsing disc", r"puls|warp|(rotor|brake\W+dis[ck])s?[^.;]{0,50}(crack|warp|fail|worn|replac|defect)"),
    ],
}
SIGNS = {k: [(lab, re.compile(x, re.I)) for lab, x in v] for k, v in SIGNS.items()}


def signs(topic, text):
    d = clean(text)
    return [lab for lab, rx in SIGNS[topic] if rx.search(d)]
