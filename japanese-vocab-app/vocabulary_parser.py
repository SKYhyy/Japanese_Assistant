"""
Vocabulary Parser Module
解析 vocabulary.txt 文件并提取词汇数据

词库格式：
日语形式1/形式2/形式3 [分类] 中文含义

- 空格后面：全部是中文含义
- [] 内的内容：动词或形容词分类（サ变、カ变、一段、五段、い、な）
- / 分割的所有部分：都是日语合法形式（japanese_forms）
- first_form：第一个日语形式
- kana：最后一个日语形式
"""

import re
from pathlib import Path


class VocabularyParser:
    def __init__(self, filepath):
        self.filepath = filepath
        self.vocabulary = []
        self.categories = {
            'verb': [],
            'noun': [],
            'adjective': [],
            'others': [],
            'num_related': []
        }

    def parse(self):
        """解析词汇文件"""
        with open(self.filepath, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        current_category = None

        for line in lines:
            line = line.strip()

            # 跳过第一行（标题"日本語"）
            if line == '日本語':
                continue

            if not line:
                continue

            # 检测类别标题
            if line == 'verb':
                current_category = 'verb'
                continue
            elif line == 'noun':
                current_category = 'noun'
                continue
            elif line == 'adjective':
                current_category = 'adjective'
                continue
            elif line == 'others':
                current_category = 'others'
                continue
            elif line == 'num related':
                current_category = 'num_related'
                continue

            if not current_category:
                continue

            # 根据类别分发到不同解析函数
            if current_category == 'verb':
                word = self._parse_verb(line)
            elif current_category == 'adjective':
                word = self._parse_adjective(line)
            else:
                word = self._parse_others(line, current_category)

            if word:
                self.vocabulary.append(word)
                self.categories[current_category].append(word)

        return self.vocabulary

    def _extract_parts(self, line):
        """
        提取行中的各个部分
        返回: (japanese_part, bracket_type, chinese_meaning)
        """
        # 提取 [] 中的分类
        bracket_match = re.match(r'^(.+?)\[(.+?)\]\s*(.+)$', line)

        if bracket_match:
            japanese_part = bracket_match.group(1).strip()
            bracket_type = bracket_match.group(2).strip()
            chinese_meaning = bracket_match.group(3).strip()
            return japanese_part, bracket_type, chinese_meaning
        else:
            # 无分类标记：整个行是日语形式，空格后是中文含义
            # 找最后一个空格位置来分离
            parts = line.rsplit(' ', 1)
            if len(parts) == 2:
                return parts[0], None, parts[1]
            else:
                return line, None, ''

    def _build_word(self, forms, category, bracket_type=None, chinese_meaning=''):
        """构建词汇数据字典"""
        first_form = forms[0] if forms else ''
        kana = forms[-1] if forms else ''
        # 新id: first_form-kana (如果相同则用first_form)
        if first_form == kana:
            new_id = first_form
        else:
            new_id = f"{first_form}-{kana}"
        word = {
            'id': new_id,
            'category': category,
            'japanese_forms': forms,
            'first_form': first_form,
            'kana': kana,
            'chinese_meaning': chinese_meaning,
            'verb_type': None,
            'adj_type': None
        }

        # 设置分类
        if bracket_type:
            if category == 'verb':
                word['verb_type'] = bracket_type
            elif category == 'adjective':
                word['adj_type'] = bracket_type

        return word

    def _parse_verb(self, line):
        """
        解析动词行
        格式: する/します[サ变] 做
            行く/いく[五段] 去
        """
        japanese_part, verb_type, chinese_meaning = self._extract_parts(line)

        # / 分割提取所有日语形式
        forms = [f.strip() for f in japanese_part.split('/') if f.strip()]

        if not forms:
            return None

        word = self._build_word(forms, 'verb', verb_type, chinese_meaning)
        return word

    def _parse_adjective(self, line):
        """
        解析形容词行
        格式: 涼しい[い] すずしい 凉爽
            好き[な] ずき 喜欢
        """
        japanese_part, adj_type, chinese_meaning = self._extract_parts(line)

        # / 分割提取所有日语形式
        forms = [f.strip() for f in japanese_part.split('/') if f.strip()]

        if not forms:
            return None

        word = self._build_word(forms, 'adjective', adj_type, chinese_meaning)
        return word

    def _parse_others(self, line, category):
        """
        解析其他词汇（noun, others, num_related）
        格式: 御手洗/御手洗い/お手洗い/おてあらい 洗手间
            デート 约会
        """
        japanese_part, _, chinese_meaning = self._extract_parts(line)

        # / 分割提取所有日语形式
        forms = [f.strip() for f in japanese_part.split('/') if f.strip()]

        if not forms:
            return None

        word = self._build_word(forms, category, None, chinese_meaning)
        return word

    def get_vocab_with_chinese(self):
        """获取有中文含义的词汇"""
        return [w for w in self.vocabulary if w.get('chinese_meaning')]

    def get_vocab_without_chinese(self):
        """获取无中文含义的词汇"""
        return [w for w in self.vocabulary if not w.get('chinese_meaning')]

    def get_verbs_by_type(self, verb_type):
        """按动词类型获取动词"""
        return [w for w in self.vocabulary
                if w.get('category') == 'verb' and w.get('verb_type') == verb_type]

    def get_adjectives_by_type(self, adj_type):
        """按形容词类型获取形容词"""
        return [w for w in self.vocabulary
                if w.get('category') == 'adjective' and w.get('adj_type') == adj_type]

    def to_json(self):
        """转换为JSON格式"""
        import json
        return json.dumps({
            'vocabulary': self.vocabulary,
            'categories': self.categories,
            'total_count': len(self.vocabulary),
            'with_chinese': len(self.get_vocab_with_chinese()),
            'without_chinese': len(self.get_vocab_without_chinese())
        }, ensure_ascii=False, indent=2)


def load_vocabulary(filepath):
    """加载并解析词汇文件"""
    parser = VocabularyParser(filepath)
    parser.parse()
    return parser


if __name__ == '__main__':
    # 测试
    parser = load_vocabulary('vocabulary.txt')
    print(f"Total words: {len(parser.vocabulary)}")
    print(f"Verb count: {len(parser.categories['verb'])}")
    print(f"Noun count: {len(parser.categories['noun'])}")
    print(f"Adjective count: {len(parser.categories['adjective'])}")

    # 输出JSON
    print(parser.to_json())
