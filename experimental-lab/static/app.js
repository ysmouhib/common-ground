/* Common Ground Lab (v3.1) — Pure Vanilla JS Workbench (Strict CSP Compliant, Zero XSS) */
(function () {
  "use strict";

  const state = {
    staticMode: false,
    dirtyFromSnapshot: true,
    snapshotsById: {},
    presets: [],
    communityBenchmarks: [],
    selectedPresetId: null,
    selectedCommunitySlug: null,
    activeTab: "studio",
    lastFocusedFormulaInput: null,
    payload: {
      config: { lam: 0.25, mu_derived: 0.45, charge_mode: "linear", sharing_discount: 0.65, use_lean: false },
      ontological_bridges: [],
      scopes: [{ id: "root", kind: "root", parent: null, head_fol: null }],
      utterances: [],
      links: [],
      candidates: [],
      psl_model: null,
      aba_model: null,
    },
    lastResult: null,
  };

  function markDirty() {
    state.dirtyFromSnapshot = true;
  }

  function buildLeanInspector(leanSource, leanSymbols, isKernelChecked) {
    if (!leanSource) return null;
    const symBadges = [];
    if (leanSymbols && leanSymbols.predicates) {
      Object.entries(leanSymbols.predicates).forEach(([k, v]) => {
        symBadges.push(el("span", { className: "badge badge-neutral", text: `${k} ↔ ${v}` }));
      });
    }
    if (leanSymbols && leanSymbols.constants) {
      Object.entries(leanSymbols.constants).forEach(([k, v]) => {
        symBadges.push(el("span", { className: "badge badge-blue", text: `${k} ↔ ${v}` }));
      });
    }
    const copyBtn = el("button", {
      type: "button",
      className: "btn btn-sm btn-outline",
      text: "📋 Copy Lean 4.35 File",
      onClick: () => {
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(leanSource).catch(() => {});
        }
        copyBtn.textContent = "✓ Copied .lean Source!";
        setTimeout(() => { copyBtn.textContent = "📋 Copy Lean 4.35 File"; }, 1800);
      },
    });
    return el("details", { className: "lean-inspector" }, [
      el("summary", {
        text: isKernelChecked
          ? "📜 Inspect Kernel-Certified Lean 4.35 Proof & Symbol Table"
          : "📜 Inspect Generated Lean 4.35 Proof Obligation (.lean)",
      }),
      el("div", { className: "card-header-flex mt-2" }, [
        el("div", { className: "badge-row" }, symBadges),
        copyBtn,
      ]),
      el("pre", { className: "lean-code-pre", text: leanSource }),
    ]);
  }

  function el(tag, attrs, children) {
    const node = document.createElement(tag);
    if (attrs) {
      Object.entries(attrs).forEach(([k, v]) => {
        if (v === null || v === undefined) return;
        if (k === "className") node.className = v;
        else if (k === "text") node.textContent = String(v);
        else if (k.startsWith("on") && typeof v === "function") {
          node.addEventListener(k.slice(2).toLowerCase(), v);
        } else {
          node.setAttribute(k, String(v));
        }
      });
    }
    if (Array.isArray(children)) {
      children.forEach((ch) => {
        if (ch === null || ch === undefined) return;
        node.appendChild(typeof ch === "string" ? document.createTextNode(ch) : ch);
      });
    }
    return node;
  }

  function cleanExportPayload() {
    return {
      config: state.payload.config,
      ontological_bridges: state.payload.ontological_bridges || [],
      scopes: state.payload.scopes || [{ id: "root", kind: "root", parent: null, head_fol: null }],
      utterances: state.payload.utterances || [],
      links: state.payload.links || [],
      candidates: state.payload.candidates || [],
      psl_model: state.payload.psl_model || null,
      aba_model: state.payload.aba_model || null,
    };
  }

  function showAlert(msg, isInfo) {
    const box = document.getElementById("global-alert");
    box.textContent = msg;
    box.className = isInfo ? "alert-box info" : "alert-box";
  }

  function clearAlert() {
    const box = document.getElementById("global-alert");
    box.className = "alert-box hidden";
    box.textContent = "";
  }

  function switchTab(tabId) {
    state.activeTab = tabId;
    document.querySelectorAll(".tab-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.tab === tabId);
    });
    ["studio", "roots", "coherence", "commonground", "community"].forEach((id) => {
      document.getElementById("view-" + id).classList.toggle("hidden", id !== tabId);
    });
  }

  async function apiGet(path) {
    const clean = path.startsWith("/") ? "." + path : path;
    const r = await fetch(clean);
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
    return await r.json();
  }

  async function apiPost(path, body) {
    if (state.staticMode) {
      const eng = window.CommonGroundBrowserEngine;
      try {
        if (path === "/api/validate-fol") return eng.validateFolExpression(body.fol_text || "");
        if (path === "/api/heuristic-split") return eng.heuristicSplitRawText(body.raw_text || "");
        if (path === "/api/synthesize-bridges") return eng.synthesizeCandidates(body);
        if (path === "/api/auto-psl") return eng.autoSynthesizePslAba(body);
        if (path === "/api/pareto-grid") {
          const snapKey = state.selectedPresetId ? `preset:${state.selectedPresetId}` : (state.selectedCommunitySlug ? `community:${state.selectedCommunitySlug}` : null);
          if (!state.dirtyFromSnapshot && snapKey && state.snapshotsById[snapKey]?.pareto) {
            return state.snapshotsById[snapKey].pareto;
          }
          return eng.runBrowserParetoGrid(body);
        }
        if (path === "/api/analyze") {
          const snapKey = state.selectedPresetId ? `preset:${state.selectedPresetId}` : (state.selectedCommunitySlug ? `community:${state.selectedCommunitySlug}` : null);
          if (!state.dirtyFromSnapshot && snapKey && state.snapshotsById[snapKey]?.analysis) {
            return state.snapshotsById[snapKey].analysis;
          }
          return eng.runFullBrowserExperiment(body);
        }
        if (path === "/api/save-local-benchmark") {
          return { ok: false, error: "Static GitHub Pages mode cannot write to disk—use 'Download Test Case (.json)' or 'Open Pre-Filled GitHub Submission ↗'!" };
        }
      } catch (err) {
        return { ok: false, error: err.message };
      }
    }
    const clean = path.startsWith("/") ? "." + path : path;
    const r = await fetch(clean, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    return await r.json();
  }

  function loadPayload(raw, presetId, communitySlug) {
    state.selectedPresetId = presetId || null;
    state.selectedCommunitySlug = communitySlug || null;
    state.dirtyFromSnapshot = !(presetId || communitySlug);
    const copy = JSON.parse(JSON.stringify(raw));
    state.payload = {
      config: copy.config || { lam: 0.25, mu_derived: 0.45, charge_mode: "linear", sharing_discount: 0.65, use_lean: false },
      ontological_bridges: copy.ontological_bridges || [],
      scopes: copy.scopes && copy.scopes.length ? copy.scopes : [{ id: "root", kind: "root", parent: null, head_fol: null }],
      utterances: copy.utterances || [],
      links: copy.links || [],
      candidates: copy.candidates || [],
      psl_model: copy.psl_model || null,
      aba_model: copy.aba_model || null,
    };
    document.getElementById("pareto-grid-container").replaceChildren(
      el("p", { className: "muted-note", text: "Click 'Run 4×4 (λ, μ) Robustness Sweep' to compute root-axiom survival rates across 16 hyperparameter cells." })
    );
    document.getElementById("challenge-scorecard").classList.add("hidden");
    syncConfigInputs();
    renderPresets();
    renderCommunityBenchmarks();
    renderStudio();
  }

  function syncConfigInputs() {
    const cfg = state.payload.config;
    const lamEl = document.getElementById("cfg-lam");
    const muEl = document.getElementById("cfg-mu");
    lamEl.value = cfg.lam ?? 0.25;
    muEl.value = cfg.mu_derived ?? 0.45;
    document.getElementById("lbl-lam").textContent = Number(lamEl.value).toFixed(2);
    document.getElementById("lbl-mu").textContent = Number(muEl.value).toFixed(2);
    document.getElementById("cfg-mode").value = cfg.charge_mode || "linear";
    document.getElementById("cfg-lean").checked = Boolean(cfg.use_lean);
  }

  function renderPresets() {
    const wrap = document.getElementById("preset-cards-container");
    wrap.replaceChildren();
    state.presets.forEach((p) => {
      const card = el(
        "button",
        {
          type: "button",
          className: "preset-card" + (state.selectedPresetId === p.id ? " selected" : ""),
          onClick: async () => {
            clearAlert();
            loadPayload(p, p.id, null);
            await runAnalysis(false);
          },
        },
        [
          el("span", { className: "preset-card-badge", text: p.badge }),
          el("div", { className: "preset-card-title", text: p.title }),
          el("div", { className: "preset-card-desc", text: p.summary }),
        ]
      );
      wrap.appendChild(card);
    });
  }

  function renderCommunityBenchmarks() {
    const section = document.getElementById("community-strip-wrap");
    const wrap = document.getElementById("community-cards-container");
    wrap.replaceChildren();
    if (!state.communityBenchmarks.length) {
      section.classList.add("hidden");
      return;
    }
    section.classList.remove("hidden");
    state.communityBenchmarks.forEach((cb) => {
      const card = el(
        "button",
        {
          type: "button",
          className: "preset-card" + (state.selectedCommunitySlug === cb.slug ? " selected" : ""),
          onClick: async () => {
            clearAlert();
            loadPayload(cb.payload, null, cb.slug);
            await runAnalysis(false);
          },
        },
        [
          el("span", { className: "preset-card-badge community", text: `Community · ${cb.contributor}` }),
          el("div", { className: "preset-card-title", text: cb.title }),
          el("div", { className: "preset-card-desc", text: cb.notes || cb.category }),
        ]
      );
      wrap.appendChild(card);
    });
  }

  function bindFormulaFocus(inputEl, statusEl) {
    inputEl.addEventListener("input", markDirty);
    inputEl.addEventListener("focus", () => {
      state.lastFocusedFormulaInput = inputEl;
    });
    inputEl.addEventListener("blur", async () => {
      if (!statusEl) return;
      const val = inputEl.value.trim();
      if (!val) {
        statusEl.textContent = "unformalized (pending)";
        statusEl.className = "fol-status-err";
        return;
      }
      const res = await apiPost("/api/validate-fol", { fol_text: val });
      if (res.valid) {
        statusEl.textContent = "✓ FOL valid · size " + res.elementary_size;
        statusEl.className = "fol-status-ok";
      } else {
        statusEl.textContent = "✗ " + res.error;
        statusEl.className = "fol-status-err";
      }
    });
  }

  function renderStudio() {
    document.getElementById("pill-utterance-count").textContent = String(state.payload.utterances.length);
    renderUtterances();
    renderLinks();
    renderBridgesAndScopes();
    renderCandidates();
  }

  function renderUtterances() {
    const list = document.getElementById("utterances-list");
    list.replaceChildren();
    const scopeIds = state.payload.scopes.map((s) => s.id);

    state.payload.utterances.sort((a, b) => a.order - b.order);
    state.payload.utterances.forEach((u, idx) => {
      u.order = idx + 1;
      const statusSpan = el("span", { className: "fol-status-ok", text: u.fol_text ? "FOL ready" : "unformalized" });

      const idInput = el("input", {
        type: "text",
        className: "text-input mono-input",
        value: u.id,
        title: "Utterance ID",
        onChange: (e) => { u.id = e.target.value.trim() || u.id; renderLinks(); },
      });
      const actorInput = el("input", {
        type: "text",
        className: "text-input mono-input",
        value: u.actor,
        placeholder: "actor_name",
        onInput: (e) => { u.actor = e.target.value.trim(); },
      });
      const textInput = el("input", {
        type: "text",
        className: "text-input",
        value: u.text,
        placeholder: "Natural language statement…",
        onInput: (e) => { u.text = e.target.value; },
      });
      const folInput = el("input", {
        type: "text",
        className: "text-input mono-input",
        value: u.fol_text || "",
        placeholder: "e.g. ∀x (Policy(x) → Fair(x))",
        onInput: (e) => { u.fol_text = e.target.value; },
      });
      bindFormulaFocus(folInput, statusSpan);

      const attSelect = el("select", {
        className: "select-input",
        onChange: (e) => { u.attitude = e.target.value; },
      }, ["endorse", "reject_firm", "reject_soft", "suppose"].map((opt) => {
        const o = el("option", { value: opt, text: opt });
        if (u.attitude === opt) o.selected = true;
        return o;
      }));

      const typeSelect = el("select", {
        className: "select-input",
        onChange: (e) => { u.epistemic_type = e.target.value; },
      }, ["empirical", "belief", "value", "definition", "rule"].map((opt) => {
        const o = el("option", { value: opt, text: opt });
        if (u.epistemic_type === opt) o.selected = true;
        return o;
      }));

      const scopeSelect = el("select", {
        className: "select-input",
        onChange: (e) => { u.scope = e.target.value; },
      }, scopeIds.map((sid) => {
        const o = el("option", { value: sid, text: "scope:" + sid });
        if (u.scope === sid) o.selected = true;
        return o;
      }));

      const controls = el("div", { className: "button-row" }, [
        el("button", {
          type: "button",
          className: "icon-mini-btn",
          title: "Move earlier in order",
          text: "↑",
          onClick: () => {
            if (idx === 0) return;
            const tmp = state.payload.utterances[idx - 1];
            state.payload.utterances[idx - 1] = u;
            state.payload.utterances[idx] = tmp;
            renderUtterances();
          },
        }),
        el("button", {
          type: "button",
          className: "icon-mini-btn",
          title: "Move later in order",
          text: "↓",
          onClick: () => {
            if (idx >= state.payload.utterances.length - 1) return;
            const tmp = state.payload.utterances[idx + 1];
            state.payload.utterances[idx + 1] = u;
            state.payload.utterances[idx] = tmp;
            renderUtterances();
          },
        }),
        el("button", {
          type: "button",
          className: "icon-mini-btn",
          title: "Remove utterance",
          text: "✕",
          onClick: () => {
            state.payload.utterances.splice(idx, 1);
            state.payload.links = state.payload.links.filter(
              (l) => l.target_id !== u.id && !l.source_ids.includes(u.id)
            );
            renderStudio();
          },
        }),
      ]);

      const derChk = el("input", { type: "checkbox" });
      derChk.checked = Boolean(u.is_derived_claim);
      derChk.addEventListener("change", () => { u.is_derived_claim = derChk.checked; });

      const focChk = el("input", { type: "checkbox" });
      focChk.checked = Boolean(u.is_focal_conclusion);
      focChk.addEventListener("change", () => { u.is_focal_conclusion = focChk.checked; });

      const row = el("div", { className: "item-row" }, [
        el("div", { className: "utt-grid" }, [
          idInput, actorInput, textInput, folInput, attSelect, typeSelect, scopeSelect, controls,
        ]),
        el("div", { className: "utt-flags-row" }, [
          el("div", { className: "button-row" }, [
            el("span", { className: "mono-tag", style: "color:#1d4ed8", text: "#" + u.order }),
            el("label", { className: "checkbox-label" }, [derChk, el("span", { text: "Derived claim (penalized if left unproved)" })]),
            el("label", { className: "checkbox-label" }, [focChk, el("span", { text: "Focal conclusion" })]),
          ]),
          statusSpan,
        ]),
      ]);
      list.appendChild(row);
    });
  }

  function renderLinks() {
    const list = document.getElementById("links-list");
    list.replaceChildren();
    if (!state.payload.links.length) {
      list.appendChild(el("div", { className: "muted-note", text: "No deduction or revision links added yet." }));
      return;
    }
    state.payload.links.forEach((lnk, idx) => {
      const srcInput = el("input", {
        type: "text",
        className: "text-input mono-input",
        value: (lnk.source_ids || []).join(", "),
        placeholder: "Premise IDs (e.g. u1, u2)",
        onChange: (e) => {
          lnk.source_ids = e.target.value.split(",").map((s) => s.trim()).filter(Boolean);
        },
      });
      const kindSelect = el("select", {
        className: "select-input",
        onChange: (e) => { lnk.kind = e.target.value; },
      }, ["deduce", "revise", "support_defeasible", "attack_rebut"].map((k) => {
        const o = el("option", { value: k, text: k });
        if (lnk.kind === k) o.selected = true;
        return o;
      }));
      const tgtInput = el("input", {
        type: "text",
        className: "text-input mono-input",
        value: lnk.target_id || "",
        placeholder: "Target ID (e.g. u3)",
        onChange: (e) => { lnk.target_id = e.target.value.trim(); },
      });
      const delBtn = el("button", {
        type: "button",
        className: "icon-mini-btn",
        text: "✕",
        onClick: () => { state.payload.links.splice(idx, 1); renderLinks(); },
      });
      list.appendChild(el("div", { className: "item-row link-row-grid" }, [srcInput, kindSelect, tgtInput, delBtn]));
    });
  }

  function renderBridgesAndScopes() {
    const bList = document.getElementById("bridges-list");
    bList.replaceChildren();
    if (!state.payload.ontological_bridges.length) {
      bList.appendChild(el("div", { className: "muted-note", text: "No ontological bridge axioms (empty B_ont)." }));
    }
    state.payload.ontological_bridges.forEach((b, idx) => {
      const inp = el("input", {
        type: "text",
        className: "text-input mono-input",
        value: b,
        placeholder: "∀x (Unjust(x) → ¬Fair(x))",
        onInput: (e) => { state.payload.ontological_bridges[idx] = e.target.value; },
      });
      bindFormulaFocus(inp, null);
      const del = el("button", {
        type: "button",
        className: "icon-mini-btn",
        text: "✕",
        onClick: () => { state.payload.ontological_bridges.splice(idx, 1); renderBridgesAndScopes(); },
      });
      bList.appendChild(el("div", { className: "button-row" }, [inp, del]));
    });

    const sList = document.getElementById("scopes-list");
    sList.replaceChildren();
    const nonRoot = state.payload.scopes.filter((s) => s.id !== "root");
    if (!nonRoot.length) {
      sList.appendChild(el("div", { className: "muted-note", text: "Only root scope active." }));
    }
    nonRoot.forEach((sc) => {
      const idInp = el("input", {
        type: "text",
        className: "text-input mono-input",
        value: sc.id,
        onChange: (e) => { sc.id = e.target.value.trim() || sc.id; renderUtterances(); },
      });
      const headInp = el("input", {
        type: "text",
        className: "text-input mono-input",
        value: sc.head_fol || "",
        placeholder: "Reductio hypothesis FOL",
        onInput: (e) => { sc.head_fol = e.target.value; },
      });
      bindFormulaFocus(headInp, null);
      const del = el("button", {
        type: "button",
        className: "icon-mini-btn",
        text: "✕",
        onClick: () => {
          state.payload.scopes = state.payload.scopes.filter((x) => x !== sc);
          renderStudio();
        },
      });
      sList.appendChild(el("div", { className: "item-row link-row-grid" }, [
        idInp, el("span", { className: "badge badge-purple", text: sc.kind }), headInp, del,
      ]));
    });
  }

  function renderCandidates() {
    const list = document.getElementById("candidates-list");
    list.replaceChildren();
    if (!state.payload.candidates.length) {
      list.appendChild(el("div", {
        className: "muted-note",
        text: "No candidate unstated axioms yet. Click '⚡ Auto-Synthesize Enthymeme Bridges' or '+ Add Candidate Axiom'.",
      }));
      return;
    }
    state.payload.candidates.forEach((c, idx) => {
      const idInp = el("input", {
        type: "text",
        className: "text-input mono-input",
        value: c.id || ("C" + (idx + 1)),
        onInput: (e) => { c.id = e.target.value.trim(); },
      });
      const actorInp = el("input", {
        type: "text",
        className: "text-input mono-input",
        value: c.actor || "*",
        title: "* = shared candidate across all actors",
        onInput: (e) => { c.actor = e.target.value.trim() || "*"; },
      });
      const folInp = el("input", {
        type: "text",
        className: "text-input mono-input",
        value: c.fol_text || "",
        placeholder: "∀x (P(x) → Q(x))",
        onInput: (e) => { c.fol_text = e.target.value; },
      });
      bindFormulaFocus(folInp, null);

      const typeSel = el("select", {
        className: "select-input",
        onChange: (e) => { c.epistemic_type = e.target.value; },
      }, ["value", "rule", "empirical", "definition"].map((opt) => {
        const o = el("option", { value: opt, text: opt });
        if (c.epistemic_type === opt) o.selected = true;
        return o;
      }));

      const pValLbl = el("span", { text: Number(c.plausibility ?? 0.85).toFixed(2) });
      const pSlider = el("input", {
        type: "range",
        min: "0.05",
        max: "0.99",
        step: "0.01",
        value: c.plausibility ?? 0.85,
        onInput: (e) => {
          c.plausibility = Number(e.target.value);
          pValLbl.textContent = c.plausibility.toFixed(2);
        },
      });
      const pBox = el("div", {}, [
        el("span", { className: "field-label" }, ["p = ", pValLbl]),
        pSlider,
      ]);

      const noteInp = el("input", {
        type: "text",
        className: "text-input",
        value: c.note || "",
        placeholder: "Evidence / note",
        onInput: (e) => { c.note = e.target.value; },
      });
      const del = el("button", {
        type: "button",
        className: "icon-mini-btn",
        text: "✕",
        onClick: () => { state.payload.candidates.splice(idx, 1); renderCandidates(); },
      });
      list.appendChild(el("div", { className: "item-row cand-row-grid" }, [
        idInp, actorInp, folInp, typeSel, pBox, noteInp, del,
      ]));
    });
  }

  async function runAnalysis(jumpToResults) {
    clearAlert();
    state.payload.config = {
      lam: Number(document.getElementById("cfg-lam").value),
      mu_derived: Number(document.getElementById("cfg-mu").value),
      charge_mode: document.getElementById("cfg-mode").value,
      sharing_discount: state.payload.config.sharing_discount ?? 0.65,
      use_lean: document.getElementById("cfg-lean").checked,
    };

    const btnHeader = document.getElementById("btn-run-header");
    const btnStudio = document.getElementById("btn-run-studio");
    btnHeader.disabled = true;
    btnStudio.disabled = true;
    btnHeader.textContent = "Running Solvers…";
    btnStudio.textContent = "Running Certified v3.1 Solvers…";

    try {
      const res = await apiPost("/api/analyze", cleanExportPayload());
      if (!res.ok) {
        showAlert("Analysis error: " + (res.error || "Unknown error"), false);
        return null;
      }
      state.lastResult = res;
      renderRootsAndGraph(res);
      renderCoherenceAndLinks(res);
      renderCommonGroundAndPSL(res);
      if (jumpToResults) {
        switchTab("roots");
      }
      return res;
    } catch (err) {
      showAlert("Network or server error: " + err.message, false);
      return null;
    } finally {
      btnHeader.disabled = false;
      btnStudio.disabled = false;
      btnHeader.textContent = "▶ Run Analysis";
      btnStudio.textContent = "▶ Run Certified Common Ground v3 Analysis";
    }
  }

  function stripOuterParens(s) {
    let t = String(s || "").trim();
    if (t.startsWith("(") && t.endsWith(")")) {
      let depth = 0;
      let ok = true;
      for (let i = 0; i < t.length; i++) {
        if (t[i] === "(") depth++;
        else if (t[i] === ")") depth--;
        if (depth === 0 && i < t.length - 1) { ok = false; break; }
      }
      if (ok) return t.slice(1, -1).trim();
    }
    return t;
  }

  function renderEpistemicSVG(res) {
    const wrap = document.getElementById("epistemic-svg-wrap");
    wrap.replaceChildren();

    const legendItems = [
      { bg: "#e8effd", border: "#1d4ed8", text: "★ Abduced Unstated Root" },
      { bg: "#dff6f2", border: "#0f766e", text: "Stated Root Premise" },
      { bg: "#ffffff", border: "#9aa5b8", text: "Derived / Stated Claim" },
      { bg: "#0f766e", border: "#0f766e", text: "→ Valid Deduction / Shared Root" },
      { bg: "#b45309", border: "#b45309", text: "⇢ Enthymeme Bridge Needed" },
      { bg: "#b91c1c", border: "#b91c1c", text: "⚡ Fallacy / Cross-Actor Clash" },
    ];
    const legendBar = el(
      "div",
      { className: "svg-legend-bar" },
      legendItems.map((it) =>
        el("span", { className: "svg-legend-item" }, [
          el("span", {
            className: "svg-swatch",
            style: `background:${it.bg};border:1.5px solid ${it.border}`,
          }),
          el("span", { text: it.text }),
        ])
      )
    );
    wrap.appendChild(legendBar);

    const ns = "http://www.w3.org/2000/svg";
    const actors = res.actors || [];
    const colWidth = 430;
    const width = Math.max(820, actors.length * colWidth + 60);

    const nodesByActor = {};
    let maxRows = 1;
    actors.forEach((a) => {
      const abd = res.abduction_v3_by_actor[a] || {};
      const sys = (abd.selected_systems && abd.selected_systems[0]) || null;
      const rootSet = new Set((sys ? sys.axioms : []).map(stripOuterParens));
      const utts = state.payload.utterances.filter((u) => u.actor === a);
      const statedNorms = new Set(utts.map((u) => stripOuterParens(u.fol_text || "")));
      const items = [];
      if (sys) {
        sys.axioms.forEach((ax, i) => {
          const normAx = stripOuterParens(ax);
          if (statedNorms.has(normAx)) return; // avoid duplicating stated roots
          const idLbl = (sys.axiom_ids && sys.axiom_ids[i]) || ("R" + (i + 1));
          items.push({ key: a + "::" + normAx, normFol: normAx, label: idLbl + ": " + ax, kind: "root" });
        });
      }
      utts.forEach((u) => {
        const normU = stripOuterParens(u.fol_text || "");
        items.push({
          key: u.id,
          normFol: normU,
          label: u.id + " [" + u.epistemic_type + "]: " + (u.fol_text || u.text),
          kind: rootSet.has(normU) ? "stated_root" : "utt",
        });
      });
      nodesByActor[a] = items;
      if (items.length > maxRows) maxRows = items.length;
    });

    const height = Math.max(260, maxRows * 58 + 84);
    const svg = document.createElementNS(ns, "svg");
    svg.setAttribute("viewBox", `0 0 ${width} ${height}`);
    svg.setAttribute("width", "100%");
    svg.setAttribute("height", String(height));

    const defs = document.createElementNS(ns, "defs");
    const markerColors = {
      valid: "#0f766e",
      enthymematic: "#b45309",
      fallacious: "#b91c1c",
      circular: "#6d28d9",
      other: "#64748b",
    };
    Object.entries(markerColors).forEach(([k, col]) => {
      const marker = document.createElementNS(ns, "marker");
      marker.setAttribute("id", `arrow-${k}`);
      marker.setAttribute("viewBox", "0 0 10 10");
      marker.setAttribute("refX", "8");
      marker.setAttribute("refY", "5");
      marker.setAttribute("markerWidth", "6");
      marker.setAttribute("markerHeight", "6");
      marker.setAttribute("orient", "auto-start-reverse");
      const p = document.createElementNS(ns, "path");
      p.setAttribute("d", "M 0 1 L 10 5 L 0 9 z");
      p.setAttribute("fill", col);
      marker.appendChild(p);
      defs.appendChild(marker);
    });
    svg.appendChild(defs);

    const coords = {};
    const actorFolCoords = {};
    actors.forEach((a, colIdx) => {
      actorFolCoords[a] = {};
      const xCenter = 40 + colIdx * colWidth + (colWidth - 96) / 2;
      const header = document.createElementNS(ns, "text");
      header.setAttribute("x", String(xCenter));
      header.setAttribute("y", "28");
      header.setAttribute("text-anchor", "middle");
      header.setAttribute("font-weight", "700");
      header.setAttribute("font-size", "13");
      header.setAttribute("fill", "#151922");
      header.textContent = "ACTOR: " + a.toUpperCase();
      svg.appendChild(header);

      nodesByActor[a].forEach((item, rIdx) => {
        const bx = 40 + colIdx * colWidth;
        const by = 46 + rIdx * 54;
        const bw = colWidth - 96;
        const bh = 40;
        const boxCoord = { x: bx + bw / 2, y: by + bh / 2, left: bx, right: bx + bw, colIdx };
        coords[item.key] = boxCoord;
        if (item.normFol && !actorFolCoords[a][item.normFol]) {
          actorFolCoords[a][item.normFol] = boxCoord;
        }

        const rect = document.createElementNS(ns, "rect");
        rect.setAttribute("x", String(bx));
        rect.setAttribute("y", String(by));
        rect.setAttribute("width", String(bw));
        rect.setAttribute("height", String(bh));
        rect.setAttribute("rx", "3");
        if (item.kind === "root") {
          rect.setAttribute("fill", "#e8effd");
          rect.setAttribute("stroke", "#1d4ed8");
          rect.setAttribute("stroke-width", "2");
        } else if (item.kind === "stated_root") {
          rect.setAttribute("fill", "#dff6f2");
          rect.setAttribute("stroke", "#0f766e");
          rect.setAttribute("stroke-width", "1.5");
        } else {
          rect.setAttribute("fill", "#ffffff");
          rect.setAttribute("stroke", "#9aa5b8");
          rect.setAttribute("stroke-width", "1");
        }
        svg.appendChild(rect);

        const txt = document.createElementNS(ns, "text");
        txt.setAttribute("x", String(bx + 10));
        txt.setAttribute("y", String(by + 24));
        txt.setAttribute("font-family", "monospace");
        txt.setAttribute("font-size", "11");
        txt.setAttribute("fill", "#151922");
        const clipped = item.label.length > 43 ? item.label.slice(0, 41) + "…" : item.label;
        txt.textContent = (item.kind === "root" ? "★ " : "") + clipped;
        svg.appendChild(txt);
      });
    });

    // Intra-actor curved directional deduction arcs
    (res.deduction_links || []).forEach((dl, lIdx) => {
      const tgtC = coords[dl.target];
      if (!tgtC) return;
      const vKey = markerColors[dl.verdict] ? dl.verdict : "other";
      (dl.sources || []).forEach((sid, sIdx) => {
        const srcC = coords[sid];
        if (!srcC) return;
        const x1 = srcC.right - 4;
        const y1 = srcC.y;
        const x2 = tgtC.right - 4;
        const y2 = tgtC.y;
        const bulge = 16 + ((lIdx + sIdx) % 3) * 7;
        const path = document.createElementNS(ns, "path");
        path.setAttribute("d", `M ${x1} ${y1} Q ${Math.max(x1, x2) + bulge} ${(y1 + y2) / 2} ${x2} ${y2}`);
        path.setAttribute("fill", "none");
        path.setAttribute("stroke", markerColors[vKey]);
        path.setAttribute("stroke-width", "2.2");
        path.setAttribute("marker-end", `url(#arrow-${vKey})`);
        if (dl.verdict !== "valid") path.setAttribute("stroke-dasharray", "4,3");
        svg.appendChild(path);
      });
    });

    // Cross-actor Shared-Root & Polarity-Clash arcs (when >= 2 actors)
    if (res.common_ground_v3 && actors.length >= 2) {
      const cg = res.common_ground_v3;
      const sharedRoots = [
        ...(cg.tier3_axiomatic_roots.shared_value_roots || []),
        ...(cg.tier3_axiomatic_roots.shared_empirical_or_rule_roots || []),
      ];
      sharedRoots.slice(0, 3).forEach((sr) => {
        const normSr = stripOuterParens(sr);
        const hits = actors.map((a) => actorFolCoords[a]?.[normSr]).filter(Boolean);
        for (let i = 0; i + 1 < hits.length; i++) {
          const cA = hits[i];
          const cB = hits[i + 1];
          const x1 = cA.right;
          const y1 = cA.y;
          const x2 = cB.left;
          const y2 = cB.y;
          const midX = (x1 + x2) / 2;
          const midY = Math.min(y1, y2) - 18;
          const arc = document.createElementNS(ns, "path");
          arc.setAttribute("d", `M ${x1} ${y1} Q ${midX} ${midY} ${x2} ${y2}`);
          arc.setAttribute("fill", "none");
          arc.setAttribute("stroke", "#0f766e");
          arc.setAttribute("stroke-width", "2.5");
          svg.appendChild(arc);

          const lbl = document.createElementNS(ns, "text");
          lbl.setAttribute("x", String(midX));
          lbl.setAttribute("y", String(midY + 6));
          lbl.setAttribute("text-anchor", "middle");
          lbl.setAttribute("font-size", "9.5");
          lbl.setAttribute("font-weight", "700");
          lbl.setAttribute("font-family", "monospace");
          lbl.setAttribute("fill", "#0f766e");
          lbl.textContent = "SHARED ROOT";
          svg.appendChild(lbl);
        }
      });

      (cg.tier1_direct.pairwise_clashes || []).slice(0, 3).forEach((cl, cIdx) => {
        const c1 = actorFolCoords[cl.actor_1]?.[stripOuterParens(cl.claim_1)];
        const c2 = actorFolCoords[cl.actor_2]?.[stripOuterParens(cl.claim_2)];
        if (!c1 || !c2) return;
        const leftBox = c1.colIdx <= c2.colIdx ? c1 : c2;
        const rightBox = c1.colIdx <= c2.colIdx ? c2 : c1;
        const x1 = leftBox.right;
        const y1 = leftBox.y;
        const x2 = rightBox.left;
        const y2 = rightBox.y;
        const midX = (x1 + x2) / 2;
        const midY = (y1 + y2) / 2 + 12 * (cIdx % 2 === 0 ? 1 : -1);
        const arc = document.createElementNS(ns, "path");
        arc.setAttribute("d", `M ${x1} ${y1} Q ${midX} ${midY} ${x2} ${y2}`);
        arc.setAttribute("fill", "none");
        arc.setAttribute("stroke", "#b91c1c");
        arc.setAttribute("stroke-width", "2");
        arc.setAttribute("stroke-dasharray", "5,4");
        svg.appendChild(arc);

        const lbl = document.createElementNS(ns, "text");
        lbl.setAttribute("x", String(midX));
        lbl.setAttribute("y", String(midY - 3));
        lbl.setAttribute("text-anchor", "middle");
        lbl.setAttribute("font-size", "9.5");
        lbl.setAttribute("font-weight", "700");
        lbl.setAttribute("font-family", "monospace");
        lbl.setAttribute("fill", "#b91c1c");
        lbl.textContent = "⚡ CLASH";
        svg.appendChild(lbl);
      });
    }

    wrap.appendChild(svg);
  }

  function renderRootsAndGraph(res) {
    const badges = document.getElementById("run-summary-badges");
    badges.replaceChildren(
      el("span", { className: "badge badge-blue", text: `Total Runtime: ${res.total_runtime_ms} ms` }),
      el("span", {
        className: res.lean_used ? "badge badge-emerald" : "badge badge-neutral",
        text: res.lean_used ? "Lean 4.35.0 Kernel Active" : "Z3 + PySAT RC2 Certified",
      })
    );
    renderEpistemicSVG(res);

    const grid = document.getElementById("abduction-actors-container");
    grid.replaceChildren();

    (res.actors || []).forEach((actor) => {
      const abd = res.abduction_v3_by_actor[actor] || {};
      const v2 = res.abduction_v2_baseline_by_actor[actor] || null;
      const sys = (abd.selected_systems && abd.selected_systems[0]) || null;

      const cardChildren = [
        el("span", { className: "eyebrow", text: `ACTOR · ${actor}` }),
        el("h3", { className: "card-title-sm", text: "Abduced Generative Root System (v3 MaxSAT)" }),
      ];

      if (!sys) {
        cardChildren.push(el("p", { className: "muted-note", text: abd.note || "No consistent axiom system found." }));
      } else {
        cardChildren.push(
          el("div", { className: "badge-row" }, [
            el("span", {
              className: sys.badge.includes("kernel") ? "badge badge-emerald" : "badge badge-blue",
              text: sys.badge,
            }),
            el("span", {
              className: abd.abstained_to_stated ? "badge badge-amber" : "badge badge-emerald",
              text: abd.abstained_to_stated ? "Abstained to Stated Claims" : `${sys.unstated_count} Unstated Root(s) Recovered`,
            }),
          ]),
          el("div", { className: "metric-strip" }, [
            el("div", { className: "metric-box" }, [
              el("span", { className: "metric-label", text: "Derived Share δ" }),
              el("span", { className: "metric-val", text: `${(abd.derived_share_delta * 100).toFixed(1)}%` }),
            ]),
            el("div", { className: "metric-box" }, [
              el("span", { className: "metric-label", text: "MDL Cost J_v3" }),
              el("span", { className: "metric-val", text: sys.cost.toFixed(3) }),
            ]),
            el("div", { className: "metric-box" }, [
              el("span", { className: "metric-label", text: "MaxSAT Time" }),
              el("span", { className: "metric-val", text: `${abd.runtime_ms.toFixed(0)} ms` }),
            ]),
          ])
        );

        sys.axioms.forEach((ax, idx) => {
          const aid = (sys.axiom_ids && sys.axiom_ids[idx]) || "";
          const et = (sys.epistemic_types && sys.epistemic_types[ax]) || "rule";
          const loadVal = (sys.load && sys.load[ax]) ?? 0;
          cardChildren.push(
            el("div", { className: "axiom-list-item" }, [
              el("span", { text: `${aid ? "[" + aid + "] " : ""}${ax}` }),
              el("div", { className: "badge-row" }, [
                el("span", { className: "badge badge-neutral", text: et }),
                el("span", { className: "badge badge-blue", text: `load: ${loadVal}` }),
              ]),
            ])
          );
        });

        if (v2) {
          cardChildren.push(
            el("div", { className: "compare-box" }, [
              el("strong", { text: "v2 Flat-Cost Baseline Comparison: " }),
              el("span", {
                text: `v2 derived share δ = ${(v2.derived_share_delta * 100).toFixed(1)}% (${v2.abstained_to_stated ? "ABSTAINED to raw stated claims" : "active"}), cost = ${v2.best_cost.toFixed(2)}.`,
              }),
            ])
          );
        }

        const leanInsp = buildLeanInspector(sys.lean_source, sys.lean_symbols, sys.badge.includes("kernel"));
        if (leanInsp) cardChildren.push(leanInsp);
      }

      grid.appendChild(el("div", { className: "card" }, cardChildren));
    });
  }

  function renderParetoGrid(gridRes) {
    const wrap = document.getElementById("pareto-grid-container");
    wrap.replaceChildren();
    const actors = Object.keys(gridRes.actors || {});
    if (!actors.length) {
      wrap.appendChild(el("p", { className: "muted-note", text: "No consistent actors available for Pareto sweep." }));
      return;
    }

    const cols = el("div", { className: "two-col-grid" });
    actors.forEach((actor) => {
      const info = gridRes.actors[actor];
      const tbl = el("table", { className: "pareto-table" });
      const theadRow = el("tr", {}, [
        el("th", { text: "λ \\ μ" }),
        ...info.mu_grid.map((mu) => el("th", { text: `μ=${mu.toFixed(2)}` })),
      ]);
      tbl.appendChild(el("thead", {}, [theadRow]));

      const tbody = el("tbody");
      info.lam_grid.forEach((lam) => {
        const tr = el("tr", {}, [el("th", { text: `λ=${lam.toFixed(2)}` })]);
        info.mu_grid.forEach((mu) => {
          const cell = info.cells.find((c) => c.lam === lam && c.mu_derived === mu);
          const pct = cell ? `${Math.round(cell.derived_share_delta * 100)}%` : "—";
          tr.appendChild(
            el("td", {
              className: cell && !cell.abstained ? "pareto-cell-active" : "pareto-cell-abstain",
              title: cell ? `Axioms: ${cell.axiom_ids.join(", ")}` : "",
              text: cell ? `δ=${pct}` : "—",
            })
          );
        });
        tbody.appendChild(tr);
      });
      tbl.appendChild(tbody);

      const stabItems = (info.axiom_stability || []).slice(0, 5).map((s) =>
        el("div", { className: "axiom-list-item mt-2" }, [
          el("span", { text: s.axiom }),
          el("span", { className: "badge badge-emerald", text: `${Math.round(s.survival_rate * 100)}% stable` }),
        ])
      );

      cols.appendChild(
        el("div", { className: "subcard" }, [
          el("strong", { text: `Actor: ${actor} (Sweep Runtime: ${gridRes.runtime_ms} ms)` }),
          tbl,
          el("div", { className: "field-label mt-2", text: "Root Axiom Survival Across μ > 0 Cells:" }),
          ...stabItems,
        ])
      );
    });
    wrap.appendChild(cols);
  }

  function renderCoherenceAndLinks(res) {
    const cohGrid = document.getElementById("coherence-actors-container");
    cohGrid.replaceChildren();

    (res.actors || []).forEach((actor) => {
      const c = res.coherence_by_actor[actor];
      const belEntries = Object.entries(c.belnap_four_valuation || {});
      const belBadges = belEntries.map(([form, bval]) => {
        const cls = bval === "B" ? "badge-crimson" : bval === "T" ? "badge-emerald" : bval === "F" ? "badge-amber" : "badge-neutral";
        return el("span", { className: `badge ${cls}`, text: `${bval}: ${form}` });
      });

      const box = el("div", { className: "subcard" }, [
        el("div", { className: "card-header-flex" }, [
          el("strong", { text: `Actor: ${actor}` }),
          el("span", {
            className: c.order_matters ? "badge badge-purple" : "badge badge-neutral",
            text: c.order_matters ? "Order Sensitivity Active!" : "Order Invariant",
          }),
        ]),
        el("div", { className: "metric-strip" }, [
          el("div", { className: "metric-box" }, [
            el("span", { className: "metric-label", text: "Unordered κ_unord" }),
            el("span", { className: "metric-val", text: c.unordered.kappa.toFixed(3) }),
          ]),
          el("div", { className: "metric-box" }, [
            el("span", { className: "metric-label", text: "Ordered κ_ord" }),
            el("span", { className: "metric-val", text: c.ordered.kappa.toFixed(3) }),
          ]),
          el("div", { className: "metric-box" }, [
            el("span", { className: "metric-label", text: "Forward Ratio γ" }),
            el("span", { className: "metric-val", text: c.ordered.constructive_forward_ratio.toFixed(2) }),
          ]),
        ]),
        c.ordered.explicit_revisions.length
          ? el("p", {
              className: "muted-note",
              text: "AGM Revisions: " + c.ordered.explicit_revisions.map((r) => `${r.at_utterance} retracted [${r.retracted_utterances.join(",")}] → ${r.new_claim}`).join("; "),
            })
          : null,
        c.ordered.discharged_reductios.length
          ? el("p", {
              className: "muted-note",
              text: "Discharged Reductios: " + c.ordered.discharged_reductios.map((d) => `scope ${d.scope} proved ${d.discharged_conclusion}`).join("; "),
            })
          : null,
        c.unordered.minimal_conflicts.length
          ? el("p", {
              className: "muted-note",
              text: "Unordered Minimal Conflicts (MUS): " + c.unordered.minimal_conflicts.map((m) => `{${m.join(", ")}}`).join("; "),
            })
          : null,
        el("div", { className: "field-label mt-2", text: "Belnap FOUR Paraconsistent Valuation (T / F / Both / Neither):" }),
        el("div", { className: "badge-row" }, belBadges),
      ]);
      cohGrid.appendChild(box);
    });

    const dlWrap = document.getElementById("deduction-links-results");
    dlWrap.replaceChildren();
    const dls = res.deduction_links || [];
    if (!dls.length) {
      dlWrap.appendChild(el("p", { className: "muted-note", text: "No deduction links defined in this discourse." }));
      return;
    }

    dls.forEach((dl) => {
      const v = dl.verdict;
      const bCls = v === "valid" ? "badge-emerald" : v === "enthymematic" ? "badge-amber" : v === "circular" ? "badge-purple" : "badge-crimson";
      const children = [
        el("div", { className: "card-header-flex" }, [
          el("strong", { className: "mono-input", text: `${dl.actor}: [${dl.sources.join(", ")}] ⊢ ${dl.target}` }),
          el("span", { className: `badge ${bCls}`, text: v.toUpperCase() + (dl.fallacy ? ` (${dl.fallacy})` : "") }),
        ]),
      ];

      const cm = dl.countermodel || dl.countermodel_without_bridge;
      if (cm) {
        children.push(
          el("pre", {
            className: "code-snippet mt-2",
            text: `Finite Countermodel (domain size ${cm.size}): constants=${JSON.stringify(cm.constants)}, predicates=${JSON.stringify(cm.predicates)}`,
          })
        );
      }

      if (dl.lean_source) {
        const dlLean = buildLeanInspector(dl.lean_source, dl.lean_symbols, dl.badge === "KERNEL-CHECKED");
        if (dlLean) children.push(dlLean);
      }

      const bridges = dl.synthesized_bridges || dl.possible_repairs || [];
      if (bridges.length) {
        const bRow = el("div", { className: "button-row mt-2" });
        bridges.forEach((br) => {
          bRow.appendChild(
            el("button", {
              type: "button",
              className: "btn btn-sm btn-outline",
              text: `+ Add Missing Warrant \`${br.fol}\` & Re-Run`,
              onClick: async () => {
                state.payload.candidates.push({
                  id: "BR_" + (state.payload.candidates.length + 1),
                  actor: dl.actor,
                  fol_text: br.fol,
                  plausibility: 0.85,
                  epistemic_type: "rule",
                  note: "Added from link repair inspector",
                });
                renderCandidates();
                await runAnalysis(false);
                showAlert(`Added warrant ${br.fol} to candidate pool and updated results!`, true);
              },
            })
          );
        });
        children.push(bRow);
      }

      dlWrap.appendChild(el("div", { className: "item-row" }, children));
    });
  }

  function renderCommonGroundAndPSL(res) {
    const cgWrap = document.getElementById("cg-results-container");
    cgWrap.replaceChildren();

    const cg = res.common_ground_v3;
    if (!cg) {
      cgWrap.appendChild(
        el("div", { className: "card" }, [
          el("span", { className: "eyebrow", text: "MULTI-ACTOR COMMON GROUND" }),
          el("p", { className: "muted-note", text: "Add a second actor in the Test Studio to compute 4-Tier Multi-Actor Common Ground and Divergence Regimes." }),
        ])
      );
    } else {
      const regimes = cg.tier4_pragmatic_and_topology.pairwise_divergence_regimes || [];
      regimes.forEach((rg) => {
        cgWrap.appendChild(
          el("div", { className: "regime-banner" }, [
            el("span", { className: "eyebrow", text: `PAIRWISE DIVERGENCE TOPOLOGY · ${rg.actor_1} vs. ${rg.actor_2}` }),
            el("h2", { className: "card-title", text: `Diagnosed Regime: ${rg.regime}` }),
            el("p", {
              className: "muted-note",
              text: `Surface conclusions agree: ${rg.conclusions_agree} | Surface conclusions clash: ${rg.conclusions_clash} | Shared Value Roots: ${rg.shared_value_roots.length} | Shared Empirical Roots: ${rg.shared_empirical_roots.length}`,
            }),
          ])
        );
      });

      const t1Agreed = (cg.tier1_direct.agreed_claims || []).map((a) => a.formula);
      const t1Clashes = (cg.tier1_direct.pairwise_clashes || []).map((c) => `${c.actor_1}: ${c.claim_1}  ⚡  ${c.actor_2}: ${c.claim_2}`);
      const t2Shared = (cg.tier2_deductive.entailed_by_all_root_systems || []).map((x) => x.formula);
      const t3Val = cg.tier3_axiomatic_roots.shared_value_roots || [];
      const t3Emp = cg.tier3_axiomatic_roots.shared_empirical_or_rule_roots || [];
      const t3Schemas = (cg.tier3_axiomatic_roots.anti_unified_structural_schemas || []).map((s) => `${s.schema}  (from ${s.axiom_1} & ${s.axiom_2})`);
      const t4Acc = (cg.tier4_pragmatic_and_topology.pragmatically_accommodated || []).map((p) => `${p.formula} (introduced by ${p.introduced_by} · ${p.badge})`);

      const listOrEmpty = (arr, cls) =>
        arr.length
          ? el("div", { className: "stack-list" }, arr.map((item) => el("div", { className: "axiom-list-item" }, [el("span", { text: item }), el("span", { className: `badge ${cls}`, text: "CERTIFIED" })])))
          : el("p", { className: "muted-note", text: "None detected." });

      cgWrap.appendChild(
        el("div", { className: "two-col-grid" }, [
          el("div", { className: "card" }, [
            el("span", { className: "eyebrow", text: "TIER 1 · DIRECT SURFACE CONSENSUS & CLASHES" }),
            el("h3", { className: "card-title-sm", text: "Explicit Agreements" }),
            listOrEmpty(t1Agreed, "badge-emerald"),
            el("h3", { className: "card-title-sm mt-3", text: "Direct Polarity Clashes (modulo B_ont)" }),
            listOrEmpty(t1Clashes, "badge-crimson"),
          ]),
          el("div", { className: "card" }, [
            el("span", { className: "eyebrow", text: "TIER 3 · DEEP LATENT AXIOMATIC COMMON GROUND" }),
            el("h3", { className: "card-title-sm", text: "Shared Normative / Value Root Axioms" }),
            listOrEmpty(t3Val, "badge-emerald"),
            el("h3", { className: "card-title-sm mt-3", text: "Shared Empirical / Rule Root Axioms" }),
            listOrEmpty(t3Emp, "badge-blue"),
            el("h3", { className: "card-title-sm mt-3", text: "First-Order Anti-Unified Schemas" }),
            listOrEmpty(t3Schemas, "badge-purple"),
          ]),
        ])
      );

      cgWrap.appendChild(
        el("div", { className: "two-col-grid" }, [
          el("div", { className: "card" }, [
            el("span", { className: "eyebrow", text: "TIER 2 · DEDUCTIVE CONSEQUENCE INTERSECTION" }),
            el("h3", { className: "card-title-sm", text: "Entailed by Every Actor's Root System" }),
            listOrEmpty(t2Shared, "badge-blue"),
          ]),
          el("div", { className: "card" }, [
            el("span", { className: "eyebrow", text: "TIER 4 · CONVERSATIONAL ACCOMMODATION" }),
            el("h3", { className: "card-title-sm", text: "Unchallenged Turn-Ordered Presuppositions" }),
            listOrEmpty(t4Acc, "badge-amber"),
          ]),
        ])
      );
    }

    renderParadigmMatrix(res);

    const pslWrap = document.getElementById("psl-results-container");
    pslWrap.replaceChildren();
    if (!res.psl_factor_graph) {
      pslWrap.appendChild(
        el("p", {
          className: "muted-note",
          text: "No PSL model attached yet — click '⚡ Auto-Build PSL & ABA from Current Test' above to synthesize and run continuous credences + defeasible extensions!",
        })
      );
    } else {
      const psl = res.psl_factor_graph;
      const curEv = (state.payload.psl_model && state.payload.psl_model.evidence) || {};

      const bars = Object.entries(psl.credences).map(([atom, val]) => {
        const clampSel = el("select", {
          className: "clamp-select",
          title: "Clamp or release observation evidence for live counterfactual inference",
          onChange: async (e) => {
            if (!state.payload.psl_model) return;
            state.payload.psl_model.evidence = state.payload.psl_model.evidence || {};
            if (e.target.value === "free") {
              delete state.payload.psl_model.evidence[atom];
            } else {
              state.payload.psl_model.evidence[atom] = Number(e.target.value);
            }
            await runAnalysis(false);
          },
        }, [
          ["free", "free (MAP)"],
          ["1", "clamp 1.00"],
          ["0.75", "clamp 0.75"],
          ["0.5", "clamp 0.50"],
          ["0.25", "clamp 0.25"],
          ["0", "clamp 0.00"],
        ].map(([vOpt, lbl]) => {
          const o = el("option", { value: vOpt, text: lbl });
          const cur = curEv[atom];
          if ((cur === undefined && vOpt === "free") || (cur !== undefined && Number(cur) === Number(vOpt))) {
            o.selected = true;
          }
          return o;
        }));

        return el("div", { className: "credence-bar-row" }, [
          el("div", { className: "credence-bar-head" }, [
            el("span", { text: atom + (psl.latent_root_posteriors[atom] !== undefined ? " ★ (latent root)" : "") }),
            el("div", { className: "button-row" }, [
              clampSel,
              el("strong", { text: Number(val).toFixed(3) }),
            ]),
          ]),
          el("div", { className: "credence-track" }, [
            el("div", { className: "credence-fill", style: `width:${Math.round(val * 100)}%` }),
          ]),
        ]);
      });

      const tensions = (psl.rule_tensions || []).slice(0, 4).map((t) =>
        el("div", { className: "axiom-list-item" }, [
          el("span", { text: t.rule }),
          el("span", {
            className: t.violation > 0.05 ? "badge badge-amber" : "badge badge-emerald",
            text: `viol: ${t.violation.toFixed(3)}`,
          }),
        ])
      );

      pslWrap.appendChild(
        el("div", { className: "two-col-grid" }, [
          el("div", { className: "subcard" }, [
            el("strong", { text: `PSL Continuous Credence MAP State (Coherence: ${psl.continuous_coherence})` }),
            el("div", { className: "mt-2" }, bars),
          ]),
          el("div", { className: "subcard" }, [
            el("strong", { text: "Soft Rule Tensions (Lukasiewicz Hinge Potentials)" }),
            el("div", { className: "mt-2" }, tensions),
          ]),
        ])
      );
    }

    const abaWrap = document.getElementById("aba-results-container");
    abaWrap.replaceChildren();
    if (res.aba_grounded) {
      const aba = res.aba_grounded;
      abaWrap.appendChild(
        el("div", { className: "subcard" }, [
          el("span", { className: "eyebrow", text: "STRUCTURED ASSUMPTION-BASED ARGUMENTATION (ABA · GROUNDED SKEPTICAL EXTENSION)" }),
          el("div", { className: "three-col-grid mt-2" }, [
            el("div", {}, [
              el("span", { className: "field-label", text: "Grounded (Accepted) Assumptions" }),
              el("div", { className: "badge-row" },
                aba.grounded_assumptions.length
                  ? aba.grounded_assumptions.map((a) => el("span", { className: "badge badge-emerald", text: a }))
                  : [el("span", { className: "muted-note", text: "None" })]
              ),
            ]),
            el("div", {}, [
              el("span", { className: "field-label", text: "Defeated Assumptions" }),
              el("div", { className: "badge-row" },
                aba.defeated_assumptions.length
                  ? aba.defeated_assumptions.map((a) => el("span", { className: "badge badge-crimson", text: a }))
                  : [el("span", { className: "muted-note", text: "None" })]
              ),
            ]),
            el("div", {}, [
              el("span", { className: "field-label", text: "Grounded Defeasible Conclusions" }),
              el("div", { className: "badge-row" },
                aba.grounded_conclusions.length
                  ? aba.grounded_conclusions.map((c) => el("span", { className: "badge badge-blue", text: c }))
                  : [el("span", { className: "muted-note", text: "None" })]
              ),
            ]),
          ]),
        ])
      );
    }
  }

  function renderParadigmMatrix(res) {
    const pmWrap = document.getElementById("paradigm-matrix-container");
    if (!pmWrap) return;
    pmWrap.replaceChildren();

    const cohs = Object.values(res.coherence_by_actor || {});
    const minUnord = cohs.length ? Math.min(...cohs.map((c) => c.unordered.kappa)) : 1.0;
    const minOrd = cohs.length ? Math.min(...cohs.map((c) => c.ordered.kappa)) : 1.0;
    const orderActive = cohs.some((c) => c.order_matters);
    const bothCount = cohs.reduce(
      (s, c) => s + Object.values(c.belnap_four_valuation || {}).filter((v) => v === "B").length,
      0
    );

    const dls = res.deduction_links || [];
    const validCnt = dls.filter((d) => d.verdict === "valid").length;
    const enthCnt = dls.filter((d) => d.verdict === "enthymematic").length;
    const fallCnt = dls.filter((d) => d.verdict === "fallacious").length;

    const abds = Object.values(res.abduction_v3_by_actor || {}).filter(
      (a) => a.selected_systems && a.selected_systems.length
    );
    const v2s = Object.values(res.abduction_v2_baseline_by_actor || {});
    const meanV3 = abds.length
      ? ((abds.reduce((s, a) => s + (a.derived_share_delta || 0), 0) / abds.length) * 100).toFixed(1)
      : "0.0";
    const meanV2 = v2s.length
      ? ((v2s.reduce((s, a) => s + (a.derived_share_delta || 0), 0) / v2s.length) * 100).toFixed(1)
      : "0.0";
    const unstatedTotal = abds.reduce((s, a) => s + (a.selected_systems[0].unstated_count || 0), 0);
    const regimeTxt =
      res.common_ground_v3?.tier4_pragmatic_and_topology?.pairwise_divergence_regimes?.[0]?.regime ||
      "Single-Actor Discourse";

    const psl = res.psl_factor_graph;
    const aba = res.aba_grounded;
    const leanCheckedActors = abds.filter((a) => a.selected_systems[0].badge.includes("kernel")).length;
    const leanCheckedLinks = dls.filter((d) => d.badge === "KERNEL-CHECKED").length;

    const rows = [
      {
        paradigm: "1. Classical First-Order Logic (Z3 + Glucose4)",
        badge: minUnord >= 0.999 ? ["SATISFIABLE", "badge-emerald"] : ["UNORDERED CONFLICT", "badge-amber"],
        verdict: `min κ_unord = ${minUnord.toFixed(3)} · Links: ${validCnt} valid, ${enthCnt} enthymematic, ${fallCnt} fallacious (finite countermodels)`,
        tradeoff: "Exact quantifier validity & countermodels; explodes (UNSAT) on unrevised contradictions or ceteris paribus exceptions.",
      },
      {
        paradigm: "2. Ordered SDRT + AGM + Belnap FOUR ({T, F, B, N})",
        badge: orderActive
          ? ["ORDER RESOLVES CONFLICT", "badge-purple"]
          : bothCount > 0
            ? [`ISOLATED B (${bothCount} claims)`, "badge-crimson"]
            : ["COHERENT (T)", "badge-emerald"],
        verdict: `min κ_ord = ${minOrd.toFixed(3)} · Order sensitivity: ${orderActive ? "ACTIVE (reductio/revision)" : "invariant"} · Belnap 'Both' atoms: ${bothCount}`,
        tradeoff: "Prevents ex falso explosion and tracks temporal self-correction; does not rank unstated root hypotheses.",
      },
      {
        paradigm: "3. Two-Part Generative MDL (PySAT RC2 MaxSAT)",
        badge: unstatedTotal > 0 ? [`${unstatedTotal} ROOT(S) RECOVERED`, "badge-blue"] : ["STATED BASIS", "badge-neutral"],
        verdict: `Mean derived share δ_v3 = ${meanV3}% (vs. v2 flat δ = ${meanV2}%) · Regime: ${regimeTxt}`,
        tradeoff: "Eliminates AUDIT-3 abstention collapse and recovers shared normative axioms in milliseconds; binary truth values.",
      },
      {
        paradigm: "4. Continuous PSL (Hinge MRF) & Structured ABA",
        badge: psl ? [`COHERENCE ${psl.continuous_coherence}`, "badge-emerald"] : ["READY TO SYNTHESIZE", "badge-neutral"],
        verdict: psl
          ? `PSL continuous coherence = ${psl.continuous_coherence} · ABA grounded: ${aba ? aba.grounded_assumptions.length : 0} accepted, ${aba ? aba.defeated_assumptions.length : 0} defeated`
          : "Click '⚡ Auto-Build PSL & ABA from Current Test' below to compute graded credences & defeasible extensions.",
        tradeoff: "Handles graded plausibility, ceteris paribus rules, and undercutting exceptions smoothly; no universal quantifier proofs.",
      },
      {
        paradigm: "5. Lean 4.35.0 Kernel (CIC + grind)",
        badge:
          res.lean_used || leanCheckedActors > 0
            ? ["KERNEL-CERTIFIED", "badge-emerald"]
            : ["AST .lean GENERATED", "badge-blue"],
        verdict:
          res.lean_used || leanCheckedActors > 0
            ? `${leanCheckedActors}/${abds.length} actor root systems & ${leanCheckedLinks}/${validCnt} valid links kernel-checked (#print axioms audited)`
            : `Generated self-contained Lean 4.35 proof scripts for ${abds.length} actor system(s) (enable Lean toggle in Studio to kernel-compile live)`,
        tradeoff: "Zero-trust machine-checked deductive certainty & modal expressivity; relies on MaxSAT/PSL for candidate search.",
      },
    ];

    const tbody = el(
      "tbody",
      {},
      rows.map((r) =>
        el("tr", {}, [
          el("td", {}, [el("strong", { text: r.paradigm })]),
          el("td", {}, [el("span", { className: `badge ${r.badge[1]}`, text: r.badge[0] })]),
          el("td", { text: r.verdict }),
          el("td", { className: "muted-note", text: r.tradeoff }),
        ])
      )
    );

    const tbl = el("table", { className: "paradigm-table" }, [
      el("thead", {}, [
        el("tr", {}, [
          el("th", { text: "Reasoning Paradigm" }),
          el("th", { text: "Live Status" }),
          el("th", { text: "Active Experiment Verdict" }),
          el("th", { text: "Research Strength & Limitation" }),
        ]),
      ]),
      tbody,
    ]);

    pmWrap.appendChild(
      el("div", { className: "card" }, [
        el("span", { className: "eyebrow", text: "5-PARADIGM COMPARATIVE EVALUATION MATRIX (SNEA ARCHITECTURE)" }),
        el("h2", { className: "card-title-sm", text: "How Classical FOL, Paraconsistent Logic, MaxSAT MDL, PSL/ABA & Lean 4 Judge This Discourse" }),
        el("div", { className: "paradigm-table-wrap" }, [tbl]),
      ])
    );
  }

  function evaluateChallengeScorecard(res) {
    const box = document.getElementById("challenge-scorecard");
    box.replaceChildren();
    box.classList.remove("hidden");

    const predReg = document.getElementById("pred-regime").value;
    const predOrd = document.getElementById("pred-order").value;

    let actualRegCode = "IV";
    let actualRegFull = "Single-Actor / Paraconsistent / Regime IV";
    if (res.common_ground_v3 && res.common_ground_v3.tier4_pragmatic_and_topology.pairwise_divergence_regimes.length) {
      actualRegFull = res.common_ground_v3.tier4_pragmatic_and_topology.pairwise_divergence_regimes[0].regime;
      if (actualRegFull.startsWith("III_")) actualRegCode = "III";
      else if (actualRegFull.startsWith("II_")) actualRegCode = "II";
      else if (actualRegFull.startsWith("I_")) actualRegCode = "I";
      else actualRegCode = "IV";
    }

    const anyOrderMatters = Object.values(res.coherence_by_actor || {}).some((c) => c.order_matters);
    const actualOrdCode = anyOrderMatters ? "matters" : "invariant";

    const regMatch = predReg === actualRegCode;
    const ordMatch = predOrd === actualOrdCode;
    const score = (regMatch ? 1 : 0) + (ordMatch ? 1 : 0);

    box.appendChild(
      el("div", { className: "card-header-flex" }, [
        el("strong", { text: `Blind Prediction Score: ${score} / 2 Matched Formal Verification` }),
        el("span", {
          className: score === 2 ? "badge badge-emerald" : "badge badge-amber",
          text: score === 2 ? "EXACT INTUITION MATCH" : "INTERESTING DIVERGENCE — INSPECT TABS 2–4!",
        }),
      ])
    );
    box.appendChild(
      el("p", {
        className: "muted-note",
        text: `1) Common Ground Regime: You predicted Regime ${predReg} → Engine certified ${actualRegFull} (${regMatch ? "✓ Match" : "✗ Diverged"}).  ` +
              `2) Discourse Order Sensitivity: You predicted ${predOrd} → Engine certified ${actualOrdCode} (${ordMatch ? "✓ Match" : "✗ Diverged"}).`,
      })
    );
  }

  function encodePermalink() {
    const json = JSON.stringify(cleanExportPayload());
    const encoded = btoa(unescape(encodeURIComponent(json)));
    const url = `${window.location.origin}${window.location.pathname}#case=${encoded}`;
    window.history.replaceState(null, "", `#case=${encoded}`);
    const out = document.getElementById("permalink-output");
    out.value = url;
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(url).catch(() => {});
    }
    showAlert("Shareable permalink generated and copied!", true);
  }

  function downloadBlob(filename, content, mime) {
    const blob = new Blob([content], { type: mime });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
  }

  function buildSubmissionBundle() {
    const title = document.getElementById("contrib-title").value.trim() || "Untitled Community Test Case";
    const author = document.getElementById("contrib-author").value.trim() || "anonymous";
    const category = document.getElementById("contrib-category").value;
    const notes = document.getElementById("contrib-notes").value.trim();

    return {
      schema: "common-ground-community-benchmark-v1",
      title,
      contributor: author,
      category,
      notes,
      submitted_at: new Date().toISOString(),
      payload: cleanExportPayload(),
      observed_summary: state.lastResult ? {
        actors: state.lastResult.actors,
        abduction_delta: Object.fromEntries(
          Object.entries(state.lastResult.abduction_v3_by_actor || {}).map(([k, v]) => [k, v.derived_share_delta])
        ),
      } : null,
    };
  }

  function buildMarkdownReport() {
    const r = state.lastResult;
    const lines = [
      "# Common Ground Lab (v3.1) — Experimental Benchmark Report",
      "",
      `Generated: ${new Date().toISOString()}`,
      "",
      "> Guarantee: Conditional deductions & model-checked non-entailments only; certifies deductions, not truth.",
      "",
      "## Actors",
      (r ? r.actors.map((a) => `- \`${a}\``).join("\n") : "- (run analysis first)"),
      "",
      "## Utterances",
      ...state.payload.utterances.map((u) => `- **${u.id}** (\`${u.actor}\`, #${u.order}, ${u.epistemic_type}): "${u.text}" → \`${u.fol_text || "pending"}\``),
    ];
    if (r && r.common_ground_v3) {
      const regs = r.common_ground_v3.tier4_pragmatic_and_topology.pairwise_divergence_regimes || [];
      lines.push("", "## Multi-Actor Common Ground Summary");
      regs.forEach((rg) => {
        lines.push(`- **${rg.actor_1} vs ${rg.actor_2}**: \`${rg.regime}\``);
      });
    }
    return lines.join("\n");
  }

  async function refreshCommunityList() {
    const commRes = await apiGet("/api/community-benchmarks");
    state.communityBenchmarks = commRes.benchmarks || [];
    renderCommunityBenchmarks();
  }

  async function init() {
    document.querySelectorAll(".tab-btn").forEach((btn) => {
      btn.addEventListener("click", () => switchTab(btn.dataset.tab));
    });

    document.querySelectorAll(".sym-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const sym = btn.dataset.sym;
        const inp = state.lastFocusedFormulaInput;
        if (!inp) return;
        const start = inp.selectionStart ?? inp.value.length;
        const end = inp.selectionEnd ?? inp.value.length;
        inp.value = inp.value.slice(0, start) + sym + inp.value.slice(end);
        inp.dispatchEvent(new Event("input"));
        inp.focus();
        const cursor = sym.endsWith("()") ? start + sym.length - 1 : start + sym.length;
        inp.setSelectionRange(cursor, cursor);
      });
    });

    document.getElementById("cfg-lam").addEventListener("input", (e) => {
      markDirty();
      document.getElementById("lbl-lam").textContent = Number(e.target.value).toFixed(2);
    });
    document.getElementById("cfg-mu").addEventListener("input", (e) => {
      markDirty();
      document.getElementById("lbl-mu").textContent = Number(e.target.value).toFixed(2);
    });
    document.getElementById("cfg-mode").addEventListener("change", markDirty);
    document.getElementById("cfg-lean").addEventListener("change", markDirty);

    document.getElementById("btn-new-blank").addEventListener("click", () => {
      clearAlert();
      loadPayload({
        config: { lam: 0.25, mu_derived: 0.40, charge_mode: "linear", sharing_discount: 0.65, use_lean: false },
        ontological_bridges: [],
        scopes: [{ id: "root", kind: "root", parent: null, head_fol: null }],
        utterances: [
          { id: "u1", actor: "actor_a", order: 1, text: "Open-source benchmarks accelerate reproducible science.", fol_text: "AcceleratesScience(openBenchmarks)", attitude: "endorse", epistemic_type: "empirical", scope: "root", is_derived_claim: false, is_focal_conclusion: false },
          { id: "u2", actor: "actor_a", order: 2, text: "Therefore research labs should publish open benchmarks.", fol_text: "ShouldPublish(openBenchmarks)", attitude: "endorse", epistemic_type: "value", scope: "root", is_derived_claim: true, is_focal_conclusion: true },
        ],
        links: [{ source_ids: ["u1"], target_id: "u2", kind: "deduce" }],
        candidates: [],
        psl_model: null,
        aba_model: null,
      }, null, null);
      switchTab("studio");
    });

    document.getElementById("input-import-json").addEventListener("change", async (e) => {
      const file = e.target.files && e.target.files[0];
      if (!file) return;
      try {
        const txt = await file.text();
        const parsed = JSON.parse(txt);
        loadPayload(parsed.payload || parsed, null, null);
        showAlert(`Imported test case from ${file.name}.`, true);
        await runAnalysis(true);
      } catch (err) {
        showAlert("Invalid JSON file: " + err.message, false);
      }
    });

    document.getElementById("btn-add-utterance").addEventListener("click", () => {
      const nextIdx = state.payload.utterances.length + 1;
      state.payload.utterances.push({
        id: "u" + nextIdx,
        actor: state.payload.utterances[0]?.actor || "actor_a",
        order: nextIdx,
        text: "",
        fol_text: "",
        attitude: "endorse",
        epistemic_type: "empirical",
        scope: "root",
        is_derived_claim: false,
        is_focal_conclusion: false,
      });
      renderStudio();
    });

    document.getElementById("btn-reverse-order").addEventListener("click", async () => {
      state.payload.utterances.reverse();
      state.payload.utterances.forEach((u, i) => { u.order = i + 1; });
      renderUtterances();
      await runAnalysis(false);
      showAlert("Utterance order reversed and re-analyzed — check Tab 3 (Coherence) to inspect order effects!", true);
    });

    document.getElementById("btn-add-link").addEventListener("click", () => {
      state.payload.links.push({ source_ids: ["u1"], target_id: "u2", kind: "deduce" });
      renderLinks();
    });

    document.getElementById("btn-add-bridge").addEventListener("click", () => {
      state.payload.ontological_bridges.push("");
      renderBridgesAndScopes();
    });

    document.getElementById("btn-add-scope").addEventListener("click", () => {
      const sid = "sup_" + state.payload.scopes.length;
      state.payload.scopes.push({ id: sid, kind: "reductio", parent: "root", head_fol: "" });
      renderStudio();
    });

    document.getElementById("btn-add-candidate").addEventListener("click", () => {
      const cid = "C" + (state.payload.candidates.length + 1);
      state.payload.candidates.push({ id: cid, actor: "*", fol_text: "", plausibility: 0.85, epistemic_type: "value", note: "" });
      renderCandidates();
    });

    document.getElementById("btn-auto-synthesize").addEventListener("click", async () => {
      clearAlert();
      const res = await apiPost("/api/synthesize-bridges", cleanExportPayload());
      if (!res.ok) {
        showAlert(res.error || "Could not synthesize bridges.", false);
        return;
      }
      if (!res.synthesized_candidates.length) {
        showAlert("All deduction links are already valid or have no new non-trivial bridges to synthesize.", true);
        return;
      }
      res.synthesized_candidates.forEach((sc) => state.payload.candidates.push(sc));
      renderCandidates();
      showAlert(`Synthesized ${res.synthesized_candidates.length} candidate bridge axiom(s) via Hitchcock universalization!`, true);
    });

    document.getElementById("btn-auto-psl").addEventListener("click", async () => {
      clearAlert();
      const res = await apiPost("/api/auto-psl", cleanExportPayload());
      if (!res.ok) {
        showAlert(res.error || "Could not synthesize PSL/ABA models.", false);
        return;
      }
      state.payload.psl_model = res.psl_model;
      state.payload.aba_model = res.aba_model;
      markDirty();
      await runAnalysis(false);
      switchTab("commonground");
      showAlert("Synthesized PSL Factor Graph & Structured ABA Framework from current discourse!", true);
    });

    document.getElementById("btn-run-pareto").addEventListener("click", async () => {
      const btn = document.getElementById("btn-run-pareto");
      btn.disabled = true;
      btn.textContent = "Computing 16 MaxSAT Cells…";
      try {
        const res = await apiPost("/api/pareto-grid", cleanExportPayload());
        if (!res.ok) {
          showAlert(res.error || "Pareto sweep failed.", false);
          return;
        }
        renderParetoGrid(res);
      } finally {
        btn.disabled = false;
        btn.textContent = "📊 Run 4×4 (λ, μ) Robustness Sweep";
      }
    });

    document.getElementById("btn-run-challenge").addEventListener("click", async () => {
      const res = await runAnalysis(false);
      if (res) {
        evaluateChallengeScorecard(res);
      }
    });

    document.getElementById("btn-parse-offline").addEventListener("click", async () => {
      const raw = document.getElementById("raw-dialogue-input").value;
      const res = await apiPost("/api/heuristic-split", { raw_text: raw });
      if (!res.ok) {
        showAlert(res.error || "Could not parse text.", false);
        return;
      }
      loadPayload({
        config: state.payload.config,
        ontological_bridges: res.ontological_bridges || [],
        scopes: [{ id: "root", kind: "root", parent: null, head_fol: null }],
        utterances: res.utterances,
        links: res.links,
        candidates: [],
        psl_model: null,
        aba_model: null,
      }, null, null);
      showAlert(`Smart-parsed ${res.utterances.length} utterances with polarity/universal alignment! Click '⚡ Auto-Synthesize Enthymeme Bridges' or '▶ Run Analysis'.`, true);
    });

    document.getElementById("btn-draft-llm").addEventListener("click", async () => {
      const raw = document.getElementById("raw-dialogue-input").value;
      const base_url = document.getElementById("llm-base-url").value;
      const model = document.getElementById("llm-model").value;
      const api_key = document.getElementById("llm-api-key").value;
      const res = await apiPost("/api/llm-draft", { raw_text: raw, base_url, model, api_key });
      if (!res.ok) {
        showAlert((res.kind === "provider_outage" ? "Provider outage (not scored): " : "") + (res.error || "Draft failed"), false);
        return;
      }
      const d = res.draft;
      loadPayload({
        config: state.payload.config,
        ontological_bridges: d.ontological_bridges || [],
        scopes: [{ id: "root", kind: "root", parent: null, head_fol: null }],
        utterances: d.utterances || [],
        links: d.links || [],
        candidates: d.candidates || [],
        psl_model: null,
        aba_model: null,
      }, null, null);
      showAlert("LLM draft loaded into Studio for human review. Verify formulas and click Run!", true);
    });

    document.getElementById("btn-run-header").addEventListener("click", () => runAnalysis(true));
    document.getElementById("btn-run-studio").addEventListener("click", () => runAnalysis(true));

    document.getElementById("btn-copy-permalink").addEventListener("click", encodePermalink);
    document.getElementById("btn-export-case-json").addEventListener("click", () => {
      downloadBlob(
        "common-ground-lab-case.json",
        JSON.stringify({ schema: "common-ground-v3-lab-case", exported_at: new Date().toISOString(), payload: cleanExportPayload(), result: state.lastResult }, null, 2),
        "application/json"
      );
    });
    document.getElementById("btn-export-report-md").addEventListener("click", () => {
      downloadBlob("common-ground-lab-report.md", buildMarkdownReport(), "text/markdown");
    });

    document.getElementById("btn-generate-submission").addEventListener("click", () => {
      const bundle = buildSubmissionBundle();
      const pretty = JSON.stringify(bundle, null, 2);
      document.getElementById("contrib-preview").value = pretty;

      const ghTitle = encodeURIComponent(`[Community Benchmark] ${bundle.title}`);
      const ghBody = encodeURIComponent(
        `### Community Benchmark Submission\n\n` +
        `- **Contributor**: ${bundle.contributor}\n` +
        `- **Phenomenon**: \`${bundle.category}\`\n\n` +
        `#### Observation / Expected Behavior\n${bundle.notes || "(see JSON)"}\n\n` +
        `#### Reproducible Payload (\`Common Ground Lab v3.3\`)\n\`\`\`json\n${pretty.slice(0, 5500)}\n\`\`\`\n`
      );
      const ghLink = document.getElementById("link-github-issue");
      ghLink.href = `https://github.com/ysmouhib/common-ground/issues/new?title=${ghTitle}&body=${ghBody}`;
      ghLink.classList.remove("hidden");
    });

    document.getElementById("btn-save-local-bench").addEventListener("click", async () => {
      const bundle = buildSubmissionBundle();
      document.getElementById("contrib-preview").value = JSON.stringify(bundle, null, 2);
      const res = await apiPost("/api/save-local-benchmark", bundle);
      if (!res.ok) {
        showAlert(res.error || "Could not save local benchmark.", false);
        return;
      }
      await refreshCommunityList();
      showAlert(`Saved to community-benchmarks/${res.filename} and added to the Community Benchmarks gallery above!`, true);
    });

    try {
      let backendOk = false;
      try {
        const [status, presetRes, commRes] = await Promise.all([
          apiGet("/api/status"),
          apiGet("/api/presets"),
          apiGet("/api/community-benchmarks"),
        ]);
        state.staticMode = false;
        backendOk = true;
        document.getElementById("runtime-status-text").textContent =
          `Engine ${status.engine_version} · Z3 + PySAT RC2 + PSL/ABA · Lean 4.35: ${status.lean_available ? "READY" : "Solver-Only"}`;
        state.presets = presetRes.presets || [];
        state.communityBenchmarks = commRes.benchmarks || [];
      } catch (_apiErr) {
        // Fallback seamlessly to Static GitHub Pages / Browser Engine mode!
        state.staticMode = true;
        const [presetRes, commRes, snapRes] = await Promise.all([
          apiGet("./presets.json"),
          apiGet("./community_benchmarks.json"),
          apiGet("./certified_snapshots.json"),
        ]);
        state.presets = presetRes.presets || [];
        state.communityBenchmarks = commRes.benchmarks || [];
        state.snapshotsById = snapRes.by_id || {};
        document.getElementById("runtime-status-text").textContent =
          `Static Web Mode · Pre-Certified Lean 4.35 Snapshots + In-Browser Herbrand/PSL Engine`;
        backendOk = true;
      }

      if (backendOk) {
        if (window.location.hash.startsWith("#case=")) {
          try {
            const rawJson = decodeURIComponent(escape(atob(window.location.hash.slice(6))));
            loadPayload(JSON.parse(rawJson), null, null);
            await runAnalysis(true);
            return;
          } catch (_e) {
            // fall back to first preset
          }
        }

        if (state.presets.length) {
          loadPayload(state.presets[0], state.presets[0].id, null);
          await runAnalysis(false);
        }
      }
    } catch (err) {
      document.getElementById("runtime-status-text").textContent = "Engine offline";
      showAlert("Could not initialize Common Ground Lab: " + err.message, false);
    }
  }

  document.addEventListener("DOMContentLoaded", init);
})();
