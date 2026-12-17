import React from "react";

/**
 * Highlights important words or phrases that influenced AI urgency classification.
 */
export function HighlightedText({ text, highlights = [] }) {
  if (!text) return null;
  const phrases = (highlights || [])
    .map((h) => h?.phrase)
    .filter((p) => typeof p === "string" && p.trim().length >= 2);

  if (phrases.length === 0) {
    return <span>{text}</span>;
  }

  const escaped = phrases
    .sort((a, b) => b.length - a.length)
    .map((p) => p.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"));
  const regex = new RegExp(`(${escaped.join("|")})`, "gi");
  const parts = text.split(regex);

  return (
    <span>
      {parts.map((part, idx) => {
        const isMatch = phrases.some((p) => p.toLowerCase() === part.toLowerCase());
        if (isMatch) {
          return (
            <mark
              key={idx}
              className="bg-amber-200/80 text-navy-900 font-semibold px-1 rounded mx-0.5"
              title="Phrase influencing AI urgency prediction"
            >
              {part}
            </mark>
          );
        }
        return <React.Fragment key={idx}>{part}</React.Fragment>;
      })}
    </span>
  );
}
