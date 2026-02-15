// ===================================
// Door 4: Scales (Balance) Game
// ===================================

const TOTAL_QUESTIONS = 10;
const POINTS_PER_CORRECT = 10;
const STREAK_BONUS = 5;

let state = {
  currentQuestion: 0,
  score: 0,
  streak: 0,
  maxStreak: 0,
  correctAnswers: 0,
  questions: [],
  answered: false,
};

// Generate multiplication questions with difficulty scaling
function generateQuestions() {
  const questions = [];

  for (let i = 0; i < TOTAL_QUESTIONS; i++) {
    let a, b;

    if (i < 3) {
      // Easy: small numbers (2-5)
      a = randomInt(2, 5);
      b = randomInt(2, 5);
    } else if (i < 7) {
      // Medium: mixed (2-7)
      a = randomInt(2, 7);
      b = randomInt(2, 7);
    } else {
      // Hard: bigger numbers (3-9)
      a = randomInt(3, 9);
      b = randomInt(3, 9);
    }

    const answer = a * b;

    // Decide what goes on each pan
    // Left pan: the product (number)
    // Right pan: the expression (a × b) or (? × b) where player finds ?
    const questionType = randomInt(0, 2);
    let question;

    if (questionType === 0) {
      // Find the product: a × b = ?
      question = {
        leftDisplay: '?',
        rightDisplay: `${a} × ${b}`,
        hint: `כמה זה ${a} כפול ${b}?`,
        answer: answer,
        a, b,
        type: 'find-product'
      };
    } else if (questionType === 1) {
      // Find missing factor: ? × b = answer
      question = {
        leftDisplay: String(answer),
        rightDisplay: `? × ${b}`,
        hint: `איזה מספר כפול ${b} שווה ${answer}?`,
        answer: a,
        a, b,
        type: 'find-factor'
      };
    } else {
      // Find missing factor (other side): a × ? = answer
      question = {
        leftDisplay: String(answer),
        rightDisplay: `${a} × ?`,
        hint: `${a} כפול כמה שווה ${answer}?`,
        answer: b,
        a, b,
        type: 'find-factor'
      };
    }

    questions.push(question);
  }

  return questions;
}

function randomInt(min, max) {
  return Math.floor(Math.random() * (max - min + 1)) + min;
}

// Generate 4 answer options including the correct one
function generateOptions(correctAnswer) {
  const options = new Set([correctAnswer]);

  while (options.size < 4) {
    let wrong;
    const offset = randomInt(1, 5);
    const direction = Math.random() > 0.5 ? 1 : -1;
    wrong = correctAnswer + (offset * direction);

    // Keep options positive and reasonable
    if (wrong > 0 && wrong <= 100 && wrong !== correctAnswer) {
      options.add(wrong);
    }
  }

  // Shuffle
  return Array.from(options).sort(() => Math.random() - 0.5);
}

// Get difficulty label in Hebrew
function getDifficultyLabel(questionIndex) {
  if (questionIndex < 3) return 'קל';
  if (questionIndex < 7) return 'בינוני';
  return 'קשה';
}

// Display current question
function showQuestion() {
  const q = state.questions[state.currentQuestion];
  state.answered = false;

  // Update displays
  document.getElementById('pan-left-value').textContent = q.leftDisplay;
  document.getElementById('pan-right-value').textContent = q.rightDisplay;
  document.getElementById('question-hint').textContent = q.hint;
  document.getElementById('question-text').textContent = `אזנו את המאזניים!`;
  document.getElementById('feedback-message').textContent = '';
  document.getElementById('feedback-message').className = 'feedback-message';

  // Progress
  document.getElementById('progress-label').textContent =
    `שאלה ${state.currentQuestion + 1} מתוך ${TOTAL_QUESTIONS}`;
  document.getElementById('progress-bar').style.width =
    `${(state.currentQuestion / TOTAL_QUESTIONS) * 100}%`;
  document.getElementById('level-label').textContent =
    `רמה: ${getDifficultyLabel(state.currentQuestion)}`;

  // Scale animation - start tilted
  const beam = document.getElementById('scale-beam');
  beam.className = 'scale-beam tilt-right';

  // Generate answer buttons
  const options = generateOptions(q.answer);
  const optionsContainer = document.getElementById('answer-options');
  optionsContainer.innerHTML = '';

  options.forEach(opt => {
    const btn = document.createElement('button');
    btn.className = 'answer-btn';
    btn.textContent = opt;
    btn.addEventListener('click', () => checkAnswer(opt, btn));
    optionsContainer.appendChild(btn);
  });

  // Update streak display
  updateStreakDisplay();
}

// Check the selected answer
function checkAnswer(selected, buttonElement) {
  if (state.answered) return;
  state.answered = true;

  const q = state.questions[state.currentQuestion];
  const correct = selected === q.answer;
  const beam = document.getElementById('scale-beam');
  const feedbackEl = document.getElementById('feedback-message');

  // Disable all buttons
  document.querySelectorAll('.answer-btn').forEach(btn => btn.disabled = true);

  if (correct) {
    // Correct answer!
    buttonElement.classList.add('correct');
    beam.className = 'scale-beam balanced';

    // Update pan with answer
    if (q.type === 'find-product') {
      document.getElementById('pan-left-value').textContent = q.answer;
    } else {
      document.getElementById('pan-right-value').textContent = `${q.a} × ${q.b}`;
    }

    // Score
    state.streak++;
    if (state.streak > state.maxStreak) state.maxStreak = state.streak;
    const bonus = state.streak >= 3 ? STREAK_BONUS : 0;
    state.score += POINTS_PER_CORRECT + bonus;
    state.correctAnswers++;

    // Feedback
    const messages = ['מעולה! 🌟', 'נכון! 💪', 'יופי! ⭐', 'מצוין! 🎯', 'בול! 🎉'];
    feedbackEl.textContent = messages[randomInt(0, messages.length - 1)] +
      (bonus > 0 ? ` (+${bonus} בונוס רצף!)` : '');
    feedbackEl.className = 'feedback-message correct-msg';

    // Stars burst effect
    createStarsBurst();

  } else {
    // Wrong answer
    buttonElement.classList.add('wrong');
    beam.className = 'scale-beam tilt-left';
    state.streak = 0;

    // Show correct answer
    document.querySelectorAll('.answer-btn').forEach(btn => {
      if (parseInt(btn.textContent) === q.answer) {
        btn.classList.add('correct');
      }
    });

    feedbackEl.textContent = `לא נכון... התשובה היא ${q.answer}`;
    feedbackEl.className = 'feedback-message wrong-msg';
  }

  // Update score display
  document.getElementById('score').textContent = state.score;
  updateStreakDisplay();

  // Next question after delay
  setTimeout(() => {
    state.currentQuestion++;
    if (state.currentQuestion < TOTAL_QUESTIONS) {
      showQuestion();
    } else {
      showCompletion();
    }
  }, correct ? 1500 : 2500);
}

// Star burst animation on correct answer
function createStarsBurst() {
  const container = document.createElement('div');
  container.className = 'stars-burst';
  document.body.appendChild(container);

  const emojis = ['⭐', '🌟', '✨', '💫', '🎉'];
  for (let i = 0; i < 8; i++) {
    const star = document.createElement('span');
    star.className = 'star-particle';
    star.textContent = emojis[randomInt(0, emojis.length - 1)];
    const angle = (i / 8) * Math.PI * 2;
    const distance = randomInt(60, 120);
    star.style.setProperty('--x', `${Math.cos(angle) * distance}px`);
    star.style.setProperty('--y', `${Math.sin(angle) * distance}px`);
    container.appendChild(star);
  }

  setTimeout(() => container.remove(), 1200);
}

// Update streak fire display
function updateStreakDisplay() {
  const indicator = document.getElementById('streak-indicator');
  if (state.streak >= 2) {
    let fires = '';
    for (let i = 0; i < Math.min(state.streak, 5); i++) {
      fires += '🔥';
    }
    indicator.innerHTML = `<span class="streak-fire">${fires}</span> רצף של ${state.streak}!`;
  } else {
    indicator.textContent = '';
  }
}

// Show completion modal
function showCompletion() {
  const modal = document.getElementById('completion-modal');
  const titleEl = document.getElementById('modal-title');
  const textEl = document.getElementById('modal-text');

  const percentage = Math.round((state.correctAnswers / TOTAL_QUESTIONS) * 100);

  // Update progress bar to 100%
  document.getElementById('progress-bar').style.width = '100%';

  if (percentage === 100) {
    titleEl.textContent = 'מושלם! 🏆';
    textEl.textContent = `ענית נכון על כל ${TOTAL_QUESTIONS} השאלות! ניקוד: ${state.score} נקודות. רצף מקסימלי: ${state.maxStreak} 🔥`;
  } else if (percentage >= 70) {
    titleEl.textContent = 'כל הכבוד! 🎉';
    textEl.textContent = `ענית נכון על ${state.correctAnswers} מתוך ${TOTAL_QUESTIONS} שאלות! ניקוד: ${state.score} נקודות.`;
  } else {
    titleEl.textContent = 'נסו שוב! 💪';
    textEl.textContent = `ענית נכון על ${state.correctAnswers} מתוך ${TOTAL_QUESTIONS} שאלות. תרגול עושה מושלם!`;
  }

  modal.style.display = 'flex';

  // Save score to localStorage
  saveProgress();
}

// Save progress
function saveProgress() {
  const prevScore = parseInt(localStorage.getItem('kingdom-total-score') || '0');
  localStorage.setItem('kingdom-total-score', prevScore + state.score);

  const prevBest = parseInt(localStorage.getItem('kingdom-door4-best') || '0');
  if (state.score > prevBest) {
    localStorage.setItem('kingdom-door4-best', state.score);
  }

  // Mark door as completed if scored well
  if (state.correctAnswers >= 7) {
    const completedDoors = JSON.parse(localStorage.getItem('kingdom-completed-doors') || '[]');
    if (!completedDoors.includes(4)) {
      completedDoors.push(4);
      localStorage.setItem('kingdom-completed-doors', JSON.stringify(completedDoors));
      localStorage.setItem('kingdom-doors-completed', completedDoors.length);
    }
  }
}

// Restart game
function restartGame() {
  state = {
    currentQuestion: 0,
    score: 0,
    streak: 0,
    maxStreak: 0,
    correctAnswers: 0,
    questions: generateQuestions(),
    answered: false,
  };

  document.getElementById('score').textContent = '0';
  document.getElementById('completion-modal').style.display = 'none';
  showQuestion();
}

// Initialize
state.questions = generateQuestions();
showQuestion();
