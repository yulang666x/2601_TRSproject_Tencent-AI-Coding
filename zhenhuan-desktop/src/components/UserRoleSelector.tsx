import { getPlayableCharacters } from '../config/characters';
import './UserRoleSelector.css';

interface Character {
  id: string;
  name: string;
  avatar: string;
  description: string;
  personality: string[];
  color: string;
}

interface UserRoleSelectorProps {
  selectedUserRole: string;
  onSelectUserRole: (roleId: string) => void;
}

export default function UserRoleSelector({
  selectedUserRole,
  onSelectUserRole
}: UserRoleSelectorProps) {
  const playableCharacters = getPlayableCharacters();

  return (
    <div className="user-role-selector">
      <h3>选择您的身份</h3>
      <div className="user-role-grid">
        {playableCharacters.map((character) => (
          <div
            key={character.id}
            className={`user-role-card ${selectedUserRole === character.id ? 'selected' : ''}`}
            onClick={() => onSelectUserRole(character.id)}
            style={{ '--char-color': character.color } as React.CSSProperties}
          >
            <div className="user-role-avatar">{character.avatar}</div>
            <div className="user-role-name">{character.name}</div>
            <div className="user-role-description">{character.description}</div>
          </div>
        ))}
      </div>
    </div>
  );
}
