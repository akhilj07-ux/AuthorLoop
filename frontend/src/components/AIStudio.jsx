import { useState, useRef, useEffect } from "react";
import { motion, AnimatePresence } from "motion/react";
const API_URL = "http://127.0.0.1:8000";
function AIStudio({ story, onBack, branchId = null }) {
    const [branchName, setBranchName] = useState(branchId === null ? "Main narrative" : `Branch ${branchId}`);
    useEffect(() => {
        if (branchId === null) return;
        const controller = new AbortController();
        fetch(`${API_URL}/stories/${story.id}/branches/${branchId}`, { signal: controller.signal })
            .then(response => { if (!response.ok) throw new Error("Unable to load branch name"); return response.json(); })
            .then(data => { if (!controller.signal.aborted) setBranchName(data.name || data.branch?.name || `Branch ${branchId}`); })
            .catch(() => {});
        return () => controller.abort();
    }, [story.id, branchId]);
    const [instructions, setInstructions] = useState("");
    const [wordCount, setWordCount] = useState(200);
    const [isGenerating, setIsGenerating] = useState(false);
    const [result, setResult] = useState(null);
    const [error, setError] = useState("");
    const [copied, setCopied] = useState(false);
    const [reviewStatus, setReviewStatus] = useState("draft");
    const [isEditing, setIsEditing] = useState(false);
    const [editedContent, setEditedContent] = useState("");
    const [version, setVersion] = useState(1);
    const [reviewMessage, setReviewMessage] = useState("");
    const [history, setHistory] = useState([]);
    const [feedback, setFeedback] = useState("");
    const [showRevision, setShowRevision] = useState(false);
    const [isRevising, setIsRevising] = useState(false);
    const [compareIndex, setCompareIndex] = useState(0);
    const [showComparison, setShowComparison] = useState(false);
    const [sceneTitle, setSceneTitle] = useState("");
    const [isSaving, setIsSaving] = useState(false);
    const [memory, setMemory] = useState(null);
    const [memoryError, setMemoryError] = useState("");
    const [memoryLoading, setMemoryLoading] = useState(true);
    const [memoryRefresh, setMemoryRefresh] = useState(0);
    useEffect(() => {
        const controller = new AbortController();
        async function loadMemory() {
            setMemoryLoading(true);
            setMemoryError("");
            setMemory(null);
            try {
                const response = await fetch(`${API_URL}/stories/${story.id}/memory${branchId === null ? "" : `?branch_id=${branchId}`}`, { signal: controller.signal });
                if (!response.ok) throw new Error("Unable to load narrative memory.");
                const data = await response.json();
                if (!controller.signal.aborted) setMemory(data);
            } catch (err) {
                if (!controller.signal.aborted) setMemoryError(err.message || "Unable to load narrative memory.");
            } finally {
                if (!controller.signal.aborted) setMemoryLoading(false);
            }
        }
        loadMemory();
        return () => controller.abort();
    }, [story.id, branchId, memoryRefresh]);
    const [assessment, setAssessment] = useState(null);
    const [assessmentError, setAssessmentError] = useState("");
    const [isAssessing, setIsAssessing] = useState(false);
    const [selectedIssues, setSelectedIssues] = useState([]);
    const [draftInstructions, setDraftInstructions] = useState("");
    const assessmentLock = useRef(false);
    const saveLock = useRef(false);
    const busy = isGenerating || isRevising || isSaving || isAssessing;
    const currentReport = assessment && assessment.result === result && assessment.storyId === story.id ? assessment.report : null;

    function resetAssessment() {
        setAssessment(null);
        setAssessmentError("");
        setSelectedIssues([]);
    }

    async function assessNarrative() {
        if (busy || assessmentLock.current || isEditing || !result || reviewStatus !== "draft") return;
        if (result.content.trim().length > 20000) {
            setAssessmentError("The draft exceeds the 20,000-character assessment limit.");
            return;
        }
        assessmentLock.current = true;
        resetAssessment();
        setIsAssessing(true);
        try {
            const response = await fetch(`${API_URL}/stories/${story.id}/assess`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    branch_id: branchId,
                    narrative: result.content,
                    author_instructions: draftInstructions || "Assess consistency with established story context.",
                }),
            });
            const data = await response.json();
            if (!response.ok) throw new Error(typeof data.detail === "string" ? data.detail : "Unable to assess the narrative.");
            if (!Array.isArray(data.issues) || !Array.isArray(data.completed_checks) || !data.completed_checks.includes("ai_assisted")) {
                throw new Error("The AI assessment was incomplete.");
            }
            setAssessment({ result, storyId: story.id, report: data });
        } catch (err) {
            setAssessmentError(`${err.message || "Assessment failed."} Your draft is unchanged. You can retry.`);
        } finally {
            assessmentLock.current = false;
            setIsAssessing(false);
        }
    }

    function prepareCorrections() {
        if (!currentReport || !selectedIssues.length || busy) return;
        const corrections = selectedIssues.map(index => {
            const issue = currentReport.issues[index];
            return `Review this passage: "${issue.evidence}"\nSuggested change: ${issue.suggested_fix}`;
        }).join("\n\n");
        const combined = [feedback.trim(), "Address the selected consistency findings while preserving unrelated story details:", corrections].filter(Boolean).join("\n\n");
        if (combined.length > 5000) {
            setAssessmentError("Selected corrections exceed the feedback limit. Select fewer issues or shorten existing feedback.");
            return;
        }
        setAssessmentError("");
        setFeedback(combined);
        setShowRevision(true);
    }

    function suggestTitle(content) {
        const firstLine = content.trim().split(/\r?\n/)[0]
            .replace(/^#+\s*/, "").replace(/^\*+|\*+$/g, "").trim();
        return firstLine && firstLine.length <= 100 ? firstLine : "Untitled scene";
    }

    function resetRevision() {
        setFeedback("");
        setShowRevision(false);
        setShowComparison(false);
    }

    function archiveCurrent() {
        setHistory(previous => [...previous, { version, result, draftInstructions }]);
        setCompareIndex(history.length);
    }

    async function reviseNarrative(event) {
        event.preventDefault();
        if (busy || isEditing || !result || reviewStatus !== "draft" || !feedback.trim()) return;
        if (result.content.trim().length > 20000) {
            setError("The narrative exceeds the 20,000-character revision limit.");
            return;
        }
        setIsRevising(true);
        setError("");
        try {
            const response = await fetch(`${API_URL}/stories/${story.id}/revise`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    branch_id: branchId,
                    original_content: result.content,
                    author_feedback: feedback.trim(),
                    target_word_count: Number(wordCount),
                }),
            });
            const data = await response.json();
            if (!response.ok) throw new Error(typeof data.detail === "string" ? data.detail : "Unable to revise the narrative.");
            if (typeof data.content !== "string" || !data.content.trim()) throw new Error("The AI returned an empty narrative.");
            archiveCurrent();
            resetAssessment();
            setDraftInstructions(feedback.trim());
            setResult(data);
            setEditedContent(data.content);
            setVersion(v => v + 1);
            setReviewStatus("draft");
            setCopied(false);
            resetRevision();
            setReviewMessage("AI revision completed. Compare it with your earlier drafts before approving.");
        } catch (err) {
            setError(err.message || "Revision failed. Your current draft is unchanged.");
        } finally {
            setIsRevising(false);
        }
    }

    function restoreVersion() {
        const selected = history[compareIndex];
        if (!selected || busy || isEditing || reviewStatus !== "draft") return;
        archiveCurrent();
        resetAssessment();
        setDraftInstructions(selected.draftInstructions || "");
        setResult(selected.result);
        setEditedContent(selected.result.content);
        setVersion(v => v + 1);
        setCopied(false);
        setError("");
        resetRevision();
        setReviewMessage(`Version ${selected.version} restored as a new draft.`);
    }

    async function generateScene(event) {
        event.preventDefault();
        if (!instructions.trim() || busy || isEditing) {
            return;
        }
        setIsGenerating(true);
        setError("");
        setCopied(false);
        try {
            const response = await fetch(`${API_URL}/stories/${story.id}/generate`, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({
                    branch_id: branchId,
                    author_instructions: instructions.trim(),
                    target_word_count: Number(wordCount),
                }),
            });
            const data = await response.json();
            if (!response.ok) {
                throw new Error(typeof data.detail === "string"
                    ? data.detail
                    : "Unable to generate the narrative.");
            }
            if (typeof data.content !== "string" || !data.content.trim()) {
                throw new Error("The AI returned an empty narrative.");
            }
            resetAssessment();
            setDraftInstructions(instructions.trim());
            setSceneTitle(suggestTitle(data.content));
            setHistory([]);
            setCompareIndex(0);
            resetRevision();
            setResult(data);
            setReviewStatus("draft");
            setIsEditing(false);
            setEditedContent(data.content);
            setVersion(1);
            setReviewMessage("");
        }
        catch (err) {
            setError(err.message || "Something went wrong.");
        }
        finally {
            setIsGenerating(false);
        }
    }
    async function copyNarrative() {
        if (!result)
            return;
        try {
            await navigator.clipboard.writeText(result.content);
            setCopied(true);
        }
        catch {
            setError("Unable to copy the narrative.");
        }
    }
    async function approveNarrative() {
        if (!result || reviewStatus !== "draft" || isEditing || busy || saveLock.current) return;
        const title = sceneTitle.trim();
        const content = result.content.trim();
        if (!title || title.length > 300 || !content || content.length > 20000) {
            setError("Enter a title (1–300 characters) and narrative (1–20,000 characters).");
            return;
        }
        saveLock.current = true;
        setIsSaving(true);
        setError("");
        setReviewMessage("");
        try {
            const response = await fetch(`${API_URL}/stories/${story.id}${branchId === null ? "" : `/branches/${branchId}`}/scenes`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ title, content, version }),
            });
            const data = await response.json();
            if (!response.ok) {
                throw new Error(typeof data.detail === "string" ? data.detail : "Unable to save the scene.");
            }
            resetRevision();
            setReviewStatus("approved");
            setMemoryRefresh(value => value + 1);
            setReviewMessage(`Scene ${data.scene_number} — ${data.title} saved permanently.`);
        } catch (err) {
            setError(`${err.message || "Saving failed."} Your draft is preserved. Check the saved scenes before retrying if the outcome is uncertain.`);
        } finally {
            saveLock.current = false;
            setIsSaving(false);
        }
    }
    function rejectNarrative() {
        if (!result || reviewStatus !== "draft" || isEditing) {
            return;
        }
        resetRevision();
        setReviewStatus("rejected");
        setReviewMessage("Draft rejected. You can generate an alternative scene.");
    }
    function startEditing() {
        if (!result || reviewStatus !== "draft") {
            return;
        }
        setEditedContent(result.content);
        resetRevision();
        setIsEditing(true);
        setReviewMessage("");
        setCopied(false);
    }
    function saveEdits() {
        if (!editedContent.trim()) {
            setError("The narrative cannot be empty.");
            return;
        }
        archiveCurrent();
        resetAssessment();
        setResult((previousResult) => ({
            ...previousResult,
            content: editedContent.trim(),
        }));
        setVersion((previousVersion) => previousVersion + 1);
        setIsEditing(false);
        setError("");
        setCopied(false);
        setReviewMessage("Your changes have been applied successfully.");
    }
    function cancelEditing() {
        setEditedContent(result.content);
        setIsEditing(false);
        setError("");
    }
    function clearDraft() {
        if (busy) return;
        setSceneTitle("");
        setHistory([]);
        setCompareIndex(0);
        resetRevision();
        resetAssessment();
        setDraftInstructions("");
        setResult(null);
        setReviewStatus("draft");
        setIsEditing(false);
        setEditedContent("");
        setVersion(1);
        setReviewMessage("");
        setCopied(false);
        setError("");
    }
    const suggestions = [
        {
            label: "Create suspense",
            prompt: "Write a suspenseful scene involving the established characters. Introduce an unexpected discovery and end with a cliffhanger.",
        },
        {
            label: "Character dialogue",
            prompt: "Write a dialogue-driven scene that explores conflicting motivations between the established characters.",
        },
        {
            label: "Unexpected twist",
            prompt: "Introduce an unexpected plot development while respecting the established story world and character personalities.",
        },
        {
            label: "Explore the world",
            prompt: "Write an atmospheric scene that explores an intriguing location within the established story setting.",
        },
    ];
    return (<motion.div className="ai-studio" initial={{ opacity: 0, x: 20 }} animate={{ opacity: 1, x: 0 }} transition={{ duration: 0.35 }}>
      <button type="button" className="back-button" onClick={onBack} disabled={busy || isEditing}>
        ← Back to Story Workspace
      </button>

      <header className="workspace-header">
        <p className="eyebrow">
          AI NARRATIVE STUDIO
        </p>

        <h1>{story.title}</h1>

        <p className="workspace-description">
          {story.genre} · {story.setting}
        </p>
        <p className="feature-available">Active path: {branchName}</p>
        {branchId !== null && <p className="subtitle">Approved scenes are saved only to this selected branch.</p>}
      </header>

      <div className="ai-studio-layout">

        <section className="ai-control-panel">
          <div className="ai-panel-heading">
            <span className="ai-studio-icon">✨</span>

            <div>
              <h2>Bring your story to life</h2>
              <p className="subtitle">
                You direct. AI creates.
              </p>
            </div>
          </div>

          <form onSubmit={generateScene}>

            <label className="ai-field-label" htmlFor="creative-instructions">
              Creative direction
            </label>

            <textarea id="creative-instructions" className="ai-instructions" placeholder="Describe what you would like to happen in the next scene..." value={instructions} onChange={(event) => setInstructions(event.target.value)} maxLength={5000} rows={7} required disabled={busy || isEditing}/>

            <div className="ai-character-count">
              {instructions.length} / 5000
            </div>

            <p className="ai-field-label">
              Need some inspiration?
            </p>

            <div className="ai-suggestions">
              {suggestions.map((suggestion) => (<motion.button key={suggestion.label} type="button" className="ai-suggestion" whileHover={{ scale: 1.04 }} whileTap={{ scale: 0.97 }} disabled={busy || isEditing} onClick={() => setInstructions(suggestion.prompt)}>
                  {suggestion.label}
                </motion.button>))}
            </div>

            <div className="ai-length-heading">
              <label className="ai-field-label" htmlFor="word-count">
                Target scene length
              </label>

              <span>{wordCount} words</span>
            </div>

            <input id="word-count" className="ai-length-slider" type="range" min="50" max="1000" step="50" value={wordCount} onChange={(event) => setWordCount(Number(event.target.value))} disabled={busy || isEditing}/>

            <div className="ai-range-labels">
              <span>50 words</span>
              <span>1000 words</span>
            </div>

            <section className="ai-memory-panel" aria-label="Narrative memory" aria-busy={memoryLoading}>
              <div className="ai-memory-heading">
                <h3>🧠 Narrative Memory</h3>
                <button type="button" className="ai-secondary-button" disabled={memoryLoading || busy} onClick={() => setMemoryRefresh(value => value + 1)}>Refresh</button>
              </div>
              <p>Preview of saved context for the next AI request.</p>
              {memoryLoading ? <p role="status">Loading memory…</p> : memoryError ? <p role="alert">{memoryError} You can still generate a scene.</p> : memory && memory.story_id === story.id && (memory.branch_id ?? null) === branchId ? <>
                <div className="ai-memory-stats">
                  <div><strong>{memory.total_scenes}</strong><span>Approved scenes</span></div>
                  <div><strong>{memory.character_count}</strong><span>Characters</span></div>
                  <div><strong>{memory.included_scenes.length}</strong><span>Included scenes</span></div>
                  <div><strong>{memory.omitted_scene_count}</strong><span>Omitted scenes</span></div>
                </div>
                <p>{memory.content_characters.toLocaleString()} / {memory.max_content_characters.toLocaleString()} narrative characters</p>
                <progress aria-label="Narrative content capacity" value={memory.content_characters} max={memory.max_content_characters} />
                <p>Up to {memory.max_scenes} recent complete scenes.</p>
                {memory.included_scenes.length ? <ol className="ai-memory-scenes">
                  {memory.included_scenes.map(scene => <li key={scene.scene_number}>Scene {scene.scene_number} · {scene.title}</li>)}
                </ol> : <p>No approved scenes included yet.</p>}
                {memory.omitted_scene_count > 0 && <p>Older omitted scenes remain saved in the timeline.</p>}
              </> : null}
              <p className="ai-memory-note">Separate character secret fields are excluded. Approved scene text may contain sensitive story details.</p>
            </section>

            <motion.button type="submit" className="ai-generate-button" disabled={busy ||
            isEditing ||
            !instructions.trim()} whileHover={!busy
            ? { scale: 1.02 }
            : undefined} whileTap={{ scale: 0.98 }}>
              {isGenerating
            ? "Generating narrative..."
            : "✨ Generate narrative"}
            </motion.button>

          </form>

          {error && (<div className="ai-error" role="alert">
              {error}
            </div>)}
        </section>

        <section className="ai-output-panel" aria-live="polite" aria-busy={busy}>
          <AnimatePresence mode="wait">

            {(isGenerating || isRevising || isSaving) ? (<motion.div key="loading" className="ai-loading-state" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
                <motion.div className="ai-loading-orb" animate={{
                scale: [1, 1.15, 1],
                opacity: [0.6, 1, 0.6],
            }} transition={{
                duration: 2,
                repeat: Infinity,
            }}>
                  ✨
                </motion.div>

                <h2>{isSaving ? "Saving your scene" : isRevising ? "Revising your narrative" : "Creating your narrative"}</h2>

                <p>
                  {isSaving ? "Adding your approved narrative to the story timeline..." : isRevising ? "Applying your feedback while preserving story context..." : "Bringing your characters and story world together..."}
                </p>

                <div className="ai-loading-dots">
                  {[0, 1, 2].map((index) => (<motion.span key={index} animate={{
                    y: [0, -8, 0],
                    opacity: [0.4, 1, 0.4],
                }} transition={{
                    duration: 0.8,
                    delay: index * 0.15,
                    repeat: Infinity,
                }}/>))}
                </div>
              </motion.div>) : result ? (<motion.div key="result" className="ai-result" initial={{ opacity: 0, y: 15 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.5 }}>
                
        <div className="ai-result-header">
  <div>
    <p className="eyebrow">
      AUTHOR REVIEW STUDIO
    </p>

    <span className="ai-version-label">
      Version {version}
    </span>
  </div>

  <span className={`ai-review-badge ${reviewStatus}`}>
    {reviewStatus === "approved"
                ? "✓ Saved"
                : reviewStatus === "rejected"
                    ? "Rejected"
                    : "Draft"}
  </span>
        </div>


                
            {isEditing ? (<div className="ai-editor">
    <label className="ai-field-label" htmlFor="narrative-editor">
      Edit your narrative
    </label>

    <textarea id="narrative-editor" className="ai-narrative-editor" value={editedContent} onChange={(event) => setEditedContent(event.target.value)} rows={15}/>

    <div className="ai-editor-actions">
      <button type="button" className="ai-review-button approve" onClick={saveEdits} disabled={!editedContent.trim()}>
        ✓ Save changes
      </button>

      <button type="button" className="ai-secondary-button" onClick={cancelEditing}>
        Cancel
      </button>
    </div>
  </div>) : (<div className="ai-narrative">
    {result.content}
  </div>)}


                <div className="ai-metrics">
                  <div>
                    <span>Last AI call time</span>
                    <strong>
                      {result.duration_seconds}s
                    </strong>
                  </div>

                  <div>
                    <span>AI call tokens</span>
                    <strong>
                      {result.total_tokens}
                    </strong>
                  </div>

                  <div>
                    <span>Words</span>
                    <strong>
                      {result.content
                .trim()
                .split(/\s+/).length}
                    </strong>
                  </div>
                </div>

                <p className="ai-model-info">
                  Model: {result.model}
                  {result.fallback_used
                ? " · Fallback model"
                : ""}
                </p>

                
            {reviewStatus === "draft" && !isEditing && (
              <section className="ai-consistency-panel" aria-label="Narrative consistency" aria-busy={isAssessing}>
                <div className="ai-consistency-heading">
                  <h3>🛡 Narrative Consistency</h3>
                  <button type="button" className="ai-secondary-button" onClick={assessNarrative} disabled={busy}>
                    {isAssessing ? "Checking…" : currentReport ? "Check again" : "Check consistency"}
                  </button>
                </div>
                <p>AI-assisted review of this draft against saved story context. Findings are advisory.</p>
                {isAssessing && <motion.p role="status" animate={{ opacity: [0.5, 1, 0.5] }} transition={{ duration: 1.5, repeat: Infinity }}>Checking characters, setting and narrative continuity…</motion.p>}
                {assessmentError && <div className="ai-error" role="alert">{assessmentError}</div>}
                {currentReport && <motion.div initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }}>
                  <p>AI assessment completed · Version {version}</p>
                  <div className="ai-consistency-stats">
                    {["error", "warning", "info"].map(severity => <div key={severity} className={severity}><strong>{currentReport.issues.filter(issue => issue.severity === severity).length}</strong><span>{severity === "info" ? "Info" : severity === "error" ? "Errors" : "Warnings"}</span></div>)}
                  </div>
                  {!currentReport.issues.length && <p className="ai-consistency-clear">No issues detected by the AI. This does not guarantee consistency.</p>}
                  {currentReport.issues.map((issue, index) => <article key={index} className={`ai-consistency-issue ${issue.severity}`}>
                    <details>
                      <summary>{issue.category} · {issue.severity} — Finding {index + 1}</summary>
                      <p>{issue.description}</p>
                      <h4>Evidence from draft</h4>
                      <blockquote>{issue.evidence}</blockquote>
                      <h4>Suggested correction</h4>
                      <p>{issue.suggested_fix}</p>
                    </details>
                    <label><input type="checkbox" disabled={busy} checked={selectedIssues.includes(index)} onChange={event => setSelectedIssues(previous => event.target.checked ? [...previous, index] : previous.filter(value => value !== index))} /> Include in revision feedback</label>
                  </article>)}
                  {currentReport.issues.length > 0 && <button type="button" className="ai-secondary-button" disabled={busy || !selectedIssues.length} onClick={prepareCorrections}>Prepare revision ({selectedIssues.length} selected)</button>}
                  <p>Only AI-assisted checks were run. You decide whether to revise or approve.</p>
                </motion.div>}
              </section>
            )}

            {reviewStatus === "draft" && !isEditing && (<div className="ai-review-section">
    <h3>Your decision</h3>

    <p className="ai-review-description">
      Review the generated narrative before
      accepting it into your story.
    </p>

    <label className="ai-field-label" htmlFor="scene-title">Scene title</label>
    <input id="scene-title" className="ai-instructions" type="text" value={sceneTitle}
      onChange={event => setSceneTitle(event.target.value)} maxLength={300} disabled={busy} />
    <div className="ai-review-actions">
      <motion.button type="button" className="ai-review-button approve" whileHover={{ scale: 1.03 }} whileTap={{ scale: 0.97 }} onClick={approveNarrative} disabled={busy || !sceneTitle.trim()}>
        ✓ Approve & Save Scene
      </motion.button>

      <motion.button type="button" className="ai-review-button edit" whileHover={{ scale: 1.03 }} whileTap={{ scale: 0.97 }} onClick={startEditing} disabled={busy}>
        ✎ Edit narrative
      </motion.button>

      <motion.button type="button" className="ai-review-button edit" whileHover={{ scale: 1.03 }} whileTap={{ scale: 0.97 }} disabled={busy} onClick={() => { setShowRevision(v => !v); setError(""); }}>
        ✨ Request revision
      </motion.button>
      <motion.button type="button" className="ai-review-button reject" whileHover={{ scale: 1.03 }} whileTap={{ scale: 0.97 }} onClick={rejectNarrative} disabled={busy}>
        ✕ Reject draft
      </motion.button>
    </div>
  </div>)}

        {showRevision && reviewStatus === "draft" && !isEditing && (
          <motion.form className="ai-review-section" onSubmit={reviseNarrative} initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }}>
            <label className="ai-field-label" htmlFor="revision-feedback">Author feedback</label>
            <textarea id="revision-feedback" className="ai-instructions" rows={4} maxLength={5000} value={feedback} onChange={event => setFeedback(event.target.value)} placeholder="What should change? What should stay the same?" disabled={busy} required />
            <p className="ai-character-count">{feedback.length} / 5000 · Target: {wordCount} words</p>
            <button type="submit" className="ai-generate-button" disabled={busy || !feedback.trim()}>✨ Generate revision</button>
          </motion.form>
        )}
        {history.length > 0 && !isEditing && (
          <section className="ai-review-section">
            <h3>Version history</h3>
            <label className="ai-field-label" htmlFor="compare-version">Select an earlier draft</label>
            <select id="compare-version" className="ai-instructions" value={compareIndex} onChange={event => setCompareIndex(Number(event.target.value))}>
              {history.map((entry, index) => <option key={entry.version} value={index}>Version {entry.version}</option>)}
            </select>
            <div className="ai-result-actions">
              <button type="button" className="ai-secondary-button" onClick={() => setShowComparison(v => !v)}>{showComparison ? "Hide comparison" : "Compare versions"}</button>
              {reviewStatus === "draft" && <button type="button" className="ai-secondary-button" onClick={restoreVersion} disabled={busy}>Restore selected version</button>}
            </div>
            {showComparison && history[compareIndex] && (
              <div className="ai-review-section">
                <h3>Earlier draft · Version {history[compareIndex].version}</h3>
                <div className="ai-narrative">{history[compareIndex].result.content}</div>
                <h3>Current draft · Version {version}</h3>
                <div className="ai-narrative">{result.content}</div>
              </div>
            )}
          </section>
        )}
        <AnimatePresence>
  {reviewMessage && (<motion.div className={`ai-review-message ${reviewStatus}`} initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }} role="status">
      {reviewMessage}
    </motion.div>)}
        </AnimatePresence>

        <div className="ai-result-actions">
  <button type="button" className="ai-secondary-button" onClick={copyNarrative} disabled={isEditing}>
    {copied ? "✓ Copied" : "Copy narrative"}
  </button>

  <button type="button" className="ai-secondary-button" onClick={clearDraft} disabled={isEditing || busy}>
    {reviewStatus === "approved" ? "Clear saved scene from view" : "Clear scene"}
  </button>
        </div>

        <p className="ai-review-note">
  {reviewStatus === "approved"
                ? "Approved and saved to the database. Clearing this view will not delete the saved scene."
                : reviewStatus === "rejected"
                    ? "This draft has been rejected by the author."
                    : "This narrative is awaiting author approval."}
        </p>

              </motion.div>) : (<motion.div key="empty" className="ai-empty-state" initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
                <div className="ai-empty-icon">
                  📖
                </div>

                <h2>Your next chapter awaits</h2>

                <p>
                  Describe your vision and let
                  AuthorLoop bring it to life.
                </p>
              </motion.div>)}

          </AnimatePresence>
        </section>

      </div>
    </motion.div>);
}
export default AIStudio;
