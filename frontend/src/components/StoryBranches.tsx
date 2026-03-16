/**
 * StoryBranches — card picker for choose-your-own-adventure continuations.
 */

import { useState } from "react";
import { GitBranch, Spinner, ArrowRight } from "@phosphor-icons/react";
import type { StoryBranch } from "../types";
import { getContinueOptions } from "../services/api";
import "../styles/components/StoryBranches.css";

interface StoryBranchesProps {
  sessionId: string;
  onSelect: (branch: StoryBranch) => void;
}

export default function StoryBranches({
  sessionId,
  onSelect,
}: StoryBranchesProps) {
  const [branches, setBranches] = useState<StoryBranch[]>([]);
  const [loading, setLoading] = useState(false);
  const [visible, setVisible] = useState(false);

  const loadBranches = async () => {
    setLoading(true);
    setVisible(true);
    try {
      const result = await getContinueOptions(sessionId);
      setBranches(result.branches);
    } catch (err) {
      console.error("Failed to load branches:", err);
    }
    setLoading(false);
  };

  if (!visible) {
    return (
      <button className="story-branches__trigger" onClick={loadBranches}>
        <GitBranch size={20} weight="bold" />
        What happens next?
      </button>
    );
  }

  return (
    <div className="story-branches">
      <h3 className="story-branches__title">Choose your path...</h3>

      {loading && (
        <div className="story-branches__loading">
          <Spinner size={24} className="story-branches__spinner" />
          Story Agent is imagining possibilities...
        </div>
      )}

      {!loading && branches.length > 0 && (
        <div className="story-branches__cards">
          {branches.map((branch) => (
            <button
              key={branch.id}
              className="story-branches__card"
              onClick={() => onSelect(branch)}
            >
              <span className="story-branches__card-number">
                {branch.id}
              </span>
              <h4 className="story-branches__card-title">
                {branch.title}
              </h4>
              <p className="story-branches__card-desc">
                {branch.description}
              </p>
              <p className="story-branches__card-hook">
                "{branch.hook}"
              </p>
              <div className="story-branches__card-footer">
                <span className="story-branches__card-mood">
                  {branch.mood}
                </span>
                <ArrowRight size={14} className="story-branches__card-arrow" />
              </div>
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
