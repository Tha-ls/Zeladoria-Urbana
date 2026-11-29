function renderDashboardError(msg) {
  const safeMsg = esc(msg || 'Não foi possível carregar os indicadores do banco de dados.');
  $('dashTotal').textContent = '—';
  $('dashAnalysis').textContent = '—';
  $('dashResolved').textContent = '—';
  $('dashCategories').innerHTML = `<p class="muted">${safeMsg}</p>`;
}

async function updateDashboard() {
  if (!staff()) return;
  try {
    const d = await api('/dashboard');
    const total = Number(d?.total ?? 0);
    const porStatus = d?.por_status || {};
    const porCategoria = d?.por_categoria || {};

    $('dashTotal').textContent = total;
    $('dashAnalysis').textContent = porStatus['Em análise'] || 0;
    $('dashResolved').textContent = porStatus['Resolvida'] || 0;

    const entries = Object.entries(porCategoria);
    if (!entries.length) {
      $('dashCategories').innerHTML = '<p class="muted">Nenhuma categoria cadastrada no banco.</p>';
    } else if (total === 0) {
      $('dashCategories').innerHTML =
        '<p class="muted" style="margin-bottom:8px">Nenhuma ocorrência registrada ainda (todos os indicadores estão zerados).</p>' +
        entries.map(([k, v]) => `<p>${esc(k)}: <b>${v}</b></p>`).join('');
    } else {
      $('dashCategories').innerHTML = entries
        .map(([k, v]) => `<p>${esc(k)}: <b>${v}</b></p>`)
        .join('');
    }
  } catch (e) {
    renderDashboardError(e.message);
    throw e;
  }
}

function renderTeams() {
  const list = $('teamList');
  if (!list) return;
  if (!departments.length) {
    list.innerHTML = '<div class="card"><p class="muted">Nenhuma secretaria ou equipe cadastrada no banco.</p></div>';
    return;
  }
  list.innerHTML = departments
    .map(d => `<div class="card"><b>${esc(d.nome)}</b><br><small class="muted">Secretaria responsável cadastrada no SQLite</small></div>`)
    .join('');
}

async function updateReports() {
  if (!staff()) return;
  const periodMap = { week: 7, month: 30, year: 365 };
  const statusMap = { all: '', open: 'abertas', resolved: 'resolvidas' };

  const period = $('reportPeriod').value;
  const filter = $('reportStatus').value;
  const params = new URLSearchParams();
  if (periodMap[period]) params.set('dias', String(periodMap[period]));
  if (statusMap[filter]) params.set('status', statusMap[filter]);

  try {
    const query = params.toString() ? `?${params.toString()}` : '';
    const d = await api('/dashboard' + query);
    const total = Number(d?.total ?? 0);
    const porStatus = d?.por_status || {};
    const porCategoria = d?.por_categoria || {};

    const resolved = porStatus['Resolvida'] || 0;
    const pending = total - resolved;

    $('reportTotal').textContent = total;
    $('reportResolved').textContent = resolved;
    $('reportPending').textContent = Math.max(0, pending);
    $('reportSei').textContent = 'Fora do escopo';
    $('reportSeiNote').textContent = 'Sem integração externa SEI';
    $('reportResolvedNote').textContent = (total ? Math.round((resolved / total) * 100) : 0) + '% do total';

    const cats = Object.entries(porCategoria);
    const statuses = ['Aberta', 'Em análise', 'Em atendimento', 'Resolvida'].map(s => [s, porStatus[s] || 0]);

    for (const [id, items] of [['categoryChart', cats], ['statusChart', statuses]]) {
      if (!items.length) {
        $(id).innerHTML = '<p class="muted">Sem dados disponíveis para exibição.</p>';
        continue;
      }
      const max = Math.max(1, ...items.map(x => x[1]));
      $(id).innerHTML = items
        .map(([k, v]) => `<div class="bar-row"><span>${esc(k)}</span><div class="bar-track"><div class="bar-fill" style="width:${(v / max) * 100}%"></div></div><span class="bar-count">${v}</span></div>`)
        .join('');
    }

    if (!cats.length) {
      $('reportTableBody').innerHTML = '<tr><td colspan="3" class="muted">Nenhuma categoria encontrada para os filtros selecionados.</td></tr>';
    } else {
      $('reportTableBody').innerHTML = cats
        .map(([k, v]) => `<tr><td>${esc(k)}</td><td>${v}</td><td>${total ? Math.round((v / total) * 100) : 0}%</td></tr>`)
        .join('');
    }
  } catch (e) {
    $('reportTotal').textContent = '—';
    $('reportResolved').textContent = '—';
    $('reportPending').textContent = '—';
    $('categoryChart').innerHTML = `<p class="muted">${esc(e.message || 'Erro de conexão com a API.')}</p>`;
    $('statusChart').innerHTML = `<p class="muted">${esc(e.message || 'Erro de conexão com a API.')}</p>`;
    $('reportTableBody').innerHTML = `<tr><td colspan="3" class="muted">${esc(e.message || 'Erro ao carregar dados.')}</td></tr>`;
    throw e;
  }
}

function resetReports() {
  $('reportPeriod').value = 'month';
  $('reportStatus').value = 'all';
  run(updateReports);
}

function exportReportCSV() {
  if (!staff()) return;
  const periodLabel = $('reportPeriod').selectedOptions[0]?.textContent || 'Período';
  const statusLabel = $('reportStatus').selectedOptions[0]?.textContent || 'Todos';

  const tableRows = [...$('reportTableBody').querySelectorAll('tr')]
    .filter(tr => tr.children.length === 3)
    .map(tr => [...tr.children].map(td => td.textContent.trim()));

  if (!tableRows.length) {
    toast('Não há dados disponíveis para exportar.');
    return;
  }

  const rows = [
    ['Filtro de Período', periodLabel, ''],
    ['Filtro de Status', statusLabel, ''],
    ['Categoria', 'Solicitações', 'Percentual'],
    ...tableRows,
    ['Total', $('reportTotal').textContent.trim(), '100%']
  ];

  const safe = v => {
    v = String(v ?? '');
    if (/^[=+\-@\t\r]/.test(v)) v = "'" + v;
    return '"' + v.replace(/"/g, '""') + '"';
  };

  const csvContent = '\ufeff' + rows.map(r => r.map(safe).join(';')).join('\r\n');
  const url = URL.createObjectURL(new Blob([csvContent], { type: 'text/csv;charset=utf-8;' }));
  const a = document.createElement('a');
  a.href = url;
  a.download = `relatorio_zeladoria_${$('reportPeriod').value}_${$('reportStatus').value}.csv`;
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
  toast('Relatório CSV exportado conforme filtros ativos!');
}