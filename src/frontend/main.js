import './style.css'
import { supabase } from './supabaseClient.js'

// Config
const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8001/search";

// DOM Elements
const searchBar = document.getElementById('search-bar');
const searchBtn = document.getElementById('search-btn');
const resultsArea = document.getElementById('results-area');
const emptyState = document.getElementById('empty-state');
const suggestionTags = document.getElementById('suggestion-tags');

// Auth Elements
const authBtn = document.getElementById('auth-btn');
const loginModal = document.getElementById('login-modal');
const emailInput = document.getElementById('email-input');
const passInput = document.getElementById('password-input');
const loginSubmit = document.getElementById('login-submit-btn');
const loginMsg = document.getElementById('login-msg');
const closeModal = document.getElementById('close-modal');

// State
let isLoading = false;
let currentUser = null;

// Init
async function init() {
    renderSuggestions();
    searchBar.focus();
    setupAuthListeners();
    setupAuthListeners();
    checkUser();
    checkPaymentStatus();
}

function checkPaymentStatus() {
    const params = new URLSearchParams(window.location.search);
    if (params.get('success') === 'true') {
        alert("Payment Successful! You are now a Pro member.");
        // Clear params cleanly
        window.history.replaceState({}, document.title, "/");
        // Force refresh user profile logic if we had it
        // Ideally we fetch profile from Supabase to confirm is_pro
    }
    if (params.get('canceled') === 'true') {
        alert("Payment canceled.");
        window.history.replaceState({}, document.title, "/");
    }
}

async function checkUser() {
    const { data: { session } } = await supabase.auth.getSession();
    updateUserUI(session?.user);

    // Listen for auth changes
    supabase.auth.onAuthStateChange((_event, session) => {
        updateUserUI(session?.user);
    });
}

function updateUserUI(user) {
    currentUser = user;
    if (user) {
        // Show Pro status if known (we need to fetch profile to know for sure, but for now just show email)
        // Ideally checking user metadata or fetching profile.
        authBtn.textContent = user.email;

        // Add Upgrade Button if not already there
        let upgradeBtn = document.getElementById('upgrade-btn');
        if (!upgradeBtn) {
            upgradeBtn = document.createElement('button');
            upgradeBtn.id = 'upgrade-btn';
            upgradeBtn.className = 'auth-btn upgrade-btn';
            upgradeBtn.textContent = 'Upgrade to Pro';
            upgradeBtn.style.backgroundColor = '#8b5cf6'; // Violet
            upgradeBtn.style.marginLeft = '10px';
            authBtn.parentNode.insertBefore(upgradeBtn, authBtn.nextSibling);

            upgradeBtn.onclick = async () => {
                if (!confirm("Upgrade to Pro for unlimited searches?")) return;

                try {
                    const { data: { session } } = await supabase.auth.getSession();
                    if (!session) return;

                    const headers = {
                        'Authorization': `Bearer ${session.access_token}`,
                        'Content-Type': 'application/json'
                    };

                    // Verified Price ID (Pro Plan)
                    const PRO_PRICE_ID = "price_1Sv8RICYSyknQCQfm2neHkO0";

                    const res = await fetch(`${API_URL.replace('/search', '')}/create-checkout-session`, {
                        method: 'POST',
                        headers: headers,
                        body: JSON.stringify({ price_id: PRO_PRICE_ID })
                    });

                    if (!res.ok) {
                        const err = await res.json();
                        alert("Checkout failed: " + err.detail);
                        return;
                    }

                    const data = await res.json();
                    if (data.url) {
                        window.location.href = data.url;
                    }
                } catch (e) {
                    console.error(e);
                    alert("Error initiating checkout");
                }
            };
        }

        authBtn.onclick = async () => {
            // ... existing logout logic
            if (confirm("Logout?")) {
                await supabase.auth.signOut();
                if (upgradeBtn) upgradeBtn.remove();
            }
        };
    } else {
        authBtn.textContent = "Login / Sign in";
        authBtn.onclick = () => loginModal.style.display = 'flex';

        const upgradeBtn = document.getElementById('upgrade-btn');
        if (upgradeBtn) upgradeBtn.remove();
    }
}

function setupAuthListeners() {
    // Show Modal
    if (closeModal) closeModal.onclick = () => loginModal.style.display = 'none';

    // Login Logic
    if (loginSubmit) {
        loginSubmit.onclick = async () => {
            const email = emailInput.value;
            const password = passInput.value;
            loginMsg.textContent = "Processing...";

            // Try Sign In
            let { data, error } = await supabase.auth.signInWithPassword({ email, password });

            if (error) {
                // If invalid login credentials, try Sign Up? 
                // Simple logic: If error says "Invalid login", user might need signup.
                // But for security, usually we separate. 
                // For MVP, let's just Try Sign Up if Sign In fails.
                console.log("Login failed, trying signup...", error.message);

                const { data: upData, error: upError } = await supabase.auth.signUp({ email, password });

                if (upError) {
                    loginMsg.textContent = upError.message;
                    return;
                }

                // If auto-confirm is on (session exists), close modal immediately
                if (upData.session) {
                    loginModal.style.display = 'none';
                    loginMsg.textContent = "";
                    // Session state change will trigger UI update via onAuthStateChange
                } else {
                    loginMsg.textContent = "Sign up successful! Please check email.";
                }
            } else {
                loginModal.style.display = 'none';
                loginMsg.textContent = "";
            }
        };
    }
}

function renderSuggestions() {
    // Show examples
    const groups = ['get', 'tell', 'acquire', 'say', 'see', 'look', 'make', 'create', 'run'];

    if (suggestionTags) {
        suggestionTags.innerHTML = groups.map(word =>
            `<span class="suggestion-chip" data-word="${word}">${word}</span>`
        ).join('');

        // Add listeners
        document.querySelectorAll('.suggestion-chip').forEach(chip => {
            chip.addEventListener('click', () => {
                const word = chip.dataset.word;
                setSearch(word);
            });
        });
    }
}

window.setSearch = function (word) {
    searchBar.value = word;
    handleSearch(word);
}

async function handleSearch(query) {
    if (!query || isLoading) return;

    const q = query.toLowerCase().trim();
    console.log("Searching for:", q);

    // UI Loading
    setLoading(true);

    try {
        const { data: { session } } = await supabase.auth.getSession();

        if (!session) {
            alert("Please login to search.");
            loginModal.style.display = 'flex';
            setLoading(false);
            return;
        }

        const headers = {
            'Authorization': `Bearer ${session.access_token}`
        };

        const response = await fetch(`${API_URL}?q=${encodeURIComponent(q)}`, {
            headers: headers
        });

        if (!response.ok) {
            if (response.status === 402) {
                const errData = await response.json();
                alert(errData.detail); // Quota reached
                throw new Error(errData.detail);
            }
            throw new Error(`API Error: ${response.status}`);
        }

        const data = await response.json();

        if (data.items && data.items.length > 0) {
            let mainItem = data.items.find(i => i.word.toLowerCase() === q);
            if (!mainItem) mainItem = data.items[0];

            renderResults(mainItem, data.items);
            emptyState.classList.add('hidden');
            resultsArea.classList.remove('hidden');
        } else {
            console.log("No items returned");
            alert("No data found.");
        }

    } catch (e) {
        console.error(e);
        alert("Search failed. Ensure backend is running.");
    } finally {
        setLoading(false);
    }
}

function setLoading(active) {
    isLoading = active;
    if (active) {
        searchBtn.textContent = "...";
        searchBtn.disabled = true;
        searchBar.disabled = true;
        document.body.style.cursor = 'wait';
    } else {
        searchBtn.innerHTML = "検索";
        searchBtn.disabled = false;
        searchBar.disabled = false;
        document.body.style.cursor = 'default';
        searchBar.focus();
    }
}

function renderResults(mainItem, allItems) {
    resultsArea.innerHTML = '';

    const mainCard = document.createElement('div');
    mainCard.className = 'main-card';
    mainCard.style.setProperty('--card-accent', mainItem.hex_color);

    const collocations = mainItem.collocations || [];
    const tags = mainItem.tags || [];

    mainCard.innerHTML = `
        <div class="header-row">
            <div class="word-group">
                <h2 class="main-word" style="color: ${mainItem.hex_color}">${mainItem.word}</h2>
                <span class="kana">${mainItem.kana || ''}</span>
            </div>
            <div class="core-badge" style="border-color:${mainItem.hex_color}; color:${mainItem.hex_color}">
                ${(mainItem.pos || 'verb').toUpperCase()}
            </div>
        </div>

        <div class="content-grid">
            <div class="left-col">
                 <span class="label">Core Image</span>
                 <p class="core-text" style="font-size: 1.2rem; font-weight: 600; color: ${mainItem.hex_color}">
                    ${mainItem.core_image}
                 </p>
                 
                 <span class="label">Explanation</span>
                 <div class="explanation-box">
                    <p>${mainItem.explanation}</p>
                    <span class="etymology">Origin: ${mainItem.etymology}</span>
                 </div>
            </div>

            <div class="right-col">
                <div class="meta-box">
                    <span class="label">Tags</span>
                    <div class="tag-cloud">
                        ${tags.map(t => `<span class="tag">${t}</span>`).join('')}
                    </div>

                    <span class="label">Common Collocations</span>
                    <ul style="padding-left: 1.2rem; margin: 0; color: #475569; font-size: 0.9rem;">
                        ${collocations.map(c => `<li>${c}</li>`).join('')}
                    </ul>
                </div>
            </div>
        </div>

        <div style="margin-top: 2rem; border-top: 1px solid rgba(0,0,0,0.05); padding-top: 1rem;">
             <span class="label">Example</span>
             <div class="example">"${mainItem.example_sentence}"</div>
        </div>
    `;
    resultsArea.appendChild(mainCard);

    const siblings = allItems.filter(item => item.id !== mainItem.id);

    if (siblings.length > 0) {
        const compArea = document.createElement('div');
        compArea.className = 'comparison-area';

        compArea.innerHTML = `<h3>Compare with similar words</h3>`;

        const grid = document.createElement('div');
        grid.className = 'comparison-grid';

        siblings.forEach(sib => {
            const card = document.createElement('div');
            card.className = 'comp-card';
            card.onclick = () => {
                window.scrollTo({ top: 0, behavior: 'smooth' });
                renderResults(sib, allItems);
            };

            card.innerHTML = `
                <div class="comp-head">
                    <span class="comp-word" style="color: ${sib.hex_color}">${sib.word}</span>
                </div>
                <div class="comp-desc">${sib.core_image}</div>
                <div style="margin-top:0.5rem; font-size:0.8rem; color:#94a3b8;">${(sib.tags || [])[0]}</div>
            `;
            grid.appendChild(card);
        });

        compArea.appendChild(grid);
        resultsArea.appendChild(compArea);
    }
}

// Event Listeners
if (searchBtn) {
    searchBtn.addEventListener('click', () => {
        handleSearch(searchBar.value);
    });
}

searchBar.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        handleSearch(searchBar.value);
    }
});

// Run
init();
