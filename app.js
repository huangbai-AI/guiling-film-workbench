(function () {
  const DATA = window.STORYBOARD_DATA;
  const DATA_VERSION = (DATA.meta && DATA.meta.dataVersion) || "v4_simple_markup";
  const STORAGE_KEY = `guiling_simple_markup_${DATA_VERSION}`;

  let state = {
    dataVersion: DATA_VERSION,
    shots: {} // { [id]: { line, desc, prompt, duration, status: "pending"|"approved"|"revision", comment: "" } }
  };

  // Expanded fine prompts (all collapsed by default!)
  const expandedPrompts = new Set();
  let currentScene = "all";
  let currentFilter = "all";
  let currentLightboxId = null;

  function initDefaults() {
    DATA.shots.forEach((s) => {
      if (!state.shots[s.id]) {
        state.shots[s.id] = {
          line: s.line || "",
          desc: s.desc || "",
          prompt: s.prompt || "",
          duration: s.duration || 2.0,
          status: "pending",
          comment: ""
        };
      }
    });
  }

  function isShotEdited(s) {
    const st = state.shots[s.id];
    if (!st) return false;
    return (
      st.line !== (s.line || "") ||
      st.desc !== (s.desc || "") ||
      st.prompt !== (s.prompt || "") ||
      Number(st.duration) !== Number(s.duration) ||
      (st.comment || "").trim().length > 0
    );
  }

  let saveTimer = null;
  function saveState() {
    const badge = document.getElementById("save-status");
    if (badge) {
      badge.textContent = "● 保存中...";
      badge.style.color = "#f5c451";
    }
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
    } catch (e) {}

    clearTimeout(saveTimer);
    saveTimer = setTimeout(async () => {
      try {
        const res = await fetch("/api/state", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            updatedAt: new Date().toISOString(),
            state
          })
        });
        if (res.ok && badge) {
          badge.textContent = "● 已自动保存";
          badge.style.color = "#38c172";
        }
      } catch (e) {
        if (badge) {
          badge.textContent = "● 已存浏览器";
          badge.style.color = "#38c172";
        }
      }
    }, 240);
  }

  async function loadState() {
    try {
      const res = await fetch("/api/state");
      if (res.ok) {
        const disk = await res.json();
        if (disk && disk.state && disk.state.dataVersion === DATA_VERSION) {
          state = Object.assign(state, disk.state);
          initDefaults();
          return;
        }
      }
    } catch (e) {}

    try {
      const cached = localStorage.getItem(STORAGE_KEY);
      if (cached) {
        const parsed = JSON.parse(cached);
        if (parsed && parsed.dataVersion === DATA_VERSION) {
          state = Object.assign(state, parsed);
        }
      }
    } catch (e) {}
    initDefaults();
  }

  function escapeHtml(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;");
  }

  function autoResize(el) {
    if (!el) return;
    el.style.height = "auto";
    el.style.height = Math.max(el.scrollHeight + 2, 74) + "px";
  }

  function getImgSrc(id) {
    const s = DATA.shots.find((x) => x.id === id);
    if (s && s.img) return s.img;
    return `assets/frames_fine/fshot_${String(id).padStart(3, "0")}.jpg`;
  }

  function populateSceneFilter() {
    const sel = document.getElementById("scene-filter");
    const seen = new Set();
    DATA.shots.forEach((s) => {
      const code = s.sceneCode || (s.act || "").split("｜")[0].trim();
      if (code && !seen.has(code)) {
        seen.add(code);
        const opt = document.createElement("option");
        opt.value = code;
        opt.textContent = s.act || code;
        sel.appendChild(opt);
      }
    });
  }

  function updateCounters() {
    let rev = 0;
    let approved = 0;
    let edited = 0;
    DATA.shots.forEach((s) => {
      const st = state.shots[s.id];
      if (st.status === "revision") rev++;
      if (st.status === "approved") approved++;
      if (isShotEdited(s)) edited++;
    });
    document.getElementById("cnt-rev").textContent = rev;
    document.getElementById("cnt-edited").textContent = edited;
    document.getElementById("meta-stats").textContent =
      `共 ${DATA.shots.length} 镜 · 通过 ${approved} · 待改 ${rev} · 有修改/备注 ${edited}`;
  }

  function getVisibleShots() {
    return DATA.shots.filter((s) => {
      const st = state.shots[s.id];
      const code = s.sceneCode || (s.act || "").split("｜")[0].trim();
      if (currentScene !== "all" && code !== currentScene) return false;
      if (currentFilter === "revision") return st.status === "revision";
      if (currentFilter === "edited") return isShotEdited(s);
      if (currentFilter === "pending") return st.status === "pending";
      return true;
    });
  }

  function renderPromptCell(s, st) {
    const isExp = expandedPrompts.has(s.id);
    const changed = st.prompt !== (s.prompt || "");
    const assetsText = (s.assets || []).join(" ");
    const charLen = (st.prompt || "").length;

    if (!isExp) {
      return `
        <div class="prompt-collapsed-bar">
          <div class="prompt-actions">
            <button class="btn-toggle-prompt" data-toggle-prompt="${s.id}">▸ 展开精细提示词</button>
            <button class="btn-mini" data-copy-prompt="${s.id}">复制</button>
          </div>
          <div class="prompt-meta">
            已收起 · ${charLen} 字${assetsText ? ` · ${escapeHtml(assetsText)}` : ""}${changed ? ' · <span style="color:var(--gold)">已修改</span>' : ""}
          </div>
        </div>
      `;
    }

    return `
      <div class="prompt-expanded-box">
        <div class="prompt-actions">
          <button class="btn-toggle-prompt" data-toggle-prompt="${s.id}">▾ 收起提示词</button>
          <div style="display:flex; gap:6px; align-items:center;">
            ${changed ? '<span class="edited-dot">已改</span>' : ""}
            <button class="btn-mini" data-copy-prompt="${s.id}">复制</button>
          </div>
        </div>
        <textarea class="cell-textarea prompt-textarea ${changed ? "is-changed" : ""}" data-field="prompt" data-id="${s.id}" placeholder="精细视频生成提示词...">${escapeHtml(st.prompt)}</textarea>
      </div>
    `;
  }

  function renderTable() {
    updateCounters();
    const list = document.getElementById("storyboard-list");
    const shots = getVisibleShots();

    if (shots.length === 0) {
      list.innerHTML = `<div class="empty-state">当前筛选条件下没有分镜</div>`;
      return;
    }

    let lastAct = "";
    const html = [];

    shots.forEach((s) => {
      const st = state.shots[s.id];
      if (s.act && s.act !== lastAct) {
        lastAct = s.act;
        const scShots = shots.filter((x) => x.act === s.act);
        const scDur = Math.round(scShots.reduce((acc, x) => acc + Number(state.shots[x.id].duration || 0), 0) * 10) / 10;
        html.push(`
          <div class="scene-divider">
            <span>${escapeHtml(s.act)}</span>
            <span class="sc-sub">${scShots.length} 镜 · 约 ${scDur}s</span>
          </div>
        `);
      }

      const lineChanged = st.line !== (s.line || "");
      const descChanged = st.desc !== (s.desc || "");
      const commentFilled = (st.comment || "").trim().length > 0;
      const rowCls = st.status === "revision" ? "is-revision" : st.status === "approved" ? "is-approved" : "";
      const numStr = String(s.id).padStart(3, "0");

      html.push(`
        <div class="shot-row ${rowCls}" data-row="${s.id}">
          <!-- 第一列：截图 -->
          <div class="col-thumb">
            <div class="thumb-box" data-zoom="${s.id}">
              <img src="${getImgSrc(s.id)}" alt="镜 ${numStr}" loading="lazy" />
              <span class="shot-num-tag">#${numStr}</span>
              <span class="shot-dur-tag">${Number(st.duration).toFixed(1)}s</span>
            </div>
          </div>

          <!-- 第二列：台词 -->
          <div class="col-line">
            <div class="field-head">
              <span style="font-size:11.5px; color:var(--text-dim);">台词 / 旁白</span>
              ${lineChanged ? '<span class="edited-dot">已改</span>' : ""}
            </div>
            <textarea class="cell-textarea line-textarea ${lineChanged ? "is-changed" : ""}" data-field="line" data-id="${s.id}" placeholder="（无台词，点击可直接补写）">${escapeHtml(st.line)}</textarea>
          </div>

          <!-- 第三列：画面描述 -->
          <div class="col-desc">
            <div class="field-head">
              <span style="font-size:11.5px; color:var(--text-dim);">画面描述</span>
              ${descChanged ? '<span class="edited-dot">已改</span>' : ""}
            </div>
            <textarea class="cell-textarea desc-textarea ${descChanged ? "is-changed" : ""}" data-field="desc" data-id="${s.id}" placeholder="简洁描述画面主体、动作与景别...">${escapeHtml(st.desc)}</textarea>
          </div>

          <!-- 第四列：更精细的提示词（默认收起） -->
          <div class="col-prompt" id="prompt-cell-${s.id}">
            ${renderPromptCell(s, st)}
          </div>

          <!-- 第五列：备注 / 批改 -->
          <div class="col-note">
            <div class="status-bar">
              <button class="status-btn ${st.status === "approved" ? "active-approved" : ""}" data-status="approved" data-id="${s.id}">✓ 通过</button>
              <button class="status-btn ${st.status === "revision" ? "active-revision" : ""}" data-status="revision" data-id="${s.id}">✎ 待改</button>
              <label class="dur-inline" title="单镜时长（秒）">
                <input type="number" step="0.1" min="0.2" max="20" value="${Number(st.duration)}" data-field="duration" data-id="${s.id}" />s
              </label>
            </div>
            ${s.noteHint ? `<div class="note-hint">参考：${escapeHtml(s.noteHint)}</div>` : ""}
            <textarea class="cell-textarea comment-textarea ${commentFilled ? "is-changed" : ""}" data-field="comment" data-id="${s.id}" placeholder="写批改备注（如：换景别、删台词、改情绪...）">${escapeHtml(st.comment)}</textarea>
          </div>
        </div>
      `);
    });

    list.innerHTML = html.join("");
    list.querySelectorAll("textarea.cell-textarea").forEach(autoResize);
    bindRowEvents();
  }

  function bindRowEvents() {
    const list = document.getElementById("storyboard-list");

    // Textarea / duration inputs
    list.querySelectorAll("[data-field]").forEach((el) => {
      el.oninput = () => {
        const id = Number(el.getAttribute("data-id"));
        const field = el.getAttribute("data-field");
        const orig = DATA.shots.find((x) => x.id === id);
        if (field === "duration") {
          const val = parseFloat(el.value);
          state.shots[id].duration = isNaN(val) ? orig.duration : val;
          const durTag = list.querySelector(`[data-row="${id}"] .shot-dur-tag`);
          if (durTag) durTag.textContent = `${Number(state.shots[id].duration).toFixed(1)}s`;
        } else {
          state.shots[id][field] = el.value;
          autoResize(el);
          const isChanged =
            field === "comment"
              ? el.value.trim().length > 0
              : el.value !== (orig[field] || "");
          el.classList.toggle("is-changed", isChanged);
        }
        updateCounters();
        saveState();
      };
    });

    // Status toggle buttons
    list.querySelectorAll("[data-status]").forEach((btn) => {
      btn.onclick = () => {
        const id = Number(btn.getAttribute("data-id"));
        const nextStatus = btn.getAttribute("data-status");
        state.shots[id].status = state.shots[id].status === nextStatus ? "pending" : nextStatus;
        saveState();
        renderTable();
      };
    });

    // Toggle collapsible prompt (Column 4)
    list.querySelectorAll("[data-toggle-prompt]").forEach((btn) => {
      btn.onclick = () => {
        const id = Number(btn.getAttribute("data-toggle-prompt"));
        if (expandedPrompts.has(id)) {
          expandedPrompts.delete(id);
        } else {
          expandedPrompts.add(id);
        }
        const s = DATA.shots.find((x) => x.id === id);
        const cell = document.getElementById(`prompt-cell-${id}`);
        if (cell) {
          cell.innerHTML = renderPromptCell(s, state.shots[id]);
          const ta = cell.querySelector("textarea");
          if (ta) autoResize(ta);
          bindRowEvents();
        }
      };
    });

    // Copy single prompt
    list.querySelectorAll("[data-copy-prompt]").forEach((btn) => {
      btn.onclick = async () => {
        const id = Number(btn.getAttribute("data-copy-prompt"));
        await navigator.clipboard.writeText(state.shots[id].prompt || "");
        const old = btn.textContent;
        btn.textContent = "✓ 已复制";
        setTimeout(() => (btn.textContent = old), 1200);
      };
    });

    // Click thumbnail to zoom
    list.querySelectorAll("[data-zoom]").forEach((box) => {
      box.onclick = () => openLightbox(Number(box.getAttribute("data-zoom")));
    });
  }

  function openLightbox(id) {
    const s = DATA.shots.find((x) => x.id === id);
    if (!s) return;
    currentLightboxId = id;
    const st = state.shots[id];
    const lb = document.getElementById("lightbox");
    document.getElementById("lb-img").src = getImgSrc(id);
    const numStr = String(id).padStart(3, "0");
    document.getElementById("lb-caption").textContent =
      `#${numStr}（${s.sceneCode || ""}）｜${st.desc}${st.line ? ` ｜ ${st.line.replace(/\n/g, " / ")}` : ""}`;
    lb.classList.add("open");
    lb.setAttribute("aria-hidden", "false");
  }

  function closeLightbox() {
    const lb = document.getElementById("lightbox");
    lb.classList.remove("open");
    lb.setAttribute("aria-hidden", "true");
    currentLightboxId = null;
  }

  function stepLightbox(delta) {
    if (currentLightboxId === null) return;
    const visible = getVisibleShots();
    const idx = visible.findIndex((x) => x.id === currentLightboxId);
    if (idx === -1) return;
    const next = visible[(idx + delta + visible.length) % visible.length];
    if (next) openLightbox(next.id);
  }

  function exportMarkupMarkdown() {
    const lines = [`# 《归零》分镜批改意见汇总`, ""];
    let count = 0;

    DATA.shots.forEach((s) => {
      const st = state.shots[s.id];
      const lineDiff = st.line !== (s.line || "");
      const descDiff = st.desc !== (s.desc || "");
      const promptDiff = st.prompt !== (s.prompt || "");
      const durDiff = Number(st.duration) !== Number(s.duration);
      const hasComment = (st.comment || "").trim().length > 0;
      const needRev = st.status === "revision";

      if (needRev || lineDiff || descDiff || promptDiff || durDiff || hasComment) {
        count++;
        const num = String(s.id).padStart(3, "0");
        const tag = needRev ? "【待改】" : st.status === "approved" ? "【通过·有微调】" : "【已批改】";
        lines.push(`## 镜 ${num}（${s.sceneCode || ""}）${tag}`);
        if (hasComment) lines.push(`- **批改备注**：${st.comment.trim()}`);
        if (lineDiff) lines.push(`- **新台词**：${st.line || "（改为无台词）"}`);
        if (descDiff) lines.push(`- **新画面描述**：${st.desc}`);
        if (durDiff) lines.push(`- **新时长**：${st.duration}s（原 ${s.duration}s）`);
        if (promptDiff) lines.push(`- **新精细提示词**：${st.prompt}`);
        lines.push("");
      }
    });

    if (count === 0) {
      lines.push("目前尚未标记待改项或修改任何分镜内容（全部按现有版本确认）。");
    } else {
      lines.splice(1, 0, `共涉及 **${count}** 个需调整/有修改的分镜：`);
    }
    return lines.join("\n");
  }

  // Bind topbar & lightbox controls
  document.getElementById("scene-filter").onchange = (e) => {
    currentScene = e.target.value;
    renderTable();
  };

  document.querySelectorAll("#status-filters .pill").forEach((btn) => {
    btn.onclick = () => {
      document.querySelectorAll("#status-filters .pill").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      currentFilter = btn.getAttribute("data-filter");
      renderTable();
    };
  });

  document.getElementById("btn-collapse-all").onclick = () => {
    expandedPrompts.clear();
    renderTable();
  };

  document.getElementById("btn-export").onclick = async (e) => {
    const md = exportMarkupMarkdown();
    await navigator.clipboard.writeText(md);
    const btn = e.currentTarget;
    const old = btn.textContent;
    btn.textContent = "✓ 已复制批改结果";
    setTimeout(() => (btn.textContent = old), 1800);
  };

  document.getElementById("lb-close").onclick = closeLightbox;
  document.getElementById("lb-prev").onclick = () => stepLightbox(-1);
  document.getElementById("lb-next").onclick = () => stepLightbox(1);
  document.getElementById("lightbox").onclick = (e) => {
    if (e.target.id === "lightbox") closeLightbox();
  };
  document.addEventListener("keydown", (e) => {
    if (currentLightboxId === null) return;
    if (e.key === "Escape") closeLightbox();
    if (e.key === "ArrowLeft") stepLightbox(-1);
    if (e.key === "ArrowRight") stepLightbox(1);
  });

  function syncTopbarHeight() {
    const tb = document.querySelector(".topbar");
    if (tb) {
      document.documentElement.style.setProperty("--topbar-h", tb.offsetHeight + "px");
    }
  }
  window.addEventListener("resize", syncTopbarHeight);

  // Init
  loadState().then(() => {
    if (DATA.meta && DATA.meta.demoVideo) {
      const btn = document.getElementById("btn-demo-video");
      if (btn) btn.href = DATA.meta.demoVideo;
    }
    populateSceneFilter();
    renderTable();
    syncTopbarHeight();
  });
})();
