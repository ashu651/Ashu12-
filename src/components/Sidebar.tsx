import React, { useState } from 'react';
import { 
  MessageSquare, 
  FileText, 
  Settings, 
  Folder, 
  Plus,
  Terminal,
  GitBranch
} from 'lucide-react';

export const Sidebar: React.FC = () => {
  const [activeTab, setActiveTab] = useState<'chat' | 'files' | 'terminal'>('chat');

  const tabs = [
    { id: 'chat' as const, icon: MessageSquare, label: 'Chat' },
    { id: 'files' as const, icon: FileText, label: 'Files' },
    { id: 'terminal' as const, icon: Terminal, label: 'Terminal' },
  ];

  return (
    <div className="w-12 bg-gray-800 border-r border-gray-700 flex flex-col items-center py-4">
      <div className="space-y-2 mb-8">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={`w-8 h-8 flex items-center justify-center rounded-lg transition-colors ${
              activeTab === tab.id
                ? 'bg-blue-600 text-white'
                : 'text-gray-400 hover:text-white hover:bg-gray-700'
            }`}
            title={tab.label}
          >
            <tab.icon className="w-4 h-4" />
          </button>
        ))}
      </div>
      
      <div className="flex-1" />
      
      <div className="space-y-2">
        <button className="w-8 h-8 flex items-center justify-center text-gray-400 hover:text-white hover:bg-gray-700 rounded-lg transition-colors">
          <Plus className="w-4 h-4" />
        </button>
        <button className="w-8 h-8 flex items-center justify-center text-gray-400 hover:text-white hover:bg-gray-700 rounded-lg transition-colors">
          <GitBranch className="w-4 h-4" />
        </button>
        <button className="w-8 h-8 flex items-center justify-center text-gray-400 hover:text-white hover:bg-gray-700 rounded-lg transition-colors">
          <Settings className="w-4 h-4" />
        </button>
      </div>
    </div>
  );
};