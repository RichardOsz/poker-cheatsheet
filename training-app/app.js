/* Hold'em Poker Math Trainer - procedural generators.
   Every question is generated in place from random parameters (pot, bet size,
   equity/fold-equity estimates, board texture, combos...). There is no fixed
   exercise list. Core logic is DOM-free so it can be unit-tested under Node. */
(function (global) {
  "use strict";

  // ---------- helpers ----------
  const rand = (a, b) => a + Math.random() * (b - a);
  const randInt = (a, b) => Math.floor(rand(a, b + 1));
  const pick = (arr) => arr[Math.floor(Math.random() * arr.length)];
  const chance = (p) => Math.random() < p;
  const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));
  const money = (n) => "$" + Math.round(n);
  function shuffle(arr) {
    const a = arr.slice();
    for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
    return a;
  }

  const BET_SIZES = [0.25, 1 / 3, 0.5, 2 / 3, 0.75, 1, 1.25, 1.5, 2];
  const BET_SIZES_BEG = [0.25, 1 / 3, 0.5, 1, 1.5];
  const POTS = [40, 60, 80, 100, 120, 150, 200, 240, 300];
  const POS = ["in position", "out of position", "on the button", "in the big blind"];
  const SEATS = ["UTG", "HJ", "CO", "BTN", "SB", "BB"];
  const SEAT_POS = { UTG: [17, 18], HJ: [50, 10], CO: [83, 18], BTN: [83, 80], SB: [50, 90], BB: [17, 80] };
  function mkTable(hero, villain, heroLabel, villainLabel, center) {
    return { hero, villain, heroLabel: heroLabel || "Hero", villainLabel: villainLabel || "Villain", center: center || (hero + " vs " + villain) };
  }

  // ---------- actual cards shown in the question / on the felt ----------
  // Cards are presentation only: a concrete hand/board that matches what the
  // scenario describes (draw type, medium pair, brick, ...). The numeric
  // estimates in the text (equity, fold equity, outs) stay authoritative.
  const CARD_RANKS = ["2", "3", "4", "5", "6", "7", "8", "9", "T", "J", "Q", "K", "A"];
  const CARD_SUITS = ["s", "h", "d", "c"];
  function freshDeck() { return shuffle(CARD_RANKS.flatMap((r) => CARD_SUITS.map((s) => ({ r, s })))); }
  function takeRank(deck, rank, n) {
    const out = [];
    for (let i = 0; i < (n || 1) && deck.length; i++) {
      const idx = deck.findIndex((c) => c.r === rank);
      if (idx < 0) break;
      out.push(deck.splice(idx, 1)[0]);
    }
    return out;
  }
  function dropRanks(deck, ranks) { for (let i = deck.length - 1; i >= 0; i--) if (ranks.includes(deck[i].r)) deck.splice(i, 1); }
  function distinctRankCards(deck, n, excludeRanks, pool) {
    const ranks = shuffle((pool || CARD_RANKS).filter((r) => !(excludeRanks || []).includes(r))).slice(0, n);
    return ranks.flatMap((r) => takeRank(deck, r, 1));
  }
  function randomHoleCards() { return freshDeck().slice(0, 2); }
  function heroCardsForKey(key) { // "AKs" / "AKo" / "JJ" -> two concrete cards (10 displays as T)
    const hi = key[0], lo = key[1];
    const suits = shuffle(CARD_SUITS.slice());
    if (hi === lo) return [{ r: hi, s: suits[0] }, { r: lo, s: suits[1] }];
    return key.endsWith("s")
      ? [{ r: hi, s: suits[0] }, { r: lo, s: suits[0] }]
      : [{ r: hi, s: suits[0] }, { r: lo, s: suits[1] }];
  }
  function catcherRiverCards() { // medium pocket pair on a 5-card river board (no set)
    const deck = freshDeck();
    const pairRank = pick(CARD_RANKS.slice(5, 11)); // 7..J
    const hero = takeRank(deck, pairRank, 2);
    dropRanks(deck, [pairRank]);
    return { hero, board: distinctRankCards(deck, 5, [pairRank]) };
  }
  function missedHandCards(street) { // bluffing hand that missed: no pair with the board
    const deck = freshDeck();
    const nBoard = street === "river" ? 5 : street === "turn" ? 4 : 3;
    const hero = distinctRankCards(deck, 2);
    dropRanks(deck, hero.map((c) => c.r));
    return { hero, board: distinctRankCards(deck, nBoard, hero.map((c) => c.r)) };
  }
  function semiBluffFlopCards() {
    const type = pick(["flush", "oesd", "combo"]);
    const suit = pick(CARD_SUITS);
    const otherSuit = pick(CARD_SUITS.filter((s) => s !== suit));
    if (type === "oesd") {
      const start = randInt(3, 9);
      const R = (i) => CARD_RANKS[i];
      const suits = shuffle(CARD_SUITS.slice());
      return {
        hero: [{ r: R(start - 1), s: suits[0] }, { r: R(start + 3), s: suits[1] }],
        board: [{ r: R(start), s: suits[2] }, { r: R(start + 1), s: suits[3] }, { r: R(start + 2), s: suits[0] }],
      };
    }
    const ranks = shuffle(CARD_RANKS.slice()).slice(0, 5);
    if (type === "flush") return { hero: [{ r: ranks[0], s: suit }, { r: ranks[1], s: suit }], board: [{ r: ranks[2], s: suit }, { r: ranks[3], s: suit }, { r: ranks[4], s: otherSuit }] };
    const start = randInt(4, 9);
    const low = pick(CARD_RANKS.slice(0, 4).filter((r) => ![CARD_RANKS[start - 1], CARD_RANKS[start], CARD_RANKS[start + 1], CARD_RANKS[start + 2]].includes(r)));
    return {
      hero: [{ r: CARD_RANKS[start - 1], s: suit }, { r: CARD_RANKS[start + 2], s: suit }],
      board: [{ r: CARD_RANKS[start], s: suit }, { r: CARD_RANKS[start + 1], s: suit }, { r: low, s: otherSuit }],
    };
  }
  function drawTurnCards(outs) {
    const suit = pick(CARD_SUITS);
    const otherSuit = pick(CARD_SUITS.filter((s) => s !== suit));
    if (outs >= 9) { // flush draw
      const ranks = shuffle(CARD_RANKS.slice()).slice(0, 6);
      return { hero: [{ r: ranks[0], s: suit }, { r: ranks[1], s: suit }], board: [{ r: ranks[2], s: suit }, { r: ranks[3], s: suit }, { r: ranks[4], s: otherSuit }, { r: ranks[5], s: otherSuit }] };
    }
    if (outs >= 7) { // open-ended straight draw
      const start = randInt(3, 9);
      const R = (i) => CARD_RANKS[i];
      const suits = shuffle(CARD_SUITS.slice());
      const extra = pick(CARD_RANKS.slice(0, 4).filter((r) => ![R(start - 1), R(start), R(start + 1), R(start + 2), R(start + 3)].includes(r)));
      return { hero: [{ r: R(start - 1), s: suits[0] }, { r: R(start + 3), s: suits[1] }], board: [{ r: R(start), s: suits[2] }, { r: R(start + 1), s: suits[3] }, { r: R(start + 2), s: suits[0] }, { r: extra, s: suits[1] }] };
    }
    // gutshot + overcard
    const start = randInt(3, 7);
    const R = (i) => CARD_RANKS[i];
    const suits = shuffle(CARD_SUITS.slice());
    const extra = pick(CARD_RANKS.slice(0, 4).filter((r) => ![R(start), R(start + 1), R(start + 2), R(start + 3)].includes(r)));
    return { hero: [{ r: R(start + 2), s: suits[0] }, { r: R(start + 5), s: suits[1] }], board: [{ r: R(start), s: suits[2] }, { r: R(start + 1), s: suits[3] }, { r: R(start + 3), s: suits[0] }, { r: extra, s: suits[1] }] };
  }
  function valueTurnCards() { // strong value hand on the turn: overpair or top pair
    const deck = freshDeck();
    if (chance(0.5)) {
      const pairRank = pick(CARD_RANKS.slice(10)); // Q/K/A
      const hero = takeRank(deck, pairRank, 2);
      const pool = CARD_RANKS.slice(0, CARD_RANKS.indexOf(pairRank));
      dropRanks(deck, [pairRank]);
      return { hero, board: distinctRankCards(deck, 4, [], pool) };
    }
    const hero = takeRank(deck, "A", 1).concat(distinctRankCards(deck, 1, ["A"]));
    const boardAce = takeRank(deck, "A", 1)[0];
    dropRanks(deck, ["A"]);
    return { hero, board: [boardAce].concat(distinctRankCards(deck, 3, hero.map((c) => c.r))) };
  }
  function dryHighFlopCards() {
    const deck = freshDeck();
    const hi = pick(CARD_RANKS.slice(10)); // Q/K/A
    const suits = shuffle(CARD_SUITS.slice());
    const hiCard = takeRank(deck, hi, 1)[0]; hiCard.s = suits[0];
    dropRanks(deck, [hi]);
    const lows = distinctRankCards(deck, 2, [], CARD_RANKS.slice(0, 7));
    lows.forEach((c, i) => { c.s = suits[i + 1]; });
    return [hiCard].concat(lows);
  }
  function lowBoardCards(n) {
    const deck = freshDeck();
    return distinctRankCards(deck, n, [], CARD_RANKS.slice(0, 7)); // 2..8, nothing completes
  }
  function weakPairFlopCards() { // weak pocket pair + flop (backdoor suit on board)
    const deck = freshDeck();
    const pairRank = pick(CARD_RANKS.slice(2, 7)); // 4..8
    const hero = takeRank(deck, pairRank, 2);
    dropRanks(deck, [pairRank]);
    const board = distinctRankCards(deck, 3, [pairRank]);
    board[0].s = hero[0].s;
    return { hero, board };
  }

  // difficulty: 0 beginner, 1 intermediate, 2 expert
  const LEVELS = ["Beginner", "Intermediate", "Expert"];
  function marginPP(diff) { return [8, 5, 3][diff]; }          // percentage-point margin from break-even
  function marginEV(diff, pot) { return pot * [0.08, 0.05, 0.03][diff]; }
  function stepPct(diff) { return [5, 1, 1][diff]; }

  function makePotBet(diff, sizes) {
    const pot = pick(POTS);
    const size = pick(sizes || (diff === 0 ? BET_SIZES_BEG : BET_SIZES));
    const bet = Math.max(1, Math.round(pot * size));
    return { pot, bet, ratio: bet / pot, sizePct: Math.round((bet / pot) * 100) };
  }
  function pctToFrac(pct, diff) { // pct is a percent number; snap to step for beginners
    const s = stepPct(diff);
    return clamp(Math.round(pct / s) * s, 1, 95) / 100;
  }
  function choiceQ({ topic, topicLabel, title, scenario, options, correctId, explanation, formula, diff, cards }) {
    const opts = shuffle(options.map((o) => ({ id: o.id, label: o.label, correct: o.id === correctId })));
    return { topic, topicLabel, title, level: LEVELS[diff], scenario, type: "choice", options: opts, correctId, explanation, formula, cards };
  }
  function numericQ({ topic, topicLabel, title, scenario, prompt, answer, unit, decimals, explanation, formula, diff, cards }) {
    const tol = unit === "%" ? [2, 1, 0.6][diff] : Math.max(1, answer * 0.04);
    return { topic, topicLabel, title, level: LEVELS[diff], scenario, type: "numeric", prompt, answer, unit, decimals: decimals || 0, tolerance: tol, explanation, formula, cards };
  }
  const ACT_BET = [{ id: "bet", label: "Bet" }, { id: "check", label: "Check / don't bet" }];
  const ACT_CALL = [{ id: "call", label: "Call" }, { id: "fold", label: "Fold" }];

  // ---------- BETTING generators ----------
  function genPureBluff(diff) {
    for (let k = 0; k < 300; k++) {
      const { pot, bet, sizePct } = makePotBet(diff);
      const fe = pctToFrac(rand(8, 88), diff);
      const ev = fe * pot - (1 - fe) * bet;
      if (Math.abs(ev) < marginEV(diff, pot)) continue;
      const be = (bet / (pot + bet)) * 100;
      if (chance(0.3)) {
        return numericQ({
          topic: "betting", topicLabel: "Betting", title: "Pure bluff EV", diff,
          scenario: `Pot ${money(pot)}, you bet ${money(bet)} (${sizePct}% pot) as a pure bluff (no equity). You estimate opponent folds ${Math.round(fe * 100)}% of the time.`,
          prompt: "What is the EV of this bluff, in $? (negative allowed)", answer: ev, unit: "$", decimals: 0, cards: { hero: randomHoleCards(), board: [] },
          explanation: [`Break-even fold equity = B/(P+B) = ${bet}/${pot + bet} = ${be.toFixed(1)}%. You estimated ${Math.round(fe * 100)}% folds.`,
            `EV = FE x P - (1-FE) x B = ${fe.toFixed(2)} x ${pot} - ${(1 - fe).toFixed(2)} x ${bet} = ${money(ev)}.`],
          formula: "EV(bluff) = FE x P - (1-FE) x B",
        });
      }
      return choiceQ({
        topic: "betting", topicLabel: "Betting", title: "Pure bluff or check?", diff,
        scenario: `Pot ${money(pot)}, considering a ${money(bet)} bet (${sizePct}% pot) as a pure bluff (no equity). You estimate opponent folds ${Math.round(fe * 100)}% of the time.`,
        options: ACT_BET, correctId: ev > 0 ? "bet" : "check", cards: { hero: randomHoleCards(), board: [] },
        explanation: [`Break-even fold equity = B/(P+B) = ${bet}/${pot + bet} = ${be.toFixed(1)}% (master table, p.1).`,
          `Estimated folds ${Math.round(fe * 100)}% ${ev > 0 ? "exceeds" : "falls short of"} break-even.`,
          `EV = ${fe.toFixed(2)} x ${pot} - ${(1 - fe).toFixed(2)} x ${bet} = ${money(ev)}.`],
        formula: "EV(bluff) = FE x P - (1-FE) x B",
      });
    }
    return genPureBluff(diff);
  }

  function genSemiBluff(diff) {
    for (let k = 0; k < 300; k++) {
      const { pot, bet, sizePct } = makePotBet(diff, [1 / 3, 0.5, 2 / 3, 0.75]);
      const fe = pctToFrac(rand(8, 75), diff);
      const e = pctToFrac(rand(10, 42), diff);
      const ev = fe * pot + (1 - fe) * (e * (pot + 2 * bet) - bet);
      if (Math.abs(ev) < marginEV(diff, pot)) continue;
      const pureEv = fe * pot - (1 - fe) * bet;
      const pair = pick([
        { h: "BTN", v: "BB", phrase: "on the button vs the big blind (you are in position)" },
        { h: "CO", v: "BB", phrase: "in the cutoff vs the big blind (in position)" },
        { h: "SB", v: "BB", phrase: "in the small blind vs the big blind (out of position)" },
        { h: "BB", v: "BTN", phrase: "in the big blind vs the button raiser (out of position)" },
      ]);
      const q = choiceQ({
        topic: "betting", topicLabel: "Betting", title: "Semi-bluff the draw?", diff,
        scenario: `Pot ${money(pot)} on the flop, you are ${pair.phrase}. You bet ${money(bet)} (${sizePct}% pot) with a strong draw: effective equity if called e = ${Math.round(e * 100)}% (after discounting dirty outs / future costs). Estimate ${Math.round(fe * 100)}% folds.`,
        options: ACT_BET, correctId: ev > 0 ? "bet" : "check", cards: semiBluffFlopCards(),
        explanation: [`Pure-bluff EV at this fold rate would be ${money(pureEv)} (break-even FE = ${(bet / (pot + bet) * 100).toFixed(1)}%).`,
          `With equity: EV = FE x P + (1-FE) x [e x (P+2B) - B] = ${fe.toFixed(2)} x ${pot} + ${(1 - fe).toFixed(2)} x (${e.toFixed(2)} x ${pot + 2 * bet} - ${bet}) = ${money(ev)}.`,
          `The equity leg is why a draw can bet profitably below pure-bluff break-even FE.`],
        formula: "EV(semi-bluff) = FE x P + (1-FE) x [e x (P+2B) - B]",
      });
      q.table = mkTable(pair.h, pair.v, "Hero", "Villain", pair.h + " vs " + pair.v);
      return q;
    }
    return genSemiBluff(diff);
  }

  function genValueSizing(diff) {
    for (let k = 0; k < 400; k++) {
      const pot = pick(POTS);
      const sizes = [1 / 3, 2 / 3, 1];
      let call = pctToFrac(rand(55, 90), diff);        // call prob at smallest size
      let e = pctToFrac(rand(58, 78), diff);           // equity vs calling range at smallest size
      const rows = sizes.map((s, i) => {
        const bet = Math.round(pot * s);
        const callP = clamp(call - i * rand(12, 26) / 100, 0.05, 0.97);
        const eq = clamp(e - i * rand(8, 20) / 100, 0.05, 0.95);
        const fe = 1 - callP;
        const ev = fe * pot + callP * (eq * (pot + 2 * bet) - bet);
        return { bet, sizePct: Math.round(bet / pot * 100), callP, eq, ev };
      });
      const sorted = rows.slice().sort((a, b) => b.ev - a.ev);
      if (sorted[0].ev - sorted[1].ev < pot * 0.03) continue; // need a clear winner
      const best = sorted[0];
      return choiceQ({
        topic: "betting", topicLabel: "Betting", title: "Value-bet sizing", diff,
        scenario: `Turn, pot ${money(pot)}, you have a strong value hand. Estimates by size - smaller bets are called by weaker hands (higher equity for you), bigger bets only by better hands:\n` +
          rows.map((r) => `• Bet ${money(r.bet)} (${r.sizePct}%): called ${Math.round(r.callP * 100)}%, your equity when called ${Math.round(r.eq * 100)}%`).join("\n"),
        options: rows.map((r, i) => ({ id: "s" + i, label: `Bet ${money(r.bet)} (${r.sizePct}% pot)` })),
        correctId: "s" + rows.indexOf(best), cards: valueTurnCards(),
        explanation: rows.map((r) => `Bet ${money(r.bet)}: EV = ${(1 - r.callP).toFixed(2)} x ${pot} + ${r.callP.toFixed(2)} x (${r.eq.toFixed(2)} x ${pot + 2 * r.bet} - ${r.bet}) = ${money(r.ev)}.`),
        formula: "EV(bet) = FE x P + (1-FE) x [e x (P+2B) - B]  -  size chooses the calling range",
      });
    }
    return genValueSizing(diff);
  }

  // ---------- FACING generators ----------
  function genPotOddsCall(diff) {
    for (let k = 0; k < 300; k++) {
      const { pot, bet, sizePct } = makePotBet(diff);
      const e = pctToFrac(rand(8, 80), diff);
      const ev = e * (pot + 2 * bet) - bet;
      if (Math.abs(ev) < marginEV(diff, pot)) continue;
      const need = bet / (pot + 2 * bet) * 100;
      if (chance(0.25)) {
        return numericQ({
          topic: "facing", topicLabel: "Facing a bet", title: "Call EV (no future action)", diff,
          scenario: `River (no future action). Pot ${money(pot)}, you face a ${money(bet)} bet (${sizePct}% pot). Your equity vs his betting range is ${Math.round(e * 100)}%.`,
          prompt: "EV of calling, in $? (negative allowed)", answer: ev, unit: "$", decimals: 0, cards: catcherRiverCards(),
          explanation: [`Needed equity = B/(P+2B) = ${bet}/${pot + 2 * bet} = ${need.toFixed(1)}%.`,
            `EV(call) = e x (P+2B) - B = ${e.toFixed(2)} x ${pot + 2 * bet} - ${bet} = ${money(ev)}.`],
          formula: "EV(call) = e x (P + 2B) - B   |   call if e > B/(P+2B)",
        });
      }
      const pair = pick([
        { h: "BB", v: "BTN", phrase: "in the big blind facing a button open" },
        { h: "SB", v: "CO", phrase: "in the small blind facing a cutoff open" },
        { h: "BTN", v: "BB", phrase: "on the button facing a big-blind lead" },
        { h: "CO", v: "BB", phrase: "in the cutoff facing a big-blind lead" },
      ]);
      const q = choiceQ({
        topic: "facing", topicLabel: "Facing a bet", title: "Call or fold?", diff,
        scenario: `Pot ${money(pot)}, you are ${pair.phrase}, facing a ${money(bet)} bet (${sizePct}% pot). No meaningful future bets expected (river-like). Your equity vs his betting range: ${Math.round(e * 100)}%.`,
        options: ACT_CALL, correctId: ev > 0 ? "call" : "fold", cards: catcherRiverCards(),
        explanation: [`Needed equity = B/(P+2B) = ${bet}/${pot + 2 * bet} = ${need.toFixed(1)}% (you have ${Math.round(e * 100)}%).`,
          `EV(call) = ${e.toFixed(2)} x ${pot + 2 * bet} - ${bet} = ${money(ev)}.`],
        formula: "EV(call) = e x (P + 2B) - B",
      });
      q.table = mkTable(pair.h, pair.v, "Hero", "Villain", pair.h + " vs " + pair.v);
      return q;
    }
    return genPotOddsCall(diff);
  }

  function genMDFDefence(diff) {
    for (let k = 0; k < 200; k++) {
      const { pot, bet, sizePct } = makePotBet(diff, diff === 0 ? BET_SIZES_BEG : BET_SIZES);
      const maxFold = bet / (pot + bet) * 100;
      const foldPct = Math.round(clamp(maxFold + (chance(0.5) ? -1 : 1) * rand(marginPP(diff) + 2, marginPP(diff) + 30), 2, 96));
      const enough = foldPct <= maxFold;
      return choiceQ({
        topic: "facing", topicLabel: "Facing a bet", title: "MDF check", diff,
        scenario: `Pot ${money(pot)}, opponent bets ${money(bet)} (${sizePct}% pot). In this spot your range folds ${foldPct}% of the time (before raises). Are you defending enough?`,
        options: [
          { id: "enough", label: "Defending enough (no auto-profit)" },
          { id: "toomuch", label: "Folding too much (any-two bluffs profit)" },
        ],
        correctId: enough ? "enough" : "toomuch",
        explanation: [`Max fold = B/(P+B) = ${bet}/${pot + bet} = ${maxFold.toFixed(1)}%; MDF (min. defend) = P/(P+B) = ${100 - maxFold.toFixed(1)}%.`,
          `You fold ${foldPct}% - ${enough ? "inside the limit, so his pure bluffs cannot auto-profit." : "that exceeds the limit, so his bluff EV = " + money((foldPct / 100) * pot - (1 - foldPct / 100) * bet) + " per bluff: auto-profit."}`,
          `Note: MDF is a fold-frequency rule, not 1 minus break-even equity (p.3).`],
        formula: "MDF = P/(P+B)   |   max fold = B/(P+B)",
      });
    }
    return genMDFDefence(diff);
  }

  function genRiverCatcher(diff) {
    for (let k = 0; k < 400; k++) {
      const { pot, bet, sizePct } = makePotBet(diff, [0.5, 2 / 3, 0.75, 1, 1.25, 1.5]);
      let V = randInt(30, 120), Bl = randInt(10, 90);
      const blocker = diff === 2 && chance(0.6) ? pick(["value", "bluff"]) : null;
      const removed = blocker ? Math.round((blocker === "value" ? V : Bl) * rand(0.1, 0.35)) : 0;
      const Ve = V - (blocker === "value" ? removed : 0);
      const Ble = Bl - (blocker === "bluff" ? removed : 0);
      if (Ve < 5 || Ble < 3) continue;
      const e = Ble / (Ve + Ble);
      const need = bet / (pot + 2 * bet);
      if (Math.abs(e - need) * 100 < marginPP(diff) + 1) continue;
      const call = e > need;
      return choiceQ({
        topic: "facing", topicLabel: "Facing a bet", title: "River bluff-catcher & blockers", diff,
        scenario: `River, pot ${money(pot)}, facing ${money(bet)} (${sizePct}% pot). You hold a bluff-catcher: beats all his bluffs, loses to all value. His betting range: ${V} value combos vs ${Bl} bluff combos.` +
          (blocker ? `\nYour hand blocks ${removed} ${blocker} combos (they cannot be in his range).` : "") +
          `\nNeeded equity = ${bet}/${pot + 2 * bet} = ${(need * 100).toFixed(1)}%.`,
        options: ACT_CALL, correctId: call ? "call" : "fold", cards: catcherRiverCards(),
        explanation: [`After blockers: ${Ve} value vs ${Ble} bluff combos, so your equity = ${Ble}/${Ve + Ble} = ${(e * 100).toFixed(1)}%.`,
          blocker === "value" ? "Your card removed value combos - that blocker helps a caller." : blocker === "bluff" ? "Your card removed bluff combos - fewer bluffs to beat, that blocker hurts a caller." : "No blocker effect in this spot.",
          `EV(call) = ${e.toFixed(2)} x ${pot + 2 * bet} - ${bet} = ${money(e * (pot + 2 * bet) - bet)} (rake-free).`],
        formula: "e = bluff combos / (value + bluff combos)  |  call if e > B/(P+2B)",
      });
    }
    return genRiverCatcher(diff);
  }

  function genFacingOverbet(diff) {
    for (let k = 0; k < 400; k++) {
      const { pot, bet, sizePct } = makePotBet(diff, [1, 1.25, 1.5, 2]);
      const eB = pctToFrac(rand(70, 92), diff) / 1;         // equity vs bluffs
      const eV = pctToFrac(rand(2, 35), diff);              // equity vs value (fraction from pctToFrac: already /100? pctToFrac returns fraction of percent input)
      const eBf = eB; const eVf = eV;
      const f = pctToFrac(rand(8, 65), diff);               // opponent bluff fraction
      const e = f * eBf + (1 - f) * eVf;
      const need = bet / (pot + 2 * bet);
      if (Math.abs(e - need) * 100 < marginPP(diff)) continue;
      const needF = clamp((need - eVf) / Math.max(0.05, eBf - eVf), 0, 1.5);
      return choiceQ({
        topic: "facing", topicLabel: "Facing a bet", title: "Facing an overbet", diff,
        scenario: `River, pot ${money(pot)}, facing a ${money(bet)} overbet (${sizePct}% pot). You hold a medium pair: equity ${Math.round(eBf * 100)}% vs his bluffs, only ${Math.round(eVf * 100)}% vs his value. Estimate his betting range is ${Math.round(f * 100)}% bluffs.`,
        options: ACT_CALL, correctId: e > need ? "call" : "fold", cards: catcherRiverCards(),
        explanation: [`Needed equity = ${bet}/${pot + 2 * bet} = ${(need * 100).toFixed(1)}%.`,
          `Your equity = f x ${eBf.toFixed(2)} + (1-f) x ${eVf.toFixed(2)} = ${e.toFixed(2)} (${(e * 100).toFixed(1)}%).`,
          `Break-even bluff share = ${(need * 100).toFixed(1)}% needs f >= ${(needF * 100).toFixed(0)}% bluffs - MDF assumes balance; your read of f decides.`],
        formula: "e = f x e(bluffs) + (1-f) x e(value)  |  call if e > B/(P+2B)",
      });
    }
    return genFacingOverbet(diff);
  }

  function genDrawImplied(diff) {
    for (let k = 0; k < 400; k++) {
      const { pot, bet, sizePct } = makePotBet(diff, [0.5, 2 / 3, 0.75, 1]);
      const outs = randInt(6, 12);
      const dirty = diff === 0 ? 0 : randInt(0, Math.min(3, outs - 5));
      const clean = outs - dirty;
      const hit = clean / 47;
      const impliedOptions = [0, 0, 50, 100, 150, 200, 250];
      const implied = Math.round(pick(impliedOptions) * (pot / 200 || 1) / 5) * 5;
      const e = hit;
      const ev = e * (pot + 2 * bet) - bet + e * implied;
      if (Math.abs(ev) < marginEV(diff, pot)) continue;
      const need = bet / (pot + 2 * bet) * 100;
      return choiceQ({
        topic: "facing", topicLabel: "Facing a bet", title: "Draw: implied odds", diff,
        scenario: `Turn, pot ${money(pot)}, facing ${money(bet)} (${sizePct}% pot) with a draw. Gross outs: ${outs}${dirty ? `, but ${dirty} are dirty (complete a better hand for opponent)` : ""} -> ${clean} clean outs, hit by river approx ${Math.round(hit * 100)}%. Stacks are deep enough that ${implied ? `when you hit you expect to win an extra ${money(implied)} net on the river (villain pays off)` : "villain will not pay off when you hit (implied odds approx $0)"}.`,
        options: ACT_CALL, correctId: ev > 0 ? "call" : "fold", cards: drawTurnCards(outs),
        explanation: [`Raw price: need ${need.toFixed(1)}% equity; your hit chance is only ${Math.round(hit * 100)}%, raw EV = ${money(e * (pot + 2 * bet) - bet)}.`,
          `Implied adjustment: + hit% x extra-won = ${hit.toFixed(2)} x ${implied} = ${money(hit * implied)}.`,
          `Total approx EV = ${money(ev)}. ${dirty ? "Dirty outs were discounted before pricing - hit% is not the same as having the draw." : ""}`],
        formula: "EV(call) approx e x (P+2B) - B + e x (implied extra won) - reverse-implied cost",
      });
    }
    return genDrawImplied(diff);
  }

  // ---------- QUICK FORMULA generators ----------
  function genBreakeven(diff) {
    const { pot, bet, sizePct } = makePotBet(diff);
    const mode = pick(["caller", "bluff", "mdf"]);
    const b = bet / pot;
    const conf = {
      caller: { ans: b / (1 + 2 * b) * 100, ask: "What equity % do you need to call profitably (rake-free)?", f: "Caller needs e > B/(P+2B)" },
      bluff: { ans: b / (1 + b) * 100, ask: "What fold equity % does this bet need to break even as a pure bluff?", f: "Bluff needs FE > B/(P+B)" },
      mdf: { ans: 100 / (1 + b), ask: "What % of your range must you defend (MDF) so any-two bluffs cannot auto-profit?", f: "MDF = P/(P+B); max fold = B/(P+B)" },
    }[mode];
    return numericQ({
      topic: "breakeven", topicLabel: "Quick formulas", title: "Break-even calculation", diff,
      scenario: `Pot (before the bet) ${money(pot)}, bet ${money(bet)} (${sizePct}% pot).`,
      prompt: conf.ask, answer: conf.ans, unit: "%", decimals: 1,
      explanation: [`b = B/P = ${bet}/${pot} = ${b.toFixed(2)} (approx ${sizePct}% pot).`, `${conf.f}: ${conf.ans.toFixed(1)}%.`],
      formula: conf.f,
    });
  }

  function genEVCalc(diff) {
    const q = chance(0.5) ? genPureBluff(diff) : genPotOddsCall(diff);
    q.topic = "breakeven"; q.topicLabel = "Quick formulas";
    return q;
  }

  // ---------- BOARD ANATOMY ----------
  const RANKS = ["2", "3", "4", "5", "6", "7", "8", "9", "T", "J", "Q", "K", "A"];
  const SUITS = ["s", "h", "d", "c"];
  function cardsStr(cards) { return cards.map((c) => c.r + c.s).join("-"); }
  function uniqRanks(exclude, n, lo, hi) {
    const pool = RANKS.map((r, i) => i).filter((i) => i >= lo && i <= hi && !exclude.includes(i));
    return shuffle(pool).slice(0, n);
  }
  function genBoard(diff) {
    const kind = pick(["dryHigh", "wetConnected", "broadway", "lowDry", "pairedHigh", "monotone", "turnCard"]);
    const ctx = pick(["Button raised, BB called", "CO raised, BB called", "HJ raised, SB called"]);
    const opts3 = [
      { id: "raiser", label: "Preflop raiser" },
      { id: "caller", label: "Caller / defender" },
      { id: "mixed", label: "Mixed - depends on specific combos" },
    ];
    const ctxHero = ctx.startsWith("Button") ? "BTN" : ctx.split(" ")[0];
    const ctxVillain = ctx.includes("SB called") ? "SB" : "BB";
    const ctxTable = mkTable(ctxHero, ctxVillain, "Preflop raiser", "Caller", ctxHero + " raised · " + ctxVillain + " called");
    function mk(correctId, scenario, why, table, cards) {
      const q = choiceQ({
        topic: "board", topicLabel: "Board anatomy", title: "Board anatomy", diff,
        scenario, options: opts3, correctId, cards,
        explanation: [why], formula: "Range advantage = more equity overall  |  Nut advantage = more of the strongest combos",
      });
      q.table = table || ctxTable;
      return q;
    }
    if (kind === "dryHigh") {
      const hi = randInt(11, 12); // Q/K
      const lows = uniqRanks([hi], 2, 1, 6);
      const suits = shuffle(SUITS.slice());
      const cards = [{ r: RANKS[hi], s: suits[0] }, { r: RANKS[lows[0]], s: suits[1] }, { r: RANKS[lows[1]], s: suits[2] }];
      return mk("raiser", `Flop ${cardsStr(cards)} (dry, high, rainbow). ${ctx}. Who does this flop favour?`,
        "Dry high rainbow favours the raiser: overcards and AA/KK/AK-type combos live in opening ranges; the caller folds most weak pairs/draws. Small wide c-bet spot (#3).", undefined, { hero: [], board: cards });
    }
    if (kind === "wetConnected") {
      const start = randInt(5, 9);
      const suits = [SUITS[randInt(0, 3)], SUITS[randInt(0, 3)]];
      const cards = [0, 1, 2].map((i) => ({ r: RANKS[start + i], s: i < 2 ? suits[0] : SUITS[(suits.indexOf(suits[0]) + 1) % 4] }));
      return mk("caller", `Flop ${cardsStr(cards)} (wet, connected, two-tone). ${ctx}, defender is in the blinds. Who does this flop favour?`,
        "Wet connected boards favour the caller/defender: suited connectors, small pairs and straight/flush draws concentrate in calling ranges; the raiser is capped on many straights. Bet polar/check more, float and raise draws as defender.", undefined, { hero: [], board: cards });
    }
    if (kind === "broadway") {
      const start = randInt(9, 10); // T-J-Q or J-Q-K... K-A via 10=Q start gives Q-K-A (indices 10,11,12)
      const suits = shuffle(SUITS.slice());
      const cards = [0, 1, 2].map((i) => ({ r: RANKS[start + i], s: suits[i] }));
      return mk("raiser", `Flop ${cardsStr(cards)} (broadway coordinated). ${ctx}. Who does this flop favour?`,
        "Broadway coordinated boards favour the raiser: straights and top pairs concentrate in opening ranges, the caller has fewer broadway combos after calling preflop.", undefined, { hero: [], board: cards });
    }
    if (kind === "lowDry") {
      const lows = uniqRanks([], 3, 0, 5).sort((a, b) => a - b);
      const suits = shuffle(SUITS.slice());
      const cards = lows.map((r, i) => ({ r: RANKS[r], s: suits[i] }));
      return mk("caller", `Flop ${cardsStr(cards)} (low, dry, rainbow). ${ctx}, defender in BB. Who does this flop favour?`,
        "Low dry boards favour the BB/caller relatively: the BB defends low pairs, weak aces and wheel-ish hands; the raiser's high-card range misses often. Bettor should check back / bet small and polar.", undefined, { hero: [], board: cards });
    }
    if (kind === "pairedHigh") {
      const pr = pick([11, 12]); const k = randInt(2, 7);
      const s1 = SUITS[randInt(0, 3)]; let s2 = SUITS[randInt(0, 3)]; if (s2 === s1) s2 = SUITS[(SUITS.indexOf(s1) + 1) % 4];
      const cards = [{ r: RANKS[pr], s: s1 }, { r: RANKS[pr], s: s2 }, { r: RANKS[k], s: SUITS[randInt(0, 3)] }];
      return mk("raiser", `Flop ${cardsStr(cards)} (paired high). ${ctx}. Who does this flop favour?`,
        "Paired-high boards favour the raiser: board trips go to whoever holds a pocket pair / AK-type combos, which sit far more in the raising range than the calling range.", undefined, { hero: [], board: cards });
    }
    if (kind === "monotone") {
      const s = pick(SUITS); const rs = uniqRanks([], 3, 2, 12);
      const cards = rs.map((r) => ({ r: RANKS[r], s }));
      return mk("mixed", `Flop ${cardsStr(cards)} (monotone - three of one suit). ${ctx}. Who does this flop favour?`,
        "Monotone is mixed: the caller has more flush draws, the raiser often has more nut-flush combos (suited broadway raises). Advantage splits by flush rank - play polar, do not range-bet big.", undefined, { hero: [], board: cards });
    }
    // turnCard subtype
    const sub = pick(["aceTurn", "brickTurn", "straightTurn"]);
    if (sub === "aceTurn") {
      return mk("raiser", `Flop K-7-2 rainbow, turn A (overcard). You were the preflop raiser and c-bet the flop; BB called. Who gained most on the turn?`,
        "The ace turn spikes the raiser's range (AA/AK/AQ combos the caller rarely has) - a barrel card (spot #8). His pairs without an ace lose relative value.",
        mkTable("BTN", "BB", "Preflop raiser", "Caller", "BTN raised · BB called"),
        { hero: [], board: [{ r: "K", s: "s" }, { r: "7", s: "h" }, { r: "2", s: "d" }, { r: "A", s: "c" }] });
    }
    if (sub === "straightTurn") {
      return mk("caller", `Flop 9-8-2, turn 7 (completes straights using T/J). ${ctx}; defender calls preflop with suited connectors. Who gained most on the turn?`,
        "Straight-completing turns favour the side with connectors in range - typically the BB caller who defends suited connectors/gappers. Second-nut straights and overpairs freeze.",
        undefined, { hero: [], board: [{ r: "9", s: "s" }, { r: "8", s: "h" }, { r: "2", s: "d" }, { r: "7", s: "c" }] });
    }
    return mk("raiser", `Flop K-7-2 rainbow, turn 3 (brick: low, disconnected, completes nothing). You c-bet as raiser, BB called. Who gained on the turn?`,
      "Nobody improved - draws miss and the caller's range stays capped, so the previous bettor/range leader gains relative fold equity. A barrel/probe card (spots #5/#8), if your sizing needs only modest folds.",
      mkTable("BTN", "BB", "Preflop raiser", "Caller", "BTN raised · BB called"),
      { hero: [], board: [{ r: "K", s: "s" }, { r: "7", s: "h" }, { r: "2", s: "d" }, { r: "3", s: "c" }] });
  }

  // ---------- AUTO-PROFIT spots ----------
  function genAutoProfit(diff) {
    const spots = [
      {
        street: "Flop / checked-to spots", correct: "Bet 25-33% pot with (near) your whole range",
        table: mkTable("BTN", "BB", "Hero · PFR", "Villain · BB"),
        cards: () => ({ hero: [], board: dryHighFlopCards() }),
        scenario: (pot) => `Flop, pot ${money(pot)}. Preflop raiser (you, on the button) checked to the big blind; opponent (BB) checks again on a dry high board that favours your range. His likely holdings: weak pairs, ace-high, missed draws.`,
        why: "Spot #1: small bet needs only 20-25% folds; a capped checking range folds far more. Even your weakest bluff profits.",
      },
      {
        street: "River", correct: "Lead a small river bet (25-33% pot) instead of checking",
        table: mkTable("BTN", "BB", "Hero", "Villain · BB"),
        cards: () => catcherRiverCards(),
        scenario: (pot) => `River, pot ${money(pot)}, checked to you twice. Your medium pair beats his bluffs but cannot call a big bet if you check and he bets.`,
        why: "Spot #2: seizing the small-bet FE math denies him a big bluff and flips a likely check-fold into a small bet.",
      },
      {
        street: "Flop", correct: "Range c-bet 25-33% pot with (near) 100% of your range",
        cards: () => ({ hero: [], board: [{ r: "K", s: "s" }, { r: "7", s: "h" }, { r: "2", s: "d" }] }),
        scenario: (pot) => `Flop K-7-2 rainbow, pot ${money(pot)}. You raised preflop; BB called. Board smashes your opening range (range + nut advantage).`,
        why: "Spot #3: at 33% pot he can fold at most 25% (MDF) before bluffs auto-profit, yet his calling range folds far more than that here.",
      },
      {
        street: "River", correct: "Overbet 125-200% pot (polar: nuts + blocker bluffs only)",
        table: mkTable("BTN", "BB", "Hero", "Villain · BB"),
        cards: () => ({ hero: [{ r: "A", s: "s" }, { r: "K", s: "h" }], board: lowBoardCards(5) }),
        scenario: (pot) => `River brick, pot ${money(pot)}. Opponent (BB) check-called flop and turn with a capped range (weak pairs / missed draws). You hold the nuts or a blocker-rich bluff; nothing in between.`,
        why: "Spot #4: at 150% pot he needs 37.5% equity to call - his bluff-catchers rarely have it vs your polar range, so he over-folds.",
      },
      {
        street: "Turn", correct: "Probe bet 33-50% pot (value + semi-bluffs)",
        table: mkTable("BB", "BTN", "Hero · BB", "Villain · BTN"),
        cards: () => ({ hero: [], board: lowBoardCards(4) }),
        scenario: (pot) => `Turn brick, pot ${money(pot)}. Opponent (BTN) c-bet small on the flop, turn changed nothing for his range and helps your checking range.`,
        why: "Spot #5: his range is capped and he faces a fresh FE decision; you need only 25-33% folds at these sizes.",
      },
      {
        street: "Any street facing a bet (best on flop vs small c-bets)", correct: "Defend wide: call with pairs/draws/backdoors, raise strong draws & value",
        table: mkTable("BB", "BTN", "Hero · BB", "Villain · BTN"),
        cards: () => weakPairFlopCards(),
        scenario: (pot) => `Pot ${money(pot)}, opponent (BTN) bets only 25% pot (${money(pot * 0.25)}). You hold a weak pair / ace with backdoors (approx 30% equity vs his betting range).`,
        why: "Spot #6: at this price you need only 16.7% equity and MDF says defend 80% - auto-folding donates auto-profit bluffs.",
      },
    ];
    const sp = pick(spots);
    const pot = pick(POTS);
    const spTable = sp.table || mkTable(pick(["BTN", "CO", "HJ", "UTG"]), "BB", "Hero · PFR", "Villain · BB");
    const wrongs = [
      "Bet pot (100%) with your whole range",
      "Overbet 200% pot with everything",
      "Check back and give up",
      "Fold everything except premium hands",
      "Bet 75% pot only with the nuts, check everything else",
    ].filter((w) => w !== sp.correct);
    const options = shuffle([{ id: "ok", label: sp.correct, correct: true }].concat(shuffle(wrongs).slice(0, 3).map((w, i) => ({ id: "w" + i, label: w, correct: false }))));
    return {
      topic: "autoprofit", topicLabel: "Auto-profit spots", title: "Auto-profit spot?", level: LEVELS[diff],
      scenario: `Street: ${sp.street}.\n` + sp.scenario(pot), type: "choice", options,
      correctId: "ok", table: spTable, cards: sp.cards ? sp.cards() : undefined, explanation: [sp.why], formula: "Auto-profit: opponent must fold/continue beyond break-even (p.1 master table)",
      _correctLabel: sp.correct,
    };
  }

  // ---------- MDA micros ----------
  function genMDA(diff) {
    if (chance(0.3)) { // defence variant
      for (let k = 0; k < 200; k++) {
        const { pot, bet, sizePct } = makePotBet(diff, [0.75, 1, 1.25, 1.5]);
        const bluffShare = pctToFrac(rand(6, 30), diff);
        const e = bluffShare; // catcher beats bluffs, loses to value
        const need = bet / (pot + 2 * bet);
        if (Math.abs(e - need) * 100 < marginPP(diff)) continue;
        return choiceQ({
          topic: "mda", topicLabel: "MDA micros <25NL", title: "MDA: river defence at micros", diff,
          scenario: `NL10 ($10NL). River, pot ${money(pot)}, unknown pool opponent bets ${money(bet)} (${sizePct}% pot). MDA pool data: pool river bets at micros are value-heavy - only approx ${Math.round(bluffShare * 100)}% bluffs. Your pair beats bluffs, loses to value.`,
          options: ACT_CALL, correctId: e > need ? "call" : "fold", cards: catcherRiverCards(),
          explanation: [`Needed equity = ${(need * 100).toFixed(1)}%; your equity approx = bluff share = ${Math.round(e * 100)}% (MDA tendency, p.7).`,
            `Pool river under-bluffing means folding more than MDF here is correct - hero calls bleed rake at <25NL.`],
          formula: "e approx bluff share of betting range  |  call if e > B/(P+2B)",
        });
      }
    }
    for (let k = 0; k < 300; k++) {
      const street = pick(["flop", "turn", "river"]);
      const segment = pick(["unknown pool", "unknown pool", "unknown pool", "calling station", "tight over-folder"]);
      let poolFold;
      if (segment === "calling station") poolFold = rand(5, 35);
      else if (segment === "tight over-folder") poolFold = rand(45, 85);
      else poolFold = street === "flop" ? rand(12, 32) : street === "turn" ? rand(32, 58) : rand(55, 78);
      poolFold = Math.round(poolFold);
      const { pot, bet, sizePct } = makePotBet(diff, [1 / 3, 0.5, 0.75, 1, 1.5]);
      const be = bet / (pot + bet) * 100;
      const gap = poolFold - be;
      if (Math.abs(gap) < marginPP(diff) + 2) continue;
      if (chance(0.3)) {
        return numericQ({
          topic: "mda", topicLabel: "MDA micros <25NL", title: "MDA exploit gap", diff,
          scenario: `NL25 or below. ${street === "flop" ? "Flop" : street === "turn" ? "Turn" : "River"}: pot ${money(pot)}, you consider a ${money(bet)} bluff (${sizePct}% pot) vs ${segment}. Pool fold frequency to this size: ${poolFold}%.`,
          prompt: "Exploit gap in percentage points (pool fold% minus break-even FE%)", answer: gap, unit: "pp", decimals: 0, cards: missedHandCards(street),
          explanation: [`Break-even FE = B/(P+B) = ${bet}/${pot + bet} = ${be.toFixed(1)}%.`, `Gap = ${poolFold}% - ${be.toFixed(1)}% = ${gap.toFixed(0)}pp. ${gap > 0 ? "Positive: bluffs auto-profit vs this pool/segment." : "Negative: pool calls too much - bluff less, value bet more."}`],
          formula: "MDA exploit gap = pool fold% - B/(P+B)",
        });
      }
      return choiceQ({
        topic: "mda", topicLabel: "MDA micros <25NL", title: "MDA bluff decision", diff,
        scenario: `NL25 or below, ${street}. Pot ${money(pot)}, considering a ${money(bet)} bluff (${sizePct}% pot, no equity). Opponent: ${segment}. ${segment.includes("station") ? "He rarely folds any street." : segment.includes("over-folder") ? "He folds turn/river to pressure." : "Use pool tendencies for this street."} Pool fold frequency to this size: approx ${poolFold}%.`,
        options: ACT_BET, correctId: gap > 0 ? "bet" : "check", cards: missedHandCards(street),
        explanation: [`Break-even FE = ${be.toFixed(1)}%; pool folds ${poolFold}% -> gap ${gap.toFixed(0)}pp.`,
          segment.includes("station") ? "Segment overrides pool average: stations under-fold, so turn bluff EV down / value-bet instead." : "At micros the fold gap widens flop -> turn -> river (p.7); check the street before bluffing."],
        formula: "Exploit gap = pool fold% - B/(P+B)  (>0: bluff)",
      });
    }
    return genMDA(diff);
  }


  // ---------- GG RUSH & CASH (NL5/NL10, 100bb) ----------
  function ggDeduct(finalPotBB) { return Math.min(0.05 * finalPotBB, 3) + (finalPotBB >= 30 ? 0.5 : 0); }
  const GG_STAKES = [{ label: "NL5 ($0.02/$0.05)", bb: 0.05 }, { label: "NL10 ($0.05/$0.10)", bb: 0.10 }];
  const ggMoney = (bbAmt, stakeBb) => "$" + (bbAmt * stakeBb).toFixed(2);
  const POS5 = ["UTG", "HJ", "CO", "BTN", "SB"];

  function genGGPostflop(diff) {
    for (let k = 0; k < 400; k++) {
      const stake = pick(GG_STAKES);
      const potBB = pick([15, 20, 25, 30, 40, 50, 60, 80, 100, 120]);
      const size = pick(diff === 0 ? BET_SIZES_BEG : BET_SIZES);
      const betBB = Math.max(1, Math.round(potBB * size * 2) / 2);
      const isBluff = chance(0.5);
      const frac = pctToFrac(rand(8, 85), diff);
      let evBB, rawBB, dedBB, finalBB, correctId, options, scenario;
      if (isBluff) {
        finalBB = potBB + betBB; dedBB = ggDeduct(finalBB);
        evBB = frac * (potBB - dedBB) - (1 - frac) * betBB;
        rawBB = frac * potBB - (1 - frac) * betBB;
        if (Math.abs(evBB) < [1.2, 0.8, 0.5][diff]) continue;
        options = ACT_BET; correctId = evBB > 0 ? "bet" : "check";
        scenario = `${stake.label} Rush & Cash, 100bb stacks. You are on the BTN. Pot ${ggMoney(potBB, stake.bb)} (${potBB}bb), pure-bluff bet ${ggMoney(betBB, stake.bb)} (${betBB}bb, no equity). Estimate villain (BB) folds ${Math.round(frac * 100)}%.\nGG rake: 5% capped at 3bb, plus 0.5bb Cash Drop fee if the final pot is 30bb+.`;
      } else {
        finalBB = potBB + 2 * betBB; dedBB = ggDeduct(finalBB);
        evBB = frac * ((potBB + betBB) - dedBB) - (1 - frac) * betBB;
        rawBB = frac * (potBB + 2 * betBB) - betBB;
        if (Math.abs(evBB) < [1.2, 0.8, 0.5][diff]) continue;
        options = ACT_CALL; correctId = evBB > 0 ? "call" : "fold";
        scenario = `${stake.label} Rush & Cash, 100bb stacks. You are in the BB. Pot ${ggMoney(potBB, stake.bb)} (${potBB}bb), facing a ${ggMoney(betBB, stake.bb)} bet (${betBB}bb). Your equity vs his betting range: ${Math.round(frac * 100)}% (river-like, no future action).\nGG rake: 5% capped at 3bb, plus 0.5bb Cash Drop fee if the final pot is 30bb+.`;
      }
      const q = choiceQ({
        topic: "ggrush", topicLabel: "GG Rush NL5/10", title: isBluff ? "GG Rush: bluff after rake?" : "GG Rush: call after rake?", diff,
        scenario, options, correctId, cards: isBluff ? { hero: randomHoleCards(), board: [] } : catcherRiverCards(),
        explanation: [
          `Rake-free EV would be ${rawBB.toFixed(1)}bb.`,
          `Final pot ${finalBB}bb: GG deducts ${dedBB.toFixed(2)}bb (5% capped at 3bb${finalBB >= 30 ? " + 0.5bb Cash Drop fee (pot 30bb+)" : ""}).`,
          `Rake-adjusted EV = ${evBB.toFixed(1)}bb (${ggMoney(evBB, stake.bb)} at ${stake.label.split(" ")[0]}). ${evBB > 0 ? "Still profitable after rake." : "Rake/fee kills it - the rake-free answer flips or fails."}`,
        ],
        formula: "GG Rush: rake = min(5% pot, 3bb) + 0.5bb fee if pot >= 30bb",
      });
      q.table = isBluff ? mkTable("BTN", "BB", "Hero", "Villain · BB") : mkTable("BB", "BTN", "Hero · BB", "Villain · BTN");
      return q;
    }
    return genGGPostflop(diff);
  }

  const RFI_TEMPLATES = [
    { hand: "AA", min: 0 }, { hand: "KK", min: 0 }, { hand: "QQ", min: 0 }, { hand: "JJ", min: 0 }, { hand: "TT", min: 0 }, { hand: "99", min: 0 },
    { hand: "AKs", min: 0 }, { hand: "AKo", min: 0 }, { hand: "AQs", min: 0 }, { hand: "AQo", min: 0 }, { hand: "AJs", min: 0 }, { hand: "KQs", min: 0 }, { hand: "A4s", min: 0 },
    { hand: "88", min: 1 }, { hand: "77", min: 1 }, { hand: "ATs", min: 1 }, { hand: "KJs", min: 1 }, { hand: "QJs", min: 1 }, { hand: "JTs", min: 1 }, { hand: "98s", min: 1 },
    { hand: "ATo", min: 2 }, { hand: "KTo", min: 2 }, { hand: "QTo", min: 2 }, { hand: "K9s", min: 2 }, { hand: "Q9s", min: 2 }, { hand: "J9s", min: 2 }, { hand: "T9s", min: 2 },
    { hand: "87s", min: 2 }, { hand: "76s", min: 2 }, { hand: "65s", min: 2 }, { hand: "55", min: 2 }, { hand: "22", min: 2 },
    { hand: "A9o", min: 3 }, { hand: "K9o", min: 3 }, { hand: "Q9o", min: 3 }, { hand: "J9o", min: 3 }, { hand: "54s", min: 3 },
    { hand: "72o", min: 99 },
  ];
  function genGGRFI(diff) {
    const stake = pick(GG_STAKES);
    const tpl = pick(RFI_TEMPLATES);
    const posIdx = randInt(0, 4);
    const pos = POS5[posIdx];
    const raise = posIdx >= tpl.min;
    const q = choiceQ({
      topic: "ggrush", topicLabel: "GG Rush NL5/10", title: "GG Rush RFI", diff,
      scenario: `${stake.label} Rush & Cash, 100bb. Action folds to you ${pos === "SB" ? "in the small blind (BB still to act)" : "in " + pos}. You hold ${tpl.hand}. Open-fold decision (open to 2.5bb).`,
      options: [{ id: "raise", label: "Raise (open)" }, { id: "fold", label: "Fold" }],
      correctId: raise ? "raise" : "fold", cards: { hero: heroCardsForKey(tpl.hand), board: [] },
      explanation: [tpl.min === 99 ? `${tpl.hand} is never an RFI at NL5/NL10.` :
        raise ? `Per the addendum RFI table, ${tpl.hand} opens from ${POS5[tpl.min]} onward - you are ${pos}, so raise.` :
        `Per the addendum RFI table, ${tpl.hand} only opens from ${POS5[tpl.min]} onward - from ${pos} it is a fold at these stakes.`],
      formula: "RFI ranges pp.14-15 (6-max, 100bb, anonymous Rush pool)",
    });
    q.table = mkTable(pos, "BB", "Hero · " + pos, "Villain · BB");
    return q;
  }

  const TB_SPOTS = [
    { hand: "AA", hero: "BB", vil: "BTN", ok: "3bet", why: "Premium vs a wide BTN open: 3-bet to ~11bb OOP. Fold to a 4-bet jam only if the pool 4-bets wider than expected." },
    { hand: "AKo", hero: "BB", vil: "UTG", ok: "3bet", why: "AK is a 3-bet vs every position in the addendum table, even a tight UTG range." },
    { hand: "AQs", hero: "BB", vil: "HJ", ok: "3bet", why: "AQ+ 3-bets vs HJ. Call only if you expect frequent 4-bets (rare at NL5/NL10)." },
    { hand: "TT", hero: "BTN", vil: "CO", ok: "3bet", why: "TT+ 3-bets vs CO, and you are in position - prefer 3-betting to playing a caller-sized pot OOP-style." },
    { hand: "JJ", hero: "BB", vil: "UTG", ok: "call", why: "JJ vs UTG out of position: call and play flop, do not bloat a pot vs the tightest range. Fold to a big 3-bet/4-bet." },
    { hand: "66", hero: "BB", vil: "BTN", ok: "call", why: "66 vs BTN from the BB: call for set value at 100bb (99+ is a 3-bet in the matrix), fold to a 4-bet." },
    { hand: "22", hero: "BB", vil: "CO", ok: "call", why: "Small pair from BB vs CO: set-mining call is fine at 100bb; fold to any 3-bet." },
    { hand: "87s", hero: "BTN", vil: "CO", ok: "call", why: "Suited connector in position vs CO: call per the BTN-vs-CO matrix row and play postflop in position; fold to a 3-bet." },
    { hand: "A5s", hero: "BB", vil: "BTN", ok: "3bet", why: "Wheel-ace blocker bluff: 3-bet selectively vs BTN steals (expert line). Remember GG rakes 3-bet pots even preflop." },
    { hand: "87s", hero: "CO", vil: "UTG", ok: "fold", why: "Suited connector vs tight UTG: no implied-odds justification at micros - fold." },
    { hand: "KQo", hero: "BB", vil: "HJ", ok: "fold", why: "KQo out of position vs HJ is dominated too often at NL5/NL10 - fold beats a speculative call." },
    { hand: "AKs", hero: "SB", vil: "BTN", ok: "3bet", why: "Premium in SB vs a BTN steal: 3-bet to ~11bb and get it in vs 4-bets from the pool." },
  ];
  function genGG3Bet(diff) {
    const stake = pick(GG_STAKES);
    const sp = pick(TB_SPOTS);
    const q = choiceQ({
      topic: "ggrush", topicLabel: "GG Rush NL5/10", title: "GG Rush: facing an RFI", diff,
      scenario: `${stake.label} Rush & Cash, 100bb. Villain (${sp.vil}) opens to 2.5bb. You are ${sp.hero} holding ${sp.hand}.`,
      options: [{ id: "3bet", label: "3-bet" }, { id: "call", label: "Call" }, { id: "fold", label: "Fold" }],
      correctId: sp.ok, cards: { hero: heroCardsForKey(sp.hand), board: [] },
      explanation: [sp.why],
      formula: "3-bet/call/fold ranges p.15 - GG also rakes 3-bet pots that end preflop",
    });
    q.table = mkTable(sp.hero, sp.vil, "Hero · " + sp.hero, "Villain · " + sp.vil);
    return q;
  }

  function genGGRush(diff) {
    const r = Math.random();
    if (r < 0.55) return genGGPostflop(diff);
    if (r < 0.78) return genGGRFI(diff);
    return genGG3Bet(diff);
  }


  // ---------- PREFLOP BY POSITION (mirrors PDF playbook pp.14-17) ----------
  const RV = { "2": 2, "3": 3, "4": 4, "5": 5, "6": 6, "7": 7, "8": 8, "9": 9, "T": 10, "J": 11, "Q": 12, "K": 13, "A": 14 };
  const RC = { 2: "2", 3: "3", 4: "4", 5: "5", 6: "6", 7: "7", 8: "8", 9: "9", 10: "T", 11: "J", 12: "Q", 13: "K", 14: "A" };
  const handKeyOf = (hi, lo, suited) => hi === lo ? RC[hi] + RC[lo] : RC[hi] + RC[lo] + (suited ? "s" : "o");
  function expandToken(tok) {
    const out = new Set();
    const addPair = (v) => out.add(RC[v] + RC[v]);
    const addHand = (hi, lo, s) => { if (lo < hi) out.add(handKeyOf(hi, lo, s)); };
    if (tok.includes("-")) {
      const [a, b] = tok.split("-");
      if (a.length === 2 && a[0] === a[1] && b.length === 2 && b[0] === b[1]) {
        for (let v = Math.min(RV[a[0]], RV[b[0]]); v <= Math.max(RV[a[0]], RV[b[0]]); v++) addPair(v);
        return out;
      }
      // suited/offsuit ace range, e.g. A2s-A9s, A2s-AKs, A2o-A7o
      const hi = RV[a[0]], s = a[2] === "s";
      for (let lo = Math.min(RV[a[1]], RV[b[1]]); lo <= Math.max(RV[a[1]], RV[b[1]]); lo++) addHand(hi, lo, s);
      return out;
    }
    if (tok.endsWith("+")) {
      const base = tok.slice(0, -1);
      if (base.length === 2 && base[0] === base[1]) { for (let v = RV[base[0]]; v <= 14; v++) addPair(v); return out; }
      if (base.length === 2) { const hi = RV[base[0]]; for (let lo = RV[base[1]]; lo < hi; lo++) { addHand(hi, lo, true); addHand(hi, lo, false); } return out; }
      const hi = RV[base[0]], s = base[2] === "s";
      for (let lo = RV[base[1]]; lo < hi; lo++) addHand(hi, lo, s);
      return out;
    }
    if (tok.length === 2 && tok[0] === tok[1]) { addPair(RV[tok[0]]); return out; }
    if (tok.length === 2) { addHand(RV[tok[0]], RV[tok[1]], true); addHand(RV[tok[0]], RV[tok[1]], false); return out; }
    addHand(RV[tok[0]], RV[tok[1]], tok[2] === "s");
    return out;
  }
  function expandRows(rows) {
    const sets = {};
    for (const [k, v] of Object.entries(rows)) {
      sets[k] = {
        top: new Set(v.top.flatMap((x) => [...expandToken(x)])),
        call: new Set(v.call.flatMap((x) => [...expandToken(x)])),
        topTokens: v.top, callTokens: v.call,
      };
    }
    return sets;
  }
  const RFI_SETS = expandRows({
    UTG: { top: ["99+", "AK", "AQ", "AJs", "A2s-AKs", "KQs"], call: [] },
    HJ: { top: ["77+", "ATs+", "A2s-AKs", "AK", "AQ", "KQs", "KJs", "QJs", "JTs", "98s"], call: [] },
    CO: { top: ["22+", "A2s-AKs", "ATo+", "K9s+", "KTo+", "Q9s+", "QTo", "J9s+", "T9s", "98s", "87s", "76s", "65s"], call: [] },
    BTN: { top: ["22+", "A2s-AKs", "A8o+", "K7s+", "K9o+", "Q9s+", "Q9o", "J8s+", "J9o", "T8s+", "T9o", "98s", "87s", "76s", "65s", "54s"], call: [] },
    SB: { top: ["22+", "A2s-AKs", "A8o+", "K9s+", "KJo+", "Q9s+", "QTo+", "J9s+", "T9s", "98s", "87s", "76s", "65s"], call: [] },
  });
  const VS_RFI_SETS = expandRows({
    "HJ>UTG": { top: ["QQ+", "AK"], call: ["JJ", "TT", "99", "AQs", "AQo", "KQs"] },
    "CO>UTG": { top: ["QQ+", "AK", "AQs"], call: ["JJ", "TT", "99", "88", "AQo", "AJs", "KQs"] },
    "CO>HJ": { top: ["TT+", "AQ+", "AK"], call: ["99-22", "A2s-A9s", "AJs", "ATs", "KQs", "KJs", "QJs", "JTs", "98s"] },
    "BTN>UTG": { top: ["TT+", "AQ+", "AK"], call: ["99-22", "AJs", "ATs", "A9s", "A8s", "KQs", "KJs", "QJs", "JTs", "T9s", "98s", "87s", "76s"] },
    "BTN>HJ": { top: ["99+", "AQs+", "AK", "AQo", "ATs"], call: ["88-22", "A2s-A9s", "KJs", "KTs", "QJs", "QTs", "JTs", "J9s", "T9s", "98s", "87s", "76s", "65s"] },
    "BTN>CO": { top: ["88+", "A8s+", "ATo+", "K9s+", "KTo+", "Q9s+", "J9s+", "T9s", "98s"], call: ["77-22", "A2s-A7s", "K7s", "K8s", "Q8s", "J7s", "J8s", "T8s", "87s", "76s", "65s", "54s"] },
    "SB>UTG": { top: ["QQ+", "AK"], call: ["JJ", "TT", "AQs"] },
    "SB>HJ": { top: ["QQ+", "AK", "AQs"], call: ["JJ", "TT", "99"] },
    "SB>CO": { top: ["TT+", "AQ+", "AK"], call: ["99-77", "AJs"] },
    "SB>BTN": { top: ["88+", "AQs+", "AK", "AQo", "ATs", "KQs", "A2s-A5s"], call: ["77-22", "A6s-A9s", "KJs", "QJs", "JTs", "98s"] },
    "BB>UTG": { top: ["QQ+", "AK"], call: ["JJ", "TT", "99", "AQs"] },
    "BB>HJ": { top: ["TT+", "AQ+", "AK"], call: ["99-77", "AJs", "KQs"] },
    "BB>CO": { top: ["99+", "ATs+", "AQo+", "AK", "KQs", "A2s-A5s"], call: ["88-22", "A6s-A9s", "KJs", "KTs", "QJs", "QTs", "JTs", "J9s", "T9s", "98s", "87s", "76s"] },
    "BB>BTN": { top: ["77+", "A8s+", "ATo+", "K9s+", "KTo+", "Q9s+", "J9s+", "T9s", "98s", "A2s-A5s"], call: ["66-22", "A6s-A7s", "K7s", "K8s", "Q7s", "Q8s", "J7s", "J8s", "T8s", "87s", "76s", "65s", "54s"] },
    "BB>SB": { top: ["22+", "A2s-AKs", "A8o+", "K9s+", "KTo+", "Q9s+", "J9s+", "T9s", "98s", "87s"], call: ["A2o-A7o", "K7o", "K8o", "Q7o", "Q8o", "J7o", "J8o", "T7o", "T8o", "97s", "86s", "75s", "64s", "63s", "53s"] },
  });
  const FACING3_SETS = expandRows({
    UTG: { top: ["QQ+", "AK"], call: ["JJ", "TT", "AQs"] },
    HJ: { top: ["QQ+", "AK", "AQs"], call: ["JJ", "TT", "99", "AQo"] },
    CO: { top: ["TT+", "AQ+", "AK"], call: ["99-77", "A2s-A5s", "KQs", "KJs"] },
    BTN: { top: ["99+", "AQ+", "AK", "A2s-A5s"], call: ["88-77", "AJs", "KQs", "KJs", "ATo"] },
    SB: { top: ["QQ+", "AK"], call: ["JJ", "TT", "AQs"] },
  });
  const HAND_POOLS = [
    { w: 12, hands: ["AA", "KK", "QQ", "AKs", "AKo"] },
    { w: 18, hands: ["JJ", "TT", "99", "AQs", "AQo", "AJs", "ATs", "KQs"] },
    { w: 18, hands: ["KJs", "QJs", "JTs", "T9s", "98s", "87s", "76s", "65s", "A9s", "A8s", "A5s", "A2s"] },
    { w: 12, hands: ["88", "77", "66", "55", "44", "33", "22"] },
    { w: 15, hands: ["AJo", "ATo", "KQo", "KJo", "KTo", "QJo", "QTo", "JTo", "A9o", "K9o", "Q9o", "J9o", "A8o"] },
    { w: 10, hands: ["K8s", "Q8s", "J8s", "T8s", "97s", "86s", "75s", "64s", "54s", "A6s", "A7s"] },
    { w: 15, hands: ["72o", "82o", "92o", "K2o", "Q3o", "J4o", "T5o", "93o", "84o", "75o"] },
  ];
  function randomHandKey() {
    let r = Math.random() * 100, acc = 0;
    for (const pool of HAND_POOLS) { acc += pool.w; if (r <= acc) return pick(pool.hands); }
    return pick(HAND_POOLS[0].hands);
  }
  function preflopDecision(mode, hero, vil, key) {
    if (mode === "rfi") return RFI_SETS[hero] && RFI_SETS[hero].top.has(key) ? "raise" : "fold";
    if (mode === "vs") { const row = VS_RFI_SETS[hero + ">" + vil]; if (!row) return "fold"; return row.top.has(key) ? "3bet" : row.call.has(key) ? "call" : "fold"; }
    const row = FACING3_SETS[hero]; if (!row) return "fold";
    return row.top.has(key) ? "4bet" : row.call.has(key) ? "call" : "fold";
  }
  function genPreflop(diff, heroPositions) {
    const ORDER = SEATS.slice();
    const requested = (heroPositions || []).filter((x) => SEATS.includes(x));
    const avail = (cands) => { const f = requested.filter((x) => cands.includes(x)); return f.length ? f : cands; };
    const modes = [];
    modes.push(...Array(3).fill("rfi"), ...Array(5).fill("vs"), ...Array(3).fill("f3"));
    const modeCands = { rfi: ["UTG", "HJ", "CO", "BTN", "SB"], vs: ["HJ", "CO", "BTN", "SB", "BB"], f3: ["UTG", "HJ", "CO", "BTN", "SB"] };
    const liveModes = modes.filter((m) => !requested.length || requested.some((x) => modeCands[m].includes(x)));
    const mode = pick(liveModes.length ? liveModes : modes);
    const key = randomHandKey();
    if (mode === "rfi") {
      const hero = pick(avail(modeCands.rfi));
      const ok = preflopDecision("rfi", hero, "BB", key) === "raise";
      const q = choiceQ({
        topic: "preflop", topicLabel: "Preflop by position", title: `RFI from ${hero}`, diff,
        scenario: `100bb stacks. Action folds to you in ${hero}${hero === "SB" ? " (BB still to act)" : ""}. You hold ${key}. Unlisted = fold (PDF p.14).`,
        options: [{ id: "raise", label: "Raise to 2.5bb" }, { id: "fold", label: "Fold" }],
        correctId: ok ? "raise" : "fold", cards: { hero: heroCardsForKey(key), board: [] },
        explanation: [`${hero} RFI list: ${RFI_SETS[hero].topTokens.join(", ")}.`, `${key} is ${ok ? "in" : "not in"} that list, so ${ok ? "raise (open)" : "fold"}.`],
        formula: "RFI by seat (PDF p.14) - unlisted = fold",
      });
      q.table = mkTable(hero, "BB", "Hero · " + hero, "Villain · BB", hero + " to act");
      return q;
    }
    if (mode === "vs") {
      const hero = pick(avail(modeCands.vs));
      const vil = pick(ORDER.slice(0, ORDER.indexOf(hero)));
      const dec = preflopDecision("vs", hero, vil, key);
      const row = VS_RFI_SETS[hero + ">" + vil];
      const q = choiceQ({
        topic: "preflop", topicLabel: "Preflop by position", title: `${hero} vs ${vil} open`, diff,
        scenario: `100bb stacks. Villain (${vil}) opens to 2.5bb, action folds to you in ${hero} holding ${key}. (3-bet size here: 9bb - you are in position on the raiser.)`,
        options: [{ id: "3bet", label: "3-bet to 9bb" }, { id: "call", label: "Call 2.5bb" }, { id: "fold", label: "Fold" }],
        correctId: dec, cards: { hero: heroCardsForKey(key), board: [] },
        explanation: [`${hero} vs ${vil} row - 3-bet: ${row.topTokens.join(", ")}. Call: ${row.callTokens.join(", ")}.`,
          `${key} is in the ${dec === "3bet" ? "3-bet" : dec === "call" ? "Call" : "neither (fold)"} column.`],
        formula: "Vs-RFI matrix (PDF pp.15-16) - unlisted = fold",
      });
      q.table = mkTable(hero, vil, "Hero · " + hero, "Villain · " + vil, vil + " opened 2.5bb");
      return q;
    }
    const hero = pick(avail(modeCands.f3));
    const later = ORDER.slice(ORDER.indexOf(hero) + 1);
    const vil = pick(later.length ? later : ["BB"]);
    const dec = preflopDecision("f3", hero, vil, key);
    const row = FACING3_SETS[hero];
    const q = choiceQ({
      topic: "preflop", topicLabel: "Preflop by position", title: `Opened ${hero}, facing a 3-bet`, diff,
      scenario: `100bb stacks. You opened to 2.5bb from ${hero} holding ${key}. ${vil} 3-bets to 11bb (OOP) / 9bb (IP), action back to you.`,
      options: [{ id: "4bet", label: "4-bet to 22-25bb" }, { id: "call", label: "Call" }, { id: "fold", label: "Fold" }],
      correctId: dec, cards: { hero: heroCardsForKey(key), board: [] },
      explanation: [`Facing-3-bet row for ${hero} opens - 4-bet: ${row.topTokens.join(", ")}. Call: ${row.callTokens.join(", ")}.`,
        `${key} is in the ${dec === "4bet" ? "4-bet" : dec === "call" ? "Call" : "neither (fold)"} column - everything else from your open folds.`],
      formula: "Facing a 3-bet table (PDF p.16) - unlisted = fold",
    });
    q.table = mkTable(hero, vil, "Hero · opened " + hero, "Villain · 3-bet " + vil, hero + " opened · " + vil + " 3-bet");
    return q;
  }

  // ---------- dispatcher ----------
  const TOPIC_GENERATORS = {
    betting: [genPureBluff, genSemiBluff, genValueSizing],
    facing: [genPotOddsCall, genMDFDefence, genRiverCatcher, genFacingOverbet, genDrawImplied],
    breakeven: [genBreakeven, genEVCalc],
    board: [genBoard],
    autoprofit: [genAutoProfit],
    mda: [genMDA],
    ggrush: [genGGRush],
    preflop: [(d) => genPreflop(d, [])],
  };
  const TOPIC_LABELS = { betting: "Betting", facing: "Facing a bet", breakeven: "Quick formulas", board: "Board anatomy", autoprofit: "Auto-profit spots", mda: "MDA micros <25NL", ggrush: "GG Rush NL5/10", preflop: "Preflop by position" };

  function createQuestion(settings) {
    const topics = (settings.topics || []).filter((t) => TOPIC_GENERATORS[t]);
    const diff = clamp(settings.difficulty || 0, 0, 2);
    const topic = topics.length ? pick(topics) : pick(Object.keys(TOPIC_GENERATORS));
    const gen = pick(TOPIC_GENERATORS[topic]);
    const q = topic === "preflop" ? genPreflop(diff, settings.heroPositions) : gen(diff);
    q.topicLabel = TOPIC_LABELS[q.topic] || q.topicLabel;
    if (!q.table) {
      const fb = { betting: ["BTN", "BB"], facing: ["BB", "BTN"], breakeven: ["CO", "BB"], board: ["BTN", "BB"], autoprofit: ["BTN", "BB"], mda: ["BTN", "BB"], ggrush: ["BTN", "BB"], preflop: ["BTN", "BB"] }[q.topic] || ["BTN", "BB"];
      q.table = mkTable(fb[0], fb[1], "Hero", "Villain");
    }
    return q;
  }

  function checkNumeric(q, value) {
    return Math.abs(value - q.answer) <= q.tolerance;
  }

  const api = { createQuestion, TOPIC_GENERATORS, LEVELS, SEATS, SEAT_POS, preflopDecision, RFI_SETS, VS_RFI_SETS, FACING3_SETS, heroCardsForKey };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  global.PokerTrainer = api;

  // ---------- UI (browser only) ----------
  if (typeof document === "undefined") return;
  document.addEventListener("DOMContentLoaded", () => {
    const $ = (id) => document.getElementById(id);
    const settingsView = $("settingsView"), quizView = $("quizView");
    const els = {
      topicChecks: () => Array.from(document.querySelectorAll("input[name=topic]:checked")).map((c) => c.value),
      diff: () => Number(document.querySelector("input[name=diff]:checked")?.value || 0),
      length: () => document.querySelector("input[name=length]:checked")?.value || "endless",
      heroPositions: () => Array.from(document.querySelectorAll("input[name=heropos]:checked")).map((c) => c.value),
    };
    let session = null; // {total, answered, correct, streak, best, q}
    const statsKey = "pokerTrainerStatsV1";
    let stats = {};
    try { stats = JSON.parse(localStorage.getItem(statsKey) || "{}"); } catch (e) { stats = {}; }
    function saveStats() { try { localStorage.setItem(statsKey, JSON.stringify(stats)); } catch (e) {} renderStats(); }
    function renderStats() {
      const box = $("statsBox"); if (!box) return;
      const rows = Object.entries(TOPIC_LABELS).map(([k, label]) => {
        const s = stats[k] || { asked: 0, correct: 0 };
        const pct = s.asked ? Math.round(100 * s.correct / s.asked) : 0;
        return `<div class="statRow"><span>${label}</span><span class="barWrap"><span class="bar" style="width:${pct}%"></span></span><b>${s.correct}/${s.asked}</b></div>`;
      }).join("");
      const tot = Object.values(stats).reduce((a, s) => ({ asked: a.asked + (s.asked || 0), correct: a.correct + (s.correct || 0) }), { asked: 0, correct: 0 });
      box.innerHTML = `<h3>Your training stats <small>(saved locally)</small></h3><p>${tot.correct}/${tot.asked} correct overall</p>${rows}`;
    }

    function nextQuestion() {
      const settings = { topics: els.topicChecks(), difficulty: els.diff(), heroPositions: els.heroPositions() };
      session.q = createQuestion(settings);
      session.answeredFlag = false;
      renderQuestion();
    }
    const SUIT_GLYPH = { s: "♠", h: "♥", d: "♦", c: "♣" };
    const SUIT_NAME = { s: "spades", h: "hearts", d: "diamonds", c: "clubs" };
    const RANK_NAME = { "2": "Two", "3": "Three", "4": "Four", "5": "Five", "6": "Six", "7": "Seven", "8": "Eight", "9": "Nine", T: "Ten", J: "Jack", Q: "Queen", K: "King", A: "Ace" };
    function makeCardEl(card) {
      const el = document.createElement("div");
      el.className = "playCard " + ((card.s === "h" || card.s === "d") ? "red" : "black");
      el.setAttribute("role", "img");
      el.setAttribute("aria-label", `${RANK_NAME[card.r] || card.r} of ${SUIT_NAME[card.s] || card.s}`);
      const rankText = card.r === "T" ? "10" : card.r;
      ["tl", "br"].forEach((corner) => {
        const c = document.createElement("span"); c.className = "pcCorner " + corner; c.setAttribute("aria-hidden", "true");
        const b = document.createElement("b"); b.textContent = rankText; c.appendChild(b);
        const i = document.createElement("i"); i.textContent = SUIT_GLYPH[card.s]; c.appendChild(i);
        el.appendChild(c);
      });
      const pip = document.createElement("span"); pip.className = "pcSuit"; pip.setAttribute("aria-hidden", "true"); pip.textContent = SUIT_GLYPH[card.s];
      el.appendChild(pip);
      return el;
    }
    function makeCardBackEl() {
      const el = document.createElement("div");
      el.className = "playCard back";
      el.setAttribute("role", "img"); el.setAttribute("aria-label", "Face-down card");
      return el;
    }
    function boardLabel(n) { return n >= 5 ? "River" : n === 4 ? "Turn" : n === 3 ? "Flop" : "Board"; }
    function renderCardRow(q) {
      const wrap = $("cardRow"); if (!wrap) return;
      wrap.innerHTML = "";
      const cards = q.cards || {};
      const hero = cards.hero || [], board = cards.board || [];
      if (!hero.length && !board.length) { wrap.classList.add("hidden"); return; }
      wrap.classList.remove("hidden");
      const addGroup = (label, list) => {
        if (!list.length) return;
        const g = document.createElement("div"); g.className = "cardGroup";
        const lab = document.createElement("div"); lab.className = "cardGroupLabel"; lab.textContent = label; g.appendChild(lab);
        const row = document.createElement("div"); row.className = "cardGroupRow";
        list.forEach((c) => row.appendChild(makeCardEl(c)));
        g.appendChild(row); wrap.appendChild(g);
      };
      addGroup("Your hand", hero);
      addGroup(boardLabel(board.length), board);
    }
    function renderTable(q) {
      const wrap = $("pokerTable"); if (!wrap) return;
      wrap.innerHTML = "";
      if (!q.table) { wrap.classList.add("hidden"); return; }
      wrap.classList.remove("hidden");
      const cards = q.cards || {};
      const heroCards = cards.hero || [], boardCards = cards.board || [], villainCards = cards.villain || [];
      const felt = document.createElement("div"); felt.className = "felt";
      if (boardCards.length) {
        const bc = document.createElement("div"); bc.className = "boardCards";
        boardCards.forEach((c) => bc.appendChild(makeCardEl(c)));
        felt.appendChild(bc);
      }
      const center = document.createElement("div"); center.className = "tableCenter"; center.textContent = q.table.center || (q.table.hero + " vs " + q.table.villain);
      felt.appendChild(center);
      SEATS.forEach((pos) => {
        const seat = document.createElement("div");
        const isHero = pos === q.table.hero, isVillain = pos === q.table.villain;
        seat.className = "seat" + (isHero ? " hero" : isVillain ? " villain" : " dim");
        seat.style.left = SEAT_POS[pos][0] + "%"; seat.style.top = SEAT_POS[pos][1] + "%";
        const b = document.createElement("b"); b.textContent = pos; seat.appendChild(b);
        if (isHero || isVillain) { const s = document.createElement("small"); s.textContent = isHero ? q.table.heroLabel : q.table.villainLabel; seat.appendChild(s); }
        felt.appendChild(seat);
      });
      const addHoleCards = (pos, list, faceDown) => {
        if (!list.length && !faceDown) return;
        const [sx, sy] = SEAT_POS[pos];
        const g = document.createElement("div"); g.className = "tableHole";
        g.style.left = (sx + (50 - sx) * 0.3) + "%"; g.style.top = (sy + (50 - sy) * 0.3) + "%";
        (faceDown ? [makeCardBackEl(), makeCardBackEl()] : list.map(makeCardEl)).forEach((el) => g.appendChild(el));
        felt.appendChild(g);
      };
      addHoleCards(q.table.hero, heroCards, false);
      if (villainCards.length) addHoleCards(q.table.villain, villainCards, false);
      else if (heroCards.length) addHoleCards(q.table.villain, [], true); // villain's cards stay face-down
      wrap.appendChild(felt);
    }
    function renderQuestion() {
      const q = session.q;
      $("qTopic").textContent = `${q.topicLabel} · ${q.level}`;
      $("qTitle").textContent = q.title;
      $("qScenario").textContent = q.scenario;
      renderCardRow(q);
      renderTable(q);
      $("feedback").classList.add("hidden");
      $("nextBtn").classList.add("hidden");
      $("nextBtn").textContent = isEnd() ? "Finish session" : "Next question";
      const prog = $("progressText");
      prog.textContent = session.total ? `Question ${Math.min(session.answered + 1, session.total)} of ${session.total} · Score ${session.correct}/${session.answered} · Streak ${session.streak}` : `Endless · Score ${session.correct}/${session.answered} · Streak ${session.streak}`;
      $("progressBar").style.width = session.total ? `${Math.round(100 * session.answered / session.total)}%` : "0%";
      const ans = $("answerArea"); ans.innerHTML = "";
      if (q.type === "choice") {
        q.options.forEach((o, i) => {
          const b = document.createElement("button");
          b.className = "optBtn"; b.dataset.id = o.id;
          b.innerHTML = `<span class="key">${i + 1}</span><span></span>`;
          b.querySelector("span:last-child").textContent = o.label;
          b.addEventListener("click", () => answerChoice(o.id));
          ans.appendChild(b);
        });
      } else {
        const wrap = document.createElement("div"); wrap.className = "numWrap";
        wrap.innerHTML = `<label for="numInput">${""}</label>`;
        const input = document.createElement("input");
        input.id = "numInput"; input.type = "number"; input.step = "any"; input.inputMode = "decimal";
        input.placeholder = q.unit === "%" ? "e.g. 25 (%)" : q.unit === "pp" ? "e.g. -5 (pp)" : "e.g. -12 ($)";
        const btn = document.createElement("button"); btn.className = "primaryBtn"; btn.textContent = "Check answer";
        btn.addEventListener("click", answerNumeric);
        input.addEventListener("keydown", (e) => { if (e.key === "Enter") answerNumeric(); });
        wrap.querySelector("label").textContent = q.prompt;
        wrap.appendChild(input); wrap.appendChild(btn);
        ans.appendChild(wrap);
        setTimeout(() => input.focus(), 50);
      }
    }
    function isEnd() { return session.total && session.answered >= session.total; }
    function record(ok) {
      const k = session.q.topic;
      stats[k] = stats[k] || { asked: 0, correct: 0 };
      stats[k].asked++; if (ok) stats[k].correct++;
      session.answered++; if (ok) { session.correct++; session.streak++; session.best = Math.max(session.best || 0, session.streak); } else session.streak = 0;
      saveStats();
    }
    function showFeedback(ok, detail) {
      const q = session.q;
      const fb = $("feedback"); fb.classList.remove("hidden");
      fb.className = ok ? "feedback ok" : "feedback bad";
      fb.innerHTML = `<h3>${ok ? "Correct ✓" : "Not quite ✗"}</h3><p>${detail || ""}</p><ul>${q.explanation.map((s) => `<li></li>`).join("")}</ul><p class="formulaLine"></p>`;
      fb.querySelectorAll("li").forEach((li, i) => { li.textContent = q.explanation[i]; });
      fb.querySelector(".formulaLine").textContent = "Formula: " + q.formula;
      $("nextBtn").classList.remove("hidden");
      $("nextBtn").textContent = isEnd() ? "Finish session" : "Next question →";
      $("progressText").textContent = `Score ${session.correct}/${session.answered} · Streak ${session.streak} · Best ${session.best || session.streak}`;
      $("progressBar").style.width = session.total ? `${Math.round(100 * session.answered / session.total)}%` : "0%";
    }
    function answerChoice(id) {
      if (session.answeredFlag) return; session.answeredFlag = true;
      const q = session.q; const ok = id === q.correctId;
      document.querySelectorAll(".optBtn").forEach((b) => {
        b.disabled = true;
        if (b.dataset.id === q.correctId) b.classList.add("correct");
        else if (b.dataset.id === id) b.classList.add("wrong");
      });
      record(ok);
      showFeedback(ok, ok ? "" : "Correct answer: " + (q.options.find((o) => o.correct) || {}).label);
    }
    function answerNumeric() {
      if (session.answeredFlag) return;
      const v = parseFloat($("numInput").value);
      if (Number.isNaN(v)) { $("numInput").focus(); return; }
      session.answeredFlag = true;
      const q = session.q; const ok = checkNumeric(q, v);
      record(ok);
      const fmt = (n) => (q.decimals ? n.toFixed(q.decimals) : Math.round(n)) + (q.unit === "$" ? "" : q.unit);
      showFeedback(ok, ok ? `Your answer ${fmt(v)} vs correct ${fmt(q.answer)} (tolerance ±${q.tolerance.toFixed(1)}${q.unit === "$" ? "$" : q.unit}).` : `You answered ${fmt(v)}; correct answer is ${fmt(q.answer)} (tolerance ±${q.tolerance.toFixed(1)}${q.unit === "$" ? "$" : q.unit}).`);
    }
    function finish() {
      quizView.classList.add("hidden"); settingsView.classList.remove("hidden");
      const done = $("sessionSummary");
      if (done && session) done.textContent = `Last session: ${session.correct}/${session.answered} correct · best streak ${session.best || 0}. Pick topics and train again — every question is newly generated.`;
    }

    $("startBtn").addEventListener("click", () => {
      if (!els.topicChecks().length) { alert("Choose at least one topic to practice."); return; }
      const len = els.length();
      session = { total: len === "endless" ? 0 : Number(len), answered: 0, correct: 0, streak: 0, best: 0, q: null, answeredFlag: false };
      settingsView.classList.add("hidden"); quizView.classList.remove("hidden");
      nextQuestion();
    });
    $("nextBtn").addEventListener("click", () => { if (isEnd()) finish(); else nextQuestion(); });
    $("quitBtn").addEventListener("click", finish);
    document.addEventListener("keydown", (e) => {
      if (quizView.classList.contains("hidden") || !session || !session.q || session.q.type !== "choice" || session.answeredFlag) return;
      const n = Number(e.key);
      if (n >= 1 && n <= session.q.options.length) answerChoice(session.q.options[n - 1].id);
    });
    // presets
    document.querySelectorAll("[data-preset]").forEach((b) => b.addEventListener("click", () => {
      const v = b.dataset.preset;
      document.querySelectorAll("input[name=topic]").forEach((c) => { c.checked = v === "all" ? true : c.value === v; });
    }));
    renderStats();
  });
})(typeof window !== "undefined" ? window : globalThis);
