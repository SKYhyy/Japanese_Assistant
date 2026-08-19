"""
Vocabulary Check Module
词库检查工具 - 检查重复和冲突
"""

from collections import defaultdict


def check_same_chinese_meaning(vocabulary):
    """
    检查中文意思相同的单词
    打印格式：中文意思1: first_form_1, first_form_2
    """
    # 按中文意思分组
    meaning_to_words = defaultdict(list)
    for word in vocabulary:
        chinese = word.get('chinese_meaning', '')
        if chinese:
            meaning_to_words[chinese].append(word['first_form'])

    # 找出有重复的
    duplicates = {k: v for k, v in meaning_to_words.items() if len(v) > 1}

    if duplicates:
        print("\n=== 中文意思相同的单词 ===")
        for meaning, words in sorted(duplicates.items()):
            print(f"{meaning}: {', '.join(words)}")
    else:
        print("\n=== 无中文意思重复 ===")

    return duplicates


def check_duplicate_first_form(vocabulary):
    """
    检查 first_form 重复的单词
    打印格式：first_form_1, first_form_2...
    """
    # 统计每个 first_form 出现的次数
    first_form_count = defaultdict(list)
    for word in vocabulary:
        first_form = word.get('first_form', '')
        if first_form:
            first_form_count[first_form].append(word['id'])

    # 找出重复的（id 数量 > 1 表示有重复）
    duplicates = {k: v for k, v in first_form_count.items() if len(v) > 1}

    if duplicates:
        print("\n=== first_form 重复的单词 ===")
        for first_form, ids in sorted(duplicates.items()):
            print(f"{first_form}: {', '.join(ids)}")
    else:
        print("\n=== 无 first_form 重复 ===")

    return duplicates


def run_vocab_checks(vocabulary):
    """运行所有检查并打印结果"""
    print("\n" + "="*50)
    print("词库检查开始")
    print("="*50)

    check_same_chinese_meaning(vocabulary)
    check_duplicate_first_form(vocabulary)

    print("="*50)
    print("词库检查完成")
    print("="*50 + "\n")


if __name__ == '__main__':
    # 测试
    from vocabulary_parser import load_vocabulary
    parser = load_vocabulary('vocabulary.txt')
    run_vocab_checks(parser.vocabulary)
