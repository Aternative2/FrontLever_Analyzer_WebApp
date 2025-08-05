import React from 'react';

// Helper to convert a percentage to coordinates on a semicircle
const getCoordinatesForPercent = (percent: number, radius: number) => {
  const angleDegrees = 180 - (percent * 1.8);
  const angleRadians = (angleDegrees * Math.PI) / 180;
  return {
    x: radius * Math.cos(angleRadians),
    y: radius * Math.sin(angleRadians),
  };
};

interface IntensityGaugeProps {
  difficulty: number;
}

export const IntensityGauge: React.FC<IntensityGaugeProps> = ({ difficulty }) => {
  const radius = 70;
  const strokeWidth = 8;
  const clampedDifficulty = Math.max(0, Math.min(100, difficulty));
  const endPoint = getCoordinatesForPercent(clampedDifficulty, radius);
  
  // SVG path definition for an arc
  const arcPath = `M ${-radius} 0 A ${radius} ${radius} 0 ${clampedDifficulty > 50 ? 1 : 0} 1 ${endPoint.x} ${endPoint.y}`;

  // This component is the React/SVG version of _draw_difficulty_gauge
  return (
    <div className="relative w-48 h-28 text-white font-mono">
      <svg
        viewBox="-85 -85 170 95"
        className="transform -scale-y-100"
      >
        {/* Background arc */}
        <path
          d={`M ${-radius} 0 A ${radius} ${radius} 0 0 1 ${radius} 0`}
          fill="none"
          stroke="rgba(255, 255, 255, 0.2)"
          strokeWidth={strokeWidth}
        />
        {/* Active arc */}
        {clampedDifficulty > 0 && (
          <path
            d={arcPath}
            fill="none"
            stroke="cyan" // Using a bright color
            strokeWidth={strokeWidth}
            strokeLinecap="round"
          />
        )}
        
        {/* Text elements, flipped back to normal */}
        <text x="0" y="-30" textAnchor="middle" className="transform -scale-y-100 fill-current text-4xl font-bold">
          {`${Math.round(clampedDifficulty)}%`}
        </text>
        <text x="0" y="15" textAnchor="middle" className="transform -scale-y-100 fill-current text-sm uppercase tracking-widest opacity-70">
          Intensity
        </text>
      </svg>
    </div>
  );
};