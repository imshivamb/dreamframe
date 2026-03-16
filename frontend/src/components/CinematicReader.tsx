import React, { useEffect, useRef, useState } from 'react';
import { X, ArrowsOutSimple } from '@phosphor-icons/react';
import type { PanelData } from '../types';
import { useAmbientAudio } from '../hooks/useAmbientAudio';
import '../styles/components/CinematicReader.css';

interface CinematicReaderProps {
  panels: PanelData[];
  title: string;
  onClose: () => void;
}

const CinematicPanel: React.FC<{ panel: PanelData }> = ({ panel }) => {
  const panelRef = useRef<HTMLDivElement>(null);
  const [isVisible, setIsVisible] = useState(false);

  useEffect(() => {
    const observer = new IntersectionObserver(
      (entries) => {
         entries.forEach(entry => {
            setIsVisible(entry.isIntersecting);
         });
      },
      { threshold: 0.5 }
    );

    if (panelRef.current) {
       observer.observe(panelRef.current);
    }
    return () => observer.disconnect();
  }, []);

  // Ambient sound triggers when panel is >50% visible
  useAmbientAudio(panel.ambient || panel.scene_description, isVisible);

  return (
    <div 
      className={`cinematic-panel ${isVisible ? 'cinematic-panel--visible' : ''}`}
      ref={panelRef}
    >
      <div className="cinematic-panel__content">
         <img 
            src={panel.image_base64 || ''} 
            alt={panel.caption || ''} 
            className="cinematic-panel__image motion-pan"
         />
         {(panel.caption || panel.dialogue) && (
            <div className="cinematic-panel__overlays">
               {panel.caption && <p className="comic-title cinematic-caption">{panel.caption}</p>}
               {panel.dialogue && <div className="cinematic-dialogue">{panel.dialogue}</div>}
            </div>
         )}
      </div>
    </div>
  );
};

const CinematicReader: React.FC<CinematicReaderProps> = ({ panels, title, onClose }) => {
  // Lock body scroll
  useEffect(() => {
    document.body.style.overflow = 'hidden';
    return () => { document.body.style.overflow = ''; };
  }, []);

  return (
    <div className="cinematic-reader">
      <header className="cinematic-reader__header">
        <h2 className="display">{title}</h2>
        <button className="cinematic-reader__close" onClick={onClose} title="Close Reader">
          <X size={24} weight="bold" />
        </button>
      </header>

      <div className="cinematic-reader__scroll-container">
         <div className="cinematic-reader__content">
            {panels.sort((a, b) => a.panel - b.panel).map(panel => (
               <CinematicPanel key={panel.panel} panel={panel} />
            ))}
            <div className="cinematic-reader__end">END</div>
         </div>
      </div>
    </div>
  );
};

export default CinematicReader;
