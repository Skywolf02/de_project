
const API_BASE_URL = 'http://127.0.0.1:5000/api'; 

async function callApi(endpoint, method = 'GET', data = null) {
    const url = `${API_BASE_URL}${endpoint}`;
    const options = {
        method: method,
        headers: {
            'Content-Type': 'application/json',
        },
        credentials: 'include' 
    };

    if (data) {
        options.body = JSON.stringify(data);
    }

    try {
        const response = await fetch(url, options);
        const result = await response.json();

        if (!response.ok) {
            console.error(`API Error (${response.status}):`, result.message || 'Unknown error');
            if (response.status === 401 && window.location.pathname !== '/html/index.html') {
                alert('Session expired or unauthorized. Please log in again.');
                window.location.href = '../html/index.html';
            }
            throw new Error(result.message || 'API request failed');
        }
        return result;
    } catch (error) {
        console.error('Network or parsing error:', error);
        throw error; 
    }
}

export { callApi };

