export const API_URL = '/api';

class APIError extends Error {
    constructor(message, status, isAuthError = false) {
        super(message);
        this.name = 'APIError';
        this.status = status;
        this.isAuthError = isAuthError;
    }
}

export async function fetchAPI(endpoint, options = {}) {
    const defaultHeaders = { 'Content-Type': 'application/json' };
    const token = localStorage.getItem('cz_token');
    if (token) defaultHeaders['Authorization'] = `Bearer ${token}`;

    try {
        const response = await fetch(`${API_URL}${endpoint}`, {
            ...options,
            headers: { ...defaultHeaders, ...options.headers }
        });

        if (response.status === 401 || response.status === 403) {
            const message = response.status === 401 
                ? 'Su sesión ha expirado. Por favor, inicie sesión nuevamente.' 
                : 'No tiene permisos para realizar esta acción.';
            alert(message);
            import('./auth.js').then(m => m.logout());
            return null;
        }

        if (response.status === 500) {
            throw new APIError('Error interno del servidor. Intente más tarde.', 500);
        }

        if (response.status === 503) {
            throw new APIError('Servicio no disponible. Verifique la conexión a la base de datos.', 503);
        }

        const contentType = response.headers.get('content-type');
        if (!contentType || !contentType.includes('application/json')) {
            const text = await response.text();
            console.error('[API] Non-JSON response:', text.substring(0, 200));
            throw new APIError('Error del servidor: respuesta inválida.', response.status);
        }

        const data = await response.json();
        
        if (!response.ok) {
            const errorMsg = data.error || data.message || data.details || 'Error en la petición';
            throw new APIError(errorMsg, response.status);
        }
        
        return data;
    } catch (error) {
        if (error instanceof APIError) throw error;
        
        if (error instanceof TypeError && error.message.includes('fetch')) {
            console.error('[API] Network error:', error.message);
            throw new APIError('Error de conexión. Verifique su conexión a internet.', 0);
        }
        
        console.error('[API] Unexpected error:', error);
        throw new APIError('Ocurrió un error inesperado. Intente nuevamente.', 0);
    }
}

export { APIError };
