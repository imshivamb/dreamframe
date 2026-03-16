/**
 * AgentStatus — shows real-time status of which agent is working.
 *
 * Displays a cinematic status bar with pulsing animation during generation.
 */

import {
  Brain,
  PaintBrush,
  Microphone,
  CheckCircle,
  XCircle,
} from "@phosphor-icons/react";
import type { GenerationPhase } from "../types";
import "../styles/components/AgentStatus.css";

const PHASE_CONFIG: Record<
  GenerationPhase,
  { icon: React.ReactNode; label: string; agent: string } | null
> = {
  idle: null,
  planning: {
    icon: <Brain size={16} weight="fill" />,
    label: "Planning",
    agent: "Story Agent + Character Agent",
  },
  generating: {
    icon: <PaintBrush size={16} weight="fill" />,
    label: "Generating",
    agent: "Panel Agent",
  },
  narrating: {
    icon: <Microphone size={16} weight="fill" />,
    label: "Narrating",
    agent: "Narrator Agent",
  },
  complete: {
    icon: <CheckCircle size={16} weight="fill" />,
    label: "Complete",
    agent: "All Agents",
  },
  error: {
    icon: <XCircle size={16} weight="fill" />,
    label: "Error",
    agent: "",
  },
};

interface AgentStatusProps {
  phase: GenerationPhase;
  agentStatus: string;
  mood: string;
}

export default function AgentStatus({
  phase,
  agentStatus,
}: AgentStatusProps) {
  if (phase === "idle" || phase === "complete") return null;

  const config = PHASE_CONFIG[phase];
  if (!config) return null;

  return (
    <div className={`agent-status agent-status--${phase}`}>
      <div className="agent-status__header">
        <span className="agent-status__phase">
          {config.icon}
          {config.label}
        </span>
        <span className="agent-status__agent">{config.agent}</span>
      </div>
      <div className="agent-status__bar">
        <div className="agent-status__bar-fill" />
      </div>
      {agentStatus && (
        <p className="agent-status__message">{agentStatus}</p>
      )}
    </div>
  );
}
