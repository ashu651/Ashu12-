import React, { useState } from 'react';
import { Sidebar } from './components/Sidebar';
import { ChatArea } from './components/ChatArea';
import { CodeEditor } from './components/CodeEditor';
import { FileExplorer } from './components/FileExplorer';
import { Header } from './components/Header';

export interface FileItem {
  id: string;
  name: string;
  type: 'file' | 'folder';
  content?: string;
  children?: FileItem[];
}

export interface Message {
  id: string;
  type: 'user' | 'ai';
  content: string;
  timestamp: Date;
  code?: string;
  language?: string;
}

function App() {
  const [activeFile, setActiveFile] = useState<FileItem | null>(null);
  const [messages, setMessages] = useState<Message[]>([
    {
      id: '1',
      type: 'ai',
      content: 'Hello! I\'m your AI coding assistant. I can help you build applications, write code, fix bugs, and answer technical questions. What would you like to create today?',
      timestamp: new Date(),
    }
  ]);
  const [files, setFiles] = useState<FileItem[]>([
    {
      id: '1',
      name: 'src',
      type: 'folder',
      children: [
        {
          id: '2',
          name: 'App.tsx',
          type: 'file',
          content: 'import React from \'react\';\n\nfunction App() {\n  return (\n    <div className="min-h-screen bg-gray-100">\n      <h1>Hello World</h1>\n    </div>\n  );\n}\n\nexport default App;'
        },
        {
          id: '3',
          name: 'index.css',
          type: 'file',
          content: '@tailwind base;\n@tailwind components;\n@tailwind utilities;'
        }
      ]
    }
  ]);

  const handleSendMessage = (content: string) => {
    const userMessage: Message = {
      id: Date.now().toString(),
      type: 'user',
      content,
      timestamp: new Date(),
    };

    setMessages(prev => [...prev, userMessage]);

    // Simulate AI response
    setTimeout(() => {
      const aiResponse = generateAIResponse(content);
      setMessages(prev => [...prev, aiResponse]);
    }, 1000);
  };

  const generateAIResponse = (userInput: string): Message => {
    const lowerInput = userInput.toLowerCase();
    
    if (lowerInput.includes('component') || lowerInput.includes('react')) {
      return {
        id: (Date.now() + 1).toString(),
        type: 'ai',
        content: 'I\'ll help you create a React component. Here\'s a modern, functional component with TypeScript:',
        timestamp: new Date(),
        code: `import React, { useState } from 'react';

interface Props {
  title?: string;
}

const MyComponent: React.FC<Props> = ({ title = 'Default Title' }) => {
  const [count, setCount] = useState(0);

  return (
    <div className="p-6 bg-white rounded-lg shadow-md">
      <h2 className="text-2xl font-bold mb-4">{title}</h2>
      <p className="text-gray-600 mb-4">Count: {count}</p>
      <button
        onClick={() => setCount(count + 1)}
        className="px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600 transition-colors"
      >
        Increment
      </button>
    </div>
  );
};

export default MyComponent;`,
        language: 'tsx'
      };
    }
    
    if (lowerInput.includes('api') || lowerInput.includes('fetch')) {
      return {
        id: (Date.now() + 1).toString(),
        type: 'ai',
        content: 'Here\'s a modern API integration example with error handling and TypeScript:',
        timestamp: new Date(),
        code: `import { useState, useEffect } from 'react';

interface ApiResponse {
  data: any;
  loading: boolean;
  error: string | null;
}

const useApi = (url: string): ApiResponse => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);
        const response = await fetch(url);
        if (!response.ok) {
          throw new Error('Network response was not ok');
        }
        const result = await response.json();
        setData(result);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'An error occurred');
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, [url]);

  return { data, loading, error };
};`,
        language: 'tsx'
      };
    }

    return {
      id: (Date.now() + 1).toString(),
      type: 'ai',
      content: 'I understand you want help with coding. I can assist you with:\n\n• Creating React components\n• Building APIs and backend services\n• Writing TypeScript/JavaScript\n• Styling with Tailwind CSS\n• Database integration\n• Testing and debugging\n\nWhat specific feature would you like to implement?',
      timestamp: new Date(),
    };
  };

  const handleFileSelect = (file: FileItem) => {
    if (file.type === 'file') {
      setActiveFile(file);
    }
  };

  const handleFileUpdate = (fileId: string, newContent: string) => {
    const updateFile = (items: FileItem[]): FileItem[] => {
      return items.map(item => {
        if (item.id === fileId) {
          return { ...item, content: newContent };
        }
        if (item.children) {
          return { ...item, children: updateFile(item.children) };
        }
        return item;
      });
    };

    setFiles(updateFile(files));
    if (activeFile?.id === fileId) {
      setActiveFile({ ...activeFile, content: newContent });
    }
  };

  return (
    <div className="h-screen bg-gray-900 text-white flex flex-col">
      <Header />
      <div className="flex-1 flex overflow-hidden">
        <Sidebar />
        <div className="flex-1 flex">
          <div className="w-80 bg-gray-800 border-r border-gray-700">
            <FileExplorer 
              files={files}
              onFileSelect={handleFileSelect}
              activeFile={activeFile}
            />
          </div>
          <div className="flex-1 flex flex-col">
            <CodeEditor
              file={activeFile}
              onUpdate={handleFileUpdate}
            />
          </div>
          <div className="w-96 bg-gray-800 border-l border-gray-700">
            <ChatArea
              messages={messages}
              onSendMessage={handleSendMessage}
            />
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;