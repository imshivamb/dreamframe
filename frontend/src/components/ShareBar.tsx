import React from 'react';
import { DownloadSimple, ShareNetwork, WarningCircle } from '@phosphor-icons/react';
import { useExport } from '../hooks/useExport';
import '../styles/components/ShareBar.css';

interface ShareBarProps {
  elementIdToExport: string;
  storyTitle: string;
}

const ShareBar: React.FC<ShareBarProps> = ({ elementIdToExport, storyTitle }) => {
  const { exportAsPng, isExporting, error } = useExport();

  const handleDownload = () => {
    const filename = storyTitle ? `${storyTitle.replace(/[^a-z0-9]/gi, '_').toLowerCase()}.png` : 'dreamframe-comic.png';
    exportAsPng(elementIdToExport, filename);
  };

  const handleShare = async () => {
    if (navigator.share) {
      try {
        await navigator.share({
          title: storyTitle,
          text: 'Check out the graphic novel I generated with DreamFrame!',
          url: window.location.href, // If deployed, this would be a specific route
        });
      } catch (err) {
        console.warn('Share rejected or failed:', err);
      }
    } else {
      // Fallback
      alert('Sharing is not supported on this browser. Use download instead!');
    }
  };

  return (
    <div className="share-bar">
      {error && (
        <div className="share-bar__error" title={error}>
           <WarningCircle size={20} color="var(--accent-coral)" />
        </div>
      )}
      
      <button 
        className={`share-bar__btn ${isExporting ? 'share-bar__btn--loading' : ''}`}
        onClick={handleDownload}
        disabled={isExporting}
        title="Download as PNG"
      >
        <DownloadSimple size={20} weight="bold" />
        <span>{isExporting ? 'Exporting...' : 'Save PNG'}</span>
      </button>

      {'share' in navigator && (
        <button 
          className="share-bar__btn share-bar__btn--secondary"
          onClick={handleShare}
          disabled={isExporting}
          title="Share"
        >
          <ShareNetwork size={20} weight="bold" />
        </button>
      )}
    </div>
  );
};

export default ShareBar;
