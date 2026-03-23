const STORAGE_KEY = "partydeckDemoStateV3";
const DISCLAIMER_KEY = "partydeckDisclaimerAccepted";

const params = new URLSearchParams(window.location.search);
const previewMode = params.get("preview") === "1";

const state = {
  locale: params.get("lang") === "en" ? "en" : "fi",
  texts: null,
  config: null,
  screen: "home",
  setup: {
    players: [],
    categories: [],
    optionalSip: true,
  },
  session: null,
  disclaimerAccepted: previewMode || localStorage.getItem(DISCLAIMER_KEY) === "1",
  dragging: {
    active: false,
    startX: 0,
    currentX: 0,
    moved: false,
    frame: 0,
  },
};

let lastRenderedCardKey = "";
const PLAYER_ACCENTS = ["#ffb86b", "#ff8fd1", "#91ddff", "#b6f07c", "#d4b0ff", "#ffe17b"];
const CATEGORY_EMOJIS = {
  warmup: "🫣",
  spotlight: "🔥",
  chaos: "🍸",
  vote: "🗳️",
  group: "💋",
  choice: "😈",
  speed: "⏱️",
  duo: "👯",
  elite: "🌶️",
  story: "🎭",
};

const ui = {
  topbarCopy: document.querySelector(".topbar-copy"),
  title: document.getElementById("title"),
  subtitle: document.getElementById("subtitle"),
  heroTitle: document.getElementById("heroTitle"),
  heroBody: document.getElementById("heroBody"),
  tagline: document.getElementById("tagline"),
  heroStats: document.getElementById("heroStats"),
  premiumBadge: document.getElementById("premiumBadge"),
  adsBadge: document.getElementById("adsBadge"),
  startButton: document.getElementById("startButton"),
  resumeButton: document.getElementById("resumeButton"),
  langToggle: document.getElementById("langToggle"),
  sessionPill: document.getElementById("sessionPill"),
  homeScreen: document.getElementById("homeScreen"),
  setupScreen: document.getElementById("setupScreen"),
  categoryScreen: document.getElementById("categoryScreen"),
  playScreen: document.getElementById("playScreen"),
  summaryScreen: document.getElementById("summaryScreen"),
  setupTitle: document.getElementById("setupTitle"),
  setupBody: document.getElementById("setupBody"),
  backToHomeButton: document.getElementById("backToHomeButton"),
  backToSetupButton: document.getElementById("backToSetupButton"),
  playersTitle: document.getElementById("playersTitle"),
  playersHint: document.getElementById("playersHint"),
  playersCount: document.getElementById("playersCount"),
  addPlayerButton: document.getElementById("addPlayerButton"),
  playersList: document.getElementById("playersList"),
  categoriesTitle: document.getElementById("categoriesTitle"),
  categoriesCount: document.getElementById("categoriesCount"),
  optionalSipHint: document.getElementById("optionalSipHint"),
  optionalSipLabel: document.getElementById("optionalSipLabel"),
  optionalSipToggle: document.getElementById("optionalSipToggle"),
  categoriesGrid: document.getElementById("categoriesGrid"),
  createSessionButton: document.getElementById("createSessionButton"),
  card: document.getElementById("card"),
  cardBadge: document.getElementById("cardBadge"),
  cardCategory: document.getElementById("cardCategory"),
  cardPrompt: document.getElementById("cardPrompt"),
  cardFocusModal: document.getElementById("cardFocusModal"),
  cardFocusCategory: document.getElementById("cardFocusCategory"),
  cardFocusPrompt: document.getElementById("cardFocusPrompt"),
  closeCardFocusButton: document.getElementById("closeCardFocusButton"),
  cardFocusSkipButton: document.getElementById("cardFocusSkipButton"),
  cardFocusPlayButton: document.getElementById("cardFocusPlayButton"),
  swipeHint: document.getElementById("swipeHint"),
  skipButton: document.getElementById("skipButton"),
  undoButton: document.getElementById("undoButton"),
  playButton: document.getElementById("playButton"),
  summaryTitle: document.getElementById("summaryTitle"),
  summaryBody: document.getElementById("summaryBody"),
  summaryCardsLabel: document.getElementById("summaryCardsLabel"),
  summaryCardsValue: document.getElementById("summaryCardsValue"),
  summaryPlayersLabel: document.getElementById("summaryPlayersLabel"),
  summaryPlayersValue: document.getElementById("summaryPlayersValue"),
  summaryCategoriesLabel: document.getElementById("summaryCategoriesLabel"),
  summaryCategoriesValue: document.getElementById("summaryCategoriesValue"),
  playAgainButton: document.getElementById("playAgainButton"),
  editSetupButton: document.getElementById("editSetupButton"),
  disclaimerModal: document.getElementById("disclaimerModal"),
  disclaimerTitle: document.getElementById("disclaimerTitle"),
  disclaimerBody: document.getElementById("disclaimerBody"),
  dismissDisclaimer: document.getElementById("dismissDisclaimer"),
};

function defaultPlayers() {
  return state.config?.default_players?.slice() || ["Kasperi", "Aada", "Leo"];
}

function defaultCategories() {
  return state.config?.default_categories?.slice() || ["warmup", "spotlight", "chaos", "vote", "choice"];
}

function categoriesMap() {
  const entries = (state.config?.categories || []).map((category) => [category.id, category]);
  return Object.fromEntries(entries);
}

function persistState() {
  const payload = {
    locale: state.locale,
    screen: state.screen,
    setup: state.setup,
    session: state.session,
  };
  localStorage.setItem(STORAGE_KEY, JSON.stringify(payload));
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function escapeRegExp(value) {
  return String(value).replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

function playerAccentEntries() {
  return (state.session?.players || []).map((name, index) => [name, PLAYER_ACCENTS[index % PLAYER_ACCENTS.length]]);
}

function renderPromptMarkup(prompt) {
  let html = escapeHtml(prompt);
  const entries = playerAccentEntries().sort((left, right) => right[0].length - left[0].length);

  for (const [name, color] of entries) {
    const escapedName = escapeHtml(name);
    html = html.replaceAll(
      new RegExp(escapeRegExp(escapedName), "g"),
      `<span class="player-accent" style="--player-accent:${color}">${escapedName}</span>`,
    );
  }

  return html;
}

function closeCardFocus() {
  ui.cardFocusModal.classList.add("hidden");
  ui.cardFocusModal.setAttribute("aria-hidden", "true");
}

function openCardFocus() {
  if (state.screen !== "play" || !currentCard()) return;
  ui.cardFocusModal.classList.remove("hidden");
  ui.cardFocusModal.setAttribute("aria-hidden", "false");
}

function restoreState() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return;
    const saved = JSON.parse(raw);
    if (saved.locale === "fi" || saved.locale === "en") {
      state.locale = saved.locale;
    }
    if (saved.setup) {
      state.setup = {
        players: Array.isArray(saved.setup.players) ? saved.setup.players : [],
        categories: Array.isArray(saved.setup.categories) ? saved.setup.categories : [],
        optionalSip: saved.setup.optionalSip !== false,
      };
    }
    if (saved.session && Array.isArray(saved.session.deck) && Array.isArray(saved.session.players)) {
      state.session = saved.session;
    }
    if (typeof saved.screen === "string") {
      state.screen = saved.screen;
    }
  } catch (error) {
    console.error(error);
  }
}

async function fetchJson(path, options) {
  const response = await fetch(path, {
    cache: "no-store",
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!response.ok) {
    throw new Error(`Request failed: ${response.status}`);
  }
  return response.json();
}

async function loadBootstrap() {
  const data = await fetchJson(`/api/bootstrap?lang=${state.locale}`);
  state.texts = data.texts;
  state.config = data.config;

  if (!state.setup.players.length) {
    state.setup.players = defaultPlayers();
  }
  if (!state.setup.categories.length) {
    state.setup.categories = defaultCategories();
  }
}

function updateManifestLinks() {
  document.querySelector('link[rel="manifest"]')?.setAttribute("href", `/manifest.webmanifest?lang=${state.locale}`);
}

function showScreen(screen) {
  closeCardFocus();
  state.screen = screen;
  [ui.homeScreen, ui.setupScreen, ui.categoryScreen, ui.playScreen, ui.summaryScreen].forEach((element) => {
    element.classList.add("hidden");
    element.classList.remove("screen-active");
  });

  const target = {
    home: ui.homeScreen,
    setup: ui.setupScreen,
    categories: ui.categoryScreen,
    play: ui.playScreen,
    summary: ui.summaryScreen,
  }[screen];

  target.classList.remove("hidden");
  target.classList.add("screen-active");
  persistState();
}

function renderHeader() {
  document.documentElement.lang = state.locale;
  ui.title.textContent = state.texts.title;
  ui.langToggle.textContent = state.locale === "fi" ? "EN" : "FI";
  ui.sessionPill.classList.add("ghost-chip-hidden");
  ui.topbarCopy.classList.toggle("is-tappable", state.screen !== "home");
}

function renderHome() {
  ui.subtitle.textContent = state.texts.subtitle;
  ui.heroTitle.textContent = state.texts.hero_title;
  ui.heroBody.textContent = state.texts.hero_body;
  if (ui.tagline) {
    ui.tagline.textContent = state.texts.tagline;
  }
  if (ui.premiumBadge) {
    ui.premiumBadge.textContent = "";
    ui.premiumBadge.classList.add("hidden");
  }
  if (ui.adsBadge) {
    ui.adsBadge.textContent = "";
    ui.adsBadge.classList.add("hidden");
  }
  if (ui.heroStats) {
    ui.heroStats.classList.add("hidden");
  }
  ui.startButton.textContent = state.texts.cta_start;
  ui.resumeButton.textContent = state.texts.cta_resume;
  ui.resumeButton.classList.toggle("hidden", !state.session);
}

function renderPlayers() {
  ui.playersList.innerHTML = "";
  state.setup.players.forEach((player, index) => {
    const row = document.createElement("div");
    row.className = "player-row";

    const main = document.createElement("div");
    main.className = "player-row-main";

    const slot = document.createElement("span");
    slot.className = "player-slot";
    slot.textContent = String(index + 1).padStart(2, "0");

    const input = document.createElement("input");
    input.className = "player-input";
    input.type = "text";
    input.maxLength = 18;
    input.value = player;
    input.placeholder = `${state.locale === "fi" ? "Pelaaja" : "Player"} ${index + 1}`;
    input.addEventListener("input", (event) => {
      state.setup.players[index] = event.target.value;
      persistState();
    });

    const remove = document.createElement("button");
    remove.className = "ghost-chip remove-player";
    remove.type = "button";
    remove.textContent = "−";
    remove.disabled = state.setup.players.length <= 2;
    remove.addEventListener("click", () => {
      if (state.setup.players.length <= 2) return;
      state.setup.players.splice(index, 1);
      renderSetup();
      persistState();
    });

    main.append(slot, input);
    row.append(main, remove);
    ui.playersList.append(row);
  });
}

function toggleCategorySelection(categoryId) {
  const selected = state.setup.categories.includes(categoryId);
  if (selected && state.setup.categories.length === 1) return;
  state.setup.categories = selected
    ? state.setup.categories.filter((entry) => entry !== categoryId)
    : [...state.setup.categories, categoryId];
}

async function startFromCategoryTap(categoryId) {
  const selected = state.setup.categories.includes(categoryId);
  state.setup.categories = selected && state.setup.categories.length > 1 ? [...state.setup.categories] : [categoryId];
  renderCategoryScreen();
  persistState();
  await createSession();
}

function renderCategories() {
  ui.categoriesGrid.innerHTML = "";
  for (const category of state.config.categories) {
    const card = document.createElement("article");
    card.className = "category-card";
    const selected = state.setup.categories.includes(category.id);
    if (selected) {
      card.classList.add("is-selected");
    }

    const openButton = document.createElement("button");
    openButton.className = "category-card-open";
    openButton.type = "button";
    const emoji = CATEGORY_EMOJIS[category.id] || "✨";
    openButton.innerHTML = `
      <span class="category-card-title"><span class="category-card-emoji">${emoji}</span>${category.label}</span>
      <span class="category-card-copy">${category.description}</span>
    `;

    const selectButton = document.createElement("button");
    selectButton.className = "category-card-toggle";
    selectButton.type = "button";
    selectButton.setAttribute("aria-pressed", selected ? "true" : "false");
    selectButton.setAttribute("aria-label", selected ? "Poista valinta" : "Valitse kategoria");
    selectButton.innerHTML = `<span class="category-card-toggle-mark">${selected ? "✓" : "+"}</span>`;

    openButton.addEventListener("click", async () => {
      await startFromCategoryTap(category.id);
    });

    selectButton.addEventListener("click", (event) => {
      event.stopPropagation();
      toggleCategorySelection(category.id);
      renderCategoryScreen();
      persistState();
    });

    card.append(openButton, selectButton);
    ui.categoriesGrid.append(card);
  }
}

function renderSetup() {
  const playerCount = state.setup.players.length;
  ui.setupTitle.textContent = state.texts.setup_title;
  ui.setupBody.textContent = state.texts.setup_body;
  ui.backToHomeButton.textContent = state.texts.cta_setup_back;
  ui.playersTitle.textContent = state.texts.players_title;
  ui.playersHint.textContent = state.texts.players_hint;
  ui.playersCount.textContent =
    state.locale === "fi" ? `${playerCount} pelaajaa` : `${playerCount} players`;
  ui.addPlayerButton.textContent = state.texts.add_player;
  ui.optionalSipHint.textContent = state.texts.optional_sip_hint;
  ui.optionalSipLabel.textContent = state.texts.optional_sip;
  ui.optionalSipToggle.checked = state.setup.optionalSip;
  ui.createSessionButton.textContent = state.texts.cta_pick_categories;
  renderPlayers();
}

function renderCategoryScreen() {
  const categoryCount = state.setup.categories.length;
  ui.backToSetupButton.textContent = state.texts.cta_setup_back;
  ui.categoriesTitle.textContent = state.texts.categories_title;
  ui.categoriesCount.textContent =
    state.locale === "fi" ? `${categoryCount} valittu` : `${categoryCount} selected`;
  renderCategories();
}

function summaryCategoryLabels() {
  const lookup = categoriesMap();
  return (state.session?.meta?.categories || [])
    .map((id) => lookup[id]?.label || id)
    .join(", ");
}

function renderSummary() {
  ui.summaryTitle.textContent = state.texts.summary_title;
  ui.summaryBody.textContent = state.texts.summary_body;
  ui.summaryCardsLabel.textContent = state.texts.summary_cards;
  ui.summaryPlayersLabel.textContent = state.texts.summary_players;
  ui.summaryCategoriesLabel.textContent = state.texts.summary_categories;
  ui.summaryCardsValue.textContent = String(state.session?.currentIndex || 0);
  ui.summaryPlayersValue.textContent = (state.session?.players || []).join(", ");
  ui.summaryCategoriesValue.textContent = summaryCategoryLabels();
  ui.playAgainButton.textContent = state.texts.cta_play_again;
  ui.editSetupButton.textContent = state.texts.cta_edit_setup;
}

function currentCard() {
  return state.session?.deck?.[state.session.currentIndex] || null;
}

function currentPlayerName() {
  const players = state.session?.players || [];
  if (!players.length) return "";
  return players[state.session.activePlayerIndex % players.length];
}

function nextPlayerName() {
  const players = state.session?.players || [];
  if (!players.length) return "";
  return players[(state.session.activePlayerIndex + 1) % players.length];
}

function renderPlay() {
  const card = currentCard();
  const lookup = categoriesMap();
  const currentIndex = state.session?.currentIndex || 0;

  ui.cardBadge.textContent = state.texts.card_badge;
  ui.swipeHint.textContent = "";

  if (!card) {
    lastRenderedCardKey = "";
    ui.cardCategory.textContent = "";
    ui.cardPrompt.textContent = state.texts.empty;
    ui.cardFocusPrompt.textContent = state.texts.empty;
    return;
  }

  const label = lookup[card.category]?.label || card.category;
  const renderKey = `${currentIndex}:${state.session?.activePlayerIndex}:${card.id || card.prompt}`;
  const prompt = card.prompt.replaceAll("{player}", currentPlayerName());
  ui.cardCategory.textContent = label;
  ui.cardPrompt.innerHTML = renderPromptMarkup(prompt);
  ui.cardFocusPrompt.innerHTML = renderPromptMarkup(prompt);

  if (renderKey !== lastRenderedCardKey) {
    lastRenderedCardKey = renderKey;
    ui.card.classList.remove("card-enter");
    void ui.card.offsetWidth;
    ui.card.classList.add("card-enter");
  }
}

function renderDisclaimer() {
  ui.disclaimerTitle.textContent = state.texts.disclaimer_title;
  ui.disclaimerBody.textContent = state.texts.disclaimer_body;
  ui.dismissDisclaimer.textContent = state.texts.disclaimer_accept;
  ui.disclaimerModal.classList.toggle("visible", !state.disclaimerAccepted);
}

function render() {
  updateManifestLinks();
  renderHeader();
  renderHome();
  renderSetup();
  renderCategoryScreen();
  renderDisclaimer();
  if (state.screen === "play") {
    renderPlay();
  }
  if (state.screen === "summary") {
    renderSummary();
  }
}

function resetCardTransform() {
  ui.card.classList.remove("dragging", "fly-left", "fly-right");
  ui.card.style.transform = "";
  ui.card.style.boxShadow = "";
  if (state.dragging.frame) {
    window.cancelAnimationFrame(state.dragging.frame);
    state.dragging.frame = 0;
  }
}

function sanitizeSetup() {
  state.setup.players = state.setup.players
    .map((player) => player.trim())
    .filter(Boolean)
    .slice(0, state.config.max_players);

  if (state.setup.players.length < state.config.min_players) {
    while (state.setup.players.length < state.config.min_players) {
      state.setup.players.push(`${state.locale === "fi" ? "Pelaaja" : "Player"} ${state.setup.players.length + 1}`);
    }
  }

  if (!state.setup.categories.length) {
    state.setup.categories = defaultCategories();
  }
}

async function createSession() {
  sanitizeSetup();
  const payload = {
    lang: state.locale,
    players: state.setup.players,
    categories: state.setup.categories,
    optional_sip: state.setup.optionalSip,
    card_count: state.config.default_card_count,
  };

  const response = await fetchJson("/api/session", {
    method: "POST",
    body: JSON.stringify(payload),
  });

  if (previewMode && Array.isArray(response.deck)) {
    const spicyIndex = response.deck.findIndex((card) => ["elite", "choice", "story"].includes(card.category));
    if (spicyIndex > 0) {
      const [featured] = response.deck.splice(spicyIndex, 1);
      response.deck.unshift(featured);
    }
  }

  state.session = {
    sessionId: response.session_id,
    players: response.players,
    deck: response.deck,
    meta: response.meta,
    currentIndex: 0,
    activePlayerIndex: 0,
    history: [],
  };
  persistState();
  showScreen("play");
  render();
}

function finishSession() {
  resetCardTransform();
  showScreen("summary");
  render();
}

function moveNext() {
  if (!state.session) return;
  state.session.currentIndex += 1;
  state.session.activePlayerIndex = (state.session.activePlayerIndex + 1) % state.session.players.length;
  resetCardTransform();
  if (state.session.currentIndex >= state.session.deck.length) {
    finishSession();
    return;
  }
  persistState();
  renderPlay();
}

function commitSwipe(direction) {
  if (!state.session || !currentCard()) return;
  closeCardFocus();
  state.session.history.push({
    currentIndex: state.session.currentIndex,
    activePlayerIndex: state.session.activePlayerIndex,
  });
  persistState();
  ui.card.classList.remove("dragging");
  ui.card.classList.add(direction === "left" ? "fly-left" : "fly-right");
  window.setTimeout(moveNext, 240);
}

function undoMove() {
  if (!state.session?.history?.length) return;
  const previous = state.session.history.pop();
  state.session.currentIndex = previous.currentIndex;
  state.session.activePlayerIndex = previous.activePlayerIndex;
  resetCardTransform();
  persistState();
  showScreen("play");
  render();
}

function onPointerDown(event) {
  if (state.screen !== "play" || !currentCard()) return;
  state.dragging.active = true;
  state.dragging.moved = false;
  state.dragging.startX = event.clientX;
  state.dragging.currentX = event.clientX;
  if (state.dragging.frame) {
    window.cancelAnimationFrame(state.dragging.frame);
    state.dragging.frame = 0;
  }
  ui.card.classList.add("dragging");
}

function applyDragTransform() {
  const deltaX = state.dragging.currentX - state.dragging.startX;
  const clamped = Math.max(Math.min(deltaX, 180), -180);
  const progress = Math.min(Math.abs(clamped) / 160, 1);
  const rotate = clamped / 16;
  const lift = progress * -10;
  const scale = 1 - progress * 0.025;
  ui.card.style.transform = `translateX(${clamped}px) translateY(${lift}px) rotate(${rotate}deg) scale(${scale})`;
  ui.card.style.boxShadow = `inset 0 1px 0 rgba(255, 255, 255, 0.06), 0 ${24 + progress * 10}px ${56 + progress * 18}px rgba(33, 10, 39, ${0.26 + progress * 0.08})`;
  state.dragging.frame = 0;
}

function onPointerMove(event) {
  if (!state.dragging.active) return;
  state.dragging.currentX = event.clientX;
  const deltaX = state.dragging.currentX - state.dragging.startX;
  if (Math.abs(deltaX) > 8) {
    state.dragging.moved = true;
  }
  if (!state.dragging.frame) {
    state.dragging.frame = window.requestAnimationFrame(applyDragTransform);
  }
}

function onPointerUp() {
  if (!state.dragging.active) return;
  state.dragging.active = false;
  const deltaX = state.dragging.currentX - state.dragging.startX;
  if (deltaX > 90) {
    commitSwipe("right");
    return;
  }
  if (deltaX < -90) {
    commitSwipe("left");
    return;
  }
  resetCardTransform();
}

function onCardClick() {
  if (state.dragging.moved) {
    state.dragging.moved = false;
    return;
  }
  commitSwipe("right");
}

function addPlayer() {
  if (state.setup.players.length >= state.config.max_players) return;
  state.setup.players.push(`${state.locale === "fi" ? "Pelaaja" : "Player"} ${state.setup.players.length + 1}`);
  renderSetup();
  persistState();
  window.requestAnimationFrame(() => {
    const inputs = Array.from(document.querySelectorAll(".player-input"));
    const lastInput = inputs.at(-1);
    lastInput?.focus();
    lastInput?.select();
    lastInput?.scrollIntoView({ block: "center", behavior: "smooth" });
  });
}

function goToCategoryScreen() {
  sanitizeSetup();
  showScreen("categories");
  render();
}

function updateOptionalSip() {
  state.setup.optionalSip = ui.optionalSipToggle.checked;
  persistState();
}

async function switchLanguage() {
  state.locale = state.locale === "fi" ? "en" : "fi";
  await loadBootstrap();
  state.setup.players = state.setup.players.slice(0, state.config.max_players);
  if (!state.setup.categories.length) {
    state.setup.categories = defaultCategories();
  }
  if (previewMode && state.screen === "play") {
    await createSession();
    return;
  }
  if (state.screen === "play" || state.screen === "summary") {
    showScreen("setup");
  }
  render();
  persistState();
}

function acceptDisclaimer() {
  state.disclaimerAccepted = true;
  localStorage.setItem(DISCLAIMER_KEY, "1");
  renderDisclaimer();
}

async function enterPreviewMode() {
  state.setup.players = defaultPlayers();
  state.setup.categories = defaultCategories();
  state.setup.optionalSip = true;
  await createSession();
}

function bindEvents() {
  ui.startButton.addEventListener("click", () => {
    showScreen("setup");
    render();
  });
  ui.resumeButton.addEventListener("click", () => {
    showScreen(state.session?.currentIndex >= state.session?.deck?.length ? "summary" : "play");
    render();
  });
  ui.langToggle.addEventListener("click", switchLanguage);
  ui.topbarCopy.addEventListener("click", () => {
    if (state.screen === "play" || state.screen === "summary") {
      showScreen("setup");
      render();
      return;
    }
    if (state.screen === "categories") {
      showScreen("setup");
      render();
      return;
    }
    if (state.screen === "setup") {
      showScreen("home");
      render();
    }
  });
  ui.backToHomeButton.addEventListener("click", () => {
    showScreen("home");
    render();
  });
  ui.backToSetupButton.addEventListener("click", () => {
    showScreen("setup");
    render();
  });
  ui.addPlayerButton.addEventListener("click", addPlayer);
  ui.optionalSipToggle.addEventListener("change", updateOptionalSip);
  ui.createSessionButton.addEventListener("click", goToCategoryScreen);
  ui.cardFocusModal.addEventListener("click", closeCardFocus);
  ui.playAgainButton.addEventListener("click", createSession);
  ui.editSetupButton.addEventListener("click", () => {
    showScreen("setup");
    render();
  });
  ui.dismissDisclaimer.addEventListener("click", acceptDisclaimer);
  ui.card.addEventListener("click", onCardClick);
  ui.card.addEventListener("pointerdown", onPointerDown);
  window.addEventListener("pointermove", onPointerMove);
  window.addEventListener("pointerup", onPointerUp);
  window.addEventListener("pointercancel", onPointerUp);
}

async function init() {
  restoreState();
  await loadBootstrap();
  bindEvents();

  if (previewMode) {
    await enterPreviewMode();
    state.disclaimerAccepted = true;
  } else if (state.screen === "play" && !state.session) {
    state.screen = "home";
  } else if (state.screen === "summary" && !state.session) {
    state.screen = "home";
  }

  showScreen(state.screen);
  render();
}

init().catch((error) => {
  console.error(error);
  ui.title.textContent = "PartyDeck";
  ui.subtitle.textContent = String(error);
});
