"""
Conjugation Module
日语动词和形容词变形函数
"""

import random


# Define conjugation forms with CHINESE terms
# Key = Chinese display, Value = internal code
CONJUGATION_FORMS = {
    'verb': {
        'ます形': 'masu',   # ます
        'て形': 'te',      # て
        'た形': 'ta',      # た
        '未然形': 'nai'    # ない
    },
    'adjective': {
        '现在否定': 'ku_nai',  # くない
        '过去肯定': 'katta'    # かった
    }
}


def conjugate_verb(verb_dict, conj_type):
    """
    Conjugate a verb to the specified form
    Returns list of possible conjugations for ALL forms in japanese_forms
    """
    # Get the verb type from vocabulary (extracted from [] tag)
    verb_type = verb_dict.get('verb_type', '')

    # Get ALL forms from japanese_forms
    forms = verb_dict.get('japanese_forms', [])

    if not forms:
        return []

    # 对每个形式进行变形，合并结果（去重）
    all_conjugations = []
    for form in forms:
        conjugations = _conjugate_by_type(form, verb_type, conj_type)
        all_conjugations.extend(conjugations)

    # 去重并保持顺序
    return list(dict.fromkeys(all_conjugations))


def _conjugate_by_type(form, verb_type, conj_type):
    """根据动词类型调用对应变形函数"""
    if verb_type == 'サ变':
        return conjugate_suru(form, conj_type)
    elif verb_type == 'カ变':
        return conjugate_kuru(form, conj_type)
    elif verb_type == '一段':
        return conjugate_ichidan(form, conj_type)
    elif verb_type == '五段':
        return conjugate_godan(form, conj_type)
    else:
        # Fallback: try to detect
        if form == 'する' or 'する' in form:
            return conjugate_suru(form, conj_type)
        elif form == '来る' or form == 'くる':
            return conjugate_kuru(form, conj_type)
        else:
            return conjugate_godan(form, conj_type)


def conjugate_suru(dict_form, conj_type):
    """Conjugate サ变 verbs (する, する verbs)"""
    stem = dict_form[:-2]  # Remove する

    if conj_type == 'masu':
        return [stem + 'します']
    elif conj_type == 'te':
        return [stem + 'して']
    elif conj_type == 'ta':
        return [stem + 'した']
    elif conj_type == 'nai':
        return [stem + 'しない']
    return [dict_form]


def conjugate_kuru(dict_form, conj_type):
    """Conjugate カ变 verbs (来る/くる)"""
    if conj_type == 'masu':
        return ['来ます', 'きます']
    elif conj_type == 'te':
        return ['来て', 'きて']
    elif conj_type == 'ta':
        return ['来た', 'きた']
    elif conj_type == 'nai':
        return ['来ない', 'こない']
    return [dict_form, 'くる']


def conjugate_ichidan(dict_form, conjugate_type):
    """
    Conjugate 一段 verbs
    一段: remove る and add conjugation suffix
    """
    if not dict_form.endswith('る'):
        return [dict_form]

    stem = dict_form[:-1]  # Remove る

    if conjugate_type == 'masu':
        return [stem + 'ます']
    elif conjugate_type == 'te':
        return [stem + 'て']
    elif conjugate_type == 'ta':
        return [stem + 'た']
    elif conjugate_type == 'nai':
        return [stem + 'ない']
    return [dict_form]


def conjugate_godan(dict_form, conjugate_type):
    """
    Conjugate 五段 verbs
    """
    # て形 词尾映射
    TE_FORM = {
        'く': 'いて',    # 書く → 書いて
        'ぐ': 'いで',    # 泳ぐ → 泳いで
        'ぬ': 'んで',    # 死ぬ → 死んで
        'ぶ': 'んで',    # 飛ぶ → 飛んで
        'む': 'んで',    # 読む → 読んで
        'う': 'って',    # 買う → 買って
        'つ': 'って',    # 立つ → 立って
        'る': 'って',    # 取る → 取って
        'す': 'して',    # 話す → 話して
    }

    # た形 词尾映射
    TA_FORM = {
        'く': 'いた',    # 書く → 書いた
        'ぐ': 'いだ',    # 泳ぐ → 泳いだ
        'ぬ': 'んだ',    # 死ぬ → 死んだ
        'ぶ': 'んだ',    # 飛ぶ → 飛んだ
        'む': 'んだ',    # 読む → 読んだ
        'う': 'った',    # 買う → 買った
        'つ': 'った',    # 立つ → 立った
        'る': 'った',    # 取る → 取った
        'す': 'した',    # 話す → 話した
    }

    # 未然形(ない) う段 → あ段 映射
    U_TO_A = {
        'く': 'か',     # 書く → 書かない
        'ぐ': 'が',     # 泳ぐ → 泳がない
        'ぬ': 'な',     # 死ぬ → 死なない
        'ぶ': 'ば',     # 飛ぶ → 飛ばない
        'む': 'ま',     # 読む → 読まない
        'う': 'わ',     # 買う → 買わない
        'つ': 'た',     # 立つ → 立たない
        'る': 'ら',     # 取る → 取らない
        'す': 'さ',     # 話す → 話さない
    }

    last_char = dict_form[-1]

    if conjugate_type == 'masu':
        # ます形：う段 → い段 + ます
        U_TO_I = {
            'う': 'い', 'く': 'き', 'ぐ': 'ぎ', 'す': 'し',
            'つ': 'ち', 'ぬ': 'に', 'ぶ': 'び', 'む': 'み', 'る': 'り',
        }
        if last_char in U_TO_I:
            stem = dict_form[:-1] + U_TO_I[last_char]
            return [stem + 'ます']
        return [dict_form]

    elif conjugate_type == 'te':
        # 特殊：行く → 行って
        if dict_form == '行く':
            return ['行って', 'いって']
        elif last_char in TE_FORM:
            stem = dict_form[:-1]
            return [stem + TE_FORM[last_char]]
        return [dict_form]

    elif conjugate_type == 'ta':
        # 特殊：行く → 行った
        if dict_form == '行く':
            return ['行った', 'いった']
        elif last_char in TA_FORM:
            stem = dict_form[:-1]
            return [stem + TA_FORM[last_char]]
        return [dict_form]

    elif conjugate_type == 'nai':
        # 特殊：ある → ない
        if dict_form == 'ある':
            return ['ない']
        # 特殊：う → わない
        elif last_char == 'う':
            return [dict_form[:-1] + 'わない']
        elif last_char in U_TO_A:
            stem = dict_form[:-1] + U_TO_A[last_char]
            return [stem + 'ない']
        return [dict_form]

    return [dict_form]


def conjugate_adjective(adj_dict, conj_type):
    """
    Conjugate i-adjective (い adjective)
    Returns list of possible conjugations for ALL forms in japanese_forms
    """
    forms = adj_dict.get('japanese_forms', [])

    if not forms:
        return []

    # 对每个形式进行变形，合并结果（去重）
    all_conjugations = []
    for form in forms:
        # Check if it's an i-adjective (ends with -い)
        if not form.endswith('い'):
            # Not an i-adjective, return as is
            all_conjugations.append(form)
            continue

        stem = form[:-1]  # Remove 'い'

        if conj_type == 'ku_nai':
            all_conjugations.append(stem + 'くない')
        elif conj_type == 'katta':
            all_conjugations.append(stem + 'かった')
        else:
            all_conjugations.append(form)

    # 去重并保持顺序
    return list(dict.fromkeys(all_conjugations))


def generate_conjugation_question(vocab_with_chinese, get_weighted_word, POS_DISPLAY, stats):
    """
    Generate a conjugation question using Chinese terms
    """
    # Get verbs and adjectives with Chinese meanings - strict filtering
    # Only include words that have verb_type (for verbs) or adj_type (for adjectives)
    verbs = [w for w in vocab_with_chinese if w.get('category') == 'verb' and w.get('verb_type')]
    adjectives = [w for w in vocab_with_chinese if w.get('category') == 'adjective' and w.get('adj_type') in ('い', 'な')]

    if not verbs and not adjectives:
        return None

    # 70% verbs, 30% adjectives
    if verbs and (not adjectives or random.random() < 0.7):
        word = get_weighted_word(verbs, stats)
        category = 'verb'
        conj_forms = list(CONJUGATION_FORMS['verb'].keys())
    elif adjectives:
        word = get_weighted_word(adjectives, stats)
        category = 'adjective'
        conj_forms = list(CONJUGATION_FORMS['adjective'].keys())
    else:
        return None

    # Pick a random conjugation form (Chinese term)
    conj_target = random.choice(conj_forms)

    # Generate the conjugated form
    if category == 'verb':
        correct_conjugations = conjugate_verb(word, CONJUGATION_FORMS['verb'][conj_target])
    else:
        correct_conjugations = conjugate_adjective(word, CONJUGATION_FORMS['adjective'][conj_target])

    # Build the question - use Chinese term in display
    question = {
        'question_id': f"q_{random.randint(10000, 99999)}",
        'type': 'conjugation',
        'category': category,
        'pos_display': POS_DISPLAY.get(category, ''),
        'word_id': word['id'],
        'chinese_meaning': word.get('chinese_meaning', ''),
        'first_form': word.get('first_form', ''),
        'verb_type': word.get('verb_type'),
        'adj_type': word.get('adj_type'),
        'conj_request': conj_target,  # Chinese term
        'question_display': f"{word.get('chinese_meaning', '')} → {conj_target}",
        'question_text': f"{word.get('chinese_meaning', '')} → {conj_target}",
        'correct_answer': correct_conjugations[0] if correct_conjugations else '',
        'all_answers': correct_conjugations
    }

    return question
