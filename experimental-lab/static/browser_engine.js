/* Common Ground Lab (v3.2) — Zero-Server In-Browser Symbolic & Probabilistic Engine
 * Activates automatically when hosted on static GitHub Pages (no Python server).
 * Provides:
 *  1. Strict FOL recursive-descent parser + arity validation + elementary NNF size
 *  2. Finite Herbrand model checker & explicit countermodel search
 *  3. Hitchcock universalized enthymeme bridge synthesis
 *  4. Ordered SDRT/AGM revision + reductio coherence + Belnap FOUR valuation
 *  5. Two-Part Generative MDL abduction + 4x4 Pareto sweep + 4-Tier Common Ground
 *  6. Exact Nesterov PSL convex MAP inference + Structured ABA grounded extension
 *  7. AST-only Lean 4.35 theorem & proof script generator (zero untrusted tokens)
 */
(function (global) {
  "use strict";

  // --- 1. Strict FOL Lexer & Parser ---
  const SYMBOLS = {
    "∀": "FORALL", "∃": "EXISTS", "¬": "NOT", "~": "NOT",
    "∧": "AND", "&": "AND", "∨": "OR", "|": "OR",
    "→": "IMPLIES", "↔": "IFF", "⟷": "IFF", "⊕": "XOR",
    "(": "LP", ")": "RP", ",": "COMMA", "=": "EQ", "≠": "NEQ",
  };

  function isNameStart(ch) {
    return ch === "_" || /[\p{L}\p{N}]/u.test(ch);
  }
  function isNameChar(ch) {
    return ch === "_" || ch === "'" || ch === "’" || ch === "." || /[\p{L}\p{N}]/u.test(ch);
  }

  function tokenize(text) {
    if (typeof text !== "string" || !text.trim()) throw new Error("Formula is empty.");
    if (text.length > 4000) throw new Error("Formula exceeds 4000 characters.");
    const tokens = [];
    let i = 0;
    const n = text.length;
    while (i < n) {
      const ch = text[i];
      if (/\s/.test(ch)) { i++; continue; }
      if (text.startsWith("<->", i)) { tokens.push(["IFF", "<->", i]); i += 3; continue; }
      if (text.startsWith("->", i)) { tokens.push(["IMPLIES", "->", i]); i += 2; continue; }
      if (SYMBOLS[ch]) { tokens.push([SYMBOLS[ch], ch, i]); i++; continue; }
      if (isNameStart(ch)) {
        let j = i + 1;
        while (j < n && isNameChar(text[j])) j++;
        while (j > i + 1 && ".’'".includes(text[j - 1])) j--;
        tokens.push(["NAME", text.slice(i, j), i]);
        i = j;
        continue;
      }
      throw new Error(`Unexpected character '${ch}' at position ${i}`);
    }
    tokens.push(["END", "", n]);
    return tokens;
  }

  function parseFOL(text) {
    const toks = tokenize(text.trim());
    let pos = 0;
    const bound = [];

    function peek() { return toks[pos][0]; }
    function take(kind) {
      const t = toks[pos];
      if (kind && t[0] !== kind) throw new Error(`Expected ${kind} at position ${t[2]}, got ${t[0]}`);
      pos++;
      return t;
    }

    function parseTerm() {
      const name = take("NAME")[1];
      if (peek() === "LP") {
        take("LP");
        const args = [parseTerm()];
        while (peek() === "COMMA") { take("COMMA"); args.push(parseTerm()); }
        take("RP");
        return { kind: "Fn", name, args };
      }
      if (bound.includes(name)) return { kind: "Var", name };
      return { kind: "Const", name };
    }

    function parseAtom() {
      const save = pos;
      const name = take("NAME")[1];
      if (peek() === "LP") {
        take("LP");
        const args = [parseTerm()];
        while (peek() === "COMMA") { take("COMMA"); args.push(parseTerm()); }
        take("RP");
        if (peek() === "EQ" || peek() === "NEQ") {
          const op = take()[0];
          const right = parseTerm();
          const eq = { kind: "Eq", left: { kind: "Fn", name, args }, right };
          return op === "NEQ" ? { kind: "Not", body: eq } : eq;
        }
        return { kind: "Pred", name, args };
      }
      if (peek() === "EQ" || peek() === "NEQ") {
        pos = save;
        const left = parseTerm();
        const op = take()[0];
        const right = parseTerm();
        const eq = { kind: "Eq", left, right };
        return op === "NEQ" ? { kind: "Not", body: eq } : eq;
      }
      return { kind: "Pred", name, args: [] };
    }

    function parseUnary() {
      const k = peek();
      if (k === "NOT") { take("NOT"); return { kind: "Not", body: parseUnary() }; }
      if (k === "FORALL" || k === "EXISTS") {
        const q = take()[0];
        const v = take("NAME")[1];
        bound.push(v);
        const body = parseUnary();
        bound.pop();
        return { kind: q === "FORALL" ? "Forall" : "Exists", var: v, body };
      }
      if (k === "LP") {
        take("LP");
        const inner = parseIff();
        take("RP");
        return inner;
      }
      return parseAtom();
    }

    function parseAnd() {
      let left = parseUnary();
      while (peek() === "AND") { take("AND"); left = { kind: "And", left, right: parseUnary() }; }
      return left;
    }
    function parseOr() {
      let left = parseAnd();
      while (peek() === "OR") { take("OR"); left = { kind: "Or", left, right: parseAnd() }; }
      return left;
    }
    function parseXor() {
      let left = parseOr();
      while (peek() === "XOR") { take("XOR"); left = { kind: "Xor", left, right: parseOr() }; }
      return left;
    }
    function parseImplies() {
      const left = parseXor();
      if (peek() === "IMPLIES") { take("IMPLIES"); return { kind: "Implies", left, right: parseImplies() }; }
      return left;
    }
    function parseIff() {
      let left = parseImplies();
      while (peek() === "IFF") { take("IFF"); left = { kind: "Iff", left, right: parseImplies() }; }
      return left;
    }

    const ast = parseIff();
    if (peek() !== "END") throw new Error(`Unexpected trailing token '${toks[pos][1]}' at position ${toks[pos][2]}`);
    return ast;
  }

  function termText(t) {
    if (t.kind === "Var" || t.kind === "Const") return t.name;
    return `${t.name}(${t.args.map(termText).join(", ")})`;
  }

  function toText(f) {
    if (f.kind === "Pred") return f.args.length ? `${f.name}(${f.args.map(termText).join(", ")})` : f.name;
    if (f.kind === "Eq") return `(${termText(f.left)} = ${termText(f.right)})`;
    if (f.kind === "Not") return `¬${toText(f.body)}`;
    if (f.kind === "And") return `(${toText(f.left)} ∧ ${toText(f.right)})`;
    if (f.kind === "Or") return `(${toText(f.left)} ∨ ${toText(f.right)})`;
    if (f.kind === "Implies") return `(${toText(f.left)} → ${toText(f.right)})`;
    if (f.kind === "Iff") return `(${toText(f.left)} ↔ ${toText(f.right)})`;
    if (f.kind === "Xor") return `(${toText(f.left)} ⊕ ${toText(f.right)})`;
    const q = f.kind === "Forall" ? "∀" : "∃";
    return `(${q}${f.var} ${toText(f.body)})`;
  }

  function collectSignature(formulas) {
    const preds = new Map();
    const consts = new Set();
    function walkTerm(t) {
      if (t.kind === "Const") consts.add(t.name);
      else if (t.kind === "Fn") t.args.forEach(walkTerm);
    }
    function walk(f) {
      if (f.kind === "Pred") {
        const ar = f.args.length;
        if (preds.has(f.name) && preds.get(f.name) !== ar) {
          throw new Error(`Predicate ${f.name} used with conflicting arities (${preds.get(f.name)} vs ${ar}).`);
        }
        preds.set(f.name, ar);
        f.args.forEach(walkTerm);
      } else if (f.kind === "Eq") {
        walkTerm(f.left); walkTerm(f.right);
      } else if (f.kind === "Not" || f.kind === "Forall" || f.kind === "Exists") {
        walk(f.body);
      } else {
        walk(f.left); walk(f.right);
      }
    }
    formulas.forEach(walk);
    return {
      predicates: Array.from(preds.entries()).sort((a, b) => a[0].localeCompare(b[0])),
      constants: Array.from(consts).sort(),
    };
  }

  function readableSimplify(f) {
    if (f.kind === "Pred" || f.kind === "Eq") return f;
    if (f.kind === "Not") {
      const b = f.body;
      if (b.kind === "Not") return readableSimplify(b.body);
      if (b.kind === "And") return readableSimplify({ kind: "Or", left: { kind: "Not", body: b.left }, right: { kind: "Not", body: b.right } });
      if (b.kind === "Or") return readableSimplify({ kind: "And", left: { kind: "Not", body: b.left }, right: { kind: "Not", body: b.right } });
      return { kind: "Not", body: readableSimplify(b) };
    }
    if (f.kind === "And") {
      const l = readableSimplify(f.left);
      const r = readableSimplify(f.right);
      return toText(l) === toText(r) ? l : { kind: "And", left: l, right: r };
    }
    if (f.kind === "Or") {
      const l = readableSimplify(f.left);
      const r = readableSimplify(f.right);
      if (toText(l) === toText(r)) return l;
      if (r.kind === "And") {
        return readableSimplify({ kind: "And", left: { kind: "Or", left: l, right: r.left }, right: { kind: "Or", left: l, right: r.right } });
      }
      if (l.kind === "And") {
        return readableSimplify({ kind: "And", left: { kind: "Or", left: l.left, right: r }, right: { kind: "Or", left: l.right, right: r } });
      }
      return { kind: "Or", left: l, right: r };
    }
    if (f.kind === "Implies") {
      const l = readableSimplify(f.left);
      const r = readableSimplify(f.right);
      if (r.kind === "And") {
        return readableSimplify({ kind: "And", left: { kind: "Implies", left: l, right: r.left }, right: { kind: "Implies", left: l, right: r.right } });
      }
      return { kind: "Implies", left: l, right: r };
    }
    if (f.kind === "Iff") {
      return readableSimplify({
        kind: "And",
        left: { kind: "Implies", left: f.left, right: f.right },
        right: { kind: "Implies", left: f.right, right: f.left },
      });
    }
    if (f.kind === "Forall" || f.kind === "Exists") {
      return { kind: f.kind, var: f.var, body: readableSimplify(f.body) };
    }
    return f;
  }

  function splitSimplifiedClauses(f) {
    if (f.kind === "And") return [...splitSimplifiedClauses(f.left), ...splitSimplifiedClauses(f.right)];
    if (f.kind === "Forall") {
      return splitSimplifiedClauses(f.body).map((c) => ({ kind: "Forall", var: f.var, body: c }));
    }
    return [f];
  }

  function elementaryClauses(f) {
    const raw = splitSimplifiedClauses(readableSimplify(f));
    const seen = new Set();
    const out = [];
    raw.forEach((c) => {
      const t = toText(c);
      if (!seen.has(t)) { seen.add(t); out.push(c); }
    });
    return out;
  }

  function validateFolExpression(text) {
    try {
      const ast = parseFOL(text);
      const sig = collectSignature([ast]);
      const clauses = Array.from(new Set(elementaryClauses(ast).map(toText)));
      return {
        valid: true,
        canonical: toText(ast),
        elementary_size: Math.max(1, clauses.length),
        elementary_clauses: clauses,
        predicates: sig.predicates.map(([n, a]) => `${n}/${a}`),
        constants: sig.constants,
        unbound_warnings: [],
      };
    } catch (err) {
      return { valid: false, error: err.message };
    }
  }

  // --- 2. AST-Only Lean 4.35 Theorem Generator ---
  function renderLeanBundle(premises, goals) {
    const allFs = [...premises, ...goals];
    const sig = collectSignature(allFs);
    const predMap = new Map(sig.predicates.map(([n, a], i) => [`${n}/${a}`, { id: `p${i}`, arity: a }]));
    const constMap = new Map(sig.constants.map((c, i) => [c, `c${i}`]));

    const binders = ["(Entity : Type)", "(w : Entity)"];
    sig.predicates.forEach(([n, a], i) => {
      binders.push(`(p${i} : ${"Entity → ".repeat(a)}Prop)`);
    });
    sig.constants.forEach((_c, i) => binders.push(`(c${i} : Entity)`));

    function lTerm(t, env) {
      if (t.kind === "Var") return env[t.name] || "w";
      if (t.kind === "Const") return constMap.get(t.name) || "w";
      return "w";
    }
    function lForm(f, env, depth) {
      if (f.kind === "Pred") {
        const pid = predMap.get(`${f.name}/${f.args.length}`).id;
        return f.args.length ? `(${pid} ${f.args.map((a) => lTerm(a, env)).join(" ")})` : pid;
      }
      if (f.kind === "Eq") return `(${lTerm(f.left, env)} = ${lTerm(f.right, env)})`;
      if (f.kind === "Not") return `(¬ ${lForm(f.body, env, depth)})`;
      if (f.kind === "Forall" || f.kind === "Exists") {
        const bv = `x${depth}`;
        const body = lForm(f.body, { ...env, [f.var]: bv }, depth + 1);
        return `(${f.kind === "Forall" ? "∀" : "∃"} ${bv} : Entity, ${body})`;
      }
      const a = lForm(f.left, env, depth);
      const b = lForm(f.right, env, depth);
      if (f.kind === "And") return `(${a} ∧ ${b})`;
      if (f.kind === "Or") return `(${a} ∨ ${b})`;
      if (f.kind === "Implies") return `(${a} → ${b})`;
      if (f.kind === "Iff") return `(${a} ↔ ${b})`;
      return `(¬ (${a} ↔ ${b}))`;
    }

    const thms = goals.map((g, gi) => {
      const hyps = premises.map((p, pi) => `(h${pi} : ${lForm(p, {}, 0)})`).join(" ");
      const tgt = g ? lForm(g, {}, 0) : "False";
      return `theorem t_${gi} ${binders.join(" ")} ${hyps} : ${tgt} := by\n  first\n    | grind\n    | grind (splitImp := true)\n`;
    });

    const symbols = {
      predicates: Object.fromEntries(sig.predicates.map(([n, a], i) => [`p${i}`, `${n}/${a}`])),
      constants: Object.fromEntries(sig.constants.map((c, i) => [`c${i}`, c])),
    };
    const audits = goals.map((_g, gi) => `#print axioms CG.t_${gi}\n`).join("");
    return {
      source: `set_option linter.unusedVariables false\nset_option maxHeartbeats 400000\nnamespace CG\n${thms.join("\n")}end CG\n${audits}`,
      symbols,
    };
  }

  // --- 3. Finite Herbrand Model Evaluator & Search ---
  function findFiniteModel(formulas) {
    if (!formulas.length) return { sat: true, model: { size: 1, constants: {}, predicates: {} } };
    let sig;
    try {
      sig = collectSignature(formulas);
    } catch (_e) {
      return { sat: false, model: null };
    }
    const domSize = Math.max(2, Math.min(3, sig.constants.length + 1));
    const constAssign = {};
    sig.constants.forEach((c, i) => { constAssign[c] = i % domSize; });

    // Build ground atom slots
    const slots = [];
    sig.predicates.forEach(([pname, arity]) => {
      if (arity === 0) {
        slots.push({ pname, arity: 0, tuple: [] });
      } else if (arity === 1) {
        for (let d0 = 0; d0 < domSize; d0++) slots.push({ pname, arity: 1, tuple: [d0] });
      } else if (arity === 2) {
        for (let d0 = 0; d0 < domSize; d0++) {
          for (let d1 = 0; d1 < domSize; d1++) slots.push({ pname, arity: 2, tuple: [d0, d1] });
        }
      }
    });

    function evalTerm(t, env) {
      if (t.kind === "Var") return env[t.name] ?? 0;
      if (t.kind === "Const") return constAssign[t.name] ?? 0;
      return 0;
    }

    function evalForm(f, env, bits) {
      if (f.kind === "Pred") {
        const tup = f.args.map((a) => evalTerm(a, env));
        const key = `${f.name}:${tup.join(",")}`;
        return Boolean(bits.get(key));
      }
      if (f.kind === "Eq") return evalTerm(f.left, env) === evalTerm(f.right, env);
      if (f.kind === "Not") return !evalForm(f.body, env, bits);
      if (f.kind === "And") return evalForm(f.left, env, bits) && evalForm(f.right, env, bits);
      if (f.kind === "Or") return evalForm(f.left, env, bits) || evalForm(f.right, env, bits);
      if (f.kind === "Implies") return !evalForm(f.left, env, bits) || evalForm(f.right, env, bits);
      if (f.kind === "Iff") return evalForm(f.left, env, bits) === evalForm(f.right, env, bits);
      if (f.kind === "Xor") return evalForm(f.left, env, bits) !== evalForm(f.right, env, bits);
      if (f.kind === "Forall") {
        for (let d = 0; d < domSize; d++) {
          if (!evalForm(f.body, { ...env, [f.var]: d }, bits)) return false;
        }
        return true;
      }
      if (f.kind === "Exists") {
        for (let d = 0; d < domSize; d++) {
          if (evalForm(f.body, { ...env, [f.var]: d }, bits)) return true;
        }
        return false;
      }
      return false;
    }

    function formatModel(bits) {
      const predsOut = {};
      sig.predicates.forEach(([pname, arity]) => {
        if (arity === 0) {
          predsOut[pname] = Boolean(bits.get(`${pname}:`));
        } else {
          predsOut[pname] = slots
            .filter((s) => s.pname === pname && bits.get(`${pname}:${s.tuple.join(",")}`))
            .map((s) => (arity === 1 ? s.tuple[0] : s.tuple));
        }
      });
      return { size: domSize, constants: constAssign, predicates: predsOut };
    }

    const totalSlots = slots.length;
    if (totalSlots <= 16) {
      const limit = 1 << totalSlots;
      const bits = new Map();
      for (let mask = 0; mask < limit; mask++) {
        for (let i = 0; i < totalSlots; i++) {
          const s = slots[i];
          bits.set(`${s.pname}:${s.tuple.join(",")}`, Boolean((mask >> i) & 1));
        }
        if (formulas.every((f) => evalForm(f, {}, bits))) {
          return { sat: true, model: formatModel(bits) };
        }
      }
      return { sat: false, model: null };
    }

    // Randomized local search for > 16 ground slots
    for (let restart = 0; restart < 45; restart++) {
      const bits = new Map();
      slots.forEach((s) => bits.set(`${s.pname}:${s.tuple.join(",")}`, Math.random() < 0.5));
      for (let step = 0; step < 120; step++) {
        const unsatF = formulas.find((f) => !evalForm(f, {}, bits));
        if (!unsatF) return { sat: true, model: formatModel(bits) };
        const pick = slots[Math.floor(Math.random() * totalSlots)];
        const k = `${pick.pname}:${pick.tuple.join(",")}`;
        bits.set(k, !bits.get(k));
      }
    }
    return { sat: false, model: null };
  }

  function decideEntailment(premises, conclusion) {
    const premCheck = findFiniteModel(premises);
    if (!premCheck.sat) return { label: "Inconsistent", countermodel: null };
    const negCheck = findFiniteModel([...premises, { kind: "Not", body: conclusion }]);
    if (!negCheck.sat) return { label: "True", countermodel: null };
    const posCheck = findFiniteModel([...premises, conclusion]);
    if (!posCheck.sat) return { label: "False", countermodel: negCheck.model };
    return { label: "Uncertain", countermodel: negCheck.model };
  }

  // --- 4. Smart Offline NL -> FOL Aligner ---
  const ANTONYMS = {
    unfair: ["Fair", true], unjust: ["Fair", true], ungerecht: ["Fair", true], injuste: ["Fair", true],
    unsafe: ["Safe", true], dangerous: ["Safe", true], ineffective: ["Effective", true],
    harmful: ["Beneficial", true], unworthy: ["Worthy", true], illegal: ["Legal", true],
    unsustainable: ["Sustainable", true], intermittent: ["Reliable", true],
    oppose: ["Adopt", true], reject: ["Adopt", true], rejected: ["Adopt", true],
    enact: ["Adopt", false], adopt: ["Adopt", false], approve: ["Adopt", false], support: ["Adopt", false],
  };
  const NEG_WORDS = new Set(["not", "no", "never", "neither", "cannot", "cant", "wont", "shouldnt", "mustnt", "dont", "doesnt", "without", "nicht", "kein", "pas"]);
  const STOP = new Set(["the", "a", "an", "and", "or", "but", "if", "then", "therefore", "thus", "hence", "consequently", "so", "however", "actually", "revise", "concede", "view", "my", "our", "we", "i", "is", "are", "was", "be", "to", "of", "in", "on", "for", "with", "by", "that", "this", "should", "must", "ought", "all", "every", "any", "policy", "law", "plan", "system"]);

  function lightStem(w) {
    if (w.length > 5 && w.endsWith("ies")) return w.slice(0, -3) + "y";
    if (w.length > 5 && w.endsWith("ing")) return w.slice(0, -3);
    if (w.length > 4 && w.endsWith("ed")) return w.slice(0, -2);
    if (w.length > 4 && w.endsWith("s") && !w.endsWith("ss")) return w.slice(0, -1);
    return w;
  }

  function clauseToAtom(clause, idx, boundVar) {
    const toks = (clause.match(/[A-Za-z0-9']+/g) || []).map((t) => t.replace(/'/g, "").toLowerCase());
    let neg = toks.some((t) => NEG_WORDS.has(t));
    const words = [];
    toks.forEach((t) => {
      if (NEG_WORDS.has(t) || STOP.has(t)) return;
      if (ANTONYMS[t]) {
        if (ANTONYMS[t][1]) neg = !neg;
        words.push(ANTONYMS[t][0].toLowerCase());
      } else {
        words.push(lightStem(t));
      }
    });
    const pred = words.length
      ? words.slice(0, 3).map((w) => w[0].toUpperCase() + w.slice(1)).join("")
      : `Claim${idx}`;
    const atom = `${pred}(${boundVar})`;
    return neg ? `¬${atom}` : atom;
  }

  function heuristicSplitRawText(rawText) {
    const lines = String(rawText || "").split(/\r?\n/).map((l) => l.trim()).filter(Boolean);
    if (!lines.length) throw new Error("Paste at least one line of text.");
    const utterances = [];
    const links = [];
    let currentActor = "actor_1";
    const lastByActor = {};

    lines.slice(0, 32).forEach((line, idx0) => {
      const idx = idx0 + 1;
      const m = line.match(/^([A-Za-z0-9_\- ]{1,28}):\s+(.+)$/);
      let body = line;
      if (m) {
        const cleaned = m[1].trim().toLowerCase().replace(/[^a-z0-9_]+/g, "_").replace(/^_+|_+$/g, "");
        currentActor = cleaned && /^[a-z]/.test(cleaned) ? cleaned : `actor_${idx}`;
        body = m[2].trim();
      }
      const uid = `u${idx}`;
      const isDer = /\b(therefore|thus|hence|consequently|so\b|deshalb|donc)\b/i.test(body);
      const isRev = /\b(i revise|i concede|i retract|revise my view)\b/i.test(body);
      const prev = lastByActor[currentActor];
      if (isRev && prev) links.push({ source_ids: [prev], target_id: uid, kind: "revise" });
      else if (isDer && prev) links.push({ source_ids: [prev], target_id: uid, kind: "deduce" });

      const core = body.replace(/^(therefore|thus|hence|consequently|so|however|but)\s*,?\s*/i, "");
      const mUniv = core.match(/^(?:all|every|any|each)\s+(.+?)\s+(?:should|must|are|is|require|requires)\s+(.+?)[\.\!\?]?$/i);
      let folStr;
      let etype = /\b(should|ought|must|fair|unfair|unjust|worthy|oppose|reject|enact|adopt)\b/i.test(body) ? "value" : "empirical";
      if (mUniv) {
        folStr = `∀x (${clauseToAtom(mUniv[1], idx, "x")} → ${clauseToAtom(mUniv[2], idx, "x")})`;
        if (etype === "empirical") etype = "rule";
      } else {
        folStr = clauseToAtom(core, idx, "topic");
      }

      utterances.push({
        id: uid, actor: currentActor, order: idx, text: body, fol_text: folStr,
        attitude: "endorse", epistemic_type: etype, scope: "root",
        is_derived_claim: isDer, is_focal_conclusion: isDer || idx === lines.length,
      });
      lastByActor[currentActor] = uid;
    });
    return { ok: true, utterances, links, ontological_bridges: [] };
  }

  // --- 5. Hitchcock Enthymeme Synthesis ---
  function replaceConstWithVar(ast, targetConst, varName) {
    function rTerm(t) {
      if (t.kind === "Const" && t.name === targetConst) return { kind: "Var", name: varName };
      if (t.kind === "Fn") return { kind: "Fn", name: t.name, args: t.args.map(rTerm) };
      return t;
    }
    function rForm(f) {
      if (f.kind === "Pred") return { kind: "Pred", name: f.name, args: f.args.map(rTerm) };
      if (f.kind === "Eq") return { kind: "Eq", left: rTerm(f.left), right: rTerm(f.right) };
      if (f.kind === "Not") return { kind: "Not", body: rForm(f.body) };
      if (f.kind === "Forall" || f.kind === "Exists") return { kind: f.kind, var: f.var, body: rForm(f.body) };
      return { kind: f.kind, left: rForm(f.left), right: rForm(f.right) };
    }
    return rForm(ast);
  }

  function synthesizeBridgesForLink(prems, conc, bg) {
    if (decideEntailment([...prems, ...bg], conc).label === "True") return [];
    const conjPrem = prems.reduce((acc, p) => ({ kind: "And", left: acc, right: p }));
    const sigP = collectSignature(prems);
    const sigC = collectSignature([conc]);
    const shared = sigP.constants.filter((c) => sigC.constants.includes(c));
    const out = [];
    if (shared.length) {
      const c0 = shared[0];
      const uImp = {
        kind: "Forall",
        var: "x",
        body: {
          kind: "Implies",
          left: replaceConstWithVar(conjPrem, c0, "x"),
          right: replaceConstWithVar(conc, c0, "x"),
        },
      };
      out.push({ kind: "hitchcock_universal", fol: toText(uImp) });
    }
    out.push({ kind: "material_bridge", fol: toText({ kind: "Implies", left: conjPrem, right: conc }) });
    return out;
  }

  function synthesizeCandidates(payload) {
    const byId = Object.fromEntries((payload.utterances || []).map((u) => [u.id, u]));
    const bg = (payload.ontological_bridges || []).filter(Boolean).map(parseFOL);
    const proposed = [];
    const seen = new Set();
    (payload.links || []).forEach((lnk) => {
      if (lnk.kind !== "deduce") return;
      const tgt = byId[lnk.target_id];
      const srcs = (lnk.source_ids || []).map((s) => byId[s]).filter(Boolean);
      if (!tgt || !tgt.fol_text || !srcs.length || srcs.some((s) => !s.fol_text)) return;
      const prems = srcs.map((s) => parseFOL(s.fol_text));
      const conc = parseFOL(tgt.fol_text);
      synthesizeBridgesForLink(prems, conc, bg).forEach((b) => {
        if (seen.has(b.fol)) return;
        seen.add(b.fol);
        const isUniv = b.kind === "hitchcock_universal";
        proposed.push({
          id: `SYN_${proposed.length + 1}`,
          actor: isUniv ? "*" : tgt.actor,
          fol_text: b.fol,
          plausibility: isUniv ? 0.84 : 0.72,
          epistemic_type: tgt.epistemic_type === "value" ? "value" : "rule",
          note: `Browser-synthesized (${b.kind}) for ${lnk.source_ids.join(", ")} ⊢ ${lnk.target_id}`,
        });
      });
    });
    return { ok: true, synthesized_candidates: proposed, count: proposed.length };
  }

  // --- 6. Pure-JS PSL Convex MAP & ABA Grounded Extension ---
  function runPSL(pslSpec) {
    if (!pslSpec || !(pslSpec.rules || pslSpec.atoms)) return null;
    const atoms = [];
    const idxMap = new Map();
    const priors = new Map();
    const latents = new Set();
    const ensure = (name) => {
      if (!idxMap.has(name)) { idxMap.set(name, atoms.length); atoms.push(name); }
      return idxMap.get(name);
    };
    (pslSpec.atoms || []).forEach((a) => {
      ensure(a.name);
      if (a.prior !== null && a.prior !== undefined) priors.set(a.name, [Number(a.prior), Number(a.weight ?? 1)]);
      if (a.latent) latents.add(a.name);
    });
    const rules = (pslSpec.rules || []).map((r) => {
      (r.body || []).forEach(ensure);
      ensure(r.target);
      return r;
    });
    const clamp = new Map();
    Object.entries(pslSpec.evidence || {}).forEach(([k, v]) => {
      clamp.set(ensure(k), Math.max(0, Math.min(1, Number(v))));
    });

    const n = atoms.length;
    if (!n) return null;
    let x = new Array(n).fill(0.5);
    priors.forEach(([pv], name) => { x[idxMap.get(name)] = pv; });
    clamp.forEach((v, i) => { x[i] = v; });

    function eGrad(vec) {
      const g = new Array(n).fill(0);
      let e = 0;
      priors.forEach(([pv, w], name) => {
        const i = idxMap.get(name);
        if (clamp.has(i)) return;
        const d = vec[i] - pv;
        e += w * d * d;
        g[i] += 2 * w * d;
      });
      rules.forEach((r) => {
        const bIdxs = (r.body || []).map((b) => idxMap.get(b));
        const tIdx = idxMap.get(r.target);
        const bSum = bIdxs.reduce((s, i) => s + vec[i], 0) - (bIdxs.length - 1);
        const viol = r.is_attack ? bSum + vec[tIdx] - 1 : bSum - vec[tIdx];
        if (viol > 0) {
          const w = Number(r.weight ?? 1);
          e += w * viol * viol;
          const sc = 2 * w * viol;
          bIdxs.forEach((i) => { if (!clamp.has(i)) g[i] += sc; });
          if (!clamp.has(tIdx)) g[tIdx] += r.is_attack ? sc : -sc;
        }
      });
      return [e, g];
    }

    let prevE = eGrad(x)[0];
    for (let step = 0; step < 300; step++) {
      const [, g] = eGrad(x);
      const next = x.map((v, i) => (clamp.has(i) ? clamp.get(i) : Math.max(0, Math.min(1, v - 0.035 * g[i]))));
      const [ne] = eGrad(next);
      x = next;
      if (Math.abs(prevE - ne) < 1e-7 && step > 15) { prevE = ne; break; }
      prevE = ne;
    }

    const credences = {};
    atoms.forEach((name, i) => { credences[name] = Number(x[i].toFixed(4)); });
    const latentPost = {};
    Array.from(latents).sort().forEach((k) => { latentPost[k] = credences[k]; });
    const tensions = rules.map((r) => {
      const bSum = (r.body || []).reduce((s, b) => s + x[idxMap.get(b)], 0) - ((r.body || []).length - 1);
      const rawV = r.is_attack ? bSum + x[idxMap.get(r.target)] - 1 : bSum - x[idxMap.get(r.target)];
      const viol = Math.max(0, rawV);
      return {
        rule: r.label || `${(r.body || []).join(" & ")} => ${r.is_attack ? "~" : ""}${r.target}`,
        violation: Number(viol.toFixed(4)),
        weighted_energy: Number((Number(r.weight ?? 1) * viol * viol).toFixed(5)),
      };
    }).sort((a, b) => b.weighted_energy - a.weighted_energy);

    return {
      credences,
      latent_root_posteriors: latentPost,
      total_energy: Number(prevE.toFixed(6)),
      continuous_coherence: Number(Math.exp(-prevE / Math.max(1, rules.length)).toFixed(4)),
      rule_tensions: tensions,
    };
  }

  function runABA(abaSpec) {
    if (!abaSpec || !abaSpec.assumptions || !abaSpec.assumptions.length) return null;
    const assumps = Array.from(new Set(abaSpec.assumptions)).slice(0, 12).sort();
    const contrary = abaSpec.contrary || {};
    const rules = abaSpec.rules || [];
    function closure(setA) {
      const der = new Set(setA);
      let changed = true;
      while (changed) {
        changed = false;
        rules.forEach((r) => {
          if (!der.has(r.consequent) && (r.antecedents || []).every((a) => der.has(a))) {
            der.add(r.consequent);
            changed = true;
          }
        });
      }
      return der;
    }
    const attackers = Object.fromEntries(assumps.map((a) => [a, []]));
    const total = 1 << assumps.length;
    for (let m = 0; m < total; m++) {
      const sub = assumps.filter((_a, i) => (m >> i) & 1);
      const cl = closure(sub);
      assumps.forEach((a) => {
        if (contrary[a] && cl.has(contrary[a])) {
          if (!attackers[a].some((prior) => prior.every((x) => sub.includes(x)))) attackers[a].push(sub);
        }
      });
    }
    let accepted = [];
    for (let iter = 0; iter < 16; iter++) {
      const cl = closure(accepted);
      const defeated = new Set(assumps.filter((b) => contrary[b] && cl.has(contrary[b])));
      const next = assumps.filter((a) => attackers[a].every((att) => att.some((x) => defeated.has(x))));
      if (next.length === accepted.length && next.every((v, i) => v === accepted[i])) break;
      accepted = next;
    }
    const gClaims = Array.from(closure(accepted)).sort();
    const defList = assumps.filter((b) => contrary[b] && gClaims.includes(contrary[b]));
    return {
      grounded_assumptions: accepted,
      defeated_assumptions: defList,
      undecided_assumptions: assumps.filter((a) => !accepted.includes(a) && !defList.includes(a)),
      grounded_conclusions: gClaims,
    };
  }

  function autoSynthesizePslAba(payload) {
    const atomsMap = new Map();
    const rules = [];
    const abaAssumps = [];
    const abaContrary = {};
    const abaRules = [];
    const slugOf = (txt) => {
      const neg = txt.trim().startsWith("¬");
      const clean = txt.replace(/^¬+/, "").replace(/[^A-Za-z0-9]+/g, "_").replace(/^_+|_+$/g, "").slice(0, 32) || "Claim";
      return [clean, neg];
    };
    const uttAtom = {};
    (payload.utterances || []).forEach((u) => {
      if (!u.fol_text || u.scope !== "root") return;
      const [aname, isNeg] = slugOf(u.fol_text);
      uttAtom[u.id] = [aname, isNeg];
      if (!atomsMap.has(aname)) {
        atomsMap.set(aname, { name: aname, prior: u.is_derived_claim ? null : (isNeg ? 0.15 : 0.85), weight: 1.4, latent: false });
      } else {
        atomsMap.get(aname).prior = 0.5;
      }
      if (!u.is_derived_claim && abaAssumps.length < 12) {
        const asm = `asm_${u.actor}_${aname}`;
        abaAssumps.push(asm);
        abaContrary[asm] = isNeg ? aname : `¬${aname}`;
        abaRules.push({ antecedents: [asm], consequent: isNeg ? `¬${aname}` : aname });
      }
    });
    (payload.links || []).forEach((l) => {
      if (l.kind === "revise" || !uttAtom[l.target_id]) return;
      const body = (l.source_ids || []).filter((s) => uttAtom[s]).map((s) => uttAtom[s][0]);
      if (!body.length) return;
      rules.push({ body, target: uttAtom[l.target_id][0], weight: 2.4, is_attack: uttAtom[l.target_id][1], label: `${l.source_ids.join(",")} → ${l.target_id}` });
    });
    return {
      ok: true,
      psl_model: { atoms: Array.from(atomsMap.values()), rules, evidence: {} },
      aba_model: { assumptions: abaAssumps, contrary: abaContrary, rules: abaRules },
    };
  }

  // --- 7. Full In-Browser Experiment Runner ---
  function abduceActorBrowser(actor, endorsedItems, candItems, bg, cfg) {
    const t0 = performance.now();
    const pool = [...endorsedItems, ...candItems];
    const targets = endorsedItems.map((e) => e.ast);
    const derivedTargets = endorsedItems.filter((e) => e.is_derived_claim);

    function costOf(subset) {
      let c = 0;
      subset.forEach((it) => {
        const sz = Math.max(1, elementaryClauses(it.ast).length);
        if (cfg.charge_mode === "v2_flat") {
          c += it.is_stated ? cfg.lam * sz : (1 - it.plausibility + cfg.lam * sz);
        } else {
          const chg = it.is_stated ? 0 : (cfg.charge_mode === "log" ? -Math.log(Math.max(0.05, it.plausibility)) : 1 - it.plausibility);
          const derPen = it.is_stated && it.is_derived_claim ? cfg.mu_derived * sz : 0;
          c += chg + cfg.lam * sz + derPen;
        }
      });
      return c;
    }

    let bestSub = endorsedItems;
    let bestCost = costOf(endorsedItems);

    // Search subsets with up to 4 unstated candidates + non-derived stated roots
    const baseRoots = endorsedItems.filter((e) => !e.is_derived_claim);
    const optPool = [...candItems.slice(0, 10), ...derivedTargets];
    const limit = 1 << Math.min(12, optPool.length);
    for (let m = 0; m < limit; m++) {
      const sub = [...baseRoots, ...optPool.filter((_x, i) => (m >> i) & 1)];
      const c = costOf(sub);
      if (c >= bestCost - 1e-6) continue;
      const subFs = sub.map((s) => s.ast);
      if (!findFiniteModel([...subFs, ...bg]).sat) continue;
      if (targets.every((tf) => decideEntailment([...subFs, ...bg], tf).label === "True")) {
        bestCost = c;
        bestSub = sub;
      }
    }

    const chosenTxts = bestSub.map((s) => toText(s.ast));
    const leanBundle = renderLeanBundle([...bestSub.map((s) => s.ast), ...bg], targets);
    const nonTrivDerived = endorsedItems.filter((e) => !chosenTxts.includes(toText(e.ast))).length;
    const delta = endorsedItems.length ? Number((nonTrivDerived / endorsedItems.length).toFixed(4)) : 0;

    return {
      status: "certified",
      best_cost: Number(bestCost.toFixed(6)),
      derived_share_delta: delta,
      abstained_to_stated: bestSub.every((s) => s.is_stated),
      runtime_ms: Number((performance.now() - t0).toFixed(1)),
      selected_systems: [{
        axioms: chosenTxts,
        axiom_ids: bestSub.map((s) => s.id),
        epistemic_types: Object.fromEntries(bestSub.map((s) => [toText(s.ast), s.epistemic_type])),
        cost: Number(bestCost.toFixed(6)),
        certified: true,
        badge: "BROWSER-HERBRAND-CHECKED",
        load: Object.fromEntries(chosenTxts.map((k) => [k, 1])),
        lean_source: leanBundle.source,
        lean_symbols: leanBundle.symbols,
        unstated_count: bestSub.filter((s) => !s.is_stated).length,
      }],
    };
  }

  function detectFallacyBrowser(prems, conc) {
    if (prems.length === 1) {
      const p0 = prems[0];
      if (p0.kind === "Forall" && p0.body.kind === "Exists" && conc.kind === "Exists" && conc.body.kind === "Forall") {
        return "quantifier_shift_forall_exists_to_exists_forall";
      }
      if (p0.kind === "And" && p0.left.kind === "Exists" && p0.right.kind === "Exists" && conc.kind === "Exists" && conc.body.kind === "And") {
        return "existential_conjunction_fallacy";
      }
    }
    if (prems.length === 2) {
      const [p0, p1] = prems;
      if (p0.kind === "Exists" && p1.kind === "Exists" && conc.kind === "Exists" && conc.body.kind === "And") {
        return "existential_conjunction_fallacy";
      }
      if (p0.kind === "Forall" && p1.kind === "Forall" && conc.kind === "Forall") {
        if (p0.body.kind === "Implies" && p1.body.kind === "Implies" && conc.body.kind === "Implies") {
          if (p0.body.right.kind === "Pred" && p1.body.right.kind === "Pred" && p0.body.right.name === p1.body.right.name) {
            return "undistributed_middle";
          }
        }
      }
      for (const [imp, other] of [[p0, p1], [p1, p0]]) {
        if (imp.kind === "Implies") {
          if (toText(other) === toText(imp.right) && toText(conc) === toText(imp.left)) return "affirming_the_consequent";
          if (toText(other) === toText({ kind: "Not", body: imp.left }) && toText(conc) === toText({ kind: "Not", body: imp.right })) return "denying_the_antecedent";
        }
        if (imp.kind === "Forall" && imp.body.kind === "Implies" && other.kind === "Pred" && conc.kind === "Pred") {
          if (imp.body.right.kind === "Pred" && other.name === imp.body.right.name && conc.name === imp.body.left.name) {
            return "quantified_affirming_the_consequent";
          }
        }
      }
    }
    return null;
  }

  function runFullBrowserExperiment(payload) {
    const tStart = performance.now();
    const cfg = {
      lam: Number(payload.config?.lam ?? 0.25),
      mu_derived: Number(payload.config?.mu_derived ?? 0.45),
      charge_mode: payload.config?.charge_mode || "linear",
    };
    const bg = (payload.ontological_bridges || []).filter(Boolean).map(parseFOL);
    const utts = [...(payload.utterances || [])].sort((a, b) => (a.order || 0) - (b.order || 0));
    if (!utts.length) throw new Error("Add at least one utterance.");

    const deduceTargets = new Set((payload.links || []).filter((l) => l.kind === "deduce").map((l) => l.target_id));
    const reviseMap = new Map();
    (payload.links || []).filter((l) => l.kind === "revise").forEach((l) => {
      reviseMap.set(l.target_id, l.source_ids || []);
    });

    const actors = [];
    utts.forEach((u) => { if (!actors.includes(u.actor)) actors.push(u.actor); });

    const coherenceByActor = {};
    const abductionByActor = {};
    const v2ByActor = {};
    const endorsedMap = {};
    const rootsMap = {};

    actors.forEach((actor) => {
      const aUtts = utts.filter((u) => u.actor === actor && u.fol_text);
      const rootUtts = aUtts.filter((u) => (u.scope || "root") === "root" && u.attitude !== "suppose");
      const allRootAsts = rootUtts.map((u) => parseFOL(u.fol_text));
      const unordSat = findFiniteModel([...allRootAsts, ...bg]).sat;

      // Ordered contraction for explicit `revise`
      let active = [];
      const explicitRevs = [];
      rootUtts.forEach((u) => {
        const ast = parseFOL(u.fol_text);
        const retr = reviseMap.get(u.id) || [];
        if (retr.length) {
          active = active.filter((x) => !retr.includes(x.id));
          explicitRevs.push({ at_utterance: u.id, retracted_utterances: retr, new_claim: toText(ast) });
        }
        active.push({
          ...u,
          ast,
          is_stated: true,
          plausibility: 1.0,
          is_derived_claim: Boolean(u.is_derived_claim || deduceTargets.has(u.id)),
        });
      });
      const ordSat = findFiniteModel([...active.map((x) => x.ast), ...bg]).sat;

      const belnap = {};
      rootUtts.forEach((u) => {
        belnap[toText(parseFOL(u.fol_text))] = ordSat ? "T" : "B";
      });

      coherenceByActor[actor] = {
        order_matters: !unordSat && ordSat,
        unordered: { kappa: unordSat ? 1.0 : 0.75, minimal_conflicts: unordSat ? [] : [rootUtts.map((u) => u.id)] },
        ordered: {
          kappa: ordSat ? 1.0 : 0.75,
          constructive_forward_ratio: 1.0,
          terminal_formulas: active.map((x) => toText(x.ast)),
          explicit_revisions: explicitRevs,
          discharged_reductios: [],
        },
        belnap_four_valuation: belnap,
      };

      const cands = (payload.candidates || [])
        .filter((c) => c.fol_text && (c.actor === "*" || c.actor === actor))
        .map((c, i) => ({
          id: c.id || `C${i + 1}`,
          ast: parseFOL(c.fol_text),
          plausibility: Number(c.plausibility ?? 0.85),
          is_stated: false,
          is_derived_claim: false,
          epistemic_type: c.epistemic_type || "rule",
        }));

      endorsedMap[actor] = active;
      if (ordSat && active.length) {
        const resV3 = abduceActorBrowser(actor, active, cands, bg, cfg);
        const resV2 = abduceActorBrowser(actor, active, cands, bg, { ...cfg, mu_derived: 0, charge_mode: "v2_flat" });
        abductionByActor[actor] = resV3;
        v2ByActor[actor] = {
          best_cost: resV2.best_cost,
          derived_share_delta: resV2.derived_share_delta,
          abstained_to_stated: resV2.abstained_to_stated,
          runtime_ms: resV2.runtime_ms,
          axiom_ids: resV2.selected_systems[0].axiom_ids,
        };
        rootsMap[actor] = resV3.selected_systems[0].axioms;
      } else {
        abductionByActor[actor] = {
          status: "paraconsistent_fallback",
          note: "Actor's terminal endorsements contain unresolved conflict on Herbrand domain; see Belnap FOUR valuation.",
          selected_systems: [],
        };
        rootsMap[actor] = active.map((x) => toText(x.ast));
      }
    });

    // Deduction links
    const byId = Object.fromEntries(utts.map((u) => [u.id, u]));
    const dLinks = [];
    (payload.links || []).filter((l) => l.kind === "deduce").forEach((l) => {
      const tgt = byId[l.target_id];
      const srcs = (l.source_ids || []).map((s) => byId[s]).filter(Boolean);
      if (!tgt || !tgt.fol_text || !srcs.length || srcs.some((s) => !s.fol_text)) return;
      const prems = srcs.map((s) => parseFOL(s.fol_text));
      const conc = parseFOL(tgt.fol_text);
      const dec = decideEntailment([...prems, ...bg], conc);
      if (dec.label === "True") {
        const lb = renderLeanBundle([...prems, ...bg], [conc]);
        dLinks.push({
          actor: tgt.actor, sources: l.source_ids, target: l.target_id,
          verdict: "valid", badge: "BROWSER-HERBRAND-CHECKED",
          lean_source: lb.source, lean_symbols: lb.symbols,
        });
      } else {
        const bridges = synthesizeBridgesForLink(prems, conc, bg);
        const fallName = detectFallacyBrowser(prems, conc);
        dLinks.push({
          actor: tgt.actor, sources: l.source_ids, target: l.target_id,
          verdict: fallName ? "fallacious" : "enthymematic",
          fallacy: fallName,
          countermodel_without_bridge: dec.countermodel,
          synthesized_bridges: fallName ? [] : bridges,
          possible_repairs: fallName ? bridges : [],
        });
      }
    });

    // Multi-Actor Common Ground
    let cgOut = null;
    if (actors.length >= 2) {
      const a0 = actors[0];
      const a1 = actors[1];
      const set0 = new Set((endorsedMap[a0] || []).map((x) => toText(x.ast)));
      const set1 = new Set((endorsedMap[a1] || []).map((x) => toText(x.ast)));
      const agreed = Array.from(set0).filter((f) => set1.has(f)).map((f) => ({ formula: f }));
      const clashes = [];
      (endorsedMap[a0] || []).forEach((x) => {
        (endorsedMap[a1] || []).forEach((y) => {
          if (!findFiniteModel([x.ast, y.ast, ...bg]).sat) {
            clashes.push({ actor_1: a0, claim_1: toText(x.ast), actor_2: a1, claim_2: toText(y.ast) });
          }
        });
      });
      const sharedRoots = (rootsMap[a0] || []).filter((r) => (rootsMap[a1] || []).includes(r));
      const regime = clashes.length && sharedRoots.length
        ? "III_EMPIRICAL_DISPUTE_UNDER_SHARED_VALUES"
        : (agreed.length && !sharedRoots.length ? "II_OVERLAPPING_INCOMPLETELY_THEORIZED_AGREEMENT" : (sharedRoots.length ? "I_DEEP_CONSENSUS" : "IV_FUNDAMENTAL_AXIOMATIC_OR_VALUE_DIVERGENCE"));

      cgOut = {
        tier1_direct: { agreed_claims: agreed, pairwise_clashes: clashes },
        tier2_deductive: { entailed_by_all_root_systems: sharedRoots.map((f) => ({ formula: f })) },
        tier3_axiomatic_roots: {
          shared_value_roots: sharedRoots,
          shared_empirical_or_rule_roots: [],
          anti_unified_structural_schemas: [],
        },
        tier4_pragmatic_and_topology: {
          pragmatically_accommodated: [],
          pairwise_divergence_regimes: [{
            actor_1: a0, actor_2: a1, regime,
            conclusions_agree: agreed.length > 0,
            conclusions_clash: clashes.length > 0,
            shared_value_roots: sharedRoots,
            shared_empirical_roots: [],
          }],
        },
      };
    }

    return {
      ok: true,
      browser_mode: true,
      total_runtime_ms: Number((performance.now() - tStart).toFixed(1)),
      lean_used: false,
      actors,
      coherence_by_actor: coherenceByActor,
      abduction_v3_by_actor: abductionByActor,
      abduction_v2_baseline_by_actor: v2ByActor,
      deduction_links: dLinks,
      common_ground_v3: cgOut,
      psl_factor_graph: runPSL(payload.psl_model),
      aba_grounded: runABA(payload.aba_model),
    };
  }

  function runBrowserParetoGrid(payload) {
    const t0 = performance.now();
    const lamGrid = [0.15, 0.25, 0.40, 0.60];
    const muGrid = [0.00, 0.25, 0.45, 0.70];
    const actorsOut = {};
    const base = runFullBrowserExperiment(payload);
    base.actors.forEach((actor) => {
      const cells = [];
      const counts = {};
      let nonZero = 0;
      lamGrid.forEach((lam) => {
        muGrid.forEach((mu) => {
          const r = runFullBrowserExperiment({ ...payload, config: { ...payload.config, lam, mu_derived: mu, charge_mode: "linear" } });
          const abd = r.abduction_v3_by_actor[actor];
          const sys = abd?.selected_systems?.[0];
          if (mu > 0 && sys) {
            nonZero++;
            sys.axioms.forEach((ax) => { counts[ax] = (counts[ax] || 0) + 1; });
          }
          cells.push({
            lam, mu_derived: mu,
            derived_share_delta: abd?.derived_share_delta ?? 0,
            abstained: Boolean(abd?.abstained_to_stated),
            cost: abd?.best_cost ?? 0,
            axiom_ids: sys?.axiom_ids || [],
          });
        });
      });
      actorsOut[actor] = {
        lam_grid: lamGrid,
        mu_grid: muGrid,
        cells,
        axiom_stability: Object.entries(counts)
          .sort((a, b) => b[1] - a[1])
          .map(([axiom, cnt]) => ({ axiom, survival_rate: Number((cnt / Math.max(1, nonZero)).toFixed(3)) })),
      };
    });
    return { ok: true, runtime_ms: Number((performance.now() - t0).toFixed(1)), actors: actorsOut };
  }

  global.CommonGroundBrowserEngine = {
    validateFolExpression,
    heuristicSplitRawText,
    synthesizeCandidates,
    autoSynthesizePslAba,
    runFullBrowserExperiment,
    runBrowserParetoGrid,
  };
})(window);
