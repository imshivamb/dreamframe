import React, { useCallback, useState } from 'react';
import { Sparkle, XCircle } from '@phosphor-icons/react';
import '../styles/components/StoryInput.css';

interface StoryInputProps {
  onGenerate: (prompt: string) => void;
  isGenerating: boolean;
  onCancel: () => void;
}

const StoryInput: React.FC<StoryInputProps> = ({ onGenerate, isGenerating, onCancel }) => {
  const [prompt, setPrompt] = useState('');

  const handleGenerate = useCallback(() => {
    if (prompt.trim().length < 10) return;
    onGenerate(prompt.trim());
  }, [prompt, onGenerate]);

  return (
    <div className="story-input">
      <textarea
        className="story-input__field"
        placeholder="A detective walks into a neon-lit alley in Tokyo and discovers a mysterious letter..."
        value={prompt}
        onChange={(e) => setPrompt(e.target.value)}
        maxLength={2000}
        disabled={isGenerating}
        id="story-prompt"
      />
      <div className="story-input__char-count">
        {prompt.length} / 2000
      </div>

      {isGenerating ? (
        <button
          className="generate-btn generate-btn--loading"
          onClick={onCancel}
          type="button"
          id="cancel-btn"
        >
          <XCircle size={16} weight="bold" />
          Cancel
        </button>
      ) : (
        <button
          className="generate-btn"
          onClick={handleGenerate}
          disabled={prompt.trim().length < 10}
          type="button"
          id="generate-btn"
        >
          <Sparkle size={16} weight="bold" />
          Create Story
        </button>
      )}
    </div>
  );
};

export default StoryInput;
