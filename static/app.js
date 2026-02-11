document.addEventListener('DOMContentLoaded', () => {
  const form = document.getElementById('user-form');
  const chatWindow = document.getElementById('chat-window');
  const chatQuestion = document.getElementById('chat-question');
  const askBtn = document.getElementById('ask-btn');
  const planSection = document.getElementById('plan-section');

  // Create container for goal switch buttons dynamically
  let goalSwitchContainer = document.createElement('div');
  goalSwitchContainer.id = 'goal-switch-container';
  planSection.appendChild(goalSwitchContainer);

  // Loading spinner for Q&A
  let spinner = document.createElement('div');
  spinner.id = 'loading-spinner';
  planSection.appendChild(spinner);

  // Utility function to add a chat message
  function addChatMessage(message, sender = 'bot') {
    const div = document.createElement('div');
    div.classList.add('chat-message', sender);
    div.innerHTML = message;
    chatWindow.appendChild(div);
    chatWindow.scrollTop = chatWindow.scrollHeight;
  }

  // Clear goal switch buttons
  function clearGoalSwitchButtons() {
    goalSwitchContainer.innerHTML = '';
  }

  // Show goal switch buttons except current goal
  function showGoalSwitchButtons(currentGoal, userData) {
    clearGoalSwitchButtons();
    const goals = ['lose', 'maintain', 'gain'];
    const goalLabels = {
      'lose': 'Lose Weight',
      'maintain': 'Maintain Weight',
      'gain': 'Gain Weight'
    };

    // Filter other goals except current
    const otherGoals = goals.filter(g => g !== currentGoal);

    if (otherGoals.length) {
      addChatMessage('<em>Would you like to explore other goals?</em>');
    }

    otherGoals.forEach(goal => {
      const btn = document.createElement('button');
      btn.className = 'goal-switch-btn';
      btn.textContent = `Show ${goalLabels[goal]} Plan`;
      btn.addEventListener('click', () => {
        getPlan({ ...userData, goal });
      });
      goalSwitchContainer.appendChild(btn);
    });
  }

  // Show spinner
  function showSpinner() {
    spinner.style.display = 'block';
  }

  // Hide spinner
  function hideSpinner() {
    spinner.style.display = 'none';
  }

  // Get plan from backend
  async function getPlan(userData) {
    showSpinner();
    clearGoalSwitchButtons();

    try {
      const response = await fetch('/get_plan', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(userData)
      });

      const data = await response.json();
      hideSpinner();

      if (response.ok) {
        // Clear chat window for plan
        chatWindow.innerHTML = '';

        addChatMessage(`Hello ${userData.name}, here is your plan for <strong>${userData.goal} weight</strong>:<br><br>${data.plan}<br><br>
        <strong>Your BMI:</strong> ${data.bmi}<br>
        <strong>Calories to Maintain:</strong> ${data.calories_maintain}<br>
        <strong>Calories to Lose Weight:</strong> ${data.calories_lose}<br>
        <strong>Calories to Gain Weight:</strong> ${data.calories_gain}`);

        showGoalSwitchButtons(userData.goal, userData);
      } else {
        addChatMessage('Error: ' + (data.error || 'Failed to get nutrition plan.'));
      }
    } catch (err) {
      hideSpinner();
      addChatMessage('Error: Could not connect to the server.');
    }
  }

  // Handle form submission
  form.addEventListener('submit', e => {
    e.preventDefault();

    const userData = {
      name: form.name.value.trim(),
      age: form.age.value,
      height: form.height.value,
      weight: form.weight.value,
      activity: form.activity.value,
      goal: form.goal.value
    };

    if (!userData.name || !userData.age || !userData.height || !userData.weight || !userData.activity || !userData.goal) {
      alert('Please fill in all the fields.');
      return;
    }

    getPlan(userData);
  });

  // Handle Q&A
  askBtn.addEventListener('click', () => {
    const question = chatQuestion.value.trim();
    if (!question) return;
    addChatMessage(question, 'user');
    chatQuestion.value = '';

    showSpinner();

    fetch('/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message: question })
    })
      .then(res => res.json())
      .then(data => {
        hideSpinner();
        addChatMessage(data.reply);
      })
      .catch(() => {
        hideSpinner();
        addChatMessage("Sorry, I couldn't get a response. Try again.");
      });
  });

  // Optional: submit on enter for question input
  chatQuestion.addEventListener('keypress', e => {
    if (e.key === 'Enter') {
      askBtn.click();
      e.preventDefault();
    }
  });
});
