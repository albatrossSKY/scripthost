// ScriptHost Web UI State Management
let scriptSchema = null;
let selectedFunction = null;
let activeTab = 'terminal';

// DOM Selectors
const scriptLabel = document.getElementById('script-label');
const functionList = document.getElementById('function-list');
const searchInput = document.getElementById('search-input');
const welcomeScreen = document.getElementById('welcome-screen');
const functionContainer = document.getElementById('function-container');
const functionTitle = document.getElementById('function-title');
const functionDesc = document.getElementById('function-desc');
const paramsForm = document.getElementById('params-form');
const paramsGrid = document.getElementById('params-grid');
const runBtn = document.getElementById('run-btn');
const runSpinner = document.getElementById('run-spinner');

const tabTerminalBtn = document.getElementById('tab-terminal-btn');
const tabResultBtn = document.getElementById('tab-result-btn');
const tabTerminal = document.getElementById('tab-terminal');
const tabResult = document.getElementById('tab-result');
const consoleOutput = document.getElementById('console-output');
const resultContent = document.getElementById('result-content');
const execTimeLabel = document.getElementById('exec-time-label');
const clearConsoleBtn = document.getElementById('clear-console-btn');

// Initialize application
document.addEventListener('DOMContentLoaded', async () => {
  setupTabs();
  setupConsole();
  setupSearch();
  await loadSchema();
});

// Setup tab navigation
function setupTabs() {
  tabTerminalBtn.addEventListener('click', () => switchTab('terminal'));
  tabResultBtn.addEventListener('click', () => switchTab('result'));
}

function switchTab(tab) {
  activeTab = tab;
  if (tab === 'terminal') {
    tabTerminalBtn.className = "py-3.5 text-sm font-semibold border-b-2 border-accent-purple text-white focus:outline-none transition duration-200";
    tabResultBtn.className = "py-3.5 text-sm font-semibold border-b-2 border-transparent text-slate-400 hover:text-slate-200 focus:outline-none transition duration-200";
    tabTerminal.classList.remove('hidden');
    tabResult.classList.add('hidden');
  } else {
    tabResultBtn.className = "py-3.5 text-sm font-semibold border-b-2 border-accent-purple text-white focus:outline-none transition duration-200";
    tabTerminalBtn.className = "py-3.5 text-sm font-semibold border-b-2 border-transparent text-slate-400 hover:text-slate-200 focus:outline-none transition duration-200";
    tabResult.classList.remove('hidden');
    tabTerminal.classList.add('hidden');
  }
}

// Setup console clear
function setupConsole() {
  clearConsoleBtn.addEventListener('click', () => {
    consoleOutput.innerHTML = '<span class="text-slate-500">// Console cleared.</span>';
  });
}

// Setup live function filtering
function setupSearch() {
  searchInput.addEventListener('input', (e) => {
    const query = e.target.value.toLowerCase();
    const items = functionList.querySelectorAll('.func-item');
    items.forEach(item => {
      const name = item.dataset.funcName.toLowerCase();
      if (name.includes(query)) {
        item.classList.remove('hidden');
      } else {
        item.classList.add('hidden');
      }
    });
  });
}

// Write to the terminal console
function logToConsole(text, type = 'info') {
  const span = document.createElement('span');
  let color = 'text-slate-300';
  if (type === 'success') color = 'text-emerald-400 font-semibold';
  if (type === 'error') color = 'text-rose-400 font-semibold';
  if (type === 'system') color = 'text-accent-cyan';
  if (type === 'stdout') color = 'text-slate-300';
  if (type === 'stderr') color = 'text-amber-500';
  
  span.className = `block ${color} whitespace-pre-wrap font-mono`;
  span.textContent = text;
  consoleOutput.appendChild(span);
  
  // Auto-scroll
  tabTerminal.scrollTop = tabTerminal.scrollHeight;
}

// Fetch schema from backend
async function loadSchema() {
  try {
    const res = await fetch('/api/schema');
    if (!res.ok) throw new Error('Failed to load script schema');
    scriptSchema = await res.json();
    
    scriptLabel.textContent = scriptSchema.script_name;
    renderSidebar(scriptSchema.functions);
    
    logToConsole(`⚡ Loaded script: ${scriptSchema.script_name}`, 'system');
    logToConsole(`⚡ Found ${scriptSchema.functions.length} public functions available.`, 'system');
  } catch (err) {
    logToConsole(`❌ Error loading schema: ${err.message}`, 'error');
    scriptLabel.textContent = 'connection failed';
    scriptLabel.className = 'text-xs text-rose-500 font-mono';
    functionList.innerHTML = `<div class="text-xs text-rose-400 p-3">Failed to load functions. Is server running?</div>`;
  }
}

// Render left-sidebar lists
function renderSidebar(functions) {
  functionList.innerHTML = '';
  if (functions.length === 0) {
    functionList.innerHTML = `<div class="text-xs text-slate-500 p-3 text-center">No public functions found.</div>`;
    return;
  }
  
  functions.forEach(func => {
    const button = document.createElement('button');
    button.className = "func-item w-full flex items-center justify-between p-3 rounded-xl hover:bg-slate-800/40 text-slate-300 hover:text-white transition-all text-left font-mono text-sm border border-transparent";
    button.dataset.funcName = func.name;
    
    // Highlight first parameter file widget for visual clue
    const hasFiles = func.parameters.some(p => p.type === 'file');
    
    button.innerHTML = `
      <div class="flex items-center space-x-2.5 truncate">
        <span class="text-xs">${hasFiles ? '📁' : '⚙️'}</span>
        <span class="truncate font-semibold">${func.name}</span>
      </div>
      <span class="text-[10px] text-slate-500 font-bold uppercase shrink-0 border border-slate-800 px-1.5 py-0.5 rounded bg-dark-950">POST</span>
    `;
    
    button.addEventListener('click', () => selectFunction(func));
    functionList.appendChild(button);
  });
}

// Selection handler
function selectFunction(func) {
  selectedFunction = func;
  
  // Highlight active button in sidebar
  const items = functionList.querySelectorAll('.func-item');
  items.forEach(item => {
    if (item.dataset.funcName === func.name) {
      item.classList.add('bg-accent-purple/10', 'border-accent-purple/30', 'text-white');
      item.classList.remove('hover:bg-slate-800/40');
    } else {
      item.classList.remove('bg-accent-purple/10', 'border-accent-purple/30', 'text-white');
      item.classList.add('hover:bg-slate-800/40');
    }
  });

  // Switch screens
  welcomeScreen.classList.add('hidden');
  functionContainer.classList.remove('hidden');
  
  // Set contents
  functionTitle.textContent = func.name;
  functionDesc.textContent = func.description || 'No function description provided.';
  
  renderFormFields(func.parameters);
}

// Dynamic form generation
function renderFormFields(parameters) {
  paramsGrid.innerHTML = '';
  
  if (parameters.length === 0) {
    paramsGrid.className = "flex justify-center p-4 border border-dashed border-slate-800 rounded-2xl w-full text-sm text-slate-500";
    paramsGrid.textContent = "This function does not accept any arguments.";
    return;
  }
  
  paramsGrid.className = "grid grid-cols-1 md:grid-cols-2 gap-5";
  
  parameters.forEach(param => {
    const wrapper = document.createElement('div');
    wrapper.className = "flex flex-col space-y-2";
    
    // Label
    const label = document.createElement('label');
    label.className = "text-xs font-semibold text-slate-300 font-mono flex items-center justify-between";
    
    const labelText = document.createElement('span');
    labelText.textContent = param.name;
    label.appendChild(labelText);
    
    const typeBadge = document.createElement('span');
    typeBadge.className = "text-[9px] font-bold text-slate-500 uppercase tracking-wide px-1.5 py-0.5 rounded bg-slate-900 border border-slate-800";
    typeBadge.textContent = param.type;
    label.appendChild(typeBadge);
    
    wrapper.appendChild(label);
    
    // Widget Creation
    let inputWidget = null;
    
    if (param.type === 'file') {
      inputWidget = createFileWidget(param);
    } else if (param.type === 'bool') {
      inputWidget = createBoolWidget(param);
    } else if (param.type === 'select') {
      inputWidget = createSelectWidget(param);
    } else if (param.type === 'int' || param.type === 'float') {
      inputWidget = createNumberWidget(param);
    } else {
      inputWidget = createTextWidget(param);
    }
    
    wrapper.appendChild(inputWidget);
    
    // Help / description text
    if (param.description) {
      const desc = document.createElement('p');
      desc.className = "text-[11px] text-slate-500 leading-normal";
      desc.textContent = param.description;
      wrapper.appendChild(desc);
    }
    
    paramsGrid.appendChild(wrapper);
  });
}

// -- Widget creators --

function createFileWidget(param) {
  const container = document.createElement('div');
  container.className = "file-drop-zone relative border-2 border-dashed border-slate-800 hover:border-accent-purple/50 bg-slate-900/20 hover:bg-slate-900/30 rounded-xl p-4 flex flex-col items-center justify-center cursor-pointer transition-all duration-200";
  
  const fileInput = document.createElement('input');
  fileInput.type = "file";
  fileInput.name = param.name;
  fileInput.required = param.required;
  fileInput.className = "hidden";
  
  const icon = document.createElement('span');
  icon.className = "text-xl mb-1";
  icon.textContent = "📤";
  
  const prompt = document.createElement('span');
  prompt.className = "text-xs text-slate-400 font-medium text-center";
  prompt.textContent = `Upload file${param.required ? ' (required)' : ''}`;
  
  const subPrompt = document.createElement('span');
  subPrompt.className = "text-[10px] text-slate-500 mt-0.5 text-center";
  subPrompt.textContent = "Drag & drop or click to browse";
  
  container.appendChild(fileInput);
  container.appendChild(icon);
  container.appendChild(prompt);
  container.appendChild(subPrompt);
  
  // Drag and drop events
  container.addEventListener('click', () => fileInput.click());
  
  fileInput.addEventListener('change', () => {
    if (fileInput.files.length > 0) {
      const file = fileInput.files[0];
      prompt.textContent = file.name;
      prompt.className = "text-xs text-accent-cyan font-bold truncate max-w-xs";
      subPrompt.textContent = `${(file.size / 1024).toFixed(1)} KB`;
      container.className = "file-drop-zone relative border-2 border-solid border-accent-cyan/30 bg-accent-cyan/5 rounded-xl p-4 flex flex-col items-center justify-center cursor-pointer transition-all duration-200";
    } else {
      prompt.textContent = `Upload file${param.required ? ' (required)' : ''}`;
      prompt.className = "text-xs text-slate-400 font-medium text-center";
      subPrompt.textContent = "Drag & drop or click to browse";
      container.className = "file-drop-zone relative border-2 border-dashed border-slate-800 hover:border-accent-purple/50 bg-slate-900/20 hover:bg-slate-900/30 rounded-xl p-4 flex flex-col items-center justify-center cursor-pointer transition-all duration-200";
    }
  });
  
  return container;
}

function createBoolWidget(param) {
  const container = document.createElement('div');
  container.className = "flex items-center py-2";
  
  const label = document.createElement('label');
  label.className = "relative inline-flex items-center cursor-pointer";
  
  const checkbox = document.createElement('input');
  checkbox.type = "checkbox";
  checkbox.name = param.name;
  checkbox.checked = param.default === true;
  checkbox.className = "sr-only peer";
  
  const switchBg = document.createElement('div');
  switchBg.className = "w-11 h-6 bg-slate-800 peer-focus:outline-none rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-slate-400 after:border-slate-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-accent-purple peer-checked:after:bg-white";
  
  const statusLabel = document.createElement('span');
  statusLabel.className = "ml-3 text-xs font-mono text-slate-400 select-none";
  statusLabel.textContent = checkbox.checked ? 'True' : 'False';
  
  checkbox.addEventListener('change', () => {
    statusLabel.textContent = checkbox.checked ? 'True' : 'False';
  });
  
  label.appendChild(checkbox);
  label.appendChild(switchBg);
  label.appendChild(statusLabel);
  container.appendChild(label);
  
  return container;
}

function createSelectWidget(param) {
  const select = document.createElement('select');
  select.name = param.name;
  select.required = param.required;
  select.className = "w-full bg-slate-900/60 border border-slate-800 rounded-xl px-4 py-3 text-sm text-slate-200 focus:outline-none focus:ring-2 focus:ring-accent-purple/50 focus:border-accent-purple transition duration-200 cursor-pointer";
  
  // Add placeholder if not required
  if (!param.required) {
    const placeholder = document.createElement('option');
    placeholder.value = "";
    placeholder.textContent = "-- Select Option (Default) --";
    select.appendChild(placeholder);
  }
  
  param.options.forEach(opt => {
    const option = document.createElement('option');
    option.value = opt;
    option.textContent = opt;
    if (opt === param.default) {
      option.selected = true;
    }
    select.appendChild(option);
  });
  
  return select;
}

function createNumberWidget(param) {
  const input = document.createElement('input');
  input.type = "number";
  input.name = param.name;
  input.required = param.required;
  input.step = param.type === 'float' ? 'any' : '1';
  input.placeholder = param.default !== null ? `Default: ${param.default}` : 'Enter number';
  if (param.default !== null) {
    input.value = param.default;
  }
  input.className = "w-full bg-slate-900/60 border border-slate-800 rounded-xl px-4 py-3 text-sm text-slate-200 focus:outline-none focus:ring-2 focus:ring-accent-purple/50 focus:border-accent-purple transition duration-200";
  
  return input;
}

function createTextWidget(param) {
  // If description suggests big text, make a textarea
  const isBigText = param.description && (param.description.toLowerCase().includes('text') || param.description.toLowerCase().includes('paragraph') || param.description.toLowerCase().includes('long'));
  
  if (isBigText) {
    const textarea = document.createElement('textarea');
    textarea.name = param.name;
    textarea.required = param.required;
    textarea.rows = 3;
    textarea.placeholder = param.default !== null ? `Default: ${param.default}` : 'Enter text';
    if (param.default !== null) {
      textarea.value = param.default;
    }
    textarea.className = "w-full bg-slate-900/60 border border-slate-800 rounded-xl px-4 py-3 text-sm text-slate-200 focus:outline-none focus:ring-2 focus:ring-accent-purple/50 focus:border-accent-purple transition duration-200";
    return textarea;
  } else {
    const input = document.createElement('input');
    input.type = "text";
    input.name = param.name;
    input.required = param.required;
    input.placeholder = param.default !== null ? `Default: ${param.default}` : 'Enter string';
    if (param.default !== null) {
      input.value = param.default;
    }
    input.className = "w-full bg-slate-900/60 border border-slate-800 rounded-xl px-4 py-3 text-sm text-slate-200 focus:outline-none focus:ring-2 focus:ring-accent-purple/50 focus:border-accent-purple transition duration-200";
    return input;
  }
}

// -- Form Submission / Execution --
paramsForm.addEventListener('submit', async (e) => {
  e.preventDefault();
  if (!selectedFunction) return;
  
  // Set loading UI
  runBtn.disabled = true;
  runSpinner.classList.remove('hidden');
  logToConsole(`\n🚀 Executing: ${selectedFunction.name}()`, 'system');
  switchTab('terminal');
  
  // Gather variables
  const formData = new FormData();
  let hasFiles = false;
  
  const payload = {};
  
  selectedFunction.parameters.forEach(param => {
    const name = param.name;
    const type = param.type;
    
    if (type === 'file') {
      const fileInput = paramsForm.querySelector(`input[name="${name}"]`);
      if (fileInput && fileInput.files.length > 0) {
        formData.append(name, fileInput.files[0]);
        hasFiles = true;
      }
    } else if (type === 'bool') {
      const checkbox = paramsForm.querySelector(`input[name="${name}"]`);
      const val = checkbox ? checkbox.checked : false;
      formData.append(name, val);
      payload[name] = val;
    } else {
      const input = paramsForm.querySelector(`input[name="${name}"], select[name="${name}"], textarea[name="${name}"]`);
      if (input) {
        const val = input.value;
        formData.append(name, val);
        payload[name] = val;
      }
    }
  });
  
  try {
    let response;
    
    if (hasFiles) {
      // Must submit as multipart/form-data
      response = await fetch(`/api/run/${selectedFunction.name}`, {
        method: 'POST',
        body: formData
      });
    } else {
      // Submit as normal JSON
      response = await fetch(`/api/run/${selectedFunction.name}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(payload)
      });
    }
    
    const data = await response.json();
    
    // Set execution duration
    execTimeLabel.classList.remove('hidden');
    execTimeLabel.textContent = `Execution: ${data.duration.toFixed(3)}s`;
    
    // Log outputs to terminal
    if (data.logs) {
      logToConsole(data.logs, 'stdout');
    }
    
    if (data.success) {
      logToConsole(`✅ Success in ${data.duration.toFixed(3)} seconds.`, 'success');
      renderResult(data.result);
      switchTab('result');
    } else {
      logToConsole(`❌ Failed with error: ${data.error}`, 'error');
      renderError(data.error);
    }
    
  } catch (err) {
    logToConsole(`❌ Communication Error: ${err.message}`, 'error');
    renderError(`Failed to connect to script server: ${err.message}`);
  } finally {
    // Reset button loading UI
    runBtn.disabled = false;
    runSpinner.classList.add('hidden');
  }
});

// Render the return value in the Results tab
function renderResult(result) {
  resultContent.innerHTML = '';
  
  if (result === null || result === undefined) {
    resultContent.innerHTML = `
      <div class="p-4 bg-slate-900/40 rounded-xl border border-slate-800 max-w-sm text-center">
        <span class="text-2xl mb-1 block">✅</span>
        <span class="text-xs font-semibold text-slate-300 font-mono block">None / Void</span>
        <p class="text-[11px] text-slate-500 mt-1">The function completed execution successfully and returned no output value.</p>
      </div>
    `;
    return;
  }
  
  // 1. Output is an uploaded file response
  if (typeof result === 'object' && result.type === 'file') {
    if (result.is_image) {
      resultContent.innerHTML = `
        <div class="flex flex-col items-center max-w-lg space-y-4">
          <div class="p-2 bg-slate-900/60 rounded-2xl border border-slate-800 shadow-xl max-h-52 overflow-hidden flex items-center justify-center">
            <img src="${result.url}" alt="Result Image" class="max-h-48 object-contain rounded-xl select-none" />
          </div>
          <div class="flex items-center space-x-3">
            <a href="${result.url}" download="${result.name}" 
               class="px-4 py-2 rounded-xl bg-accent-purple hover:bg-accent-violet text-white text-xs font-semibold shadow-md transition duration-200">
              Download Image
            </a>
            <span class="text-xs font-mono text-slate-500">${result.name}</span>
          </div>
        </div>
      `;
    } else {
      resultContent.innerHTML = `
        <div class="p-6 bg-slate-900/40 rounded-2xl border border-slate-800 max-w-md w-full flex flex-col items-center text-center space-y-4">
          <div class="h-12 w-12 rounded-xl bg-slate-800 flex items-center justify-center text-xl">📁</div>
          <div>
            <h3 class="text-sm font-semibold text-white font-mono">${result.name}</h3>
            <p class="text-xs text-slate-500 mt-1">Generic binary/text file was returned by script execution.</p>
          </div>
          <a href="${result.url}" download="${result.name}" 
             class="w-full px-4 py-2.5 rounded-xl bg-slate-800 hover:bg-slate-700 border border-slate-700/50 text-white text-xs font-semibold transition duration-200">
            Download File
          </a>
        </div>
      `;
    }
    return;
  }
  
  // 2. Output is an array of dictionaries (Table Representation)
  if (Array.isArray(result) && result.length > 0 && typeof result[0] === 'object' && result[0] !== null) {
    const keys = Object.keys(result[0]);
    
    const tableContainer = document.createElement('div');
    tableContainer.className = "w-full max-w-5xl overflow-x-auto border border-slate-800 rounded-xl bg-slate-900/20";
    
    const table = document.createElement('table');
    table.className = "w-full text-left border-collapse text-xs";
    
    // Header
    const thead = document.createElement('thead');
    thead.className = "bg-slate-900/60 font-mono text-slate-400 border-b border-slate-800 uppercase tracking-wider text-[10px]";
    const headerRow = document.createElement('tr');
    keys.forEach(k => {
      const th = document.createElement('th');
      th.className = "px-4 py-3 font-semibold";
      th.textContent = k;
      headerRow.appendChild(th);
    });
    thead.appendChild(headerRow);
    table.appendChild(thead);
    
    // Body
    const tbody = document.createElement('tbody');
    result.forEach((row, idx) => {
      const tr = document.createElement('tr');
      tr.className = idx % 2 === 0 ? "hover:bg-slate-800/10" : "bg-slate-900/10 hover:bg-slate-800/10";
      keys.forEach(k => {
        const td = document.createElement('td');
        td.className = "px-4 py-2.5 border-t border-slate-800/50 text-slate-300 font-mono";
        const val = row[k];
        td.textContent = typeof val === 'object' ? JSON.stringify(val) : val;
        tr.appendChild(td);
      });
      tbody.appendChild(tr);
    });
    table.appendChild(tbody);
    tableContainer.appendChild(table);
    
    resultContent.appendChild(tableContainer);
    return;
  }
  
  // 3. Output is JSON object or array
  if (typeof result === 'object') {
    const pre = document.createElement('pre');
    pre.className = "w-full max-w-4xl p-4 rounded-xl border border-slate-800 bg-slate-950/80 font-mono text-xs text-slate-300 overflow-x-auto text-left selection:bg-accent-purple/30";
    pre.textContent = JSON.stringify(result, null, 2);
    resultContent.appendChild(pre);
    return;
  }
  
  // 4. Fallback to simple primitive scalar values
  const pre = document.createElement('pre');
  pre.className = "w-full max-w-4xl p-4 rounded-xl border border-slate-800 bg-slate-950/80 font-mono text-xs text-slate-300 overflow-x-auto text-left whitespace-pre-wrap selection:bg-accent-purple/30";
  pre.textContent = String(result);
  resultContent.appendChild(pre);
}

// Render error outputs in the Results tab
function renderError(errorMessage) {
  resultContent.innerHTML = `
    <div class="p-6 bg-rose-950/20 rounded-2xl border border-rose-900/40 max-w-lg w-full text-center space-y-4">
      <div class="h-12 w-12 rounded-xl bg-rose-900/20 border border-rose-900/30 flex items-center justify-center text-rose-400 text-xl mx-auto">⚠️</div>
      <div>
        <h3 class="text-sm font-semibold text-rose-300 font-mono">Execution failed</h3>
        <p class="text-xs text-rose-400/80 mt-1.5 leading-relaxed font-mono whitespace-pre-wrap text-left bg-dark-950 p-3 rounded-lg border border-slate-800 overflow-x-auto">${errorMessage}</p>
      </div>
      <p class="text-[10px] text-slate-500">Check the terminal log tab for a detailed python exception stacktrace trace.</p>
    </div>
  `;
}
