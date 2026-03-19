import { useState, type DragEvent } from "react";

interface SentenceBuilderProps {
  availableChunks: string[];
  answerChunks: string[];
  slotCount: number;
  disabled: boolean;
  sentenceEnd?: string;
  sentenceStartChunk?: string;
  onAddChunk: (index: number) => void;
  onInsertChunk: (targetIndex: number, source: { index: number; zone: "available" | "answer" }) => void;
  onMoveChunk: (index: number, direction: -1 | 1) => void;
  onRemoveChunk: (index: number) => void;
}

interface DragState {
  zone: "available" | "answer";
  index: number;
}

function normalizeChunk(value: string): string {
  return value.trim().toLowerCase();
}

function lowercaseInitialForBank(chunk: string): string {
  const match = chunk.match(/[A-Z]/);
  if (!match || match.index === undefined) {
    return chunk;
  }

  const index = match.index;
  return `${chunk.slice(0, index)}${chunk.charAt(index).toLowerCase()}${chunk.slice(index + 1)}`;
}

export function SentenceBuilder({
  availableChunks,
  answerChunks,
  slotCount,
  disabled,
  sentenceEnd = ".",
  sentenceStartChunk,
  onAddChunk,
  onInsertChunk,
  onMoveChunk,
  onRemoveChunk,
}: SentenceBuilderProps) {
  const [dragState, setDragState] = useState<DragState | null>(null);

  function startDrag(event: DragEvent<HTMLElement>, zone: DragState["zone"], index: number) {
    if (disabled) {
      return;
    }
    event.dataTransfer.effectAllowed = "move";
    event.dataTransfer.setData("text/plain", `${zone}:${index}`);
    setDragState({ zone, index });
  }

  function clearDrag() {
    setDragState(null);
  }

  function handleSlotDrop(targetIndex: number) {
    if (!dragState) {
      return;
    }
    onInsertChunk(targetIndex, dragState);
    clearDrag();
  }

  return (
    <div className="sentence-builder-modern">
      <section
        className={`answer-workspace ${dragState && !disabled ? "drag-active" : ""}`}
        onDragOver={(event) => {
          if (!disabled) {
            event.preventDefault();
          }
        }}
        onDrop={(event) => {
          event.preventDefault();
          if (!disabled) {
            handleSlotDrop(answerChunks.length);
          }
        }}
      >
        <div className="sentence-slots" aria-label="Sentence answer area">
          {Array.from({ length: slotCount }, (_, index) => {
            const chunk = answerChunks[index];
            const filled = chunk !== undefined;

            return (
              <div
                key={`slot-${index}`}
                className={`sentence-slot ${filled ? "filled" : "empty"} ${dragState && !disabled ? "drag-ready" : ""}`}
                onDragOver={(event) => {
                  if (!disabled) {
                    event.preventDefault();
                    event.stopPropagation();
                  }
                }}
                onDrop={(event) => {
                  event.preventDefault();
                  event.stopPropagation();
                  if (!disabled) {
                    handleSlotDrop(index);
                  }
                }}
              >
                {filled ? (
                  <div
                    className="slot-surface slot-chip"
                    draggable={!disabled}
                    onDragStart={(event) => startDrag(event, "answer", index)}
                    onDragEnd={clearDrag}
                  >
                    <button
                      type="button"
                      className="slot-remove"
                      onClick={() => onRemoveChunk(index)}
                      disabled={disabled}
                      aria-label={`Remove ${chunk}`}
                    >
                      ×
                    </button>
                    <span>{chunk}</span>
                    <div className="slot-controls">
                      <button type="button" disabled={disabled || index === 0} onClick={() => onMoveChunk(index, -1)}>
                        Left
                      </button>
                      <button
                        type="button"
                        disabled={disabled || index === answerChunks.length - 1}
                        onClick={() => onMoveChunk(index, 1)}
                      >
                        Right
                      </button>
                    </div>
                  </div>
                ) : (
                  <button
                    type="button"
                    className="slot-surface slot-placeholder"
                    disabled={disabled || availableChunks.length === 0 || index > answerChunks.length}
                    onClick={() => {
                      if (index === answerChunks.length && availableChunks.length > 0) {
                        onAddChunk(0);
                      }
                    }}
                    aria-label={`Empty slot ${index + 1}`}
                  >
                    <span className="slot-drop-label">Drop chunk here</span>
                    <span className="slot-line" />
                  </button>
                )}
              </div>
            );
          })}
          {sentenceEnd ? <span className="sentence-period">{sentenceEnd}</span> : null}
        </div>
        <p className="workspace-help">Drop a chunk anywhere in this sentence area to place it. Drop on a specific slot to insert it there.</p>
      </section>

      <section className="chunk-bank-card">
        <div className="chunk-bank-header">
          <h2>Chunk bank</h2>
          <span>{availableChunks.length} remaining</span>
        </div>
        <div className="chunk-bank" aria-label="Available chunks">
          {availableChunks.map((chunk, index) => {
            const bankLabel = sentenceStartChunk && normalizeChunk(chunk) === normalizeChunk(sentenceStartChunk)
              ? lowercaseInitialForBank(chunk)
              : chunk;

            return (
              <button
                key={`${chunk}-${index}`}
                type="button"
                className="bank-chip"
                disabled={disabled}
                draggable={!disabled}
                onDragStart={(event) => startDrag(event, "available", index)}
                onDragEnd={clearDrag}
                onClick={() => onAddChunk(index)}
                aria-label={bankLabel}
              >
                {bankLabel}
              </button>
            );
          })}
        </div>
      </section>
    </div>
  );
}
