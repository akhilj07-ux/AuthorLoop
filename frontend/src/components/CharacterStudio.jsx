
import { useEffect, useState } from "react";
import { motion, AnimatePresence } from "motion/react";

const API_URL = "http://127.0.0.1:8000";

const EMPTY_CHARACTER = {
  name: "",
  occupation: "",
  personality: "",
  background: "",
  motivation: "",
  secret: "",
};

const CHARACTER_FIELDS = [
  {
    name: "name",
    label: "Character name",
    placeholder: "e.g. Sarah Collins",
  },
  {
    name: "occupation",
    label: "Occupation",
    placeholder: "e.g. Investigative Journalist",
  },
  {
    name: "personality",
    label: "Personality",
    placeholder: "Describe their personality...",
  },
  {
    name: "background",
    label: "Background",
    placeholder: "What is their history?",
    multiline: true,
  },
  {
    name: "motivation",
    label: "Motivation",
    placeholder: "What drives this character?",
    multiline: true,
  },
  {
    name: "secret",
    label: "Hidden secret",
    placeholder: "What are they hiding?",
    multiline: true,
  },
];

function CharacterStudio({ story, onBack }) {
  const [characters, setCharacters] = useState([]);
  const [draft, setDraft] = useState({
    ...EMPTY_CHARACTER,
  });

  const [showForm, setShowForm] = useState(false);
  const [isLoading, setIsLoading] = useState(true);
  const [isCreating, setIsCreating] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [revealedSecrets, setRevealedSecrets] = useState({});

  const endpoint =
    `${API_URL}/stories/${story.id}/characters`;

  // Retrieve existing characters
  useEffect(() => {
    const controller = new AbortController();

    async function loadCharacters() {
      setIsLoading(true);
      setError("");

      try {
        const response = await fetch(endpoint, {
          signal: controller.signal,
        });

        if (!response.ok) {
          throw new Error("Unable to load characters.");
        }

        const data = await response.json();

        setCharacters(data.characters);
      } catch (err) {
        if (err.name !== "AbortError") {
          setError(err.message);
        }
      } finally {
        if (!controller.signal.aborted) {
          setIsLoading(false);
        }
      }
    }

    loadCharacters();

    return () => controller.abort();
  }, [endpoint]);

  // Update an individual form field
  function updateField(field, value) {
    setDraft((previous) => ({
      ...previous,
      [field]: value,
    }));
  }

  // Create a new character
  async function createCharacter(event) {
    event.preventDefault();

    setError("");
    setMessage("");

    const payload = Object.fromEntries(
      Object.entries(draft).map(
        ([key, value]) => [key, value.trim()]
      )
    );

    if (Object.values(payload).some(
      (value) => !value
    )) {
      setError("Please complete all character fields.");
      return;
    }

    setIsCreating(true);

    try {
      const response = await fetch(endpoint, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(payload),
      });

      const data = await response.json();

      if (!response.ok) {
        const detail =
          typeof data.detail === "string"
            ? data.detail
            : "Please check the character information.";

        throw new Error(detail);
      }

      setCharacters((previous) => [
        ...previous,
        data.character,
      ]);

      setDraft({ ...EMPTY_CHARACTER });
      setShowForm(false);
      setMessage(data.message);
    } catch (err) {
      setError(err.message);
    } finally {
      setIsCreating(false);
    }
  }

  // Reveal or hide an individual secret
  function toggleSecret(characterId) {
    setRevealedSecrets((previous) => ({
      ...previous,
      [characterId]: !previous[characterId],
    }));
  }

  // Generate character initials
  function getInitials(name) {
    return name
      .split(/\s+/)
      .filter(Boolean)
      .slice(0, 2)
      .map((part) => part[0].toUpperCase())
      .join("");
  }

  return (
    <motion.div
      className="character-studio"
      initial={{ opacity: 0, x: 20 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ duration: 0.35 }}
    >
      <button
        type="button"
        className="back-button"
        onClick={onBack}
      >
        ← Back to Story Workspace
      </button>

      <header className="character-studio-header">
        <div>
          <p className="eyebrow">
            {story.title.toUpperCase()} / CHARACTERS
          </p>

          <h1>Character Studio</h1>

          <p className="subtitle">
            Bring your narrative world to life.
          </p>

          <p className="character-count">
            {characters.length}{" "}
            {characters.length === 1
              ? "character"
              : "characters"} in your world
          </p>
        </div>

        <button
          type="button"
          className="primary-button"
          disabled={isCreating}
          onClick={() => {
            setShowForm(!showForm);
            setError("");
            setMessage("");
          }}
        >
          {showForm
            ? "Cancel"
            : "+ New Character"}
        </button>
      </header>

      {error && (
        <p className="character-error" role="alert">
          {error}
        </p>
      )}

      {message && (
        <p
          className="character-success"
          role="status"
        >
          {message}
        </p>
      )}

      <AnimatePresence>
        {showForm && (
          <motion.section
            className="panel character-form"
            initial={{ opacity: 0, y: -15 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -15 }}
            transition={{ duration: 0.25 }}
          >
            <h2>Create a character</h2>

            <p>
              Define who they are, what drives them,
              and what they are hiding.
            </p>

            <form onSubmit={createCharacter}>
              <div className="character-form-grid">
                {CHARACTER_FIELDS.map((field) => (
                  <div
                    key={field.name}
                    className={
                      field.multiline
                        ? "character-field full-width"
                        : "character-field"
                    }
                  >
                    <label htmlFor={field.name}>
                      {field.name === "secret"
                        ? "🔒 "
                        : ""}
                      {field.label}
                    </label>

                    {field.multiline ? (
                      <textarea
                        id={field.name}
                        value={draft[field.name]}
                        placeholder={field.placeholder}
                        rows={3}
                        required
                        disabled={isCreating}
                        onChange={(event) =>
                          updateField(
                            field.name,
                            event.target.value
                          )
                        }
                      />
                    ) : (
                      <input
                        id={field.name}
                        type="text"
                        value={draft[field.name]}
                        placeholder={field.placeholder}
                        required
                        disabled={isCreating}
                        onChange={(event) =>
                          updateField(
                            field.name,
                            event.target.value
                          )
                        }
                      />
                    )}
                  </div>
                ))}
              </div>

              <button
                type="submit"
                className="primary-button"
                disabled={isCreating}
              >
                {isCreating
                  ? "Creating character..."
                  : "✦ Create Character"}
              </button>
            </form>
          </motion.section>
        )}
      </AnimatePresence>

      <section className="character-list-section">
        <h2>Your Characters</h2>

        {isLoading ? (
          <p className="empty-message">
            Loading characters...
          </p>
        ) : characters.length === 0 ? (
          <div className="character-empty-state">
            <div className="character-empty-icon">
              👥
            </div>

            <h3>Your story is waiting for its cast.</h3>

            <p>
              Create your first character to begin
              developing this world.
            </p>

            <button
              type="button"
              className="primary-button"
              onClick={() => setShowForm(true)}
            >
              + Create First Character
            </button>
          </div>
        ) : (
          <div className="character-grid">
            <AnimatePresence>
              {characters.map((character, index) => (
                <motion.article
                  className="character-card"
                  key={character.id}
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -20 }}
                  transition={{
                    duration: 0.3,
                    delay: Math.min(index * 0.08, 0.4),
                  }}
                  whileHover={{ y: -4 }}
                >
                  <div className="character-card-header">
                    <div className="character-avatar">
                      {getInitials(character.name)}
                    </div>

                    <div>
                      <h3>{character.name}</h3>

                      <p className="character-occupation">
                        {character.occupation}
                      </p>
                    </div>
                  </div>

                  <div className="character-detail">
                    <h4>Personality</h4>
                    <p>{character.personality}</p>
                  </div>

                  <div className="character-detail">
                    <h4>Background</h4>
                    <p>{character.background}</p>
                  </div>

                  <div className="character-detail">
                    <h4>Motivation</h4>
                    <p>{character.motivation}</p>
                  </div>

                  <div className="character-secret">
                    <div className="character-secret-header">
                      <span>🔒 Hidden Secret</span>

                      <button
                        type="button"
                        className="secret-toggle"
                        aria-expanded={
                          Boolean(
                            revealedSecrets[character.id]
                          )
                        }
                        onClick={() =>
                          toggleSecret(character.id)
                        }
                      >
                        {revealedSecrets[character.id]
                          ? "Hide"
                          : "Reveal"}
                      </button>
                    </div>

                    <AnimatePresence initial={false}>
                      {revealedSecrets[character.id] && (
                        <motion.p
                          initial={{ opacity: 0 }}
                          animate={{ opacity: 1 }}
                          exit={{ opacity: 0 }}
                        >
                          {character.secret}
                        </motion.p>
                      )}
                    </AnimatePresence>
                  </div>
                </motion.article>
              ))}
            </AnimatePresence>
          </div>
        )}
      </section>
    </motion.div>
  );
}

export default CharacterStudio;
