
import { useState } from "react";
import { motion } from "motion/react";
import CharacterStudio from "./CharacterStudio";
import AIStudio from "./AIStudio";
import NarrativeTimeline from "./NarrativeTimeline";
import NarrativeExplorer from "./NarrativeExplorer";

function StoryWorkspace({ story, onBack }) {
  const [activeSection, setActiveSection] =
    useState("overview");

  const [branchId, setBranchId] = useState(null);

  const workspaceFeatures = [
    { id: "explorer", icon: "⑂", title: "Narrative Explorer", description: "Explore alternative story paths and their approved scenes.", available: true },
    {
      id: "characters",
      icon: "👥",
      title: "Characters",
      description:
        "Create and develop your story's characters.",
      available: true,
    },
    {
      id: "events",
      icon: "📖",
      title: "Narrative Timeline",
      description:
        "Browse and read your approved story scenes.",
      available: true,
    },
    {
      id: "rules",
      icon: "🛡️",
      title: "Narrative Rules",
      description:
        "Define rules and maintain story consistency.",
      available: false,
    },
    {
      id: "ai",
      icon: "✨",
      title: "AI Studio",
      description:
        "Generate, review and refine AI-powered scenes.",
      available: true,
    },
  ];

  if (activeSection === "explorer") {
    return <NarrativeExplorer story={story} initialBranchId={branchId} onOpenTimeline={id => { setBranchId(id); setActiveSection("events"); }} onBack={() => setActiveSection("overview")} />;
  }

  if (activeSection === "events") {
    return <NarrativeTimeline story={story} branchId={branchId} onBranchChange={setBranchId} onBack={() => setActiveSection("overview")} onOpenAI={() => setActiveSection("ai")} />;
  }

  // Open the Character Studio
  if (activeSection === "characters") {
    return (
      <CharacterStudio
        story={story}
        onBack={() => setActiveSection("overview")}
      />
    );
  }

if (activeSection === "ai") {
  return (
    <AIStudio
      key={`${story.id}:${branchId ?? "main"}`}
      branchId={branchId}
      story={story}
      onBack={() => setActiveSection("events")}
    />
  );
}


  return (
    <motion.div
      className="workspace-container"
      initial={{ opacity: 0, x: 20 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ duration: 0.35 }}
    >
      <button
        type="button"
        className="back-button"
        onClick={onBack}
      >
        ← Back to My Stories
      </button>

      <header className="workspace-header">
        <p className="eyebrow">
          YOUR STORY WORKSPACE
        </p>

        <h1>{story.title}</h1>

        <p className="workspace-description">
          {story.genre} · {story.setting}
        </p>
      </header>

      <section className="workspace-section">
        <h2>Develop your story</h2>

        <p className="subtitle">
          Everything you need to bring your
          narrative world to life.
        </p>

        <div className="workspace-grid">
          {workspaceFeatures.map((feature, index) => (
            <motion.button
              type="button"
              key={feature.id}
              className={
                feature.available
                  ? "workspace-card available"
                  : "workspace-card unavailable"
              }
              disabled={!feature.available}
              initial={{ opacity: 0, y: 15 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{
                duration: 0.3,
                delay: index * 0.08,
              }}
              whileHover={
                feature.available
                  ? { scale: 1.02 }
                  : undefined
              }
              whileTap={
                feature.available
                  ? { scale: 0.98 }
                  : undefined
              }
              onClick={() =>
                setActiveSection(feature.id)
              }
            >
              <div className="workspace-icon">
                {feature.icon}
              </div>

              <h3>{feature.title}</h3>

              <p>{feature.description}</p>

              <span
                className={
                  feature.available
                    ? "feature-available"
                    : "coming-soon"
                }
              >
                {feature.available
                  ? "Open Studio →"
                  : "Coming soon"}
              </span>
            </motion.button>
          ))}
        </div>
      </section>
    </motion.div>
  );
}

export default StoryWorkspace;
