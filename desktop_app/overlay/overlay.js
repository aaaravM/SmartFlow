let currentPrediction = null;

// Listen for predictions from main process
if (window.electronAPI) {
    window.electronAPI.onPrediction((data) => {
        currentPrediction = data;
        displayPrediction(data);
    });

    window.electronAPI.onAutoApply(() => {
        if (currentPrediction) {
            applyTransform();
        }
    });
}

function displayPrediction(data) {
    // Hide loading, show content
    document.getElementById('loadingState').style.display = 'none';
    document.getElementById('predictionContent').style.display = 'block';

    // Type icons mapping
    const typeIcons = {
        'table': '📊',
        'code': '💻',
        'json': '📋',
        'url': '🔗',
        'text': '📝',
        'citation': '📚'
    };

    const icon = typeIcons[data.content_type] || '📄';
    const confidence = (data.confidence * 100).toFixed(1);

    // Update UI
    document.getElementById('typeIcon').textContent = icon;
    document.getElementById('typeName').textContent = data.content_type.toUpperCase() + ' Detected';
    document.getElementById('confidenceBadge').textContent = confidence + '%';
    
    document.getElementById('predictionDesc').textContent = 
        `${data.content_type} → ${data.suggested_transform} for ${data.target_app}`;

    // Animate confidence bar
    setTimeout(() => {
        document.getElementById('confidenceFill').style.width = confidence + '%';
    }, 100);

    // Show preview
    document.getElementById('transformPreview').textContent = data.preview;

    // Activate ML visualization
    const nodes = document.querySelectorAll('.node');
    nodes.forEach((node, index) => {
        setTimeout(() => {
            node.classList.add('active');
        }, index * 100);
    });
}

async function applyTransform() {
    if (!currentPrediction) return;

    const btn = document.querySelector('.btn-primary');
    btn.textContent = '⏳ Applying...';
    btn.disabled = true;

    try {
        const result = await window.electronAPI.applyTransform({
            content: currentPrediction.full_transform,
            content_type: currentPrediction.content_type,
            target_app: currentPrediction.target_app,
            transform_type: currentPrediction.suggested_transform,
            transformed_content: currentPrediction.full_transform
        });

        if (result.success) {
            btn.textContent = '✅ Applied!';
            setTimeout(() => {
                closeOverlay();
            }, 1000);
        } else {
            btn.textContent = '❌ Error';
            setTimeout(() => {
                btn.textContent = '✨ Apply Transform';
                btn.disabled = false;
            }, 2000);
        }
    } catch (error) {
        console.error('Apply error:', error);
        btn.textContent = '❌ Error';
        setTimeout(() => {
            btn.textContent = '✨ Apply Transform';
            btn.disabled = false;
        }, 2000);
    }
}

function closeOverlay() {
    if (window.electronAPI) {
        window.electronAPI.hideOverlay();
    }
}

// Show loading state on load
window.addEventListener('load', () => {
    document.getElementById('loadingState').style.display = 'flex';
    document.getElementById('predictionContent').style.display = 'none';
});