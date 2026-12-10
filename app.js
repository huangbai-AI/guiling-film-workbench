(function () {
  const DATA = window.STORYBOARD_DATA;
  const DATA_VERSION = (DATA.meta && DATA.meta.dataVersion) || "v3_cinema";
  const STORAGE_KEY = `guiling_review_${DATA_VERSION}`;

  // State structure synced to both localStorage and /api/state (review_state.json)
  let state = {
    dataVersion: DATA_VERSION,
    globalImgMode: "hd", // "hd" | "orig"
    cuts: {},            // { [shotId]: { enabled: true, title, reason, note } }
    shots: {},           // { [shotId]: { duration, desc, line, prompt, status: "pending"|"approved"|"revision", comment: "", imgMode: null } }
    bgmSelectedOption: (DATA.bgmPlan && DATA.bgmPlan.options && DATA.bgmPlan.options[0] && DATA.bgmPlan.options[0].id) || "option_cinema_v3",
    bgmGlobalNote: ""
  };

  function initDefaultState() {
    DATA.shots.forEach((s) => {
      if (!state.shots[s.id]) {
        state.shots[s.id] = {
          duration: s.duration,
          desc: s.desc,
          line: s.line,
          prompt: s.prompt,
          status: "pending",
          comment: "",
          imgMode: null
        };
      }
    });
    if (Object.keys(state.cuts).length === 0) {
      resetDefaultCuts(false);
    }
  }

  function resetDefaultCuts(shouldSave = true) {
    state.cuts = {};
    Object.entries(DATA.defaultCuts).forEach(([k, v]) => {
      state.cuts[Number(k)] = {
        enabled: true,
        title: v.title,
        reason: v.reason,
        transition: v.transition || "",
        note: ""
      };
    });
    if (shouldSave) {
      saveState();
      renderAll();
    }
  }

  let saveTimer = null;
  function saveState() {
    const ind = document.getElementById("save-status");
    if (ind) {
      ind.textContent = "● 正在保存...";
      ind.style.opacity = "0.75";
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
            segmentsSummary: computeSegments().map((seg) => ({
              segIndex: seg.index,
              shotRange: `${seg.startShot}–${seg.endShot}`,
              totalSeconds: seg.totalSeconds,
              cutAfterShot: seg.endShot < DATA.shots.length ? seg.endShot : null,
              cutTitle: seg.cutInfo ? seg.cutInfo.title : "片尾收束",
              cutNote: seg.cutInfo ? seg.cutInfo.note : ""
            })),
            state
          })
        });
        if (res.ok && ind) {
          ind.textContent = "● 已自动保存至本地";
          ind.style.opacity = "1";
        }
      } catch (e) {
        if (ind) {
          ind.textContent = "● 已保存在浏览器缓存";
          ind.style.opacity = "1";
        }
      }
    }, 250);
  }

  async function loadState() {
    try {
      const res = await fetch("/api/state");
      if (res.ok) {
        const disk = await res.json();
        if (disk && disk.state && disk.state.dataVersion === DATA_VERSION) {
          state = Object.assign(state, disk.state);
          initDefaultState();
          return;
        }
      }
    } catch (e) {}

    try {
      const cached = localStorage.getItem(STORAGE_KEY);
      if (cached) {
        state = Object.assign(state, JSON.parse(cached));
      }
    } catch (e) {}
    initDefaultState();
  }

  // Compute segments based on active cut dividers
  function computeSegments() {
    const segments = [];
    let curShots = [];
    DATA.shots.forEach((s) => {
      curShots.push(s);
      const c = state.cuts[s.id];
      if ((c && c.enabled && s.id < DATA.shots.length) || s.id === DATA.shots.length) {
        const totalSeconds = Math.round(curShots.reduce((acc, item) => acc + Number(state.shots[item.id]?.duration || item.duration), 0) * 10) / 10;
        const assetSet = new Set();
        curShots.forEach((item) => (item.assets || []).forEach((a) => assetSet.add(a)));
        segments.push({
          index: segments.length + 1,
          shots: curShots,
          startShot: curShots[0].id,
          endShot: curShots[curShots.length - 1].id,
          totalSeconds,
          assets: Array.from(assetSet),
          cutInfo: s.id < DATA.shots.length ? c : null
        });
        curShots = [];
      }
    });
    return segments;
  }

  function buildMergedSegmentPrompt(seg) {
    let tCursor = 0;
    const timelineLines = seg.shots.map((s) => {
      const st = state.shots[s.id];
      const dur = Number(st.duration || s.duration);
      const t0 = Math.round(tCursor * 10) / 10;
      const t1 = Math.round((tCursor + dur) * 10) / 10;
      tCursor = t1;
      const numStr = String(s.id).padStart(3, "0");
      return `【${t0}—${t1}秒｜镜${numStr}】${st.prompt}`;
    });
    const headerTpl =
      DATA.meta.globalPromptHeader ||
      `【全局设定】16:9 横屏，{seconds} 秒，实拍电影质感。开启原生声音生成：仅生成纯净中文画外音旁白、角色同期对白与真实环境动作音效，全程无背景音乐配乐（后期剪辑统一铺设配乐）。严禁出现底部字幕或水印。`;
    return [
      `// 第 ${seg.index} 段合并生成提示词（镜 ${String(seg.startShot).padStart(2, "0")}–${String(seg.endShot).padStart(2, "0")} ｜ 单次生成总时长：${seg.totalSeconds} 秒）`,
      `// 需上传参考资产：${seg.assets.join("、")}`,
      headerTpl.replace(/\{seconds\}/g, String(seg.totalSeconds)),
      "",
      ...timelineLines
    ].join("\n");
  }

  function getImgSrc(shotId) {
    const num = String(shotId).padStart(2, "0");
    const mode = state.shots[shotId]?.imgMode || state.globalImgMode;
    return mode === "orig"
      ? `assets/frames_orig/orig_${num}.jpg`
      : `assets/frames_hd/shot_${num}.jpg`;
  }

  function renderSummaryAndPills(segments) {
    const totalDur = Math.round(segments.reduce((a, b) => a + b.totalSeconds, 0));
    const totalCount = DATA.shots.length;
    const approvedCnt = Object.values(state.shots).filter((s) => s.status === "approved").length;
    const revCnt = Object.values(state.shots).filter((s) => s.status === "revision").length;
    const overCnt = segments.filter((s) => s.totalSeconds > DATA.meta.maxClipSeconds).length;
    const bgmChoice = DATA.bgmPlan.options.find((o) => o.id === state.bgmSelectedOption) || DATA.bgmPlan.options[0];

    document.getElementById("summary-strip").innerHTML = `
      <div class="stat-card">
        <div class="stat-label">短片总时长 / 总镜数</div>
        <div class="stat-val">${Math.floor(totalDur / 60)}分${String(totalDur % 60).padStart(2, "0")}秒 <span class="stat-sub">（${totalDur}s · 共 ${totalCount} 镜）</span></div>
      </div>
      <div class="stat-card">
        <div class="stat-label">视频生成切分段落数</div>
        <div class="stat-val">${segments.length} 段素材 <span class="stat-sub">${overCnt > 0 ? `<span style="color:var(--red)">⚠️ ${overCnt} 段超 ${DATA.meta.maxClipSeconds}s</span>` : `全部 ≤ ${DATA.meta.maxClipSeconds}s 安全区内`}</span></div>
      </div>
      <div class="stat-card">
        <div class="stat-label">分镜审核进度</div>
        <div class="stat-val"><span style="color:var(--green)">${approvedCnt} 通过</span> / <span style="color:var(--red)">${revCnt} 待改</span> <span class="stat-sub">（余 ${Math.max(0, totalCount - approvedCnt - revCnt)} 待审）</span></div>
      </div>
      <div class="stat-card">
        <div class="stat-label">当前选定配乐与音效方案</div>
        <div class="stat-val" style="font-size:14px;">${bgmChoice ? bgmChoice.title.split("（")[0] : "电影质感版"} <span class="stat-sub"><a href="#" id="jump-bgm-link" style="color:var(--accent)">去试听配乐/音效 →</a></span></div>
      </div>
    `;

    const jumpLink = document.getElementById("jump-bgm-link");
    if (jumpLink) {
      jumpLink.onclick = (e) => {
        e.preventDefault();
        switchTab("tab-bgm");
      };
    }

    document.getElementById("segment-bar").innerHTML = segments
      .map((seg) => {
        const over = seg.totalSeconds > DATA.meta.maxClipSeconds;
        const s1 = String(seg.startShot).padStart(2, "0");
        const s2 = String(seg.endShot).padStart(2, "0");
        return `<button class="seg-pill ${over ? "over-limit" : ""}" data-scroll-seg="seg-anchor-${seg.index}">
          <span>第 ${seg.index} 段（镜 ${s1}–${s2}）</span>
          <span class="seg-dur">${seg.totalSeconds}s ${over ? "⚠️超45s" : ""}</span>
        </button>`;
      })
      .join("");

    document.querySelectorAll("[data-scroll-seg]").forEach((btn) => {
      btn.onclick = () => {
        const el = document.getElementById(btn.getAttribute("data-scroll-seg"));
        if (el) el.scrollIntoView({ behavior: "smooth", block: "start" });
      };
    });
  }

  function renderStoryboardTable(segments) {
    const tbody = document.getElementById("sb-tbody");
    const htmlParts = [];

    segments.forEach((seg) => {
      const over = seg.totalSeconds > DATA.meta.maxClipSeconds;
      const s1 = String(seg.startShot).padStart(2, "0");
      const s2 = String(seg.endShot).padStart(2, "0");

      // Segment Start Banner
      htmlParts.push(`
        <div class="segment-start-banner" id="seg-anchor-${seg.index}">
          <div class="seg-title-left">
            <span class="seg-tag ${over ? "warn" : ""}">生成素材 第 ${seg.index} 段</span>
            <span>涵盖 镜 ${s1} – 镜 ${s2}（共 ${seg.shots.length} 镜 · 合计 <strong style="color:${over ? "var(--red)" : "var(--cut-gold)"}">${seg.totalSeconds} 秒</strong> ${over ? `⚠️ 超过单次 ${DATA.meta.maxClipSeconds} 秒上限，建议在中间加一道切分线` : `✓ 符合 ≤${DATA.meta.maxClipSeconds}s 直出范围`}）</span>
          </div>
          <div style="display:flex; align-items:center; gap:10px; flex-wrap:wrap;">
            <div class="seg-assets-list">
              ${seg.assets.map((a) => `<span class="asset-chip">${escapeHtml(a)}</span>`).join("")}
            </div>
            <button class="mini-btn" data-toggle-merged="${seg.index}">📋 展开本段合并提示词</button>
          </div>
        </div>
        <div id="merged-drawer-${seg.index}" class="merged-prompt-drawer hidden" style="margin: 0 18px 10px;">
          <div style="display:flex; justify-content:space-between; align-items:center;">
            <strong style="color:var(--cut-gold); font-size:13px;">第 ${seg.index} 段（${seg.totalSeconds}s）整段直出合并提示词预览：</strong>
            <button class="mini-btn" data-copy-merged="${seg.index}">一键复制整段提示词</button>
          </div>
          <pre id="merged-pre-${seg.index}">${escapeHtml(buildMergedSegmentPrompt(seg))}</pre>
        </div>
      `);

      seg.shots.forEach((shot, idxInSeg) => {
        const st = state.shots[shot.id];
        const num = String(shot.id).padStart(2, "0");
        const curMode = st.imgMode || state.globalImgMode;
        const imgSrc = getImgSrc(shot.id);
        const fallbackSrc = `assets/frames_orig/orig_${num}.jpg`;
        const rowStatusCls =
          st.status === "approved"
            ? "status-approved"
            : st.status === "revision"
            ? "status-revision"
            : "";

        htmlParts.push(`
          <div class="sb-row ${rowStatusCls}" id="shot-row-${shot.id}">
            <!-- COL 1: Single Frame Image -->
            <div class="sb-cell">
              <div class="frame-box" data-zoom-shot="${shot.id}">
                <img src="${imgSrc}" data-shot-img="${shot.id}" onerror="this.onerror=null; this.src='${fallbackSrc}';" alt="镜 ${num}" />
                <div class="shot-badge-top">
                  <span class="shot-num-pill">镜 ${num}</span>
                  <span class="overhead-pill ${shot.badgeType}">${escapeHtml(shot.numberBadge)}</span>
                </div>
                <button class="img-toggle-btn" data-toggle-img="${shot.id}" title="切换查看 1080P 新生成纯净单镜 / 原四宫格裁切对照">
                  ${curMode === "orig" ? "当前：原稿对照（点此切 1080P 单镜）" : "1080P 单镜（点此看原稿对照）"}
                </button>
              </div>
              <div class="frame-meta-row">
                <span>本镜资产：${(shot.assets || []).join(" · ")}</span>
                <label>时长 <input type="number" min="2" max="25" class="dur-input" data-dur-shot="${shot.id}" value="${st.duration}" /> 秒</label>
              </div>
            </div>

            <!-- COL 2: Simple Description & Review -->
            <div class="sb-cell">
              <div class="act-label">${escapeHtml(shot.act)}</div>
              <textarea class="editable-area" rows="3" data-desc-shot="${shot.id}" placeholder="画面简单描述...">${escapeHtml(st.desc)}</textarea>
              <div class="dialogue-box">
                <label>旁白 / 角色同期台词（点击可直接改词）</label>
                <textarea class="dialogue-input" rows="2" data-line-shot="${shot.id}">${escapeHtml(st.line)}</textarea>
              </div>
              <div class="review-controls">
                <div class="status-btns">
                  <button class="st-btn ${st.status === "approved" ? "active-approve" : ""}" data-status-shot="${shot.id}" data-status-val="approved">✅ 分镜通过</button>
                  <button class="st-btn ${st.status === "revision" ? "active-revise" : ""}" data-status-shot="${shot.id}" data-status-val="revision">✏️ 需要修改</button>
                </div>
                <input type="text" class="comment-input" data-comment-shot="${shot.id}" value="${escapeAttr(st.comment)}" placeholder="写下这镜的修改意见（如：表情再克制点 / 台词微调）..." />
              </div>
            </div>

            <!-- COL 3: Prompt -->
            <div class="sb-cell">
              <div class="prompt-header">
                <span>单镜生成与声效提示词（无 BGM 干扰）</span>
                <button class="mini-btn" data-copy-shot="${shot.id}">复制提示词</button>
              </div>
              <textarea class="prompt-textarea" data-prompt-shot="${shot.id}">${escapeHtml(st.prompt)}</textarea>
            </div>
          </div>
        `);

        // Between non-cut shots: render subtle hover "+ 插入视频切分横线" slot
        const isLastShotOfAll = shot.id === DATA.shots.length;
        const isCutHere = state.cuts[shot.id] && state.cuts[shot.id].enabled;
        if (!isLastShotOfAll && !isCutHere) {
          htmlParts.push(`
            <div class="insert-cut-slot" data-add-cut="${shot.id}" title="点击在镜 ${num} 之后断开，新增一道视频生成切分横线">
              <span>✂️ + 在 镜 ${num} 与 镜 ${String(shot.id + 1).padStart(2, "0")} 之间插入视频切分分割线</span>
            </div>
          `);
        }
      });

      // Render Active Cut Divider Line after this segment (except after shot 24)
      if (seg.endShot < DATA.shots.length && seg.cutInfo) {
        const cutId = seg.endShot;
        const cInfo = seg.cutInfo;
        htmlParts.push(`
          <div class="cut-divider" id="cut-line-${cutId}">
            <div class="cut-divider-main">
              <div class="cut-badge">
                <span>✂️ ━━━━━━━━</span>
                <span>${escapeHtml(cInfo.title || `切分点（镜 ${String(cutId).padStart(2, "0")} 后断开）`)}</span>
                <span>━━━━━━━━</span>
              </div>
              <div style="display:flex; gap:8px; align-items:center;">
                <span style="font-size:12px; color:var(--cut-gold);">上方第 ${seg.index} 段共 <strong>${seg.totalSeconds} 秒</strong></span>
                <button class="mini-btn" data-remove-cut="${cutId}" style="border-color:rgba(245,185,95,0.45); color:#ffd584;">✕ 取消此处切分（与下一段合并）</button>
              </div>
            </div>
            <div class="cut-reason">
              <strong>切分与衔接设计：</strong>${escapeHtml(cInfo.reason || "按叙事节奏与场景转换在此处切分生成素材。")}
              ${cInfo.transition ? ` ｜ <strong>剪辑接口：</strong>${escapeHtml(cInfo.transition)}` : ""}
            </div>
            <div>
              <input type="text" class="cut-note-input" data-cut-note="${cutId}" value="${escapeAttr(cInfo.note || "")}" placeholder="可在此补充你对该切分点/片头卡点的调整意见..." />
            </div>
          </div>
        `);
      }
    });

    tbody.innerHTML = htmlParts.join("");
    bindTableEvents(segments);
  }

  function bindTableEvents(segments) {
    // Toggle HD vs Orig per shot
    document.querySelectorAll("[data-toggle-img]").forEach((btn) => {
      btn.onclick = (e) => {
        e.stopPropagation();
        const id = Number(btn.getAttribute("data-toggle-img"));
        const cur = state.shots[id].imgMode || state.globalImgMode;
        state.shots[id].imgMode = cur === "hd" ? "orig" : "hd";
        saveState();
        renderAll();
      };
    });

    // Lightbox zoom
    document.querySelectorAll("[data-zoom-shot]").forEach((box) => {
      box.onclick = () => {
        const id = Number(box.getAttribute("data-zoom-shot"));
        const st = state.shots[id];
        openLightbox(
          getImgSrc(id),
          `镜 ${String(id).padStart(2, "0")}（${st.duration}s）｜${st.desc} —— ${st.line}`
        );
      };
    });

    // Duration change -> recompute segment totals live
    document.querySelectorAll("[data-dur-shot]").forEach((inp) => {
      inp.onchange = () => {
        const id = Number(inp.getAttribute("data-dur-shot"));
        const val = Math.max(1, Math.min(30, Number(inp.value) || 6));
        state.shots[id].duration = val;
        saveState();
        renderAll();
      };
    });

    // Editable desc, dialogue, prompt, comment
    document.querySelectorAll("[data-desc-shot]").forEach((el) => {
      el.oninput = () => {
        const id = Number(el.getAttribute("data-desc-shot"));
        state.shots[id].desc = el.value;
        saveState();
      };
    });

    document.querySelectorAll("[data-line-shot]").forEach((el) => {
      el.oninput = () => {
        const id = Number(el.getAttribute("data-line-shot"));
        state.shots[id].line = el.value;
        saveState();
      };
    });

    document.querySelectorAll("[data-prompt-shot]").forEach((el) => {
      el.oninput = () => {
        const id = Number(el.getAttribute("data-prompt-shot"));
        state.shots[id].prompt = el.value;
        saveState();
      };
    });

    document.querySelectorAll("[data-comment-shot]").forEach((el) => {
      el.oninput = () => {
        const id = Number(el.getAttribute("data-comment-shot"));
        state.shots[id].comment = el.value;
        if (el.value.trim() && state.shots[id].status === "pending") {
          state.shots[id].status = "revision";
        }
        saveState();
      };
    });

    // Approve / Revision buttons
    document.querySelectorAll("[data-status-shot]").forEach((btn) => {
      btn.onclick = () => {
        const id = Number(btn.getAttribute("data-status-shot"));
        const val = btn.getAttribute("data-status-val");
        state.shots[id].status = state.shots[id].status === val ? "pending" : val;
        saveState();
        renderAll();
      };
    });

    // Copy single shot prompt
    document.querySelectorAll("[data-copy-shot]").forEach((btn) => {
      btn.onclick = async () => {
        const id = Number(btn.getAttribute("data-copy-shot"));
        await navigator.clipboard.writeText(state.shots[id].prompt);
        const old = btn.textContent;
        btn.textContent = "✓ 已复制";
        setTimeout(() => (btn.textContent = old), 1200);
      };
    });

    // Add / Remove Cut Dividers
    document.querySelectorAll("[data-add-cut]").forEach((slot) => {
      slot.onclick = () => {
        const id = Number(slot.getAttribute("data-add-cut"));
        const existing = DATA.defaultCuts[id];
        state.cuts[id] = {
          enabled: true,
          title: existing ? existing.title : `自定义切分点（镜 ${String(id).padStart(2, "0")} 后断开生成视频）`,
          reason: existing ? existing.reason : "手动添加的视频生成分段切口。",
          transition: existing ? existing.transition : "按前后镜头动作/环境音顺接",
          note: ""
        };
        saveState();
        renderAll();
      };
    });

    document.querySelectorAll("[data-remove-cut]").forEach((btn) => {
      btn.onclick = () => {
        const id = Number(btn.getAttribute("data-remove-cut"));
        if (state.cuts[id]) state.cuts[id].enabled = false;
        saveState();
        renderAll();
      };
    });

    document.querySelectorAll("[data-cut-note]").forEach((inp) => {
      inp.oninput = () => {
        const id = Number(inp.getAttribute("data-cut-note"));
        if (state.cuts[id]) {
          state.cuts[id].note = inp.value;
          saveState();
        }
      };
    });

    // Toggle & copy merged segment prompt
    document.querySelectorAll("[data-toggle-merged]").forEach((btn) => {
      btn.onclick = () => {
        const idx = btn.getAttribute("data-toggle-merged");
        const drawer = document.getElementById(`merged-drawer-${idx}`);
        if (drawer) {
          drawer.classList.toggle("hidden");
          btn.textContent = drawer.classList.contains("hidden")
            ? "📋 展开本段合并提示词"
            : "▲ 收起本段合并提示词";
        }
      };
    });

    document.querySelectorAll("[data-copy-merged]").forEach((btn) => {
      btn.onclick = async () => {
        const idx = Number(btn.getAttribute("data-copy-merged"));
        const seg = segments.find((s) => s.index === idx);
        if (seg) {
          await navigator.clipboard.writeText(buildMergedSegmentPrompt(seg));
          const old = btn.textContent;
          btn.textContent = "✓ 已复制整段提示词";
          setTimeout(() => (btn.textContent = old), 1400);
        }
      };
    });
  }

  function renderBgmPanel() {
    const principleEl = document.getElementById("bgm-core-principle") || document.getElementById("bgm-principle");
    if (principleEl) principleEl.textContent = DATA.bgmPlan.corePrinciple;

    const tracksEl = document.getElementById("bgm-tracks-list") || document.getElementById("bgm-tracks-grid");
    if (tracksEl) {
      tracksEl.innerHTML = DATA.bgmPlan.tracks
        .map(
          (t) => `
          <div class="track-card">
            <h3>${escapeHtml(t.name)}</h3>
            <div class="track-meta">${escapeHtml(t.bpm)} ｜ 配器/来源：${escapeHtml(t.instruments)}</div>
            <div class="track-desc">${escapeHtml(t.usage)}</div>
            <audio controls preload="metadata" src="${t.file}"></audio>
          </div>
        `
        )
        .join("");
    }

    const optsEl = document.getElementById("bgm-options-list") || document.getElementById("bgm-options-grid");
    if (optsEl) {
      optsEl.innerHTML = DATA.bgmPlan.options
        .map((opt) => {
          const sel = state.bgmSelectedOption === opt.id;
          return `
            <div class="bgm-opt-card ${sel ? "selected" : ""}" data-bgm-opt="${opt.id}">
              <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
                <strong style="font-size:15px; color:#fff;">${escapeHtml(opt.title)}</strong>
                <span style="font-size:12px; padding:3px 9px; border-radius:999px; background:${sel ? "var(--green-soft)" : "rgba(255,255,255,0.08)"}; color:${sel ? "var(--green)" : "var(--text-muted)"}; font-weight:700;">
                  ${sel ? "✓ 已选定此方案" : "点击选择"}
                </span>
              </div>
              <div style="font-size:13px; color:var(--text-muted); line-height:1.6;">${escapeHtml(opt.summary)}</div>
            </div>
          `;
        })
        .join("");
    }

    document.querySelectorAll("[data-bgm-opt]").forEach((card) => {
      card.onclick = () => {
        state.bgmSelectedOption = card.getAttribute("data-bgm-opt");
        saveState();
        renderBgmPanel();
        renderSummaryAndPills(computeSegments());
      };
    });

    const noteEl = document.getElementById("bgm-note") || document.getElementById("bgm-global-note");
    if (noteEl) {
      noteEl.value = state.bgmGlobalNote || "";
      noteEl.oninput = () => {
        state.bgmGlobalNote = noteEl.value;
        saveState();
      };
    }

    const cueTbody = document.getElementById("bgm-cue-tbody");
    if (cueTbody) {
      cueTbody.innerHTML = DATA.bgmPlan.timelineCues
        .map(
          (c) => `
          <tr>
            <td><strong>${escapeHtml(c.segment)}</strong></td>
            <td>${escapeHtml(c.music)}</td>
            <td style="color:#ffd584;">${escapeHtml(c.dropCue)}</td>
          </tr>
        `
        )
        .join("");
    }
  }

  function renderCleanScriptRead() {
    let curAct = "";
    const blocks = [];
    DATA.shots.forEach((s) => {
      const st = state.shots[s.id];
      if (s.act !== curAct) {
        curAct = s.act;
        blocks.push(`<div style="color:var(--accent); font-weight:700; margin-top:${blocks.length ? "18px" : "0"}; margin-bottom:6px;">▍${escapeHtml(curAct)}</div>`);
      }
      blocks.push(
        `<div style="margin-bottom:6px;"><span style="color:var(--text-muted); font-size:12.5px; margin-right:8px;">[镜 ${String(s.id).padStart(2, "0")} · ${st.duration}s]</span><span>${escapeHtml(st.line)}</span></div>`
      );
      if (state.cuts[s.id]?.enabled && s.id < DATA.shots.length) {
        blocks.push(
          `<div style="margin:10px 0; padding:4px 10px; border-left:3px solid var(--cut-gold); color:var(--cut-gold); font-size:12.5px; background:var(--cut-bg);">✂️ ${escapeHtml(state.cuts[s.id].title)}</div>`
        );
      }
    });
    document.getElementById("clean-script-read").innerHTML = blocks.join("");
  }

  function openLightbox(src, caption) {
    const lb = document.getElementById("lightbox");
    document.getElementById("lightbox-img").src = src;
    document.getElementById("lightbox-caption").textContent = caption || "";
    lb.classList.add("open");
  }

  function switchTab(tabId) {
    document.querySelectorAll(".tab-btn").forEach((b) => {
      b.classList.toggle("active", b.getAttribute("data-tab") === tabId);
    });
    ["tab-storyboard", "tab-bgm", "tab-assets"].forEach((id) => {
      document.getElementById(id).classList.toggle("hidden", id !== tabId);
    });
    if (tabId === "tab-assets") renderCleanScriptRead();
  }

  function exportReviewMarkdown() {
    const segs = computeSegments();
    const bgmOpt = DATA.bgmPlan.options.find((o) => o.id === state.bgmSelectedOption);
    const lines = [
      `# ${DATA.meta.title || "短片"} 分镜 · 视频切分 · 配乐审核结论`,
      `- 选定后期 BGM 方案：${bgmOpt ? bgmOpt.title : state.bgmSelectedOption}`,
      `- BGM 审核备注：${state.bgmGlobalNote || "（无额外备注，按方案执行）"}`,
      `- 视频生成切分：共切为 **${segs.length} 段**`,
      ...segs.map(
        (seg) =>
          `  - 第 ${seg.index} 段：镜 ${String(seg.startShot).padStart(2, "0")}–${String(seg.endShot).padStart(2, "0")}（共 ${seg.totalSeconds}s）${
            seg.cutInfo?.note ? `｜切分备注：${seg.cutInfo.note}` : ""
          }`
      ),
      "",
      `## 需修改或有批注的分镜`
    ];
    let hasNotes = false;
    DATA.shots.forEach((s) => {
      const st = state.shots[s.id];
      const changedDesc = st.desc !== s.desc;
      const changedLine = st.line !== s.line;
      const changedPrompt = st.prompt !== s.prompt;
      if (st.status === "revision" || st.comment.trim() || changedDesc || changedLine || changedPrompt) {
        hasNotes = true;
        lines.push(`- **镜 ${String(s.id).padStart(2, "0")}** [${st.status}]：${st.comment || "已直接在表格内修改文案/提示词"}`);
        if (changedDesc) lines.push(`  - 新描述：${st.desc}`);
        if (changedLine) lines.push(`  - 新台词：${st.line}`);
      }
    });
    if (!hasNotes) {
      lines.push(`- 全部 ${DATA.shots.length} 镜已审阅通过，无待修改项，可按此切分进入试片生成。`);
    }
    return lines.join("\n");
  }

  function escapeHtml(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;");
  }

  function escapeAttr(str) {
    return escapeHtml(str).replace(/"/g, "&quot;");
  }

  function renderAll() {
    const segments = computeSegments();
    renderSummaryAndPills(segments);
    renderStoryboardTable(segments);
  }

  // Global UI Bindings
  document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.onclick = () => switchTab(btn.getAttribute("data-tab"));
  });

  document.getElementById("btn-global-img-mode").onclick = (e) => {
    state.globalImgMode = state.globalImgMode === "hd" ? "orig" : "hd";
    Object.values(state.shots).forEach((s) => (s.imgMode = null));
    e.target.textContent =
      state.globalImgMode === "hd"
        ? "切换全表图片：当前为 1080P 新单镜"
        : "切换全表图片：当前为 原四宫格对照";
    saveState();
    renderAll();
  };

  document.getElementById("btn-approve-all").onclick = () => {
    Object.values(state.shots).forEach((s) => (s.status = "approved"));
    saveState();
    renderAll();
  };

  document.getElementById("btn-reset-cuts").onclick = () => {
    resetDefaultCuts(true);
  };

  document.getElementById("btn-export").onclick = async (e) => {
    const md = exportReviewMarkdown();
    await navigator.clipboard.writeText(md);
    const btn = e.currentTarget;
    const old = btn.textContent;
    btn.textContent = "✓ 审核结果已复制（可直接粘贴发我）";
    setTimeout(() => (btn.textContent = old), 2000);
  };

  document.getElementById("lightbox-close").onclick = () => {
    document.getElementById("lightbox").classList.remove("open");
  };
  document.getElementById("lightbox").onclick = (e) => {
    if (e.target.id === "lightbox") document.getElementById("lightbox").classList.remove("open");
  };
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") document.getElementById("lightbox").classList.remove("open");
  });

  document.querySelectorAll(".zoomable").forEach((img) => {
    img.onclick = () => openLightbox(img.src, img.alt);
  });

  function hydrateMetaAndAssets() {
    const title = DATA.meta.title || "未命名短片";
    document.title = `${title} 分镜故事 · 视频切分 · 配乐审片工作台`;
    const h1 = document.getElementById("page-title");
    if (h1) h1.textContent = `${title} 分镜 · 切分 · 配乐审片工作台`;
    const sub = document.getElementById("page-subtitle");
    if (sub && DATA.meta.subtitle) sub.textContent = DATA.meta.subtitle;
    const logo = document.getElementById("brand-logo");
    if (logo && DATA.meta.logoText) logo.textContent = DATA.meta.logoText;
    const demoBtn = document.getElementById("btn-demo-video");
    if (demoBtn && DATA.meta.demoVideo) {
      demoBtn.href = DATA.meta.demoVideo;
      demoBtn.classList.remove("hidden");
    }
    const playerBox = document.getElementById("inline-video-box");
    const playerEl = document.getElementById("inline-demo-player");
    const verSel = document.getElementById("demo-version-select");
    if (playerBox && playerEl && DATA.meta.demoVideo) {
      playerBox.classList.remove("hidden");
      playerEl.src = DATA.meta.demoVideo;
      if (verSel && Array.isArray(DATA.meta.demoVersions) && DATA.meta.demoVersions.length > 0) {
        verSel.innerHTML = DATA.meta.demoVersions
          .map((v) => `<option value="${escapeAttr(v.file)}" ${v.file === DATA.meta.demoVideo ? "selected" : ""}>${escapeHtml(v.label)}</option>`)
          .join("");
        verSel.onchange = () => {
          playerEl.src = verSel.value;
          if (demoBtn) demoBtn.href = verSel.value;
        };
      }
    }
    const scriptTitle = document.getElementById("clean-script-title");
    if (scriptTitle) scriptTitle.textContent = `📜 ${DATA.shots.length} 镜完整剧本纯台词顺读版（方便一口气核对故事气口）`;

    const grid = document.getElementById("assets-grid");
    if (grid) {
      const list = DATA.assetsList || [];
      if (list.length === 0) {
        grid.innerHTML = `<p style="color:var(--text-muted); font-size:13px;">暂未配置角色/场景资产图，可在 data.js 的 assetsList 中补充。</p>`;
      } else {
        grid.innerHTML = list
          .map(
            (a) => `
          <div class="asset-card">
            <img src="${escapeAttr(a.file)}" alt="${escapeAttr(a.name)}" class="zoomable" />
            <div class="asset-card-info">
              <h4>${escapeHtml(a.name)}</h4>
              <p>${escapeHtml(a.desc || "")}</p>
            </div>
          </div>`
          )
          .join("");
        grid.querySelectorAll(".zoomable").forEach((img) => {
          img.onclick = () => openLightbox(img.src, img.alt);
        });
      }
    }
  }

  loadState().then(() => {
    hydrateMetaAndAssets();
    renderAll();
    renderBgmPanel();
  });
})();
