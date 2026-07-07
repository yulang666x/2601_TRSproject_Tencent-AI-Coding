import React from 'react';
import { CharacterAttributes, Achievement } from '../types';
import { getCharacterById } from '../config/characters';
import './AttributesPanel.css';

// 属性面板组件Props
interface AttributesPanelProps {
  characterId: string;
  attributes: CharacterAttributes | null;
  achievements: Achievement[];
  onRefresh: () => void;
}

// 五项属性显示配置：标签、图标、配色
const ATTRIBUTE_CONFIG = [
  { key: 'loyalty' as const, label: '忠诚度', icon: '💎', color: '#c0392b' },
  { key: 'wisdom' as const, label: '智慧值', icon: '📚', color: '#8e44ad' },
  { key: 'favorability' as const, label: '好感度', icon: '💕', color: '#e91e63' },
  { key: 'intimacy' as const, label: '亲密度', icon: '🌸', color: '#e67e22' },
  { key: 'trust' as const, label: '信任度', icon: '🛡️', color: '#27ae60' }
];

// 称号表：根据等级（0-10）映射对应称号
const TITLES = ['初识', '相识', '相知', '熟悉', '熟稔', '知己', '挚友', '密友', '挚爱', '知音', '心心相印'];

// 计算角色等级（0-10）：五项属性平均值除以10取整
const calculateLevel = (attr: CharacterAttributes): number => {
  const avg = (attr.loyalty + attr.wisdom + attr.favorability + attr.intimacy + attr.trust) / 5;
  return Math.min(10, Math.floor(avg / 10));
};

// 根据等级获取称号
const getTitle = (level: number): string => {
  return TITLES[Math.min(level, 10)] || '初识';
};

const AttributesPanel: React.FC<AttributesPanelProps> = ({
  characterId,
  attributes,
  achievements,
  onRefresh
}) => {
  // 获取角色信息
  const character = getCharacterById(characterId);
  // 计算等级与称号
  const level = attributes ? calculateLevel(attributes) : 0;
  const title = getTitle(level);

  return (
    <div className="attributes-panel">
      {/* 头部：角色信息与刷新按钮 */}
      <div className="panel-header">
        <div className="character-info">
          <span className="character-avatar">{character?.avatar || '👤'}</span>
          <div className="character-details">
            <h2 className="character-name">{character?.name || '未知角色'}</h2>
            <div className="character-meta">
              <span className="character-level">Lv.{level}</span>
              <span className="character-title">{title}</span>
            </div>
          </div>
        </div>
        <button className="refresh-btn" onClick={onRefresh} title="刷新属性" aria-label="刷新属性">
          ↻
        </button>
      </div>

      {/* 属性列表 */}
      {attributes ? (
        <div className="attributes-list">
          {ATTRIBUTE_CONFIG.map((config) => {
            const value = attributes[config.key];
            return (
              <div className="attribute-item" key={config.key}>
                <div className="attribute-header">
                  <span className="attribute-icon">{config.icon}</span>
                  <span className="attribute-label">{config.label}</span>
                  <span className="attribute-value">{value}</span>
                </div>
                <div className="progress-bar">
                  <div
                    className="progress-fill"
                    style={{
                      width: `${value}%`,
                      background: `linear-gradient(90deg, ${config.color}aa, ${config.color})`
                    }}
                  />
                </div>
              </div>
            );
          })}
        </div>
      ) : (
        <div className="no-attributes">
          <p>暂无属性数据</p>
        </div>
      )}

      {/* 成就列表 */}
      <div className="achievements-section">
        <h3 className="section-title">🎖️ 已解锁成就</h3>
        {achievements.length > 0 ? (
          <div className="achievements-list">
            {achievements.map((achievement) => (
              <div className="achievement-item" key={achievement.id}>
                <span className="achievement-icon">{achievement.icon}</span>
                <div className="achievement-info">
                  <div className="achievement-title">{achievement.title}</div>
                  <div className="achievement-description">{achievement.description}</div>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="no-achievements">
            <p>尚未解锁任何成就</p>
          </div>
        )}
      </div>
    </div>
  );
};

export default AttributesPanel;
