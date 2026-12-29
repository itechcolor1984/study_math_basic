(function () {
  'use strict';

  var form = document.getElementById('examForm');
  var timerEl = document.getElementById('examTimer');
  var timerLabel = document.getElementById('timerLabel');
  var autoSubmitField = document.getElementById('autoSubmitField');
  var progressText = document.getElementById('progressText');
  var progressFill = document.getElementById('progressFill');
  var navBubbles = Array.prototype.slice.call(document.querySelectorAll('.nav-bubble'));
  var questionCards = Array.prototype.slice.call(document.querySelectorAll('.question-card'));
  var totalQuestions = navBubbles.length;
  var isSubmitting = false;

  if (!form) return;

  /* ---------------- Dem nguoc thoi gian ---------------- */
  var remaining = parseInt(timerEl.dataset.remaining, 10) || 0;

  var deadline = Date.now() + remaining * 1000;

  function formatTime(sec) {
    var m = Math.floor(sec / 60);
    var s = sec % 60;
    return (m < 10 ? '0' : '') + m + ':' + (s < 10 ? '0' : '') + s;
  }

  function tick() {
    remaining = Math.max(0, Math.round((deadline - Date.now()) / 1000));
    timerLabel.textContent = formatTime(Math.max(0, remaining));
    if (remaining <= 300) {
      timerEl.classList.add('is-warning');
    }
    if (remaining <= 0) {
      clearInterval(intervalId);
      autoSubmitField.value = '1';
      submitForm();
      return;
    }
  }
  var intervalId = setInterval(tick, 1000);

  /* ---------------- Tien do tra loi ---------------- */
  function updateProgress() {
    var answered = document.querySelectorAll('.nav-bubble.is-answered').length;
    progressText.textContent = answered + '/' + totalQuestions + ' câu đã trả lời';
    var pct = totalQuestions ? (answered / totalQuestions) * 100 : 0;
    progressFill.style.width = pct + '%';
    var answeredCountEl = document.getElementById('answeredCount');
    if (answeredCountEl) answeredCountEl.textContent = answered;
    return answered;
  }

  document.querySelectorAll('input[type="radio"]').forEach(function (input) {
    input.addEventListener('change', function () {
      var qid = input.dataset.qid;
      var card = input.closest('.question-card');
      if (card) {
        card.querySelectorAll('.choice').forEach(function (label) {
          label.classList.remove('is-selected');
        });
        input.closest('.choice').classList.add('is-selected');
      }
      var bubble = navBubbles.find(function (b) { return b.dataset.qid === qid; });
      if (bubble) bubble.classList.add('is-answered');
      updateProgress();
    });
  });
  updateProgress();

  /* ---------------- Luu nhap dap an (tai lai trang khong mat) ---------------- */
  var draftKey = 'draft:' + form.getAttribute('action');
  try {
    var draft = JSON.parse(localStorage.getItem(draftKey)) || {};
    Object.keys(draft).forEach(function (name) {
      var input = form.querySelector('input[name="' + name + '"][value="' + draft[name] + '"]');
      if (input) {
        input.checked = true;
        input.dispatchEvent(new Event('change'));
      }
    });
    form.addEventListener('change', function (e) {
      if (e.target.type !== 'radio') return;
      draft[e.target.name] = e.target.value;
      try { localStorage.setItem(draftKey, JSON.stringify(draft)); } catch (err) {}
    });
  } catch (err) {}

  // goi tick sau cung, vi het gio se nop form ngay
  tick();

  /* ---------------- Theo doi cau hoi dang xem (nav highlight) ---------------- */
  if ('IntersectionObserver' in window && questionCards.length) {
    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          var qid = entry.target.id.replace('q-', '');
          navBubbles.forEach(function (b) { b.classList.remove('is-current'); });
          var bubble = navBubbles.find(function (b) { return b.dataset.qid === qid; });
          if (bubble) bubble.classList.add('is-current');
        }
      });
    }, { rootMargin: '-30% 0px -55% 0px', threshold: 0 });
    questionCards.forEach(function (card) { observer.observe(card); });
  }

  /* ---------------- Modal xac nhan nop bai ---------------- */
  var modal = document.getElementById('submitModal');
  var openBtns = [document.getElementById('openSubmitModal'), document.getElementById('openSubmitModalBottom')];
  var cancelBtn = document.getElementById('cancelSubmit');
  var confirmBtn = document.getElementById('confirmSubmit');

  openBtns.forEach(function (btn) {
    if (!btn) return;
    btn.addEventListener('click', function () {
      updateProgress();
      modal.hidden = false;
    });
  });
  if (cancelBtn) {
    cancelBtn.addEventListener('click', function () { modal.hidden = true; });
  }
  if (modal) {
    modal.addEventListener('click', function (e) {
      if (e.target === modal) modal.hidden = true;
    });
  }
  if (confirmBtn) {
    confirmBtn.addEventListener('click', function () {
      autoSubmitField.value = '0';
      submitForm();
    });
  }

  function submitForm() {
    if (isSubmitting) return;
    isSubmitting = true;
    window.removeEventListener('beforeunload', beforeUnloadHandler);
    form.submit();
  }

  /* ---------------- Canh bao khi roi trang giua bai lam ---------------- */
  function beforeUnloadHandler(e) {
    if (isSubmitting) return;
    e.preventDefault();
    e.returnValue = '';
  }
  window.addEventListener('beforeunload', beforeUnloadHandler);
})();
