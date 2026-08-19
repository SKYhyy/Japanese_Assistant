// Japanese Vocabulary Review App - JavaScript

let currentQuestion = null;
let selectedOption = null;
let totalAnswered = 0;      // 总回答次数（用于计算正确率）
let uniqueWordCount = 0;    // 已练习的词汇数（用于显示进度）
let correctCount = 0;
let favoritesTotal = 0;     // 收藏词库总数
let favoritesReviewed = 0; // 已复习收藏词数

// DOM Elements
const questionTypeEl = document.getElementById('question-type');
const posDisplayEl = document.getElementById('pos-display');
const questionTextEl = document.getElementById('question-text');
const choiceOptionsEl = document.getElementById('choice-options');
const inputAreaEl = document.getElementById('input-area');
const answerInputEl = document.getElementById('answer-input');
const submitBtnEl = document.getElementById('submit-btn');
const choiceSubmitBtnEl = document.getElementById('choice-submit-btn');
const resultAreaEl = document.getElementById('result-area');
const resultIconEl = document.getElementById('result-icon');
const resultMessageEl = document.getElementById('result-message');
const allFormsEl = document.getElementById('all-forms');
const nextBtnEl = document.getElementById('next-btn');
const progressEl = document.getElementById('progress');
const accuracyEl = document.getElementById('accuracy');
const optionBtns = document.querySelectorAll('.option-btn');
const weightMinusBtn = document.getElementById('weight-minus');
const weightPlusBtn = document.getElementById('weight-plus');
const weightFixEl = document.getElementById('weight-fix');
const calculatedWeightEl = document.getElementById('calculated-weight');
const correctCountEl = document.getElementById('correct-count');
const wrongCountEl = document.getElementById('wrong-count');
const favoriteStarEl = document.getElementById('favorite-star');
const favoritesProgressEl = document.getElementById('favorites-progress');

let currentWordId = null;

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    loadQuestion();
    updateStats();

    // Event listeners
    submitBtnEl.addEventListener('click', submitAnswer);
    choiceSubmitBtnEl.addEventListener('click', submitAnswer);
    nextBtnEl.addEventListener('click', () => {
        hideResult();
        loadQuestion();
    });

    // Option button listeners
    optionBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            selectOption(btn);
        });
    });

    // Weight adjustment buttons
    weightMinusBtn.addEventListener('click', () => adjustWeight(-1));
    weightPlusBtn.addEventListener('click', () => adjustWeight(1));

    // Favorite star click
    favoriteStarEl.addEventListener('click', toggleFavorite);

    // Enter key for input
    answerInputEl.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            submitAnswer();
        }
    });
});

// Load a new question
async function loadQuestion() {
    try {
        const response = await fetch('/api/question');
        currentQuestion = await response.json();
        currentWordId = currentQuestion.word_id;

        // Display question
        if (currentQuestion.type === 'choice') {
            questionTypeEl.textContent = '选择题';
        } else if (currentQuestion.type === 'conjugation') {
            questionTypeEl.textContent = '词形变换';
        } else {
            questionTypeEl.textContent = '输入题';
        }

        // Display part of speech
        if (currentQuestion.pos_display) {
            posDisplayEl.textContent = currentQuestion.pos_display;
        } else {
            posDisplayEl.textContent = '';
        }

        questionTextEl.textContent = currentQuestion.question_display;

        // Show appropriate input type
        if (currentQuestion.type === 'choice') {
            showChoiceQuestion();
        } else {
            // Input and conjugation questions both use text input
            showInputQuestion();
            // Update placeholder for conjugation questions
            if (currentQuestion.type === 'conjugation') {
                answerInputEl.placeholder = '请输入变换后的日文';
            } else {
                answerInputEl.placeholder = '请输入日文';
            }
        }

    } catch (error) {
        console.error('Error loading question:', error);
        questionTextEl.textContent = '加载失败，请刷新页面';
    }
}

// Show choice question
function showChoiceQuestion() {
    choiceOptionsEl.classList.remove('hidden');
    inputAreaEl.classList.add('hidden');

    // Set options
    const options = currentQuestion.options;
    optionBtns.forEach((btn, index) => {
        btn.textContent = options[index] || '';
        btn.classList.remove('selected', 'correct', 'wrong');
        btn.disabled = false;
    });
    selectedOption = null;
}

// Show input question
function showInputQuestion() {
    choiceOptionsEl.classList.add('hidden');
    inputAreaEl.classList.remove('hidden');
    answerInputEl.value = '';
    answerInputEl.focus();
}

// Select option
function selectOption(btn) {
    optionBtns.forEach(b => b.classList.remove('selected'));
    btn.classList.add('selected');
    selectedOption = btn.textContent;
}

// Submit answer
async function submitAnswer() {
    let userAnswer = '';

    if (currentQuestion.type === 'choice') {
        if (selectedOption === null) {
            alert('请选择一个选项');
            return;
        }
        userAnswer = selectedOption;
    } else {
        userAnswer = answerInputEl.value.trim();
        if (!userAnswer) {
            alert('请输入答案');
            return;
        }
    }

    try {
        const response = await fetch('/api/answer', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                question_id: currentQuestion.question_id,
                user_answer: userAnswer,
                word_id: currentQuestion.word_id,
                question: currentQuestion
            })
        });

        const result = await response.json();
        showResult(result);

        // Update stats
        totalAnswered = result.stats.total_answered;  // 总回答次数
        uniqueWordCount = result.stats.total;         // 已练习词汇数
        correctCount = result.stats.correct;          // 正确次数
        favoritesTotal = result.stats.favorites_total || 0;
        favoritesReviewed = result.stats.favorites_reviewed || 0;
        updateStats();

    } catch (error) {
        console.error('Error submitting answer:', error);
        alert('提交失败，请重试');
    }
}

// Show result
function showResult(result) {
    // Hide question area inputs
    choiceOptionsEl.classList.add('hidden');
    inputAreaEl.classList.add('hidden');

    // Show result area
    resultAreaEl.classList.remove('hidden');

    // Set result message
    if (result.correct) {
        resultIconEl.textContent = '✅';
        resultMessageEl.textContent = '正确！';
        resultMessageEl.className = 'result-message correct';
    } else {
        resultIconEl.textContent = '❌';
        resultMessageEl.textContent = '错误！';
        resultMessageEl.className = 'result-message wrong';
    }

    // Show all forms (use all_answers for conjugation, japanese_forms for others)
    let forms;
    if (result.all_answers && result.all_answers.length > 0) {
        forms = result.all_answers;
    } else {
        forms = result.japanese_forms || [];
    }

    if (forms.length > 0) {
        allFormsEl.textContent = `正确答案: ${forms.join(' / ')}`;
        allFormsEl.classList.remove('hidden');
    } else {
        allFormsEl.classList.add('hidden');
    }

    // Highlight correct/incorrect option in choice questions
    if (currentQuestion.type === 'choice') {
        optionBtns.forEach(btn => {
            btn.disabled = true;
            if (btn.textContent === result.correct_answer) {
                btn.classList.add('correct');
            } else if (btn.textContent === selectedOption && !result.correct) {
                btn.classList.add('wrong');
            }
        });
    }

    // 显示权重信息
    if (result.word_stats) {
        correctCountEl.textContent = result.word_stats.correct;
        wrongCountEl.textContent = result.word_stats.wrong;
        weightFixEl.textContent = result.word_stats.weight_fix;
        calculatedWeightEl.textContent = result.word_stats.calculated_weight;
    }

    // 显示收藏状态
    const favorited = result.favorited || false;
    const locked = result.locked || false;
    if (favorited) {
        favoriteStarEl.textContent = '★';
        favoriteStarEl.classList.add('favorited');
    } else {
        favoriteStarEl.textContent = '☆';
        favoriteStarEl.classList.remove('favorited');
    }
    favoriteStarEl.classList.toggle('locked', locked);
}

// Hide result and show question
function hideResult() {
    resultAreaEl.classList.add('hidden');
}

// Update stats display
function updateStats() {
    progressEl.textContent = uniqueWordCount;  // 显示已练习词汇数
    const accuracy = totalAnswered > 0 ? Math.round(correctCount / totalAnswered * 100) : 0;
    accuracyEl.textContent = accuracy + '%';
    favoritesProgressEl.textContent = `${favoritesReviewed}/${favoritesTotal}`;
}

// Adjust weight fix
async function adjustWeight(adjustment) {
    if (!currentQuestion || !currentQuestion.word_id) return;

    // 获取当前计算权重
    const currentWeight = parseFloat(calculatedWeightEl.textContent);

    try {
        const response = await fetch('/api/update_weight_fix', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                word_id: currentQuestion.word_id,
                adjustment: adjustment,
                current_weight: currentWeight
            })
        });

        const result = await response.json();
        if (result.success || result.success === false) {
            weightFixEl.textContent = result.weight_fix;
            calculatedWeightEl.textContent = result.calculated_weight;
        }
        // 如果失败（adjustment 为 -1 且当前为 0），则不做任何操作

    } catch (error) {
        console.error('Error adjusting weight:', error);
    }
}

// Toggle favorite status
async function toggleFavorite() {
    if (!currentWordId) return;

    // Check if locked (total_count <= 3)
    if (favoriteStarEl.classList.contains('locked')) {
        return;
    }

    try {
        const response = await fetch('/api/toggle_favorite', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                word_id: currentWordId
            })
        });
        const result = await response.json();

        if (result.success) {
            if (result.favorited) {
                favoriteStarEl.textContent = '★';
                favoriteStarEl.classList.add('favorited');
            } else {
                favoriteStarEl.textContent = '☆';
                favoriteStarEl.classList.remove('favorited');
            }
        }
    } catch (error) {
        console.error('Error toggling favorite:', error);
    }
}
