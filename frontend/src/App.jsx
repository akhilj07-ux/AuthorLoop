
import { useEffect, useState } from "react";
import { motion, AnimatePresence } from "motion/react";
import "./App.css";
import StoryWorkspace from "./components/StoryWorkspace";

const API_URL = "http://127.0.0.1:8000";

function App() {
  // Story creation form
  const [storyTitle, setStoryTitle] = useState("");
  const [storyGenre, setStoryGenre] = useState("");
  const [storySetting, setStorySetting] = useState("");

  // Application state
  const [message, setMessage] = useState("");
  const [isCreating, setIsCreating] = useState(false);
  const [stories, setStories] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [selectedStory, setSelectedStory] = useState(null);

  // Retrieve stories from FastAPI
  async function loadStories() {
    try {
      const response = await fetch(`${API_URL}/stories`);

      if (!response.ok) {
        throw new Error("Could not load stories.");
      }

      const data = await response.json();

      setStories(data.stories);
    } catch (error) {
      console.error("Error loading stories:", error);

      setMessage("Unable to load stories from the backend.");
    } finally {
      setIsLoading(false);
    }
  }

  // Load stories when the dashboard opens
  useEffect(() => {
    loadStories();
  }, []);

  // Create a new story
  async function createStory(event) {
    event.preventDefault();

    if (
      !storyTitle.trim() ||
      !storyGenre.trim() ||
      !storySetting.trim()
    ) {
      setMessage("Please complete all three fields.");
      return;
    }

    setIsCreating(true);
    setMessage("Creating your story...");

    try {
      const response = await fetch(`${API_URL}/stories`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          title: storyTitle.trim(),
          genre: storyGenre.trim(),
          setting: storySetting.trim(),
        }),
      });

      if (!response.ok) {
        throw new Error("The story could not be created.");
      }

      const data = await response.json();

      // Refresh the dashboard
      await loadStories();

      // Show success message
      setMessage(data.message);

      // Reset the form
      setStoryTitle("");
      setStoryGenre("");
      setStorySetting("");
    } catch (error) {
      setMessage(
        error instanceof Error
          ? error.message
          : "An unexpected error occurred."
      );
    } finally {
      setIsCreating(false);
    }
  }


if (selectedStory) {
  return (
    <div className="app-layout">
      <main className="main-content">
        <StoryWorkspace
          key={selectedStory.title}
          story={selectedStory}
          onBack={() => setSelectedStory(null)}
        />
      </main>
    </div>
  );
}


  return (
    <div className="app-layout">

      {/* Sidebar */}
      <aside className="sidebar">

        <div className="logo">
          ✦ AuthorLoop
        </div>

        <nav className="navigation">
          <div className="nav-item active">
            📚 My Stories
          </div>

          <div className="nav-item">
            👥 Characters
          </div>

          <div className="nav-item">
            ✨ AI Studio
          </div>
        </nav>

        <div className="sidebar-footer">
          Human-guided AI storytelling
        </div>

      </aside>

      {/* Main content */}
      <main className="main-content">

        {/* Dashboard header */}
        <header className="page-header">
          <div>
            <p className="eyebrow">
              YOUR CREATIVE WORKSPACE
            </p>

            <h1>Welcome to AuthorLoop</h1>

            <p className="subtitle">
              Create worlds, shape characters,
              and guide every story.
            </p>
          </div>
        </header>

        {/* Dashboard panels */}
        <section className="dashboard-grid">

          {/* Story creation panel */}
          <div className="panel">

            <h2>Create a new story</h2>

            <p>
              Every great story begins with an idea.
            </p>

            <form onSubmit={createStory}>

              <label htmlFor="story-title">
                Story title
              </label>

              <input
                id="story-title"
                type="text"
                placeholder="e.g. The Hidden Letter"
                value={storyTitle}
                onChange={(e) =>
                  setStoryTitle(e.target.value)
                }
                required
              />

              <label htmlFor="story-genre">
                Genre
              </label>

              <input
                id="story-genre"
                type="text"
                placeholder="e.g. Mystery"
                value={storyGenre}
                onChange={(e) =>
                  setStoryGenre(e.target.value)
                }
                required
              />

              <label htmlFor="story-setting">
                Setting
              </label>

              <input
                id="story-setting"
                type="text"
                placeholder="e.g. Victorian London"
                value={storySetting}
                onChange={(e) =>
                  setStorySetting(e.target.value)
                }
                required
              />

              <button
                type="submit"
                className="primary-button"
                disabled={isCreating}
              >
                {isCreating
                  ? "Creating Story..."
                  : "✦ Create Story"}
              </button>

            </form>

            {message && (
              <p
                role="status"
                aria-live="polite"
                className="form-message"
              >
                {message}
              </p>
            )}

          </div>

          {/* Featured panel */}
          <div className="panel featured-panel">

            <p className="eyebrow">
              YOUR NEXT ADVENTURE
            </p>

            <h2>
              Stories that evolve with you.
            </h2>

            <p>
              Build your narrative world,
              collaborate with AI,
              and remain in control of every
              creative decision.
            </p>

            <div className="feature-tags">
              <span>Interactive Worlds</span>
              <span>AI Assistance</span>
              <span>Author Control</span>
            </div>

          </div>

        </section>




























        {/* My Stories section */}
        <section className="stories-section">

          <h2>My Stories</h2>

          {/* Loading state */}
          {isLoading ? (
            <p className="empty-message">
              Loading your stories...
            </p>
          ) : stories.length === 0 ? (

            /* Empty state */
            <p className="empty-message">
              No stories yet. Create your first story above!
            </p>

          ) : (

            /* Animated story cards */
            <div className="stories-grid">

              <AnimatePresence>
                {stories.map((story) => (


<motion.div
  className="story-card"
  key={story.title}
  initial={{ opacity: 0, y: 20 }}
  animate={{ opacity: 1, y: 0 }}
  exit={{ opacity: 0, y: -20 }}
  transition={{ duration: 0.35 }}
  whileHover={{ scale: 1.02 }}
  whileTap={{ scale: 0.98 }}
  onClick={() => setSelectedStory(story)}
  role="button"
  tabIndex={0}
  onKeyDown={(event) => {
    if (event.key === "Enter" || event.key === " ") {
      event.preventDefault();
      setSelectedStory(story);
    }
  }}
>


                    <div className="story-icon">
                      📖
                    </div>

                    <h3>{story.title}</h3>

                    <p>
                      {story.genre} · {story.setting}
                    </p>

                    <span className="story-status">
                      Story world created
                    </span>

                  </motion.div>

                ))}
              </AnimatePresence>

            </div>

          )}

        </section>

      </main>

    </div>
  );
}

export default App;
