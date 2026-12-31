let currentResults = [];
const rhymeSelect = document.getElementById('rhyme-cgram');
const rhymeFilter = document.getElementById('rhyme-filter');
const rhymeForm = document.getElementById('rhyme-form');
const outputBox = document.getElementById('rhyme-output');
const rhymeCount = document.getElementById('rhyme-count');

function updateRhymeOutput(list) {
    outputBox.value = list.join('\n');
    if (rhymeCount) {
        rhymeCount.textContent = list.length > 0 ? `${list.length} resultado(s)` : '';
    }
}

function filterRightInput() {
    if (rhymeSelect.value === '') return;

    const filterRhyme = rhymeFilter.value.trim().toLowerCase();
    if (!filterRhyme) {
        updateRhymeOutput(currentResults);
        return;
    }

    const filtered = currentResults.filter(item => {
        const wordOnly = item.split(' (')[0].toLowerCase();
        return wordOnly.endsWith(filterRhyme);
    });
    updateRhymeOutput(filtered);
}

rhymeSelect.addEventListener('change', async function() {
    const cgram = this.value;

    rhymeForm.value = '';
    rhymeFilter.value = '';

    if (cgram === '') {
        currentResults = [];
        updateRhymeOutput([]);
        rhymeFilter.disabled = true;
        rhymeFilter.placeholder = 'Selecione primeiro uma categoria...';
        return;
    }

    rhymeFilter.disabled = false;
    rhymeFilter.placeholder = 'Filtrar categoria por terminação...';

    const res = await fetch('/api/rhymer', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({form: '', cgram: cgram})
    });
    const data = await res.json();
    currentResults = data.rhymes;
    updateRhymeOutput(currentResults);
});

let rhymeAbortController = null;

rhymeForm.addEventListener('input', async function() {
    const form = this.value;

    rhymeSelect.value = '';
    rhymeFilter.value = '';
    rhymeFilter.disabled = true;
    rhymeFilter.placeholder = 'Selecione primeiro uma categoria...';

    if (rhymeAbortController) {
        rhymeAbortController.abort();
    }

    if (form.trim().length < 2) {
        currentResults = [];
        updateRhymeOutput([]);
        return;
    }

    rhymeAbortController = new AbortController();
    try {
        const res = await fetch('/api/rhymer', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({form: form, cgram: ''}),
            signal: rhymeAbortController.signal
        });
        const data = await res.json();
        currentResults = data.rhymes;
        updateRhymeOutput(currentResults);
    } catch (err) {
        if (err.name !== 'AbortError') console.error(err);
    }
});

rhymeFilter.addEventListener('input', filterRightInput);

function copyRhymes() {
    if (!outputBox.value.trim()) return;
    navigator.clipboard.writeText(outputBox.value);

    const btn = document.getElementById('copy-rhymes-btn');
    btn.textContent = 'Copiado!';
    setTimeout(() => {
        btn.textContent = 'Copiar Rimas';
    }, 1500);
}

const sylInput = document.getElementById('syllable-input');
const sylBtn = document.getElementById('syllable-btn');

sylInput.addEventListener('input', function() {
    this.value = this.value.replace(/[^a-zA-ZáéíóúâêîôûãõàèüäëïöçÁÉÍÓÚÂÊÎÔÛÃÕÀÈÜÄËÏÖÇ-]/g, '');
});

async function handleSyllableSplit() {
    const word = sylInput.value.trim();
    const outputDiv = document.getElementById('syllable-output');
    outputDiv.innerHTML = '';

    if (!word) {
        alert('O campo está vazio. Por favor, introduza uma palavra.');
        return;
    }

    sylBtn.disabled = true;
    sylBtn.textContent = 'A dividir...';

    try {
        const res = await fetch('/api/syllables', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({word: word})
        });
        const data = await res.json();

        if (data.error) {
            alert(data.error);
            return;
        }

        data.syllables.forEach(syl => {
            const span = document.createElement('span');
            span.textContent = syl.text;
            span.className = 'syllable' + (syl.tonic ? ' tonic' : '');
            span.dataset.tonic = syl.tonic;
            outputDiv.appendChild(span);
        });
        sylInput.value = '';
        sylInput.blur();
    } finally {
        sylBtn.disabled = false;
        sylBtn.textContent = 'Dividir';
    }
}

sylBtn.addEventListener('click', handleSyllableSplit);
sylInput.addEventListener('keydown', function(e) {
    if (e.key === 'Enter') {
        e.preventDefault();
        handleSyllableSplit();
    }
});

function copySyllables() {
    const spans = document.querySelectorAll('#syllable-output .syllable');
    if (spans.length === 0) return;

    let result = [];
    spans.forEach(span => {
        let text = span.textContent.toLowerCase();
        if (span.dataset.tonic === 'true') {
            text = ':' + text;
        }
        result.push(text);
    });
    navigator.clipboard.writeText(result.join(' '));

    const btn = document.getElementById('copy-btn');
    btn.textContent = 'Copiado!';
    setTimeout(() => {
        btn.textContent = 'Copiar Resultado';
    }, 1500);
}

const scanInput = document.getElementById('scansion-input');
const scanOutput = document.getElementById('scansion-output');
const scanMeta = document.getElementById('scansion-meta');

const METROS_JS = {
    1: "Monossílabo", 2: "Dissílabo", 3: "Trissílabo", 4: "Tetrassílabo",
    5: "Pentassílabo (Redondilha Menor)", 6: "Hexassílabo (Heroico Quebrado)",
    7: "Heptassílabo (Redondilha Maior)", 8: "Octossílabo", 9: "Eneassílabo",
    10: "Decassílabo", 11: "Hendecassílabo", 12: "Dodecassílabo (Alexandrino)"
};

let currentPoeticSyllables = [];

const VOGAL_FIM_JS = /[aeiouáéíóúâêôãõàèü]$/i;
const VOGAL_INICIO_JS = /^h?[aeiouáéíóúâêôãõàèü]/i;

function canManuallyMerge(currSyl, nextSyl) {
    if (!nextSyl) return false;
    return VOGAL_FIM_JS.test(currSyl.text) && VOGAL_INICIO_JS.test(nextSyl.text);
}

function renderScansion() {
    scanOutput.innerHTML = '';
    let lastTonicIdx = -1;
    currentPoeticSyllables.forEach((s, i) => {
        if (s.tonic) lastTonicIdx = i;
    });

    currentPoeticSyllables.forEach((syl, idx) => {
        if (!syl.tonics) {
            const parts = syl.text.split('‿');
            syl.tonics = parts.map((_, i) => syl.tonic && i === parts.length - 1);
        }

        const nextSyl = currentPoeticSyllables[idx + 1];
        const isMerged = syl.text.includes('‿');
        const canMerge = !isMerged && canManuallyMerge(syl, nextSyl);

        const span = document.createElement('span');
        span.textContent = syl.text;
        span.className = 'syllable' + (syl.tonic ? ' tonic' : '');

        if (idx > lastTonicIdx && lastTonicIdx !== -1) {
            span.style.opacity = '0.45';
        }

        if (isMerged || canMerge) {
            span.style.cursor = 'pointer';
            span.title = isMerged
                ? 'Clique para desfazer sinalefa'
                : 'Clique para fundir encontro vocálico (sinalefa/sinérese)';

            span.addEventListener('click', () => {
                if (isMerged) {
                    const parts = syl.text.split('‿');
                    const expanded = parts.map((p, pIdx) => {
                        const isPartTonic = Boolean(syl.tonics[pIdx]);
                        return {
                            text: p,
                            tonic: isPartTonic,
                            tonics: [isPartTonic]
                        };
                    });
                    currentPoeticSyllables.splice(idx, 1, ...expanded);
                    renderScansion();
                } else if (canMerge) {
                    const nextTonics = nextSyl.tonics || nextSyl.text.split('‿').map((_, i, arr) => nextSyl.tonic && i === arr.length - 1);
                    const mergedTonics = [...syl.tonics, ...nextTonics];
                    currentPoeticSyllables.splice(idx, 2, {
                        text: `${syl.text}‿${nextSyl.text}`,
                        tonic: mergedTonics.some(Boolean),
                        tonics: mergedTonics
                    });
                    renderScansion();
                }
            });
        }

        scanOutput.appendChild(span);
    });

    const count = lastTonicIdx >= 0 ? lastTonicIdx + 1 : currentPoeticSyllables.length;
    if (count > 0) {
        const meter = METROS_JS[count] || `${count} sílabas poéticas`;
        scanMeta.textContent = `Métrica: ${count} sílabas — ${meter}`;
    } else {
        scanMeta.textContent = '';
    }
}

const scanBtn = document.getElementById('scansion-btn');
const scanHint = document.getElementById('scansion-hint');

async function handleScansion() {
    const verse = scanInput.value.trim();
    if (!verse) return;

    scanBtn.disabled = true;
    scanBtn.textContent = 'A analisar...';

    try {
        const res = await fetch('/api/scansion', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({verse: verse})
        });
        const data = await res.json();
        if (data.error) {
            alert(data.error);
            return;
        }
        currentPoeticSyllables = data.syllables;
        renderScansion();
        if (scanHint) scanHint.style.display = 'block';
        scanInput.blur();
    } finally {
        scanBtn.disabled = false;
        scanBtn.textContent = 'Analisar';
    }
}

if (scanBtn) scanBtn.addEventListener('click', handleScansion);
if (scanInput) {
    scanInput.addEventListener('keydown', function(e) {
        if (e.key === 'Enter') {
            e.preventDefault();
            handleScansion();
        }
    });
}

const lemmaInput = document.getElementById('lemma-input');
const lemmaBtn = document.getElementById('lemma-btn');

async function handleLemmaSearch() {
    const form = lemmaInput.value.trim();
    if (!form) return;

    const tbody = document.getElementById('lemma-tbody');
    lemmaBtn.disabled = true;
    lemmaBtn.textContent = 'A pesquisar...';

    try {
        const res = await fetch('/api/lemma', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({form: form})
        });
        const data = await res.json();

        tbody.innerHTML = '';

        if (data.found && data.results && data.results.length > 0) {
            data.results.forEach(item => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td class="lemma-result">${data.form || form.toLowerCase()}</td>
                    <td class="lemma-result">${item.LEMMA}</td>
                    <td class="lemma-result">${item.CGRAM}</td>
                `;
                tbody.appendChild(tr);
            });
        } else {
            tbody.innerHTML = `
                <tr>
                    <td class="lemma-result">Não encontrada</td>
                    <td class="lemma-result">-</td>
                    <td class="lemma-result">-</td>
                </tr>
            `;
        }
        lemmaInput.blur();
    } finally {
        lemmaBtn.disabled = false;
        lemmaBtn.textContent = 'Pesquisar';
    }
}

lemmaBtn.addEventListener('click', handleLemmaSearch);
lemmaInput.addEventListener('keydown', function(e) {
    if (e.key === 'Enter') {
        e.preventDefault();
        handleLemmaSearch();
    }
});

const backToTopBtn = document.getElementById('back-to-top');
if (backToTopBtn) {
    window.addEventListener('scroll', () => {
        if (window.scrollY > 300) {
            backToTopBtn.classList.add('visible');
        } else {
            backToTopBtn.classList.remove('visible');
        }
    }, { passive: true });

    backToTopBtn.addEventListener('click', () => {
        window.scrollTo({ top: 0, behavior: 'smooth' });
    });
}

document.querySelectorAll('.nav-btn').forEach(btn => {
    btn.addEventListener('click', function(e) {
        const targetId = this.getAttribute('href');
        if (!targetId || !targetId.startsWith('#')) return;

        const targetSection = document.querySelector(targetId);
        if (targetSection) {
            e.preventDefault();
            targetSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
            history.pushState(null, '', targetId);
        }
    });
});

if ('serviceWorker' in navigator) {
    window.addEventListener('load', () => {
        navigator.serviceWorker.register('/sw.js')
            .catch(err => console.error('SW registration failed:', err));
    });
}
