"""
Japanese Vocabulary Review App - Flask Backend
"""

from flask import Flask, render_template, jsonify, request
import json
import os
from vocabulary_parser import load_vocabulary
from question_generator import generate_question, get_weighted_word
from vocab_check import run_vocab_checks

app = Flask(__name__)

# Global variables
VOCAB_FILE = 'vocabulary.txt'
STATS_FILE = 'data/stats.json'

# Load vocabulary on startup
vocab_parser = load_vocabulary(VOCAB_FILE)
# Run vocabulary checks on startup
run_vocab_checks(vocab_parser.vocabulary)
vocabulary = vocab_parser.vocabulary
vocab_with_chinese = vocab_parser.get_vocab_with_chinese()
vocab_without_chinese = vocab_parser.get_vocab_without_chinese()

# Load or initialize stats
def load_stats():
    if os.path.exists(STATS_FILE):
        with open(STATS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {
        'total_answered': 0,
        'correct_count': 0,
        'word_stats': {}
    }

def save_stats(stats):
    os.makedirs('data', exist_ok=True)
    with open(STATS_FILE, 'w', encoding='utf-8') as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)

stats = load_stats()


def check_answer(question, user_answer):
    """Check if the answer is correct"""
    correct_answers = question.get('all_answers', [question.get('correct_answer', '')])

    # Normalize answers for comparison
    user_answer_normalized = user_answer.strip().lower()
    correct_normalized = [ans.strip().lower() for ans in correct_answers]

    # Check if user's answer matches any correct form
    is_correct = user_answer_normalized in correct_normalized

    # Also check against all dictionary forms for input questions
    if not is_correct and question.get('type') == 'input':
        for form in question.get('japanese_forms', []):
            if user_answer_normalized == form.strip().lower():
                is_correct = True
                break

    return is_correct


@app.route('/')
def index():
    """Render the main page"""
    return render_template('index.html',
                            total_vocab=len(vocabulary),
                            verb_count=len(vocab_with_chinese))


@app.route('/api/question', methods=['GET'])
def get_question():
    """Get a new question"""
    question = generate_question(vocabulary, vocab_with_chinese, stats)
    return jsonify(question)


@app.route('/api/answer', methods=['POST'])
def submit_answer():
    """Submit an answer and get result"""
    data = request.json
    question_id = data.get('question_id')
    user_answer = data.get('user_answer', '')
    word_id = data.get('word_id')

    # Check answer
    is_correct = check_answer(data.get('question', {}), user_answer)

    # Update stats
    stats['total_answered'] += 1
    if is_correct:
        stats['correct_count'] += 1

    if word_id not in stats['word_stats']:
        stats['word_stats'][word_id] = {'correct': 0, 'wrong': 0, 'weight_fix': 0}

    # 确保有 weight_fix 字段（向后兼容）
    if 'weight_fix' not in stats['word_stats'][word_id]:
        stats['word_stats'][word_id]['weight_fix'] = 0

    if is_correct:
        stats['word_stats'][word_id]['correct'] += 1
    else:
        stats['word_stats'][word_id]['wrong'] += 1

    # 更新收藏词库的 answered 状态
    if 'favorites' in stats and word_id in stats['favorites']:
        stats['favorites'][word_id]['answered'] = True

        # 检查是否所有收藏词都已回答
        all_answered = all(fav_data.get('answered', False) for fav_data in stats['favorites'].values())
        if all_answered:
            # 重置所有收藏词的 answered 状态
            for fav_id in stats['favorites']:
                stats['favorites'][fav_id]['answered'] = False

    # 更新 fav_cycle
    current_cycle = stats.get('fav_cycle', 0)
    stats['fav_cycle'] = (current_cycle + 1) % 10

    save_stats(stats)

    # Get correct answers for display
    correct_answers = data.get('question', {}).get('all_answers', [])
    correct_answer = data.get('question', {}).get('correct_answer', '')

    # 获取当前单词的 stats 信息
    word_stat = stats['word_stats'].get(word_id, {})
    # 计算权重 - 查找单词并调用 get_weighted_word
    word = next((w for w in vocabulary if w['id'] == word_id), None)
    calculated_weight = get_weighted_word([word], stats, select_word=False) if word else 10

    # 获取收藏状态
    total_count = word_stat.get('correct', 0) + word_stat.get('wrong', 0)
    favorited = 'favorites' in stats and word_id in stats['favorites']

    return jsonify({
        'correct': is_correct,
        'correct_answer': correct_answer,
        'all_answers': correct_answers,
        'japanese_forms': data.get('question', {}).get('japanese_forms', []),
        'favorited': favorited,
        'locked': total_count <= 3,
        'word_stats': {
            'correct': word_stat.get('correct', 0),
            'wrong': word_stat.get('wrong', 0),
            'weight_fix': word_stat.get('weight_fix', 0),
            'calculated_weight': calculated_weight
        },
        'stats': {
            'total': len(stats.get('word_stats', {})),  # 已练习词汇数（去重）
            'correct': stats['correct_count'],           # 正确次数
            'total_answered': stats['total_answered'],  # 总回答次数
            'favorites_total': len(stats.get('favorites', {})),  # 收藏词库总数
            'favorites_reviewed': sum(1 for f in stats.get('favorites', {}).values() if f.get('answered', False))  # 已复习收藏词数
        }
    })


@app.route('/api/update_weight_fix', methods=['POST'])
def update_weight_fix():
    """Update the weight_fix for a word"""
    data = request.json
    word_id = data.get('word_id')
    adjustment = data.get('adjustment', 0)  # +1 或 -1
    current_calc_weight = data.get('current_weight', 0)  # 当前计算权重

    if word_id not in stats['word_stats']:
        stats['word_stats'][word_id] = {'correct': 0, 'wrong': 0, 'weight_fix': 0}

    # 确保有 weight_fix 字段
    if 'weight_fix' not in stats['word_stats'][word_id]:
        stats['word_stats'][word_id]['weight_fix'] = 0

    current_weight_fix = stats['word_stats'][word_id].get('weight_fix', 0)

    # 检查：如果 adjustment 为 -1 且当前计算权重 <= 1，则无效
    if adjustment == -1 and current_calc_weight <= 1:
        return jsonify({
            'success': False,
            'weight_fix': current_weight_fix,
            'calculated_weight': current_calc_weight
        })

    # 更新 weight_fix
    stats['word_stats'][word_id]['weight_fix'] = current_weight_fix + adjustment
    save_stats(stats)

    word = next((w for w in vocabulary if w['id'] == word_id), None)
    calculated_weight = get_weighted_word([word], stats, select_word=False) if word else 10
    return jsonify({
        'success': True,
        'weight_fix': stats['word_stats'][word_id]['weight_fix'],
        'calculated_weight': calculated_weight
    })


@app.route('/api/toggle_favorite', methods=['POST'])
def toggle_favorite():
    """Toggle favorite status for a word"""
    data = request.json
    word_id = data.get('word_id')

    # 检查词汇的total_count
    word_stat = stats.get('word_stats', {}).get(word_id, {})
    total_count = word_stat.get('correct', 0) + word_stat.get('wrong', 0)

    # total_count <= 3 的词无法改变收藏状态
    if total_count <= 3:
        return jsonify({
            'success': False,
            'favorited': True,
            'locked': True
        })

    # 确保 favorites 字段存在
    if 'favorites' not in stats:
        stats['favorites'] = {}

    # 切换收藏状态：在favorites中则删除，否则添加
    if word_id in stats['favorites']:
        del stats['favorites'][word_id]
        favorited = False
    else:
        stats['favorites'][word_id] = {'answered': False}
        favorited = True

    save_stats(stats)
    return jsonify({
        'success': True,
        'favorited': favorited,
        'locked': False
    })


@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get current stats"""
    favorites = stats.get('favorites', {})
    total_favorites = len(favorites)
    reviewed_count = sum(1 for f in favorites.values() if f.get('answered', False))

    return jsonify({
        'total_answered': stats['total_answered'],
        'correct_count': stats['correct_count'],
        'accuracy': round(stats['correct_count'] / stats['total_answered'] * 100, 1)
        if stats['total_answered'] > 0 else 0,
        'favorites_total': total_favorites,
        'favorites_reviewed': reviewed_count
    })


@app.route('/api/reset', methods=['POST'])
def reset_stats():
    """Reset all stats"""
    global stats
    stats = {
        'total_answered': 0,
        'correct_count': 0,
        'word_stats': {}
    }
    save_stats(stats)
    return jsonify({'success': True})


if __name__ == '__main__':
    # Run on all interfaces for LAN access
    app.run(host='0.0.0.0', port=5000, debug=True)
