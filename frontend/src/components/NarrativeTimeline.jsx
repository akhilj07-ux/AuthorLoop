import { useEffect, useState } from "react";
import { motion, AnimatePresence, useReducedMotion } from "motion/react";

const API_URL = "http://127.0.0.1:8000";
const countWords = text => text.trim() ? text.trim().split(/\s+/).length : 0;

function NarrativeTimeline({ story, onBack, onOpenAI, branchId = null, onBranchChange }) {
  const [branches, setBranches] = useState([]);
  const [scenes, setScenes] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [reload, setReload] = useState(0);
  const [search, setSearch] = useState("");
  const [expanded, setExpanded] = useState([]);
  const [copied, setCopied] = useState(null);
  const [copyError, setCopyError] = useState("");
  const reduced = useReducedMotion();

  useEffect(() => {
    const controller = new AbortController();
    async function loadScenes() {
      setLoading(true);
      setError("");
      setScenes([]);
      setExpanded([]);
      setCopied(null);
      setCopyError("");
      try {
        const base = `${API_URL}/stories/${story.id}`;
        const branchResponse = await fetch(`${base}/branches`, { signal: controller.signal });
        if (!branchResponse.ok) throw new Error("Unable to load narrative paths.");
        const branchData = await branchResponse.json();
        if (!Array.isArray(branchData.branches)) throw new Error("Unexpected branch response.");
        if (controller.signal.aborted) return;
        setBranches(branchData.branches);
        const response = await fetch(`${base}${branchId === null ? "" : `/branches/${branchId}`}/scenes`, { signal: controller.signal });
        if (!response.ok) throw new Error(`Unable to load scenes (HTTP ${response.status}).`);
        const data = await response.json();
        if (!Array.isArray(data)) throw new Error("Unexpected scene response.");
        if (!controller.signal.aborted) setScenes([...data].sort((a, b) => a.scene_number - b.scene_number));
      } catch (err) {
        if (!controller.signal.aborted) setError(err.message || "Unable to load scenes.");
      } finally {
        if (!controller.signal.aborted) setLoading(false);
      }
    }
    loadScenes();
    return () => controller.abort();
  }, [story.id, branchId, reload]);

  const query = search.trim().toLowerCase();
  const visible = scenes.filter(scene => `${scene.title} ${scene.content}`.toLowerCase().includes(query));
  const totalWords = scenes.reduce((sum, scene) => sum + countWords(scene.content), 0);
  const toggle = id => setExpanded(old => old.includes(id) ? old.filter(value => value !== id) : [...old, id]);

  async function copyScene(scene) {
    setCopyError("");
    setCopied(null);
    try {
      await navigator.clipboard.writeText(scene.content);
      setCopied(scene.scene_number);
    } catch {
      setCopyError("Unable to copy. You can select and copy the narrative manually.");
    }
  }

  return (
    <motion.div className="workspace-container narrative-timeline" initial={reduced ? false : { opacity: 0, x: 20 }} animate={{ opacity: 1, x: 0 }}>
      <button type="button" className="back-button" onClick={onBack}>← Back to Story Workspace</button>
      <header className="workspace-header">
        <p className="eyebrow">NARRATIVE TIMELINE</p>
        <h1>{story.title}</h1>
        <p className="workspace-description">{story.genre} · {story.setting}</p>
        <p className="subtitle">Your approved scenes, in story order.</p>
        <label className="ai-field-label" htmlFor="nt-path">Active narrative path</label>
        <select id="nt-path" className="ai-instructions" value={branchId ?? "main"} disabled={loading} onChange={e => { setLoading(true); setSearch(""); onBranchChange(e.target.value === "main" ? null : Number(e.target.value)); }}>
          <option value="main">Main narrative</option>
          {branches.map(b => <option key={b.id} value={b.id}>{b.name}</option>)}
        </select>
      </header>
      <div className="nt-toolbar">
        <button type="button" className="ai-secondary-button" disabled={loading} onClick={() => setReload(n => n + 1)}>↻ Refresh scenes</button>
        <button type="button" className="primary-button nt-create" disabled={loading || Boolean(error)} onClick={onOpenAI}>✨ Create next scene</button>
      </div>
      {loading ? <p className="nt-state" role="status">Loading your narrative timeline…</p> : error ? (
        <div className="ai-error" role="alert">{error} Check that FastAPI is running, then select Refresh scenes.</div>
      ) : (
        <>
          <div className="nt-stats">
            <div><span>Saved scenes</span><strong>{scenes.length}</strong></div>
            <div><span>Total words</span><strong>{totalWords.toLocaleString()}</strong></div>
            <div><span>Latest scene</span><strong>{scenes.at(-1)?.scene_number ?? "—"}</strong></div>
          </div>
          {scenes.length === 0 ? <div className="nt-state"><h2>Your story begins here</h2><p>Approve and save a narrative in AI Studio to add your first scene.</p></div> : (
            <>
              <label className="ai-field-label" htmlFor="nt-search">Search scenes</label>
              <input id="nt-search" className="ai-instructions" type="search" placeholder="Search titles or narrative text…" value={search} onChange={event => setSearch(event.target.value)} />
              <div className="nt-toolbar">
                <p className="subtitle" role="status">Showing {visible.length} of {scenes.length} scenes</p>
                <button type="button" className="ai-secondary-button" onClick={() => setExpanded(visible.map(scene => scene.scene_number))}>Expand all</button>
                <button type="button" className="ai-secondary-button" onClick={() => setExpanded([])}>Collapse all</button>
              </div>
              {copyError && <p className="ai-error" role="alert">{copyError}</p>}
              {visible.length === 0 && <p className="nt-state">No matching scenes.</p>}
              <div className="nt-list">
                {visible.map((scene, index) => {
                  const open = expanded.includes(scene.scene_number);
                  return (
                    <motion.article key={scene.scene_number} className={`nt-row ${open ? "nt-open" : ""}`} initial={reduced ? false : { opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: reduced ? 0 : Math.min(index * 0.06, 0.3) }}>
                      <div className="nt-number" aria-hidden="true">{String(scene.scene_number).padStart(2, "0")}</div>
                      <div className="nt-card">
                        <button type="button" className="nt-heading" aria-expanded={open} aria-controls={`nt-content-${scene.scene_number}`} onClick={() => toggle(scene.scene_number)}>
                          <span><span className="eyebrow">SCENE {scene.scene_number}</span><span className="nt-title">{scene.title}</span></span>
                          <span aria-hidden="true">{open ? "−" : "+"}</span>
                        </button>
                        {!open && <p className="nt-preview">{scene.content.slice(0, 180)}{scene.content.length > 180 ? "…" : ""}</p>}
                        <div className="nt-meta"><span className="nt-approved">✓ Saved</span><span>{(scene.branch_id ?? null) === branchId ? "Original scene" : "Inherited scene"}</span><span>Version {scene.version}</span><span>{countWords(scene.content)} words</span><span>{scene.created_at} UTC</span></div>
                        <AnimatePresence initial={false}>
                          {open && <motion.div id={`nt-content-${scene.scene_number}`} className="nt-content" initial={reduced ? false : { opacity: 0, height: 0 }} animate={{ opacity: 1, height: "auto" }} exit={reduced ? { opacity: 0 } : { opacity: 0, height: 0 }}>
                            <div className="ai-narrative">{scene.content}</div>
                            <button type="button" className="ai-secondary-button" onClick={() => copyScene(scene)}>{copied === scene.scene_number ? "✓ Copied" : "Copy narrative"}</button>
                          </motion.div>}
                        </AnimatePresence>
                      </div>
                    </motion.article>
                  );
                })}
              </div>
            </>
          )}
        </>
      )}
    </motion.div>
  );
}

export default NarrativeTimeline;
