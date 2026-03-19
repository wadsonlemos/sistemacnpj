const form = document.getElementById('search-form');
const ufSelect = document.getElementById('uf');
const categoriaSelect = document.getElementById('categoria');
const buscaInput = document.getElementById('busca');
const resultsBody = document.getElementById('results-body');
const totalResultsSpan = document.getElementById('total-results');
const pageInfoSpan = document.getElementById('page-info');
const prevBtn = document.getElementById('prev-page');
const nextBtn = document.getElementById('next-page');
const loader = document.getElementById('loader');

let currentPage = 1;
const limit = 20;
let totalPages = 1;

// Configuração da API
// Em produção (Vercel), a rota será relativa
const API_URL = '/api/empresas';

form.addEventListener('submit', (e) => {
    e.preventDefault();
    currentPage = 1;
    fetchData();
});

prevBtn.addEventListener('click', () => {
    if (currentPage > 1) {
        currentPage--;
        fetchData();
    }
});

nextBtn.addEventListener('click', () => {
    if (currentPage < totalPages) {
        currentPage++;
        fetchData();
    }
});

async function fetchData() {
    showLoader();
    
    try {
        const _uf = ufSelect.value;
        const _cat = categoriaSelect.value;
        const _busca = buscaInput.value;
        
        let url = `${API_URL}?page=${currentPage}&limit=${limit}`;
        if (_uf) url += `&uf=${encodeURIComponent(_uf)}`;
        if (_cat) url += `&categoria=${encodeURIComponent(_cat)}`;
        if (_busca) url += `&busca=${encodeURIComponent(_busca)}`;
        
        const res = await fetch(url);
        
        if (!res.ok) {
            throw new Error(`Erro na requisição: ${res.status}`);
        }
        
        const data = await res.json();
        
        if (data.error) {
            renderError(data.error);
        } else {
            renderResults(data);
        }
        
    } catch (err) {
        console.error(err);
        renderError("Ocorreu um erro ao buscar os dados. Certifique-se de que a API está rodando e o banco de dados foi gerado.");
    } finally {
        hideLoader();
    }
}

function renderResults(res) {
    const { total, data, page } = res;
    
    resultsBody.innerHTML = '';
    
    if (total === 0 || !data || data.length === 0) {
        resultsBody.innerHTML = `
            <tr class="empty-state">
                <td colspan="5">
                    <div class="empty-content">
                        <i class="ph ph-warning-circle"></i>
                        <p>Nenhuma empresa encontrada com os filtros atuais.</p>
                    </div>
                </td>
            </tr>
        `;
        totalResultsSpan.textContent = "0 empresas";
        pageInfoSpan.textContent = "Página 1 de 1";
        prevBtn.disabled = true;
        nextBtn.disabled = true;
        return;
    }
    
    totalResultsSpan.textContent = `${total.toLocaleString('pt-BR')} empresas`;
    
    totalPages = Math.ceil(total / limit);
    pageInfoSpan.textContent = `Página ${page} de ${totalPages}`;
    
    prevBtn.disabled = page <= 1;
    nextBtn.disabled = page >= totalPages;
    
    data.forEach(empresa => {
        const tr = document.createElement('tr');
        
        // Formatar CNPJ
        let cnpjFormatado = empresa.cnpj;
        if (cnpjFormatado && cnpjFormatado.length === 14) {
            cnpjFormatado = cnpjFormatado.replace(/^(\d{2})(\d{3})(\d{3})(\d{4})(\d{2})/, "$1.$2.$3/$4-$5");
        }
        
        const catClass = empresa.categoria ? empresa.categoria.toLowerCase() : 'outros';
        
        tr.innerHTML = `
            <td style="font-weight: 500;">${cnpjFormatado}</td>
            <td>${empresa.nome_fantasia || '<span style="color:var(--text-secondary)">Não Informado</span>'}</td>
            <td><span class="badge" style="background: rgba(255,255,255,0.1); color: #fff;">${empresa.uf}</span></td>
            <td><span class="badge-tag ${catClass}">${empresa.categoria}</span></td>
            <td style="color: var(--text-secondary); font-size: 0.85rem;">${empresa.cnae}</td>
        `;
        resultsBody.appendChild(tr);
    });
}

function renderError(msg) {
    resultsBody.innerHTML = `
        <tr class="empty-state">
            <td colspan="5">
                <div class="empty-content" style="color: #f85149;">
                    <i class="ph ph-x-circle"></i>
                    <p>${msg}</p>
                </div>
            </td>
        </tr>
    `;
    totalResultsSpan.textContent = "Erro";
}

function showLoader() {
    loader.classList.remove('hidden');
}

function hideLoader() {
    loader.classList.add('hidden');
}

// Inicializar com busca vazia só para mostrar o estado inicial ou fetch initial
// fetchData();
