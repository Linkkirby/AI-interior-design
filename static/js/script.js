document.addEventListener('DOMContentLoaded', () => {
    const uploadForm = document.getElementById('upload-form');
    const fileInput = document.getElementById('file-input');
    const dropZone = document.getElementById('drop-zone');
    const fileNameDisplay = document.getElementById('file-name');
    const statusContainer = document.getElementById('status-container');
    const statusText = document.getElementById('status-text');
    const resultPreview = document.getElementById('result-preview');
    const generatedImage = document.getElementById('generated-image');
    const generateBtn = document.getElementById('generate-btn');

    // Drag and drop handling
    dropZone.addEventListener('click', () => fileInput.click());

    dropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropZone.style.borderColor = 'var(--primary)';
    });

    dropZone.addEventListener('dragleave', () => {
        dropZone.style.borderColor = 'var(--glass)';
    });

    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        fileInput.files = e.dataTransfer.files;
        updateFileName();
    });

    fileInput.addEventListener('change', updateFileName);

    function updateFileName() {
        if (fileInput.files.length > 0) {
            fileNameDisplay.textContent = fileInput.files[0].name;
        }
    }

    // Form submission
    uploadForm.addEventListener('submit', async (e) => {
        e.preventDefault();

        if (fileInput.files.length === 0) {
            alert('Please select an image first.');
            return;
        }

        const formData = new FormData(uploadForm);
        
        // Show status
        statusContainer.classList.remove('h-hidden');
        generateBtn.disabled = true;
        generateBtn.textContent = 'Processing...';

        try {
            const response = await fetch('/upload', {
                method: 'POST',
                body: formData
            });

            if (!response.ok) throw new Error('Upload failed');

            const data = await response.json();
            pollStatus(data.id);
        } catch (error) {
            console.error('Error:', error);
            statusText.textContent = 'Err... Something went wrong. Make sure ComfyUI is running.';
            generateBtn.disabled = false;
            generateBtn.textContent = 'Reimagine My Room';
        }
    });

    async function pollStatus(requestId) {
        statusText.textContent = 'AI is styling your room... (This may take 15-30s)';
        
        const interval = setInterval(async () => {
            try {
                const response = await fetch(`/status/${requestId}`);
                const data = await response.json();

                if (data.status === 'Completed') {
                    clearInterval(interval);
                    showResult(data.generated_image_path);
                } else if (data.status === 'Failed') {
                    clearInterval(interval);
                    statusText.textContent = 'Generation failed. Check backend logs.';
                    generateBtn.disabled = false;
                }
            } catch (error) {
                console.error('Polling error:', error);
            }
        }, 3000);
    }

    function showResult(imagePath) {
        statusText.textContent = 'Success! Your room has been reimagined.';
        document.querySelector('.loader').classList.add('h-hidden');
        resultPreview.classList.remove('h-hidden');
        generatedImage.src = `/uploads/${imagePath.split('/').pop()}`; // Simple mapping
        generateBtn.disabled = false;
        generateBtn.textContent = 'Reimagine My Room';
    }
});
