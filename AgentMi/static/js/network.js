// Funciones para la gestión de red y estaciones de trabajo

async function scanNetwork(ipRange) {
    try {
        const response = await fetch('/api/workstations/scan', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ ip_range: ipRange })
        });
        return await response.json();
    } catch (error) {
        console.error('Error scanning network:', error);
        return { error: 'Error de conexión' };
    }
}

async function getWorkstations() {
    try {
        const response = await fetch('/api/workstations');
        return await response.json();
    } catch (error) {
        console.error('Error getting workstations:', error);
        return [];
    }
}

async function createWorkstation(data) {
    try {
        const response = await fetch('/api/workstations', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        return await response.json();
    } catch (error) {
        console.error('Error creating workstation:', error);
        return { error: 'Error de conexión' };
    }
}

async function updateWorkstation(id, data) {
    try {
        const response = await fetch(`/api/workstations/${id}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        return await response.json();
    } catch (error) {
        console.error('Error updating workstation:', error);
        return { error: 'Error de conexión' };
    }
}

async function deleteWorkstation(id) {
    try {
        const response = await fetch(`/api/workstations/${id}`, {
            method: 'DELETE'
        });
        return await response.json();
    } catch (error) {
        console.error('Error deleting workstation:', error);
        return { error: 'Error de conexión' };
    }
}

async function getWorkstationComponents(id) {
    try {
        const response = await fetch(`/api/workstations/${id}/components`);
        return await response.json();
    } catch (error) {
        console.error('Error getting components:', error);
        return [];
    }
}

function validateIPAddress(ip) {
    const pattern = /^(25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.(25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.(25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.(25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)$/;
    return pattern.test(ip);
}

function validateMACAddress(mac) {
    const pattern = /^([0-9A-Fa-f]{2}[:-]){5}([0-9A-Fa-f]{2})$/;
    return pattern.test(mac);
}