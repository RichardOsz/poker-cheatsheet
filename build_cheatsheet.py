#!/usr/bin/env python3
import math
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor, white, black
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                TableStyle, PageBreak, KeepTogether, HRFlowable)

OUT = "holdem_poker_math_cheatsheet.pdf"
W, H = A4

NAVY = HexColor("#14213D")
TEAL = HexColor("#0F766E")
TEAL_L = HexColor("#CCFBF1")
GOLD = HexColor("#B45309")
GOLD_L = HexColor("#FEF3C7")
RED = HexColor("#991B1B")
RED_L = HexColor("#FEE2E2")
GREY_L = HexColor("#F1F5F9")
GREY_M = HexColor("#E2E8F0")
GREY_T = HexColor("#475569")
GREEN_L = HexColor("#DCFCE7")
BLUE_L = HexColor("#DBEAFE")

def st(name, **kw):
    base = dict(name=name, fontName="Helvetica", fontSize=8.2, leading=10.6,
                textColor=HexColor("#111827"), alignment=TA_LEFT, spaceAfter=4)
    base.update(kw)
    return ParagraphStyle(**base)

S = {
 "title": st("title", fontName="Helvetica-Bold", fontSize=24, leading=26, textColor=white, spaceAfter=2),
 "subtitle": st("subtitle", fontSize=10, leading=12, textColor=HexColor("#BFDBFE"), spaceAfter=0),
 "h1": st("h1", fontName="Helvetica-Bold", fontSize=13, leading=15, textColor=NAVY, spaceBefore=2, spaceAfter=6),
 "h2": st("h2", fontName="Helvetica-Bold", fontSize=10, leading=12, textColor=NAVY, spaceBefore=5, spaceAfter=2),
 "h3": st("h3", fontName="Helvetica-Bold", fontSize=9.5, leading=12, textColor=TEAL, spaceBefore=4, spaceAfter=2),
 "body": st("body", fontSize=8.2, leading=10.6, spaceAfter=5),
 "small": st("small", fontSize=7.4, leading=9.8, textColor=GREY_T, spaceAfter=2),
 "tiny": st("tiny", fontSize=7.5, leading=10, textColor=GREY_T, spaceAfter=3),
 "cell": st("cell", fontSize=7.9, leading=10, spaceAfter=0),
 "cellc": st("cellc", fontSize=7.9, leading=10, alignment=TA_CENTER, spaceAfter=0),
 "cellb": st("cellb", fontName="Helvetica-Bold", fontSize=7.9, leading=10, spaceAfter=0),
 "cellbc": st("cellbc", fontName="Helvetica-Bold", fontSize=7.9, leading=10, alignment=TA_CENTER, spaceAfter=0),
 "head": st("head", fontName="Helvetica-Bold", fontSize=7.9, leading=10, textColor=white, alignment=TA_CENTER, spaceAfter=0),
 "headl": st("headl", fontName="Helvetica-Bold", fontSize=7.9, leading=10, textColor=white, spaceAfter=0),
 "formula": st("formula", fontName="Helvetica-Bold", fontSize=8.6, leading=11, textColor=NAVY, alignment=TA_CENTER, spaceAfter=2),
 "callout": st("callout", fontSize=8.2, leading=10.6, spaceAfter=2),
}

def P(text, style="body"): return Paragraph(text, S[style])
def C(text, style="cellc"): return Paragraph(text, S[style])

def styled_table(data, widths, header_color=NAVY, zebra=True, align="CENTER"):
    t = Table(data, colWidths=widths, repeatRows=1)
    cmds = [
        ("BACKGROUND", (0,0), (-1,0), header_color),
        ("TEXTCOLOR", (0,0), (-1,0), white),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("GRID", (0,0), (-1,-1), 0.5, HexColor("#CBD5E1")),
        ("TOPPADDING", (0,0), (-1,-1), 2.5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 2.5),
        ("LEFTPADDING", (0,0), (-1,-1), 6),
        ("RIGHTPADDING", (0,0), (-1,-1), 6),
        ("ALIGN", (0,0), (-1,-1), align),
    ]
    if zebra:
        for i in range(1, len(data)):
            if i % 2 == 0:
                cmds.append(("BACKGROUND", (0,i), (-1,i), GREY_L))
    t.setStyle(TableStyle(cmds))
    return t

def callout(text, bg=GOLD_L, border=GOLD):
    t = Table([[P(text, "callout")]], colWidths=[523])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), bg),
        ("BOX", (0,0), (-1,-1), 0.8, border),
        ("LEFTPADDING", (0,0), (-1,-1), 10),
        ("RIGHTPADDING", (0,0), (-1,-1), 10),
        ("TOPPADDING", (0,0), (-1,-1), 7),
        ("BOTTOMPADDING", (0,0), (-1,-1), 7),
        ("ROUNDEDCORNERS", [4,4,4,4]),
    ]))
    return t

def two_col(left, right, lw=258):
    t = Table([[left, right]], colWidths=[lw, 523-lw])
    t.setStyle(TableStyle([
        ("VALIGN", (0,0), (-1,-1), "TOP"),
        ("LEFTPADDING", (0,0), (0,0), 0),
        ("RIGHTPADDING", (0,0), (0,0), 8),
        ("LEFTPADDING", (1,0), (1,0), 8),
        ("RIGHTPADDING", (1,0), (1,0), 0),
        ("TOPPADDING", (0,0), (-1,-1), 0),
        ("BOTTOMPADDING", (0,0), (-1,-1), 0),
    ]))
    return t

def bullets(items, style="body"):
    out = []
    for it in items:
        out.append(P(f"<font color='#0F766E'><b>-</b></font>&nbsp;&nbsp;{it}", style))
    return out

def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 7)
    canvas.setFillColor(GREY_T)
    canvas.drawString(36, 28, "Hold'em Poker Math Cheatsheet  |  Examples pp.9-12 | GG Rush addendum  |  Check your site's rake structure")
    canvas.drawRightString(W-36, 28, f"{doc.page} / 17")
    canvas.setStrokeColor(GREY_M); canvas.setLineWidth(0.6)
    canvas.line(36, 38, W-36, 38)
    canvas.restoreState()

# ---------- computed tables (verified in code) ----------
def bet_rows():
    rows = []
    for b in [0.25, 1/3, 0.50, 2/3, 0.75, 1.00, 1.25, 1.50, 2.00]:
        opp_eq = b/(1+2*b)          # caller's breakeven equity
        mdf = 1/(1+b)  # standard MDF: P/(P+B); max fold = b/(1+b)
        bluff_fe = b/(1+b)          # bettor's breakeven fold equity
        label = {0.25:"25% pot", 1/3:"33% pot", 0.5:"50% pot", 2/3:"66% pot",
                 0.75:"75% pot", 1.0:"100% pot", 1.25:"125% pot", 1.5:"150% pot", 2.0:"200% pot"}[b]
        rows.append([C(f"<b>{label}</b>","cellbc"), C(f"{opp_eq*100:.1f}%"), C(f"{mdf*100:.1f}%"), C(f"{bluff_fe*100:.1f}%")])
    return rows

def outs_row(n):
    one = n/47*100
    two = (1 - math.comb(47-n,2)/math.comb(47,2))*100
    return [C(f"<b>{n}</b>","cellbc"), C(f"{one:.1f}%"), C(f"{two:.1f}%")]

story = []

# ================= PAGE 1 =================
hdr = Table([[P("HOLD'EM POKER MATH", "title")],
             [P("Making a bet &nbsp;|&nbsp; Facing a bet &nbsp;|&nbsp; Auto-profit spots", "subtitle")],
             [P("Generic postflop math for any stack depth, with NLHE cash 100bb high-rake notes split by <b>&lt;25NL / 25-100NL / 200NL+</b>. &nbsp;Tags: <b>BEGINNER</b> = learn first &nbsp;.&nbsp; <b>INTERMEDIATE</b> &nbsp;.&nbsp; <b>EXPERT</b> = later. Tables + formulas you can do in your head in ~5 seconds.", "subtitle")]],
            colWidths=[523])
hdr.setStyle(TableStyle([
    ("BACKGROUND",(0,0),(-1,-1), NAVY),
    ("LEFTPADDING",(0,0),(-1,-1),16), ("RIGHTPADDING",(0,0),(-1,-1),16),
    ("TOPPADDING",(0,0),(0,0),14), ("BOTTOMPADDING",(-1,-1),(-1,-1),12),
    ("TOPPADDING",(0,1),(-1,1),2), ("BOTTOMPADDING",(0,1),(-1,1),2),
    ("ROUNDEDCORNERS",[6,6,6,6]),
]))
story.append(hdr); story.append(Spacer(1,3))
story.append(P("How to use this guide (2 minutes)", "h1"))
story.append(two_col(
    [P("<b>1. Identify your side.</b> Are you the bettor (Part A, p.2) or the defender facing a bet (Part B, p.3)? The same bet size means two different break-even numbers - one for each side. Mixing them up is the #1 math error.")] +
    bullets(["<b>2. Get the price.</b> Note pot <b>before</b> the bet (P) and bet size (B) as a % of P. Look it up in the master table below.",
             "<b>3. Apply the exploit.</b> Auto-profit spots (pp.5-6) tell you when a bet/call is +EV even with a weak hand, because the opponent must fold / must continue too often.",
             "<b>4. Adjust for rake &amp; opponent.</b> Math here is rake-free. At high rake, thin edges vanish (p.6); at &lt;25NL also use MDA (p.7). Vs a caller, bluff less; vs an over-folder, bluff more."]),
    [P("<b>Notation used everywhere</b>")] +
    bullets(["<b>P</b> = pot before any bet on this street",
             "<b>B</b> = bet size. &nbsp; <b>b = B/P</b> (e.g. 0.5 = half pot)",
             "<b>e</b> = your equity vs opponent's <i>continuing</i> range",
             "<b>FE</b> = fold equity = % of time opponent folds to your bet",
             "<b>Final pot if called</b> = P + 2B (both players put in B)"])))
story.append(Spacer(1,4))
story.append(callout("<b>Golden rule:</b> Never compare equity to the pot size <i>after</i> the bet without adjusting. Break-even equity for a caller is <b>B / (P + 2B)</b>. Break-even fold equity for a bluff is <b>B / (P + B)</b>. Different denominators, different jobs."))
story.append(P("Universal formulas - memorise these four", "h2"))

data = [
 [P("Situation", "headl"), P("Formula", "head"), P("In words / example", "headl")],
 [C("<b>Calling</b> a bet B into P","cellb"), C("<b>e &gt; B / (P + 2B)</b>"), C("Equally: EV(call) = e x (P+2B) - B. &nbsp;Half-pot bet: need <b>25%</b> equity.","cell")],
 [C("<b>Bluffing</b>: bet B into P","cellb"), C("<b>FE &gt; B / (P + B)</b>"), C("EV(bluff) = FE x P - (1-FE) x B. &nbsp;Half-pot bluff: need <b>33%</b> folds.","cell")],
 [C("<b>MDF</b> (defending frequency)","cellb"), C("<b>MDF = P/(P+B)</b>"), C("Half-pot bet: defend <b>67%</b> (fold at most 33%) or any-two bluff prints. See p.3.","cell")],
 [C("<b>All-in</b> call / bet","cellb"), C("<b>Same, with B = all-in</b>"), C("e.g. pot-sized all-in call needs 33%; 2x-pot all-in needs 40%. Implied odds = 0 when all-in.","cell")],
]
story.append(styled_table(data, [150, 150, 223], TEAL))
story.append(P("Master bet-size table - the whole guide on one table (rake-free, no future action)", "h2"))
story.append(P("Read across: if you <b>bet</b> this size, the right column is the fold equity you need. If you <b>face</b> this size, column 2 is the equity you need and column 3 is how often the field must defend (MDF).", "body"))
data = [
 [P("Bet size<br/>(% of pot before bet)", "head"), P("Caller needs<br/>this equity", "head"), P("MDF:<br/>defend this %", "head"), P("Bluff needs<br/>this fold equity", "head"), P("Quick memory hook", "headl")],
] + bet_rows()
# add hooks column manually
hooks = ["Min-bet zone: folds cheap","Standard small c-bet","Classic value size","","","Pot bet: FE = equity needed","Overbet: pressure size","Overbet: polar size","Double overbet"]
for i,h in enumerate(hooks): data[i+1].append(P(h,"cell"))
story.append(styled_table(data, [110, 95, 95, 110, 113], NAVY))
story.append(Spacer(1,3))
story.append(two_col(
    [P("<b>Beginner mental anchors</b>")] + bullets([
        "33% pot: call with 20% eq. / bluff needs 25% folds / defend 75%",
        "50% pot: call with 25% eq. / bluff needs 33% folds / defend 67%",
        "100% pot: call with 33% eq. / bluff needs 50% folds / defend 50%"]),
    [P("<b>Intermediate: SPR in one line</b>")] + bullets([
        "<b>SPR = effective stack / pot</b> on the flop. SPR &lt;3 = committed / top-pair territory; 3-6 = medium; &gt;6 = deep, implied odds &amp; nut-peddling matter more.",
        "Low SPR shrinks future-action error: pot odds alone are nearly the whole decision. High SPR means equity-now is not enough - you need <i>playability</i>."])))
story.append(PageBreak())

# ================= PAGE 2 : BETTING =================
# custom banner
sky = Table([[Paragraph("<font face='Helvetica-Bold' size='15' color='#FFFFFF'>PART A &mdash; YOU ARE MAKING A BET (initiator / aggressor)</font>", S["cell"])]], colWidths=[523])
sky.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1),TEAL),("LEFTPADDING",(0,0),(-1,-1),12),("TOPPADDING",(0,0),(-1,-1),8),("BOTTOMPADDING",(0,0),(-1,-1),8),("ROUNDEDCORNERS",[4,4,4,4])]))
story.append(sky); story.append(Spacer(1,3))
story.append(P("Your bet does three jobs at once: <b>(1)</b> get value when ahead, <b>(2)</b> get folds when behind, <b>(3)</b> deny equity / set the price. Every sizing choice trades these off. EV of a bet with a bluff-or-value hand, simplified:", "body"))
story.append(callout("<b>EV(bet) = FE x P &nbsp;+&nbsp; (1-FE) x [ e x (P+2B) - B ]</b> &nbsp;&nbsp;|&nbsp;&nbsp; Pure bluff (e=0): EV = FE x P - (1-FE) x B &nbsp;&nbsp;|&nbsp;&nbsp; Value bet that always gets called: EV = e x (P+2B) - B, bet bigger when e is high.", TEAL_L, TEAL))
story.append(P("A1. Choosing size: match size to your range, not just your hand", "h2"))
story.append(two_col(
    [P("<b>Small (25-33% pot)</b> - BEGINNER")]+bullets([
        "Needs the least FE (20-25%) - cheapest bluffs in poker.",
        "Best for: wide range bets, boards you hit often, thin value, denying equity cheaply while keeping bluff/value frequency high.",
        "Risk: gives caller great price (needs only 17-20% eq.) - you get called often, so parts of your range must enjoy being called."]),
    [P("<b>Large (75-150% pot)</b> - INTERMEDIATE")]+bullets([
        "Needs 43-60% FE. Only -EV-proof if your range is polarised (strong value + well-chosen bluffs) or opponent is capped/weak.",
        "Best for: overbetting rivers/turns vs missed draws &amp; weak pairs; building the pot with nuts when SPR is low.",
        "Risk: folds out weaker value you beat, pays off your bluffs in full when called."])))
story.append(P("A2. Bluff-to-value ratio (the frequency rule)", "h3"))
story.append(P("If you want an opponent who calls <i>optimally</i> to be indifferent, balance bluffs so their calling equity break-even is exactly met. Bluff fraction of your betting range that makes a caller indifferent = <b>caller equity needed</b> from the master table (p.1).", "body"))
data=[
 [P("Bet size","head"),P("Bluffs : Value<br/>(optimal vs indifferent caller)","head"),P("Example: 100 combos betting","headl")],
 [C("<b>33% pot</b>","cellbc"),C("1 bluff : 4 value &nbsp;(20% bluffs)"),C("20 bluff combos to 80 value combos","cell")],
 [C("<b>50% pot</b>","cellbc"),C("1 : 3 &nbsp;(25% bluffs)"),C("25 bluffs to 75 value","cell")],
 [C("<b>100% pot</b>","cellbc"),C("1 : 2 &nbsp;(33% bluffs)"),C("33 bluffs to 67 value","cell")],
 [C("<b>150% pot</b>","cellbc"),C("3 : 5 &nbsp;(37.5% bluffs)"),C("38 bluffs to 62 value","cell")],
]
story.append(styled_table(data,[130,190,203],TEAL))
story.append(P("<b>Beginner simplification:</b> you do not need exact ratios live. Rule of thumb: <i>roughly 1 bluff for every 2-3 value bets at pot-to-half-pot sizes; fewer bluffs when your hand has showdown value.</i> If you bluff 50% of the time at pot size, a thinking opponent calls any pair and you burn money. If you never bluff, they fold everything but strong hands. &nbsp;<b>Expert note:</b> choose bluffs by blockers (p.6, spot #7), not at random - blockers raise your real FE above the average and lower opponent's equity when called.", "body"))
story.append(P("A3. Semi-bluffs (draws): equity funds part of the bet", "h2"))
story.append(P("A semi-bluff is not a pure bluff: when called you still have <b>e</b>. Worked shortcut: EV(semi-bluff) approx = <b>FE x P + (1-FE) x [e x (P+2B) - B]</b>. With a flush draw (e approx 35% with 2 cards to come, less heads-up on later streets) betting half pot: even if opponent folds only 20% (below the 33% pure-bluff break-even), the equity leg can still make it +EV. <b>Beginner:</b> bet draws on wet boards where you also have fold equity; check-call/call when you have little FE and poor implied odds (dry board, opponent barrels big).", "body"))
outs_data = [[P("Outs","head"),P("Hit by river<br/>(1 street, approx)","head"),P("Hit by river<br/>(2 streets, flop to river)","head"),P("Odds shortcut","headl")]]
for n in [4,6,8,9,10,12,15]:
    r = outs_row(n); r.append(P("Rule of 2 / 4, minus a bit" if n in (8,9) else "","cell")); outs_data.append(r)
story.append(styled_table(outs_data,[70,140,160,153],TEAL))
story.append(P("<i>Clean outs only:</i> discount outs that complete a better hand for opponent (e.g. paired board), outs already dead, and the case where you hit but still lose. Rule of 2 (turn) / Rule of 4 (flop) can overstate two-street equity by up to ~6pp (15 outs: 60% by the rule vs 54% actual) - shave it when the decision is close.", "tiny"))
story.append(P("A4. Overbets and the 'must be polar' rule", "h2"))
story.append(two_col(
    [P("<b>Intermediate: when an overbet is correct</b>")] + bullets([
        "Your range is polarised: nuts / strong draws + selected bluffs, nothing in between.",
        "Opponent's range is capped: they checked/call-ed weakly, miss most draws, and their best hands rarely beat your bluff-catchers-after-fold... i.e. they need 37.5-40% equity at 150-200% pot and often do not have it.",
        "Blockers favour you (see p.6, spot #7): your bluffs block their calls."]),
    [P("<b>Beginner warning</b>")] + bullets([
        "Do not overbet medium-strength hands (one pair / ace-high you want to show down). You fold out worse, get called only by better, and turn a showdown hand into a bluff.",
        "Overbet small only when the maths in the master table says FE needed is plausible. 200% pot needs 67% folds - that is a river-vs-capped-range play, not a flop default."])))
story.append(PageBreak())

# ================= PAGE 3 : FACING =================
sky2 = Table([[Paragraph("<font face='Helvetica-Bold' size='15' color='#FFFFFF'>PART B &mdash; YOU ARE FACING A BET (defender)</font>", S["cell"])]], colWidths=[523])
sky2.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1),RED),("LEFTPADDING",(0,0),(-1,-1),12),("TOPPADDING",(0,0),(-1,-1),8),("BOTTOMPADDING",(0,0),(-1,-1),8),("ROUNDEDCORNERS",[4,4,4,4])]))
story.append(sky2); story.append(Spacer(1,3))
story.append(P("Facing a bet you answer three questions in order: <b>(1) What price am I getting?</b> (pot odds) &nbsp;<b>(2) What is my equity vs their betting range?</b> &nbsp;<b>(3) What happens on future streets?</b> (implied / reverse-implied odds). Pot odds alone decide only all-ins and river calls.", "body"))
story.append(P("B1. Pot odds: the price table you already have", "h2"))
story.append(P("Use p.1 master table. Examples: facing a <b>half-pot bet</b> you need <b>25%</b> equity (3:1 on your call). Facing a <b>pot bet</b> you need <b>33%</b> (2:1). Facing a <b>2x-pot bet</b> you need <b>40%</b>. If your equity vs their <i>betting</i> range (not their whole range) clears that bar <i>and</i> future streets do not reverse it, calling is +EV before rake.", "body"))
story.append(callout("<b>EV(call, no future action) = e x (P + 2B) - B</b> &nbsp; Call if &gt; 0. &nbsp; With future streets, add expected value on later streets: <b>+ implied odds</b> (you win more when you hit) <b>- reverse-implied odds</b> (you lose more when you hit second-best). Most live errors are missing the second term.", RED_L, RED))
story.append(P("B2. MDF: defend enough or hand them a printing press", "h2"))
story.append(P("<b>MDF (minimum defence frequency) = P/(P+B)</b> = 1 - B/(P+B). If you fold more than <b>B/(P+B)</b>, <i>any</i> bluff by the bettor is auto-profit (their FE exceeds break-even). Half-pot bet: defend 67% - fold more than 33% of your facing range and every bluff wins. Small bets are the trap: a 25% pot bet needs you to defend 80% (fold at most 20%) - folding 90% to min-bets is donating, even with weak hands. <b>Note:</b> MDF is about <i>fold frequency</i> vs the bet size; it is not 1 minus your break-even equity (e.g. half-pot: equity needed 25%, but MDF defence is 67%, not 75%).", "body"))
data=[
 [P("Facing bet","head"),P("Fold more than this<br/>= auto-profit for bettor","head"),P("Defending tip","headl")],
 [C("<b>25% pot</b>","cellbc"),C("20% folds (defend 80%)"),C("Call wide with any pair/draw/piece; raise often (see B4).","cell")],
 [C("<b>33% pot</b>","cellbc"),C("25% folds (defend 75%)"),C("Same: small bets demand a wide defence.","cell")],
 [C("<b>50% pot</b>","cellbc"),C("33% folds (defend 67%)"),C("Standard defence frequency vs a balanced bettor.","cell")],
 [C("<b>100% pot</b>","cellbc"),C("50% folds (defend 50%)"),C("Pot bet: you may fold half profitably - bettor needs a real polar range.","cell")],
 [C("<b>150% pot</b>","cellbc"),C("60% folds (defend 40%)"),C("Overbets: fold all bluff-catchers without great equity/blockers.","cell")],
]
story.append(styled_table(data,[120,170,233],RED))
story.append(P("<b>Critical caveat (Intermediate):</b> MDF is a <i>range</i> prescription vs a balanced bettor, not 'call 67% with your worst hands vs a half-pot bet'. Your <i>actual</i> defence should be your best defending portion by equity/blockers, and raising the strongest part. Against an opponent who only bets value, fold far more than MDF - MDF does not oblige you to call a nit's value range. <b>Exploit beats theory:</b> over-fold to nits, over-call to bluff-heavy maniacs.", "body"))
story.append(P("B3. Implied &amp; reverse-implied odds - adjusting raw equity", "h2"))
story.append(two_col(
    [P("<b>Implied odds (+)</b> - INTERMEDIATE")] + bullets([
        "You will win extra on later streets when you hit, from an opponent who pays off.",
        "Good for: set-mining vs deep stacks &amp; loose-passive opponents; nut flush/straight draws where opponent has a hand to pay with.",
        "Quantify roughly: needed equity falls if credible future bets will be paid. If opponent won't pay, implied odds are zero - use raw pot odds."]),
    [P("<b>Reverse-implied odds (-)</b> - INTERMEDIATE")] + bullets([
        "You hit your draw/hand but still lose a big pot (second pair, non-nut flush, top pair / weak kicker vs a range that is ahead).",
        "Worse when: SPR is high, your hand is face-up, opponent barrels turn/river, and your outs are dirty.",
        "Fix in practice: demand a premium over pot odds (e.g. need 30% equity to call a 25%-equity price) when your made hand/draw is vulnerable."])))
story.append(P("B4. Raising as defence (the pressure valve)", "h3"))
story.append(P("You rarely defend small bets by flat-calling everything - you would play out of position with a diluted range. The +EV defence mix vs small bets is <b>call with hands that realise equity well + raise with strong value and selected bluffs</b> (hands with showdown value you would fold to a raise, blockers, backdoors). Raising also flips the FE math: now <i>they</i> need fold equity / call equity vs your raise (Part A formulas, with roles reversed and pot = P+B). <b>Beginner:</b> raise nutty draws and overpairs for value; do not bluff-raise dry boards vs stations. <b>Expert:</b> raise frequency should roughly restore your range's equity vs their bet - solvers formalise this, intuition approximates it.", "body"))
story.append(P("B5. River calls: no future action = pure pot odds + range reading", "h2"))
story.append(P("On the river EV(call) is exactly the B1 formula. Estimate e vs their <i>betting</i> range only: if they bet pot and bluff 1/3 of the time, a hand that beats all their bluffs and loses to all value has e approx 33% - exactly break-even before rake, a <b>fold at high rake</b>. If they bluff only 20%, you need a hand beating value sometimes. Think in combos, not hand labels: a blocker card in your hand removes that card from their value or bluff combos, shifting their bluff:value ratio.", "body"))
story.append(PageBreak())

# ================= BOARD ANATOMY =================
bhdr = Table([[Paragraph("<font face='Helvetica-Bold' size='15' color='#FFFFFF'>BOARD ANATOMY - WHO DOES THIS BOARD FAVOUR?</font>", S["cell"])]], colWidths=[523])
bhdr.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1),NAVY),("LEFTPADDING",(0,0),(-1,-1),12),("TOPPADDING",(0,0),(-1,-1),8),("BOTTOMPADDING",(0,0),(-1,-1),8),("ROUNDEDCORNERS",[4,4,4,4])]))
story.append(bhdr); story.append(Spacer(1,4))
story.append(P("Before ranges: ask who the <b>board itself</b> helps. Two different advantages - do not conflate them (INTERMEDIATE): <b>Range advantage</b> = your overall range has more equity on this texture. <b>Nut advantage</b> = you hold more of the strongest combos (sets, straights, flushes, AA/KK). A range bet needs range advantage; a big polar bet needs nut advantage. Context matters: examples assume a single-raised pot, preflop raiser in position vs a caller (usually BB) - flip the labels if the preflop roles/positions are reversed.", "body"))
bdata = [
 [P("Flop texture (example)", "headl"), P("Favours", "head"), P("Combo logic - why", "headl"), P("Adjustment", "headl")],
 [C("<b>Dry high, rainbow</b><br/>K-7-2 / A-9-3","cellb"), C("<b>Raiser</b><br/>range + nuts"), C("Overcards, AA/KK/AK live in the raising range; caller folds most low pairs / weak draws. Few draws to finish.","cell"), C("<b>Bettor:</b> small range bet (#3). <b>Caller:</b> fold weak pairs, raise only sets/nutty draws.","cell")],
 [C("<b>Wet connected, mid/low</b><br/>9-8-7 / J-T-9 two-tone","cellb"), C("<b>Caller</b><br/>range + draws"), C("Suited connectors, small/mid pairs and gutters are in the calling (esp. BB) range; raiser is capped on many straights.","cell"), C("<b>Bettor:</b> check / small polar, do not auto-barrel. <b>Caller:</b> float &amp; raise draws, sets; donk/lead spots (#11).","cell")],
 [C("<b>Broadway coordinated</b><br/>Q-J-T / A-K-Q","cellb"), C("<b>Raiser</b><br/>range + nuts"), C("Straights and top pairs concentrate in opening ranges; caller has fewer broadway combos after calling.","cell"), C("<b>Bettor:</b> bet value + semi-bluff draws. <b>Caller:</b> fold one pair without a draw vs large bets.","cell")],
 [C("<b>Low dry</b><br/>7-4-2 rainbow","cellb"), C("<b>Caller (BB)</b><br/>relative"), C("BB defends low pairs, 7-4, A-2, wheel draws; raiser's high-card range misses most of this board.","cell"), C("<b>Bettor:</b> check back weak pairs, bluff 33% pot only with blockers. <b>Caller:</b> probe small (#5 logic on flop).","cell")],
 [C("<b>Paired high</b><br/>K-K-8","cellb"), C("<b>Raiser</b><br/>range + boats"), C("Quads/trips/boats need a hole card matching the board pair or kicker (KK = quads, 88 = full house, AK = trips); those combos sit far more in the raising range than the calling range.","cell"), C("<b>Bettor:</b> value-bet boats, check trips/two pair for pot control. <b>Caller:</b> fold two pair and below to pressure.","cell")],
 [C("<b>Monotone</b> (3 to a flush)<br/>A-Q-6 same suit","cellb"), C("<b>Mixed</b><br/>check nuts"), C("Caller has more flush draws; raiser has more <i>nut</i> flush combos (suited broadway raises). Advantage splits by flush rank.","cell"), C("<b>Both:</b> bet/raise polar (nut flush + draws with backdoors), check medium flushes. Do not range-bet big.","cell")],
]
story.append(styled_table(bdata, [118, 82, 165, 158], NAVY))
story.append(P("Turn &amp; river cards: who gains when a new card lands?", "h2"))
cdata = [
 [P("Card that arrives", "headl"), P("Shifts advantage to", "headl"), P("What it does to ranges", "headl"), P("Play it as", "headl")],
 [C("<b>Brick / blank</b> (low, disconnected)","cellb"), C("Previous aggressor / range leader"), C("Draws miss, calling ranges capped; nobody improved.","cell"), C("Barrel bluffs &amp; probes (#5, #8); caller gives up weak pairs.","cell")],
 [C("<b>Overcard</b> (A or K landing)","cellb"), C("Preflop raiser / bettor"), C("Hands with A/K in opening range spike; pairs without it look weak.","cell"), C("Barrel value + blockers; fold middling pairs to big bets.","cell")],
 [C("<b>Flush completes</b>","cellb"), C("Whoever holds nut-flush combos (check preflop suits)"), C("All non-flush hands become bluff-catchers; range polarises.","cell"), C("Bet big polar or check (spot #4); do not call with one pair.","cell")],
 [C("<b>Straight completes</b>","cellb"), C("Side with connectors in range (often BB caller; raiser if broadway)","cell"), C("Second-nut straights lose value; made pairs freeze.","cell"), C("Caller can raise for value; bettor checks medium hands back.","cell")],
 [C("<b>Board pairs</b>","cellb"), C("Pocket-pair holder (rank decides: high pair = raiser, low pair = caller)"), C("Full houses/boats appear for exactly one side's pocket pairs.","cell"), C("Value-bet boats thinly; fold sets that are now 2nd best.","cell")],
]
story.append(styled_table(cdata, [130, 140, 130, 123], TEAL))
story.append(P("10-second board scan (do this before touching chips)", "h2"))
story.append(two_col(
    [P("<b>Four questions</b>")] + bullets([
        "<b>1. High or low?</b> High cards favour opening ranges; low cards favour BB/caller ranges.",
        "<b>2. Wet or dry?</b> Connected/monotone = draws + caller combos; dry = folds + range bets.",
        "<b>3. Paired or monotone?</b> Pair/flush changes who owns the nuts - name those combos out loud.",
        "<b>4. Static or dynamic?</b> Will turn/river cards likely complete draws (dynamic) or brick out (static)?"]),
    [P("<b>Then pick your mode</b>")] + bullets([
        "<b>You have range + nut adv:</b> bet small wide, barrel improving cards (#3, #8).",
        "<b>Range adv only:</b> bet small, check back mediums, do not overbet turn.",
        "<b>Opponent has adv:</b> check-call only draws/sets, raise nut draws, fold mediums to big sizes.",
        "<b>Nobody has it / paired-monotone mess:</b> pot-control, check medium hands, bluff only with blockers (#7)."])))
story.append(callout("<b>Beginner trap:</b> 'I hit top pair, so I bet big' ignores anatomy. Top pair on a wet caller-favoured board (9-8-7) is a bluff-catcher vs a raising range; top pair on K-7-2 vs a caller is often strong enough to bet for value twice. Same hand, different board, different answer. &nbsp;<b>Expert:</b> re-run the scan <i>every street</i> - turn/river cards routinely flip who has the nut advantage."))

story.append(PageBreak())

# ================= PAGE 5 : AUTO-PROFIT CORE =================
hdr3 = Table([[Paragraph("<font face='Helvetica-Bold' size='15' color='#FFFFFF'>PART C - AUTO-PROFIT SPOTS (core first)</font>", S["cell"])]], colWidths=[523])
hdr3.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1),NAVY),("LEFTPADDING",(0,0),(-1,-1),12),("TOPPADDING",(0,0),(-1,-1),8),("BOTTOMPADDING",(0,0),(-1,-1),8),("ROUNDEDCORNERS",[4,4,4,4])]))
story.append(hdr3); story.append(Spacer(1,3))
story.append(P("<b>Definition.</b> An auto-profit spot is a bet (or defence) that is +EV <i>even with your weakest hand in that spot</i>, because the break-even fold equity / break-even equity is so low - or your range advantage so large - that average opponent responses (folding too much, or calling with too-weak hands) pay you regardless of your exact cards. It does <b>not</b> mean 'always bet any two blindly': you still need the range/blocker conditions listed. Check the condition, then fire.", "body"))
story.append(callout("<b>Auto-profit test (5 seconds):</b> &nbsp;1) Look up FE needed (p.1). 2) Will a typical opponent fold <i>more</i> than that vs this size, given their capped/weak range? If yes -&gt; bet your weakest bluffs too. &nbsp;Defending test: will they bet <i>smaller</i> than MDF demands you fold? Then defend wide / raise. &nbsp;If either answer is yes, the bottom of your range profits.", GOLD_L, GOLD))
story.append(P("Core auto-profit spots - learn these first", "h2"))

def spot(num, title, level, street, cond, action, why):
    lvlcol = {"BEGINNER": TEAL, "INTERMEDIATE": GOLD, "EXPERT": RED}[level]
    head = Table([[Paragraph(f"<font face='Helvetica-Bold' size='10' color='#14213D'>#{num} &nbsp;{title}</font>", S["cell"]),
                   Paragraph(f"<font face='Helvetica-Bold' size='8' color='#FFFFFF'>{level}</font>", S["cellc"])]], colWidths=[430,93])
    head.setStyle(TableStyle([("BACKGROUND",(1,0),(1,0),lvlcol),("VALIGN",(0,0),(-1,-1),"MIDDLE"),
                              ("LEFTPADDING",(1,0),(1,0),6),("RIGHTPADDING",(1,0),(1,0),6),
                              ("TOPPADDING",(0,0),(-1,-1),4),("BOTTOMPADDING",(0,0),(-1,-1),4),
                              ("ROUNDEDCORNERS",[3,3,3,3])]))
    body = [head,
            P(f"<b>Street: {street}</b>", "cell"),
            P(f"<b>Condition:</b> {cond}", "cell"),
            P(f"<b>Play:</b> {action} &nbsp; <b>Why it prints:</b> {why}", "cell")]
    t = Table([[body]], colWidths=[523])
    t.setStyle(TableStyle([("BOX",(0,0),(-1,-1),0.6,GREY_M),("BACKGROUND",(0,0),(-1,-1),white),
                           ("LEFTPADDING",(0,0),(-1,-1),9),("RIGHTPADDING",(0,0),(-1,-1),9),
                           ("TOPPADDING",(0,0),(-1,-1),6),("BOTTOMPADDING",(0,0),(-1,-1),6),
                           ("ROUNDEDCORNERS",[4,4,4,4])]))
    return t

spots = [
 ("1","Small bet into a checked-to, capped range", "BEGINNER", "FLOP primary; repeat on TURN if checked to again (river = spots #2/#10)",
  "Opponent checks (especially check-call / check-fold line), board favours your range, their best is often weak pair / ace-high / missed draw.",
  "Bet 25-33% pot with your whole range, weakest hands included.",
  "You need only 20-25% folds. Most players fold far more than 25% of weak hands to any continuation. Even your worst bluff is +EV; your value gets called by hands that are behind."),
 ("2","Min-bet / small-bet the river when checked to twice (your hand has showdown value but cannot call big)", "BEGINNER", "RIVER only",
  "River, opponent shows weakness, your hand beats their bluffs but loses to value you'd face if you check and they bet big.",
  "Lead your own small bet (25-33%) instead of check-calling. Pick bluffs you would otherwise fold.",
  "You seize the FE math: small bet needs few folds, and you deny them the chance to bet pot with their bluffs. Turning a marginal showdown hand into a small bluff often flips a likely loss into a small win."),
 ("3","Range c-bet on boards that smash your range (dry, high, co-ordinated for the preflop raiser)", "INTERMEDIATE", "FLOP only (the c-bet itself); turn barrel decision is spot #8",
  "You raised preflop, board is A/K/Q-high dry, you have large range + nut advantage; opponent calls preflop with weaker range.",
  "Bet 25-33% pot with (near) 100% of range - including your worst cards - then play turns sensibly.",
  "Range advantage means even your bottom hands have equity/FE edge. At 33% pot the opponent can fold at most 25% (MDF: defend 75%) before your bluffs auto-profit - yet their preflop calling range contains far more than 25% hands that fold flop. The bet is +EV before your specific hand is considered."),
 ("4","Overbet river vs a weak, capped calling range", "INTERMEDIATE", "RIVER only - turn overbet is a rarer, weaker cousin needing nut advantage on the turn card",
  "Turn/river brick, opponent capped (check-called, missed draws, weak pairs), you are polarised (nuts or a blocker-rich bluff).",
  "Bet 125-200% pot with value + chosen bluffs; check back medium showdown hands.",
  "Opponent needs 35.7-40% equity to call - their bluff-catchers usually do not have it vs your polar range. They over-fold, so your bluffs profit and your value sizes up. This is the classic 'bet big or don't bet' river."),
 ("5","Probe bet the turn after opponent's weak c-bet (their range capped on turn brick)", "INTERMEDIATE", "TURN primary (after flop c-bet); river probe variant only if turn was checked through",
  "Opponent c-bet small flop, turn is a brick that helps your checking range / does not help theirs.",
  "Lead 33-50% pot with value + semi-bluffs, or raise their continuation bet.",
  "Their flop bet begged the question; a brick turn means their range is capped and they face a fresh FE decision. You need only 25-33% folds at those sizes - they fold pairs/A-high far more often."),
 ("6","Defend wide vs min-bets / tiny bets (you are the defender)", "BEGINNER", "ANY street you face a bet - most valuable FLOP vs small c-bets, also turn/river min-bets",
  "Opponent bets 25% pot or less. They need you to fold only 20% to profit (forward: MDF defend 80%).",
  "Call with any pair, draw, ace, or backdoor; raise strong draws/value. Do not auto-fold weak holdings.",
  "At this price you need only 16.7% equity. Folding &gt;80% hands hands them auto-profit with any two cards. Wide defence + raises is the mirror-image auto-profit spot (Part B2)."),
]
for s in spots:
    story.append(spot(*s)); story.append(Spacer(1,5))
story.append(P("If you only remember three: <b>#1 small bet vs capped checks, #4 overbet vs capped rivers, #6 defend wide vs tiny bets.</b> Together they cover most of the money recreational and reg opponents concede.", "body"))
story.append(PageBreak())

# ================= PAGE 5 : EXTENDED + RAKE =================
hdr4 = Table([[Paragraph("<font face='Helvetica-Bold' size='15' color='#FFFFFF'>PART C (continued) - EXTENDED AUTO-PROFIT &nbsp;|&nbsp; RAKE BY STAKES</font>", S["cell"])]], colWidths=[523])
hdr4.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1),NAVY),("LEFTPADDING",(0,0),(-1,-1),12),("TOPPADDING",(0,0),(-1,-1),8),("BOTTOMPADDING",(0,0),(-1,-1),8),("ROUNDEDCORNERS",[4,4,4,4])]))
story.append(hdr4); story.append(Spacer(1,3))
story.append(P("Extended auto-profit considerations (by level)", "h2"))
story.append(P("Core spots assume a roughly balanced opponent. These refine <i>which</i> hands to bluff, <i>when</i> extra streets become auto-profit, and when the same play flips to a trap.", "body"))
ext = [
 ("7","Blocker-selected bluffs","EXPERT","ANY street; highest value on RIVER overbets, then TURN raises/barrels","Choose bluffs that block opponent's likely calls (e.g. flush-suit ace/king you hold removes their bluff-catchers) and unblock their folds. Same sizing, higher real FE, lower equity when called. This turns a marginal bluff into auto-profit and is the main expert edge in overbet spots (#4)."),
 ("8","Barrel cards that improve your range more than theirs","INTERMEDIATE","TURN barrel when the turn card helps you; RIVER barrel when river completes your nuts","Turn/river cards that complete your nut advantage (overcards, suit that gives you nuts, board pairs that give you full houses). Barrel those; check back bricks. The card, not just the bet, creates the FE edge."),
 ("9","Price-setting bets (bet small to 'set your own price')","INTERMEDIATE","FLOP / TURN only (needs a future street) - never river","Bet small with draws/medium hands you intend to call a raise with, or to force opponent to act. A 25% pot bet that gets raised still often gives you a better final-pot price than check-calling a pot bet on the next street. Only +EV if you actually continue correctly."),
 ("10","Free-card / showdown steal on the river (multiway caution)","BEGINNER","RIVER (after flop + turn weakness); turn steal only heads-up with a strong read","Heads-up, opponent checks twice showing weakness, you bet smallest size that folds out better hands. Multiway this is <i>not</i> auto-profit: FE is needed from every opponent - require a much stronger read. Label switches off in 3-way pots."),
 ("11","Donk / lead into the preflop raiser on wet boards you hit harder","EXPERT","FLOP lead primary; occasional TURN lead if turn keeps your advantage","Boards that favour the caller (low connected) flip range advantage. Leading small with your nut-heavy part attacks their capped c-betting range. Fails badly on dry high boards - spot selection is everything."),
 ("12","The bluff frequency cap (anti-auto-profit)","BEGINNER","ANY street - the frequency cap applies to every auto-profit spot above","Auto-profit has a limit: if you bluff <i>every</i> weak hand in a spot, a thinking opponent adjusts by calling wider/raising, and FE collapses below break-even. Auto-profit is a property of the <i>frequency + range</i>, not a licence to bluff 100% forever vs the same opponent."),
]
def ext_spot(num, title, level, street, desc):
    lvlcol = {"BEGINNER": TEAL, "INTERMEDIATE": GOLD, "EXPERT": RED}[level]
    head = Table([[Paragraph(f"<font face='Helvetica-Bold' size='9.5' color='#14213D'>#{num} &nbsp;{title}</font>", S["cell"]),
                   Paragraph(f"<font face='Helvetica-Bold' size='8' color='#FFFFFF'>{level}</font>", S["cellc"])]], colWidths=[430,93])
    head.setStyle(TableStyle([("BACKGROUND",(1,0),(1,0),lvlcol),("VALIGN",(0,0),(-1,-1),"MIDDLE"),
                              ("LEFTPADDING",(1,0),(1,0),6),("RIGHTPADDING",(1,0),(1,0),6),
                              ("TOPPADDING",(0,0),(-1,-1),3),("BOTTOMPADDING",(0,0),(-1,-1),3),
                              ("ROUNDEDCORNERS",[3,3,3,3])]))
    body = [head, P(f"<b>Street: {street}</b> &nbsp; {desc}", "cell")]
    t = Table([[body]], colWidths=[523])
    t.setStyle(TableStyle([("BOX",(0,0),(-1,-1),0.6,GREY_M),("BACKGROUND",(0,0),(-1,-1),white),
                           ("LEFTPADDING",(0,0),(-1,-1),9),("RIGHTPADDING",(0,0),(-1,-1),9),
                           ("TOPPADDING",(0,0),(-1,-1),5),("BOTTOMPADDING",(0,0),(-1,-1),5),
                           ("ROUNDEDCORNERS",[4,4,4,4])]))
    return t

for e in ext:
    story.append(ext_spot(*e)); story.append(Spacer(1,4))

story.append(P("Rake &amp; stakes: NLHE cash 100bb, high rake (generic numbers, check your operator)", "h2"))
story.append(P("Rake is taken from the pot, so it acts like a tax that scales with pot size (until the cap). Effective break-even equity rises: loosely, <b>your rake-adjusted edge = raw EV - expected rake share</b>. A play that is break-even rake-free is losing at high rake; a thin value bet / river call / speculative bluff needs a clear cushion. Structures vary by site/jurisdiction - e.g. a common illustrative high-rake structure is around 5% capped at a few bb at mid stakes - always plug in <i>your</i> site's % and cap. The tiers below change <i>how</i> to apply pp.1-5, not the formulas.", "body"))
rakedata = [
 [P("Tier", "headl"), P("What changes", "headl"), P("Betting adjustments", "headl"), P("Facing / auto-profit adjustments", "headl")],
 [C("<b>&lt;25NL</b><br/>micro, high rake<br/>as % of stack","cellb"),
  C("Rake cap is large in bb terms; many recreational callers; regs multitabling. Pools over-fold <i>less</i> to bluffs, over-call value.","cell"),
  C("Value-bet bigger &amp; thinner for value vs fish. Bluff <i>less</i> vs calling stations - auto-profit spots #1/#3 need a thinking opponent who folds. Thin bluffs are rake-taxed twice.","cell"),
  C("Fold marginal river bluff-catchers &amp; small-pot thin calls - rake eats the edge. Don't hero-call. Defend vs small bets (B2) still, but vs fish who bet value-heavy, fold more.","cell")],
 [C("<b>25-100NL</b><br/>main high-rake<br/>grind","cellb"),
  C("Highest rake burden in bb for many players; reg-heavy. Small edges matter; multitabling opponents auto-fold/play predictably.","cell"),
  C("Favour small, frequent bets (#1, #3) vs over-folding regs - FE math works. Avoid bloating marginal pots you will split with rake. Polarise on rivers (#4) rather than thin-betting medium hands.","cell"),
  C("Demand a rake premium on close river calls (break-even = losing). Exploit small-bet over-folders by defending wide/raising (B4). Tighten preflop marginal opens that create rake-heavy small pots.","cell")],
 [C("<b>200NL+</b><br/>higher stakes","cellb"),
  C("Rake cap (if any) is smaller as % of pot on big pots; tougher pool, more over-folding to aggression, better blocker play.","cell"),
  C("Auto-profit spots more reliable vs regs who respect ranges. Thinner value and more bluffs become viable because rake % falls on large pots. Blocker selection (#7) is the edge.","cell"),
  C("River calls closer to rake-free math. Over-folding to overbets is punished - MDF defence (B2) matters more than at micros. Still fold to nits; theory MDF is a floor, not a command.","cell")],
]
story.append(styled_table(rakedata, [105, 135, 145, 138], NAVY))
story.append(P("<b>Beginner rake rule:</b> if a call/bluff is 'about break-even' on pp.1-3, treat it as a <b>fold at &lt;100NL high rake</b> and only a marginal call/bluff at 200NL+. <b>Intermediate:</b> prefer lines that either win the pot pre-river small (bluffs that end hands) or build pots with clear value - avoid medium pots that pay full rake for a coin-flip showdown. <b>Expert:</b> compute expected rake = % x expected final pot (capped) and subtract it from EV in close spots.", "body"))

story.append(PageBreak())
mhdr = Table([[Paragraph("<font face='Helvetica-Bold' size='15' color='#FFFFFF'>MICRO STAKES (&lt;25NL) - MDA: MASS DATA ANALYSIS</font>", S["cell"])]], colWidths=[523])
mhdr.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1),RED),("LEFTPADDING",(0,0),(-1,-1),12),("TOPPADDING",(0,0),(-1,-1),8),("BOTTOMPADDING",(0,0),(-1,-1),8),("ROUNDEDCORNERS",[4,4,4,4])]))
story.append(mhdr); story.append(Spacer(1,4))
story.append(P("<b>MDA</b> here means <b>Mass Data Analysis</b>: aggregate action frequencies from millions of hands in a player pool (your HUD/database or a published pool sample), compared against two baselines: <b>(1)</b> the bet's break-even fold equity <b>B/(P+B)</b> and <b>(2)</b> MDF. It is <i>not</i> a read on one opponent and <i>not</i> the same as MDF. Formula: <b>exploit gap = pool fold % - B/(P+B)</b>. Gap &gt; 0 = folds beyond break-even = bluff auto-profit vs the average pool; gap &lt; 0 = pool calls too much = bluff less, value-bet more. Verify every tendency below in your own pool/sample - sites, games and player mixes differ.", "body"))
mdata = [
 [P("Street", "head"), P("Typical micro-pool tendency (direction, verify locally)", "headl"), P("MDA exploit vs the pool", "headl"), P("Spot", "head")],
 [C("<b>Preflop</b>","cellbc"), C("Over-limping / over-calling raises, especially in blinds; too few 3-bets.","cell"), C("Isolate limpers wider &amp; bigger in position; value-3bet strong hands.","cell"), C("-","cellc")],
 [C("<b>Flop</b>","cellbc"), C("<b>Over-calls</b> small bets with weak pairs/draws (gap often negative at 25-33% pot); check-call passive. Over-folds to <i>raises</i>.","cell"), C("Vs stations: value big, bluff flop <i>less</i>. Range c-bet (#3) only vs folders, not callers. Raise flops to take it down.","cell"), C("#3 cond.","cellc")],
 [C("<b>Turn</b>","cellbc"), C("Calls flop, then <b>gives up on bricks</b>; under-barrels against them; folds to turn pressure far more than flop.","cell"), C("Barrel brick turns, probe (#5/#8). The turn is where the fold gap usually opens.","cell"), C("#5, #8","cellc")],
 [C("<b>River</b>","cellbc"), C("<b>Widest fold gap</b> of any street; pool <b>under-bluffs</b> river bets (value-heavy betting ranges) and over-folds bluff-catchers.","cell"), C("Overbet polar river bluffs (#4/#7). <i>As defender, over-fold</i> vs pool river bets - fold more than MDF; hero calls bleed rake.","cell"), C("#4, #7","cellc")],
]
story.append(styled_table(mdata, [62, 190, 200, 71], RED))
story.append(P("Segment before you exploit - MDA is a mixture, opponents are not", "h3"))
sdata = [
 [P("Segment (from HUD / observation)", "headl"), P("Signature", "headl"), P("Flip the MDA default", "headl")],
 [C("<b>Calling station</b>","cellb"), C("VPIP/PFR high, folds little on all streets, rarely raises.","cell"), C("Reverse river-overbet bluffs: size <b>value</b> up 3 streets, bluff ~never. #1/#3 bets lose money vs this player.","cell")],
 [C("<b>Tight over-folder / multitabling reg</b>","cellb"), C("Folds turn/river to pressure, low aggression.","cell"), C("Full MDA/auto-profit mode: small flops, turn barrels, river overbet bluffs (#1, #4, #8).","cell")],
 [C("<b>Passive checker</b>","cellb"), C("Check-call / check-fold lines, caps own range constantly.","cell"), C("Probe turns (#5), small-bet rivers (#2), steal checked-to pots (#1, #10).","cell")],
 [C("<b>Unknown</b>","cellb"), C("No sample yet.","cell"), C("Play the pool/MDA default for the street; tag after ~50-100 relevant decisions, not 5 hands.","cell")],
]
story.append(styled_table(sdata, [150, 165, 208], NAVY))
story.append(two_col(
    [P("<b>MDA workflow (per street)</b>")] + bullets([
        "<b>1.</b> Note pool fold % to this size on this street (HUD/database).",
        "<b>2.</b> Subtract break-even B/(P+B). Positive gap = bluff; negative = value.",
        "<b>3.</b> Pick the street with the widest gap - at micros usually <b>turn/river</b>, not flop.",
        "<b>4.</b> Check segment (above) - a station overrides the pool average."]),
    [P("<b>Rake interaction at &lt;25NL</b>")] + bullets([
        "Rake cap is largest in bb here: subtract expected rake from close bluffs/calls (p.6 tiers).",
        "Flop bluffs that mostly fold to a caller still pay rake when called - prefer lines that win small or build clear value pots.",
        "A break-even river call is a <b>fold</b> at micro rake even before the MDA under-bluff tendency pushes it further that way."])))

story.append(P("Which baseline when? MDF vs MDA vs single-opponent read", "h2"))
wdata = [
 [P("Baseline", "headl"), P("Answers", "headl"), P("Use it when", "headl")],
 [C("<b>MDF</b> (theory floor)","cellb"), C("How often must a defender continue so any-two bluffs cannot auto-profit? Defend at least P/(P+B).","cell"), C("Balanced/thinking opponent; sanity check on your own defence. A floor, not a target hand-by-hand.","cell")],
 [C("<b>MDA pool</b> (this page)","cellb"), C("How often does the <i>average</i> micro pool actually fold/call/bluff on this street to this size?","cell"), C("Unknown opponents at &lt;25NL; default game plan until you have a HUD read on the person.","cell")],
 [C("<b>HUD / observed read</b>","cellb"), C("How often does <i>this</i> player fold/call/bluff?","cell"), C("Tagged stations, nits, maniacs - overrides both baselines for that player.","cell")],
]
story.append(styled_table(wdata, [140, 200, 183], NAVY))
story.append(Spacer(1,4))
story.append(callout("<b>Micro default game plan (unknown opponent, &lt;25NL):</b> &nbsp;<b>Flop:</b> bet value bigger vs callers, bluff small sizes only vs folders - never vs stations. &nbsp;<b>Turn:</b> barrel bricks and probe capped ranges - fold gap opens here. &nbsp;<b>River:</b> bet polar and big with value + blocker bluffs; as defender, fold bluff-catchers more than MDF (pool under-bluffs rivers). &nbsp;Re-check the segment table above before every big river bluff: vs a station, this plan inverts."))


story.append(PageBreak())

# ================= PAGE 8 : EXAMPLES + CHECKLIST =================
hdr5 = Table([[Paragraph("<font face='Helvetica-Bold' size='15' color='#FFFFFF'>WORKED EXAMPLES &amp; TABLE CHECKLIST</font>", S["cell"])]], colWidths=[523])
hdr5.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1),NAVY),("LEFTPADDING",(0,0),(-1,-1),12),("TOPPADDING",(0,0),(-1,-1),8),("BOTTOMPADDING",(0,0),(-1,-1),8),("ROUNDEDCORNERS",[4,4,4,4])]))
story.append(hdr5); story.append(Spacer(1,3))

story.append(P("Three betting examples (Part A in action)", "h2"))
ex = [
 [P("#","head"), P("Spot","headl"), P("Math","headl"), P("Decision","headl")],
 [C("<b>A1</b>","cellbc"), C("<b>Pure bluff:</b> Pot $100, you bet $33 (33%). Opponent folds weak hands often.","cell"), C("FE needed = 33/(100+33) = <b>25%</b>. EV if folds 40%: .4x100 - .6x33 = <b>+$20.2</b> before rake.","cell"), C("<b>Bet.</b> Any bluff profits if FE &gt;25%; at 40% folds it is clear. Small size = cheap bluff.","cell")],
 [C("<b>A2</b>","cellbc"), C("<b>Semi-bluff:</b> Pot $100, flush draw (e~35% to river, but use ~20% this street for caution). Bet $50.","cell"), C("EV = FE x100 + (1-FE)x[.2x200-50]. At FE=20%: 20 + .8x(-10) = <b>+$12</b>. At FE=0%: -$10.","cell"), C("<b>Bet if FE plausible.</b> Equity leg carries it; pure-bluff break-even (33%) is not required.","cell")],
 [C("<b>A3</b>","cellbc"), C("<b>Overbet river:</b> Pot $100, bet $150 into capped range, polarised (value or blocker bluff).","cell"), C("Bluff needs FE =150/250=<b>60%</b>. Caller needs 150/400=<b>37.5%</b> eq. Their bluff-catchers ~25% vs you.","cell"), C("<b>Bet polar range only.</b> Check back medium pairs. Overbet = value+bluffs, never in-between.","cell")],
]
story.append(styled_table(ex,[35,155,165,168],TEAL))

story.append(P("Three facing examples (Part B in action)", "h2"))
ex2 = [
 [P("#","head"), P("Spot","headl"), P("Math","headl"), P("Decision","headl")],
 [C("<b>B1</b>","cellbc"), C("<b>Draw call:</b> Pot $100, facing $50 bet. You have flush draw, ~35% to river, SPR low-ish.","cell"), C("Need 50/200=<b>25%</b> eq. You have ~35% (2 streets) minus dirty-out discount ~30% &gt; 25%.","cell"), C("<b>Call</b> (rake-free). At high rake/micro, margin thinner - still + if implied odds real.","cell")],
 [C("<b>B2</b>","cellbc"), C("<b>River bluff-catcher:</b> Pot $100, facing $100. Your pair beats bluffs only; they bluff 25% of bet range.","cell"), C("Need 100/300=<b>33%</b> eq. You win ~25% vs bet range &lt; 33%.","cell"), C("<b>Fold.</b> Break-even before rake = losing after rake. Blockers could flip it - check them.","cell")],
 [C("<b>B3</b>","cellbc"), C("<b>Min-bet defence:</b> Pot $100, facing $25. You have weak pair / any ace.","cell"), C("Need 25/150=<b>16.7%</b>. Weak pair vs bet range often 30-45% eq.","cell"), C("<b>Call / raise.</b> Folding &gt;80% hands is the auto-profit donation (spot #6).","cell")],
]
story.append(styled_table(ex2,[35,155,165,168],RED))

story.append(P("Mental-math shortcuts (no calculator)", "h2"))
story.append(two_col(
 [P("<b>Betting</b>")] + bullets([
   "FE needed: 33% pot -&gt; 1/4 folds &nbsp;|&nbsp; 50% -&gt; 1/3 &nbsp;|&nbsp; pot -&gt; 1/2 &nbsp;|&nbsp; 2x pot -&gt; 2/3",
   "Bluff:value: half pot ~1:3, pot ~1:2, 150% ~3:5",
   "Outs: equity approx outs x2 (1 street) / outs x4 (2 streets), minus 1-4%"]),
 [P("<b>Facing</b>")] + bullets([
   "Equity needed: 33% pot -&gt; 20% (4:1) &nbsp;|&nbsp; 50% -&gt; 25% (3:1) &nbsp;|&nbsp; pot -&gt; 33% (2:1)",
   "MDF: defend 75% / 67% / 50% at those sizes - or you are exploitable",
   "Close call + high rake = fold. Close bluff + caller = check."])))

story.append(P("Common mistakes checklist - tick before you act", "h2"))
mist = [
 [P("Mistake","headl"), P("Fix","headl"), P("Level","head")],
 [C("Using <b>pot after the bet</b> for call equity (e.g. pot $150 after $50 bet, need 33%)","cell"), C("Use P before bet: need 50/(100+100)=<b>25%</b>. The $50 already out there is not your price.","cell"), C("<b>BEG</b>","cellbc")],
 [C("Folding &gt;80% to min-bets","cell"), C("Defend wide / raise strongest draws (spot #6).","cell"), C("<b>BEG</b>","cellbc")],
 [C("Bluffing into calling stations; value-betting thin vs nits who only call better","cell"), C("Profile first: FE is opponent-specific, not universal.","cell"), C("<b>BEG</b>","cellbc")],
 [C("Overbetting medium hands (one pair)","cell"), C("Overbet = polar only (spot #4). Check back mediums.","cell"), C("<b>INT</b>","cellbc")],
 [C("Calling draws ignoring reverse-implied odds (non-nut flush, weak pair)","cell"), C("Demand premium over pot odds when hit-still-lose risk is high (B3).","cell"), C("<b>INT</b>","cellbc")],
 [C("Ignoring rake on break-even river calls/bluffs at &lt;100NL","cell"), C("Break-even rake-free = fold high-rake. See p.6 tiers; MDA micros p.7.","cell"), C("<b>INT</b>","cellbc")],
 [C("Random bluffs vs blocker-selected bluffs","cell"), C("Pick bluffs that block calls / unblock folds (spot #7).","cell"), C("<b>EXP</b>","cellbc")],
]
story.append(styled_table(mist,[180,250,93],NAVY))
story.append(Spacer(1,3))
story.append(callout("<b>Tear-off summary:</b> &nbsp;<b>Betting:</b> FE needed = B/(P+B). Small bets need few folds - bet wide vs capped ranges. &nbsp;<b>Facing:</b> equity needed = B/(P+2B); defend at least MDF = P/(P+B), raise strong part. &nbsp;<b>Auto-profit:</b> bet/defend when opponent must fold/continue beyond break-even (#1, #4, #6). &nbsp;<b>Rake:</b> break-even = fold at high rake, especially &lt;25NL and 25-100NL thin spots."))
story.append(Spacer(1,3))
story.append(P("Scope &amp; limits: Postflop NLHE-style math, heads-up unless noted. Preflop ranges, ICM/tournament adjustments, multiway adjustments, and opponent modelling sit on top of these formulas - they change e and FE, not the formulas themselves. Rake examples are illustrative; plug in your operator's actual % and cap. This sheet teaches break-even math and common exploits; it does not replace range-vs-range study for specific spots.", "small"))
story.append(P("Levels key: BEGINNER = core frequency &amp; price maths. INTERMEDIATE = range advantage, SPR/implied odds, polar overbets, board anatomy. EXPERT = blocker selection, range-vs-range barrel selection, MDA population exploits, rake-exact EV. Master pp.1-5 and spots #1-6 before #7-12.", "small"))

# ================= APPENDIX: WORKED EXAMPLES =================
def ex_banner(num, title, side, level):
    col = TEAL if side == "BETTING" else (RED if side == "FACING" else NAVY)
    lvlcol = {"BEGINNER": TEAL, "INTERMEDIATE": GOLD, "EXPERT": RED}.get(level, NAVY)
    t = Table([[Paragraph(f"<font face='Helvetica-Bold' size='11' color='#FFFFFF'>EXAMPLE {num} - {title}</font>", S["cell"]),
                Paragraph(f"<font face='Helvetica-Bold' size='8' color='#FFFFFF'>{side} | {level}</font>", S["cellc"])]], colWidths=[390,133])
    t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1),col),("BACKGROUND",(1,0),(1,0),lvlcol),
                           ("LEFTPADDING",(0,0),(0,0),10),("RIGHTPADDING",(1,0),(1,0),6),
                           ("TOPPADDING",(0,0),(-1,-1),6),("BOTTOMPADDING",(0,0),(-1,-1),6),
                           ("VALIGN",(0,0),(-1,-1),"MIDDLE"),("ROUNDEDCORNERS",[4,4,4,4])]))
    return t

def ex_setup(text):
    t = Table([[P(f"<b>Setup:</b> {text}", "cell")]], colWidths=[523])
    t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1),GREY_L),("BOX",(0,0),(-1,-1),0.6,GREY_M),
                           ("LEFTPADDING",(0,0),(-1,-1),9),("RIGHTPADDING",(0,0),(-1,-1),9),
                           ("TOPPADDING",(0,0),(-1,-1),5),("BOTTOMPADDING",(0,0),(-1,-1),5),
                           ("ROUNDEDCORNERS",[4,4,4,4])]))
    return t

def ex_calc(headers, rows, widths, color):
    data = [[P(h, "headl" if i == 0 else "head") for i, h in enumerate(headers)]]
    for r in rows:
        data.append([C(x, "cellb" if j == 0 else "cell") for j, x in enumerate(r)])
    return styled_table(data, widths, color)

def ex_take(text):
    return P(f"<b><font color='#0F766E'>Takeaway:</font></b> {text}", "body")

story.append(PageBreak())
story.append(ex_banner("APPENDIX", "WORKED EXAMPLES - THEORY IN ACTION", "ALL", "INTERMEDIATE"))
story.append(Spacer(1,4))
story.append(P("<b>How to read these:</b> every example follows the same routine - <b>1. Price</b> (look up break-even on p.1) &nbsp;<b>2. Estimate</b> equity e or fold equity FE <i>vs the range that continues</i> &nbsp;<b>3. Plug into EV</b> &nbsp;<b>4. Sensitivity:</b> what if the estimate is wrong? Estimates are stated assumptions for the sake of the arithmetic, not universal facts - your job at the table is to make the same estimate from board, position, history and player type (pp.4, 7). All examples are rake-free unless rake is stated; pot P = pot before the bet.", "body"))
story.append(P("Betting examples (you are the aggressor)", "h2"))

# ---- Ex1 ----
story.append(ex_banner("1", "Same bluff, two sizes - why small can win when pot loses", "BETTING", "BEGINNER")); story.append(Spacer(1,3))
story.append(ex_setup("Flop, pot $100, effective stacks deep. You hold 7d-6d on K-9-4 rainbow: no pair, backdoor draws only (treat e approx 0). Opponent is a tight regular. Estimate: he folds <b>35%</b> to a $33 bet, <b>45%</b> to a $100 pot bet - bigger bets get more folds, but each fold is not free."))
story.append(P("<b>Step 1 Price:</b> $33 = 33% pot needs FE &gt; 33/133 = <b>25%</b>. &nbsp; $100 = pot needs FE &gt; 100/200 = <b>50%</b>. &nbsp;<b>Step 2 EV:</b> EV(bluff) = FE x P - (1-FE) x B.", "body"))
story.append(ex_calc(["Bet", "Math", "EV", "Verdict"], [
 ["$33 (33%)", ".35 x 100 - .65 x 33", "<b>+$13.6</b>", "Bet"],
 ["$100 (pot)", ".45 x 100 - .55 x 100", "<b>-$10.0</b>", "Check/fold the bluff plan"],
 ["$33 if he folds only 20%", ".20 x 100 - .80 x 33", "-$6.4", "No bet - estimate matters"],
], [150, 180, 80, 113], TEAL)); story.append(Spacer(1,3))
story.append(ex_take("Bigger bet bought only +10% folds but tripled the cost when called. Small bets are the cheapest bluffs in poker because their break-even FE is lowest (p.1, p.2-A1). If your FE read is wrong and he calls too much, even the small bluff flips - sensitivity is the lesson, not the size itself."))

# ---- Ex2 ----
story.append(ex_banner("2", "Value-bet sizing: you choose <i>who calls</i>, not just how much", "BETTING", "INTERMEDIATE")); story.append(Spacer(1,3))
story.append(ex_setup("Turn, pot $100. You have top pair, good kicker. Crucially, your equity <b>when called depends on size</b>: small bets get called by draws and weaker pairs (you are ahead), big bets get called mainly by better hands. Estimates per size below."))
story.append(P("<b>Formula:</b> EV(bet) = FE x P + (1-FE) x [ e x (P+2B) - B ]. &nbsp;e = equity vs the <i>calling</i> range at that size.", "body"))
story.append(ex_calc(["Bet", "Assumes: folds / e when called", "EV", "Note"], [
 ["$33", "20% folds, e=65%", "<b>+$79.9</b>", ".2x100 + .8x(.65x166-33)"],
 ["$66", "40% folds, e=55%", "+$77.0", ".4x100 + .6x(.55x232-66)"],
 ["$100", "60% folds, e=45%", "+$74.0", ".6x100 + .4x(.45x300-100)"],
 ["$100 vs caller who calls 95%", "5% folds, e=60%", "<b>+$81.0</b>", "Station flips the answer"],
], [150, 145, 70, 158], TEAL)); story.append(Spacer(1,3))
story.append(ex_take("Vs a thinking opponent small wins here: it keeps worse hands in and keeps better hands from isolating you. Vs a calling station the pot bet wins because he pays the big price with the weaker range anyway. Sizing is a question about the <i>calling range you summon</i>, not about how strong your hand feels. (Checking baseline here is approx +$55 pot equity, so betting beats checking in all rows - the choice is which bet.)"))

story.append(P("Betting examples (continued)", "h1"))
# ---- Ex3 ----
story.append(ex_banner("3", "Semi-bluff: equity pays part of the bill (Ex1 with a draw)", "BETTING", "BEGINNER")); story.append(Spacer(1,3))
story.append(ex_setup("Same pot $100, but now you bet $50 (half pot) with a flush draw. Pure bluff break-even would need 33% folds. Your draw has <b>effective equity e approx 20%</b> if called on this street (discounted from a raw ~35% to the river for future turn costs / dirty outs). Estimate FE = 40%."))
story.append(ex_calc(["Line", "Math", "EV"], [
 ["Semi-bluff FE 40%", ".40x100 + .60x(.20x200-50)", "<b>+$34.0</b>"],
 ["Pure bluff FE 40% (e=0)", ".40x100 - .60x50", "+$10.0"],
 ["Semi-bluff, FE drops to 20%", ".20x100 + .80x(.20x200-50)", "+$12.0"],
 ["Semi-bluff, FE 10% and e only 15%", ".10x100 + .90x(.15x200-50)", "-$8.0 - check/call instead"],
], [180, 220, 123], TEAL)); story.append(Spacer(1,3))
story.append(ex_take("The draw adds +$24 over the identical pure bluff at FE 40%, because being called is no longer an automatic loss. That is why wet boards with draws are bettable at sizes where a pure bluff on a dry board is not - and why the same draw on a board you cannot get folds on (FE 10%, dirty outs) becomes a check/call."))

# ---- Ex4 ----
story.append(ex_banner("4", "Board anatomy: same hand, opposite decision (p.4 in action)", "BETTING", "INTERMEDIATE")); story.append(Spacer(1,3))
story.append(ex_setup("You raised on the button, BB called. You hold A-clubs 5-clubs (ace-high, backdoor flush). Pot $100 on the flop. Two boards, same hand: <b>(a) K-7-2 rainbow</b> dry high; <b>(b) 9-8-7 two-tone</b> wet connected. Range c-bet size $33."))
story.append(ex_calc(["Board", "Anatomy (p.4)", "FE estimate", "EV of $33 bluff"], [
 ["(a) K-7-2 dry", "Raiser: range+nuts. BB folds weak pairs.", "45%", ".45x100-.55x33 = <b>+$26.9: bet</b>"],
 ["(b) 9-8-7 wet", "Caller: straights/draws/sets in BB range.", "15%", ".15x100-.85x33 = <b>-$13.1: check</b>"],
 ["(b) pot bet $100", "Bigger price, still capped range behind.", "25%", ".25x100-.75x100 = -$50.0: worse"],
], [110, 165, 95, 153], TEAL)); story.append(Spacer(1,3))
story.append(ex_take("Hand strength did not change - the board flipped range/nut advantage and therefore plausible FE. On (a) even ace-high is a profitable c-bet (spot #3; bluff-leg EV - backdoors only add equity); on (b) the same cards should check and realise their ace-high/backdoors cheaply. Always run the p.4 scan before the c-bet, not after."))

story.append(ex_banner("5", "River overbet with blockers: counting combos, not feelings", "BETTING", "EXPERT")); story.append(Spacer(1,3))
story.append(ex_setup("River, pot $100, opponent capped: check-called flop and turn, best usual holding is one pair / missed draw. You are polarised: nuts, or a bluff holding a key suit blocker card that removes some of his calling combos."))
story.append(P("<b>Price:</b> bet $150 (150% pot). Bluff needs FE &gt; 150/250 = <b>60%</b>. Caller needs equity &gt; 150/400 = <b>37.5%</b> - but his one pair has only approx 25% equity vs your polar range. Estimate: pool/reg folds <b>70%</b> to this overbet.", "body"))
story.append(ex_calc(["Your hand", "Math", "EV"], [
 ["Blocker bluff $150", ".70x100 - .30x150", "<b>+$25.0</b>"],
 ["Same bluff, pot bet $100 (folds 60%)", ".60x100 - .40x100", "+$20.0"],
 ["Nuts, overbet $150 (called 30%, e=75%)", ".70x100 + .30x(.75x400-150)", "+$115 (vs +$104 at pot size)"],
 ["Bluff if he actually folds only 50%", ".50x100 - .50x150", "-$25.0"],
], [190, 200, 133], TEAL)); story.append(Spacer(1,3))
story.append(ex_take("Overbet bluffs only work polarised and vs capped ranges (spot #4): the caller needs 37.5% equity he usually does not have, so FE clears 60%. Blockers (spot #7) push real FE up further by removing his call combos. Vs an uncapped range that can call with sets/straights, the same overbet is a donation - the last row is the sensitivity check."))

# ---- Ex6 ----
story.append(ex_banner("6", "Turn a showdown hand into a river bluff (spot #2)", "BETTING", "BEGINNER")); story.append(Spacer(1,3))
story.append(ex_setup("River, pot $200, opponent has checked twice. You hold a weak/medium pair: it beats his bluffs but loses to any value he checks down. If you check, estimate you win the $200 showdown only <b>30%</b> of the time (his checking range is mostly better pairs). Bet $66 (33% of pot): estimate he folds 70% (mostly better pairs that fear your range), calls 30% only with value."))
story.append(ex_calc(["River action", "Math", "EV (pot profit) / $200 at stake"], [
 ["Check", ".30 x 200", "+$60.0"],
 ["Bet $66, folds 70%", ".70x200 + .30x(-66)", "<b>+$120.2</b>"],
 ["Bet $66, he calls 70% with e=40% for you", ".30x200 + .70x(.40x332-66)", "+$106.8"],
], [180, 210, 133], TEAL)); story.append(Spacer(1,3))
story.append(ex_take("Checking a medium pair feels safe but surrenders the pot 70% of the time here. The small bet flips the roles: now <i>he</i> must continue with a hand that needs only 20% equity to call $66 into $200 - yet players fold better pairs to any aggression far more than that. Even if he calls wide, your pair still profits in row 3. Spot #2 is the mirror of spot #1."))

story.append(P("Facing-a-bet examples (you are the defender)", "h1"))
# ---- Ex7 ----
story.append(ex_banner("7", "Draw call: pot odds on the turn, then implied odds save or sink it", "FACING", "INTERMEDIATE")); story.append(Spacer(1,3))
story.append(ex_setup("Turn, pot $200, you face a $100 pot bet with a flush draw (9 outs). Effective stacks: $300 behind. Opponent has top pair and will pay off on the river with it if the flush lands (estimate: you win an extra $150 net on later streets when you hit). One of your outs may pair the board (2 of the 9 are 'dirty')."))
story.append(P("<b>Step 1 Price:</b> pot bet needs equity &gt; 100/(200+200) = <b>25%</b>. &nbsp;<b>Step 2 Raw equity:</b> 9 outs hit by river approx <b>19%</b> (p.2 outs table). &nbsp;EV(call, no future action) = e x (P+2B) - B = .19x400 - 100 = <b>-$24</b>. Raw pot odds say fold.", "body"))
story.append(ex_calc(["Adjustment", "Math (approx)", "Verdict"], [
 ["Implied odds +$150 when hit", "-24 + .19x150 = +$4.5", "Barely call"],
 ["Reverse-implied: clean outs 7, hit 15%", ".15x400-100 + .15x150 = -$17.5", "Fold"],
 ["No payoff hand for villain (implied = 0)", "-$24 (row 1, no bonus)", "Fold"],
], [180, 210, 133], RED)); story.append(Spacer(1,3))
story.append(ex_take("Implied odds are not a vibe - they are an expected dollar amount, hit% x extra won when you hit, which must also survive dirty-out discounts (p.3-B3). Deep stacks + an opponent with a paying hand = call; short stacks or a dry board where your flush rarely gets paid = fold the identical draw."))

# ---- Ex8 ----
story.append(ex_banner("8", "MDF defence: folding 90% to a $33 bet is donating $86.70 a bluff", "FACING", "BEGINNER")); story.append(Spacer(1,3))
story.append(ex_setup("Pot $100, opponent bets $33 (33%). You are in the BB. Break-even FE for his bluff = 33/133 = <b>25%</b>, so MDF says defend at least <b>75%</b> (fold at most 25%) - see p.3. Compare two defence frequencies for your range (100 combos)."))
story.append(ex_calc(["Your defence", "His bluff EV per bluff", "Meaning"], [
 ["Fold 90% / defend 10%", ".90x100 - .10x33 = <b>+$86.7</b>", "Any two cards print vs you"],
 ["Defend MDF: fold 25%", ".25x100 - .75x33 = +$0.3", "Bluffs break even (rake-free)"],
], [160, 180, 183], RED)); story.append(Spacer(1,3))
story.append(P("<b>How to defend 75% without calling with trash:</b> of 100 combos facing - fold worst ~25 (no pair/draw/backdoor), <b>call ~60</b> (any pair, draw, ace, overcards with backdoors), <b>raise ~15</b> (sets, top pairs, nutty draws, blocker bluffs). Raising flips the FE math back onto him (p.3-B4). At micro rake (p.7) defend slightly less - fold the weakest calls first - but 90% folding is never right at this price (spot #6).", "body"))
story.append(ex_take("MDF is a <i>frequency floor</i>, not 'call with 75% equity'. Small bets demand wide defence precisely because the bettor needs only 25% folds. The common micro leak is not calling too much vs $33 - it is auto-folding everything but strong hands."))

# ---- Ex9 ----
story.append(ex_banner("9", "River bluff-catcher: blockers can argue <i>for a fold</i>", "FACING", "EXPERT")); story.append(Spacer(1,3))
story.append(ex_setup("River, pot $200, you face a $200 pot bet holding a K-pair bluff-catcher (beats bluffs only). Needed equity = 200/600 = <b>33.3%</b>. Opponent betting range (combo estimate): <b>80 value combos, 40 bluff combos</b> - a paired hand facing this range has e = 40/120 = 33.3%, exactly break-even before rake."))
story.append(ex_calc(["Your holding", "Combo recount", "e vs betting range / call?"], [
 ["Neutral card (no blocker effect)", "Value 80, bluffs 40", "33.3% - break-even; <b>fold at high rake</b>"],
 ["You hold card in 20% of his <i>bluffs</i>", "Bluffs 40-&gt;32, value 80", "28.6% - <b>fold</b> (blocker hurts you)"],
 ["You hold card in 20% of his <i>value</i>", "Value 80-&gt;64, bluffs 40", "38.5% - <b>call</b> (blocker helps you)"],
], [170, 160, 193], RED)); story.append(Spacer(1,3))
story.append(ex_take("A 'blocker' is not automatically good: it helps only if the card removes <i>value</i> combos (or adds bluff combos) from his range, and hurts if it removes his bluffs. Count combos in the two piles separately (p.3-B5). At high rake the neutral row is a fold - break-even rake-free is losing after the rake tax (p.6)."))

# ---- Ex10 ----
story.append(ex_banner("10", "Facing an overbet: MDF assumes balance, ranges do not", "FACING", "INTERMEDIATE")); story.append(Spacer(1,3))
story.append(ex_setup("River, pot $100, opponent overbets $150. You hold a medium pair: equity ~85% vs his bluffs, ~20% vs his value. Needed equity to call = 150/400 = <b>37.5%</b>. MDF (defend 40%) assumes he bluffs enough to make you indifferent - solve for the bluff fraction f that does it: e = .20 + .65f &gt;= .375 needs <b>f &gt;= 27%</b>."))
story.append(ex_calc(["His actual bluff share", "Your equity e", "EV(call) = e x 400 - 150"], [
 ["20% bluffs (typical micro pool, p.7)", ".2x.85+.8x.20 = 33.0%", "<b>-$18.0: fold</b>"],
 ["27% bluffs (break-even point)", ".27x.85+.73x.20 = 37.6% approx", "+$0.4 approx: indifferent"],
 ["50% bluffs (bluff-heavy reg)", "52.5%", "<b>+$60.0: call</b>"],
], [180, 160, 183], RED)); story.append(Spacer(1,3))
story.append(ex_take("MDF tells you what a <i>balanced</i> bettor must do; it does not promise your opponent is balanced. Estimate f from board (who has the nuts, p.4), history, and pool tendencies (p.7 river under-bluffing). If f is below ~27% in this spot, folding a medium pair to an overbet is correct even though it 'over-folds vs MDF'."))

# ---- Ex11 ----
story.append(ex_banner("11", "Micro MDA in one hand: the same weak hand, three streets", "BETTING", "EXPERT")); story.append(Spacer(1,3))
story.append(ex_setup("NL10, pot $6, effective stacks $10. You are IP with a weak hand (no pair, small backdoors) and known pool tendencies (p.7): pool folds only <b>18%</b> on the flop to 33% bets (over-calls), <b>45%</b> on the turn to half-pot, <b>68%</b> on the river to 150%. GG Rush rake (p.13) is deducted from pots you win by a fold: 5% capped $0.30 at NL10 + $0.05 Cash Drop fee on 30bb+ final pots - EVs below are rake-adjusted on fold-wins."))
story.append(ex_calc(["Street & action", "Break-even FE vs pool fold%", "EV"], [
 ["Flop: bet $2 into $6 (33%)", "Needs 25%; pool folds 18% (gap -7%)", ".18x(6-.35)-.82x2 = <b>-$0.62: check</b>"],
 ["Turn (checked thru): bet $3 into $6 (50%)", "Needs 33%; pool folds 45% (gap +12%)", ".45x(6-.35)-.55x3 = <b>+$0.89: bet</b>"],
 ["River (called, pot $12): bet $18 (150%)", "Needs 60%; pool folds 68% (gap +8%)", ".68x(12-.35)-.32x18 = <b>+$2.16: bet</b>"],
], [170, 170, 183], RED)); story.append(Spacer(1,3))
story.append(ex_take("Street is part of the spot: a flop bluff that is auto-loss vs over-calling micros becomes a turn probe and a river overbet because the pool fold gap widens street by street (p.7). Reverse every play vs a calling station - segmentation (p.7) overrides pool defaults."))

# ---- Ex12 ----
story.append(ex_banner("12", "Turn card flips the barrel: ace vs brick on the same line", "BETTING", "INTERMEDIATE")); story.append(Spacer(1,3))
story.append(ex_setup("You c-bet $33 into $100 on K-7-2 rainbow with AK (top pair/overcards). BB calls: pot $166. Your AK has showdown equity but also bluff/barrel value. Turn choice: bet $124 (75% of pot; FE needed = 124/290 = <b>42.9%</b>)."))
story.append(ex_calc(["Turn card", "Anatomy shift (p.4)", "EV of barrel (bluff portion)"], [
 ["A (overcard)", "You gain AA/AK combos; his pairs lose relative value. FE est. 55%.", ".55x166-.45x124 = <b>+$35.5: barrel</b>"],
 ["3 (brick, repeats low)", "Nobody improves; his calling range unchanged. FE est. 25%.", ".25x166-.75x124 = -$51.5: check"],
 ["3 with small bet $55 (33%)", "Needs only 25% folds at small size; est. 35%.", ".35x166-.65x55 = +$22.4: small bettable"],
], [120, 210, 193], TEAL)); story.append(Spacer(1,3))
story.append(ex_take("Barrelling is not 'continue because I bet flop' - it is a fresh FE decision on a fresh board (spots #5/#8). The ace turn creates nut/range advantage and protection; the brick creates neither. Resize down or check bricks, bet improving cards, and never pay a 75%-pot price for a 25%-fold read."))
story.append(callout("<b>30-second routine for every decision (all 12 examples):</b> &nbsp;1) Price: equity needed B/(P+2B) or FE needed B/(P+B) (p.1). &nbsp;2) Board: who has range/nut advantage now (p.4)? &nbsp;3) Range: equity/FE vs the <i>continuing</i> range - and at micros, vs the pool gap (p.7). &nbsp;4) EV arithmetic, then sensitivity: flip the estimate - does the decision survive? &nbsp;If not, pick the size/action whose EV is robust to the estimate being wrong."))




story.append(P("Practice drills - do the arithmetic before reading the answer", "h2"))
story.append(P("All rake-free unless stated. Routine: <b>price -&gt; estimate -&gt; EV -&gt; verdict</b> (30 seconds each). Cover the right column until you have committed to a number.", "body"))
ddata = [
 [P("#", "head"), P("Scenario", "headl"), P("Answer (price / EV / verdict)", "headl")],
 [C("<b>D1</b>","cellbc"), C("Pot $80. Pure bluff bet $40. You estimate <b>30% folds</b>.","cell"), C("Needs FE 40/(80+40)=33%. EV=.3x80-.7x40=<b>-$4.0: do not bluff</b> at this read.","cell")],
 [C("<b>D2</b>","cellbc"), C("Pot $150, facing $50 bet. Your draw/hand equity vs his betting range = <b>30%</b>, no future action (river).","cell"), C("Needs 50/250=20%. EV=.3x250-50=<b>+$25: call</b> (before rake).","cell")],
 [C("<b>D3</b>","cellbc"), C("River pot $120, facing $120 pot bet. Your catcher beats bluffs only; you estimate he bluffs <b>25%</b> of his betting range.","cell"), C("Needs 33%. Your e approx 25% &lt; 33%: <b>fold</b> (even worse after rake).","cell")],
 [C("<b>D4</b>","cellbc"), C("Facing a <b>75%-pot bet</b>: what is MDF and max fold %?","cell"), C("MDF=P/(P+B)=<b>57% defend</b>; fold at most <b>43%</b> or any-two bluffs profit.","cell")],
 [C("<b>D5</b>","cellbc"), C("Pot $100, semi-bluff pot bet $100 with draw (e=25% if called). Est. <b>45% folds</b>.","cell"), C("EV=.45x100+.55x(.25x300-100)=<b>+$31.3: bet</b> - equity leg helps.","cell")],
 [C("<b>D6</b>","cellbc"), C("Pot $100, river overbet bluff $200. Est. folds <b>60%</b> (capped range).","cell"), C("Needs FE 200/300=66.7%. EV=.6x100-.4x200=<b>-$20: pass</b> - overbet too big for this read.","cell")],
]
story.append(styled_table(ddata, [38, 230, 255], GOLD))
story.append(Spacer(1,4))
story.append(callout("<b>Formula recap (tear-off):</b> &nbsp;Caller needs <b>e &gt; B/(P+2B)</b> &nbsp;|&nbsp; Bluff needs <b>FE &gt; B/(P+B)</b> &nbsp;|&nbsp; <b>MDF = P/(P+B)</b> (fold at most B/(P+B)) &nbsp;|&nbsp; <b>EV(bet) = FE x P + (1-FE) x [e x (P+2B) - B]</b> &nbsp;|&nbsp; <b>EV(call) = e x (P+2B) - B</b> (+ implied - reverse-implied, - rake). &nbsp;Board anatomy (p.4) sets e/FE; MDA at micros (p.7) sets pool FE; rake (p.6) can flip any break-even answer."))
story.append(P("If D1-D6 take under 30 seconds each with the formulas above, you have the mechanics. The remaining skill is the estimates: reading ranges, boards and opponents well enough to plug in the right e and FE. That is what pp.3-7 train.", "body"))

# ================= GG RUSH & CASH ADDENDUM =================
story.append(PageBreak())
rhdr = Table([[Paragraph("<font face='Helvetica-Bold' size='15' color='#FFFFFF'>GGPOKER RUSH &amp; CASH NL5/NL10 ADDENDUM (100BB)</font>", S["cell"])]], colWidths=[523])
rhdr.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1),NAVY),("LEFTPADDING",(0,0),(-1,-1),12),("TOPPADDING",(0,0),(-1,-1),8),("BOTTOMPADDING",(0,0),(-1,-1),8),("ROUNDEDCORNERS",[4,4,4,4])]))
story.append(rhdr); story.append(Spacer(1,4))
story.append(P("For: GGPoker NLHE Rush &amp; Cash, <b>$0.02/$0.05 (NL5, bb = $0.05)</b> and <b>$0.05/$0.10 (NL10, bb = $0.10)</b>, 6-max, <b>100bb buy-ins</b>, anonymous fast-fold pool. Generic pp.1-12 still apply; this page replaces the generic rake assumptions on p.6 for these games. Check the table-info screen in your client - licensed markets/promotions can differ, and some GG guides report eligible Hold'em pots of 30bb+ also contribute 1bb to a Bad Beat Jackpot separate from the rake cap.", "body"))
rdata = [
 [P("Rush &amp; Cash rule", "headl"), P("NL5", "head"), P("NL10", "head"), P("Implication", "headl")],
 [C("<b>Rake</b> 5% of pot, <b>cap 3bb</b> (flat, all stakes)", "cellb"), C("$0.15"), C("$0.30"), C("Cap reached at a <b>60bb pot</b>. Regular GG 6-max caps at these stakes are far higher for multiway pots (about 10bb with 5+ players dealt in; heads-up caps are lower), so large multiway Rush pots are relatively cheaper.", "cell")],
 [C("<b>Cash Drop fee</b> 0.5bb from pots <b>30bb+</b>", "cellb"), C("$0.025"), C("$0.05"), C("A step-cost at 30bb: building a 25bb pot into 35bb is more expensive than a smooth 5% model suggests. Cash Drops are redistributed randomly - do not chase them.", "cell")],
 [C("<b>Preflop rake</b>", "cellb"), C("5% capped"), C("5% capped"), C("<b>Single-raised pot ending preflop: no rake.</b> <b>3-bet pot: raked even if it ends preflop.</b> Steal opens are rake-free if they fold out; 3-bet bluffs that take it down still pay.", "cell")],
]
story.append(styled_table(rdata, [165, 65, 65, 228], NAVY))
story.append(P("Worked rake examples at NL10 (rake + Cash Drop fee only)", "h2"))
edata = [
 [P("Final pot", "head"), P("Rake", "head"), P("+ Cash Drop fee", "head"), P("Total taken", "head"), P("Effective %", "head")],
 [C("<b>20bb ($2)</b>","cellbc"), C("$0.10"), C("$0"), C("$0.10"), C("<b>5.0%</b>","cellbc")],
 [C("<b>30bb ($3)</b>","cellbc"), C("$0.15"), C("$0.05"), C("$0.20"), C("<b>6.7%</b>","cellbc")],
 [C("<b>60bb ($6)</b>","cellbc"), C("$0.30 cap"), C("$0.05"), C("$0.35"), C("<b>5.8%</b>","cellbc")],
 [C("<b>100bb ($10)</b>","cellbc"), C("$0.30 cap"), C("$0.05"), C("$0.35"), C("<b>3.5%</b>","cellbc")],
]
story.append(styled_table(edata, [105, 100, 110, 100, 108], TEAL))
story.append(P("<b>Adjusted EV formulas (use these at NL5/NL10):</b>", "h3"))
story.append(callout("<b>Bluff:</b> EV = FE x [P - rake(P+B) - fee] - (1-FE) x B &nbsp;&nbsp;|&nbsp;&nbsp; <b>Call:</b> EV = e x [(P+B) - rake(P+2B) - fee] - (1-e) x B, where rake(x) = min(5% x, 3bb) and fee = 0.5bb if final pot &gt;= 30bb else 0. Work in bb first, convert at the end. If your market also deducts a Bad Beat Jackpot contribution, add it inside the brackets.", GOLD_L, GOLD))
story.append(P("How this changes the generic advice", "h2"))
for b in [
 "<b>Thin medium pots (20-40bb) are the rake trap</b> - exactly the generic p.6 warning, sharpened by the 30bb fee step. Break-even river calls and thin turn value bets here should be folds/bet less.",
 "<b>Clear big pots (60bb+) are relatively cheaper</b> (cap binds). Do not under-bet strong value purely from rake fear in 100bb pots; the cap means extra pot growth on the river is taxed less at the margin.",
 "<b>Steals vs 3-bets:</b> open-raising to take the blinds unraked is profitable wider; a 3-bet bluff that folds everyone out was still raked - demand a little more fold equity / blocker quality than the rake-free p.1 table implies.",
 "<b>Rakeback:</b> GG Ocean Rewards returns part of rake/fees by tier, adjusted by opaque player-value factors (winners typically get less). Effective rake = paid rake x (1 - your actual cashback %). Check your tier in the client; do not price decisions off headline maximum cashback.",
 "<b>Fast-fold pool:</b> opponents rotate every hand and third-party HUDs are not available, so p.7 MDA *pool* defaults matter more than reads on individuals. Volume is 200-300 hands/hour/table - rake/hour is large even when rake/hand is capped, so marginal burn spots add up fast.",
 "<b>100bb note:</b> your buy-in keeps the cheatsheet's SPR assumptions valid. (At the shorter default Rush buy-ins found in some lobbies, cut speculative implied-odds calls - pp.3, Example 7.)",
]:
    story.append(P(f"<font color='#0F766E'><b>-</b></font>&nbsp;&nbsp;{b}", "body"))

story.append(PageBreak())
story.append(P("Preflop playbook - RFI by seat (6-max, 100bb, GG Rush NL5/NL10)", "h1"))
story.append(P("This playbook replaces judgement calls with rules: <b>if a hand is not listed for your exact spot, fold it.</b> No exceptions and no opponent-dependent adjustments - the Rush pool is anonymous, so play the table as written against everyone. Sizes: open <b>2.5bb</b> (2.2bb allowed on BTN/SB), 3-bet <b>9bb in position / 11bb out of position</b> vs a 2.5bb open, 4-bet <b>22-25bb</b> (jam if effective stacks &lt;60bb). Shorthand: <b>77+</b> = 77..AA; <b>AK</b> = AKs+AKo; <b>AQ+</b> = AQs/AQo and above; <b>A2s+</b> = A2s..AKs; <b>K9s+</b> = K9s..KQs; <b>98s+</b> = 98s, T9s, JTs, QJs, KQs... Percentages are approximate combo shares.", "body"))
rfidata2 = [
 [P("Folded to hero", "head"), P("RFI %", "head"), P("Raise (open) with exactly these hands - fold everything else", "headl")],
 [C("<b>UTG</b>","cellbc"), C("12-14%"), C("<b>99+, AK, AQ, AJs, A2s-AKs (all suited aces), KQs</b>")],
 [C("<b>HJ</b>","cellbc"), C("16-19%"), C("<b>77+, ATs+, A2s-AKs, AK, AQ, KQs, KJs, QJs, JTs, 98s</b>")],
 [C("<b>CO</b>","cellbc"), C("24-29%"), C("<b>22+, A2s-AKs, ATo+, K9s+, KTo+, Q9s+, QTo, J9s+, T9s, 98s, 87s, 76s, 65s</b>")],
 [C("<b>BTN</b>","cellbc"), C("40-46%"), C("<b>22+, A2s-AKs, A8o+, K7s+, K9o+, Q9s+, Q9o, J8s+, J9o, T8s+, T9o, 98s, 87s, 76s, 65s, 54s</b>")],
 [C("<b>SB</b>","cellbc"), C("32-38%"), C("<b>22+, A2s-AKs, A8o+, K9s+, KJo+, Q9s+, QTo+, J9s+, T9s, 98s, 87s, 76s, 65s</b> &nbsp;then fold to a BB 3-bet with everything except the facing-3bet continue list on the facing-3bet table")],
 [C("<b>BB</b>","cellbc"), C("-"), C("No RFI. Use the vs-RFI matrix below (you already have 1bb in the pot).")],
]
story.append(styled_table(rfidata2, [95, 62, 366], NAVY))
story.append(callout("<b>Hard rules (no judgement calls):</b> &nbsp;1) Never open-limp. &nbsp;2) Unlisted hand = fold. &nbsp;3) If a caller sits between the raiser and you, do not use the heads-up matrix row - use the open+caller rules on the last preflop page. &nbsp;4) 100bb means small pairs are in the call lists exactly where written - do not set-mine with a pair listed as a fold."))

story.append(PageBreak())
story.append(P("Preflop playbook - vs RFI matrix (hero vs raiser, exactly as written)", "h1"))
story.append(P("Raiser opened to 2.5bb, no other callers. <b>3-bet</b> = raise to 9bb IP / 11bb OOP. <b>Call</b> = call the 2.5bb. <b>Fold = every hand not listed in the 3-bet or Call column.</b> Later seat = in position on the raiser.", "body"))
mx = [
 [P("Hero vs Raiser", "head"), P("3-bet", "headl"), P("Call", "headl"), P("Fold (everything else)", "headl")],
 [C("<b>HJ vs UTG</b>","cellb"), C("<b>QQ+, AK</b>"), C("JJ, TT, 99, AQs, AQo, KQs"), C("88-, AJs, ATs and all else")],
 [C("<b>CO vs UTG</b>","cellb"), C("<b>QQ+, AK, AQs</b>"), C("JJ, TT, 99, 88, AQo, AJs, KQs"), C("77-, ATs, KJs and all else")],
 [C("<b>CO vs HJ</b>","cellb"), C("<b>TT+, AQ+, AK</b>"), C("99-22, A2s-A9s, AJs, ATs, KQs, KJs, QJs, JTs, 98s"), C("KTo, QTo, 87s- and all else (AJo folds - 3-bet column AQ+ means AQo/AQs and above)")],
 [C("<b>BTN vs UTG</b>","cellb"), C("<b>TT+, AQ+, AK</b>"), C("99-22, AJs, ATs, A9s, A8s, KQs, KJs, QJs, JTs, T9s, 98s, 87s, 76s"), C("AJo/AQ covered above; ATo, KTo, QTo, A2s-A7s, 65s- and all else")],
 [C("<b>BTN vs HJ</b>","cellb"), C("<b>99+, AQs+, AK, AQo, ATs</b>"), C("88-22, A2s-A9s, KJs, KTs, QJs, QTs, JTs, J9s, T9s, 98s, 87s, 76s, 65s"), C("KTo, QTo, K9s and all else (AJo folds)")],
 [C("<b>BTN vs CO</b>","cellb"), C("<b>88+, A8s+, ATo+, K9s+, KTo+, Q9s+, J9s+, T9s, 98s</b>"), C("77-22, A2s-A7s, K7s, K8s, Q8s, J7s, J8s, T8s, 87s, 76s, 65s, 54s"), C("All other offsuit trash and weak suited kings (K6s-)")],
 [C("<b>SB vs UTG</b>","cellb"), C("<b>QQ+, AK</b>"), C("JJ, TT, AQs"), C("99-, AQo and all else")],
 [C("<b>SB vs HJ</b>","cellb"), C("<b>QQ+, AK, AQs</b>"), C("JJ, TT, 99"), C("AQo, 88- and all else")],
 [C("<b>SB vs CO</b>","cellb"), C("<b>TT+, AQ+, AK</b>"), C("99-77, AJs"), C("66-, ATs, KQs and all else")],
 [C("<b>SB vs BTN</b>","cellb"), C("<b>88+, AQs+, AK, AQo, ATs, KQs, A2s-A5s</b>"), C("77-22, A6s-A9s, KJs, QJs, JTs, 98s"), C("AJo is in AQo+ (3-bet); ATo, KTo, QTo, 87s- and all else fold")],
]
story.append(styled_table(mx, [92, 145, 155, 131], TEAL))
story.append(P("Notes on the matrix above: <b>AJo</b> is only ever a 3-bet where AQ+ is listed (AQ+ means AQo/AQs and above - AJo is below AQ and folds unless listed in a Call column). <b>Suited aces A6s-A9s</b> are calls where listed; <b>A2s-A5s</b> are 3-bets only where listed, otherwise folds/calls exactly as written. Pairs below the 3-bet threshold are calls only where the Call column includes them - there is no general set-mining permission.", "body"))

story.append(PageBreak())
mx2 = [
 [P("Hero vs Raiser", "head"), P("3-bet", "headl"), P("Call", "headl"), P("Fold (everything else)", "headl")],
 [C("<b>BB vs UTG</b>","cellb"), C("<b>QQ+, AK</b>"), C("JJ, TT, 99, AQs"), C("AQo, 88- and all else")],
 [C("<b>BB vs HJ</b>","cellb"), C("<b>TT+, AQ+, AK</b>"), C("99-77, AJs, KQs"), C("ATs, KJs, QJs, 98s and all else")],
 [C("<b>BB vs CO</b>","cellb"), C("<b>99+, ATs+, AQo+, AK, KQs, A2s-A5s</b>"), C("88-22, A6s-A9s, KJs, KTs, QJs, QTs, JTs, J9s, T9s, 98s, 87s, 76s"), C("AJo is in AQo+ (3-bet); ATo, KTo, QTo, 65s- and all else fold")],
 [C("<b>BB vs BTN</b>","cellb"), C("<b>77+, A8s+, ATo+, K9s+, KTo+, Q9s+, J9s+, T9s, 98s, A2s-A5s</b>"), C("66-22, A6s-A7s, K7s, K8s, Q7s, Q8s, J7s, J8s, T8s, 87s, 76s, 65s, 54s"), C("All other offsuit hands (incl. K8o-, Q8o-, J8o-) and K6s-")],
 [C("<b>BB vs SB</b>","cellb"), C("<b>22+, A2s-AKs, A8o+, K9s+, KTo+, Q9s+, J9s+, T9s, 98s, 87s</b>"), C("<b>A2o-A7o, K7o, K8o, Q7o, Q8o, J7o, J8o, T7o, T8o, 97s, 86s, 75s, 64s, 63s, 53s</b>"), C("All remaining trash (72o, K2o, 92o...) - fold and surrender the blind")],
]
story.append(styled_table(mx2, [92, 160, 140, 131], RED))
story.append(P("Facing a 3-bet (you opened, heads-up vs the 3-bettor)", "h2"))
f3 = [
 [P("You opened", "head"), P("4-bet to 22-25bb (jam if eff. &lt;60bb)", "headl"), P("Call the 3-bet", "headl"), P("Fold everything else, incl. the rest of your open range", "headl")],
 [C("<b>UTG</b>","cellbc"), C("<b>QQ+, AK</b>"), C("JJ, TT, AQs"), C("99, AQo, AJs, A2s-A5s, KQs and all else")],
 [C("<b>HJ</b>","cellbc"), C("<b>QQ+, AK, AQs</b>"), C("JJ, TT, 99, AQo"), C("88, 77, ATs, KJs, QJs, JTs, 98s and all else")],
 [C("<b>CO</b>","cellbc"), C("<b>TT+, AQ+, AK</b>"), C("99-77, A2s-A5s, KQs, KJs"), C("AJs, ATs, 98s, 87s, 76s, 65s, small pairs 66-22 and all else")],
 [C("<b>BTN</b>","cellbc"), C("<b>99+, AQ+, AK, A2s-A5s</b>"), C("88-77, AJs, KQs, KJs, ATo"), C("66-22, A6s-A9s, all suited connectors 87s-54s, K9o/Q9o/J9o/T9o and all else")],
 [C("<b>SB</b>","cellbc"), C("<b>QQ+, AK</b>"), C("JJ, TT, AQs"), C("99, AQo and the entire rest of the SB steal range")],
]
story.append(styled_table(f3, [82, 150, 140, 151], NAVY))
story.append(P("<b>Notes:</b> <b>(1)</b> This table applies whoever makes the 3-bet, including the BB (e.g. you opened BTN or SB and the BB 3-bets): do not widen your Call column just because the 3-bettor is in a blind. <b>(2)</b> If a player <i>called</i> your open before the 3-bet (open + caller, then a squeeze 3-bet), delete the Call column for your row: 4-bet only the hands in that row's 4-bet column and fold the rest of your open range.", "body"))
story.append(P("Calling an all-in after your 4-bet (villain 5-bet jams, 100bb effective)", "h2"))
story.append(P("You invested ~24bb with the 4-bet, so calling a jam costs ~76bb more into a ~201bb pot: you need roughly <b>38% equity</b> vs the jam range. Assume a typical NL5/NL10 jam range of QQ+, AK (occasionally JJ/AQs):", "body"))
jamdata = [
 [P("Your hand", "headl"), P("Approx. equity vs jam range", "head"), P("Action", "headl")],
 [C("<b>AA, KK</b>","cellb"), C("65-85%"), C("<b>Call</b>")],
 [C("<b>QQ</b>","cellb"), C("~50%"), C("<b>Call</b>")],
 [C("<b>AKs, AQs</b>","cellb"), C("~40-45% / ~40%"), C("<b>Call</b>")],
 [C("<b>AKo</b>","cellb"), C("~35-37%"), C("<b>Fold</b> - call only if villain demonstrably jams wider than QQ+/AK")],
 [C("<b>JJ, TT, AQo, 4-bet bluffs (e.g. A5s)</b>","cellb"), C("&lt;35%"), C("<b>Fold</b> - a 4-bet bluff never calls a jam")],
]
story.append(styled_table(jamdata, [180, 150, 193], RED))
story.append(P("<b>Exception - shorter stacks:</b> at &lt;60bb effective the calling price falls to ~25-30% equity, so <b>JJ and AKo become calls too</b> (QQ/AK/AQs already call). At 100bb, JJ only becomes a call if the jam range demonstrably includes JJ/AQs/light jams.", "body"))

story.append(PageBreak())
story.append(P("Preflop playbook - limps, cold callers, squeezes (deterministic rules)", "h1"))
limp = [
 [P("Spot", "head"), P("Raise with exactly these hands", "headl"), P("Call / check", "headl"), P("Fold", "headl")],
 [C("<b>BTN vs 1+ limper(s)</b>","cellb"), C("<b>Isolate to 5bb:</b> 22+, A2s-AKs, A8o+, K9s+, KTo+, Q9s+, J9s+, T9s, 98s-54s"), C("None"), C("Everything else")],
 [C("<b>CO vs limp(s) ahead</b>","cellb"), C("<b>Isolate to 5bb:</b> 22+, A2s-AKs, ATo+, K9s+, Q9s+, J9s+, T9s, 98s, 87s"), C("None"), C("Everything else (incl. 76s, 65s, KTo/QTo)")],
 [C("<b>HJ vs UTG limp</b>","cellb"), C("<b>Raise to 5bb:</b> 77+, ATs+, A2s-AKs, AK, AQ, KQs, KJs, QJs, JTs, 98s (your HJ RFI list)"), C("None"), C("Everything else")],
 [C("<b>SB vs limp(s) (+BB)</b>","cellb"), C("<b>Raise to 5bb:</b> your SB RFI list (22+, A2s-AKs, A8o+, K9s+, KJo+, Q9s+, QTo+, J9s+, T9s, 98s, 87s, 76s, 65s)"), C("None - never complete"), C("Everything else")],
 [C("<b>BB vs limp(s)</b>","cellb"), C("<b>Raise to 10bb:</b> 99+, AK, AQ, AJs"), C("<b>Check (free flop) with every other hand</b>"), C("- (no fold - checking is the default)")],
]
story.append(styled_table(limp, [120, 210, 90, 103], TEAL))
story.append(P("Open + cold caller(s) - your action in the seat after the caller(s)", "h2"))
for b in [
 "<b>In position (BTN/CO after an early open + caller):</b> 3-bet only <b>QQ+, AK, AQs</b>. Call only <b>JJ, TT, 99, AQo, AJs, KQs</b>. Fold everything else. There is no squeeze-bluff in this playbook.",
 "<b>Out of position (SB/BB facing open + caller):</b> 3-bet only <b>QQ+, AK</b>. Call only <b>JJ, TT, AQs</b>. Fold everything else.",
 "<b>You opened, got called, then a 3-bet comes from a later seat:</b> use the facing-3-bet table, but move every Call hand to Fold if a cold caller is also yet to act behind you.",
 "<b>After a 3-bet and a call (you are next):</b> 4-bet only <b>AA, KK, AK</b>. Fold everything else, including QQ and AKo - no exceptions in this playbook at NL5/NL10.",
]:
    story.append(P(f"<font color='#0F766E'><b>-</b></font>&nbsp;&nbsp;{b}", "body"))
story.append(callout("<b>How to use this section at the table (10 seconds):</b> &nbsp;1) Whose action and what happened before you? &nbsp;2) Find that exact hero-vs-raiser (or limp / facing-3-bet) row. &nbsp;3) Is your hand written in the Raise/3-bet column, the Call column - or neither? Neither = fold. That is the whole system."))

doc = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=36, rightMargin=36, topMargin=28, bottomMargin=40,
                        title="Hold'em Poker Math Cheatsheet", author="Poker Cheatsheet")
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print(f"Wrote {OUT}")
