import './CharacterSelector.css';

interface Character {
  id: string;
  name: string;
  avatar: string;
  description: string;
  personality: string[];
  color: string;
}

interface CharacterSelectorProps {
  characters: Character[];
  selectedCharacter: string;
  onSelectCharacter: (characterId: string) => void;
}

export default function CharacterSelector({
  characters,
  selectedCharacter,
  onSelectCharacter
}: CharacterSelectorProps) {
  return (
    <div className="character-selector">
      <h3>选择角色</h3>
      <div className="character-grid">
        {characters.map((character) => (
          <div
            key={character.id}
            className={`character-card ${selectedCharacter === character.id ? 'selected' : ''}`}
            onClick={() => onSelectCharacter(character.id)}
            style={{ '--char-color': character.color } as React.CSSProperties}
          >
            <div className="character-avatar">{character.avatar}</div>
            <div className="character-name">{character.name}</div>
            <div className="character-description">{character.description}</div>
            <div className="character-personality">
              {character.personality.map((trait) => (
                <span key={trait} className="personality-tag">
                  {trait}
                </span>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
