import React, { useState } from 'react';
import { MessageRating } from '../types';
import './RatingModal.css';

interface RatingModalProps {
  messageId: string;
  characterName: string;
  onClose: () => void;
  onSubmit: (rating: MessageRating) => void;
}

const RatingModal: React.FC<RatingModalProps> = ({ messageId, characterName, onClose, onSubmit }) => {
  const [consistencyScore, setConsistencyScore] = useState(5);
  const [accuracyScore, setAccuracyScore] = useState(5);
  const [naturalnessScore, setNaturalnessScore] = useState(5);
  const [emotionScore, setEmotionScore] = useState(5);
  const [overallScore, setOverallScore] = useState(5);
  const [comment, setComment] = useState('');

  const handleSubmit = () => {
    const rating: MessageRating = {
      messageId,
      consistencyScore,
      accuracyScore,
      naturalnessScore,
      emotionScore,
      overallScore,
      comment: comment.trim() || undefined,
      timestamp: Date.now()
    };
    onSubmit(rating);
    onClose();
  };

  const renderStars = (score: number, setScore: (value: number) => void) => {
    return (
      <div className="stars">
        {[1, 2, 3, 4, 5].map((value) => (
          <span
            key={value}
            className={`star ${value <= score ? 'filled' : ''}`}
            onClick={() => setScore(value)}
          >
            ★
          </span>
        ))}
      </div>
    );
  };

  return (
    <div className="rating-modal-overlay" onClick={onClose}>
      <div className="rating-modal" onClick={(e) => e.stopPropagation()}>
        <div className="rating-header">
          <h3>评价与{characterName}的对话</h3>
          <button className="close-btn" onClick={onClose}>×</button>
        </div>

        <div className="rating-content">
          <div className="rating-item">
            <label>角色一致性</label>
            <div className="rating-description">角色的语言风格、性格特征是否一致</div>
            {renderStars(consistencyScore, setConsistencyScore)}
            <span className="score-label">{consistencyScore}/5</span>
          </div>

          <div className="rating-item">
            <label>历史准确性</label>
            <div className="rating-description">对话内容是否符合历史背景和人物关系</div>
            {renderStars(accuracyScore, setAccuracyScore)}
            <span className="score-label">{accuracyScore}/5</span>
          </div>

          <div className="rating-item">
            <label>自然度</label>
            <div className="rating-description">对话是否流畅自然,符合真实交流</div>
            {renderStars(naturalnessScore, setNaturalnessScore)}
            <span className="score-label">{naturalnessScore}/5</span>
          </div>

          <div className="rating-item">
            <label>情感表达</label>
            <div className="rating-description">情感表达是否恰当,符合场景</div>
            {renderStars(emotionScore, setEmotionScore)}
            <span className="score-label">{emotionScore}/5</span>
          </div>

          <div className="rating-item overall-rating">
            <label>总体评分</label>
            <div className="rating-description">整体对话质量评价</div>
            {renderStars(overallScore, setOverallScore)}
            <span className="score-label overall-label">{overallScore}/5</span>
          </div>

          <div className="rating-comment">
            <label>补充说明(可选)</label>
            <textarea
              placeholder="请输入您的评价和建议..."
              value={comment}
              onChange={(e) => setComment(e.target.value)}
              maxLength={200}
            />
            <div className="char-count">{comment.length}/200</div>
          </div>
        </div>

        <div className="rating-footer">
          <button className="btn-cancel" onClick={onClose}>取消</button>
          <button className="btn-submit" onClick={handleSubmit}>提交评价</button>
        </div>
      </div>
    </div>
  );
};

export default RatingModal;
