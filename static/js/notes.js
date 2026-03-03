

document.addEventListener('DOMContentLoaded', function() {
    initNotesSearch();
    initNotesFilters();
});

// ===========================
// SEARCH FUNCTIONALITY
// ===========================

function initNotesSearch() {
    const searchInput = document.getElementById('searchInput');
    if (!searchInput) return;
    
    searchInput.addEventListener('input', window.CampusIQ.debounce(function() {
        filterNotes();
    }, 300));
}

// ===========================
// FILTER FUNCTIONALITY
// ===========================

function initNotesFilters() {
    const semesterFilter = document.getElementById('semesterFilter');
    const subjectFilter = document.getElementById('subjectFilter');
    const sortFilter = document.getElementById('sortFilter');
    
    [semesterFilter, subjectFilter, sortFilter].forEach(filter => {
        if (filter) {
            filter.addEventListener('change', filterNotes);
        }
    });
}

function filterNotes() {
    const searchTerm = document.getElementById('searchInput')?.value.toLowerCase() || '';
    const semesterFilter = document.getElementById('semesterFilter')?.value || '';
    const subjectFilter = document.getElementById('subjectFilter')?.value || '';
    const sortFilter = document.getElementById('sortFilter')?.value || 'latest';
    
    const noteCards = Array.from(document.querySelectorAll('.note-card'));
    
    // Filter cards
    let visibleCards = noteCards.filter(card => {
        const title = card.querySelector('.note-title')?.textContent.toLowerCase() || '';
        const description = card.querySelector('.note-description')?.textContent.toLowerCase() || '';
        const semester = card.dataset.semester || '';
        const subject = card.dataset.subject || '';
        
        const matchesSearch = title.includes(searchTerm) || description.includes(searchTerm);
        const matchesSemester = !semesterFilter || semester === semesterFilter;
        const matchesSubject = !subjectFilter || subject === subjectFilter;
        
        const isVisible = matchesSearch && matchesSemester && matchesSubject;
        card.style.display = isVisible ? 'flex' : 'none';
        
        return isVisible;
    });
    
    // Sort cards
    if (sortFilter) {
        sortNoteCards(visibleCards, sortFilter);
    }
    
    // Show empty state if no results
    showEmptyState(visibleCards.length === 0);
}

function sortNoteCards(cards, sortBy) {
    const container = document.getElementById('notesGrid');
    if (!container) return;
    
    cards.sort((a, b) => {
        switch(sortBy) {
            case 'title':
                const titleA = a.querySelector('.note-title')?.textContent || '';
                const titleB = b.querySelector('.note-title')?.textContent || '';
                return titleA.localeCompare(titleB);
            
            case 'popular':
                const viewsA = parseInt(a.querySelector('.note-stats span:nth-child(2)')?.textContent || '0');
                const viewsB = parseInt(b.querySelector('.note-stats span:nth-child(2)')?.textContent || '0');
                return viewsB - viewsA;
            
            case 'downloads':
                const downloadsA = parseInt(a.querySelector('.note-stats span:first-child')?.textContent || '0');
                const downloadsB = parseInt(b.querySelector('.note-stats span:first-child')?.textContent || '0');
                return downloadsB - downloadsA;
            
            case 'latest':
            default:
                return 0; // Keep original order
        }
    });
    
    cards.forEach(card => container.appendChild(card));
}

function showEmptyState(show) {
    let emptyState = document.querySelector('.notes-grid .empty-state');
    
    if (show && !emptyState) {
        emptyState = document.createElement('div');
        emptyState.className = 'empty-state';
        emptyState.innerHTML = `
            <i class="fas fa-search"></i>
            <h3>No Notes Found</h3>
            <p>Try adjusting your search or filters</p>
        `;
        document.querySelector('.notes-grid').appendChild(emptyState);
    } else if (!show && emptyState) {
        emptyState.remove();
    }
}

function resetFilters() {
    document.getElementById('searchInput').value = '';
    document.getElementById('semesterFilter').value = '';
    document.getElementById('subjectFilter').value = '';
    document.getElementById('sortFilter').value = 'latest';
    filterNotes();
}

// Export reset function
window.resetFilters = resetFilters;

