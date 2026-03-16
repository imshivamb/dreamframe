/**
 * PanelEditor — overlay for editing individual comic panels.
 *
 * Options: Regenerate, Refine (text instruction), Camera Angle, Edit Caption.
 */

import { useState } from "react";
import {
  X,
  ArrowsClockwise,
  MagicWand,
  Aperture,
  PencilSimple,
  Check,
  ArrowLeft,
} from "@phosphor-icons/react";
import type { PanelData, CameraAngle } from "../types";
import { CAMERA_OPTIONS } from "../types";
import { regeneratePanel, refinePanel } from "../services/api";
import "../styles/components/PanelEditor.css";

interface PanelEditorProps {
  panel: PanelData;
  sessionId: string;
  onUpdate: (panelNum: number, updates: Partial<PanelData>) => void;
  onClose: () => void;
}

export default function PanelEditor({
  panel,
  sessionId,
  onUpdate,
  onClose,
}: PanelEditorProps) {
  const [mode, setMode] = useState<"menu" | "refine" | "camera">("menu");
  const [refineInput, setRefineInput] = useState("");
  const [captionEdit, setCaptionEdit] = useState(panel.caption);
  const [loading, setLoading] = useState(false);
  const [isEditingCaption, setIsEditingCaption] = useState(false);

  const handleRegenerate = async (camera?: CameraAngle) => {
    setLoading(true);
    try {
      const result = await regeneratePanel(sessionId, panel.panel, camera);
      onUpdate(panel.panel, { image_base64: result.image_base64 });
    } catch (err) {
      console.error("Regenerate failed:", err);
    }
    setLoading(false);
    setMode("menu");
  };

  const handleRefine = async () => {
    if (!refineInput.trim() || !panel.image_base64) return;
    setLoading(true);
    try {
      const result = await refinePanel(
        sessionId,
        panel.panel,
        panel.image_base64,
        refineInput,
      );
      onUpdate(panel.panel, { image_base64: result.image_base64 });
    } catch (err) {
      console.error("Refine failed:", err);
    }
    setLoading(false);
    setRefineInput("");
    setMode("menu");
  };

  const handleCaptionSave = () => {
    onUpdate(panel.panel, { caption: captionEdit });
    setIsEditingCaption(false);
  };

  return (
    <div className="panel-editor__overlay" onClick={onClose}>
      <div
        className="panel-editor"
        onClick={(e) => e.stopPropagation()}
      >
        <button className="panel-editor__close" onClick={onClose}>
          <X size={18} weight="bold" />
        </button>

        <h3 className="panel-editor__title">
          Edit Panel {panel.panel}
        </h3>

        {/* Caption editing */}
        <div className="panel-editor__caption-section">
          {isEditingCaption ? (
            <div className="panel-editor__caption-edit">
              <input
                type="text"
                value={captionEdit}
                onChange={(e) => setCaptionEdit(e.target.value)}
                className="panel-editor__caption-input"
                autoFocus
              />
              <button
                className="panel-editor__btn panel-editor__btn--small"
                onClick={handleCaptionSave}
              >
                <Check size={14} weight="bold" /> Save
              </button>
            </div>
          ) : (
            <p
              className="panel-editor__caption-text"
              onClick={() => setIsEditingCaption(true)}
              title="Click to edit"
            >
              {panel.caption || "No caption"}
              <span className="panel-editor__edit-hint">
                <PencilSimple size={12} />
              </span>
            </p>
          )}
        </div>

        {loading && (
          <div className="panel-editor__loading">
            <div className="panel-editor__loading-bar" />
            <span>Agent working...</span>
          </div>
        )}

        {!loading && mode === "menu" && (
          <div className="panel-editor__actions">
            <button
              className="panel-editor__btn"
              onClick={() => handleRegenerate()}
            >
              <ArrowsClockwise size={18} weight="bold" />
              Regenerate
            </button>
            <button
              className="panel-editor__btn"
              onClick={() => setMode("refine")}
            >
              <MagicWand size={18} weight="bold" />
              Refine with Text
            </button>
            <button
              className="panel-editor__btn"
              onClick={() => setMode("camera")}
            >
              <Aperture size={18} weight="bold" />
              Change Camera
            </button>
          </div>
        )}

        {!loading && mode === "refine" && (
          <div className="panel-editor__refine">
            <input
              type="text"
              value={refineInput}
              onChange={(e) => setRefineInput(e.target.value)}
              placeholder='e.g. "add rain", "make it darker"'
              className="panel-editor__refine-input"
              autoFocus
              onKeyDown={(e) => e.key === "Enter" && handleRefine()}
            />
            <div className="panel-editor__refine-actions">
              <button className="panel-editor__btn" onClick={handleRefine}>
                <MagicWand size={14} weight="bold" /> Apply
              </button>
              <button
                className="panel-editor__btn panel-editor__btn--ghost"
                onClick={() => setMode("menu")}
              >
                <ArrowLeft size={14} /> Back
              </button>
            </div>
          </div>
        )}

        {!loading && mode === "camera" && (
          <div className="panel-editor__cameras">
            {CAMERA_OPTIONS.map((cam) => (
              <button
                key={cam.value}
                className="panel-editor__camera-btn"
                onClick={() => handleRegenerate(cam.value)}
              >
                <Aperture size={18} />
                {cam.label}
              </button>
            ))}
            <button
              className="panel-editor__btn panel-editor__btn--ghost"
              onClick={() => setMode("menu")}
            >
              <ArrowLeft size={14} /> Back
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
