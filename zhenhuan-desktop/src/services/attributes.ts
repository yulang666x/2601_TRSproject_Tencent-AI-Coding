// 属性养成服务：封装角色属性相关的数据读写与计算逻辑
import { CharacterAttributes, MessageRating, Achievement } from '../types';
import { getCharacterById } from '../config/characters';

// 排行榜条目类型
export interface LeaderboardEntry {
  characterId: string;
  characterName: string;
  totalScore: number;
  level: number;
  title: string;
}

// 成就定义（配置项，用于判定解锁条件）
interface AchievementDefinition {
  id: string;
  title: string;
  description: string;
  icon: string;
  // 单属性阈值：指定属性需达到的最低值
  threshold?: {
    loyalty?: number;
    wisdom?: number;
    favorability?: number;
    intimacy?: number;
    trust?: number;
  };
  // 全属性阈值：所有属性需同时达到的最低值
  allThreshold?: number;
}

// 成就配置表：定义所有可解锁的成就及其条件
const ACHIEVEMENT_DEFINITIONS: AchievementDefinition[] = [
  {
    id: 'first_meeting',
    title: '初次相遇',
    description: '与角色首次结缘',
    icon: '🌸',
    allThreshold: 10
  },
  {
    id: 'loyal_heart',
    title: '赤诚之心',
    description: '忠诚度达到50',
    icon: '💎',
    threshold: { loyalty: 50 }
  },
  {
    id: 'wisdom_scholar',
    title: '博学多才',
    description: '智慧值达到50',
    icon: '📚',
    threshold: { wisdom: 50 }
  },
  {
    id: 'sweet_heart',
    title: '情意绵绵',
    description: '好感度达到50',
    icon: '💕',
    threshold: { favorability: 50 }
  },
  {
    id: 'close_friend',
    title: '亲密无间',
    description: '亲密度达到50',
    icon: '🤝',
    threshold: { intimacy: 50 }
  },
  {
    id: 'trusted_ally',
    title: '深信不疑',
    description: '信任度达到50',
    icon: '🛡️',
    threshold: { trust: 50 }
  },
  {
    id: 'soulmate',
    title: '心心相印',
    description: '所有属性达到80',
    icon: '👑',
    allThreshold: 80
  },
  {
    id: 'perfected',
    title: '圆满之境',
    description: '所有属性达到100',
    icon: '🌟',
    allThreshold: 100
  }
];

// 称号表：根据角色等级（0-10）映射对应称号
const TITLES = ['初识', '相识', '相知', '熟悉', '熟稔', '知己', '挚友', '密友', '挚爱', '知音', '心心相印'];

class AttributesService {
  // localStorage 存储键
  private readonly STORAGE_KEY = 'characterAttributes';

  // 获取角色属性
  async getAttributes(characterId: string): Promise<CharacterAttributes | null> {
    try {
      const allAttributes = this.getAllAttributes();
      const attributes = allAttributes[characterId];

      if (attributes) {
        return attributes;
      }

      // 未找到则初始化默认属性
      const defaultAttributes: CharacterAttributes = {
        characterId,
        loyalty: 10,
        wisdom: 10,
        favorability: 10,
        intimacy: 10,
        trust: 10,
        updatedAt: Date.now()
      };
      this.saveAttributes(defaultAttributes);
      return defaultAttributes;
    } catch (error) {
      console.error('获取角色属性失败:', error);
      return null;
    }
  }

  // 更新属性（根据消息评分）
  async updateAttributes(characterId: string, rating: MessageRating): Promise<CharacterAttributes | null> {
    try {
      const current = await this.getAttributes(characterId);
      if (!current) {
        return null;
      }

      // 根据评分更新对应属性
      // 一致性评分 -> 忠诚度
      // 准确性评分 -> 智慧值
      // 情感评分 -> 好感度
      // 自然度评分 -> 亲密度
      // 总体评分 -> 信任度
      const updated: CharacterAttributes = {
        characterId,
        loyalty: this.clamp(current.loyalty + this.scoreToBoost(rating.consistencyScore)),
        wisdom: this.clamp(current.wisdom + this.scoreToBoost(rating.accuracyScore)),
        favorability: this.clamp(current.favorability + this.scoreToBoost(rating.emotionScore)),
        intimacy: this.clamp(current.intimacy + this.scoreToBoost(rating.naturalnessScore)),
        trust: this.clamp(current.trust + this.scoreToBoost(rating.overallScore)),
        updatedAt: Date.now()
      };

      this.saveAttributes(updated);
      console.log(`角色 ${characterId} 属性已更新:`, updated);
      return updated;
    } catch (error) {
      console.error('更新角色属性失败:', error);
      return null;
    }
  }

  // 获取角色成就（根据当前属性判定已解锁的成就）
  async getAchievements(characterId: string): Promise<Achievement[]> {
    try {
      const attributes = await this.getAttributes(characterId);
      if (!attributes) {
        return [];
      }

      // 遍历成就配置表，筛选已解锁的成就
      const unlockedAchievements: Achievement[] = [];
      const now = Date.now();

      for (const definition of ACHIEVEMENT_DEFINITIONS) {
        if (this.checkAchievementUnlocked(definition, attributes)) {
          unlockedAchievements.push({
            id: definition.id,
            title: definition.title,
            description: definition.description,
            icon: definition.icon,
            unlockedAt: now
          });
        }
      }

      return unlockedAchievements;
    } catch (error) {
      console.error('获取角色成就失败:', error);
      return [];
    }
  }

  // 获取排行榜（按总分降序排列）
  async getLeaderboard(): Promise<LeaderboardEntry[]> {
    try {
      const allAttributes = this.getAllAttributes();
      const entries: LeaderboardEntry[] = [];

      for (const characterId in allAttributes) {
        const attr = allAttributes[characterId];
        const totalScore = attr.loyalty + attr.wisdom + attr.favorability + attr.intimacy + attr.trust;
        const level = this.calculateLevel(attr);
        const title = this.getTitle(level);

        entries.push({
          characterId,
          characterName: this.getCharacterName(characterId),
          totalScore,
          level,
          title
        });
      }

      // 按总分降序排序
      entries.sort((a, b) => b.totalScore - a.totalScore);
      return entries;
    } catch (error) {
      console.error('获取排行榜失败:', error);
      return [];
    }
  }

  // 计算角色等级（0-10）：五项属性平均值除以10取整
  calculateLevel(attr: CharacterAttributes): number {
    const avg = (attr.loyalty + attr.wisdom + attr.favorability + attr.intimacy + attr.trust) / 5;
    return Math.min(10, Math.floor(avg / 10));
  }

  // 根据等级获取称号
  getTitle(level: number): string {
    return TITLES[Math.min(level, 10)] || '初识';
  }

  // ===== 私有辅助方法 =====

  // 评分转换为属性增量（1-5分对应1-5点增量）
  private scoreToBoost(score: number): number {
    return Math.max(0, Math.min(5, score));
  }

  // 限制属性值在0-100范围内
  private clamp(value: number): number {
    return Math.max(0, Math.min(100, value));
  }

  // 检查成就是否已解锁
  private checkAchievementUnlocked(def: AchievementDefinition, attr: CharacterAttributes): boolean {
    // 检查单属性阈值
    if (def.threshold) {
      if (def.threshold.loyalty !== undefined && attr.loyalty < def.threshold.loyalty) return false;
      if (def.threshold.wisdom !== undefined && attr.wisdom < def.threshold.wisdom) return false;
      if (def.threshold.favorability !== undefined && attr.favorability < def.threshold.favorability) return false;
      if (def.threshold.intimacy !== undefined && attr.intimacy < def.threshold.intimacy) return false;
      if (def.threshold.trust !== undefined && attr.trust < def.threshold.trust) return false;
    }

    // 检查全属性阈值
    if (def.allThreshold !== undefined) {
      if (attr.loyalty < def.allThreshold) return false;
      if (attr.wisdom < def.allThreshold) return false;
      if (attr.favorability < def.allThreshold) return false;
      if (attr.intimacy < def.allThreshold) return false;
      if (attr.trust < def.allThreshold) return false;
    }

    return true;
  }

  // 从 localStorage 读取所有角色的属性
  private getAllAttributes(): Record<string, CharacterAttributes> {
    try {
      const data = localStorage.getItem(this.STORAGE_KEY);
      return data ? JSON.parse(data) : {};
    } catch (error) {
      console.error('读取属性数据失败:', error);
      return {};
    }
  }

  // 保存角色属性到 localStorage
  private saveAttributes(attributes: CharacterAttributes): void {
    try {
      const allAttributes = this.getAllAttributes();
      allAttributes[attributes.characterId] = attributes;
      localStorage.setItem(this.STORAGE_KEY, JSON.stringify(allAttributes));
    } catch (error) {
      console.error('保存属性数据失败:', error);
    }
  }

  // 根据角色ID获取角色名称
  private getCharacterName(characterId: string): string {
    const character = getCharacterById(characterId);
    return character ? character.name : characterId;
  }
}

export default new AttributesService();
