import React from 'react';
import '../styles/components/StyleSelector.css';
import type { StyleOption } from '../types';
import { ART_STYLES } from '../types';

interface StyleSelectorProps {
  selected: string;
  onSelect: (style: string) => void;
  disabled?: boolean;
}

const StyleSelector: React.FC<StyleSelectorProps> = ({ selected, onSelect, disabled }) => {
  return (
    <div className="style-selector">
      <span className="style-selector__label">Art Style</span>
      <div className="style-selector__list">
        {ART_STYLES.map((opt: StyleOption) => (
          <button
            key={opt.key}
            className={`style-card ${selected === opt.key ? 'style-card--selected' : ''}`}
            onClick={() => onSelect(opt.key)}
            disabled={disabled}
            type="button"
            aria-label={`Select ${opt.label} style`}
          >
            <div className="style-card__preview">
              <img src={opt.imageUrl} alt={opt.label} className="style-card__image" />
            </div>
            <div className="style-card__name">{opt.label}</div>
          </button>
        ))}
      </div>
    </div>
  );
};

export default React.memo(StyleSelector);
