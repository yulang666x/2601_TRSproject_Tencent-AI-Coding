// 角色配置
export interface Character {
  id: string;
  name: string;
  avatar: string;
  description: string;
  personality: string[];
  color: string;
  isPlayable: boolean; // 是否可被玩家选择
}

export const characters: Character[] = [
  // 玩家可选择的角色
  {
    id: 'huangshang',
    name: '皇上',
    avatar: '👑',
    description: '威严睿智,深谋远虑的帝王',
    personality: ['威严', '睿智', '沉稳'],
    color: '#FFD700',
    isPlayable: true
  },
  {
    id: 'huafei',
    name: '华妃',
    avatar: '💄',
    description: '骄横任性,直率强势的宠妃',
    personality: ['骄横', '任性', '强势'],
    color: '#FF4500',
    isPlayable: true
  },
  {
    id: 'suqin',
    name: '苏培盛',
    avatar: '🤴',
    description: '宫廷总管太监,忠心耿耿',
    personality: ['忠心', '机敏', '圆滑'],
    color: '#8B4513',
    isPlayable: true
  },
  // AI角色
  {
    id: 'zhenhuan',
    name: '甄嬛',
    avatar: '👸',
    description: '深得康熙帝宠爱的妃子,聪慧优雅,温婉但有主见',
    personality: ['聪慧', '隐忍', '善良'],
    color: '#FFB6C1',
    isPlayable: false
  },
  {
    id: 'meizhuang',
    name: '沈眉庄',
    avatar: '🌸',
    description: '甄嬛的好友,端庄贤淑,温柔善良',
    personality: ['端庄', '贤淑', '温柔'],
    color: '#DDA0DD',
    isPlayable: false
  },
  {
    id: 'niangniang',
    name: '皇后',
    avatar: '👘',
    description: '端庄威严,深藏不露的中宫之主',
    personality: ['端庄', '威严', '深沉'],
    color: '#8B4513',
    isPlayable: false
  },
  {
    id: 'anling',
    name: '安陵容',
    avatar: '🥀',
    description: '温婉柔弱的妃子,多愁善感',
    personality: ['温婉', '柔弱', '敏感'],
    color: '#FF69B4',
    isPlayable: false
  }
];

// 获取可被玩家选择的角色
export const getPlayableCharacters = (): Character[] => {
  return characters.filter(char => char.isPlayable);
};

// 获取AI角色
export const getAICharacters = (): Character[] => {
  return characters.filter(char => !char.isPlayable);
};

// 根据ID获取角色
export const getCharacterById = (id: string): Character | undefined => {
  return characters.find(char => char.id === id);
};

// 根据名称获取角色ID
export const getCharacterIdByName = (name: string): string => {
  const character = characters.find(char => char.name === name);
  return character ? character.id : 'zhenhuan';
};
