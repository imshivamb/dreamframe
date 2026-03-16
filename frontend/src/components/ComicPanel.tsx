import React from 'react';
import { PencilSimple } from '@phosphor-icons/react';
import '../styles/components/ComicPanel.css';
import type { PanelData } from '../types';

interface ComicPanelProps {
  panel: PanelData;
  onClick?: () => void;
}

/** Typewriter effect for caption text. */
function useTypewriter(text: string, speed = 25): string {
  const [displayed, setDisplayed] = React.useState('');
  const idxRef = React.useRef(0);

  React.useEffect(() => {
    setDisplayed('');
    idxRef.current = 0;
    if (!text) return;

    const interval = setInterval(() => {
      idxRef.current += 1;
      setDisplayed(text.slice(0, idxRef.current));
      if (idxRef.current >= text.length) clearInterval(interval);
    }, speed);

    return () => clearInterval(interval);
  }, [text, speed]);

  return displayed;
}

const ComicPanel: React.FC<ComicPanelProps> = ({ panel, onClick }) => {
  const captionText = useTypewriter(panel.caption || '', 25);
  const hasImage = !!panel.image_base64;

  if (!hasImage && !panel.caption) {
    return (
      <div className="comic-panel comic-panel--skeleton">
        <div className="skeleton-panel__label">Panel {panel.panel}</div>
      </div>
    );
  }

  return (
    <div
      className={`comic-panel ${hasImage ? 'comic-panel--clickable' : ''}`}
      id={`panel-${panel.panel}`}
      onClick={onClick}
      role={onClick ? "button" : undefined}
      tabIndex={onClick ? 0 : undefined}
    >
      {hasImage && (
        <img
          className="comic-panel__image"
          src={panel.image_base64!}
          alt={panel.scene_description || `Panel ${panel.panel}`}
          loading="lazy"
        />
      )}

      {panel.dialogue && (
        <div className="comic-panel__dialogue">{panel.dialogue}</div>
      )}

      {panel.caption && (
        <div className="comic-panel__caption">{captionText}</div>
      )}

      <div className="comic-panel__number">{panel.panel}</div>

      {/* Edit hint — only shows on hover */}
      {hasImage && (
        <div className="comic-panel__edit-hint">
          <PencilSimple size={12} weight="bold" />
          <span>Edit</span>
        </div>
      )}
    </div>
  );
};

export default React.memo(ComicPanel);
