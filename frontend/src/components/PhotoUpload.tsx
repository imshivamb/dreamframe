import React, { useState, useRef } from 'react';
import { Camera, Image as ImageIcon, XCircle, Sparkle } from '@phosphor-icons/react';
import '../styles/components/PhotoUpload.css';

interface PhotoUploadProps {
  onGenerate: (imageB64: string, prompt: string) => void;
  isGenerating: boolean;
  onCancel: () => void;
}

const PhotoUpload: React.FC<PhotoUploadProps> = ({ onGenerate, isGenerating, onCancel }) => {
  const [preview, setPreview] = useState<string | null>(null);
  const [prompt, setPrompt] = useState('');
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    const reader = new FileReader();
    reader.onload = (event) => {
      setPreview(event.target?.result as string);
    };
    reader.readAsDataURL(file);
  };

  const handleGenerate = () => {
    if (!preview) return;
    onGenerate(preview, prompt.trim());
  };

  const handleClear = () => {
    setPreview(null);
    setPrompt('');
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };

  return (
    <div className="photo-upload">
      <input
        type="file"
        accept="image/jpeg, image/png, image/webp"
        ref={fileInputRef}
        onChange={handleFileChange}
        style={{ display: 'none' }}
      />

      {!preview ? (
        <div 
          className="photo-upload__dropzone"
          onClick={() => fileInputRef.current?.click()}
        >
          <Camera size={32} weight="bold" />
          <p>Upload a photo to start</p>
          <span>JPEG, PNG, WEBP</span>
        </div>
      ) : (
        <div className="photo-upload__preview-container">
          <img src={preview} alt="Upload preview" className="photo-upload__preview" />
          <button 
            className="photo-upload__clear-btn" 
            onClick={handleClear}
            disabled={isGenerating}
            title="Remove image"
          >
            <XCircle size={20} weight="fill" />
          </button>
        </div>
      )}

      {preview && (
        <>
          <textarea
            className="story-input__field"
            placeholder="Optional: Guide the story (e.g., 'Turn this into a sci-fi adventure')"
            value={prompt}
            onChange={(e) => setPrompt(e.target.value)}
            disabled={isGenerating}
            rows={2}
          />

          {isGenerating ? (
            <button
              className="generate-btn generate-btn--loading"
              onClick={onCancel}
              type="button"
            >
              <XCircle size={16} weight="bold" />
              Cancel
            </button>
          ) : (
            <button
              className="generate-btn"
              onClick={handleGenerate}
              type="button"
            >
              <Sparkle size={16} weight="bold" />
              Create Comic from Photo
            </button>
          )}
        </>
      )}
    </div>
  );
};

export default PhotoUpload;
