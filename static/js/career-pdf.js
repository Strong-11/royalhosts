const pdfState = {};

if (typeof pdfjsLib !== 'undefined') {
  pdfjsLib.GlobalWorkerOptions.workerSrc = 'https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.4.120/pdf.worker.min.js';
}

async function loadPdf(url, docId) {
  if (typeof pdfjsLib === 'undefined') return;

  try {
    const loadingTask = pdfjsLib.getDocument(url);
    const pdf = await loadingTask.promise;

    pdfState[docId] = {
      pdfDoc: pdf,
      pageNum: 1,
      pageCount: pdf.numPages
    };

    const pageCountEl = document.getElementById(`page-count-${docId}`);
    if (pageCountEl) pageCountEl.textContent = pdf.numPages;

    await renderPage(docId);
  } catch (error) {
    console.error('Error loading PDF:', error);
    const canvas = document.getElementById(`pdf-canvas-${docId}`);
    if (canvas && canvas.parentElement) {
      canvas.parentElement.innerHTML = `
        <div class="career-unsupported-file">
          <i class="fas fa-exclamation-triangle fa-3x mb-3"></i>
          <p>Error loading PDF</p>
          <p class="small">Please download to view the document</p>
        </div>
      `;
    }
  }
}

async function renderPage(docId) {
  const state = pdfState[docId];
  if (!state) return;

  const page = await state.pdfDoc.getPage(state.pageNum);
  const canvas = document.getElementById(`pdf-canvas-${docId}`);
  if (!canvas) return;

  const ctx = canvas.getContext('2d');
  const viewport = page.getViewport({ scale: 1.5 });
  canvas.height = viewport.height;
  canvas.width = viewport.width;

  await page.render({
    canvasContext: ctx,
    viewport: viewport
  }).promise;

  const pageNumEl = document.getElementById(`page-num-${docId}`);
  if (pageNumEl) pageNumEl.textContent = state.pageNum;
}

function nextPage(docId) {
  const state = pdfState[docId];
  if (state && state.pageNum < state.pageCount) {
    state.pageNum++;
    renderPage(docId);
  }
}

function prevPage(docId) {
  const state = pdfState[docId];
  if (state && state.pageNum > 1) {
    state.pageNum--;
    renderPage(docId);
  }
}
