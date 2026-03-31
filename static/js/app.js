document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('scrapeForm');
    const submitBtn = document.getElementById('submitBtn');
    const loader = document.querySelector('.loader');
    const btnText = document.querySelector('.btn-text');
    const alertContainer = document.getElementById('alertContainer');
    
    const resultsTable = document.getElementById('resultsTable');
    const resultsBody = document.getElementById('resultsBody');
    const emptyState = document.getElementById('emptyState');

    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        // Form Data
        const store = document.getElementById('storeSelect').value;
        const product = document.getElementById('productInput').value;
        
        if (!store || !product) return;

        // UI Loading State
        setLoading(true);
        hideAlert();
        
        try {
            const response = await fetch('/api/v1/scrape', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ store, product })
            });

            const data = await response.json();

            if (!response.ok) {
                let errorMsg = data.detail || 'Ocorreu um erro ao realizar a busca.';
                if (Array.isArray(data.detail)) {
                    errorMsg = data.detail[0].msg;
                }
                throw new Error(errorMsg);
            }

            // Success case
            appendResultToTable(data, store);
            showTable();

        } catch (error) {
            console.error('Scraping error:', error);
            showAlert(error.message);
        } finally {
            setLoading(false);
        }
    });

    function setLoading(isLoading) {
        if (isLoading) {
            loader.classList.remove('hidden');
            btnText.textContent = "Pesquisando";
            submitBtn.disabled = true;
            document.getElementById('productInput').disabled = true;
            document.getElementById('storeSelect').disabled = true;
        } else {
            loader.classList.add('hidden');
            btnText.textContent = "Pesquisar";
            submitBtn.disabled = false;
            document.getElementById('productInput').disabled = false;
            document.getElementById('storeSelect').disabled = false;
        }
    }

    function showAlert(message) {
        alertContainer.textContent = message;
        alertContainer.className = 'alert-container alert-error';
        alertContainer.classList.remove('hidden');
        
        // Auto-hide alert after 5 seconds
        setTimeout(() => {
            hideAlert();
        }, 5000);
    }

    function hideAlert() {
        alertContainer.classList.add('hidden');
        alertContainer.textContent = '';
    }

    function showTable() {
        emptyState.classList.add('hidden');
        resultsTable.classList.remove('hidden');
    }

    function appendResultToTable(data, storeId) {
        // Formatter Intl
        const formatter = new Intl.NumberFormat('pt-BR', {
            style: 'currency',
            currency: data.currency || 'BRL'
        });

        // Date Format
        const dateObj = new Date(data.scraped_at);
        const dateStr = dateObj.toLocaleDateString('pt-BR') + ' ' + dateObj.toLocaleTimeString('pt-BR');

        // Store Display Format
        const storeDict = {
            'amazon': 'Amazon',
            'kabum': 'Kabum',
            'mercadolivre': 'Mercado Livre'
        };

        const storeLabel = storeDict[storeId.toLowerCase()] || storeId;

        const row = document.createElement('tr');
        row.dataset.productId = data.id;
        
        row.innerHTML = `
            <td>
                <span class="source-badge">${storeLabel}</span>
                <span class="prod-name">${data.product_name}</span>
            </td>
            <td class="price-cell">${formatter.format(data.price)}</td>
            <td class="date-cell">${dateStr}</td>
            <td>
                <a href="${data.url}" target="_blank" rel="noopener noreferrer" class="action-link">
                    Acessar
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                        <line x1="7" y1="17" x2="17" y2="7"></line>
                        <polyline points="7 7 17 7 17 17"></polyline>
                    </svg>
                </a>
            </td>
            <td>
                <button class="delete-btn" title="Excluir produto" aria-label="Excluir produto" onclick="deleteProduct(${data.id}, this)">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                        <polyline points="3 6 5 6 21 6"></polyline>
                        <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path>
                        <line x1="10" y1="11" x2="10" y2="17"></line>
                        <line x1="14" y1="11" x2="14" y2="17"></line>
                    </svg>
                </button>
            </td>
        `;

        // Prepend to show newest first
        resultsBody.insertBefore(row, resultsBody.firstChild);
    }
});

async function deleteProduct(productId, button) {
    if (!confirm('Deseja realmente excluir este produto?')) {
        return;
    }

    const row = button.closest('tr');
    row.classList.add('row-deleting');

    try {
        const response = await fetch(`/api/products/${productId}`, {
            method: 'DELETE'
        });

        if (!response.ok) {
            const data = await response.json();
            throw new Error(data.detail || 'Erro ao excluir produto.');
        }

        row.style.transition = 'opacity 0.3s ease, transform 0.3s ease';
        row.style.opacity = '0';
        row.style.transform = 'translateX(20px)';
        
        setTimeout(() => {
            row.remove();
            
            const resultsBody = document.getElementById('resultsBody');
            const resultsTable = document.getElementById('resultsTable');
            const emptyState = document.getElementById('emptyState');
            
            if (resultsBody.children.length === 0) {
                resultsTable.classList.add('hidden');
                emptyState.classList.remove('hidden');
            }
        }, 300);

    } catch (error) {
        row.classList.remove('row-deleting');
        alert(error.message);
    }
}
