import './ModeSelector.css';

interface ModeSelectorProps {
  currentMode: 'chat' | 'roleplay' | 'chatroom';
  onSelectMode: (mode: 'chat' | 'roleplay' | 'chatroom') => void;
}

export default function ModeSelector({ currentMode, onSelectMode }: ModeSelectorProps) {
  const modes = [
    { id: 'chat' as const, name: '普通聊天', icon: '💬' },
    { id: 'roleplay' as const, name: '角色扮演', icon: '🎭' },
    { id: 'chatroom' as const, name: '多人聊天室', icon: '🏛' }
  ];

  return (
    <div className="mode-selector">
      <h3>对话模式</h3>
      <div className="mode-buttons">
        {modes.map((mode) => (
          <button
            key={mode.id}
            className={`mode-button ${currentMode === mode.id ? 'active' : ''}`}
            onClick={() => onSelectMode(mode.id)}
          >
            <span className="mode-icon">{mode.icon}</span>
            <span className="mode-name">{mode.name}</span>
          </button>
        ))}
      </div>
    </div>
  );
}
