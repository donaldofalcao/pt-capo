let currentResults = [];
const rhymeSelect = document.getElementById('rhyme-cgram');
const rhymeFilter = document.getElementById('rhyme-filter');
const rhymeForm = document.getElementById('rhyme-form');
const outputBox = document.getElementById('rhyme-output');

function filterRightInput() {
    if (rhymeSelect.value === '') return;

    const filterRhyme = rhymeFilter.value.trim().toLowerCase();
    if (!filterRhyme) {
        outputBox.value = currentResults.join('\n');
        return;
    }

    const filtered = currentResults.filter(item => {
        const wordOnly = item.split(' (')[0].toLowerCase();
        return wordOnly.endsWith(filterRhyme);
    });
    outputBox.value = filtered.join('\n');
}

rhymeSelect.addEventListener('change', async function() {
    const cgram = this.value;

    rhymeForm.value = '';
    rhymeFilter.value = '';

    if (cgram === '') {
        currentResults = [];
        outputBox.value = '';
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
    outputBox.value = currentResults.join('\n');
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
        outputBox.value = '';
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
        outputBox.value = currentResults.join('\n');
    } catch (err) {
        if (err.name !== 'AbortError') console.error(err);
    }
});

rhymeFilter.addEventListener('input', filterRightInput);

const sylInput = document.getElementById('syllable-input');
sylInput.addEventListener('input', function() {
    this.value = this.value.replace(/[^a-zA-ZáéíóúâêîôûãõàèüäëïöçÁÉÍÓÚÂÊÎÔÛÃÕÀÈÜÄËÏÖÇ-]/g, '');
});

sylInput.addEventListener('keypress', async function(e) {
    if (e.key === 'Enter') {
        const word = this.value;
        const outputDiv = document.getElementById('syllable-output');
        outputDiv.innerHTML = '';

        if (!word.trim()) {
            alert('O campo está vazio. Por favor, introduza uma palavra.');
            return;
        }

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
        this.value = '';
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

if (scanInput) {
    scanInput.addEventListener('keypress', async function(e) {
        if (e.key === 'Enter') {
            const verse = this.value.trim();
            if (!verse) return;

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
        }
    });
}

document.getElementById('lemma-input').addEventListener('keypress', async function(e) {
    if (e.key === 'Enter') {
        const form = this.value;
        const tbody = document.getElementById('lemma-tbody');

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
                    <td class="lemma-result">${data.form || form.trim().toLowerCase()}</td>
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
    }
});