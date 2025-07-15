import React from 'react';
import { Code, Zap, Menu } from 'lucide-react';

export const Header: React.FC = () => {
  return (
    <header className="h-14 bg-gray-900 border-b border-gray-700 flex items-center justify-between px-4">
      <div className="flex items-center space-x-3">
        <div className="flex items-center space-x-2">
          <div className="w-8 h-8 bg-gradient-to-r from-blue-500 to-purple-600 rounded-lg flex items-center justify-center">
            <Zap className="w-4 h-4 text-white" />
          </div>
          <span className="text-xl font-bold bg-gradient-to-r from-blue-400 to-purple-500 bg-clip-text text-transparent">
            CodeAI
          </span>
        </div>
      </div>
      
      <div className="flex items-center space-x-4">
        <button className="flex items-center space-x-2 px-3 py-1.5 bg-blue-600 hover:bg-blue-700 rounded-lg transition-colors">
          <Code className="w-4 h-4" />
          <span className="text-sm">Deploy</span>
        </button>
        <button className="p-2 hover:bg-gray-700 rounded-lg transition-colors">
          <Menu className="w-4 h-4" />
        </button>
      </div>
    </header>
  );
};