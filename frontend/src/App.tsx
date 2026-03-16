/**
 * App.tsx — DreamFrame v2 root component.
 *
 * Integrates all agents: voice narration, panel editing,
 * mood-adaptive UI, and choose-your-own-adventure branching.
 */

import { useState, useCallback } from "react";
import {
  PencilSimple,
  Microphone,
  MicrophoneSlash,
  Users,
  WarningCircle,
  ArrowCounterClockwise,
  Camera,
  BookOpen,
} from "@phosphor-icons/react";
import Header from "./components/Header";
import StoryInput from "./components/StoryInput";
import PhotoUpload from "./components/PhotoUpload";
import StyleSelector from "./components/StyleSelector";
import ComicPage from "./components/ComicPage";
import PanelEditor from "./components/PanelEditor";
import CinematicReader from "./components/CinematicReader";
import StoryBranches from "./components/StoryBranches";
import ShareBar from "./components/ShareBar";
import AgentStatus from "./components/AgentStatus";
import { useStoryStream } from "./hooks/useStoryStream";
import { useVoiceNarration } from "./hooks/useVoiceNarration";
import { useMoodTheme } from "./hooks/useMoodTheme";
import type { PanelData, StoryBranch } from "./types";

export default function App() {
  const [selectedStyle, setSelectedStyle] = useState("noir");
  const [inputMode, setInputMode] = useState<"text" | "voice" | "photo">("text");
  const [editingPanel, setEditingPanel] = useState<PanelData | null>(null);
  const [isReadingMode, setIsReadingMode] = useState(false);

  const stream = useStoryStream();

  // Apply mood-based CSS theming
  useMoodTheme(stream.moodTheme);

  // Voice narration — auto-generates panels as user speaks
  const voice = useVoiceNarration({
    sentencesPerTrigger: 2,
    onTrigger: (sentences) => {
      const prompt = sentences.join(" ");
      stream.generate(prompt, selectedStyle, 2, stream.sessionId, true);
    },
  });

  const handleGenerate = useCallback(
    (prompt: string) => {
      stream.generate(prompt, selectedStyle, 4);
    },
    [stream, selectedStyle],
  );

  const handleGenerateFromImage = useCallback(
    (imageB64: string, prompt: string) => {
      stream.generateFromImage(imageB64, prompt, selectedStyle, 4);
    },
    [stream, selectedStyle],
  );

  const handleBranchSelect = useCallback(
    (branch: StoryBranch) => {
      stream.generate(
        branch.description,
        selectedStyle,
        4,
        stream.sessionId,
        true,
      );
    },
    [stream, selectedStyle],
  );

  const handlePanelClick = useCallback((panel: PanelData) => {
    if (panel.image_base64) {
      setEditingPanel(panel);
    }
  }, []);

  return (
    <div className="app">
      {/* Sidebar */}
      <aside className="app__sidebar">
        <Header />

        {/* Mode toggle */}
        <div className="app__mode-toggle">
          <button
            className={`app__mode-btn ${inputMode === "text" ? "app__mode-btn--active" : ""}`}
            onClick={() => setInputMode("text")}
          >
            <PencilSimple size={16} weight="bold" />
            <span>Write</span>
          </button>
          <button
            className={`app__mode-btn ${inputMode === "voice" ? "app__mode-btn--active" : ""}`}
            onClick={() => setInputMode("voice")}
            disabled={!voice.isSpeechSupported}
          >
            <Microphone size={16} weight="bold" />
            <span>Narrate</span>
          </button>
          <button
            className={`app__mode-btn ${inputMode === "photo" ? "app__mode-btn--active" : ""}`}
            onClick={() => setInputMode("photo")}
          >
            <Camera size={16} weight="bold" />
            <span>Photo</span>
          </button>
        </div>

        <StyleSelector
          selected={selectedStyle}
          onSelect={setSelectedStyle}
        />

        {inputMode === "text" ? (
          <StoryInput
            onGenerate={handleGenerate}
            isGenerating={stream.phase === "generating" || stream.phase === "planning"}
            onCancel={stream.cancel}
          />
        ) : inputMode === "photo" ? (
          <PhotoUpload
            onGenerate={handleGenerateFromImage}
            isGenerating={stream.phase === "generating" || stream.phase === "planning"}
            onCancel={stream.cancel}
          />
        ) : (
          <div className="app__voice-section">
            <button
              className={`app__voice-btn ${voice.isListening ? "app__voice-btn--active" : ""}`}
              onClick={voice.isListening ? voice.stopListening : voice.startListening}
            >
              {voice.isListening ? (
                <>
                  <span className="app__voice-pulse" />
                  <MicrophoneSlash size={20} weight="bold" />
                  Stop Narrating
                </>
              ) : (
                <>
                  <Microphone size={20} weight="bold" />
                  Start Narrating
                </>
              )}
            </button>
            {voice.transcript && (
              <div className="app__voice-transcript">
                <p>{voice.transcript}</p>
                {voice.currentSentence && (
                  <p className="app__voice-interim">{voice.currentSentence}</p>
                )}
                <div style={{ display: "flex", gap: "8px", marginTop: "16px" }}>
                  <button 
                    className="generate-btn" 
                    onClick={() => {
                      stream.generate(voice.transcript, selectedStyle, 2, stream.sessionId, true);
                      voice.resetTranscript();
                    }}
                    style={{ flex: 1, padding: "8px" }}
                  >
                    Generate Now
                  </button>
                  <button
                    onClick={voice.resetTranscript}
                    style={{ 
                      padding: "8px 16px", 
                      background: "transparent", 
                      border: "1px solid var(--border-default)", 
                      color: "var(--text-secondary)", 
                      borderRadius: "8px", 
                      cursor: "pointer" 
                    }}
                  >
                    Clear
                  </button>
                </div>
              </div>
            )}
            <p className="app__voice-hint">
              Speak your story — panels generate as you narrate.
            </p>
          </div>
        )}

        {/* Agent status */}
        <AgentStatus
          phase={stream.phase}
          agentStatus={stream.agentStatus}
          mood={stream.mood}
        />

        {/* Characters */}
        {stream.characters.length > 0 && (
          <div className="app__characters">
            <h4 className="app__characters-title">
              <Users size={16} weight="bold" />
              <span>Characters</span>
            </h4>
            {stream.characters.map((c) => (
              <div key={c.name} className="app__character-card">
                <span className="app__character-name">{c.name}</span>
                {c.clothing && (
                  <span className="app__character-detail">{c.clothing}</span>
                )}
              </div>
            ))}
          </div>
        )}
      </aside>

      {/* Main canvas */}
      <main className="app__canvas">
        {stream.title && (
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "var(--space-4)" }}>
            <h2 className="app__title display" style={{ margin: 0 }}>{stream.title}</h2>
            {stream.panels.length > 0 && stream.phase === "complete" && (
              <div style={{ display: "flex", gap: "8px", alignItems: "center" }}>
                <ShareBar 
                  elementIdToExport="comic-export-container" 
                  storyTitle={stream.title} 
                />
                <button 
                  className="generate-btn" 
                  style={{ padding: "8px 16px", flexShrink: 0, width: "auto", margin: 0 }}
                  onClick={() => setIsReadingMode(true)}
                >
                  <BookOpen size={18} weight="bold" style={{ marginRight: "4px" }} />
                  Read
                </button>
              </div>
            )}
          </div>
        )}

        <div id="comic-export-container">
          <ComicPage
            panels={stream.panels}
            isLoading={stream.phase === "generating" || stream.phase === "planning"}
            title={stream.title}
            onPanelClick={handlePanelClick}
          />
        </div>

        {/* Branching */}
        {stream.phase === "complete" && stream.sessionId && (
          <StoryBranches
            sessionId={stream.sessionId}
            onSelect={handleBranchSelect}
          />
        )}

        {/* Error */}
        {stream.error && (
          <div className="app__error">
            <p><WarningCircle size={18} weight="bold" /> {stream.error}</p>
            <button onClick={stream.reset}>
              <ArrowCounterClockwise size={14} weight="bold" />
              Try Again
            </button>
          </div>
        )}
      </main>

      {/* Panel editor overlay */}
      {editingPanel && stream.sessionId && (
        <PanelEditor
          panel={editingPanel}
          sessionId={stream.sessionId}
          onUpdate={(num, updates) => {
            stream.updatePanel(num, updates);
            setEditingPanel(null);
          }}
          onClose={() => setEditingPanel(null)}
        />
      )}

      {/* Cinematic Reader overlay */}
      {isReadingMode && (
        <CinematicReader
          panels={stream.panels}
          title={stream.title || "Graphic Novel"}
          onClose={() => setIsReadingMode(false)}
        />
      )}
    </div>
  );
}
