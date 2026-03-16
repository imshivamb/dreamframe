import React from 'react';
import { Sparkle } from '@phosphor-icons/react';
import '../styles/components/ComicPage.css';
import '../styles/components/LoadingSkeleton.css';
import ComicPanel from './ComicPanel';
import type { PanelData } from '../types';

interface ComicPageProps {
  panels: PanelData[];
  title: string;
  isLoading: boolean;
  onPanelClick?: (panel: PanelData) => void;
}

const ComicPage: React.FC<ComicPageProps> = ({
  panels,
  title,
  isLoading,
  onPanelClick,
}) => {
  // Empty state
  if (!isLoading && panels.length === 0) {
    return (
      <div className="comic-canvas__empty">
        <div className="comic-canvas__empty-icon">
          <Sparkle size={48} weight="duotone" />
        </div>
        <div className="comic-canvas__empty-title">Your stories, illustrated.</div>
        <p className="comic-canvas__empty-desc">
          Write or narrate your story and watch it materialize panel by panel.
        </p>
        <p className="comic-canvas__empty-hint">
          Try: "A lone detective walks into a neon-lit Tokyo alley..."
        </p>
      </div>
    );
  }

  // Loading skeleton
  if (isLoading && panels.length === 0) {
    return (
      <div className="skeleton-page">
        {Array.from({ length: 4 }).map((_, i) => (
          <div key={i} className="skeleton-panel">
            <div className="skeleton-panel__label">
              Agents are crafting your story...
            </div>
          </div>
        ))}
      </div>
    );
  }

  const panelCount = panels.length;

  return (
    <div>
      <div className={`comic-page comic-page--${Math.min(panelCount, 6)}`}>
        {panels
          .sort((a, b) => a.panel - b.panel)
          .map((panel) => (
            <ComicPanel
              key={panel.panel}
              panel={panel}
              onClick={() => onPanelClick?.(panel)}
            />
          ))}
      </div>

      {isLoading && panels.length > 0 && (
        <div className="comic-page__progress">
          Panel {panels.length} generating... ({panels.filter(p => p.image_base64).length} complete)
        </div>
      )}
    </div>
  );
};

export default ComicPage;
