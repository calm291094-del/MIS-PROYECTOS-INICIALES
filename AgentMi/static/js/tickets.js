// Funciones para la gestión de tickets

async function getTickets() {
    try {
        const response = await fetch('/api/tickets');
        return await response.json();
    } catch (error) {
        console.error('Error getting tickets:', error);
        return [];
    }
}

async function getTicket(id) {
    try {
        const response = await fetch(`/api/tickets/${id}`);
        return await response.json();
    } catch (error) {
        console.error('Error getting ticket:', error);
        return null;
    }
}

async function createTicket(data) {
    try {
        const response = await fetch('/api/tickets', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        return await response.json();
    } catch (error) {
        console.error('Error creating ticket:', error);
        return { error: 'Error de conexión' };
    }
}

async function updateTicket(id, data) {
    try {
        const response = await fetch(`/api/tickets/${id}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        return await response.json();
    } catch (error) {
        console.error('Error updating ticket:', error);
        return { error: 'Error de conexión' };
    }
}

async function getTicketResponses(ticketId) {
    try {
        const response = await fetch(`/api/tickets/${ticketId}/respuestas`);
        return await response.json();
    } catch (error) {
        console.error('Error getting responses:', error);
        return [];
    }
}

async function addTicketResponse(ticketId, message, isInternal = false) {
    try {
        const response = await fetch(`/api/tickets/${ticketId}/respuestas`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ mensaje: message, es_interno: isInternal })
        });
        return await response.json();
    } catch (error) {
        console.error('Error adding response:', error);
        return { error: 'Error de conexión' };
    }
}

function getPriorityColor(priority) {
    const colors = {
        'critica': '#dc3545',
        'alta': '#ffc107',
        'media': '#17a2b8',
        'baja': '#28a745'
    };
    return colors[priority] || '#6c757d';
}

function getStatusText(status) {
    const statusMap = {
        'abierto': 'ABIERTO',
        'en-proceso': 'EN PROCESO',
        'cerrado': 'CERRADO'
    };
    return statusMap[status] || status.toUpperCase();
}