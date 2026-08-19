"""
Question Generator Module
生成各类问题的函数
"""

import random
from conjugation import conjugate_verb, conjugate_adjective


# 词性映射
POS_DISPLAY = {
    'verb': '动词',
    'noun': '名词',
    'adjective': '形容词',
    'others': '其他',
    'num_related': '数字相关'
}

# 变形形式映射
VERB_CONJ_FORMS = {
    'ます形': 'masu',
    'て形': 'te',
    'た形': 'ta',
    '未然形': 'nai'
}

ADJ_CONJ_FORMS = {
    '现在否定': 'ku_nai',
    '过去肯定': 'katta'
}

# Weight factor for error-based selection
ERROR_WEIGHT_FACTOR = 2
FREQ_WEIGHT_FACTOR_K = 5
FREQ_WEIGHT_FACTOR_B = 50


def get_weighted_word(word_list, stats, select_word=True):
    """根据权重随机选取单词，或计算权重"""
    if not word_list:
        return None if select_word else None

    weights = []
    for word in word_list:
        word_id = word['id']
        word_stats = stats.get('word_stats', {}).get(word_id)
        if word_stats is None:
            weight = 2000
        else:
            wrong_count = word_stats.get('wrong', 0)
            correct_count = word_stats.get('correct', 0)
            weight_fix = word_stats.get('weight_fix', 0)
            total_count = wrong_count + correct_count
            if total_count == 0:
                weight = 2000
            else:
                freq_factor = max(1, FREQ_WEIGHT_FACTOR_B - total_count * FREQ_WEIGHT_FACTOR_K)
                weight = freq_factor + wrong_count / total_count * ERROR_WEIGHT_FACTOR * wrong_count + weight_fix
        weights.append(round(weight, 2))

    return random.choices(word_list, weights=weights, k=1)[0] if select_word else (weights[0] if weights else 10)


def get_verbs_and_adjectives(word_list):
    """从词库中筛选出动词和な形容词（只有な形容词能出变形题）"""
    return [w for w in word_list if w.get('verb_type') or w.get('adj_type') == 'い']


def generate_wrong_options(option_type, correct_answer, vocab_with_chinese, vocabulary):
    """生成选择题的错误选项"""
    if option_type == 'chinese':
        all_chinese = [w['chinese_meaning'] for w in vocab_with_chinese if w['chinese_meaning'] != correct_answer]
        return random.sample(all_chinese, min(3, len(all_chinese)))
    elif option_type == 'kana':
        all_kana = [w.get('kana', '') for w in vocabulary if w.get('kana', '') != correct_answer and w.get('kana', '')]
        return random.sample(all_kana, min(3, len(all_kana)))
    return []


def get_favorites_unanswered(vocabulary, stats):
    """获取已收藏但未回答的词"""
    favorites = stats.get('favorites', {})
    return [w for w in vocabulary if w['id'] in favorites and not favorites[w['id']].get('answered')]


def get_favorites_all(vocabulary, stats):
    """获取所有已收藏的词"""
    favorites = stats.get('favorites', {})
    return [w for w in vocabulary if w['id'] in favorites]


def get_non_favorites(vocabulary, stats):
    """获取未收藏的词"""
    favorites = stats.get('favorites', {})
    return [w for w in vocabulary if w['id'] not in favorites]


def generate_question(vocabulary, vocab_with_chinese, stats):
    """生成随机题目"""
    # 1. 判断循环
    fav_probability = stats.get('fav_probability', 3)
    fav_cycle = stats.get('fav_cycle', 0)
    use_favorites = fav_cycle < fav_probability

    # 2. 收集词库
    if use_favorites:
        word_pool = get_favorites_unanswered(vocabulary, stats) or get_favorites_all(vocabulary, stats)
    else:
        word_pool = get_non_favorites(vocabulary, stats)

    if not word_pool:
        word_pool = vocabulary

    # 3. 确定题型 (1:1:3)
    question_type = random.choices(['conjugation', 'choice', 'input'], weights=[1, 1, 3], k=1)[0]

    # 4. 抽取单词
    word = None

    if question_type == 'conjugation':
        # 变形题：只能从动词/形容词中抽
        conj_word_pool = get_verbs_and_adjectives(word_pool)
        if not conj_word_pool:
            # 无动词/形容词，降级为选择题或填空题
            question_type = random.choices(['choice', 'input'], weights=[1, 3], k=1)[0]
        else:
            # 收藏词库等权重，非收藏词库按权重
            if use_favorites:
                word = random.choice(conj_word_pool)
            else:
                word = get_weighted_word(conj_word_pool, stats)

    if word is None:
        # 抽取单词（非变形题或降级后的题型）
        if question_type == 'choice':
            # 选择题需要中文含义
            choice_pool = [w for w in word_pool if w.get('chinese_meaning')]
            choice_pool = choice_pool or [w for w in vocab_with_chinese if w.get('chinese_meaning')]
            if use_favorites:
                word = random.choice(choice_pool) if choice_pool else random.choice(vocabulary)
            else:
                word = get_weighted_word(choice_pool, stats) if choice_pool else get_weighted_word(vocabulary, stats)
        else:
            if use_favorites:
                word = random.choice(word_pool) if word_pool else random.choice(vocabulary)
            else:
                word = get_weighted_word(word_pool, stats) if word_pool else get_weighted_word(vocabulary, stats)

    if not word:
        word = random.choice(vocabulary)

    # 5. 生成题目
    question = {
        'question_id': f"q_{random.randint(10000, 99999)}",
        'type': question_type,
        'category': word['category'],
        'pos_display': POS_DISPLAY.get(word['category'], ''),
        'word_id': word['id'],
        'japanese_forms': word['japanese_forms'],
        'first_form': word.get('first_form', word.get('japanese_forms', [''])[0]),
        'kana': word.get('kana', ''),
        'verb_type': word.get('verb_type'),
        'adj_type': word.get('adj_type')
    }

    has_chinese = bool(word.get('chinese_meaning'))

    # 6. 生成变形题（直接生成，不调用外部函数）
    if question_type == 'conjugation':
        if word.get('verb_type'):
            # 动词变形题
            category = 'verb'
            conj_forms = list(VERB_CONJ_FORMS.keys())
            conj_target = random.choice(conj_forms)
            correct_conjugations = conjugate_verb(word, VERB_CONJ_FORMS[conj_target])
        elif word.get('adj_type') in ('い', 'な'):
            # 形容词变形题
            category = 'adjective'
            conj_forms = list(ADJ_CONJ_FORMS.keys())
            conj_target = random.choice(conj_forms)
            correct_conjugations = conjugate_adjective(word, ADJ_CONJ_FORMS[conj_target])
        else:
            # 不是动词也不是形容词，降级为填空题
            question_type = 'input'
            question['type'] = 'input'

        if question_type == 'conjugation':
            question['question_display'] = f"{word.get('chinese_meaning', word.get('first_form', ''))} → {conj_target}"
            question['question_text'] = question['question_display']
            question['correct_answer'] = correct_conjugations[0] if correct_conjugations else ''
            question['all_answers'] = correct_conjugations
            if has_chinese:
                question['chinese_meaning'] = word['chinese_meaning']
            return question

    if question_type == 'choice':
        # 选择题：显示假名，选项为中文
        if has_chinese:
            question['question_text'] = word.get('kana', word['japanese_forms'][0])
            question['question_display'] = word.get('kana', word['japanese_forms'][0])
            question['correct_answer'] = word['chinese_meaning']
            question['all_answers'] = [word['chinese_meaning']]
            question['chinese_meaning'] = word['chinese_meaning']
            wrong_options = generate_wrong_options('chinese', word['chinese_meaning'], vocab_with_chinese, vocabulary)
            question['options'] = [word['chinese_meaning']] + wrong_options
            random.shuffle(question['options'])
        else:
            # 无中文含义降级为填空题
            question['type'] = 'input'
            question['question_text'] = word.get('kana', word['japanese_forms'][0])
            question['question_display'] = word.get('kana', word['japanese_forms'][0])
            question['correct_answer'] = word.get('first_form', word['japanese_forms'][0])
            question['all_answers'] = [word.get('first_form', word['japanese_forms'][0])]
    else:
        # 填空题
        if has_chinese:
            # 有中文：显示中文，答案为日文变形
            question['question_text'] = word['chinese_meaning']
            question['question_display'] = word['chinese_meaning']
            question['correct_answer'] = word.get('first_form', word['japanese_forms'][0])
            question['all_answers'] = word['japanese_forms']
            question['chinese_meaning'] = word['chinese_meaning']
        else:
            # 无中文：显示假名，答案为词形
            question['question_text'] = word.get('kana', word['japanese_forms'][0])
            question['question_display'] = word.get('kana', word['japanese_forms'][0])
            question['correct_answer'] = word.get('first_form', word['japanese_forms'][0])
            question['all_answers'] = [word.get('first_form', word['japanese_forms'][0])]

    return question