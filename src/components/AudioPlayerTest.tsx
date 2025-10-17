import { useState } from "react";
import { AudioPlayer } from "./AudioPlayer";
import { Button } from "@/components/ui/button";

export const AudioPlayerTest = () => {
  const [testFile, setTestFile] = useState<File | null>(null);

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      setTestFile(file);
    }
  };

  return (
    <div className="p-8 max-w-2xl mx-auto">
      <h2 className="text-2xl font-bold mb-4">Audio Player Test</h2>
      
      <div className="mb-4">
        <input
          type="file"
          accept="audio/*"
          onChange={handleFileSelect}
          className="mb-4"
        />
        <p className="text-sm text-gray-600">
          Select an audio file to test the player
        </p>
      </div>

      {testFile && (
        <div>
          <h3 className="text-lg font-semibold mb-2">Test File:</h3>
          <p className="text-sm text-gray-600 mb-4">
            {testFile.name} - {testFile.type} - {(testFile.size / 1024 / 1024).toFixed(2)} MB
          </p>
          
          <AudioPlayer file={testFile} />
          
          <Button 
            onClick={() => setTestFile(null)}
            variant="outline"
            className="mt-4"
          >
            Clear Test
          </Button>
        </div>
      )}
    </div>
  );
};






