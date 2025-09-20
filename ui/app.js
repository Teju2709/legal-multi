// legal-multiagent/ui/app.js

document.addEventListener('DOMContentLoaded', () => {
    const dropArea = document.getElementById('drop-area');
    const fileInput = document.getElementById('fileElem');
    const statusContainer = document.getElementById('status-container');
    const statusSpinner = document.getElementById('status-spinner');
    const statusBadges = document.getElementById('status-badges');
    const languageBadge = document.getElementById('language-badge');
    const categoryBadge = document.getElementById('category-badge');
    const agentBadge = document.getElementById('agent-badge');
    const resultsDashboard = document.getElementById('results-dashboard');
    const subtypeBadge = document.getElementById('subtype-badge');
    const tabButtons = document.querySelectorAll('.tab-button');
    const tabContents = document.querySelectorAll('.tab-content');
    const bonusFeatures = document.getElementById('bonus-features');
    const qnaInput = document.getElementById('qna-input');
    const qnaButton = document.getElementById('qna-button');
    const qnaAnswer = document.getElementById('qna-answer');
    
    // API endpoint
    const API_URL = 'http://127.0.0.1:8000/analyze'; // Adjust this to your FastAPI/Flask server URL

    // 1. Upload Section Logic
    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        dropArea.addEventListener(eventName, preventDefaults, false);
    });

    ['dragenter', 'dragover'].forEach(eventName => {
        dropArea.addEventListener(eventName, () => dropArea.classList.add('hover'), false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
        dropArea.addEventListener(eventName, () => dropArea.classList.remove('hover'), false);
    });

    dropArea.addEventListener('drop', handleDrop, false);
    fileInput.addEventListener('change', handleFileSelect, false);

    function preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }

    function handleFileSelect(e) {
        const file = e.target.files[0];
        if (file) {
            handleFile(file);
        }
    }

    function handleDrop(e) {
        const file = e.dataTransfer.files[0];
        if (file) {
            handleFile(file);
        }
    }

    async function handleFile(file) {
        // Reset UI
        resultsDashboard.classList.add('hidden');
        bonusFeatures.classList.add('hidden');
        statusBadges.classList.add('hidden');
        statusSpinner.classList.remove('hidden');
        qnaAnswer.textContent = '';
        
        const formData = new FormData();
        formData.append('file', file);

        try {
            // Step 1: Upload and get initial analysis from Master Agent
            const response = await fetch(API_URL, {
                method: 'POST',
                body: formData
            });
            const result = await response.json();
            
            // Step 2: Update UI with master agent results
            statusSpinner.classList.add('hidden');
            statusBadges.classList.remove('hidden');
            languageBadge.textContent = `Language: ${result.language}`;
            categoryBadge.textContent = `Category: ${result.category}`;
            agentBadge.textContent = `Routed to: ${result.agent_name}`;

            // Step 3: Populate the results dashboard
            setTimeout(() => { // Small delay for visual effect
                populateResults(result.analysis);
                resultsDashboard.classList.remove('hidden');
                bonusFeatures.classList.remove('hidden');
            }, 1000);

        } catch (error) {
            statusSpinner.classList.add('hidden');
            alert('Failed to analyze document. Please check the server and try again.');
            console.error('Error:', error);
        }
    }

    // 2. Results Dashboard Logic
    function populateResults(analysis) {
        // Subtype
        subtypeBadge.textContent = `Subtype: ${analysis.subtype}`;
        
        // Summary
        document.getElementById('summary-tab').innerHTML = `<p>${analysis.summary}</p>`;
        
        // Clauses
        const clausesHtml = Object.entries(analysis.clauses).map(([type, list]) => `
            <h4>${type.replace(/_/g, ' ').toUpperCase()}</h4>
            <ul>${list.map(item => `<li>${item}</li>`).join('')}</ul>
        `).join('');
        document.getElementById('clauses-tab').innerHTML = clausesHtml;
        
        // Risks
        const risksHtml = Object.entries(analysis.risks).map(([level, list]) => `
            ${list.map(item => `<div class="risk-item ${level}">
                <i class="fas fa-exclamation-triangle"></i>
                <p>${item}</p>
            </div>`).join('')}
        `).join('');
        document.getElementById('risks-tab').innerHTML = risksHtml || '<p>No specific risks found.</p>';
        
        // Negotiation Points
        const negotiationsHtml = analysis.negotiation_points.map(point => `
            <div class="negotiation-item">
                <i class="fas fa-check-circle"></i>
                <p>${point}</p>
            </div>
        `).join('');
        document.getElementById('negotiations-tab').innerHTML = negotiationsHtml || '<p>No specific negotiation points suggested.</p>';
    }

    // Tab switching logic
    tabButtons.forEach(button => {
        button.addEventListener('click', () => {
            tabButtons.forEach(btn => btn.classList.remove('active'));
            tabContents.forEach(content => content.classList.remove('active'));

            button.classList.add('active');
            const tabName = button.getAttribute('data-tab');
            document.getElementById(`${tabName}-tab`).classList.add('active');
        });
    });

    // 4. Bonus Features Logic
    // Q&A functionality (requires a separate API endpoint on the server)
    qnaButton.addEventListener('click', async () => {
        const question = qnaInput.value.trim();
        if (!question) return;

        qnaAnswer.textContent = 'Thinking...';
        
        try {
            // Assuming a separate Q&A endpoint
            const response = await fetch(`${API_URL}/qna`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ question: question, document_text: getDocumentText() })
            });
            const result = await response.json();
            qnaAnswer.textContent = result.answer;
        } catch (error) {
            qnaAnswer.textContent = 'Error fetching answer.';
            console.error('QnA Error:', error);
        }
    });

    // Dummy function for getting document text (for Q&A)
    function getDocumentText() {
        // In a real app, you would store the processed text on the client or server.
        // For this example, we'll return a placeholder.
        return "This is a dummy text for Q&A purposes.";
    }

    // Download Report Button (requires a separate API endpoint)
    document.getElementById('download-button').addEventListener('click', async () => {
        // You'd make an API call to your server to generate and send the PDF/Word file.
        alert('Download functionality is a bonus feature and needs a backend endpoint to generate the report.');
    });

    // Language Toggle (requires multiple language strings from the server)
    document.getElementById('language-toggle').addEventListener('click', () => {
        alert('Multilingual toggle is a bonus feature and requires fetching translated strings from the server.');
    });
});