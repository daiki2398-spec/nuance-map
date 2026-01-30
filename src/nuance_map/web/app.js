// Config
const API_URL = "http://localhost:8001/search";

// DOM Elements
const searchBar = document.getElementById('search-bar');
const searchBtn = document.getElementById('search-btn');
const resultsArea = document.getElementById('results-area');
const emptyState = document.getElementById('empty-state');
const suggestionTags = document.getElementById('suggestion-tags');

// State
let isLoading = false;

// Init
function init() {
    renderSuggestions();
    searchBar.focus();
}

function renderSuggestions() {
    // Show examples
    const groups = ['get', 'tell', 'acquire', 'say', 'see', 'look', 'make', 'create', 'run'];

    if (suggestionTags) {
        suggestionTags.innerHTML = groups.map(word =>
            `<span class="suggestion-chip" onclick="setSearch('${word}')">${word}</span>`
        ).join('');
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
        const response = await fetch(`${API_URL}?q=${encodeURIComponent(q)}`);

        if (!response.ok) {
            throw new Error(`API Error: ${response.status}`);
        }

        const data = await response.json();
        // data structure: { source: "db"|"genai", items: [...] }

        if (data.items && data.items.length > 0) {
            // Find the main item (exact match or first one)
            let mainItem = data.items.find(i => i.word.toLowerCase() === q);
            if (!mainItem) mainItem = data.items[0]; // Fallback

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
        searchBar.disabled = true; // Disable input while loading
        document.body.style.cursor = 'wait';
    } else {
        searchBtn.innerHTML = "検索"; // Use innerHTML to fix potential decoding issues? No, textContent is fine.
        searchBtn.disabled = false;
        searchBar.disabled = false; // Re-enable input
        document.body.style.cursor = 'default';
        searchBar.focus(); // Refocus
    }
}

function renderResults(mainItem, allItems) {
    resultsArea.innerHTML = '';

    // 1. Render Main Card
    const mainCard = document.createElement('div');
    mainCard.className = 'main-card';
    mainCard.style.setProperty('--card-accent', mainItem.hex_color);

    // Safety checks for missing fields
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

    // 2. Render Comparison Grid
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
                renderResults(sib, allItems); // No need to re-fetch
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
