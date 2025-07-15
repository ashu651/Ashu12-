import React, { useState, useEffect } from 'react';
import { FileItem } from '../App';
import { Save, Play, Download } from 'lucide-react';

interface CodeEditorProps {
  file: FileItem | null;
  onUpdate: (fileId: string, content: string) => void;
}

export const CodeEditor: React.FC<CodeEditorProps> = ({ file, onUpdate }) => {
  const [content, setContent] = useState('');
  const [unsaved, setUnsaved] = useState(false);

  useEffect(() => {
    if (file?.content) {
      setContent(file.content);
      setUnsaved(false);
    }
  }, [file]);

  const handleContentChange = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    setContent(e.target.value);
    setUnsaved(true);
  };

  const handleSave = () => {
    if (file) {
      onUpdate(file.id, content);
      setUnsaved(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.ctrlKey && e.key === 's') {
      e.preventDefault();
      handleSave();
    }
  };

  if (!file) {
    return (
      <div className="flex-1 flex items-center justify-center bg-gray-900 text-gray-400">
        <div className="text-center">
          <div className="text-6xl mb-4">📝</div>
          <p className="text-xl mb-2">No file selected</p>
          <p className="text-sm">Select a file from the explorer to start editing</p>
        </div>
      </div>
    );
  }

  return (
    <div className="flex-1 flex flex-col bg-gray-900">
      <div className="flex items-center justify-between p-3 border-b border-gray-700">
        <div className="flex items-center space-x-3">
          <span className="text-sm font-medium text-gray-300">{file.name}</span>
          {unsaved && (
            <span className="text-xs text-yellow-400">• Unsaved</span>
          )}
        </div>
        <div className="flex items-center space-x-2">
          <button
            onClick={handleSave}
            disabled={!unsaved}
            className="flex items-center space-x-1 px-3 py-1.5 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-600 disabled:cursor-not-allowed text-white rounded text-sm transition-colors"
          >
            <Save className="w-3 h-3" />
            <span>Save</span>
          </button>
          <button className="flex items-center space-x-1 px-3 py-1.5 bg-green-600 hover:bg-green-700 text-white rounded text-sm transition-colors">
            <Play className="w-3 h-3" />
            <span>Run</span>
          </button>
          <button className="flex items-center space-x-1 px-3 py-1.5 bg-gray-600 hover:bg-gray-700 text-white rounded text-sm transition-colors">
            <Download className="w-3 h-3" />
            <span>Export</span>
          </button>
        </div>
      </div>
      
      <div className="flex-1 relative">
        <textarea
          value={content}
          onChange={handleContentChange}
          onKeyDown={handleKeyDown}
          className="w-full h-full bg-gray-900 text-gray-100 p-4 font-mono text-sm leading-relaxed resize-none focus:outline-none"
          placeholder="Start typing your code here..."
          spellCheck={false}
        />
        <div className="absolute bottom-4 right-4 text-xs text-gray-500">
          Lines: {content.split('\n').length} | Characters: {content.length}
        </div>
      </div>
    </div>
  );
};