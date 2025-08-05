import { useState, useEffect } from 'react';
import { Header } from './components/Header'; // You'll create this
import { HoldStatusCard } from './components/HoldStatusCard'; // You'll create this
import { ScoreCard } from './components/ScoreCard'; // You'll create this
import { IntensityGauge } from './components/IntensityGauge'; // We'll create this next

// This interface must match the dictionary keys from analyzer.py
interface AnalysisData {
  is_calibrated: boolean;
  is_holding: boolean;
  hold_duration: number;
  score: number;
  difficulty: number;
  body_angle: number;
  form_score: number;
}

const initialData: AnalysisData = {
  is_calibrated: false,
  is_holding: false,
  hold_duration: 0,
  score: 0,
  difficulty: 0,
  body_angle: 0,
  form_score: 0,
};

function App() {
  const [frame, setFrame] = useState<string | null>(null);
  const [data, setData] = useState<AnalysisData>(initialData);
  const [isConnected, setIsConnected] = useState(false);

  useEffect(() => {
    const ws = new WebSocket('ws://localhost:8000/ws/analyze');

    ws.onopen = () => setIsConnected(true);
    ws.onclose = () => setIsConnected(false);

    ws.onmessage = (event) => {
      const message = JSON.parse(event.data);
      // Set the image data for the <img> tag
      setFrame(`data:image/jpeg;base64,${message.frame}`);
      // Set the analysis data for the UI components
      setData(message.data);
    };

    // Cleanup on component unmount
    return () => {
      ws.close();
    };
  }, []); // Runs once on component mount

  return (
    <div className="w-full h-screen bg-gray-900 text-white flex items-center justify-center font-sans overflow-hidden">
      {/* Video Container */}
      <div className="relative w-auto h-full flex items-center">
        {frame ? (
          <img src={frame} alt="Video Stream" className="h-full w-auto" />
        ) : (
          <div className="text-2xl">{isConnected ? "Waiting for video stream..." : "Connecting to backend..."}</div>
        )}

        {/* UI Overlay */}
        <div className="absolute top-0 left-0 w-full h-full p-6 pointer-events-none">
          {/* Create these components using the same logic as the Gauge */}
          {/* <Header isCalibrated={data.is_calibrated} />
          <div className="mt-4 flex justify-between">
            <HoldStatusCard isHolding={data.is_holding} holdDuration={data.hold_duration} />
            <ScoreCard score={data.score} />
          </div> */}
          
          <div className="absolute bottom-6 left-6">
            <IntensityGauge difficulty={data.difficulty} />
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;