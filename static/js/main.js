document.addEventListener('DOMContentLoaded', () => {
    // Elements
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-upload');
    const statusMsg = document.getElementById('upload-status');
    const overviewSection = document.getElementById('data-overview-section');
    const configSection = document.getElementById('config-section');
    const resultsSection = document.getElementById('results-section');

    const shapeBadge = document.getElementById('shape-badge');
    const tableHead = document.getElementById('table-head');
    const tableBody = document.getElementById('table-body');
    const targetSelect = document.getElementById('target-col');

    let currentSessionId = null;
    let dataColumns = [];

    // Custom Drag & Drop behavior Let's add premium micro-animations
    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(evt => {
        dropZone.addEventListener(evt, preventDefaults, false);
    });

    function preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }

    ['dragenter', 'dragover'].forEach(evt => {
        dropZone.addEventListener(evt, () => dropZone.classList.add('dragover'), false);
    });

    ['dragleave', 'drop'].forEach(evt => {
        dropZone.addEventListener(evt, () => dropZone.classList.remove('dragover'), false);
    });

    dropZone.addEventListener('drop', handleDrop, false);
    fileInput.addEventListener('change', handleFileSelect, false);

    function handleDrop(e) {
        const dt = e.dataTransfer;
        const files = dt.files;
        if (files.length) {
            uploadFile(files[0]);
        }
    }

    function handleFileSelect(e) {
        const files = e.target.files;
        if (files.length) {
            uploadFile(files[0]);
        }
    }

    // Upload Dataset API Call
    async function uploadFile(file) {
        const formData = new FormData();
        formData.append('file', file);

        dropZone.classList.add('hidden');
        statusMsg.classList.remove('hidden');
        resultsSection.classList.add('hidden');

        try {
            const response = await fetch('/upload', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();

            if (response.ok) {
                currentSessionId = data.session_id;
                dataColumns = data.columns;
                renderOverview(data);
                populateConfig();
                
                overviewSection.classList.remove('hidden');
                configSection.classList.remove('hidden');
            } else {
                alert(`Error: ${data.error}`);
            }
        } catch (err) {
            console.error(err);
            alert("Failed to upload the file. Please check console for details.");
        } finally {
            dropZone.classList.remove('hidden');
            statusMsg.classList.add('hidden');
            // reset file input
            fileInput.value = '';
        }
    }

    // Render Data Overview Table
    function renderOverview(data) {
        shapeBadge.innerText = `Shape: ${data.shape[0]} Rows × ${data.shape[1]} Columns`;

        // Heads
        tableHead.innerHTML = '';
        dataColumns.forEach(col => {
            const th = document.createElement('th');
            th.innerText = col;
            tableHead.appendChild(th);
        });

        // Body
        tableBody.innerHTML = '';
        data.head.forEach(row => {
            const tr = document.createElement('tr');
            dataColumns.forEach(col => {
                const td = document.createElement('td');
                td.innerText = row[col];
                tr.appendChild(td);
            });
            tableBody.appendChild(tr);
        });
    }

    // Populate Algorithm Configs
    function populateConfig() {
        targetSelect.innerHTML = '<option value="" disabled selected>Select target column</option>';
        dataColumns.forEach(col => {
            const opt = document.createElement('option');
            opt.value = col;
            opt.innerText = col;
            targetSelect.appendChild(opt);
        });
        
        // Auto-select last column as target usually
        if(dataColumns.length > 0) {
            targetSelect.value = dataColumns[dataColumns.length - 1];
        }
    }

    // Tabs Logic
    const tabBtns = document.querySelectorAll('.tab-btn');
    const tabContents = document.querySelectorAll('.tab-content');

    tabBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            tabBtns.forEach(b => b.classList.remove('active'));
            tabContents.forEach(c => c.classList.remove('active'));

            btn.classList.add('active');
            const targetId = btn.getAttribute('data-target');
            document.getElementById(targetId).classList.add('active');
        });
    });

    // Run Algorithm Button Listeners
    document.getElementById('run-sup-btn').addEventListener('click', async () => {
        const algo = document.getElementById('sup-algo').value;
        const target = targetSelect.value;
        
        if (!target) {
            alert("Please select a target variable first.");
            return;
        }
        
        const payload = {
            session_id: currentSessionId,
            algorithm: algo,
            target: target
        };
        
        runAlgorithm('/run_supervised', payload, 'supervised');
    });

    document.getElementById('run-unsup-btn').addEventListener('click', async () => {
        const algo = document.getElementById('unsup-algo').value;
        const nClusters = document.getElementById('n-clusters').value;
        
        const payload = {
            session_id: currentSessionId,
            algorithm: algo,
            n_clusters: parseInt(nClusters)
        };
        
        runAlgorithm('/run_unsupervised', payload, 'unsupervised');
    });

    // Execute API Call and Render Results
    async function runAlgorithm(endpoint, payload, type) {
        if (!currentSessionId) return;

        // Reset Results section
        resultsSection.classList.add('hidden');
        document.getElementById('sup-results').classList.add('hidden');
        document.getElementById('unsup-results').classList.add('hidden');
        document.getElementById('algo-name-display').innerText = `| ${payload.algorithm}`;

        // Create temporary executing overlay or text change on button
        const btnId = type === 'supervised' ? 'run-sup-btn' : 'run-unsup-btn';
        const rawText = document.getElementById(btnId).innerText;
        document.getElementById(btnId).innerText = "Processing...";
        document.getElementById(btnId).disabled = true;

        try {
            const response = await fetch(endpoint, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });

            const data = await response.json();
            
            if (response.ok) {
                renderResults(data, type);
            } else {
                alert(`Execution Error: ${data.error}`);
            }
        } catch (err) {
            console.error(err);
            alert("Failed to execute algorithm.");
        } finally {
            document.getElementById(btnId).innerText = rawText;
            document.getElementById(btnId).disabled = false;
        }
    }

    function renderResults(data, type) {
        resultsSection.classList.remove('hidden');

        if (type === 'supervised') {
            document.getElementById('sup-results').classList.remove('hidden');
            const classMetrics = document.getElementById('classification-metrics');
            const regMetrics = document.getElementById('regression-metrics');
            
            if(data.metrics.type === 'regression') {
                classMetrics.classList.add('hidden');
                regMetrics.classList.remove('hidden');
                document.getElementById('plot-title').innerText = "Actual vs Predicted (Regression)";
                document.getElementById('algo-name-display').innerText = `| ${data.actual_algo}`;
                
                document.getElementById('res-r2').innerText = data.metrics.r2;
                document.getElementById('res-mse').innerText = data.metrics.mse;
                document.getElementById('res-rmse').innerText = data.metrics.rmse;
            } else {
                classMetrics.classList.remove('hidden');
                regMetrics.classList.add('hidden');
                document.getElementById('plot-title').innerText = "Confusion Matrix (Classification)";
                
                document.getElementById('res-acc').innerText = data.metrics.accuracy;
                document.getElementById('res-f1').innerText = data.metrics.f1;
                document.getElementById('res-prec').innerText = data.metrics.precision;
                document.getElementById('res-rec').innerText = data.metrics.recall;
            }
            
            // Plot
            document.getElementById('sup-plot').src = `data:image/png;base64,${data.plot}`;
            
        } else if (type === 'unsupervised') {
            document.getElementById('unsup-results').classList.remove('hidden');
            
            // Populate Metrics
            document.getElementById('res-sil').innerText = data.silhouette;
            
            // Plot
            document.getElementById('unsup-plot').src = `data:image/png;base64,${data.plot}`;
        }
        
        // Smooth scroll to results
        resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
});
