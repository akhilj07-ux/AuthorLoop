import { useEffect, useState } from "react";
import { motion, AnimatePresence, useReducedMotion } from "motion/react";

const API_URL = "http://127.0.0.1:8000";

export default function NarrativeExplorer({ story, onBack, initialBranchId = null, onOpenTimeline }) {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");
  const [reload, setReload] = useState(0);
  const [selected, setSelected] = useState(initialBranchId);
  const [expanded, setExpanded] = useState(null);
  const reduced = useReducedMotion();
  const [showForm, setShowForm] = useState(false);
  const [name, setName] = useState("");
  const [fork, setFork] = useState(0);
  const [creating, setCreating] = useState(false);
  const [formError, setFormError] = useState("");
  const [notice, setNotice] = useState("");

  useEffect(() => {
    const controller = new AbortController();
    const base = `${API_URL}/stories/${story.id}`;
    async function get(path) {
      const response = await fetch(base + path, { signal: controller.signal });
      if (!response.ok) throw new Error(`Unable to load ${path} (HTTP ${response.status}).`);
      return response.json();
    }
    async function load() {
      setData(null);
      setError("");
      setExpanded(null);
      try {
        const [main, result] = await Promise.all([get("/scenes"), get("/branches")]);
        if (!Array.isArray(main) || !Array.isArray(result.branches)) throw new Error("Unexpected narrative response.");
        const branches = result.branches;
        const histories = await Promise.all(branches.map(b => get(`/branches/${b.id}/scenes`)));
        if (histories.some(h => !Array.isArray(h))) throw new Error("Unexpected branch history.");
        const paths = [{ id: null, name: "Main narrative", scenes: main }, ...branches.map((b,i) => ({ ...b, scenes: histories[i] }))];
        if (!controller.signal.aborted) {
          setData(paths);
          setSelected(old => paths.some(p => p.id === old) ? old : null);
        }
      } catch (err) {
        if (!controller.signal.aborted) setError(err.message || "Unable to load narrative explorer.");
      }
    }
    load();
    return () => controller.abort();
  }, [story.id, reload]);

  const active = data?.find(p => p.id === selected);
  async function createBranch(event) {
    event.preventDefault();
    if (!active || creating || !name.trim()) return;
    setCreating(true);
    setFormError("");
    setNotice("");
    try {
      const response = await fetch(`${API_URL}/stories/${story.id}/branches`, {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name: name.trim(), parent_branch_id: active.id, fork_scene_number: Number(fork) })
      });
      const result = await response.json();
      if (!response.ok) throw new Error(typeof result.detail === "string" ? result.detail : `Branch creation failed (HTTP ${response.status}).`);
      setNotice(`Branch created: ${name.trim()}. Select it in the refreshed tree.`);
      setShowForm(false);
      setName("");
      setReload(n => n + 1);
    } catch (err) {
      setFormError(`${err.message || "Unable to create branch."} If the outcome is uncertain, refresh before retrying.`);
    } finally { setCreating(false); }
  }
  function renderPath(path, ancestors = []) {
    const children = data.filter(p => p.id !== null && p.parent_branch_id === path.id && !ancestors.includes(p.id));
    return <li key={path.id ?? "main"}>
      <motion.button type="button" className="ne-node" aria-pressed={selected === path.id}
        initial={reduced ? false : { opacity:0, x: -8 }} animate={{ opacity:1, x:0 }}
        whileHover={reduced ? undefined : { y:-2 }}
        disabled={creating} onClick={() => { setSelected(path.id); setExpanded(null); setShowForm(false); setFormError(""); }}>
        <strong>{path.id === null ? "◆" : "⑂"} {path.name}</strong>
        <span>{path.id === null ? "Original path" : `Fork after scene ${path.fork_scene_number} · ${path.fork_scene_number === 0 ? "Story beginning" : "Parent history"}`}</span>
        <span>{path.scenes.length} approved scenes · {path.scenes.at(-1)?.title ?? "No scenes yet"}</span>
      </motion.button>
      {children.length > 0 && <ul>{children.map(child => renderPath(child, [...ancestors, path.id]))}</ul>}
    </li>;
  }

  return <motion.div className="workspace-container" initial={reduced ? false : {opacity:0,y:12}} animate={{opacity:1,y:0}}>
    <button type="button" className="back-button" disabled={creating} onClick={onBack}>← Back to Story Workspace</button>
    <header className="workspace-header">
      <p className="eyebrow">NARRATIVE EXPLORER</p><h1>{story.title}</h1>
      <p className="workspace-description">Explore the paths your story could take.</p>
    </header>
    <div className="nt-toolbar"><button type="button" className="ai-secondary-button" disabled={creating} onClick={() => { setShowForm(false); setReload(n=>n+1); }}>↻ Refresh explorer</button><span className="subtitle">Explore, branch and continue your selected narrative</span></div>
    {notice && <p className="character-success" role="status">{notice}</p>}
    {error ? <p className="ai-error" role="alert">{error} Check FastAPI and refresh.</p> : !data ? <p role="status" className="nt-state">Loading narrative paths…</p> : <>
      <div className="nt-stats"><div><span>Narrative paths</span><strong>{data.length}</strong></div><div><span>Alternative branches</span><strong>{data.length-1}</strong></div><div><span>Unique approved scenes</span><strong>{new Set(data.flatMap(p=>p.scenes.map(s=>`${s.branch_id ?? "main"}:${s.id}`))).size}</strong></div></div>
      <div className="ne-layout">
        <section className="ne-panel"><h2>Story tree</h2><p className="subtitle">Select a path to explore its inherited and original scenes.</p><div className="ne-tree"><ul>{renderPath(data[0])}</ul></div></section>
        <section className="ne-panel" aria-live="polite">
          {active && <motion.div key={active.id ?? "main"} initial={reduced ? false : {opacity:0,y:8}} animate={{opacity:1,y:0}}>
            <p className="eyebrow">SELECTED PATH</p><h2>{active.name}</h2><p className="subtitle">{active.scenes.length} approved scenes · Next scene { (active.scenes.at(-1)?.scene_number ?? 0)+1 }</p>
            <button type="button" className="primary-button" disabled={creating} onClick={() => { setShowForm(v => !v); setFork(active.scenes.at(-1)?.scene_number ?? 0); setFormError(""); }}>{showForm ? "Close branch form" : "⑂ Create alternative branch"}</button>
            <button type="button" className="primary-button" disabled={creating} onClick={() => onOpenTimeline(active.id)}>Open selected timeline →</button>
            <AnimatePresence initial={false}>
              {showForm && <motion.form className="ne-branch-form" onSubmit={createBranch} initial={reduced ? false : {opacity:0,y:8}} animate={{opacity:1,y:0}} exit={{opacity:0}}>
                <h3>Fork from {active.name}</h3>
                <label htmlFor="ne-name">Branch name</label>
                <input id="ne-name" value={name} onChange={e => setName(e.target.value)} maxLength={200} required disabled={creating} placeholder="e.g. The Betrayal" />
                <label htmlFor="ne-fork">Diverge after</label>
                <select id="ne-fork" value={fork} onChange={e => setFork(Number(e.target.value))} disabled={creating}>
                  <option value={0}>Story beginning (no inherited scenes)</option>
                  {active.scenes.map(scene => <option key={scene.scene_number} value={scene.scene_number}>Scene {scene.scene_number} — {scene.title}</option>)}
                </select>
                <p className="subtitle">{active.scenes.filter(scene => scene.scene_number <= fork).length} scenes will be inherited. The parent path stays unchanged.</p>
                {formError && <p className="ai-error" role="alert">{formError}</p>}
                <button type="submit" className="primary-button" disabled={creating || !name.trim()}>{creating ? "Creating…" : "Create branch"}</button>
              </motion.form>}
            </AnimatePresence>
            {!active.scenes.length && <p>No approved scenes yet.</p>}
            {active.scenes.map(scene => {
              const key = `${scene.branch_id ?? "main"}:${scene.id}`;
              const open = expanded === key;
              return <div key={key}><button type="button" className="ne-scene" aria-expanded={open} onClick={()=>setExpanded(open ? null : key)}><small>Scene {scene.scene_number} · { (scene.branch_id ?? null) === active.id ? "Original" : "Inherited" }</small><strong>{scene.title}</strong><small>{open ? "− Close scene" : "+ Read scene"}</small></button><AnimatePresence initial={false}>{open && <motion.div className="ne-prose" initial={reduced ? false : {opacity:0}} animate={{opacity:1}} exit={{opacity:0}}>{scene.content}</motion.div>}</AnimatePresence></div>;
            })}
          </motion.div>}
        </section>
      </div>
    </>}
  </motion.div>;
}
