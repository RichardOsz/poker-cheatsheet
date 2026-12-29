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
    canvas.drawString(36, 28, "PLO4 Cheatsheet - generic 100bb cash  |  Check your room's rake structure")
    canvas.drawRightString(W-36, 28, f"{doc.page} / 13")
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

# ================= PLO CONTENT PART 1 =================
def plo_banner(text, color):
    t = Table([[Paragraph(f"<font face='Helvetica-Bold' size='15' color='#FFFFFF'>{text}</font>", S["cell"])]], colWidths=[523])
    t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1),color),("LEFTPADDING",(0,0),(-1,-1),12),("TOPPADDING",(0,0),(-1,-1),8),("BOTTOMPADDING",(0,0),(-1,-1),8),("ROUNDEDCORNERS",[4,4,4,4])]))
    return t

def plo_spot(num, title, level, street, cond, action, why):
    lvlcol = {"BEGINNER": TEAL, "INTERMEDIATE": GOLD, "EXPERT": RED}[level]
    head = Table([[Paragraph(f"<font face='Helvetica-Bold' size='10' color='#14213D'>#{num} &nbsp;{title}</font>", S["cell"]),
                   Paragraph(f"<font face='Helvetica-Bold' size='8' color='#FFFFFF'>{level}</font>", S["cellc"])]], colWidths=[430,93])
    head.setStyle(TableStyle([("BACKGROUND",(1,0),(1,0),lvlcol),("VALIGN",(0,0),(-1,-1),"MIDDLE"),
                              ("LEFTPADDING",(1,0),(1,0),6),("RIGHTPADDING",(1,0),(1,0),6),
                              ("TOPPADDING",(0,0),(-1,-1),4),("BOTTOMPADDING",(0,0),(-1,-1),4),("ROUNDEDCORNERS",[3,3,3,3])]))
    body = [head, P(f"<b>Street: {street}</b>", "cell"), P(f"<b>Condition:</b> {cond}", "cell"),
            P(f"<b>Play:</b> {action} &nbsp; <b>Why it prints:</b> {why}", "cell")]
    t = Table([[body]], colWidths=[523])
    t.setStyle(TableStyle([("BOX",(0,0),(-1,-1),0.6,GREY_M),("BACKGROUND",(0,0),(-1,-1),white),
                           ("LEFTPADDING",(0,0),(-1,-1),9),("RIGHTPADDING",(0,0),(-1,-1),9),
                           ("TOPPADDING",(0,0),(-1,-1),6),("BOTTOMPADDING",(0,0),(-1,-1),6),("ROUNDEDCORNERS",[4,4,4,4])]))
    return t

# ---------- PAGE 1 ----------
hdr = Table([[P("PLO4 CHEATSHEET", "title")],
             [P("Pot-Limit Omaha, high only &nbsp;|&nbsp; Making a bet &nbsp;|&nbsp; Facing a bet &nbsp;|&nbsp; Auto-profit spots", "subtitle")],
             [P("Generic 100bb cash math. Tags: <b>BEGINNER</b> = learn first &nbsp;.&nbsp; <b>INTERMEDIATE</b> &nbsp;.&nbsp; <b>EXPERT</b> = later. Heads-up formulas first; multiway corrections flagged throughout - in PLO they matter more than in NLHE.", "subtitle")]],
            colWidths=[523])
hdr.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1), NAVY),("LEFTPADDING",(0,0),(-1,-1),16),("RIGHTPADDING",(0,0),(-1,-1),16),
                         ("TOPPADDING",(0,0),(0,0),14),("BOTTOMPADDING",(-1,-1),(-1,-1),12),
                         ("TOPPADDING",(0,1),(-1,1),2),("BOTTOMPADDING",(0,1),(-1,1),2),("ROUNDEDCORNERS",[6,6,6,6])]))
story.append(hdr); story.append(Spacer(1,6))
story.append(P("What is different in PLO (read this first)", "h1"))
story.append(two_col(
    [P("<b>Four hole cards, use exactly two</b>")] + bullets([
        "Your hand is a <b>two-card combination</b> with the board. Aces in hand do not help unless your chosen two play. Dead cards matter: holding the ace of a flush suit removes nut-flush combos from every range.",
        "Equities run <b>much closer</b> than NLHE: AAxx is a favourite, not a lock; rundowns start near coin-flip vs broadway pairs.",
        "Multiway equity <b>holds up</b> for strong hands (AAxx keeps real equity vs 2 opponents; combo draws stay live 3-4 ways) - NLHE intuition fails here."]),
    [P("<b>Pot-limit changes sizing</b>")] + bullets([
        "<b>Max opening bet = pot.</b> Max raise total = <b>P + 2B</b> (call B, then raise up to the pot after your call). Example: pot $100, facing $50 - max raise is to <b>$200 total</b>.",
        "Pot bets grow geometrically ($100 pot -&gt; $100 bet -&gt; $300 turn pot). SPR planning is unavoidable.",
        "There is no single-street 'overbet' beyond pot when opening - leverage comes from <b>multi-street pot bets</b> and raises, not one giant bet."])))
story.append(callout("<b>Notation:</b> &nbsp;<b>P</b> = pot before the bet &nbsp;|&nbsp; <b>B</b> = bet, <b>b = B/P</b> &nbsp;|&nbsp; <b>e</b> = equity vs continuing range(s) &nbsp;|&nbsp; <b>FE</b> = fold equity (multiway: % <i>all</i> opponents fold). &nbsp;Preflop shorthand: <b>AAxx</b> = pair of aces + any two; <b>ds</b> = double-suited (both pairs of hole cards suited); <b>rundown</b> = four consecutive-ish cards (e.g. JT98 double-suited)."))
story.append(P("Universal formulas - same skeletons as NLHE, PLO corrections after", "h2"))
data = [
 [P("Situation", "headl"), P("Formula", "head"), P("In words / PLO note", "headl")],
 [C("<b>Calling</b> a bet B into P","cellb"), C("<b>e &gt; B / (P + 2B)</b>"), C("Heads-up, no future action. Multiway: e is vs <i>all</i> continuing ranges combined.","cell")],
 [C("<b>Bluffing</b>: bet B into P","cellb"), C("<b>FE &gt; B / (P + B)</b>"), C("Multiway FE = P(<i>every</i> opponent folds) - much lower than heads-up FE for the same hands.","cell")],
 [C("<b>MDF</b> (heads-up guide)","cellb"), C("<b>MDF = P/(P+B)</b>"), C("Half-pot: defend 67% heads-up. Multiway defence frequencies are lower - see p.3.","cell")],
 [C("<b>Pot-limit max raise</b>","cellb"), C("<b>Max total = P + 2B</b>"), C("Pot $100 facing $50: max raise to $200 (Ex.1). Preflop max 3-bet vs 2.5bb = 9bb (Ex.6).","cell")],
]
story.append(styled_table(data, [150, 150, 223], TEAL))
story.append(P("Master bet-size table (heads-up, rake-free, no future action - same math, read the PLO caveats)", "h2"))
story.append(P("If you <b>bet</b> this size, right column = fold equity needed. If you <b>face</b> it, column 2 = equity needed, column 3 = MDF. In PLO the bettor's real constraint is usually <i>effective stack after a pot bet/raise</i>, not the break-even itself.", "body"))
data = [[P("Bet size<br/>(% of pot before bet)", "head"), P("Caller needs<br/>this equity", "head"), P("MDF:<br/>defend this %", "head"), P("Bluff needs<br/>this fold equity", "head"), P("PLO note", "headl")],
] + bet_rows()
hooks = ["Cheap probe size preflop/flop","Standard small bet; also min-raise leverage preflop","","","Useful pot-control size OOP","Pot bet = max opening bet","Via multi-street geo bets only","Via multi-street geo bets only","Pot-fraction via geo bets only"]
for i,h in enumerate(hooks): data[i+1].append(P(h,"cell"))
story.append(styled_table(data, [110, 95, 95, 110, 113], NAVY))
story.append(Spacer(1,4))
story.append(two_col(
    [P("<b>Beginner mental anchors</b>")] + bullets([
        "33% pot: call needs 20% eq. / bluff needs 25% folds / defend 75%",
        "50% pot: call needs 25% eq. / bluff needs 33% folds / defend 67%",
        "Pot bet: call needs 33% eq. / bluff needs 50% folds / defend 50%"]),
    [P("<b>SPR in PLO (100bb)</b>")] + bullets([
        "<b>SPR = effective stack / pot</b> on the flop. One pot bet + call roughly triples the pot, so SPR 3-4 after the flop means one more pot-sized bet commits you. Plan stack-to-pot <i>before</i> betting pot flop.",
        "Short effective stacks (&lt;50bb) make draws pot-odds decisions; deep stacks make nut-advantage and redraws the whole game."])))
story.append(PageBreak())

# ---------- PAGE 2 : BETTING ----------
story.append(plo_banner("PART A - YOU ARE MAKING A BET (pot-limit rules)", TEAL)); story.append(Spacer(1,4))
story.append(P("Your bet does the same three jobs as NLHE - value, folds, deny equity - but pot-limit caps your single-street leverage and the geometric pot growth punishes autopilot pot bets. Simplified EV (heads-up):", "body"))
story.append(callout("<b>EV(bet) = FE x P &nbsp;+&nbsp; (1-FE) x [ e x (P+2B) - B ]</b> &nbsp;&nbsp;|&nbsp;&nbsp; Pure bluff (e=0): EV = FE x P - (1-FE) x B &nbsp;&nbsp;|&nbsp;&nbsp; Multiway: replace FE/e with 'all fold' probability / equity vs all callers.", TEAL_L, TEAL))
story.append(P("A1. Bet sizing in pot-limit: fractions are strategy, pot is a weapon", "h2"))
story.append(two_col(
    [P("<b>Small (25-50% pot)</b> - BEGINNER")] + bullets([
        "Needs the least FE (20-33%) - cheapest bluffs, and keeps SPR manageable.",
        "Best for: thin value with nut-advantage-lite hands, probe bets, hands you want called by worse draws (you have redraws).",
        "In PLO small bets often <i>let in</i> the whole field - multiway, a small bet into 3 opponents rarely folds enough."]),
    [P("<b>Pot (100%) and raises</b> - INTERMEDIATE")] + bullets([
        "Pot bet needs 50% FE heads-up - only -EV-proof polarised or vs capped ranges, but it <b>commits the pot geometrically</b>: after a pot bet and call, the turn pot is 3x the flop pot.",
        "Raises are your leverage: max raise (P+2B) can fold out hands a pot bet cannot, and sets SPR near 1 for the next street.",
        "With nut advantage only (no medium hands in range), pot sizing maximises value vs second-nuts and folds out better draws."])))
story.append(P("A2. Bluff-to-value frequency (heads-up guide; tighten multiway)", "h2"))
story.append(P("To make an indifferent caller: bluff fraction of your betting range approx = caller's break-even equity (p.1) - 33% pot: 20% bluffs (1:4), 50% pot: 25% (1:3), pot bet: 33% (1:2). <b>PLO correction:</b> multiway you need <i>every</i> opponent to fold, so bluff frequencies that are balanced heads-up are far too bluff-heavy 3-4 ways - cut bluffs roughly by the number of opponents who must all fold.", "body"))
story.append(P("<b>Beginner simplification:</b> roughly 1 bluff per 2-3 value bets at half-to-pot sizes heads-up; fewer multiway; fewer still with showdown value. Choose bluffs by blockers: holding A/K of the flush suit removes the nut-flush combos opponents call with (extended spot #7, p.7).", "body"))
story.append(P("A3. Semi-bluffs: combo draws are the engine of PLO aggression", "h2"))
story.append(P("A flush draw + wrap/straight draw hand is not a 'maybe' - with redraws its effective equity is often 30-40% to the river, so it can bet profitably below pure-bluff break-even: EV approx <b>FE x P + (1-FE) x [e x (P+2B) - B]</b> with honest, discounted e. Two-card requirements matter: a nut flush draw needs <b>two suited hole cards</b> of the board suit; one-suited is only a backdoor flush (see p.5). <b>Beginner:</b> bet/raise combo draws on wet boards where you also have fold equity; check-call naked one-suit flush draws on dry boards where nobody folds and your flush is not nut.", "body"))
story.append(P("A4. Geometric sizing &amp; stack-to-pot (the PLO overbet)", "h2"))
story.append(two_col(
    [P("<b>Intermediate: bet pot-pot-pot math</b>")] + bullets([
        "Pot $30 preflop (100bb stacks $100): pot bet flop $30, call -&gt; turn pot $90, pot bet $90 would be $120 in postflop bets by the turn - you are broadly committed. Decide on the flop if <i>both</i> streets work, not just street one.",
        "Use 50-75% pot flop bets to keep turn/river options (check back best hand, bet pot river) instead of geo-committing with a marginal range."]),
    [P("<b>Beginner warning</b>")] + bullets([
        "Do not pot-bet the flop with medium hands (second pair, non-nut wrap) 'because pot-limit'. You fold out worse, get called/raised only by better, and strand yourself with SPR ~1 and a bluff-catcher.",
        "Short stacks change everything: with SPR &lt;1.5, pot odds on draws usually decide alone - implied odds are mostly gone (p.3)."])))
story.append(PageBreak())

# ---------- PAGE 3 : FACING ----------
story.append(plo_banner("PART B - YOU ARE FACING A BET (pot-limit rules)", RED)); story.append(Spacer(1,4))
story.append(P("Answer in order: <b>(1) Price</b> (pot odds) &nbsp;<b>(2) Equity vs the betting range(s)</b> - in PLO, often 2+ ranges &nbsp;<b>(3) Future streets:</b> redraws, implied and reverse-implied odds - bigger effects than NLHE because nut combos are scarcer and two-card blockers swing ranges.", "body"))
story.append(P("B1. Pot odds &amp; the raise you are facing", "h2"))
story.append(P("Use p.1: half-pot bet needs 25% equity, pot bet 33%, 150% (via raise) 37.5%. <b>Pot-limit wrinkle:</b> a pot-sized <i>raise</i> can make the price much bigger than the original bet: pot $100, opp bets $50, you raise max to $200, opp re-raises... always recompute with the <i>actual</i> amount you must call into the <i>actual</i> pot (final pot if you call = current pot + your call). Worked in Example 4.", "body"))
story.append(callout("<b>EV(call, no future action) = e x (P + 2B) - B</b> &nbsp;|&nbsp; With future streets: <b>+ implied</b> (extra won when you hit nut/redraw) <b>- reverse-implied</b> (extra lost when you hit second-best). In PLO, discount any draw that is not the nuts <i>hard</i>: second-nut flush and lower wraps lose big pots to the nut combos you are blocking/unblocking.", RED_L, RED))
story.append(P("B2. MDF - heads-up guide, multiway warning", "h2"))
story.append(P("<b>MDF = P/(P+B)</b> heads-up (half-pot: defend 67%). <b>Multiway there is no single MDF number:</b> the bettor needs <i>all</i> defenders to fold to profit, so each defender can fold more than heads-up MDF without handing out auto-profit - and a bettor bluffing into 3 players needs each to fold far more often than heads-up break-even. As defender multiway: fold marginal hands much more freely, especially out of position; continue mainly with nut draws, sets made of your two hole cards, and hands that can raise.", "body"))
story.append(P("B3. Implied &amp; reverse-implied odds - amplified in PLO", "h2"))
story.append(two_col(
    [P("<b>Implied odds (+)</b> - INTERMEDIATE")] + bullets([
        "Good for: <b>nut</b> flush draws with redraws, nut wraps, sets (three of a kind using a hole pair) vs deep stacks that pay off.",
        "Quantify in dollars: add hit% x expected extra won to EV (the price you can pay rises; hit% itself does not change). If villain cannot pay (dry board they check back), implied odds are ~0 - use raw pot odds."]),
    [P("<b>Reverse-implied odds (-)</b> - INTERMEDIATE")] + bullets([
        "Worse when: your flush is not nut (one suited card of the suit, or K-high flush vs A-high in range), your wrap is not the nut wrap, board pairs on the river, SPR is high and your hand is face-up.",
        "Fix in practice: demand a premium over pot odds - e.g. need 35-40% effective equity to call a 25% price with a non-nut flush draw deep."])))
story.append(P("B4. Turn decisions: equity-to-river is not a licence to call the flop", "h2"))
story.append(P("A draw with 35% equity <i>to the river</i> does not have 35% equity to the turn. Calling a flop bet to 'see the turn' must price the turn decision too: if you miss the turn (usually), can you fold the turn bet profitably, and does hitting the turn give you a nut hand or a second-best hand facing a pot bet? In PLO, prefer continuing with draws that have <b>redraws on the turn</b> (hit turn, still live to river) and nut outs; fold one-street draws that brick into unplayable river spots even at seemingly good flop odds.", "body"))
story.append(P("B5. River calls: combo counting with two-card blockers", "h2"))
story.append(P("River EV(call) is the B1 formula with e vs the <i>betting</i> range. Count combos in two piles - value vs bluff - and apply your two hole cards to <b>both</b> piles separately: a card that removes nut-flush value combos helps your call; a card that removes his bluff combos hurts it. Because every player holds 4 cards, a single blocker can remove a surprising share of a specific nut combo family (e.g. A of clubs removes every nut-flush combo using A clubs). <b>BEGINNER:</b> fold bluff-catchers to pot bets on monotone/paired rivers vs passive players. <b>EXPERT:</b> call precisely when your blockers remove value combos and keep his bluff combos intact (count both piles separately, as above).", "body"))
story.append(PageBreak())

# ---------- PAGE 4 : BOARD ANATOMY ----------
story.append(plo_banner("BOARD ANATOMY (PLO) - WHOSE NUTS ARE THEY?", NAVY)); story.append(Spacer(1,4))
story.append(P("In PLO the board rarely 'belongs' to a hand type - it belongs to a <b>two-card combination</b>. Ask: <b>(1) Range advantage</b> - whose hole cards connect with this texture at all? <b>(2) Nut advantage</b> - who holds the specific two-card combos that make the nuts (e.g. A-K of the flush suit, a pocket pair matching a paired board, the wrap cards)? Nut advantage swings pot-sized decisions; range advantage only justifies small bets. Context below: single-raised pot, raiser in position vs caller - flip labels if roles reverse.", "body"))
bdata = [
 [P("Flop texture (example)", "headl"), P("Favours", "head"), P("Two-card logic - why", "headl"), P("Adjustment", "headl")],
 [C("<b>Dry high, rainbow</b><br/>K-7-2 rainbow","cellb"), C("<b>Raiser</b><br/>range + nuts"), C("AA/KK/AK hole pairs and broadway combos sit in opening ranges; caller needs a set/straight-combo to continue big.","cell"), C("<b>Bettor:</b> small-to-pot bets with pairs + A/K blockers. <b>Caller:</b> fold weak pairs; raise sets only." ,"cell")],
 [C("<b>Wet connected, two-tone</b><br/>9-8-7 two-tone","cellb"), C("<b>Caller</b><br/>wraps + draws"), C("Rundown/wrap combos (JT98, T9xx) live in calling ranges; raiser capped on many straights.","cell"), C("<b>Bettor:</b> check/small polar. <b>Caller:</b> raise combo draws, pot-control sets that are not nuts yet." ,"cell")],
 [C("<b>Paired high</b><br/>K-K-8","cellb"), C("<b>Pocket-pair holder</b>"), C("Full houses use a hole pocket pair (matching the board pair or the kicker) - exactly <b>two</b> hole cards. Whoever opened/called with KK/QQ/JJ/88-type pairs owns boats.","cell"), C("Pot-bet boats; fold trips/two pair below boat level to pressure. Board pair = treat unmatched pairs as bluff-catchers." ,"cell")],
 [C("<b>Monotone</b> (3 to a flush)<br/>A-Q-6 same suit","cellb"), C("<b>Nut-flush holder</b>"), C("Flush = board suit x2 hole cards. Caller has more one-suited draws; raiser more A/K-suited nut combos. Rank of your flush card decides everything.","cell"), C("Bet/raise nut flush + combo draws; fold/call-down non-nut flushes only at good prices. No range bets." ,"cell")],
 [C("<b>Low connected</b><br/>6-5-4 type boards","cellb"), C("<b>Caller / rundown</b>"), C("Wheel wraps and small pairs in calling ranges make straights/sets; high pair ranges miss.","cell"), C("Bettor checks back high pairs often. Caller probes/raises combo draws cheaply." ,"cell")],
 [C("<b>Double-suited turn/river</b> (flush + straight completes with redraw suits)","cellb"), C("<b>Combo-draw holder</b>"), C("Cards that complete one draw often give the other draw too - redraw equity is a nut-advantage multiplier.","cell"), C("Barrel cards that complete <i>your</i> double-suited range; check back second-nut completions." ,"cell")],
]
story.append(styled_table(bdata, [118, 82, 165, 158], NAVY))
story.append(P("10-second PLO board scan", "h2"))
story.append(two_col(
    [P("<b>Four questions</b>")] + bullets([
        "<b>1. Flush?</b> Monotone/two-tone: who has <b>two</b> of the suit (nut draw) vs one (backdoor) vs none?",
        "<b>2. Paired?</b> Who has a pocket pair matching the board (full house) in their preflop range?",
        "<b>3. Straight texture?</b> Connected ranks = wraps live. Name the nut straight's two hole cards.",
        "<b>4. Dynamic?</b> Next card likely completes flushes/straights/full houses - do not price draws as if the board will stay dry."]),
    [P("<b>Then pick your mode</b>")] + bullets([
        "<b>You have nut advantage:</b> pot bets/raises, build SPR down deliberately.",
        "<b>Range advantage only:</b> 33-50% bets, check medium hands, no geo-commitment.",
        "<b>Opponent has nut advantage:</b> pot-control, fold non-nut draws to big prices, raise only nut combo draws.",
        "<b>Board pair / monotone mess:</b> check medium hands, bluff only with blockers that remove their nut combos."])))
story.append(callout("<b>Beginner trap:</b> 'I flopped a flush draw, so I call pot.' If your flush needs two board cards (one suited hole card), you have a backdoor, not a draw. If your flush is K-high and the ace of the suit is live in villain's range, you hold a <i>second-nut draw with reverse-implied odds</i> - price it as such (p.5)."))
story.append(PageBreak())

# ---------- PAGE 5 : DRAWS & OUTS ----------
story.append(plo_banner("DRAW ANATOMY &amp; OUTS (PLO)", TEAL)); story.append(Spacer(1,4))
story.append(P("<b>Counting rule:</b> list every remaining card that improves <i>your best two-card hand</i>, then delete (1) duplicates counted twice (a card that is both flush and straight out counts once as an out, though it is a stronger out), (2) dirty outs (pair the board into a full house for opponents, complete a higher flush/straight), (3) dead outs already in opponents' hole cards/blockers you hold. Equity-while-behind is only part of it - a draw that wins only when it hits the nuts is worth more than the same count of outs that make second-best hands.", "body"))
ddata = [
 [P("Draw type", "headl"), P("Outs &amp; nut status", "headl"), P("Pricing guidance", "headl")],
 [C("<b>Nut flush draw</b> (2 hole cards of board suit, e.g. A-K suited on Q-6-x of that suit)","cellb"), C("9 flush outs, all nut flush. Redraws if turn completes straight too.","cell"), C("Full price: treat hit% as win% before river pairing cards. Best semi-bluff candidate." ,"cell")],
 [C("<b>Non-nut flush draw</b> (K/Q-high flush possible; A of suit live)","cellb"), C("9 flush cards, but highest flush cards lose to nut flush combos. Effective (win) outs fewer.","cell"), C("Discount hit% by combos where villain holds the ace/king of the suit. Demand implied premium OOP." ,"cell")],
 [C("<b>One-suited flush draw</b> (1 hole card of board suit, board has 2)","cellb"), C("Backdoor only: needs turn <i>and</i> river of the suit. Not a 9-out draw.","cell"), C("Price as a backdoor (~4-5% to river), never as a flush draw. Play for pair/straight equity instead." ,"cell")],
 [C("<b>Wrap</b> (two hole cards extend a straight both sides, e.g. hole T-9 on Q-J-8 boards)","cellb"), C("Straight outs alone are at most about 8 cards (two completing ranks). Larger textbook counts (15-17) always include flush/pair outs - count <b>unique</b> cards. Top wrap = nut straight; lower wraps lose to higher wraps.","cell"), C("Count unique outs, then ask: 'when the wettest card lands, am I nuts?' If not, haircut equity." ,"cell")],
 [C("<b>Combo draw</b> (flush + straight/wrap, double-suited boards)","cellb"), C("Unique outs = flush outs + straight outs - overlap cards. Redraws on turn raise river equity sharply.","cell"), C("The premier PLO semi-bluff: bet/raise, do not just call, when folds + redraw equity both exist." ,"cell")],
 [C("<b>Pair outs</b> (hole pair pairs board / board pair cards)","cellb"), C("Pairing only helps if it beats villain - on paired boards a new pair often means full house for someone.","cell"), C("Usually discount pair outs to near zero on paired/wet boards. Pure overpair outs when behind are real." ,"cell")],
]
story.append(styled_table(ddata, [165, 170, 188], TEAL))
story.append(P("Outs-to-equity shortcuts (heads-up, clean outs only)", "h2"))
outs_data = [[P("Clean outs","head"),P("Hit by river<br/>(1 street, approx)","head"),P("Hit by river<br/>(2 streets, flop to river)","head"),P("PLO warning","headl")]]
plo_notes = {4:"Nut-only outs?",6:"",8:"Typical combo-draw zone",9:"Flush draw (nut status?)",10:"",12:"Check unique outs - overlaps!",15:"Wrap/combo territory"}
for n in [4,6,8,9,10,12,15]:
    r = outs_row(n); r.append(P(plo_notes.get(n,""),"cell")); outs_data.append(r)
story.append(styled_table(outs_data,[70,140,160,153],TEAL))
story.append(P("These percentages assume <i>every out wins the pot</i>. In PLO that fails often: price the draw at hit% x P(win | hit), not hit% alone. A 15-out draw that loses to the nut straight 30% of the time it hits is a 15-out draw with approx 10.5 effective outs.", "body"))
story.append(callout("<b>Redraw rule (Intermediate):</b> &nbsp;a turn card that hits your flush draw but leaves a straight redraw (or vice versa) is worth far more than a bare hit - you can call river pressure with two ways to win. Backdoor redraws on the turn similarly rescue otherwise-foldable turn spots (Example 3)."))
story.append(PageBreak())

# ---------- PAGE 6 : AUTO-PROFIT CORE ----------
story.append(plo_banner("AUTO-PROFIT SPOTS (PLO) - CORE FIRST", NAVY)); story.append(Spacer(1,4))
story.append(P("<b>Definition (PLO version):</b> a bet/raise/call that is +EV even with your weakest hand in that spot, because break-even fold equity is low, or your <b>nut advantage</b> is so large that opponents' two-card hands connect too rarely. Pot-limit caps single-street size, so PLO auto-profit usually means <b>pot bet / pot raise / geo-commitment</b> instead of NLHE overbets.", "body"))
story.append(callout("<b>Auto-profit test (5 seconds):</b> &nbsp;1) Look up FE needed (p.1). 2) Will typical opponents fold <i>more</i> than that - remembering multiway FE needs <i>everyone</i> to fold? 3) Do you hold the nut combos for this texture (name the two hole cards)? If yes to (2) and (3), bet/raise even your weakest bluffs in that range.", GOLD_L, GOLD))
story.append(P("Core auto-profit spots - learn these first", "h2"))
for s in [
 ("1","Pot bet the flop with nut advantage (dry/high boards)","BEGINNER","FLOP","You opened preflop, board is dry/high (K-7-2 type). Your opening range owns AA/KK/AK two-card combos; caller is capped on sets/straights.",
  "Bet <b>pot</b> (or 75% pot) with value + A/K-blocker bluffs; check nothing in between that you intend to barrel.",
  "Pot bet needs 50% folds heads-up - vs a capped caller who must fold most weak pairs, FE clears it. The pot-size also builds SPR for turn leverage NLHE overbets get in one street."),
 ("2","Check-raise pot as a combo-draw semi-bluff","INTERMEDIATE","FLOP / TURN","Opponent c-bets; you hold nut flush draw + wrap/straight redraw (double-suited combo draw).",
  "<b>Raise pot</b> (max raise formula: call + pot-after-call) with the whole combo-draw range.",
  "Raise needs folds <i>plus</i> your 30-40% two-street equity when called. Opponents fold top pairs fearing flush+straight combos they cannot continue profitably multi-street."),
 ("3","Pot bet the completing turn (flush/straight lands, you have the nuts)","INTERMEDIATE","TURN","Turn completes a flush or straight texture. Your range (two-card combos) owns the nuts; opponent's range is capped to second-nuts / pairs.",
  "Bet <b>pot</b> polarised: nuts + blockers that remove his calls. Check back second-nut hands.",
  "He needs 33% equity to call a pot bet with second-best hands that win only against your bluffs - and your blockers remove exactly those bluff-catchers' combos."),
 ("4","Board-pair pot bet with boat combos","INTERMEDIATE","RIVER (also TURN paired boards)","Board pairs (K-K-8 type). Your preflop range holds pocket pairs that make full houses; opponent capped to trips/pairs.",
  "Bet pot for value with boats, small/pot bluffs with blockers that remove his full-house combos (holding a K or the paired rank).",
  "Full-house combos are scarce two-card combos - counting them beats 'board pair = scary'. Opponent calls needing 33% equity - his trips lose to your boats and beat only your bluffs, so he needs exactly the balanced bluff fraction you are not giving him."),
 ("5","Free-card check with nut wrap, bet the brick river","BEGINNER","TURN -> RIVER","You hold a nut wrap/combo draw OOP. Turn bricks (no completion, no villain improvement).",
  "Check turn to realise equity cheaply, then pot-bet brick rivers as a polar bluff/value bet.",
  "You do not pay turn pot odds with a draw that was ahead of villain's c-betting range; the river pot bet then needs only its usual FE vs a range that also bricked."),
 ("6","Short-stack commitment auto-call","BEGINNER","ANY street, SPR &lt; 1.5","Effective SPR is tiny (short stacks or big pot-limit raises). You hold a combo draw with redraws.",
  "Call off / jam with any draw whose <b>effective</b> (discounted, win-when-hit) equity clears the price - do not fold 'to be safe'.",
  "With no future streets to misprice, implied-odds fear is mostly gone: raw discounted equity vs price is the whole decision."),
]:
    story.append(plo_spot(*s)); story.append(Spacer(1,5))
story.append(P("If you only remember three: <b>#1 pot bet with nut advantage, #2 pot-raise combo draws, #3 pot bet completing turns.</b> In PLO, nut advantage + pot-sized leverage is the auto-profit engine.", "body"))

# ---------- EXTENDED AUTO-PROFIT + RAKE ----------
story.append(plo_banner("AUTO-PROFIT (EXTENDED) &amp; RAKE - GENERIC 100BB CASH", NAVY)); story.append(Spacer(1,4))
story.append(P("Extended spots (by level)", "h2"))
for s in [
 ("7","Blocker-selected pot raises","EXPERT","ANY street","Flop/turn, you are polarised (nuts or a combo-draw bluff). Your bluff holds a card that removes opponent's nut combos (e.g. A of the flush suit, K of the suit completing the straight).",
  "Raise <b>pot</b> (max raise) with those bluffs; flat-call or check back medium non-nut hands.",
  "Blockers raise real fold equity above the p.1 average and cut your loss when called - the main expert edge in pot-limit leverage spots."),
 ("8","Geo-commitment turns (pot-pot across streets)","INTERMEDIATE","TURN (planned on FLOP)","Flop pot bet range is polarised/nut-advantaged and turn card completes your range (flush/straight). Stacks allow ~2 pot bets total.",
  "Bet pot again on the completing turn; check bricks and bet small only with hands that can fold to a raise.",
  "Two pot bets create a river SPR near 1 - opponent must call off with second-nuts or fold everything else. The turn card, not stubbornness, creates the leverage."),
 ("9","Multiway nut-advantage pot bet","INTERMEDIATE","FLOP / TURN","Board texture makes nuts only via specific two-card combos you hold (e.g. paired board + your pocket pair, monotone + your ace-suited). 2-3 opponents remain.",
  "Bet pot with nuts + the blockers that remove their nut combos; check the field with everything else.",
  "Multiway FE is low, so only nut advantage (not generic bluffs) profits: opponents each need a specific two-card hand they mostly do not have."),
 ("10","Donk lead on wet boards you hit harder","EXPERT","FLOP","Opponent opened/called preflop from position, board is low connected/wet where your blind/calling range owns wraps and sets.",
  "Lead pot or 75% pot with wraps/sets + combo-draw bluffs; check high-pair hands.",
  "Leading flips who sets SPR. On dry high boards the same donk is burning money - the texture decides (p.4)."),
 ("11","Board-pair trap: check the second nuts, bet the nuts","BEGINNER","RIVER","Paired river. You hold second-full-house or trips; opponent's betting range is capped.",
  "Check second-nuts to call/fold by price; pot-bet only full houses/blocker bluffs. Do not thin-bet trips 'for value' into a capped-but-real range.",
  "Paired rivers polarise ranges: value-betting trips folds worse and pays off boats. The check is the auto-profit because you avoid donating to the one range that beats you."),
 ("12","The multiway bluff cap (anti-auto-profit)","BEGINNER","ANY street","You have been pot-betting wide multiway and opponents start calling down with pairs.",
  "Cut bluff frequency hard multiway: bluff only with blockers/redraws, pot-control everything else.",
  "FE needed multiway jumps because <i>everyone</i> must fold. A heads-up-balanced bluffing frequency is a donation 3-4 ways."),
]:
    story.append(plo_spot(*s)); story.append(Spacer(1,4))
story.append(P("Rake in generic PLO cash (100bb): what changes vs NLHE", "h2"))
story.append(P("No room-specific structure is assumed here (this guide is generic, not GG-specific). Two PLO facts dominate rake maths everywhere: <b>(1)</b> pot-limit pots reach a given dollar size faster than NLHE pots, so a %-of-pot rake cap binds earlier in big pots; <b>(2)</b> multiway pots are common, and while rake per player is split, the <i>pot</i> still pays the full rake - thin multiway calls bleed rake from your share. Rules that survive every rake structure: break-even (rake-free) river calls are folds at high rake; thin value bets in medium pots need a cushion; clear nut-value pot bets are the least rake-sensitive plays in the game (the cap, where one exists, taxes the marginal pot growth least). At micros, prefer larger pots with the nuts and smaller/no pots with marginal hands over NLHE-style thin multi-street building.", "body"))
story.append(PageBreak())

# ---------- PREFLOP RFI ----------
story.append(P("Preflop ranges - RFI by seat (PLO4, 100bb, generic cash)", "h1"))
story.append(P("Notation: <b>ds</b> = double-suited (both hole-card pairs suited, e.g. A-K suited diamonds + Q-J suited hearts); <b>ss</b> = single-suited (one suited pair); <b>xx</b> = any other two cards. <b>AKds</b> is a premium hand; <b>AKo</b> (no suit) is a middling hand in PLO - suits and rundowns matter as much as ranks. Open to <b>2.5bb</b> (pot-limit max open is tempered by stack depth - never pot-open from early position with a marginal range). Percentages are approximate.", "body"))
rfidata = [
 [P("Seat", "head"), P("RFI %", "head"), P("Raise hands (recommended starting point)", "headl"), P("Note", "headl")],
 [C("<b>UTG</b>","cellbc"), C("8-11%"), C("<b>AAxx, KKxx, QQds, JJds, AKds, AQds, AQs, ATs, KQds</b>"), C("Tightest seat. Aces with a suited broadway kicker play; naked AA8x is still a raise.", "cell")],
 [C("<b>HJ</b>","cellbc"), C("12-16%"), C("<b>TT, A9s+, AKss, AQss, KKds/QQds/JJds, KQss, KJds, QJds, JTs, T9s</b> + UTG list"), C("Add TT and single-suited broadways; suited aces want a T+ kicker this early.", "cell")],
 [C("<b>CO</b>","cellbc"), C("18-24%"), C("<b>99-77, A8s+, AKss/AQss, KJs, QJs, JTs, T9s, 98s, 87s, 76s (prefer ds), 66-22</b> + HJ list"), C("Small pairs become raises only here (100bb set value, in position on blinds).", "cell")],
 [C("<b>BTN</b>","cellbc"), C("30-38%"), C("<b>88-22, A6s+, KTs+, QTs+, J9s+, 98s, 87s, 76s, 65s (prefer ds), ATo (ss)</b> + CO list"), C("Steal wide vs blinds, but fold one-way trash (72o-type, unpaired disconnected offsuit).", "cell")],
 [C("<b>SB</b>","cellbc"), C("25-30% raise"), C("<b>CO list minus 65s/66-22 pure speculation</b>"), C("Raise/fold: open-raise, fold to BB 3-bet except QQ+/AKds/AQds premiums.", "cell")],
 [C("<b>BB</b>","cellbc"), C("-"), C("No RFI - see defence table next page"), C("You invested 1bb; defend by match-up, not by a single %.", "cell")],
]
story.append(styled_table(rfidata, [55, 62, 245, 161], NAVY))
story.append(callout("<b>Playability tiers (the PLO preflop thought):</b> &nbsp;<b>Premium:</b> AAxx, KKxx (ds best), AKds. &nbsp;<b>Strong:</b> QQds, JJds, AQds, TT. &nbsp;<b>Playable:</b> any double-suited broadway rundown (KQJT, QJTs, JT98), single-suited aces with T+ kicker, pairs 77+. &nbsp;<b>Speculative:</b> small pairs, suited connectors - only in position or multiway limped pots at 100bb. &nbsp;Unpaired, offsuit, disconnected trash folds everywhere."))
story.append(P("Limped pots are features, not failures, in PLO: with limpers, widen calls with pairs/suited connectors/double-suited rundowns (many players see flops cheap, nut advantage decides later streets). Isolation-raise limpers only with premium/strong tier hands - do not isolate wide and build a pot OOP against a field.", "body"))

story.append(PageBreak())
story.append(P("Preflop - facing RFI, 3-bets, blinds (100bb)", "h1"))
defdata = [
 [P("Spot", "head"), P("3-bet / raise", "headl"), P("Call", "headl"), P("Fold", "headl")],
 [C("<b>IP vs early RFI</b> (BTN/CO vs UTG/HJ)","cellb"), C("<b>AAxx, KKxx, AKds</b> (to 9bb)"), C("QQds, JJds, AQds, TT, AQs, pairs 99-66, double-suited rundowns"), C("Single-suited aces with weak kickers OOP-style, dominated broadways, small pairs vs UTG")],
 [C("<b>OOP vs RFI</b> (SB/BB vs CO/BTN)","cellb"), C("<b>AAxx, KKxx, AKds, QQds</b> (to 11bb)"), C("JJds, TT, AQds, 99-77, ATs (BB only)"), C("Everything speculative - OOP PLO punishes weak draws/suited trash")],
 [C("<b>BB vs BTN RFI</b>","cellb"), C("<b>AAxx-KKxx, AKds, QQds, JJds (polar)</b>"), C("Pairs TT-22, suited aces A8s+, double-suited broadways/connectors (KQJT down to 87s type)"), C("Unpaired offsuit trash; one-suited weak kings/queens with no straight potential")],
 [C("<b>BB vs SB RFI</b>","cellb"), C("<b>22+, A2s+ (any suited ace), broadway ss/ds</b>"), C("Remaining suited connectors/broadways with two-card straight/flush potential"), C("Pure trash (72o etc) - surrender the blind, do not defend on hope")],
 [C("<b>Facing a 3-bet as opener</b>","cellb"), C("<b>4-bet AAxx, KKxx (to 22bb+ / jam short)</b>"), C("QQds, AKds, JJds only in position; fold them OOP vs aggressive 3-bets"), C("Everything else you opened - including TT, AQs, pairs - fold to the 3-bet at micros/low stakes")],
]
story.append(styled_table(defdata, [130, 130, 140, 123], TEAL))
story.append(P("Sizing &amp; stacks", "h2"))
for b in [
 "<b>3-bet sizing:</b> 9bb IP / 11bb OOP vs a 2.5bb open (pot-limit max vs a 2.5bb open is 9bb total - Example 6). Deeper effective stacks (&gt;100bb) allow the same prices; shorter stacks (&lt;50bb) make 3-bet-or-fold with premiums/draws cleaner than 3-bet/call OOP lines.",
 "<b>SPR after a preflop pot battle:</b> open-call pots start ~5-6bb, so a flop pot bet + call leaves turn SPR ~2 - you are committing by the turn. Enter pots preflop only with hands you can continue on most turns (redraws, pairs that improve, nut draws).",
 "<b>Short stacks:</b> play fewer speculative hands preflop (small pairs/suited connectors need implied odds), raise premiums for value and fold/call by pot odds postflop.",
]:
    story.append(P(f"<font color='#0F766E'><b>-</b></font>&nbsp;&nbsp;{b}", "body"))
story.append(callout("<b>One-line preflop summary:</b> &nbsp;tight early, double-suited/broadway hands widen you late, premiums 3-bet, dominated offsuit trash folds everywhere, blinds defend by match-up (wide vs BTN/SB, tight vs UTG) - and unlisted = fold."))
story.append(PageBreak())

# ---------- WORKED EXAMPLES ----------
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
                           ("TOPPADDING",(0,0),(-1,-1),5),("BOTTOMPADDING",(0,0),(-1,-1),5),("ROUNDEDCORNERS",[4,4,4,4])]))
    return t
def ex_calc(headers, rows, widths, color):
    data = [[P(h, "headl" if i == 0 else "head") for i, h in enumerate(headers)]]
    for r in rows:
        data.append([C(x, "cellb" if j == 0 else "cell") for j, x in enumerate(r)])
    return styled_table(data, widths, color)
def ex_take(text):
    return P(f"<b><font color='#0F766E'>Takeaway:</font></b> {text}", "body")

story.append(ex_banner("APPENDIX", "WORKED EXAMPLES - PLO THEORY IN ACTION", "ALL", "INTERMEDIATE")); story.append(Spacer(1,4))
story.append(P("<b>How to read these:</b> same routine as NLHE - <b>1. Price</b> (p.1, pot-limit raise formula where relevant) &nbsp;<b>2. Estimate</b> e/FE vs continuing ranges, <i>discounted for nut status and redraws</i> &nbsp;<b>3. EV arithmetic</b> &nbsp;<b>4. Sensitivity.</b> Estimates are stated assumptions; your job is making them from board, position and ranges (pp.4-5).", "body"))
story.append(P("Betting examples", "h2"))

story.append(ex_banner("1", "Pot-limit max raise &amp; stack commitment", "BETTING", "BEGINNER")); story.append(Spacer(1,3))
story.append(ex_setup("Flop pot $100. Villain bets $50. You hold a combo draw (nut flush + wrap redraws) and stacks behind are $250. What is your maximum raise, and what SPR does it create?"))
story.append(ex_calc(["Step", "Math", "Result"], [
 ["Call first (in your head)", "Pot becomes $100 + $50 = $150", "Max raise amount = $150"],
 ["Max raise total", "Call $50 + raise $150", "<b>Raise to $200 total</b>"],
 ["If villain calls $150 more", "Pot = $100+50+200 = $350, you have $50 back", "Turn SPR = 50/350 = 0.14 - pot-committed"],
 ["With only $180 behind", "Max raise is capped by stack", "Jam $180 - same commitment, no decision left"],
], [150, 190, 183], TEAL)); story.append(Spacer(1,3))
story.append(ex_take("In pot-limit, 'raise pot' is a commitment decision, not a sizing tweak. Before raising max with a draw, price the turn SPR you create: if a raise leaves you pot-committed on the turn with a non-nut draw, consider calling instead (Example 3)."))

story.append(ex_banner("2", "Value sizing: pot bet vs half pot (nut advantage selects the size)", "BETTING", "INTERMEDIATE")); story.append(Spacer(1,3))
story.append(ex_setup("Flop pot $100, you have top set / nut-advantage range. Estimates: bet $100 (pot) - folds 45%, equity when called 50%. Bet $50 - folds 30%, equity when called 65% (worse hands/draws continue)."))
story.append(ex_calc(["Bet", "Math", "EV"], [
 ["$100 pot", ".45x100 + .55x(.50x300-100)", "+$72.5"],
 ["$50 half pot", ".30x100 + .70x(.65x200-50)", "<b>+$86.0 - half pot wins here</b>"],
 ["$100 pot if FE were 65%", ".65x100 + .35x(.50x300-100)", "+$82.5 (still below half-pot line)"],
], [150, 220, 153], TEAL)); story.append(Spacer(1,3))
story.append(ex_take("Pot bets only win when fold equity is high <i>and</i> your equity when called stays strong. With nut advantage but many drawing calls at small sizes, half pot builds the pot while keeping worse hands in - and leaves a playable turn SPR instead of geo-committing on the flop."))
story.append(PageBreak())

story.append(ex_banner("3", "Turn combo-draw call: unique outs, redraws, implied odds", "FACING", "INTERMEDIATE")); story.append(Spacer(1,3))
story.append(ex_setup("Turn: board Qs-Js-8d-2c, pot $200, villain pot-bets $100. You hold As-Ks: spade flush draw (9 outs) + Broadway straight outs on T (Ts overlaps the flush count). Unique improving outs = 9 spades + 3 non-spade Tens = <b>12</b>. Hit one by the river 12/46 = 26.1% of the time; discount board-pair rivers that give villain a full house and assume effective e = 24%. If you hit and win, villain pays an extra $75 net on the river."))
story.append(ex_calc(["Line", "Math", "EV approx"], [
 ["Raw price (need 25%)", ".24 x 400 - 100", "-$4 (fold on pot odds alone)"],
 ["+ implied/redraw value", "-4 + .24 x 75", "<b>+$14.0: call</b>"],
 ["Flush draw only, no straight redraw (As-9s, e=17.6%)", ".176x400-100 + .176x75", "-$16.4: fold"],
], [180, 190, 153], RED)); story.append(Spacer(1,3))
story.append(ex_take("Redraws are not decoration: they move effective equity from ~18% (flush only) to 24% and flip the decision. Count <b>unique</b> outs (Ts counts once - it is both flush and straight), then discount hits that lose to nut combos - that discounted number, not the raw 26.1% hit rate, is what you price."))

story.append(ex_banner("4", "Facing a pot-sized raise (pot-limit pressure)", "FACING", "INTERMEDIATE")); story.append(Spacer(1,3))
story.append(ex_setup("Flop pot $100. You bet $50, villain max-raises to $200 total. Pot is now $100 + $50 + $200 = $350, and you must call an extra $150 to continue. Your hand (pair + wrap, redraws on turn) has e = 35% vs his raising range; stacks are deep."))
story.append(ex_calc(["Step", "Math", "Result"], [
 ["Price to call", "$150 into final pot $500 (350+150)", "Need e &gt; <b>30%</b>"],
 ["EV(call), no future priced", ".35 x 500 - 150", "<b>+$25: call</b>"],
 ["If your e were only 25%", ".25 x 500 - 150", "-$25: fold (even with a pair)"],
], [150, 190, 183], RED)); story.append(Spacer(1,3))
story.append(ex_take("Pot-limit raises create prices that never appear in the original bet size. Recompute from the actual amount to call and actual pot every time - and remember villain's max raise tells you his range is strong/combo-draw heavy, which is exactly the range reading you need for e."))
story.append(PageBreak())

story.append(ex_banner("5", "Nut flush draw vs non-nut flush draw (same outs, different hand)", "FACING", "EXPERT")); story.append(Spacer(1,3))
story.append(ex_setup("Turn board Qs-7s-4d-2c, pot $200, villain pot-bets $100 (need 25%). Villain will pay an extra $150 net on the river when your flush lands and villain has a set/two-pair to pay with. Both versions below have exactly 9 flush outs (9/46 = 19.6% hit rate) and no straight outs - only nut status differs."))
story.append(ex_calc(["Your hand", "Effective e (assumed, after discounts)", "EV = e x 400 - 100 + e x 150"], [
 ["As-Ks: <b>nut</b> flush draw (AKQ97 flush)", "e = 19% (19.6% hit, small board-pair discount)", ".19x400-100+.19x150 = <b>+$4.5: call</b>"],
 ["Ks-9s: <b>non-nut</b> flush draw (KQ97 flush, loses to As combos)", "e = 12% (nut-flush and full-house losses discounted)", ".12x400-100+.12x150 = <b>-$34: fold</b>"],
], [180, 170, 173], RED)); story.append(Spacer(1,3))
story.append(ex_take("Outs are not equity. The Ks-9s hand hits a flush the same number of times and still loses $34 in expectation because a chunk of its 'outs' lose to the nut flush (any spade river gives an As-holder the nuts) and board-pair full houses. In PLO, always ask: <i>when I hit, who holds the nuts?</i>"))

story.append(ex_banner("6", "Preflop pot-limit 3-bet sizing &amp; the decision it forces", "BETTING", "BEGINNER")); story.append(Spacer(1,3))
story.append(ex_setup("100bb stacks. Blinds 0.5/1bb (pot before the open = 1.5bb), BTN opens to 2.5bb. You are BB with AK double-suited. What is your maximum 3-bet, and what SPR does a call create?"))
story.append(ex_calc(["Step", "Math (bb units)", "Result"], [
 ["Call the open in your head", "Pot after call = 1.5 blinds + 2.5 open + 2.5 call = 6.5bb", "Max raise = 6.5bb"],
 ["Max 3-bet total", "2.5 call + 6.5 raise", "<b>9bb total</b> (standard 3-bet size)"],
 ["If BTN calls to 9bb", "Pot = 9 (BTN) + 9 (BB) + 0.5 (dead SB) = 18.5bb", "SPR = 91 / 18.5 = 4.9 - deep, playability matters"],
 ["If BTN folds", "You win 4bb (blinds + open) before rake", "GG-style preflop rake on 3-bet pots still applies in many rooms - check yours"],
], [140, 200, 183], TEAL)); story.append(Spacer(1,3))
story.append(ex_take("Pot-limit preflop max-raises are small compared with NLHE all-in 3-bet intuitions: 9bb is the <i>maximum</i> standard 3-bet vs a 2.5bb open. SPR after the call is still ~5, so preflop PLO is mostly about entering playable pots with nut/redraw potential - not about shoving ranges."))
story.append(PageBreak())

story.append(P("Practice drills - cover the answers first", "h2"))
ddata = [
 [P("#", "head"), P("Scenario", "headl"), P("Answer", "headl")],
 [C("<b>D1</b>","cellbc"), C("Pot $120, facing $60 bet. Max raise total in pot-limit?","cell"), C("<b>$240 total</b> (call $60 + raise up to pot-after-call $180)."),
  ],
 [C("<b>D2</b>","cellbc"), C("Pot $200 facing $100 (pot bet). Your combo draw has <b>effective</b> equity 30% to the river, no redraws left (river-like). Call?","cell"), C("Need 25%. EV=.3x400-100=<b>+$20: call</b> (before rake/implied)."),
  ],
 [C("<b>D3</b>","cellbc"), C("Heads-up pot $100, you bet $50 (half pot) as a bluff. Estimated folds 25%. Bet?","cell"), C("Needs FE 33%. EV=.25x100-.75x50=<b>-$12.5: check</b>. Multiway it is worse (all must fold)."),
  ],
 [C("<b>D4</b>","cellbc"), C("Turn draw: 11 unique outs, but 3 lose to nut combos. Effective outs? Hit% by river?","cell"), C("8 effective outs: 8/46 = <b>17.4%</b> win-equity before implied odds/redraws."),
  ],
 [C("<b>D5</b>","cellbc"), C("Blinds 1.5bb total, open to 3bb. Max 3-bet total (pot-limit)?","cell"), C("Call 3 + pot-after-call (1.5+3+3=7.5) = <b>10.5bb total</b>."),
  ],
 [C("<b>D6</b>","cellbc"), C("River, pot $160 facing $80. Your caller equity estimate 28% (half-pot bet).","cell"), C("Needs 80/320=25%. EV=.28x320-80=<b>+$9.6 rake-free</b> - fold it at high rake (p.7)."),
  ],
]
story.append(styled_table(ddata, [38, 230, 255], GOLD))
story.append(Spacer(1,4))
story.append(callout("<b>Formula recap (tear-off):</b> &nbsp;Caller needs <b>e &gt; B/(P+2B)</b> &nbsp;|&nbsp; Bluff needs <b>FE &gt; B/(P+B)</b> (multiway FE = all fold) &nbsp;|&nbsp; <b>Max raise total = P + 2B</b> &nbsp;|&nbsp; <b>MDF = P/(P+B)</b> heads-up only &nbsp;|&nbsp; Price draws at <b>discounted</b> equity: unique outs, minus nut-loss discounts, plus redraw/implied value. &nbsp;In PLO the winning questions are always: <i>whose two cards make the nuts, and what SPR does this bet create?</i>"))
story.append(P("Scope &amp; limits: PLO4 high-only, generic 100bb cash assumptions, heads-up formulas unless multiway is flagged. Preflop ranges are starting points for unknown fields - tighten speculative hands at shorter stacks, widen late steals when blinds fold often. Equity percentages in examples are stated assumptions for the arithmetic; use a PLO equity calculator for exact hand-vs-range numbers.", "small"))

doc = SimpleDocTemplate("plo_cheatsheet.pdf", pagesize=A4, leftMargin=36, rightMargin=36, topMargin=28, bottomMargin=40,
                        title="PLO4 Cheatsheet - Pot-Limit Omaha Math", author="Poker Cheatsheet")
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print("Wrote plo_cheatsheet.pdf")
