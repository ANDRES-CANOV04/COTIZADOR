const questionsData = [
    {
        id: 1,
        title: "¿Cuál es el perfil principal del contribuyente en 2025?",
        options: [
            { label: "Asalariado / Pensionado único (Sin contabilidad)", pts: 0 },
            { label: "Rentista de Capital / Independiente / Servicios Profesionales", pts: 25 },
            { label: "Comerciante / Agricultor / Obligado a llevar Contabilidad", pts: 50 }
        ]
    },
    {
        id: 2,
        title: "Patrimonio Bruto a 31 de Diciembre de 2025 (UVT 2025: $49.799)",
        options: [
            { label: "Hasta $300 Millones COP (< ~6.024 UVT)", pts: 0 },
            { label: "Entre $300M y $1.000 Millones COP (~6.024 a 20.080 UVT)", pts: 20 },
            { label: "Entre $1.000M y $3.000 Millones COP (~20.080 a 60.240 UVT)", pts: 40 },
            { label: "Superior a $3.000 Millones COP (> 60.240 UVT — Patrimonio Alto/VIP)", pts: 65 }
        ]
    },
    {
        id: 3,
        title: "Ingresos Brutos Anuales del Año Gravable 2025",
        options: [
            { label: "Hasta 1.400 UVT (< ~$69,7 Millones COP)", pts: 0 },
            { label: "Entre 1.400 y 4.500 UVT (~$69,7M - $224,1M COP)", pts: 15 },
            { label: "Entre 4.500 y 10.000 UVT (~$224,1M - $498M COP)", pts: 35 },
            { label: "Superior a 10.000 UVT (> $498 Millones COP)", pts: 60 }
        ]
    },
    {
        id: 4,
        title: "¿Posee Activos en el Exterior (Formulario 160 AG 2025)?",
        options: [
            { label: "No posee bienes ni cuentas bancarias fuera de Colombia", pts: 0 },
            { label: "Sí posee activos en el exterior (requiere Formulario 160 DIAN)", pts: 40 }
        ]
    },
    {
        id: 5,
        title: "Venta de Activos Fijos o Ganancias Ocasionales en el año 2025",
        options: [
            { label: "Sin venta de inmuebles ni vehículos en 2025", pts: 0 },
            { label: "Venta de 1 bien inmueble o vehículo", pts: 20 },
            { label: "Múltiples ventas de inmuebles, herencias o adjudicaciones notariales", pts: 40 }
        ]
    },
    {
        id: 6,
        title: "Ingresos por Dividendos, Criptoactivos o Acciones Bursátiles",
        options: [
            { label: "No maneja dividendos ni inversiones de alto riesgo/cripto", pts: 0 },
            { label: "Sí percibe dividendos, opera en bolsa o maneja criptoactivos (Binance, P2P)", pts: 30 }
        ]
    },
    {
        id: 7,
        title: "Volumen de Certificados y Extractos Bancarios 2025",
        options: [
            { label: "Entre 1 y 5 certificados estándar", pts: 0 },
            { label: "Entre 6 y 15 certificados de retención y bancos", pts: 15 },
            { label: "Más de 15 certificados o extractos detallados mes a mes", pts: 30 }
        ]
    },
    {
        id: 8,
        title: "Deducciones y Beneficios Tributarios Especiales AG 2025",
        options: [
            { label: "Deducciones estándar (Dependientes sencillos / Salud básica)", pts: 0 },
            { label: "Deducciones avanzadas (AFC, FVP, Prepagada, Intereses, Costos con soporte electrónico)", pts: 20 }
        ]
    },
    {
        id: 9,
        title: "Estado de la Declaración en Calendario DIAN 2026",
        options: [
            { label: "Declaración en fechas ordinarias 2026 (A tiempo)", pts: 0 },
            { label: "Extemporánea (Requiere liquidación de sanción e intereses art. 641 ET)", pts: 30 },
            { label: "Corrección de año anterior / Respuesta a Emplazamiento DIAN (art. 644 ET)", pts: 50 }
        ]
    },
    {
        id: 10,
        title: "Número de Cédulas Tributarias Afectadas en Formulario 210",
        options: [
            { label: "1 Cédula (Solo Rentas de Trabajo o Pensiones)", pts: 0 },
            { label: "2 Cédulas (Trabajo + Capital o No Laborales)", pts: 20 },
            { label: "3 o más Cédulas + Dividendos + Ganancia Ocasional", pts: 45 }
        ]
    }
];

// App State
let currentStep = 1;
let isWizardMode = true;
let userAnswers = {};
let customFixedPrice = null; // User override if edited

// Initialize default selections
questionsData.forEach(q => {
    userAnswers[`q${q.id}`] = 0;
});

document.addEventListener('DOMContentLoaded', () => {
    loadSavedState();
    renderApp();
});

function renderApp() {
    const container = document.getElementById('wizardContainer');
    const progressBar = document.getElementById('progressBarFill');
    const stepLabel = document.getElementById('stepProgressLabel');

    if (!container) return;

    if (isWizardMode) {
        const q = questionsData[currentStep - 1];
        const selectedVal = userAnswers[`q${q.id}`];

        let optionsHtml = q.options.map((opt) => {
            const isSelected = selectedVal === opt.pts;
            return `
                <div class="option-touch-item ${isSelected ? 'selected' : ''}" onclick="selectOption(${q.id}, ${opt.pts})">
                    <div class="option-radio"></div>
                    <div class="option-text">${opt.label}</div>
                    <span class="option-pts-badge">+${opt.pts} pts</span>
                </div>
            `;
        }).join('');

        container.innerHTML = `
            <div class="question-wizard-card">
                <div class="q-badge">Criterio ${q.id} de 10</div>
                <div class="q-title">${q.title}</div>
                <div class="options-group">
                    ${optionsHtml}
                </div>
                <div class="wizard-nav-btns">
                    ${currentStep > 1 ? `<button class="btn-nav btn-prev" onclick="prevStep()">← Anterior</button>` : ''}
                    ${currentStep < 10 ? `<button class="btn-nav btn-next" onclick="nextStep()">Siguiente →</button>` : `<button class="btn-nav btn-next" style="background: linear-gradient(135deg, #10b981, #059669);" onclick="finishWizard()">Ver Resumen ✓</button>`}
                </div>
            </div>
        `;

        if (progressBar) progressBar.style.width = `${(currentStep / 10) * 100}%`;
        if (stepLabel) stepLabel.innerText = `Paso ${currentStep} de 10`;

    } else {
        let listHtml = questionsData.map(q => {
            const selectedVal = userAnswers[`q${q.id}`];
            let optionsHtml = q.options.map(opt => {
                const isSelected = selectedVal === opt.pts;
                return `
                    <div class="option-touch-item ${isSelected ? 'selected' : ''}" onclick="selectOption(${q.id}, ${opt.pts})">
                        <div class="option-radio"></div>
                        <div class="option-text">${opt.label}</div>
                        <span class="option-pts-badge">+${opt.pts} pts</span>
                    </div>
                `;
            }).join('');

            return `
                <div class="question-wizard-card">
                    <div class="q-badge">Criterio ${q.id}</div>
                    <div class="q-title">${q.title}</div>
                    <div class="options-group">${optionsHtml}</div>
                </div>
            `;
        }).join('');

        container.innerHTML = `<div class="mode-list-view">${listHtml}</div>`;
        if (progressBar) progressBar.style.width = '100%';
        if (stepLabel) stepLabel.innerText = `Vista Completa (10 de 10)`;
    }

    calculateTotal();
}

function selectOption(qId, pts) {
    userAnswers[`q${qId}`] = pts;
    customFixedPrice = null; // reset custom override when options change
    saveState();
    renderApp();
}

function nextStep() {
    if (currentStep < 10) {
        currentStep++;
        renderApp();
        window.scrollTo({ top: 0, behavior: 'smooth' });
    }
}

function prevStep() {
    if (currentStep > 1) {
        currentStep--;
        renderApp();
        window.scrollTo({ top: 0, behavior: 'smooth' });
    }
}

function finishWizard() {
    alert("¡Diagnóstico AG 2025 completado! El honorario fijo final se ha calculado en la barra inferior.");
}

function toggleViewMode() {
    isWizardMode = !isWizardMode;
    const btn = document.getElementById('viewModeBtn');
    if (btn) {
        btn.innerText = isWizardMode ? '📱 Modo Lista' : '🎯 Modo Paso a Paso';
    }
    renderApp();
}

function formatCOP(num) {
    return '$' + Math.round(num).toLocaleString('es-CO') + ' COP';
}

function calculateTotal() {
    let totalPts = 0;
    Object.values(userAnswers).forEach(pts => {
        totalPts += pts;
    });

    let calculatedFixed = 350000;
    let levelText = `Puntaje: ${totalPts} pts | `;

    if (totalPts <= 35) {
        calculatedFixed = 350000 + (totalPts * 3800);
        levelText += "Nivel I: Básico";
    } else if (totalPts <= 85) {
        calculatedFixed = 490000 + ((totalPts - 35) * 7800);
        levelText += "Nivel II: Intermedio";
    } else if (totalPts <= 150) {
        calculatedFixed = 900000 + ((totalPts - 85) * 11500);
        levelText += "Nivel III: Avanzado";
    } else if (totalPts <= 230) {
        calculatedFixed = 1700000 + ((totalPts - 150) * 17500);
        levelText += "Nivel IV: Complejo";
    } else {
        calculatedFixed = 3200000 + ((totalPts - 230) * 25000);
        levelText += "Nivel V: VIP / Especializado";
    }

    let finalVal = customFixedPrice !== null ? customFixedPrice : calculatedFixed;
    let priceText = formatCOP(finalVal);

    const priceEl = document.getElementById('sheetPriceVal');
    const badgeEl = document.getElementById('sheetBadge');

    if (priceEl) priceEl.innerText = priceText;
    if (badgeEl) badgeEl.innerText = levelText;
}

function getSelectedDetails() {
    return questionsData.map(q => {
        const pts = userAnswers[`q${q.id}`];
        const opt = q.options.find(o => o.pts === pts);
        return {
            id: q.id,
            criterion: q.title,
            option: opt ? opt.label : '',
            pts: pts
        };
    });
}

// Generate & Download Custom PDF from Server API (Direct Binary Download for Mobile & Desktop)
async function generateAndDownloadPDF() {
    const clientName = document.getElementById('clientNameInput')?.value.trim() || 'Cliente';
    const clientId = document.getElementById('clientIdInput')?.value.trim() || '';
    const advisorName = document.getElementById('advisorNameInput')?.value.trim() || '';
    const advisorPhone = document.getElementById('advisorPhoneInput')?.value.trim() || '';
    const year = document.getElementById('yearInput')?.value || '2025';
    const fixedPrice = document.getElementById('sheetPriceVal')?.innerText || '$350.000 COP';
    const badgeText = document.getElementById('sheetBadge')?.innerText || '';
    
    let totalPts = 0;
    Object.values(userAnswers).forEach(p => totalPts += p);

    const payload = {
        clientName: clientName,
        clientId: clientId,
        advisorName: advisorName,
        advisorPhone: advisorPhone,
        year: year,
        fixedPrice: fixedPrice,
        totalPts: totalPts,
        levelName: badgeText.split('|')[1] ? badgeText.split('|')[1].trim() : 'Nivel I: Básico',
        selectedDetails: getSelectedDetails()
    };

    const btn = document.getElementById('btnDownloadPdf');

    try {
        if (btn) btn.innerText = "⏳ Generando...";

        const response = await fetch('/api/quote-pdf', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });

        if (response.ok) {
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            
            // Generate clean filename
            const cleanName = clientName.replace(/[^a-zA-Z0-9_\-]/g, '_');
            const fileName = `Cotizacion_Renta_AG${year}_${cleanName}.pdf`;

            // Trigger browser download on mobile/desktop
            const a = document.createElement('a');
            a.style.display = 'none';
            a.href = url;
            a.download = fileName;
            document.body.appendChild(a);
            a.click();
            
            setTimeout(() => {
                document.body.removeChild(a);
                window.URL.revokeObjectURL(url);
            }, 1000);
        } else {
            // Fallback to print
            window.print();
        }
    } catch(err) {
        console.error("PDF API error:", err);
        window.print();
    } finally {
        if (btn) btn.innerText = "🖨️ Guardar PDF";
    }
}

function openWhatsAppShare() {
    const clientName = document.getElementById('clientNameInput')?.value.trim() || 'Cliente';
    const clientId = document.getElementById('clientIdInput')?.value.trim() || '';
    const advisorName = document.getElementById('advisorNameInput')?.value.trim() || '';
    const advisorPhone = document.getElementById('advisorPhoneInput')?.value.trim() || '';
    const gravableYear = document.getElementById('yearInput')?.value || '2025';
    
    let totalPts = 0;
    Object.values(userAnswers).forEach(p => totalPts += p);

    let levelName = totalPts <= 35 ? "Nivel I (Básico)" :
                    totalPts <= 80 ? "Nivel II (Intermedio)" :
                    totalPts <= 130 ? "Nivel III (Avanzado)" :
                    totalPts <= 185 ? "Nivel IV (Complejo)" : "Nivel V (VIP/Especializado)";

    let priceText = document.getElementById('sheetPriceVal')?.innerText || "$350.000 COP";

    let message = `📌 *PROPUESTA DE SERVICIOS CONTABLES Y TRIBUTARIOS*\n` +
                  `*Declaración de Renta Persona Natural — AG ${gravableYear}*\n\n` +
                  `👤 *Cliente:* ${clientName}` + (clientId ? ` (C.C./NIT: ${clientId})\n` : `\n`) +
                  `📊 *Diagnóstico Tributario:* ${levelName} (${totalPts} Puntos)\n` +
                  `💵 *HONORARIO FIJO TOTAL ACORDADO:* *${priceText}*\n\n` +
                  `💳 *Esquema de Pago:* \n` +
                  `• 50% Anticipo a la recepción documental\n` +
                  `• 50% Saldo a la entrega del Formulario 210 y 490\n\n` +
                  `📋 *Alcance de los Servicios Incluidos:*\n` +
                  `• Diagnóstico tributario exógena DIAN 2025\n` +
                  `• Depuración de cédulas y deducciones de ley\n` +
                  `• Elaboración de Formulario 210 y Recibo 490\n` +
                  `• Firma digital y acompañamiento Muisca DIAN\n\n`;

    if (advisorName) {
        message += `👔 *Atendido por:* ${advisorName}` + (advisorPhone ? ` | Tel: ${advisorPhone}\n` : `\n`);
    }

    message += `_Cotización profesional personalizada._`;

    const textEl = document.getElementById('modalQuoteText');
    if (textEl) textEl.innerText = message;

    const modal = document.getElementById('whatsappModal');
    if (modal) modal.classList.add('active');
}

function closeModal() {
    const modal = document.getElementById('whatsappModal');
    if (modal) modal.classList.remove('active');
}

function sendWhatsAppDirect() {
    const text = document.getElementById('modalQuoteText')?.innerText || '';
    const encoded = encodeURIComponent(text);
    
    // Try mobile native API share if available, or direct WhatsApp link
    window.open(`https://api.whatsapp.com/send?text=${encoded}`, '_blank');
    closeModal();
}

function copyQuoteText() {
    const text = document.getElementById('modalQuoteText')?.innerText || '';
    if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(() => {
            alert("📋 ¡Texto de la cotización copiado al portapapeles con éxito!");
        }).catch(() => {
            fallbackCopyText(text);
        });
    } else {
        fallbackCopyText(text);
    }
}

function fallbackCopyText(text) {
    const textArea = document.createElement("textarea");
    textArea.value = text;
    document.body.appendChild(textArea);
    textArea.select();
    try {
        document.execCommand('copy');
        alert("📋 ¡Texto copiado al portapapeles!");
    } catch (err) {
        alert("Selecciona el texto en pantalla y presiona Copiar.");
    }
    document.body.removeChild(textArea);
}

function saveAdvisorInfo() {
    const advisorName = document.getElementById('advisorNameInput')?.value || '';
    const advisorPhone = document.getElementById('advisorPhoneInput')?.value || '';
    localStorage.setItem('renta_calc_advisor_name', advisorName);
    localStorage.setItem('renta_calc_advisor_phone', advisorPhone);
}

function saveState() {
    localStorage.setItem('renta_calc_answers_2026', JSON.stringify(userAnswers));
    const clientName = document.getElementById('clientNameInput')?.value || '';
    const clientId = document.getElementById('clientIdInput')?.value || '';
    const year = document.getElementById('yearInput')?.value || '2025';
    localStorage.setItem('renta_calc_client_name', clientName);
    localStorage.setItem('renta_calc_client_id', clientId);
    localStorage.setItem('renta_calc_year', year);
}

function loadSavedState() {
    const savedAnswers = localStorage.getItem('renta_calc_answers_2026');
    if (savedAnswers) {
        try { userAnswers = JSON.parse(savedAnswers); } catch(e){}
    }
    const savedName = localStorage.getItem('renta_calc_client_name');
    if (savedName && document.getElementById('clientNameInput')) {
        document.getElementById('clientNameInput').value = savedName;
    }
    const savedId = localStorage.getItem('renta_calc_client_id');
    if (savedId && document.getElementById('clientIdInput')) {
        document.getElementById('clientIdInput').value = savedId;
    }
    const savedYear = localStorage.getItem('renta_calc_year');
    if (savedYear && document.getElementById('yearInput')) {
        document.getElementById('yearInput').value = savedYear;
    }
    const savedAdvisorName = localStorage.getItem('renta_calc_advisor_name');
    if (savedAdvisorName && document.getElementById('advisorNameInput')) {
        document.getElementById('advisorNameInput').value = savedAdvisorName;
    }
    const savedAdvisorPhone = localStorage.getItem('renta_calc_advisor_phone');
    if (savedAdvisorPhone && document.getElementById('advisorPhoneInput')) {
        document.getElementById('advisorPhoneInput').value = savedAdvisorPhone;
    }
}
