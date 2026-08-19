#include <iostream>
#include <string>
#include <cstdlib>
#include <ctime>
#include <vector>
#include <algorithm>

using namespace std;

enum Mode {
    ROMAJI2HIRAGANA = 1,
    ROMAJI2KATAKANA = 2,
    HIRAGANA2ROMAJI = 3,
    HIRAGANA2KATAKANA = 4,
    KATAKANA2ROMAJI = 5,
    KATAKANA2HIRAGANA = 6,
};

class J_char {
    public:
        J_char() :
            romaji("NULL"), hiragana("NULL"), katakana("NULL"), wrong_times(3) {}
        J_char(string _romaji, string _hiragana, string _katakana) :
            romaji(_romaji), hiragana(_hiragana), katakana(_katakana), wrong_times(3) {}
        ~J_char() {}
        void practice(Mode mode) {
            string guess, answer;
            if (mode < 3) cout << romaji << endl;
            else if (mode < 5) cout << hiragana << endl;
            else cout << katakana << endl;
            if (mode == HIRAGANA2ROMAJI || mode == KATAKANA2ROMAJI) {
                answer = romaji;
                cout << "Romaji: ";
            }
            else if (mode == ROMAJI2HIRAGANA || mode == KATAKANA2HIRAGANA) {
                answer = hiragana;
                cout << "Hiragana: ";
            }
            else {
                answer = katakana;
                cout << "Katakana: ";
            }
            cin >> guess;
            if (guess != answer) {
                wrong_times ++;
                cout << "Wrong! Answer is " << answer << endl;
            }
        }
    int get_wrong_times() {
        return wrong_times;
    }
    private:
        string romaji, hiragana, katakana;
        int wrong_times;
};

Mode rand_mode(void) {
    int pre_mode = rand() % 20;
    // if (pre_mode == 0) return HIRAGANA2KATAKANA;
    // else if (pre_mode == 1) return KATAKANA2HIRAGANA;
    // else if (pre_mode < 5) return ROMAJI2HIRAGANA;
    // else if (pre_mode < 8) return ROMAJI2KATAKANA;
    // else if (pre_mode < 14) return HIRAGANA2ROMAJI;
    // else return KATAKANA2ROMAJI;
    if (pre_mode < 10) return HIRAGANA2ROMAJI;
    else return KATAKANA2ROMAJI;
}

int rand_char(vector<J_char>& j_char) {
    int sum = 0, idx = 0;
    for (J_char& j : j_char) {
        sum += j.get_wrong_times();
    }
    int rand_num = rand() % sum;
    sum = 0;
    for (J_char& j : j_char) {
        sum += j.get_wrong_times();
        if (sum > rand_num) break;
        idx ++;
    }
    return idx;
}

int main(void) {
    srand((unsigned int)time(NULL));
    vector<J_char> j_char = { \
    {"a", "あ", "ア"}, {"i", "い", "イ"}, {"u", "う", "ウ"}, {"e", "え", "エ"}, {"o", "お", "オ"}, \
    {"ka", "か", "カ"}, {"ki", "き", "キ"}, {"ku", "く", "ク"}, {"ke", "け", "ケ"}, {"ko", "こ", "コ"}, \
    {"sa", "さ", "サ"}, {"shi", "し", "シ"}, {"su", "す", "ス"}, {"se", "せ", "セ"}, {"so", "そ", "ソ"}, \
    {"ta", "た", "タ"}, {"chi", "ち", "チ"}, {"tsu", "つ", "ツ"}, {"te", "て", "テ"}, {"to", "と", "ト"}, \
    {"na", "な", "ナ"}, {"ni", "に", "ニ"}, {"nu", "ぬ", "ヌ"}, {"ne", "ね", "ネ"}, {"no", "の", "ノ"}, \
    {"ha", "は", "ハ"}, {"hi", "ひ", "ヒ"}, {"fu", "ふ", "フ"}, {"he", "へ", "ヘ"}, {"ho", "ほ", "ホ"}, \
    {"ma", "ま", "マ"}, {"mi", "み", "ミ"}, {"mu", "む", "ム"}, {"me", "め", "メ"}, {"mo", "も", "モ"}, \
    {"ya", "や", "ヤ"}, {"yu", "ゆ", "ユ"}, {"yo", "よ", "ヨ"}, \
    {"ra", "ら", "ラ"}, {"ri", "り", "リ"}, {"ru", "る", "ル"}, {"re", "れ", "レ"}, {"ro", "ろ", "ロ"}, \
    {"wa", "わ", "ワ"}, {"wo", "を", "ヲ"}, \
    {"n", "ん", "ン"},
    {"ga", "が", "ガ"}, {"gi", "ぎ", "ギ"}, {"gu", "ぐ", "グ"}, {"ge", "げ", "ゲ"}, {"go", "ご", "ゴ"}, \
    {"za", "ざ", "ザ"}, {"ji", "じ", "ジ"}, {"zu", "ず", "ズ"}, {"ze", "ぜ", "ゼ"}, {"zo", "ぞ", "ゾ"}, \
    {"da", "だ", "ダ"}, {"ji", "ぢ", "ヂ"}, {"zu", "づ", "ヅ"}, {"de", "で", "デ"}, {"do", "ど", "ド"}, \
    {"ba", "ば", "バ"}, {"bi", "び", "ビ"}, {"bu", "ぶ", "ブ"}, {"be", "べ", "ベ"}, {"bo", "ぼ", "ボ"}, \
    {"pa", "ぱ", "パ"}, {"pi", "ぴ", "ピ"}, {"pu", "ぷ", "プ"}, {"pe", "ぺ", "ペ"}, {"po", "ぽ", "ポ"}, 

    };
    while (1) {
        j_char[rand_char(j_char)].practice(rand_mode());
    }
}