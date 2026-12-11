    document.addEventListener('DOMContentLoaded', function() {
        const fieldIds = ['romaneio', 'nome_motorista', 'transportadora', 'inicio_carregamento', 'observacoes'];
        const itemCount = 18;
        const beforeEndItem = 13;
        const afterStartItem = 14;
        const afterEndItem = 18;
        const saveStep1Btn = document.getElementById('save-step1-btn');
        const clearBtn = document.getElementById('clear-btn');
        const msg = document.getElementById('save-msg');
        const modalChecklist = document.getElementById('modal-checklist-expedicao');
        const modalDetalhe = document.getElementById('modal-detalhe-checklist');
        const historicoBody = document.getElementById('historico-checklist-body');
        const detalheBody = document.getElementById('detalhe-checklist-body');
        let isDrawing = false;
        let historicoChecklistCache = [];
        let isSavingChecklist = false;
        let currentChecklistId = null;
        let isLiberacaoMode = false;
        let fotos = [];
        const canvasCtx = {};

        function notifyError(message) {
            if (!message) return;
            if (typeof showPopup === 'function') {
                showPopup(message, 'error', 'Erro');
                return;
            }
            alert(message);
        }

        function formatDateTime(value) {
            if (!value) return '—';
            const date = new Date(value);
            if (Number.isNaN(date.getTime())) return value;
            return date.toLocaleString('pt-BR');
        }

        function formatDateTimeForInput(value) {
            if (!value) return '';
            const date = new Date(value);
            if (Number.isNaN(date.getTime())) return value;
            const day = String(date.getDate()).padStart(2, '0');
            const month = String(date.getMonth() + 1).padStart(2, '0');
            const year = date.getFullYear();
            const hour = String(date.getHours()).padStart(2, '0');
            const minute = String(date.getMinutes()).padStart(2, '0');
            const second = String(date.getSeconds()).padStart(2, '0');
            return `${day}/${month}/${year} ${hour}:${minute}:${second}`;
        }

        function getNowForInput() {
            return formatDateTimeForInput(new Date().toISOString());
        }

        function isChecklistCompleted(item) {
            // Um checklist só está completo se foi liberado (etapa = 'final')
            if (item && item.etapa !== 'final') return false;
            
            const itens = item && item.itens ? item.itens : {};
            for (let index = 1; index <= afterEndItem; index += 1) {
                if (!itens[`item_${index}`]) return false;
            }
            return true;
        }

        function setChecklistMode(liberacaoMode) {
            isLiberacaoMode = Boolean(liberacaoMode);

            if (!modalChecklist) return;

            const title = modalChecklist.querySelector('.modal-header h3');
            const intro = document.getElementById('checklist-modal-intro');
            const dadosIniciaisSection = document.getElementById('dados-iniciais-section');
            const beforeSectionHeader = modalChecklist.querySelector('.checklist-section-before');
            const afterSectionHeader = modalChecklist.querySelector('.checklist-section-after');

            for (let index = 1; index <= beforeEndItem; index += 1) {
                const radio = document.querySelector(`input[name="item_${index}"]`);
                const row = radio ? radio.closest('tr') : null;
                if (row) row.style.display = isLiberacaoMode ? 'none' : '';
            }

            for (let index = afterStartItem; index <= afterEndItem; index += 1) {
                const radio = document.querySelector(`input[name="item_${index}"]`);
                const row = radio ? radio.closest('tr') : null;
                if (row) row.style.display = isLiberacaoMode ? '' : 'none';
            }

            if (beforeSectionHeader) beforeSectionHeader.style.display = isLiberacaoMode ? 'none' : '';
            if (afterSectionHeader) afterSectionHeader.style.display = isLiberacaoMode ? '' : 'none';
            if (dadosIniciaisSection) dadosIniciaisSection.style.display = isLiberacaoMode ? 'none' : '';

            const parte2Extras = document.getElementById('liberacao-parte2-extras');
            if (parte2Extras) {
                parte2Extras.style.display = isLiberacaoMode ? 'block' : 'none';
            }

            if (title) {
                title.textContent = isLiberacaoMode
                    ? 'Checklist de Expedição - Parte 2 (Liberação)'
                    : 'Checklist de Expedição';
            }

            if (intro) {
                intro.textContent = isLiberacaoMode
                    ? 'Finalize a liberação do caminhão para concluir o checklist.'
                    : 'Preencha os dados do motorista e marque os itens do checklist.';
            }

            if (saveStep1Btn) {
                saveStep1Btn.textContent = isLiberacaoMode ? 'Finalizar liberação' : 'Salvar';
            }

            if (isLiberacaoMode && afterSectionHeader) {
                setTimeout(() => {
                    afterSectionHeader.scrollIntoView({ behavior: 'smooth', block: 'center' });
                }, 120);
            }
        }

        function applyChecklistToForm(item) {
            if (!item) return;

            currentChecklistId = item.id || null;

            const romaneio = document.getElementById('romaneio');
            const nomeMotorista = document.getElementById('nome_motorista');
            const transportadora = document.getElementById('transportadora');
            const inicioCarregamento = document.getElementById('inicio_carregamento');
            const observacoes = document.getElementById('observacoes');
            const romaneioValue = (item.romaneio || (item.itens && item.itens.romaneio) || '').toString();

            if (romaneio) romaneio.value = romaneioValue;
            if (nomeMotorista) nomeMotorista.value = item.motorista_nome || '';
            if (transportadora) transportadora.value = item.transportadora || '';
            if (inicioCarregamento) inicioCarregamento.value = formatDateTimeForInput(item.inicio_carregamento);
            if (observacoes) observacoes.value = item.observacoes || '';

            const itemFotos = item.itens && (item.itens.fotos || item.itens.foto);
            fotos = Array.isArray(itemFotos) ? itemFotos : (itemFotos ? [itemFotos] : []);
            renderFotos();

            for (let index = 1; index <= itemCount; index += 1) {
                const itemName = `item_${index}`;
                document.querySelectorAll(`input[name="${itemName}"]`).forEach(el => { el.checked = false; });
                const value = item.itens && item.itens[itemName];
                if (value) {
                    const radio = document.querySelector(`input[name="${itemName}"][value="${value}"]`);
                    if (radio) radio.checked = true;
                }
            }

            refreshFlowState();
        }

        function normalizeTransportadora(value) {
            if (!value) return '—';
            return String(value)
                .replace(/-/g, ' ')
                .replace(/\b\w/g, letter => letter.toUpperCase());
        }

        function renderHistorico(items) {
            if (!historicoBody) return;
            historicoChecklistCache = Array.isArray(items) ? items : [];

            if (!historicoChecklistCache.length) {
                historicoBody.innerHTML = '<tr><td colspan="5" style="text-align:center; padding: 18px; color: var(--text-secondary);">Nenhum lançamento encontrado.</td></tr>';
                return;
            }

            historicoBody.innerHTML = historicoChecklistCache.map((item, index) => {
                const completed = isChecklistCompleted(item);
                const actionButton = completed
                    ? `<button type="button" class="btn btn-primary" onclick="abrirDetalheChecklistExpedicaoPorIndice(${index})">Ver detalhes</button>`
                    : `<button type="button" class="btn btn-secondary" onclick="liberarCaminhaoPorIndice(${index})">Liberar caminhão</button>`;
                return `
                <tr>
                    <td>${formatDateTime(item.criado_em)}</td>
                    <td>${item.motorista_nome || '—'}</td>
                    <td>${normalizeTransportadora(item.transportadora)}</td>
                    <td>${formatDateTime(item.inicio_carregamento)}</td>
                    <td>${actionButton}</td>
                </tr>
            `;
            }).join('');
        }

        function carregarHistorico() {
            if (!historicoBody) return Promise.resolve();
            historicoBody.innerHTML = '<tr><td colspan="5" style="text-align:center; padding: 18px; color: var(--text-secondary);">Carregando histórico...</td></tr>';

            return fetch('/api/expedicao/checklist?limit=50')
                .then(response => response.json())
                .then(resp => {
                    console.log('Histórico carregado:', resp);
                    if (resp && resp.success) {
                        renderHistorico(resp.data || []);
                    } else {
                        historicoBody.innerHTML = '<tr><td colspan="5" style="text-align:center; padding: 18px; color: var(--text-secondary);">Não foi possível carregar o histórico.</td></tr>';
                    }
                })
                .catch(err => {
                    console.error('Erro ao carregar histórico:', err);
                    historicoBody.innerHTML = '<tr><td colspan="5" style="text-align:center; padding: 18px; color: var(--text-secondary);">Erro ao carregar o histórico.</td></tr>';
                });
        }

        function renderDetalhe(item) {
            if (!detalheBody || !item) return;

            const itens = item.itens || {};
            const linhas = Object.keys(itens).sort((a, b) => Number(a.split('_')[1]) - Number(b.split('_')[1]))
                .map(chave => `<tr><td>${chave.replace('item_', '')}</td><td>${itens[chave] || '—'}</td></tr>`).join('');

            detalheBody.innerHTML = `
                <div class="form-grid" style="margin-bottom: 18px;">
                    <div class="form-group"><label>Romaneio</label><input type="text" value="${item.romaneio || (item.itens && item.itens.romaneio) || '—'}" readonly></div>
                    <div class="form-group"><label>Motorista</label><input type="text" value="${item.motorista_nome || '—'}" readonly></div>
                    <div class="form-group"><label>Transportadora</label><input type="text" value="${normalizeTransportadora(item.transportadora)}" readonly></div>
                </div>
                <div class="form-grid" style="margin-bottom: 18px;">
                    <div class="form-group"><label>Início do carregamento</label><input type="text" value="${formatDateTime(item.inicio_carregamento)}" readonly></div>
                </div>
                <div class="responsibility-box" style="margin-top: 0;">
                    <strong>Observações</strong>
                    <p>${item.observacoes || '—'}</p>
                </div>
                <div class="table-responsive" style="margin-top: 18px;">
                    <table class="table checklist-table">
                        <thead><tr><th>Item</th><th>Resposta</th></tr></thead>
                        <tbody>${linhas || '<tr><td colspan="2">Sem itens registrados.</td></tr>'}</tbody>
                    </table>
                </div>
            `;
        }

        window.abrirHistoricoChecklistExpedicao = function() {
            const historicoSection = document.getElementById('historico-checklist-section');
            if (historicoSection) {
                historicoSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
            }
            carregarHistorico().then(() => {
                window.exibirPendentes();
            });
        };

        window.abrirDetalheChecklistExpedicao = function(item) {
            if (!modalDetalhe) return;
            renderDetalhe(item);
            modalDetalhe.classList.add('active');
            modalDetalhe.setAttribute('aria-hidden', 'false');
            document.body.style.overflow = 'hidden';
        };

        window.abrirDetalheChecklistExpedicaoPorIndice = function(index) {
            const item = historicoChecklistCache[index];
            if (!item) return;
            window.abrirDetalheChecklistExpedicao(item);
        };

        window.liberarCaminhaoPorIndice = function(index) {
            const item = historicoChecklistCache[index];
            if (!item) return;
            applyChecklistToForm(item);
            setChecklistMode(true);
            window.abrirChecklistExpedicao();
        };

        /* Fechar modal de detalhe ao clicar fora ou pressionar Esc */
        window.fecharDetalheChecklistExpedicao = function() {
            if (!modalDetalhe) return;
            modalDetalhe.classList.remove('active');
            modalDetalhe.setAttribute('aria-hidden', 'true');
            document.body.style.overflow = '';
        };

        [modalDetalhe].forEach(modal => {
            if (!modal) return;
            modal.addEventListener('click', (event) => {
                if (event.target === modal) {
                    window.fecharDetalheChecklistExpedicao();
                }
            });
        });

        window.abrirChecklistExpedicao = function() {
            if (!modalChecklist) return;
            modalChecklist.classList.add('active');
            modalChecklist.setAttribute('aria-hidden', 'false');
            document.body.style.overflow = 'hidden';
            refreshFlowState();
        };

        window.abrirLiberarCaminhao = function() {
            const incompleto = historicoChecklistCache.findIndex(item => !isChecklistCompleted(item));
            if (incompleto !== -1) {
                window.liberarCaminhaoPorIndice(incompleto);
                return;
            }
            // Se cache ainda vazio, tenta carregar e abrir
            if (!historicoChecklistCache.length) {
                carregarHistorico().then(() => {
                    const idx = historicoChecklistCache.findIndex(item => !isChecklistCompleted(item));
                    if (idx !== -1) {
                        window.liberarCaminhaoPorIndice(idx);
                    } else {
                        notifyError('Nenhum caminhão pendente de liberação encontrado.');
                    }
                });
                return;
            }
            notifyError('Nenhum caminhão pendente de liberação encontrado.');
        };

        window.exibirPendentes = function() {
            const box = document.getElementById('pendentes-box');
            const tbody = document.getElementById('pendentes-tbody');
            
            console.log('exibirPendentes chamado', { box, tbody, cache: historicoChecklistCache.length });
            
            if (!box) {
                console.error('pendentes-box não encontrado no DOM');
                return;
            }
            if (!tbody) {
                console.error('pendentes-tbody não encontrado no DOM');
                return;
            }

            const pendentes = historicoChecklistCache.filter(item => !isChecklistCompleted(item));
            console.log('Pendentes encontrados:', pendentes.length);
            
            if (!pendentes.length) {
                console.log('Nenhum pendente, ocultando box');
                tbody.innerHTML = '<tr><td colspan="4" style="text-align:center; padding: 18px; color: var(--text-secondary);">Nenhum caminhão pendente.</td></tr>';
                box.classList.remove('active');
                return;
            }

            const html = pendentes.map((item, index) => {
                const idx = historicoChecklistCache.indexOf(item);
                return `
                <tr>
                    <td>${item.romaneio || (item.itens && item.itens.romaneio) || '—'}</td>
                    <td>${item.motorista_nome || '—'}</td>
                    <td>${normalizeTransportadora(item.transportadora)}</td>
                    <td><button type="button" class="btn btn-primary" onclick="window.liberarCaminhaoPorIndice(${idx})">Abrir</button></td>
                </tr>
            `;
            }).join('');

            tbody.innerHTML = html;
            box.classList.add('active');
            console.log('Box de pendentes exibido com', pendentes.length, 'itens');

            // Auto-scroll para o box
            setTimeout(() => {
                box.scrollIntoView({ behavior: 'smooth', block: 'start' });
            }, 200);
        };

        window.abrirNovoChecklistExpedicao = function() {
            clearAll();
            const inicioCarregamento = document.getElementById('inicio_carregamento');
            if (inicioCarregamento) {
                inicioCarregamento.value = getNowForInput();
            }
            setChecklistMode(false);
            window.abrirChecklistExpedicao();
        };

        window.fecharChecklistExpedicao = function() {
            if (!modalChecklist) return;
            modalChecklist.classList.remove('active');
            modalChecklist.setAttribute('aria-hidden', 'true');
            document.body.style.overflow = '';
        };

        if (modalChecklist) {
            modalChecklist.addEventListener('click', (event) => {
                if (event.target === modalChecklist) {
                    window.fecharChecklistExpedicao();
                }
            });
        }

        document.addEventListener('keydown', (event) => {
            if (event.key === 'Escape') {
                if (modalDetalhe && modalDetalhe.classList.contains('active')) {
                    window.fecharDetalheChecklistExpedicao();
                    return;
                }
                if (modalChecklist && modalChecklist.classList.contains('active')) {
                    window.fecharChecklistExpedicao();
                }
            }
        });

        function getStoredData() {
            try {
                return JSON.parse(localStorage.getItem('expedicao_checklist') || '{}');
            } catch (error) {
                return {};
            }
        }

        function load() {
            const data = getStoredData();

            fieldIds.forEach(id => {
                const el = document.getElementById(id);
                if (el && Object.prototype.hasOwnProperty.call(data, id)) {
                    el.value = data[id] || '';
                }
            });

            for (let index = 1; index <= itemCount; index += 1) {
                const itemName = `item_${index}`;
                const value = data.items && data.items[itemName];
                if (value) {
                    const radio = document.querySelector(`input[name="${itemName}"][value="${value}"]`);
                    if (radio) radio.checked = true;
                }
            }

            fotos = Array.isArray(data.fotos) ? data.fotos : (data.foto ? [data.foto] : []);
            renderFotos();
        }

        function gatherItems() {
            const items = {};
            for (let index = 1; index <= itemCount; index += 1) {
                const itemName = `item_${index}`;
                const checked = document.querySelector(`input[name="${itemName}"]:checked`);
                items[itemName] = checked ? checked.value : '';
            }
            return items;
        }

        function validateRequiredFields() {
            if (isLiberacaoMode) {
                return '';
            }

            const romaneio = document.getElementById('romaneio');
            const nomeMotorista = document.getElementById('nome_motorista');
            const transportadora = document.getElementById('transportadora');
            const inicioCarregamento = document.getElementById('inicio_carregamento');

            if (!romaneio || !romaneio.value.trim()) {
                return 'Informe o romaneio.';
            }

            if (!nomeMotorista || !nomeMotorista.value.trim()) {
                return 'Informe o nome do motorista.';
            }

            if (!transportadora || !transportadora.value.trim()) {
                return 'Selecione a transportadora.';
            }

            if (!inicioCarregamento || !inicioCarregamento.value.trim()) {
                return 'Informe o início do carregamento.';
            }

            return '';
        }

        function isRangeFullyAnswered(start, end) {
            for (let index = start; index <= end; index += 1) {
                const checked = document.querySelector(`input[name="item_${index}"]:checked`);
                if (!checked) return false;
            }
            return true;
        }

        function refreshFlowState() {
            const stageCompleted = isLiberacaoMode
                ? isRangeFullyAnswered(afterStartItem, afterEndItem)
                : isRangeFullyAnswered(1, beforeEndItem);

            if (!stageCompleted) {
                msg.textContent = '';
                msg.style.display = 'none';
                return;
            }

            msg.textContent = '';
            msg.style.display = 'none';
        }

        // ==================== FUNÇÕES DE FOTO ====================
        function renderFotos() {
            const galeria = document.getElementById('foto-galeria');
            const placeholder = document.getElementById('foto-placeholder');
            const acoes = document.getElementById('foto-acoes');
            if (!galeria || !placeholder || !acoes) return;

            galeria.innerHTML = fotos.map((foto, index) => `
                <div class="foto-item">
                    <img class="foto-img" src="${foto}" alt="Foto do caminhão ${index + 1}">
                    <button type="button" class="foto-item-remover" title="Remover foto" onclick="event.stopPropagation(); removerFoto(${index})">
                        <i class="fas fa-times"></i>
                    </button>
                </div>
            `).join('');
            placeholder.style.display = fotos.length ? 'none' : 'flex';
            acoes.style.display = fotos.length ? 'flex' : 'none';
        }

        window.carregarFoto = function(input) {
            if (input.files && input.files.length) {
                Array.from(input.files).forEach(file => {
                    const reader = new FileReader();
                reader.onload = function(e) {
                        fotos.push(e.target.result);
                        renderFotos();
                };
                    reader.readAsDataURL(file);
                });
                input.value = '';
            }
        };

        window.removerFoto = function(index) {
            const fotoInput = document.getElementById('foto-input');
            if (typeof index === 'number') {
                fotos.splice(index, 1);
            } else {
                fotos = [];
            }
            if (fotoInput) fotoInput.value = '';
            renderFotos();
        };

        // ==================== CANVAS ASSINATURA ====================
        function setupCanvas(canvasId, boxId, placeholderId) {
            const canvas = document.getElementById(canvasId);
            if (!canvas) return;

            const box = document.getElementById(boxId);
            if (box) {
                canvas.width = box.clientWidth - 24 || 400;
            }
            canvas.height = 150;

            const ctx = canvas.getContext('2d');
            ctx.lineWidth = 2.5;
            ctx.lineCap = 'round';
            ctx.lineJoin = 'round';
            ctx.strokeStyle = '#1a1a2e';
            canvasCtx[canvasId] = ctx;

            const placeholder = document.getElementById(placeholderId);

            function esconderPlaceholder() {
                if (placeholder) placeholder.style.display = 'none';
                const box = document.getElementById(boxId);
                if (box) box.classList.add('preenchido');
            }

            // Mouse
            canvas.addEventListener('mousedown', (e) => {
                isDrawing = true;
                const r = canvas.getBoundingClientRect();
                const scaleX = canvas.width / r.width;
                const scaleY = canvas.height / r.height;
                ctx.beginPath();
                ctx.moveTo((e.clientX - r.left) * scaleX, (e.clientY - r.top) * scaleY);
                esconderPlaceholder();
            });

            canvas.addEventListener('mousemove', (e) => {
                if (!isDrawing) return;
                const r = canvas.getBoundingClientRect();
                const scaleX = canvas.width / r.width;
                const scaleY = canvas.height / r.height;
                ctx.lineTo((e.clientX - r.left) * scaleX, (e.clientY - r.top) * scaleY);
                ctx.stroke();
            });

            canvas.addEventListener('mouseup', () => { isDrawing = false; });
            canvas.addEventListener('mouseleave', () => { isDrawing = false; });

            // Touch
            canvas.addEventListener('touchstart', (e) => {
                e.preventDefault();
                isDrawing = true;
                const r = canvas.getBoundingClientRect();
                const scaleX = canvas.width / r.width;
                const scaleY = canvas.height / r.height;
                const t = e.touches[0];
                ctx.beginPath();
                ctx.moveTo((t.clientX - r.left) * scaleX, (t.clientY - r.top) * scaleY);
                esconderPlaceholder();
            }, { passive: false });

            canvas.addEventListener('touchmove', (e) => {
                e.preventDefault();
                if (!isDrawing) return;
                const r = canvas.getBoundingClientRect();
                const scaleX = canvas.width / r.width;
                const scaleY = canvas.height / r.height;
                const t = e.touches[0];
                ctx.lineTo((t.clientX - r.left) * scaleX, (t.clientY - r.top) * scaleY);
                ctx.stroke();
            }, { passive: false });

            canvas.addEventListener('touchend', () => { isDrawing = false; });
        }

        window.limparAssinatura = function(canvasId, placeholderId, boxId) {
            const canvas = document.getElementById(canvasId);
            if (!canvas) return;
            const ctx = canvas.getContext('2d');
            if (!ctx) return;
            ctx.clearRect(0, 0, canvas.width, canvas.height);

            const placeholder = document.getElementById(placeholderId);
            if (placeholder) placeholder.style.display = 'block';
            const box = document.getElementById(boxId);
            if (box) box.classList.remove('preenchido');
        };

        function save() {
            if (isSavingChecklist) {
                return Promise.resolve(false);
            }

            const requiredError = validateRequiredFields();
            if (requiredError) {
                msg.textContent = '';
                msg.style.display = 'none';
                notifyError(requiredError);
                return Promise.resolve(false);
            }

            const beforeCompleted = isRangeFullyAnswered(1, beforeEndItem);
            const afterCompleted = isRangeFullyAnswered(afterStartItem, afterEndItem);
            const stageCompleted = isLiberacaoMode ? afterCompleted : beforeCompleted;

            if (!stageCompleted) {
                msg.textContent = '';
                msg.style.display = 'none';
                notifyError(isLiberacaoMode
                    ? 'Não é possível finalizar: complete todos os itens de 14 a 18 (Após o carregamento).'
                    : 'Não é possível salvar: complete todos os itens de 1 a 13 (Antes do carregamento).');
                return Promise.resolve(false);
            }

            const data = {};
            fieldIds.forEach(id => {
                const el = document.getElementById(id);
                data[id] = el ? el.value.trim() : '';
            });
            data.items = gatherItems();
            data.items.romaneio = data.romaneio;
            data.fotos = fotos.slice();
            data.items.fotos = data.fotos;

            // Capturar canvas das assinaturas
            const canvasMotorista = document.getElementById('canvas-motorista');
            const canvasSupervisor = document.getElementById('canvas-supervisor');
            if (canvasMotorista && canvasMotorista.toDataURL().includes('data:image')) {
                data.assinatura_motorista = canvasMotorista.toDataURL('image/png');
            }
            if (canvasSupervisor && canvasSupervisor.toDataURL().includes('data:image')) {
                data.assinatura_supervisor = canvasSupervisor.toDataURL('image/png');
            }

            localStorage.setItem('expedicao_checklist', JSON.stringify(data));

            // Determine o estágio: primeira salvação = 'primeira', atualizações = 'final'
            const isFirstSave = !currentChecklistId;
            const etapa = isLiberacaoMode ? 'final' : (isFirstSave ? 'primeira' : 'final');
            
            const payload = {
                id: currentChecklistId,
                romaneio: data.romaneio,
                nome_motorista: data.nome_motorista,
                transportadora: data.transportadora,
                inicio_carregamento: data.inicio_carregamento,
                observacoes: data.observacoes,
                itens: data.items,
                assinatura_motorista: data.assinatura_motorista,
                assinatura_supervisor: data.assinatura_supervisor,
                fotos: data.fotos,
                etapa: etapa
            };

            isSavingChecklist = true;
            if (saveStep1Btn) {
                saveStep1Btn.disabled = true;
            }
            msg.textContent = 'Salvando checklist...';
            msg.style.display = 'inline-block';

            const method = currentChecklistId ? 'PUT' : 'POST';
            const url = currentChecklistId ? `/api/expedicao/checklist/${currentChecklistId}` : '/api/expedicao/checklist';

            return fetch(url, {
                method,
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            })
                .then(response => response.json())
                .then(resp => {
                    if (resp && resp.success) {
                        msg.textContent = 'Checklist salvo no servidor';
                        carregarHistorico();
                    } else {
                        msg.textContent = 'Checklist salvo localmente (servidor indisponível)';
                    }
                    msg.style.display = 'inline-block';
                    setTimeout(() => { msg.style.display = 'none'; }, 2500);
                    return true;
                })
                .catch(() => {
                    msg.textContent = 'Checklist salvo localmente (erro de rede)';
                    msg.style.display = 'inline-block';
                    setTimeout(() => { msg.style.display = 'none'; }, 2500);
                    return true;
                })
                .finally(() => {
                    isSavingChecklist = false;
                    if (saveStep1Btn) {
                        saveStep1Btn.disabled = false;
                    }
                });
        }

        async function saveStep1AndClose() {
            const beforeCompleted = isRangeFullyAnswered(1, beforeEndItem);
            const afterCompleted = isRangeFullyAnswered(afterStartItem, afterEndItem);
            const stageCompleted = isLiberacaoMode ? afterCompleted : beforeCompleted;

            if (!stageCompleted) {
                msg.textContent = '';
                msg.style.display = 'none';
                notifyError(isLiberacaoMode
                    ? 'Preencha os itens de 14 a 18 (Após o carregamento) para finalizar a liberação.'
                    : 'Preencha os itens de 1 a 13 (Antes do carregamento) para salvar.');
                return;
            }

            const saved = await save();
            if (saved !== false) {
                window.fecharChecklistExpedicao();
                if (isLiberacaoMode) {
                    setChecklistMode(false);
                    await carregarHistorico();
                    window.exibirPendentes();
                    return;
                }
                // NÃO zera currentChecklistId aqui - deixar para quando abre liberação
                // Carregar histórico e abrir primeiro pendente
                await carregarHistorico();
                const incompleto = historicoChecklistCache.findIndex(item => !isChecklistCompleted(item));
                if (incompleto !== -1) {
                    window.liberarCaminhaoPorIndice(incompleto);
                } else {
                    window.exibirPendentes();
                }
            }
        }

        window.salvarEtapa1ChecklistExpedicao = saveStep1AndClose;

        function clearAll() {
            fieldIds.forEach(id => {
                const el = document.getElementById(id);
                if (el) el.value = '';
            });
            for (let index = 1; index <= itemCount; index += 1) {
                document.querySelectorAll(`input[name="item_${index}"]`).forEach(el => { el.checked = false; });
            }

            // Limpar foto
            removerFoto();
            fotos = [];

            // Limpar assinaturas
            window.limparAssinatura('canvas-motorista', 'placeholder-assinatura-motorista', 'canvas-box-motorista');
            window.limparAssinatura('canvas-supervisor', 'placeholder-assinatura-supervisor', 'canvas-box-supervisor');

            localStorage.removeItem('expedicao_checklist');
            currentChecklistId = null;
            setChecklistMode(false);
            refreshFlowState();
        }

        // Inicializar canvas
        setupCanvas('canvas-motorista', 'canvas-box-motorista', 'placeholder-assinatura-motorista');
        setupCanvas('canvas-supervisor', 'canvas-box-supervisor', 'placeholder-assinatura-supervisor');

        for (let index = 1; index <= itemCount; index += 1) {
            const radios = document.querySelectorAll(`input[name="item_${index}"]`);
            radios.forEach(radio => radio.addEventListener('change', refreshFlowState));
        }

        clearBtn.addEventListener('click', clearAll);
        load();
        setChecklistMode(false);
        refreshFlowState();
        carregarHistorico().then(() => {
            window.exibirPendentes();
        });
    });
